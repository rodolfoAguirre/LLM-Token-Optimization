"""End-to-end M3/M4 benchmark. Real and mock outputs cannot share a directory."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
import threading
import time

# Small dense TF-IDF operations are measured with one numerical-library thread.
# Set before importing NumPy through tokenopt.
for _thread_variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_thread_variable] = "1"

import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tokenopt.context import (enforce_budget, enforce_fragment_budget, estimated_cost,
                              render_context)
from tokenopt.evaluation import score_answer
from tokenopt.gemini import (APIError, GeminiClient, MockClient, SYSTEM, load_local_env,
                            user_prompt)
from tokenopt.pipeline import Index
from tokenopt.selector import (celf_select, dependency_violations, full_context,
                               knapsack_select, mmr_budget, topk_budget)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def append_json(path, value):
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(value, ensure_ascii=False) + "\n")
        file.flush()
        os.fsync(file.fileno())


def read_rows(path):
    """Recover a torn last write after a crash; reject corruption in the middle."""
    if not path.exists():
        return []
    lines = path.read_bytes().splitlines(keepends=True)
    result, offset = [], 0
    for i, line in enumerate(lines):
        try:
            row = json.loads(line)
        except (json.JSONDecodeError, UnicodeDecodeError):
            if i != len(lines) - 1:
                raise ValueError(f"Corrupt JSONL in {path.name}, line {i + 1}") from None
            with path.open("r+b") as file:
                file.truncate(offset)
            break
        result.append(row)
        offset += len(line)
    # Valid JSON at EOF without a newline must not join the next appended row.
    if lines and result and not lines[-1].endswith(b"\n"):
        with path.open("ab") as file:
            file.write(b"\n")
    return result


@contextmanager
def run_lock(out):
    lock = out / ".running.lock"
    owner = {"pid": os.getpid(), "created": psutil.Process().create_time()}
    for _ in range(2):
        try:
            with lock.open("x", encoding="utf-8") as file:
                json.dump(owner, file)
            break
        except FileExistsError:
            old = json.loads(lock.read_text())
            try:
                alive = psutil.Process(old["pid"]).create_time() == old["created"]
            except psutil.NoSuchProcess:
                alive = False
            if alive:
                raise ValueError("Another benchmark is writing this output directory") from None
            lock.unlink()
    else:
        raise ValueError("Could not acquire benchmark lock")
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


class MemorySampler:
    def __enter__(self):
        self.process = psutil.Process()
        self.start = self.peak = self.process.memory_info().rss
        self.stop = threading.Event()
        def sample():
            while not self.stop.wait(0.01):
                self.peak = max(self.peak, self.process.memory_info().rss)
        self.thread = threading.Thread(target=sample, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.peak = max(self.peak, self.process.memory_info().rss)
        self.stop.set()
        self.thread.join()


def environment():
    try:
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        revision = None
    return {"timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "python": sys.version, "platform": platform.platform(),
            "processor": platform.processor(), "logical_cpus": psutil.cpu_count(),
            "physical_cpus": psutil.cpu_count(logical=False),
            "local_ram_bytes": psutil.virtual_memory().total,
            "packages": {name: importlib.metadata.version(name) for name in ("numpy", "matplotlib", "psutil", "pytest")},
            "git_revision": revision, "server_memory": "unobservable",
            "numerical_threads": {name: os.environ.get(name) for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")},
            "execution": "sequential, warm shared TF-IDF index; setup measured separately"}


def source_hashes():
    paths = sorted((ROOT / "tokenopt").glob("*.py")) + [Path(__file__), ROOT / "experiments/prepare_data.py"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def planned_conditions(workload, questions, config):
    rows = []
    for question in questions:
        for repeat in range(config["repetitions"]):
            for method in config["methods"]:
                for budget in ([None] if method == "full" else config["budgets"]):
                    rows.append({"workload": workload["id"], "question_id": question["id"],
                                 "method": method, "budget": budget, "repeat": repeat})
    random.Random(2038).shuffle(rows)
    return rows


def estimate_cost(usage, pricing):
    cached = usage.get("cachedContentTokenCount", 0)
    return ((usage["promptTokenCount"] - cached) * pricing["input_per_million"] +
            cached * pricing["cached_input_per_million"] +
            (usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)) * pricing["output_per_million"]) / 1e6


def run_condition(condition, workload, question, idx, edges, config, client, metadata):
    fragments = workload["fragments"]
    with MemorySampler() as memory:
        start = time.perf_counter()
        retrieval_start = start
        if condition["method"] == "full":
            pool = list(range(len(fragments)))
            original = pool.copy()
            selector_ms = retrieval_ms = 0.0
            selection_meta = {"unoptimized": True}
        else:
            inst, pool = idx.instance(question["question"], condition["budget"], m=config["candidate_pool"])
            retrieval_ms = 1000 * (time.perf_counter() - retrieval_start)
            select_start = time.perf_counter()
            methods = {"coverage": lambda i: celf_select(i, m=None),
                       "knapsack": knapsack_select, "top-k": topk_budget,
                       "MMR": lambda i: mmr_budget(i, config["mmr_lambda"])}
            selection = methods[condition["method"]](inst)
            selector_ms = 1000 * (time.perf_counter() - select_start)
            selection_meta = selection.meta
            original = [pool[i] for i in selection.fragments]
            assert selection.cost <= condition["budget"]
        policy = enforce_fragment_budget if condition["method"] in ("top-k", "MMR") else enforce_budget
        verify_start = time.perf_counter()
        if policy is enforce_budget:
            selected, context, context_tokens, removed = policy(fragments, original, edges, condition["budget"], client.count)
        else:
            selected, context, context_tokens, removed = policy(fragments, original, condition["budget"], client.count)
        prompt_tokens_checked = client.count(user_prompt(question["question"], context), system=True)
        if prompt_tokens_checked + config["generation"]["maxOutputTokens"] > metadata["inputTokenLimit"]:
            raise ValueError("Prompt plus reserved output exceeds advertised model limit")
        verification_ms = 1000 * (time.perf_counter() - verify_start)
        llm_start = time.perf_counter()
        extra = {"reference": question} if client.simulated else {}
        answer = client.generate(question["question"], context, **extra)
        llm_ms = 1000 * (time.perf_counter() - llm_start)
        total_ms = 1000 * (time.perf_counter() - start)
    selected_set = set(selected)
    broken = sum((a in selected_set) != (b in selected_set) for a, b in edges)
    if condition["method"] in ("coverage", "knapsack"):
        assert broken == 0
    rubric = score_answer(answer.text, question)
    return {**condition, "simulated": client.simulated,
            "selector_ids": [fragments[i]["id"] for i in original],
            "selected_ids": [fragments[i]["id"] for i in selected],
            "pool_ids": [fragments[i]["id"] for i in pool],
            "context_sha256": hashlib.sha256(context.encode()).hexdigest(),
            "context_tokens": context_tokens,
            "token_count_source": "SIMULATED estimate" if client.simulated else "Gemini countTokens and usageMetadata",
            "selector_cost": sum(int(idx.costs[i]) for i in selected),
            "original_selector_cost": sum(int(idx.costs[i]) for i in original),
            "budget_repair_blocks": removed, "dependency_violations": broken,
            "prompt_tokens_checked": prompt_tokens_checked,
            "answer": answer.text, "usage": answer.usage,
            "model_version": answer.model_version, "finish_reason": answer.finish_reason,
            "response_id": answer.response_id,
            "selector_ms": selector_ms, "retrieval_ms": retrieval_ms,
            "verification_ms": verification_ms, "llm_ms": llm_ms, "total_ms": total_ms,
            "rss_start_bytes": memory.start, "rss_peak_bytes": memory.peak,
            "rss_delta_bytes": memory.peak - memory.start,
            "estimated_cost_usd": None if client.simulated else estimate_cost(answer.usage, config["pricing"]),
            "selection_meta": selection_meta, **rubric}


def execute(args):
    config = json.loads(args.config.read_text(encoding="utf-8"))
    if config["repetitions"] < 3:
        raise ValueError("At least three repetitions are required")
    if set(config["methods"]) != {"full", "knapsack", "coverage", "top-k", "MMR"}:
        raise ValueError("All five comparison methods are required")
    dataset = json.loads((ROOT / "data/workloads.json").read_text(encoding="utf-8"))
    questions = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    identity = {"config": config, "dataset_sha256": digest(dataset),
                "questions_sha256": digest(questions), "source_files": source_hashes(),
                "provider": args.provider, "system_prompt": SYSTEM,
                "question_filter": args.questions, "workload_filter": args.workloads}
    fingerprint = digest(identity)
    with run_lock(out):
        manifest_path = out / "manifest.json"
        if manifest_path.exists():
            if json.loads(manifest_path.read_text(encoding="utf-8"))["fingerprint"] != fingerprint:
                raise ValueError("Configuration, dataset or code changed. Use a new output directory.")
        else:
            manifest_path.write_text(json.dumps({"fingerprint": fingerprint, **identity,
                                                "created_utc": datetime.now(timezone.utc).isoformat()}, indent=2) + "\n", encoding="utf-8")
        rows = read_rows(out / "raw.jsonl")
        done = {row["run_id"] for row in rows}
        if len(done) != len(rows):
            raise ValueError("Duplicate successful run IDs in raw results")
        # API failures are independent append-only events, not successful results.
        active = {}
        def event(info):
            append_json(out / "errors.jsonl", {"timestamp_utc": datetime.now(timezone.utc).isoformat(), **active, **info})
        load_local_env(ROOT / ".env")
        load_local_env(ROOT.parent / ".env")
        client = (MockClient if args.provider == "mock" else GeminiClient)(config, event)
        try:
            metadata = client.metadata()
        except APIError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        session = {"session_id": datetime.now(timezone.utc).isoformat(),
                   "environment": environment(), "model_metadata": metadata,
                   "effective_generation_request": config["generation"],
                   "sampling_defaults": "provider-managed; unexposed values unknown",
                   "capability_verification": "mock fixture" if client.simulated else "getModel verified methods and limits; generation acceptance checked per successful response"}
        append_json(out / "sessions.jsonl", session)
        cache_path = out / "token_counts.json"
        if not client.simulated and cache_path.exists():
            client.count_cache.update(json.loads(cache_path.read_text()))
        if args.preflight:
            print("Preflight OK:", metadata.get("name"), "credential loaded; no answer generation")
            return 0
        selected_questions = [q for q in questions["questions"] if not args.questions or q["id"] in args.questions]
        selected_workloads = [w for w in dataset["workloads"] if not args.workloads or w["id"] in args.workloads]
        if not selected_questions or not selected_workloads:
            raise ValueError("Question/workload filters match no records")
        completed, failures, consecutive_failures = 0, 0, 0
        for workload in selected_workloads:
            fragments = workload["fragments"]
            positions = {fragment["id"]: i for i, fragment in enumerate(fragments)}
            edges = [(positions[a], positions[b]) for a, b in workload["edges"]]
            build_start = time.perf_counter()
            idx = Index([f["text"] for f in fragments], edges,
                        dim=config["tfidf_dimensions"], costs=[estimated_cost(f) for f in fragments])
            build_ms = 1000 * (time.perf_counter() - build_start)
            full_text = render_context(fragments, list(range(len(fragments))))
            try:
                full_tokens = client.count(full_text)
            except APIError as exc:
                print(str(exc), file=sys.stderr)
                failures += 1
                continue
            append_json(out / "workload_sizes.jsonl", {
                "session_id": session["session_id"], "workload": workload["id"],
                "sections": len(workload["sections"]), "fragments": len(fragments),
                "rendered_characters": len(full_text), "rendered_utf8_bytes": len(full_text.encode()),
                "selector_cost": int(idx.costs.sum()), "full_context_tokens": full_tokens,
                "token_source": "SIMULATED" if client.simulated else "Gemini countTokens",
                "index_build_ms": build_ms, "rss_after_index_bytes": psutil.Process().memory_info().rss})
            question_map = {q["id"]: q for q in selected_questions}
            for condition in planned_conditions(workload, selected_questions, config):
                run_id = digest({"experiment": fingerprint, **condition})
                if run_id in done:
                    continue
                if args.max_runs is not None and completed >= args.max_runs:
                    break
                active.clear()
                active.update({"run_id": run_id, **condition})
                try:
                    row = run_condition(condition, workload, question_map[condition["question_id"]], idx, edges, config, client, metadata)
                    row.update({"run_id": run_id, "session_id": session["session_id"],
                                "timestamp_utc": datetime.now(timezone.utc).isoformat()})
                    append_json(out / "raw.jsonl", row)
                    done.add(run_id)
                    completed += 1
                    consecutive_failures = 0
                    if completed % 10 == 0 or not client.simulated:
                        print(f"completed={len(done)} {condition['workload']} {condition['method']} B={condition['budget']} q={condition['question_id']} rep={condition['repeat']}", flush=True)
                except APIError as exc:
                    failures += 1
                    consecutive_failures += 1
                    event({"operation": exc.operation, "http_status": exc.status, "condition_failed": True})
                    print(str(exc), file=sys.stderr, flush=True)
                    if not exc.retryable or exc.status in (400, 401, 403, 404) or exc.status is None or consecutive_failures >= 3:
                        print("Stopped on API failure; successful results are resumable.", file=sys.stderr)
                        return 2
                finally:
                    if not client.simulated:
                        cache_path.write_text(json.dumps(client.count_cache), encoding="utf-8")
            del idx
            if args.max_runs is not None and completed >= args.max_runs:
                break
        print(f"Finished invocation: {completed} new successes, {failures} failures. Resume with the same command.")
        return 2 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("gemini", "mock"), required=True)
    parser.add_argument("--config", type=Path, default=ROOT / "config/benchmark.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-runs", type=int, help="Bound this invocation; subsequent calls resume")
    parser.add_argument("--questions", nargs="+")
    parser.add_argument("--workloads", nargs="+")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    try:
        return execute(args)
    except (ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
