"""Audit actual local selector decisions from the completed mock pipeline.

Mock answers/tokens are excluded: only pre-API decisions on official inputs
are checked. This is algorithm correctness evidence, not Gemini quality data.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pipeline_output", type=Path)
    args = parser.parse_args()
    out = args.pipeline_output
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    rows = [json.loads(x) for x in (out / "raw.jsonl").read_text(encoding="utf-8").splitlines()]
    groups = defaultdict(list)
    for row in rows:
        if row["method"] != "full":
            groups[row["workload"], row["method"], row["budget"], row["question_id"]].append(row)
    result = []
    for (workload, method, budget, question), repetitions in sorted(groups.items()):
        assert len(repetitions) == manifest["config"]["repetitions"]
        same_order = all(r["selector_ids"] == repetitions[0]["selector_ids"] for r in repetitions)
        local_budget_ok = all(r["original_selector_cost"] <= budget for r in repetitions)
        result.append({"workload": workload, "method": method, "budget": budget,
                       "question": question, "repetitions": len(repetitions),
                       "ids_and_order_identical": same_order, "estimated_budget_ok": local_budget_ok,
                       "declared_dependencies_ok": all(r["dependency_violations"] == 0 for r in repetitions)
                           if method in ("coverage", "knapsack") else None})
    summary = {"scope": "Real local algorithm executions on official documents, extracted before mock LLM generation. No Gemini quality/token claims.",
               "pipeline_fingerprint": manifest["fingerprint"], "conditions": len(result),
               "local_decisions": sum(r["repetitions"] for r in result),
               "ordered_selection_determinism": sum(r["ids_and_order_identical"] for r in result) / len(result),
               "estimated_budget_violations": sum(not r["estimated_budget_ok"] for r in result),
               "coverage_knapsack_dependency_violations": sum(r["declared_dependencies_ok"] is False for r in result),
               "checks": result}
    assert summary["ordered_selection_determinism"] == 1
    assert summary["estimated_budget_violations"] == 0
    assert summary["coverage_knapsack_dependency_violations"] == 0
    (out / "selection_validation.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "checks"}, indent=2))


if __name__ == "__main__":
    main()
