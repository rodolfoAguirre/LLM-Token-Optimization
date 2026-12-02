"""Versioned lexical fact rubric; no reference answer is sent to Gemini."""
from __future__ import annotations

import itertools
import re
import unicodedata


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).lower().split())


def score_answer(answer, question):
    text = normalize(answer)
    states = []
    evidence = []
    for fact in question["facts"]:
        contradictions = [p for p in fact.get("contradictions", []) if re.search(p, text)]
        matches = [any(re.search(p, text) for p in alternatives)
                   for alternatives in fact["all_of"]]
        state = -1 if contradictions else int(all(matches))
        states.append(state)
        evidence.append({"fact": fact["id"], "state": state,
                         "groups_matched": matches, "contradictions": contradictions})
    abstention = bool(re.search(r"insufficient context|not enough information|context does not (?:provide|specify|state)|cannot (?:determine|answer)|information is (?:missing|insufficient)", text))
    return {"accuracy": float(all(s == 1 for s in states) and not abstention),
            "completeness": sum(s == 1 for s in states) / len(states),
            "fact_states": states, "abstention": abstention,
            "rubric_evidence": evidence}


def consistency(vectors):
    """Pairwise ternary agreement, distinct from correctness."""
    if len(vectors) < 2:
        return None
    return sum(sum(a == b for a, b in zip(x, y)) / len(x)
               for x, y in itertools.combinations(vectors, 2)) / (len(vectors) * (len(vectors) - 1) / 2)
