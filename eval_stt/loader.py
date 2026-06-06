"""Laden und Paaren von Truth- und Hypothese-JSONs.

Erwartetes Format (wie FF Funkübung_03.json):
    {
      "audio": "FF Funkübung_03.wav",
      "model": "nvidia/parakeet-tdt-0.6b-v3",
      "duration": 31.831,
      "text": "...",
      "segments": [ {"text": "..."}, ... ]
    }

Nur das Feld "text" wird ausgewertet. Fehlt es, werden die Segment-Texte
zusammengefügt. Zeitstempel werden ignoriert.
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


def _text_from_record(rec: dict) -> str:
    if rec.get("text"):
        return str(rec["text"])
    segs = rec.get("segments") or []
    return " ".join(str(s.get("text", "")) for s in segs).strip()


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
