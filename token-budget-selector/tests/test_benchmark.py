"""M3/M4 correctness, failure recovery, rubric and dependency regression tests."""
import itertools
import json
from pathlib import Path
import sys
import urllib.error

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from benchmark import planned_conditions, read_rows, run_condition, run_lock
from tokenopt.context import enforce_budget, enforce_fragment_budget, estimated_cost, render_context
from tokenopt.evaluation import consistency, score_answer
from tokenopt.gemini import APIError, GeminiClient, MockClient, load_local_env
from tokenopt.pipeline import Index
from tokenopt.selector import Instance, bundle, celf_select, knapsack_select


def instance(costs, values, budget, edges=()):
    return Instance(np.array(costs), np.array(values, dtype=float), np.eye(len(costs)), list(edges), budget)


def test_knapsack_known_optimum():
    inst = instance([10, 20, 30], [.6, 1, 1.2], 50)
    result = knapsack_select(inst)
    assert result.fragments == [1, 2]
    assert result.cost == 50
    assert result.meta["additive_value"] == pytest.approx(2.2)


def test_knapsack_blocks_and_ties():
    assert knapsack_select(instance([3, 3, 4], [.5, .5, .9], 5, [(0, 1)])).fragments == [2]
    assert knapsack_select(instance([5, 5], [1, 1], 5)).fragments == [0]
    assert knapsack_select(instance([2, 2, 4], [.5, .5, 1], 4)).fragments == [0, 1]


def test_knapsack_matches_exhaustive_additive():
    rng = np.random.default_rng(2038)
    for _ in range(60):
        inst = instance(rng.integers(1, 12, 7), rng.random(7), 18, [(0, 1), (1, 2)])
        blocks = bundle(inst.n, inst.edges)
        optimal = 0
        for flags in itertools.product((False, True), repeat=len(blocks)):
            ids = [i for b, flag in zip(blocks, flags) if flag for i in b]
            if sum(inst.costs[ids]) <= inst.budget:
                optimal = max(optimal, sum(inst.rel[ids]))
        result = knapsack_select(inst)
        assert result.meta["additive_value"] == pytest.approx(optimal)
        assert result.cost <= inst.budget


@pytest.mark.parametrize("select", [celf_select, knapsack_select])
def test_empty_zero_and_oversized(select):
    for inst in [instance([], [], 10), instance([1, 2], [1, 1], 0), instance([3, 3], [1, 1], 5, [(0, 1)])]:
        result = select(inst)
        assert result.fragments == []
        assert result.cost == 0


def test_invalid_instances():
    for costs, budget in [([0], 3), ([-1], 3), ([1.5], 3), ([1], -1), ([1], 1.5)]:
        with pytest.raises(ValueError):
            instance(costs, [1], budget)


def test_candidate_pool_never_splits_connected_component():
    idx = Index(["pet guide dog", "exception", "irrelevant"], [(0, 1)])
    inst, pool = idx.instance("pet", 100, m=1)
    assert pool == [0, 1]
    assert inst.edges == [(0, 1)]


def test_identical_inputs_give_identical_order():
    inst = instance([5] * 7, [1] * 7, 20, [(0, 1)])
    for select in (celf_select, knapsack_select):
        results = [select(inst).fragments for _ in range(5)]
        assert all(r == results[0] for r in results)


def test_model_limit_removes_whole_block():
    fragments = [{"id": str(i), "heading": "rule", "text": "long text"} for i in range(3)]
    count = len
    one = len(render_context(fragments, [0]))
    chosen, context, tokens, removed = enforce_budget(fragments, [0, 1, 2], [(0, 1)], one, count)
    assert chosen == []
    assert removed == [["2"], ["0", "1"]]
    assert tokens == 0
    with pytest.raises(ValueError):
        enforce_budget(fragments, [0], [(0, 1)], 100, count)


def test_rubric_paraphrase_contradiction_and_abstention():
    questions = json.loads((ROOT / "data/questions.json").read_text())["questions"]
    q = next(q for q in questions if q["id"] == "fires-unattended")
    assert score_answer("No, unsupervised fires are not permitted.", q)["accuracy"] == 1
    result = score_answer("Leaving a fire unattended is prohibited, but it may be left unattended.", q)
    assert result["accuracy"] == result["completeness"] == 0
    assert result["fact_states"] == [-1]
    assert score_answer("Insufficient context; cannot answer.", q)["accuracy"] == 0
    assert consistency([[1, 0], [1, -1], [1, 0]]) == pytest.approx(2 / 3)


def test_all_references_pass_frozen_rubric():
    questions = json.loads((ROOT / "data/questions.json").read_text())["questions"]
    for q in questions:
        assert score_answer(q["expected_answer"], q)["accuracy"] == 1, q["id"]


def test_dataset_integrity():
    dataset = json.loads((ROOT / "data/workloads.json").read_text(encoding="utf-8"))
    questions = json.loads((ROOT / "data/questions.json").read_text())["questions"]
    sizes = []
    for workload in dataset["workloads"]:
        ids = [f["id"] for f in workload["fragments"]]
        assert len(ids) == len(set(ids))
        assert all(a in ids and b in ids for a, b in workload["edges"])
        assert all(any(fid.startswith(section + ":") for fid in ids)
                   for q in questions for fact in q["facts"] for section in fact["sections"])
        sizes.append(len(ids))
    assert sizes == sorted(set(sizes))


def test_resume_recovers_only_torn_last_line(tmp_path):
    path = tmp_path / "raw.jsonl"
    path.write_bytes(b'{"run_id":"a"}\n{"run_id":')
    assert read_rows(path) == [{"run_id": "a"}]
    assert path.read_bytes().endswith(b"\n")
    path.write_bytes(b'bad\n{"run_id":"a"}\n')
    with pytest.raises(ValueError):
        read_rows(path)


def test_resume_adds_missing_newline(tmp_path):
    path = tmp_path / "raw.jsonl"
    path.write_bytes(b'{"run_id":"a"}')
    assert read_rows(path) == [{"run_id": "a"}]
    assert path.read_bytes().endswith(b"\n")


def test_no_concurrent_duplicate_writers(tmp_path):
    with run_lock(tmp_path):
        with pytest.raises(ValueError, match="Another benchmark"):
            with run_lock(tmp_path):
                pass


def test_api_error_and_key_redaction(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "TEST-SECRET")
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    events = []
    def fail(request, **kwargs):
        assert "TEST-SECRET" not in request.full_url
        assert request.get_header("X-goog-api-key") == "TEST-SECRET"
        raise urllib.error.HTTPError(request.full_url, 403, "TEST-SECRET", None, None)
    monkeypatch.setattr("urllib.request.urlopen", fail)
    with pytest.raises(APIError) as error:
        GeminiClient(config, events.append).metadata()
    assert "TEST-SECRET" not in str(error.value)
    assert "TEST-SECRET" not in json.dumps(events)


def test_env_does_not_override_existing(monkeypatch, tmp_path):
    monkeypatch.setenv("GEMINI_API_KEY", "already-set")
    path = tmp_path / ".env"
    path.write_text('GEMINI_API_KEY="local-value"\n')
    load_local_env(path)
    import os
    assert os.environ["GEMINI_API_KEY"] == "already-set"


def test_plan_has_three_repeats_and_one_full_baseline():
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    rows = planned_conditions({"id": "small"}, [{"id": "q"}], config)
    assert len(rows) == 39
    assert len([r for r in rows if r["method"] == "full"]) == 3
    assert len({json.dumps(r, sort_keys=True) for r in rows}) == len(rows)


def test_mock_end_to_end_preserves_dependencies():
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    workload = json.loads((ROOT / "data/workloads.json").read_text(encoding="utf-8"))["workloads"][0]
    question = json.loads((ROOT / "data/questions.json").read_text())["questions"][0]
    positions = {f["id"]: i for i, f in enumerate(workload["fragments"])}
    edges = [(positions[a], positions[b]) for a, b in workload["edges"]]
    idx = Index([f["text"] for f in workload["fragments"]], edges,
                costs=[estimated_cost(f) for f in workload["fragments"]])
    client = MockClient(config)
    condition = {"workload": "small", "question_id": question["id"],
                 "method": "coverage", "budget": 150, "repeat": 0}
    row = run_condition(condition, workload, question, idx, edges, config, client, client.metadata())
    assert row["simulated"]
    assert row["context_tokens"] <= 150
    assert row["dependency_violations"] == 0
