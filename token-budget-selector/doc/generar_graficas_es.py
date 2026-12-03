"""Create Spanish figures for the explanatory guide from frozen real results."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/pdf/graficas"
OUT.mkdir(parents=True, exist_ok=True)
A = json.loads((ROOT / "token-budget-selector/results/gemini-final/aggregate.json").read_text(encoding="utf-8"))
assert A["complete_run"] and not A["simulated"] and A["completed"] == 1053
G = A["groups"]
METHODS = ["full", "knapsack", "coverage", "top-k", "MMR"]
NAMES = {"full": "Documento completo", "knapsack": "Mochila 0/1", "coverage": "Cobertura (CELF)", "top-k": "Top-k", "MMR": "MMR"}
COLORS = {"full": "#555555", "knapsack": "#DF8B00", "coverage": "#0072B2", "top-k": "#008A68", "MMR": "#B967A0"}
SIZES = ["small", "medium", "large"]
LABELS = ["Pequeño", "Mediano", "Grande"]
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11,
                     "axes.titlesize": 12, "axes.labelsize": 11, "legend.fontsize": 10,
                     "svg.fonttype": "none", "pdf.fonttype": 42})


def group(w, m, budget=600):
    return next(g for g in G if g["workload"] == w and g["method"] == m and g["budget"] == (None if m == "full" else budget))


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=220, facecolor="white")
    plt.close(fig)


fig, axes = plt.subplots(3, 1, figsize=(7, 6.7), sharex=True, sharey=True)
for ax, w, label in zip(axes, SIZES, LABELS):
    for m in METHODS[1:]:
        values = [group(w, m, b) for b in (150, 300, 600)]
        ax.errorbar([150, 300, 600], [100*g["completeness"]["mean"] for g in values],
                    yerr=[100*g["completeness"]["sd"] for g in values],
                    color=COLORS[m], label=NAMES[m], marker="o", capsize=2, lw=1.6)
    ax.axhline(100*group(w, "full")["completeness"]["mean"], color=COLORS["full"], linestyle="--", label=NAMES["full"])
    ax.set_title(label, loc="left", pad=3)
    ax.set_ylim(-5, 108)
    ax.set_yticks([0, 50, 100])
    ax.set_ylabel("Completitud (%)")
    ax.grid(alpha=.2)
axes[-1].set_xlabel("Presupuesto del contexto (tokens)")
axes[-1].set_xticks([150, 300, 600])
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(.5, 1.015))
fig.subplots_adjust(top=.88, bottom=.09, left=.12, right=.98, hspace=.36)
save(fig, "calidad_por_presupuesto_es")

fig, ax = plt.subplots(figsize=(7, 3.35))
x = np.arange(3)
for i, m in enumerate(METHODS):
    ys = [group(w, m)["input_tokens"]["mean"] for w in SIZES]
    bars = ax.bar(x + (i-2)*.15, ys, width=.145, color=COLORS[m], label=NAMES[m])
    for bar, y in zip(bars, ys):
        ax.text(bar.get_x()+bar.get_width()/2, y*1.08, f"{y:,.0f}".replace(",", " "), ha="center", va="bottom", fontsize=8.5, rotation=90)
ax.set_yscale("log")
ax.set_ylim(300, 110000)
ax.set_yticks([500, 1000, 10000, 100000], ["500", "1 000", "10 000", "100 000"])
ax.set_xticks(x, LABELS)
ax.set_ylabel("Tokens de entrada (escala logarítmica)")
ax.grid(axis="y", alpha=.2)
ax.set_axisbelow(True)
fig.legend(loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(.5, 1.015))
fig.subplots_adjust(top=.78, bottom=.12, left=.13, right=.98)
save(fig, "tokens_entrada_es")

fig, axes = plt.subplots(2, 1, figsize=(7, 5.0), sharex=True)
for m in METHODS:
    values = [group(w, m) for w in SIZES]
    for ax, field, scale, label in [(axes[0], "total_ms", .001, "Tiempo total (s)"),
                                     (axes[1], "rss_peak_bytes", 1/2**20, "RSS local máxima (MiB)")]:
        ax.errorbar(x, [g[field]["mean"]*scale for g in values],
                    yerr=[g[field]["sd"]*scale for g in values], label=NAMES[m], color=COLORS[m], marker="o", capsize=3, lw=1.5)
        ax.set_ylabel(label)
        ax.grid(alpha=.2)
for ax in axes:
    ax.set_ylim(bottom=0)
axes[-1].set_xticks(x, LABELS)
axes[-1].set_xlabel("Tamaño del documento")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(.5, 1.015))
fig.subplots_adjust(top=.84, bottom=.10, left=.13, right=.98, hspace=.18)
save(fig, "recursos_es")

fig, ax = plt.subplots(figsize=(7, 2.65))
for i, m in enumerate(METHODS[1:]):
    values = [group(w, m) for w in SIZES]
    ax.bar(x+(i-1.5)*.19, [g["selector_ms"]["mean"] for g in values], width=.18,
           color=COLORS[m], label=NAMES[m])
ax.set_xticks(x, LABELS)
ax.set_ylabel("Tiempo de selección (ms)")
ax.set_ylim(bottom=0)
ax.grid(axis="y", alpha=.2)
ax.set_axisbelow(True)
fig.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(.5, 1.035))
fig.subplots_adjust(top=.75, bottom=.12, left=.11, right=.98)
save(fig, "tiempo_selector_es")
print(f"4 gráficas en español: {OUT}")
