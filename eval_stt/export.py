"""Flacher Master-Export als eine CSV-Datei für die Auswertung in Excel.

Erzeugt eine Zeile je (Modell × Audio × Modus × Stufe) mit getrennten Spalten
für ``stt_model`` und ``llm_model``, allen Kennzahlen sowie Kosten und Laufzeit.
Damit lassen sich in Excel (Pivot-Tabellen, Filter) beliebige Auswertungen
machen, ohne das Tool anzupassen.

Die Spalten sind in ``docs/csv-spalten.md`` ausführlich beschrieben (inkl.
Formeln). Diese Liste hier ist die maßgebliche Spaltenreihenfolge.
"""

from __future__ import annotations

import csv
from pathlib import Path

from .csv_format import DELIMITER

# Maßgebliche Spaltenreihenfolge der Master-CSV.
MASTER_COLUMNS = [
    "run_id",
    "timestamp",
    "mode",
    "stufe",
    "stt_model",
    "llm_model",
    "experiment_id",
    "scenario",
    "cast",
    "variant",
    "channel",
    "audio",
    "duration_s",
    "n_ref",
    "n_hyp",
    "hits",
    "substitutions",
    "deletions",
    "insertions",
    "wer",
    "cer",
    "mer",
    "wil",
    "wip",
    "accuracy",
    "precision",
    "recall",
    "f1",
    "num_ref",
    "num_hits",
    "num_accuracy",
    "stt_cost_usd",
    "llm_cost_usd",
    "cost_usd_total",
    "stt_runtime_s",
    "llm_runtime_s",
    "runtime_s_total",
    "rtf",
]


def _f(v) -> str:
    """Formatiert Zahlen für CSV; leer bei None/NaN.

    Dezimaltrennzeichen ist das Komma (deutsches Excel).
    """
    if v is None:
        return ""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    if f != f:  # NaN
        return ""
    # ganze Zahlen ohne Nachkomma, sonst kompakt mit bis zu 6 Stellen
    if f == int(f):
        return str(int(f))
    return f"{f:.6f}".rstrip("0").rstrip(".").replace(".", ",")


def _raw_float(rec: dict, key: str):
    v = rec.get(key)
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def master_row(run_id: str, timestamp: str, model: str, mode: str,
               pair, metric) -> dict:
    """Baut eine Master-Zeile aus einem Paar und seinen Kennzahlen.

    ``pair`` ist ein loader.Pair (mit .truth/.hyp Samples), ``metric`` ein
    metrics.PairMetrics. Stufe, Modelle und Faktoren kommen aus dem Sample
    (``hyp.stage`` usw.); fehlen sie, wird die Stufe aus dem Label ``model``
    abgeleitet.
    """
    hyp = pair.hyp
    rec = hyp.raw or {}
    if hyp.stage:
        stufe = hyp.stage
        stt_model = hyp.stt_model
        llm_model = hyp.llm_model
        stt_cost, llm_cost = hyp.stt_cost_usd, hyp.llm_cost_usd
        stt_rt, llm_rt = hyp.stt_runtime_seconds, hyp.llm_runtime_seconds
    else:  # Sample ohne Stufen-Angabe (von Hand gebaut): aus dem Label ableiten
        is_raw = model.endswith("(STT roh)")
        stufe = "asr" if is_raw else "llm_kb"
        stt_model = str(rec.get("stt_model") or "").strip()
        llm_model = "" if is_raw else str(rec.get("llm_model") or "").strip()
        stt_cost = _raw_float(rec, "stt_cost_usd")
        llm_cost = None if is_raw else _raw_float(rec, "llm_cost_usd")
        stt_rt = _raw_float(rec, "stt_runtime_seconds")
        llm_rt = None if is_raw else _raw_float(rec, "llm_runtime_seconds")

    factors = hyp.factors or pair.truth.factors
    fd = factors.as_dict() if factors else {}

    duration = hyp.duration or pair.truth.duration or 0.0

    # Summen: der Loader hat cost_usd/runtime_seconds je Stufe korrekt gesetzt
    # (asr = nur STT, llm/llm_kb = STT + LLM).
    cost_total = hyp.cost_usd
    runtime_total = hyp.runtime_seconds
    rtf = (runtime_total / duration) if (runtime_total and duration) else None

    return {
        "run_id": run_id,
        "timestamp": timestamp,
        "mode": mode,
        "stufe": stufe,
        "stt_model": stt_model,
        "llm_model": llm_model,
        "experiment_id": hyp.experiment_id,
        "scenario": fd.get("scenario", ""),
        "cast": fd.get("cast", ""),
        "variant": fd.get("variant", ""),
        "channel": fd.get("channel", ""),
        "audio": metric.audio,
        "duration_s": _f(duration),
        "n_ref": _f(metric.n_ref),
        "n_hyp": _f(metric.n_hyp),
        "hits": _f(metric.hits),
        "substitutions": _f(metric.substitutions),
        "deletions": _f(metric.deletions),
        "insertions": _f(metric.insertions),
        "wer": _f(metric.wer),
        "cer": _f(metric.cer),
        "mer": _f(metric.mer),
        "wil": _f(metric.wil),
        "wip": _f(metric.wip),
        "accuracy": _f(metric.accuracy),
        "precision": _f(metric.precision),
        "recall": _f(metric.recall),
        "f1": _f(metric.f1),
        "num_ref": _f(metric.num_ref),
        "num_hits": _f(metric.num_hits),
        "num_accuracy": _f(metric.num_accuracy),
        "stt_cost_usd": _f(stt_cost),
        "llm_cost_usd": _f(llm_cost),
        "cost_usd_total": _f(cost_total),
        "stt_runtime_s": _f(stt_rt),
        "llm_runtime_s": _f(llm_rt),
        "runtime_s_total": _f(runtime_total),
        "rtf": _f(rtf),
    }


def write_master_csv(path: Path, rows: list[dict]) -> None:
    """Schreibt die Master-CSV für deutsches Excel.

    UTF-8 mit BOM (Umlaute), Semikolon als Spaltentrenner und Komma als
    Dezimaltrennzeichen. Die Zahlenwerte sind bereits über :func:`_f` mit Komma
    formatiert; hier wird nur der Spaltentrenner gesetzt.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=MASTER_COLUMNS, extrasaction="ignore",
            delimiter=DELIMITER,
        )
        w.writeheader()
        for r in rows:
            w.writerow(r)
