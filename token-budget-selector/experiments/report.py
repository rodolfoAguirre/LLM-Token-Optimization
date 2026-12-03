"""Aggregate raw observations, audit thresholds, export poster tables and figures."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tokenopt.evaluation import consistency


def load_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def stats(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    return {"mean": statistics.mean(values),
            "sd": statistics.stdev(values) if len(values) > 1 else 0.0,
            "median": statistics.median(values),
            "p95": values[min(len(values) - 1, int(.95 * len(values)))]}


def determinism(rows, field):
    grouped = defaultdict(dict)
    for row in rows:
        grouped[row["question_id"]][row["repeat"]] = row[field]
    comparisons = [float(ids == reps[0]) for reps in grouped.values() if 0 in reps
                   for rep, ids in reps.items() if rep != 0]
    return statistics.mean(comparisons) if comparisons else None


def aggregate(rows, baseline, config, expected_questions):
    full = {(r["question_id"], r["repeat"]): r for r in baseline}
    pairs = [(r, full[(r["question_id"], r["repeat"])]) for r in rows
             if (r["question_id"], r["repeat"]) in full]
    result = {"n": len(rows), "expected_n": expected_questions * config["repetitions"],
              "paired_n": len(pairs), "unique_questions": len({r["question_id"] for r in rows})}
    for field in ("accuracy", "completeness", "context_tokens", "selector_cost", "selector_ms",
                  "retrieval_ms", "verification_ms", "llm_ms", "total_ms", "rss_peak_bytes", "rss_delta_bytes", "estimated_cost_usd"):
        result[field] = stats([r[field] for r in rows])
    result["api_backoff_ms"] = stats([r.get("api_backoff_ms", 0) for r in rows])
    result["total_without_api_backoff_ms"] = stats([max(0, r["total_ms"] - r.get("api_backoff_ms", 0)) for r in rows])
    result["input_tokens"] = stats([r["usage"]["promptTokenCount"] for r in rows])
    result["output_tokens"] = stats([r["usage"].get("candidatesTokenCount", 0) for r in rows])
    result["thinking_tokens"] = stats([r["usage"].get("thoughtsTokenCount", 0) for r in rows])
    result["selector_determinism"] = determinism(rows, "selector_ids")
    result["context_determinism"] = determinism(rows, "selected_ids")
    by_question = defaultdict(list)
    for row in rows:
        by_question[row["question_id"]].append(row["fact_states"])
    agreements = [consistency(v) for v in by_question.values() if len(v) >= 2]
    result["fact_consistency"] = statistics.mean(agreements) if agreements else None
    result["context_budget_violations"] = sum(r["budget"] is not None and r["context_tokens"] > r["budget"] for r in rows)
    result["broken_dependency_answers"] = sum(r["dependency_violations"] > 0 for r in rows)
    result["budget_repairs"] = sum(bool(r["budget_repair_blocks"]) for r in rows)
    result["non_stop_answers"] = sum(r["finish_reason"] != "STOP" for r in rows)
    result["throughput_answers_s"] = 1000 * len(rows) / sum(r["total_ms"] for r in rows) if rows else None
    result["paired_input_saving"] = (1 - sum(r["usage"]["promptTokenCount"] for r, _ in pairs) /
                                     sum(b["usage"]["promptTokenCount"] for _, b in pairs)) if pairs else None
    result["paired_accuracy_drop"] = statistics.mean(b["accuracy"] - r["accuracy"] for r, b in pairs) if pairs else None
    result["paired_completeness_drop"] = statistics.mean(b["completeness"] - r["completeness"] for r, b in pairs) if pairs else None
    result["paired_speedup"] = sum(b["total_ms"] for _, b in pairs) / sum(r["total_ms"] for r, _ in pairs) if pairs else None
    result["paired_speedup_without_api_backoff"] = (
        sum(max(0, b["total_ms"] - b.get("api_backoff_ms", 0)) for _, b in pairs) /
        max(1e-9, sum(max(0, r["total_ms"] - r.get("api_backoff_ms", 0)) for r, _ in pairs))) if pairs else None
    thresholds = config["thresholds"]
    checks = {
        "input_saving": (result["paired_input_saving"], thresholds["input_saving_min"], ">="),
        "accuracy": (result["paired_accuracy_drop"], thresholds["accuracy_drop_max"], "<="),
        "completeness": (result["paired_completeness_drop"], thresholds["completeness_drop_max"], "<="),
        "fact_consistency": (result["fact_consistency"], thresholds["fact_consistency_min"], ">="),
        "selector_determinism": (result["selector_determinism"], thresholds["selection_determinism_min"], ">=")}
    complete = len(rows) == result["expected_n"] == len(pairs)
    for v in by_question.values():
        complete = complete and len(v) == config["repetitions"]
    simulated = any(r["simulated"] for r in rows)
    result["thresholds"] = {}
    for name, (value, limit, operation) in checks.items():
        diagnostic = None if value is None else (value >= limit - 1e-12 if operation == ">=" else value <= limit + 1e-12)
        status = "SIMULATED_ONLY" if simulated else "PENDING" if not complete or value is None else "PASS" if diagnostic else "FAIL"
        result["thresholds"][name] = {"status": status, "value": value, "limit": limit,
                                       "operator": operation, "diagnostic_pass": diagnostic}
    result["complete_condition"] = complete
    return result


def apply_reviews(rows, path):
    reviews = load_jsonl(path)
    mapping = {r["run_id"]: r for r in rows}
    applied = 0
    for review in reviews:
        if review["run_id"] not in mapping:
            continue
        row = mapping[review["run_id"]]
        states = review["fact_states"]
        if len(states) != len(row["fact_states"]) or any(s not in (-1, 0, 1) for s in states):
            raise ValueError("Invalid manual fact states")
        row.setdefault("automatic_score", {k: row[k] for k in ("fact_states", "accuracy", "completeness")})
        row["fact_states"] = states
        row["completeness"] = sum(s == 1 for s in states) / len(states)
        row["accuracy"] = float(all(s == 1 for s in states) and not review["unsupported_claim"] and not row["abstention"])
        applied += 1
    return {"file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None,
            "reviews_applied": applied, "procedure": "Source-checked human/agent audit; raw automatic scores retained. Unreviewed answers use lexical rubric."}


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]) if rows else ["no_observations"])
        writer.writeheader()
        writer.writerows(rows)


def export_figure(fig, stem):
    for extension in ("png", "pdf", "svg"):
        path = stem.with_suffix("." + extension)
        fig.savefig(path, dpi=200)
        if extension == "svg":
            # Matplotlib path data contains optional trailing spaces. Removing
            # them keeps generated files clean in Git without changing geometry.
            lines = path.read_text(encoding="utf-8").splitlines()
            path.write_text("\n".join(line.rstrip() for line in lines) + "\n",
                            encoding="utf-8", newline="\n")


def figures(out, groups, simulated, primary, completed, expected):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "svg.fonttype": "none", "pdf.fonttype": 42})
    label = "SIMULATION — NOT GEMINI RESULTS" if simulated else "Gemini 3.5 Flash-Lite — observed results"
    if completed != expected:
        label += f" — PARTIAL ({completed}/{expected})"
    colors = {"full": "#555555", "knapsack": "#e69f00", "coverage": "#0072b2", "top-k": "#009e73", "MMR": "#cc79a7"}
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, workload in zip(axes, ["small", "medium", "large"]):
        for method, color in colors.items():
            data = sorted([g for g in groups if g["workload"] == workload and g["method"] == method and g["budget"] is not None], key=lambda g: g["budget"])
            if not data:
                continue
            ax.errorbar([g["budget"] for g in data], [100*g["completeness"]["mean"] for g in data],
                        yerr=[100*g["completeness"]["sd"] for g in data], marker="o", capsize=3, color=color, label=method)
        full = next((g for g in groups if g["workload"] == workload and g["method"] == "full"), None)
        if full:
            ax.axhline(100*full["completeness"]["mean"], color=colors["full"], linestyle="--", label="full")
        ax.set(title=workload, xlabel="Context budget (model tokens)", ylim=(-5, 105), xticks=[150, 300, 600])
        ax.grid(alpha=.2)
        if not any(g["workload"] == workload for g in groups):
            ax.text(.5, .5, "No completed answers", transform=ax.transAxes,
                    ha="center", va="center", color="#555555")
    axes[0].set_ylabel("Required facts recovered (%) ± sample SD")
    legend_axis = next((ax for ax in reversed(axes) if ax.get_legend_handles_labels()[0]), None)
    if legend_axis is not None:
        legend_axis.legend(fontsize=8, loc="lower right")
    fig.suptitle(label)
    fig.tight_layout()
    export_figure(fig, out / "quality_by_budget")
    plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    for method, color in colors.items():
        data = sorted([g for g in groups if g["method"] == method and g["budget"] == (None if method == "full" else primary)], key=lambda g: ["small", "medium", "large"].index(g["workload"]))
        if not data:
            continue
        for ax, field, title in zip(axes, ["input_tokens", "total_ms", "rss_peak_bytes"], ["Gemini input tokens", "Total latency (ms)", "Local peak RSS (MiB)"]):
            scale = 1/2**20 if field == "rss_peak_bytes" else 1
            ax.errorbar([g["workload"] for g in data], [scale*g[field]["mean"] for g in data],
                        yerr=[scale*g[field]["sd"] for g in data], marker="o", capsize=3, color=color, label=method)
            ax.set(ylabel=title, xlabel=f"Document size (B={primary})")
            ax.grid(alpha=.2)
    # Keep autoscaling active until every method and its error bars are drawn.
    for ax in axes:
        ax.set_ylim(bottom=0)
    if axes[-1].get_legend_handles_labels()[0]:
        axes[-1].legend(fontsize=8)
    fig.suptitle(label)
    fig.tight_layout()
    export_figure(fig, out / "resources_by_size")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reviews", type=Path, default=ROOT / "data/manual_reviews.jsonl")
    args = parser.parse_args()
    out = args.output.resolve()
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    rows = load_jsonl(out / "raw.jsonl")
    if not rows:
        raise ValueError("No successful observations to report")
    if len({r["run_id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate successful observations")
    simulated = manifest["provider"] == "mock"
    if any(r["simulated"] != simulated for r in rows):
        raise ValueError("Mixed real and simulated results")
    review_info = apply_reviews(rows, args.reviews)
    config = manifest["config"]
    errors = load_jsonl(out / "errors.jsonl")
    sessions = load_jsonl(out / "sessions.jsonl")
    latest_session = sessions[-1]["session_id"] if sessions else ""
    # An error stops being the current blocker after a later saved success.
    error_cutoff = max(latest_session, max(r["timestamp_utc"] for r in rows))
    blocking_error = next((e for e in reversed(errors) if
                           e["timestamp_utc"] >= error_cutoff and
                           (e.get("condition_failed") or e.get("retryable") is False)), None)
    daily_quota = next((e for e in reversed(errors) if e.get("retryable") is False and
                        e["timestamp_utc"] >= error_cutoff and any("perday" in q.lower().replace("_", "")
                        for q in e.get("quota_ids", []))), None)
    events_by_run = defaultdict(list)
    for event in errors:
        if "run_id" in event:
            events_by_run[event["run_id"]].append(event)
    for row in rows:
        # Filter by session and completion time to exclude failed earlier invocations.
        # Recovered API attempts each sleep after their recorded error event.
        recovered = [e for e in events_by_run[row["run_id"]] if "attempt" in e and
                     row["session_id"] <= e["timestamp_utc"] <= row["timestamp_utc"]]
        row["api_backoff_ms"] = 1000 * sum(min(60, max(0, e.get("retry_after_seconds")
            if e.get("retry_after_seconds") is not None else config["api"]["backoff_seconds"] * 2 ** (e["attempt"] - 1))) for e in recovered)
    questions = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))["questions"]
    question_types = {q["id"]: q["type"] for q in questions}
    expected_questions = len(manifest["question_filter"] or questions)
    expected_workloads = manifest["workload_filter"] or ["small", "medium", "large"]
    expected_n = len(expected_workloads) * expected_questions * config["repetitions"] * (1 + (len(config["methods"]) - 1) * len(config["budgets"]))
    groups, type_groups, table, type_table = [], [], [], []
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["workload"], row["method"], row["budget"]].append(row)
    for workload in expected_workloads:
        baseline = grouped.get((workload, "full", None), [])
        for method in config["methods"]:
            for budget in ([None] if method == "full" else config["budgets"]):
                group_rows = grouped.get((workload, method, budget), [])
                result = aggregate(group_rows, baseline, config, expected_questions)
                result.update({"workload": workload, "method": method, "budget": budget})
                groups.append(result)
                table.append({"provider": manifest["provider"], "workload": workload, "method": method,
                              "budget": budget, "n": result["n"],
                              **{field: (result[field]["mean"] if result[field] else None) for field in
                                 ("accuracy", "completeness", "input_tokens", "output_tokens", "selector_ms", "total_ms", "api_backoff_ms", "total_without_api_backoff_ms", "rss_peak_bytes", "estimated_cost_usd")},
                              **{k: result[k] for k in ("fact_consistency", "selector_determinism", "context_determinism", "paired_input_saving", "paired_accuracy_drop", "paired_completeness_drop", "paired_speedup", "paired_speedup_without_api_backoff", "throughput_answers_s", "broken_dependency_answers")},
                              **{f"threshold_{name}": check["status"] for name, check in result["thresholds"].items()}})
                for qtype in sorted(set(question_types.values())):
                    subset = [r for r in group_rows if question_types[r["question_id"]] == qtype]
                    if subset:
                        type_table.append({"workload": workload, "method": method, "budget": budget,
                                           "question_type": qtype, "n": len(subset),
                                           "accuracy": statistics.mean(r["accuracy"] for r in subset),
                                           "completeness": statistics.mean(r["completeness"] for r in subset)})
    summary = {"simulated": simulated, "completed": len(rows), "expected": expected_n,
               "report_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "complete_run": len(rows) == expected_n, "model_versions": sorted({r["model_version"] or "not-exposed" for r in rows}),
               "metadata_versions": sorted({s["model_metadata"].get("version", "not-exposed") for s in load_jsonl(out / "sessions.jsonl")}),
               "total_estimated_cost_usd": None if simulated else sum(r["estimated_cost_usd"] for r in rows),
               "total_usage": {k: sum(r["usage"].get(k, 0) for r in rows) for k in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount", "cachedContentTokenCount")},
               "api_error_events": len(errors), "manual_review": review_info, "groups": groups,
               "local_interruptions": load_jsonl(out / "interruptions.jsonl"),
               "session_notes": load_jsonl(out / "session_notes.jsonl"),
               "api_diagnostics": load_jsonl(out / "api_diagnostics.jsonl"),
               "blocking_api_error": blocking_error if len(rows) < expected_n else None,
               "blocked_by_daily_quota": daily_quota if len(rows) < expected_n else None,
               "quality_interpretation": "Lexical rubric plus logged audit; unreviewed unsupported claims may escape detection. No population-wide quality guarantee.",
               "failure_cost": "Unknown when provider did not return usage; failures excluded from completed-answer latency and estimated cost."}
    (out / "aggregate.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    write_csv(out / "poster_table.csv", table)
    write_csv(out / "poster_primary.csv", [r for r in table if r["budget"] in (None, config["primary_budget"])])
    write_csv(out / "question_types.csv", type_table)
    tag = "SIMULACIÓN: no representa resultados experimentales" if simulated else "Resultados reales de Gemini"
    lines = [f"# {tag}", "", f"Respuestas: {len(rows)}/{expected_n}. Versiones: {', '.join(summary['model_versions'])}.",
             f"Versión en getModel: {', '.join(summary['metadata_versions'])}. Costo estándar estimado (no factura): {summary['total_estimated_cost_usd']} USD.",
             f"Eventos de error API: {len(errors)}. Revisiones registradas aplicadas: {review_info['reviews_applied']}.", "",
             "Umbrales fijados antes de correr; B=600 es la condición principal. Los resultados parciales no reciben PASS.", "",
             "| Tamaño | Método | B | n | Exactitud % | Completitud % | Ahorro entrada % | Consistencia % | Determinismo % | Umbrales (ahorro/exact./compl./consist./determ.) |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    if summary["blocked_by_daily_quota"]:
        lines[2:2] = [f"**Corrida incompleta por cuota diaria de generación HTTP 429. Faltan {expected_n-len(rows)} respuestas.** Identificador: {', '.join(daily_quota['quota_ids'])}. Reanudar con la misma orden después de restablecer o ampliar la cuota; no se repiten éxitos guardados.", ""]
    elif summary["blocking_api_error"]:
        status = blocking_error.get("http_status", "desconocido")
        detail = ("Gemini devuelve PERMISSION_DENIED; el mensaje no identifica la causa concreta. Revisar acceso de la clave/proyecto antes de reanudar."
                  if status == 403 else "Resolver el error registrado antes de reanudar.")
        lines[2:2] = [f"**Corrida incompleta tras error de API HTTP {status}. Faltan {expected_n-len(rows)} respuestas.** {detail} Se conservan los éxitos guardados y no se repiten al reanudar.", ""]
    def pct(value):
        return "—" if value is None else f"{100*value:.1f}"
    for g in groups:
        values = "/".join(c["status"] for c in g["thresholds"].values())
        lines.append(f"| {g['workload']} | {g['method']} | {g['budget'] or 'full'} | {g['n']} | {pct(g['accuracy']['mean'] if g['accuracy'] else None)} | {pct(g['completeness']['mean'] if g['completeness'] else None)} | {pct(g['paired_input_saving'])} | {pct(g['fact_consistency'])} | {pct(g['selector_determinism'])} | {values} |")
    lines.extend(["", "La variabilidad (DE muestral, mediana y p95), recursos, speedup y throughput están en aggregate.json y poster_table.csv.",
                  "La memoria es RSS local muestreada cada 10 ms; no mide memoria del servidor. Las latencias totales incluyen verificaciones de tokens; el índice es caliente y su construcción se registra aparte.",
                  "Los límites de la API afectan latencia y throughput. Se publica api_backoff_ms y speedup también sin esas esperas registradas; ninguna de las dos comparaciones demuestra por sí sola aceleración causal del algoritmo.",
                  "Top-k y MMR conservan su comportamiento de M1 y pueden romper dependencias; consulte broken_dependency_answers.",
                  "La consistencia también cuenta omisiones repetidas: evalúese junto a exactitud y completitud.",
                  "Costos: estimación con tarifa estándar versionada; puede haber uso facturado en fallas sin metadatos. No se imputan tokens reales a una simulación.",
                  "Cambios de credencial, cuando existen, se registran sin secretos en session_notes.jsonl. El proyecto y su nivel de facturación no son observables por el benchmark; los límites, la latencia y el caché pueden variar entre sesiones.",
                  "Las barras muestran DE entre preguntas y repeticiones, no intervalos de confianza independientes.",
                  "", "![Calidad por presupuesto](quality_by_budget.png)", "", "![Recursos por tamaño](resources_by_size.png)"])
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    discussion = [f"# Discusión — {tag}", "",
                  "Las decisiones del selector y las respuestas de Gemini se evalúan por separado. Los umbrales permanecen fijados; una condición que falla no se retunea dentro de este experimento.", ""]
    for g in groups:
        if g["method"] != "coverage" or g["budget"] != config["primary_budget"]:
            continue
        if not g["complete_condition"]:
            discussion.append(f"{g['workload']}: condición principal pendiente ({g['n']}/{g['expected_n']}); no hay conclusión de cumplimiento para este tamaño.")
            continue
        all_pass = all(c["status"] == "PASS" for c in g["thresholds"].values())
        conclusion = "sin conclusión experimental: simulación" if simulated else "cumple todos los umbrales" if all_pass else "no cumple todos los umbrales"
        discussion.append(f"{g['workload']}, B={config['primary_budget']}, n={g['n']}: ahorro de entrada {pct(g['paired_input_saving'])}%; caída de exactitud {pct(g['paired_accuracy_drop'])} puntos porcentuales; caída de completitud {pct(g['paired_completeness_drop'])} puntos; acuerdo de hechos {pct(g['fact_consistency'])}%; determinismo {pct(g['selector_determinism'])}%. Resultado: {conclusion}.")
        missing = Counter(r["question_id"] for r in rows if r["workload"] == g["workload"] and
                          r["method"] == "coverage" and r["budget"] == config["primary_budget"] and r["completeness"] < 1)
        if missing:
            discussion.append("Preguntas con hechos omitidos o contradichos: " + ", ".join(f"{q} ({n} respuestas)" for q, n in sorted(missing.items())) + ". Consultar respuestas y estados originales en raw.jsonl y correcciones en el log de auditoría.")
    discussion.extend(["", "El cierre del grafo garantiza conservar sólo las dependencias anotadas; no garantiza recuperar cada hecho requerido por una pregunta. La cobertura léxica puede gastar el presupuesto en texto relacionado y omitir un inciso necesario. La consistencia alta puede reflejar la misma omisión en todas las repeticiones.",
        "Knapsack optimiza relevancia aditiva y puede favorecer redundancia; cobertura descuenta ganancias repetidas. Top-k y MMR tienen una restricción distinta sobre dependencias, conservada explícitamente desde M1. Comparar calidad junto con sus violaciones y costos reales, no sólo la función objetivo.",
        "Las esperas de cuota y la red impiden atribuir el speedup extremo de la latencia total al selector. Se publican medidas con y sin backoff, tiempos del algoritmo y construcción del índice por separado. RSS incluye memoria basal local y no informa sobre el servidor.",
        "El conjunto pequeño y anidado, la rúbrica léxica y la auditoría parcial por agente limitan generalización y validez semántica. Las coincidencias dentro de abstenciones pueden requerir corrección registrada; no se afirma revisión humana independiente.",
        "Próximos experimentos, con protocolo nuevo: costos por tokenizer de bloques para aprovechar B, anotación más amplia de dependencias operativas, dependencias dirigidas y relevancia semántica/aspectos de pregunta. No se incorporan los hechos gold al selector ni se ajustan los umbrales para borrar un FAIL actual."])
    (out / "DISCUSSION.md").write_text("\n\n".join(discussion) + "\n", encoding="utf-8")
    figures(out, [g for g in groups if g["n"]], simulated, config["primary_budget"], len(rows), expected_n)
    print(tag, f"{len(rows)}/{expected_n}; reports written to {out}")


if __name__ == "__main__":
    main()
