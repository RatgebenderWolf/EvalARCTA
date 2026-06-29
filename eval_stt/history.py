"""Verlaufs-Tracking über mehrere Evaluierungsläufe hinweg.

Jeder Lauf hängt seine Aggregat-Kennzahlen an results/history.csv an.
So lassen sich neue Modelle/Projektstände gegen frühere Vergleiche
plotten (Balkendiagramm über die Zeit).
"""

from __future__ import annotations

from pathlib import Path

from .csv_format import read_rows, write_csv
from .metrics import AggregateMetrics

HISTORY_FIELDS = [
    "run_id", "timestamp", "model", "mode", "n_files", "n_ref_words",
    "wer", "cer", "mer", "wil", "accuracy", "precision", "recall", "f1",
    "num_accuracy", "wer_mean", "wer_std", "wer_ci_low", "wer_ci_high",
    "total_cost_usd", "total_runtime_seconds", "rtf",
]

# Textspalten (alle übrigen Felder sind Zahlen und nutzen das Dezimalkomma).
_TEXT_FIELDS = {"run_id", "timestamp", "model", "mode"}
_NUMERIC_FIELDS = [c for c in HISTORY_FIELDS if c not in _TEXT_FIELDS]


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

    # Zeilen früherer Läufe mit gleicher run_id verwerfen (Ersetzen statt Dublette).
    # Eingelesene Zahlen früherer Läufe (evtl. noch mit Dezimalpunkt) auf das
    # deutsche Komma-Format umstellen, damit die Datei einheitlich bleibt.
    rows = [_to_de_row(r) for r in existing if r.get("run_id") != run_id]
    for agg in aggregates:
        row = {"run_id": run_id, "timestamp": timestamp}
        for k in HISTORY_FIELDS[2:]:
            row[k] = getattr(agg, k)
        rows.append(row)

    # write_csv stellt float-Werte auf Dezimalkomma um; bereits als Text
    # vorliegende Zahlen wurden oben über _to_de_row migriert.
    write_csv(history_path, HISTORY_FIELDS, rows,
              extrasaction="ignore", restval="")


def _to_de_row(row: dict) -> dict:
    """Stellt die Zahlenfelder einer eingelesenen Zeile auf Dezimalkomma um."""
    out = dict(row)
    for k in _NUMERIC_FIELDS:
        v = out.get(k)
        if isinstance(v, str):
            out[k] = v.replace(".", ",")
    return out


def read_history(history_path: Path) -> list[dict]:
    # Trenner wird automatisch erkannt, damit auch ältere, mit Komma getrennte
    # Verlaufsdateien noch gelesen werden können.
    return read_rows(history_path)
