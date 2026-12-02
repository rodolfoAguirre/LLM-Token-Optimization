"""Build fixed workloads from the public-domain 2025 CFR, without synthetic padding."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
URL = "https://www.govinfo.gov/bulkdata/CFR/2025/title-36/CFR-2025-title36-vol1.xml"


def build(source: Path):
    raw = source.read_bytes()
    tree = ET.fromstring(raw)
    part = next(p for p in tree.iter("PART") if p.findtext("EAR") == "Pt. 2")
    fragments, sections = [], []
    paragraph_ids = {}
    edges = []
    for section in part.findall("SECTION"):
        number = re.search(r"2\.\d+", section.findtext("SECTNO", "")).group()
        title = " ".join(section.findtext("SUBJECT", "").split())
        sections.append(number)
        letter, parent, numbered, number_text, roman_text = "", "", "", "", ""
        for pi, p in enumerate(section.findall("P")):
            text = " ".join("".join(p.itertext()).split())
            label = re.match(r"\(([a-z]+|[A-Z]|\d+)\)", text)
            token = label[1] if label else ""
            inherited = ""
            is_roman = bool(token and re.fullmatch(r"[ivx]+", token) and numbered
                            and not (len(token) == 1 and len(letter) == 1 and ord(token) == ord(letter) + 1))
            if token.isdigit():
                numbered, number_text, roman_text = token, text, ""
                paragraph, inherited = letter + token, parent + " "
            elif is_roman:
                paragraph = letter + numbered + token
                inherited, roman_text = parent + " " + number_text + " ", text
            elif token.isupper():
                paragraph = letter + numbered + token
                inherited = parent + " " + number_text + " " + roman_text + " "
            elif token:
                letter, parent, numbered, number_text, roman_text = token, text, "", "", ""
                paragraph = letter
            else:
                paragraph = f"p{pi}"
            # Split complete sentences only. All sentences in one original
            # paragraph form one dependency block (no partial rule/exception).
            sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
            ids = []
            for si, sentence in enumerate(sentences):
                fid = f"{number}:{paragraph}:p{pi}s{si}"
                # Include source paragraph position to disambiguate continuations.
                fragments.append({"id": fid, "section": number,
                                  "paragraph": paragraph, "heading": f"36 CFR {number} {title}",
                                  "text": inherited + sentence,
                                  "source": f"https://www.govinfo.gov/content/pkg/CFR-2025-title36-vol1/xhtml/CFR-2025-title36-vol1.html"})
                ids.append(fid)
            paragraph_ids[f"{number}:{paragraph}"] = ids
            edges.extend([[ids[0], fid] for fid in ids[1:]])
    # Manually annotated cross-paragraph dependencies: permission plus closure;
    # ordinary pet restrictions plus explicit official-duty exception.
    cross = [("2.13:a1", "2.13:c"), ("2.15:a1", "2.15:f")]
    for left, right in cross:
        edges.append([paragraph_ids[left][0], paragraph_ids[right][0]])
    required = {"2.10", "2.13", "2.15"}
    medium = required | {"2.1", "2.2", "2.3", "2.11", "2.12", "2.14", "2.16", "2.17", "2.18"}
    workloads = []
    for name, selected in [("small", required), ("medium", medium), ("large", set(sections))]:
        frags = [f for f in fragments if f["section"] in selected]
        identifiers = {f["id"] for f in frags}
        workloads.append({"id": name, "sections": [s for s in sections if s in selected],
                          "fragments": frags,
                          "edges": [e for e in edges if set(e) <= identifiers]})
    dataset = {"schema_version": 1, "source_url": URL,
               "source_sha256": hashlib.sha256(raw).hexdigest(),
               "edition": "36 CFR, revised July 1 2025, Part 2",
               "license": "US federal regulatory text, public domain; no seals/images reproduced",
               "workloads": workloads}
    (ROOT / "data/workloads.json").write_text(json.dumps(dataset, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Built", [(w["id"], len(w["fragments"]), len(w["sections"])) for w in workloads])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    source = ROOT / "data/sources/CFR-2025-title36-vol1.xml"
    if args.download:
        source.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as response:
            source.write_bytes(response.read())
    build(source)
