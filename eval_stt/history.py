"""Verlaufs-Tracking über mehrere Evaluierungsläufe hinweg.

Jeder Lauf hängt seine Aggregat-Kennzahlen an results/history.csv an.
So lassen sich neue Modelle/Projektstände gegen frühere Vergleiche
plotten (Balkendiagramm über die Zeit).
"""

from __future__ import annotations

import csv
from pathlib import Path

from .metrics import AggregateMetrics

HISTORY_FIELDS = [
    "run_id", "timestamp", "model", "mode", "n_files", "n_ref_words",
    "wer", "cer", "mer", "wil", "accuracy", "precision", "recall", "f1",
    "num_accuracy", "wer_mean", "wer_std", "wer_ci_low", "wer_ci_high",
]


def append_history(history_path: Path, run_id: str, timestamp: str,
                   aggregates: list[AggregateMetrics]) -> None:
    history_path = Path(history_path)
    exists = history_path.exists()
    with open(history_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HISTORY_FIELDS)
        if not exists:
            writer.writeheader()
        for agg in aggregates:
            row = {"run_id": run_id, "timestamp": timestamp}
            for k in HISTORY_FIELDS[2:]:
                row[k] = getattr(agg, k)
            writer.writerow(row)


def read_history(history_path: Path) -> list[dict]:
    history_path = Path(history_path)
    if not history_path.exists():
        return []
    with open(history_path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))
