import copy
import json
from pathlib import Path
import subprocess
import sys
import urllib.error
import io

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from report import aggregate
from tokenopt.gemini import APIError, GeminiClient


def observations():
    return [{"question_id": "q", "repeat": i, "simulated": False, "budget": 600,
             "accuracy": 1., "completeness": 1., "fact_states": [1],
             "selector_ids": ["a"], "selected_ids": ["a"], "context_tokens": 200,
             "selector_cost": 230, "selector_ms": 1., "retrieval_ms": 2.,
             "verification_ms": 3., "llm_ms": 4., "total_ms": 10.,
             "rss_peak_bytes": 1000, "rss_delta_bytes": 100, "estimated_cost_usd": .001,
             "usage": {"promptTokenCount": 300, "candidatesTokenCount": 30},
             "budget_repair_blocks": [], "dependency_violations": 0, "finish_reason": "STOP"}
            for i in range(3)]


def test_thresholds_pending_until_all_pairs_exist():
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    rows = observations()
    assert all(c["status"] == "PENDING" for c in aggregate(rows[:2], rows, config, 1)["thresholds"].values())
    full = copy.deepcopy(rows)
    for row in full:
        row["usage"]["promptTokenCount"] = 1000
    assert all(c["status"] == "PASS" for c in aggregate(rows, full, config, 1)["thresholds"].values())
    rows[1]["accuracy"] = 0
    result = aggregate(rows, full, config, 1)
    assert result["thresholds"]["accuracy"]["status"] == "FAIL"
    assert result["thresholds"]["completeness"]["status"] == "PASS"


def test_simulations_never_pass_experimental_thresholds():
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    rows = observations()
    for row in rows:
        row["simulated"] = True
    result = aggregate(rows, rows, config, 1)
    assert all(c["status"] == "SIMULATED_ONLY" for c in result["thresholds"].values())


def test_cli_resumes_without_duplicates_and_rejects_config_change(tmp_path):
    command = [sys.executable, str(ROOT / "experiments/benchmark.py"), "--provider", "mock",
               "--output", str(tmp_path), "--questions", "fires-unattended", "--workloads", "small", "--max-runs", "2"]
    for _ in range(2):
        assert subprocess.run(command, capture_output=True).returncode == 0
    rows = [json.loads(line) for line in (tmp_path / "raw.jsonl").read_text().splitlines()]
    assert len(rows) == len({r["run_id"] for r in rows}) == 4
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    config["primary_budget"] = 300
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(config))
    result = subprocess.run(command + ["--config", str(changed)], capture_output=True)
    assert result.returncode == 2
    assert b"changed" in result.stderr


def test_daily_quota_is_not_retried_or_leaked(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "TEST-SECRET")
    config = json.loads((ROOT / "config/benchmark.json").read_text())
    events = []
    body = {"error": {"message": "TEST-SECRET", "details": [
        {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [
            {"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier", "subject": "PRIVATE-PROJECT"}]}]}}
    def fail(request, **kwargs):
        raise urllib.error.HTTPError(request.full_url, 429, "TEST-SECRET", None, io.BytesIO(json.dumps(body).encode()))
    monkeypatch.setattr("urllib.request.urlopen", fail)
    with pytest.raises(APIError) as error:
        GeminiClient(config, events.append).metadata()
    assert not error.value.retryable
    assert len(events) == 1
    assert "TEST-SECRET" not in json.dumps(events)
    assert "PRIVATE-PROJECT" not in json.dumps(events)
