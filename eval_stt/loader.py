"""Laden und Paaren von Truth- und Hypothese-JSONs.

Es werden zwei Formate unterstützt:

1. Klassisch – ein Modell je Unterordner:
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
die rohe STT-Ausgabe (`text_raw`, Stufe ``asr``) und die korrigierte Ausgabe
(`text`, Stufe ``llm_kb`` – ARCTA hatte die Wissensbasis damals immer an).
Zeitstempel werden ignoriert; Laufzeit/Kosten fließen als Effizienz-Kennzahlen
in den Report ein.

3. Format-Version 2 (ab EvalARCTA 0.2.0, siehe docs/hypothesen-format.md):
   eine Datei je Audio mit allen drei Stufen unter ``outputs.asr``,
   ``outputs.llm`` und ``outputs.llm_kb``.

Referenzen (Truth) können zusätzlich direkt aus dem Export des Aufnahme-Tools
gelesen werden (``labels.json``, siehe :func:`load_labels_json`).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .design import STAGE_LABELS, STAGES, Factors, factors_from_record, parse_factors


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
    # Ab 0.2.0: Angaben zum Versuchsdesign (leer, wenn unbekannt)
    stage: str = ""                 # asr | llm | llm_kb
    stt_model: str = ""
    llm_model: str = ""
    stt_cost_usd: float | None = None
    llm_cost_usd: float | None = None
    stt_runtime_seconds: float | None = None
    llm_runtime_seconds: float | None = None
    experiment_id: str = ""
    factors: Factors | None = None
    warnings: list = field(default_factory=list)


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


def load_labels_json(path: Path) -> list[Sample]:
    """Lädt eine ``labels.json`` aus dem Export des Aufnahme-Tools.

    Die Datei beschreibt *eine* Aufnahme (Szenario × Besetzung × Variante) mit
    zwei zeitgleichen Spuren (Mikrofon und Funk). Beide Spuren teilen sich die
    Referenz; es entsteht daher je Spur ein Sample mit identischem Text.
    Der Text ist die Folge aller ``segments[].text`` in Export-Reihenfolge.
    """
    path = Path(path)
    with open(path, "r", encoding="utf-8") as f:
        rec = json.load(f)
    segs = rec.get("segments") or []
    text = " ".join(str(s.get("text", "")).strip() for s in segs).strip()
    audio_info = rec.get("audio") or {}
    duration = float(audio_info.get("duration_s", 0.0) or 0.0)
    out: list[Sample] = []
    for channel in ("mic", "sdr"):
        name = audio_info.get(channel)
        if not name:
            continue
        out.append(Sample(
            audio=str(name), text=text, duration=duration, source_path=path,
            raw=rec, factors=parse_factors(str(name)),
        ))
    return out


def load_dir(path: Path) -> dict[str, Sample]:
    """Lädt Referenzen, indiziert nach Audio-Schlüssel.

    * alle ``*.json`` direkt im Ordner (bisheriges Truth-Format) und
    * alle ``labels.json`` in Unterordnern (Export des Aufnahme-Tools, z. B.
      ``export/<szenario>/<besetzung>/<variante>/labels.json``).
    """
    path = Path(path)
    out: dict[str, Sample] = {}
    for jf in sorted(path.glob("*.json")):
        if jf.name == "labels.json":
            continue
        try:
            sample = load_json_file(jf)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"  [WARN] Datei übersprungen ({jf.name}): {exc}")
            continue
        sample.factors = parse_factors(sample.audio)
        out[_audio_key(sample.audio)] = sample
    for lf in sorted(path.rglob("labels.json")):
        try:
            samples = load_labels_json(lf)
        except (json.JSONDecodeError, OSError, AttributeError) as exc:
            print(f"  [WARN] Datei übersprungen ({lf}): {exc}")
            continue
        for sample in samples:
            key = _audio_key(sample.audio)
            if key in out:
                print(f"  [WARN] Referenz doppelt, behalte die erste: {sample.audio} ({lf})")
                continue
            out[key] = sample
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

    Format 2 (``format_version: 2``): je vorhandener Stufe eine Serie –
    ``asr``, ``llm`` und ``llm_kb`` (siehe :func:`_samples_from_v2`).

    Älteres Format: Jede JSON-Datei kann zwei Auswertungs-Serien liefern:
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

        if rec.get("format_version") == 2:
            for label, sample in _samples_from_v2(rec, jf):
                if key in series.get(label, {}):
                    print(f"  [WARN] {label}: {audio} doppelt, behalte {jf.name}")
                series.setdefault(label, {})[key] = sample
            continue

        duration = float(rec.get("duration", 0.0) or 0.0)
        factors = parse_factors(audio)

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
        # ARCTA hat vor Format-Version 2 die Wissensbasis immer im Prompt
        # gehabt; die korrigierte Ausgabe entspricht daher der Stufe llm_kb.
        series.setdefault(main_label, {})[key] = Sample(
            audio=audio, text=text, model=main_label, duration=duration,
            source_path=jf, raw=rec, cost_usd=main_cost, runtime_seconds=main_rt,
            stage="llm_kb" if llm else "asr", stt_model=stt or base,
            llm_model=llm, stt_cost_usd=stt_cost, llm_cost_usd=llm_cost if llm else None,
            stt_runtime_seconds=stt_rt, llm_runtime_seconds=llm_rt if llm else None,
            factors=factors,
        )

        # --- Rohe STT-Serie (aus `text_raw`), nur falls sie sich unterscheidet ---
        if text_raw and text_raw != text:
            raw_label = f"{stt} (STT roh)" if stt else f"{path.name} (STT roh)"
            series.setdefault(raw_label, {})[key] = Sample(
                audio=audio, text=text_raw, model=raw_label, duration=duration,
                source_path=jf, raw=rec, cost_usd=stt_cost, runtime_seconds=stt_rt,
                stage="asr", stt_model=stt, stt_cost_usd=stt_cost,
                stt_runtime_seconds=stt_rt, factors=factors,
            )
    return series


def stage_label(stt: str, llm: str, stage: str) -> str:
    """Serien-Label für Format 2, z. B. ``whisper + qwen | LLM+KB``."""
    name = stt if stage == "asr" or not llm else f"{stt} + {llm}"
    return f"{name or '?'} | {STAGE_LABELS.get(stage, stage)}"


def _samples_from_v2(rec: dict, jf: Path) -> list[tuple[str, Sample]]:
    """Leitet aus einer Datei im Format 2 je vorhandener Stufe ein Sample ab."""
    audio = str(rec.get("audio") or jf.stem)
    stt_block = rec.get("stt") or {}
    llm_block = rec.get("llm") or {}
    stt = str(stt_block.get("model") or "").strip()
    llm = str(llm_block.get("model") or "").strip()
    stt_cost = _meta_float(stt_block, "cost_usd")
    stt_rt = _meta_float(stt_block, "runtime_seconds")
    duration = float(rec.get("audio_duration_s", 0.0) or 0.0)
    factors, fwarn = factors_from_record(audio, rec.get("factors"))
    outputs = rec.get("outputs") or {}

    result: list[tuple[str, Sample]] = []
    for stage in STAGES:
        out = outputs.get(stage)
        if not isinstance(out, dict):
            continue
        text = _text_from_record(out)
        is_llm = stage != "asr"
        llm_cost = _meta_float(out, "cost_usd") if is_llm else None
        llm_rt = _meta_float(out, "runtime_seconds") if is_llm else None
        label = stage_label(stt, llm, stage)
        result.append((label, Sample(
            audio=audio, text=text, model=label, duration=duration,
            source_path=jf, raw=rec,
            cost_usd=sum_optional([stt_cost, llm_cost]),
            runtime_seconds=sum_optional([stt_rt, llm_rt]),
            stage=stage, stt_model=stt, llm_model=llm if is_llm else "",
            stt_cost_usd=stt_cost, llm_cost_usd=llm_cost,
            stt_runtime_seconds=stt_rt, llm_runtime_seconds=llm_rt,
            experiment_id=str(rec.get("experiment_id") or ""),
            factors=factors, warnings=[fwarn] if fwarn else [],
        )))
    return result
