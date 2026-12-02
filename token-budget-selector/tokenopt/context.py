"""Context rendering and model-token enforcement without partial dependencies."""
from __future__ import annotations

from .selector import bundle


def render_fragment(fragment):
    return f"[{fragment['id']}] {fragment['heading']}\n{fragment['text']}\n\n"


def render_context(fragments, positions):
    return "".join(render_fragment(fragments[i]) for i in positions)


def estimated_cost(fragment):
    return max(1, (len(render_fragment(fragment).encode("utf-8")) + 2) // 3)


def enforce_budget(fragments, positions, edges, budget, count):
    chosen = set(positions)
    blocks = bundle(len(fragments), edges)
    # Inputs for dependency-preserving methods must already be closed.
    if any((a in chosen) != (b in chosen) for a, b in edges):
        raise ValueError("cannot enforce a dependency budget on a partial block")
    removed = []
    while True:
        ordered = sorted(chosen)
        context = render_context(fragments, ordered)
        tokens = count(context) if context else 0
        if budget is None or tokens <= budget:
            return ordered, context, tokens, removed
        block = next(b for b in reversed(blocks) if b[0] in chosen)
        chosen.difference_update(block)
        removed.append([fragments[i]["id"] for i in block])


def enforce_fragment_budget(fragments, positions, budget, count):
    """Historical top-k/MMR may break dependencies; retain that comparator behavior."""
    chosen, removed = sorted(positions), []
    while True:
        text = render_context(fragments, chosen)
        tokens = count(text) if text else 0
        if tokens <= budget:
            return chosen, text, tokens, removed
        removed.append([fragments[chosen.pop()]["id"]])
