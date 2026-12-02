"""Answer one question from a fixed real workload, using the final system."""
import argparse
import json
from pathlib import Path

from benchmark import ROOT, run_condition
from tokenopt.context import estimated_cost
from tokenopt.gemini import APIError, GeminiClient, load_local_env
from tokenopt.pipeline import Index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--workload", choices=("small", "medium", "large"), default="small")
    parser.add_argument("--method", choices=("coverage", "knapsack", "full", "top-k", "MMR"), default="coverage")
    parser.add_argument("--budget", type=int, default=600)
    args = parser.parse_args()
    load_local_env(ROOT / ".env")
    load_local_env(ROOT.parent / ".env")
    config = json.loads((ROOT / "config/benchmark.json").read_text(encoding="utf-8"))
    dataset = json.loads((ROOT / "data/workloads.json").read_text(encoding="utf-8"))
    workload = next(w for w in dataset["workloads"] if w["id"] == args.workload)
    positions = {f["id"]: i for i, f in enumerate(workload["fragments"])}
    edges = [(positions[a], positions[b]) for a, b in workload["edges"]]
    idx = Index([f["text"] for f in workload["fragments"]], edges,
                costs=[estimated_cost(f) for f in workload["fragments"]])
    client = GeminiClient(config)
    # No reference facts are supplied for arbitrary questions. The synthetic
    # rubric below is only a container required by the common execution code;
    # scores from this interactive invocation are not experimental observations.
    question = {"id": "interactive", "question": args.question,
                "facts": [{"id": "unscored", "all_of": [["(?!)"]]}]}
    row = run_condition({"workload": args.workload, "question_id": "interactive",
                         "method": args.method, "budget": None if args.method == "full" else args.budget,
                         "repeat": 0}, workload, question, idx, edges, config, client, client.metadata())
    print(row["answer"])
    print(json.dumps({k: row[k] for k in ("selected_ids", "context_tokens", "usage", "model_version", "total_ms")}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (APIError, ValueError) as exc:
        raise SystemExit(str(exc)) from None
