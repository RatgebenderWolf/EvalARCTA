"""Balkendiagramme als PNG für den aktuellen Lauf und den Verlauf.

Erzeugt:
  * wer_vergleich.png        – WER je Modell (aktueller Lauf, je Modus)
  * kennzahlen_vergleich.png – WER/CER/Accuracy/Zahlen-Acc je Modell
  * verlauf_wer.png          – WER je Modell über alle bisherigen Läufe
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # kein Display nötig
import matplotlib.pyplot as plt  # noqa: E402

from .metrics import AggregateMetrics  # noqa: E402

_COLORS = plt.get_cmap("tab10")


def _short(name: str, n: int = 24) -> str:
    return name if len(name) <= n else "…" + name[-(n - 1):]


def plot_wer_comparison(aggregates: list[AggregateMetrics], out_path: Path,
                        mode: str) -> None:
    """WER je Modell für einen Modus, mit 95%-CI als Fehlerbalken."""
    aggs = [a for a in aggregates if a.mode == mode]
    if not aggs:
        return
    aggs = sorted(aggs, key=lambda a: a.wer)
    labels = [_short(a.model) for a in aggs]
    wers = [a.wer * 100 for a in aggs]
    lo = [(a.wer - a.wer_ci_low) * 100 if a.wer_ci_low == a.wer_ci_low else 0 for a in aggs]
    hi = [(a.wer_ci_high - a.wer) * 100 if a.wer_ci_high == a.wer_ci_high else 0 for a in aggs]

    fig, ax = plt.subplots(figsize=(max(6, len(aggs) * 1.6), 5))
    bars = ax.bar(labels, wers, yerr=[lo, hi], capsize=5,
                  color=[_COLORS(i % 10) for i in range(len(aggs))])
    ax.set_ylabel("WER [%]  (niedriger = besser)")
    ax.set_title(f"Word Error Rate je Modell – Modus: {mode}")
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.grid(axis="y", alpha=0.3)
    plt.xticks(rotation=20, ha="right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_metrics_overview(aggregates: list[AggregateMetrics], out_path: Path,
                          mode: str) -> None:
    """Gruppiertes Balkendiagramm mehrerer Kennzahlen je Modell."""
    aggs = [a for a in aggregates if a.mode == mode]
    if not aggs:
        return
    aggs = sorted(aggs, key=lambda a: a.wer)
    labels = [_short(a.model, 18) for a in aggs]
    metrics = {
        "WER": [a.wer * 100 for a in aggs],
        "CER": [a.cer * 100 for a in aggs],
        "1-Acc (Fehler)": [(1 - a.accuracy) * 100 for a in aggs],
        "Zahlen-Fehler": [
            (1 - a.num_accuracy) * 100 if a.num_accuracy == a.num_accuracy else 0
            for a in aggs
        ],
    }
    n_groups = len(aggs)
    n_metrics = len(metrics)
    width = 0.8 / n_metrics
    x = range(n_groups)

    fig, ax = plt.subplots(figsize=(max(7, n_groups * 2.0), 5))
    for i, (name, vals) in enumerate(metrics.items()):
        offsets = [xi + (i - (n_metrics - 1) / 2) * width for xi in x]
        ax.bar(offsets, vals, width=width, label=name, color=_COLORS(i % 10))
    ax.set_ylabel("Fehler [%]  (niedriger = besser)")
    ax.set_title(f"Kennzahlen-Vergleich je Modell – Modus: {mode}")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_history(history_rows: list[dict], out_path: Path, mode: str) -> None:
    """WER je Modell über alle bisherigen Läufe (gruppiert nach Lauf)."""
    rows = [r for r in history_rows if r.get("mode") == mode]
    if not rows:
        return

    # Läufe (chronologisch) und Modelle sammeln
    run_ids = sorted({r["run_id"] for r in rows})
    models = sorted({r["model"] for r in rows})
    # Wert-Lookup
    lut: dict[tuple[str, str], float] = {}
    for r in rows:
        try:
            lut[(r["run_id"], r["model"])] = float(r["wer"]) * 100
        except (ValueError, KeyError):
            continue

    n_runs = len(run_ids)
    n_models = len(models)
    width = 0.8 / max(n_models, 1)
    x = range(n_runs)

    fig, ax = plt.subplots(figsize=(max(7, n_runs * 1.6 + n_models), 5))
    for i, model in enumerate(models):
        vals = [lut.get((run, model), float("nan")) for run in run_ids]
        offsets = [xi + (i - (n_models - 1) / 2) * width for xi in x]
        ax.bar(offsets, vals, width=width, label=_short(model, 18),
               color=_COLORS(i % 10))
    ax.set_ylabel("WER [%]  (niedriger = besser)")
    ax.set_title(f"WER-Verlauf über Läufe – Modus: {mode}")
    ax.set_xticks(list(x))
    ax.set_xticklabels(run_ids, rotation=25, ha="right", fontsize=8)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
