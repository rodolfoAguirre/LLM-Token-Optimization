"""Measure full context sizes with countTokens, without generating answers."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tokenopt.context import render_context
from tokenopt.gemini import APIError, GeminiClient, load_local_env


def main():
    config = json.loads((ROOT / "config/benchmark.json").read_text(encoding="utf-8"))
    dataset = json.loads((ROOT / "data/workloads.json").read_text(encoding="utf-8"))
    load_local_env(ROOT / ".env")
    load_local_env(ROOT.parent / ".env")
    events = []
    client = GeminiClient(config, events.append)
    metadata = client.metadata()
    existing = ROOT / "results/gemini-final/token_counts.json"
    if existing.exists():
        client.count_cache.update(json.loads(existing.read_text(encoding="utf-8")))
    rows = []
    for workload in dataset["workloads"]:
        fragments = workload["fragments"]
        context = render_context(fragments, range(len(fragments)))
        rows.append({"workload": workload["id"], "fragments": len(fragments),
                     "context_sha256": hashlib.sha256(context.encode()).hexdigest(),
                     "gemini_countTokens": client.count(context)})
    result = {"timestamp_utc": datetime.now(timezone.utc).isoformat(),
              "source": "Real Gemini countTokens; no answer generation, no prompt usageMetadata",
              "model": config["model"], "model_metadata": metadata,
              "sizes": rows, "errors": events,
              "limitation": "These context counts do not replace generated-answer promptTokenCount for savings or quality evaluation."}
    (ROOT / "results/document_tokens_gemini.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (APIError, ValueError) as exc:
        raise SystemExit(str(exc)) from None
