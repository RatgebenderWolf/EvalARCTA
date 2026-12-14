"""Versuchsdesign der Masterarbeit: Faktoren und Stufen.

Jede Audiodatei aus dem Export des Aufnahme-Tools (Audio_Dataset_creation)
heißt ``<szenario>_<besetzung>_<variante>_<kanal>.wav``:

* ``variante``: ``std`` (Standarddeutsch) oder ``dial`` (Dialekt)  → RQ3
* ``kanal``:    ``mic`` (Mikrofon) oder ``sdr`` (Funk über PMR446/SDR) → RQ1

Die Stufe der Verarbeitung (RQ2) kommt aus der Hypothese-Datei:

* ``asr``    – Spracherkennung allein
* ``llm``    – LLM-Nachkorrektur ohne Wissensbasis
* ``llm_kb`` – LLM-Nachkorrektur mit Wissensbasis
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path

VARIANTS = ("std", "dial")
CHANNELS = ("mic", "sdr")
STAGES = ("asr", "llm", "llm_kb")

STAGE_LABELS = {"asr": "ASR", "llm": "LLM", "llm_kb": "LLM+KB"}

# Szenario-ID: Buchstaben, Ziffern, _ und - (wie im Aufnahme-Tool);
# Besetzung: ein Bezeichner ohne Unterstrich (A, B, …).
_AUDIO_RE = re.compile(
    r"^(?P<scenario>[A-Za-z0-9_-]+?)_(?P<cast>[A-Za-z0-9-]+)"
    r"_(?P<variant>std|dial)_(?P<channel>mic|sdr)$"
)


@dataclass(frozen=True)
class Factors:
    scenario: str
    cast: str
    variant: str
    channel: str

    def as_dict(self) -> dict:
        return asdict(self)


def parse_factors(audio: str) -> Factors | None:
    """Liest die Faktoren aus einem Audio-Dateinamen; None, wenn er nicht passt."""
    m = _AUDIO_RE.match(Path(str(audio)).stem.strip())
    if not m:
        return None
    return Factors(**m.groupdict())


def factors_from_record(audio: str, rec_factors: dict | None) -> tuple[Factors | None, str | None]:
    """Faktoren aus dem Dateinamen, ggf. ergänzt/überschrieben durch das JSON-Feld.

    Rückgabe: (Faktoren, Warnung). Bei einem Widerspruch gewinnt das JSON-Feld
    (siehe docs/hypothesen-format.md, Abschnitt 3).
    """
    parsed = parse_factors(audio)
    rec_factors = {k: str(v) for k, v in (rec_factors or {}).items()
                   if k in ("scenario", "cast", "variant", "channel") and v}
    if not rec_factors:
        return parsed, None
    base = parsed.as_dict() if parsed else {}
    warning = None
    diff = {k: (base.get(k), v) for k, v in rec_factors.items()
            if base.get(k) is not None and base.get(k) != v}
    if diff:
        warning = f"{audio}: Faktoren im JSON weichen vom Dateinamen ab: {diff}"
    base.update(rec_factors)
    if all(base.get(k) for k in ("scenario", "cast", "variant", "channel")):
        return Factors(**{k: base[k] for k in ("scenario", "cast", "variant", "channel")}), warning
    return parsed, warning
