"""Laden und Paaren von Truth- und Hypothese-JSONs.

Es werden zwei Formate unterstützt:

1. Klassisch (wie FF Funkübung_03.json) – ein Modell je Unterordner:
    {
      "audio": "FF Funkübung_03.wav",
      "model": "nvidia/parakeet-tdt-0.6b-v3",
      "duration": 31.831,
      "text": "...",
      "segments": [ {"text": "..."}, ... ]
    }

2. Pipeline-Format (STT + optionale LLM-Korrektur) – flache Dateien:
    {
      "audio": "Ausrückemeldung.wav",
      "text": "...",            # ggf. LLM-korrigierte Ausgabe
      "text_raw": "...",        # rohe STT-Ausgabe (optional)
      "stt_model": "nvidia/parakeet-tdt-0.6b-v3",
      "llm_model": "deepseek/deepseek-v4-flash",
      "stt_runtime_seconds": 1.2, "llm_runtime_seconds": 0.8,
      "stt_cost_usd": 0.0001,   "llm_cost_usd": 0.0002
    }

Aus einer Pipeline-Datei werden bis zu zwei Auswertungs-Serien abgeleitet:
die rohe STT-Ausgabe (`text_raw`) und die korrigierte Ausgabe (`text`).
Zeitstempel werden ignoriert; Laufzeit/Kosten fließen als Effizienz-Kennzahlen
in den Report ein.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Sample:
    """Eine einzelne Transkription (Truth oder Hypothese)."""

    audio: str
    text: str
    model: str = ""
    duration: float = 0.0
    source_path: Path | None = None
    raw: dict = field(default_factory=dict)
    cost_usd: float | None = None
    runtime_seconds: float | None = None


def _text_from_record(rec: dict) -> str:
    if rec.get("text"):
        return str(rec["text"])
    segs = rec.get("segments") or []
    return " ".join(str(s.get("text", "")) for s in segs).strip()


def _meta_float(rec: dict, key: str) -> float | None:
    """Liest ein numerisches Metadatenfeld; None bei fehlend/leer/ungültig."""
    v = rec.get(key)
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def sum_optional(values) -> float | None:
    """Summiert nur vorhandene (nicht-None) Werte; None, wenn keiner da ist."""
    present = [v for v in values if v is not None]
    return sum(present) if present else None


def load_json_file(path: Path) -> Sample:
    with open(path, "r", encoding="utf-8") as f:
        rec = json.load(f)
    audio = rec.get("audio") or path.stem
    return Sample(
        audio=str(audio),
        text=_text_from_record(rec),
        model=str(rec.get("model", "")),
        duration=float(rec.get("duration", 0.0) or 0.0),
        source_path=path,
        raw=rec,
    )


def _audio_key(audio: str) -> str:
    """Normalisierter Schlüssel zum Paaren (ohne Endung, klein, getrimmt)."""
    return Path(audio).stem.strip().lower()


def load_dir(path: Path) -> dict[str, Sample]:
    """Lädt alle *.json eines Ordners, indiziert nach Audio-Schlüssel."""
    path = Path(path)
    out: dict[str, Sample] = {}
    for jf in sorted(path.glob("*.json")):
        try:
            sample = load_json_file(jf)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"  [WARN] Datei übersprungen ({jf.name}): {exc}")
            continue
        out[_audio_key(sample.audio)] = sample
    return out


@dataclass
class Pair:
    audio: str
    truth: Sample
    hyp: Sample


def pair_samples(
    truth: dict[str, Sample], hyp: dict[str, Sample]
) -> tuple[list[Pair], list[str], list[str]]:
    """Paart Truth- und Hypothese-Samples über den Audio-Schlüssel.

    Rückgabe: (Paare, nur_in_truth, nur_in_hyp).
    """
    pairs: list[Pair] = []
    for key in sorted(set(truth) & set(hyp)):
        pairs.append(Pair(audio=truth[key].audio, truth=truth[key], hyp=hyp[key]))
    only_truth = sorted(set(truth) - set(hyp))
    only_hyp = sorted(set(hyp) - set(truth))
    return pairs, only_truth, only_hyp


def model_name_for_dir(path: Path, hyp: dict[str, Sample]) -> str:
    """Modellname: aus den JSONs (Feld 'model') falls einheitlich, sonst Ordner."""
    models = {s.model for s in hyp.values() if s.model}
    if len(models) == 1:
        return next(iter(models))
    return Path(path).name


def load_hyp_models(path: Path) -> dict[str, dict[str, Sample]]:
    """Lädt einen Hypothese-Ordner und leitet daraus Modell-Serien ab.

    Jede JSON-Datei kann zwei Auswertungs-Serien liefern:
      * die rohe STT-Ausgabe aus ``text_raw`` (falls vorhanden und von ``text``
        verschieden) – Label ``"<stt_model> (STT roh)"``,
      * die (ggf. LLM-korrigierte) Ausgabe aus ``text`` – Label
        ``"<stt_model> + <llm_model>"`` bzw. das ``model``-Feld oder der
        Ordnername als Rückfallebene.

    So lassen sich reine STT-Modelle und die LLM-Nachbearbeitung in einer
    Tabelle vergleichen. Laufzeit/Kosten werden je Stufe mitgeführt (roh = nur
    STT, korrigiert = STT + LLM).

    Rückgabe: ``{modell_label: {audio_key: Sample}}``.
    """
    path = Path(path)
    series: dict[str, dict[str, Sample]] = {}
    for jf in sorted(path.glob("*.json")):
        try:
            with open(jf, "r", encoding="utf-8") as f:
                rec = json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"  [WARN] Datei übersprungen ({jf.name}): {exc}")
            continue

        audio = str(rec.get("audio") or jf.stem)
        key = _audio_key(audio)
        duration = float(rec.get("duration", 0.0) or 0.0)

        stt = str(rec.get("stt_model") or "").strip()
        llm = str(rec.get("llm_model") or "").strip()
        base = str(rec.get("model") or "").strip()

        stt_cost = _meta_float(rec, "stt_cost_usd")
        llm_cost = _meta_float(rec, "llm_cost_usd")
        stt_rt = _meta_float(rec, "stt_runtime_seconds")
        llm_rt = _meta_float(rec, "llm_runtime_seconds")

        text = _text_from_record(rec)
        text_raw = str(rec.get("text_raw") or "").strip()

        # --- Haupt-/korrigierte Serie (aus `text`) ---
        if stt and llm:
            main_label = f"{stt} + {llm}"
        elif base:
            main_label = base
        elif stt:
            main_label = stt
        else:
            main_label = path.name
        main_cost = sum_optional([stt_cost, llm_cost]) if (stt or llm) else None
        main_rt = sum_optional([stt_rt, llm_rt]) if (stt or llm) else None
        series.setdefault(main_label, {})[key] = Sample(
            audio=audio, text=text, model=main_label, duration=duration,
            source_path=jf, raw=rec, cost_usd=main_cost, runtime_seconds=main_rt,
        )

        # --- Rohe STT-Serie (aus `text_raw`), nur falls sie sich unterscheidet ---
        if text_raw and text_raw != text:
            raw_label = f"{stt} (STT roh)" if stt else f"{path.name} (STT roh)"
            series.setdefault(raw_label, {})[key] = Sample(
                audio=audio, text=text_raw, model=raw_label, duration=duration,
                source_path=jf, raw=rec, cost_usd=stt_cost, runtime_seconds=stt_rt,
            )
    return series
