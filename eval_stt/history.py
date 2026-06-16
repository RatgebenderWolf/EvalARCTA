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
    "total_cost_usd", "total_runtime_seconds", "rtf",
]


def append_history(history_path: Path, run_id: str, timestamp: str,
                   aggregates: list[AggregateMetrics]) -> None:
    """Hängt die Aggregat-Kennzahlen an results/history.csv an.

    Die Datei wird vollständig neu geschrieben, damit ältere Läufe mit
    schlankerem Schema (ohne Effizienz-Spalten) automatisch migriert werden:
    fehlende Spalten werden mit Leerwerten aufgefüllt.

    Ein erneuter Lauf mit **derselben** ``run_id`` ersetzt seine bisherigen
    Zeilen (statt sie zu duplizieren).
    """
    history_path = Path(history_path)
    existing = read_history(history_path)  # alte Zeilen (ggf. ohne neue Spalten)

    # Zeilen früherer Läufe mit gleicher run_id verwerfen (Ersetzen statt Dublette)
    rows = [r for r in existing if r.get("run_id") != run_id]
    for agg in aggregates:
        row = {"run_id": run_id, "timestamp": timestamp}
        for k in HISTORY_FIELDS[2:]:
            row[k] = getattr(agg, k)
        rows.append(row)

    with open(history_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=HISTORY_FIELDS, extrasaction="ignore", restval=""
        )
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def read_history(history_path: Path) -> list[dict]:
    history_path = Path(history_path)
    if not history_path.exists():
        return []
    with open(history_path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))
