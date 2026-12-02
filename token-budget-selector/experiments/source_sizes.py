"""Compare original section text with the rendered context actually benchmarked."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tokenopt.context import estimated_cost, render_context


def main():
    dataset = json.loads((ROOT / "data/workloads.json").read_text(encoding="utf-8"))
    raw = (ROOT / "data/sources/CFR-2025-title36-vol1.xml").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == dataset["source_sha256"]
    tree = ET.fromstring(raw)
    part = next(p for p in tree.iter("PART") if p.findtext("EAR") == "Pt. 2")
    source_sections = {}
    for section in part.findall("SECTION"):
        number = re.search(r"2\.\d+", section.findtext("SECTNO", "")).group()
        source_sections[number] = "\n".join(" ".join("".join(p.itertext()).split())
                                             for p in section.findall("P"))
    rows = []
    for workload in dataset["workloads"]:
        original = "\n".join(source_sections[s] for s in workload["sections"])
        fragments = workload["fragments"]
        rendered = render_context(fragments, range(len(fragments)))
        rows.append({"workload": workload["id"], "sections": len(workload["sections"]),
                     "fragments": len(fragments), "original_paragraph_characters": len(original),
                     "original_paragraph_utf8_bytes": len(original.encode()),
                     "original_whitespace_words": len(original.split()),
                     "rendered_context_characters": len(rendered),
                     "rendered_context_utf8_bytes": len(rendered.encode()),
                     "selector_estimated_full_cost": sum(estimated_cost(f) for f in fragments)})
    out = ROOT / "results"
    (out / "document_sizes.json").write_text(json.dumps({"source_sha256": dataset["source_sha256"],
        "note": "Original normalized paragraphs exclude repeated inherited headers. Rendered context includes IDs, headings, separators and inherited conditions. Gemini counts are recorded separately in each run's workload_sizes.jsonl.",
        "sizes": rows}, indent=2) + "\n", encoding="utf-8")
    with (out / "document_sizes.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
