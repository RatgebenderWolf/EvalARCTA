"""Textnormalisierung für den Wort-für-Wort-Vergleich.

Zwei Modi:
  * "strict": Unicode-NFC, Kleinschreibung, Satzzeichen entfernen,
    Whitespace kollabieren. Reiner wortwörtlicher Vergleich.
  * "radio" : zusätzlich Zahl-Kanonisierung (siehe numbers_de.py),
    d.h. Zahlwörter und Ziffern werden in Einzelziffern zerlegt und
    Funk-Eigenheiten ("zwo" = 2) vereinheitlicht.

Satzzeichen sowie Groß/Kleinschreibung haben damit nie Einfluss auf das
Ergebnis. Umlaute und ß bleiben erhalten.
"""

from __future__ import annotations

import re
import unicodedata

from .numbers_de import expand_numbers

# Behalte Buchstaben (inkl. Umlaute/ß), Ziffern und Leerzeichen.
# Alles andere (Satzzeichen, Klammern, Bindestriche ...) wird zu Leerzeichen.
_PUNCT_RE = re.compile(r"[^0-9a-zäöüß\s]", re.IGNORECASE)
_WS_RE = re.compile(r"\s+")


def normalize_text(text: str, mode: str = "strict") -> str:
    """Normalisiert einen Text und gibt einen bereinigten String zurück."""
    if text is None:
        return ""
    # Unicode normalisieren und Kleinschreibung
    t = unicodedata.normalize("NFC", text).lower()
    # Satzzeichen -> Leerzeichen
    t = _PUNCT_RE.sub(" ", t)
    # Whitespace kollabieren
    t = _WS_RE.sub(" ", t).strip()

    if mode == "radio":
        tokens = t.split()
        tokens = expand_numbers(tokens)
        t = " ".join(tokens)

    return t


def tokenize(text: str, mode: str = "strict") -> list[str]:
    """Normalisiert und zerlegt einen Text in eine Wort-/Token-Liste."""
    norm = normalize_text(text, mode=mode)
    return norm.split() if norm else []
