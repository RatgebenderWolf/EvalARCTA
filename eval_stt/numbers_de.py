"""Deutsche Zahlwörter <-> Ziffern für die Funk-Normalisierung.

Ziel: Gesprochene Zahlen vergleichbar machen, egal ob am Stück
("einundzwanzig") oder einzeln ("zwo eins") gesprochen. Für Koordinaten
ist die Ziffernfolge der eigentliche Inhalt, deshalb werden alle Zahlen
in EINZELZIFFERN zerlegt:

    "einundzwanzig"  -> 2 1
    "zwo eins"       -> 2 1
    "21"             -> 2 1
    "vierhundert"    -> 4 0 0

So zählt im Funk-Modus die inhaltliche Korrektheit der Ziffernfolge,
nicht die sprachliche Form.
"""

from __future__ import annotations

import re

# Einer (inkl. Funk-Eigenheiten: "zwo" = 2, "null" = 0)
_UNITS = {
    "null": 0, "nuller": 0,
    "eins": 1, "ein": 1, "eine": 1, "einer": 1,
    "zwei": 2, "zwo": 2,
    "drei": 3,
    "vier": 4,
    "fuenf": 5, "fünf": 5,
    "sechs": 6,
    "sieben": 7,
    "acht": 8,
    "neun": 9,
}

_TEENS = {
    "zehn": 10, "elf": 11, "zwoelf": 12, "zwölf": 12,
    "dreizehn": 13, "vierzehn": 14, "fuenfzehn": 15, "fünfzehn": 15,
    "sechzehn": 16, "siebzehn": 17, "achtzehn": 18, "neunzehn": 19,
}

_TENS = {
    "zwanzig": 20, "dreissig": 30, "dreißig": 30, "vierzig": 40,
    "fuenfzig": 50, "fünfzig": 50, "sechzig": 60, "siebzig": 70,
    "achtzig": 80, "neunzig": 90,
}

_SCALES = {"hundert": 100, "tausend": 1000}

# Alle bekannten Zahlwort-Bausteine (für die Worterkennung)
_ALL_WORDS = set(_UNITS) | set(_TEENS) | set(_TENS) | set(_SCALES) | {"und"}


def _parse_number_word(token: str) -> int | None:
    """Parst ein zusammengesetztes deutsches Zahlwort zu einer Ganzzahl.

    Beispiele: "einundzwanzig" -> 21, "einhundertvier" -> 104,
    "zwo" -> 2. Gibt None zurück, wenn das Token kein Zahlwort ist.
    """
    t = token.lower()
    if t in _UNITS:
        return _UNITS[t]
    if t in _TEENS:
        return _TEENS[t]
    if t in _TENS:
        return _TENS[t]

    # Zusammengesetzt: rekursiv über Skalen (hundert/tausend) und "und"
    total = 0
    current = 0
    rest = t
    matched_any = False
    matched_number = False  # mind. ein echtes Zahlwort (nicht nur "und")?

    while rest:
        # Skalen zuerst (tausend vor hundert wegen Länge irrelevant, beide geprüft)
        for scale_word, scale_val in sorted(
            _SCALES.items(), key=lambda kv: -kv[1]
        ):
            if rest.startswith(scale_word):
                multiplier = current if current != 0 else 1
                total += multiplier * scale_val
                current = 0
                rest = rest[len(scale_word):]
                matched_any = True
                matched_number = True
                break
        else:
            # "und" Verbindung (einundzwanzig)
            if rest.startswith("und"):
                rest = rest[3:]
                matched_any = True
                continue
            # Zehner
            for w, v in _TENS.items():
                if rest.startswith(w):
                    current += v
                    rest = rest[len(w):]
                    matched_any = True
                    matched_number = True
                    break
            else:
                # Teens
                for w, v in _TEENS.items():
                    if rest.startswith(w):
                        current += v
                        rest = rest[len(w):]
                        matched_any = True
                        matched_number = True
                        break
                else:
                    # Einer
                    for w, v in _UNITS.items():
                        if rest.startswith(w):
                            current += v
                            rest = rest[len(w):]
                            matched_any = True
                            matched_number = True
                            break
                    else:
                        # Unbekannter Rest -> kein gültiges Zahlwort
                        return None

    if not matched_any or not matched_number:
        # Nur Verbinder wie "und" ohne echtes Zahlwort -> keine Zahl
        return None
    return total + current


def _digits_of(value: int) -> list[str]:
    """Zerlegt eine Ganzzahl in Einzelziffer-Token."""
    return list(str(value))


# Mehrdeutige Wörter, die als EINZELNES Token keine Ziffer sind:
# "und" ist ein Konnektor; "ein/eine/einer" sind im Funk Artikel
# (die Ziffer 1 wird als "eins" gesprochen). In Komposita wie
# "einundzwanzig" werden sie intern trotzdem korrekt verarbeitet.
_STANDALONE_NON_NUMBER = {"und", "ein", "eine", "einer"}


def expand_numbers(tokens: list[str]) -> list[str]:
    """Ersetzt Zahlwörter und mehrstellige Ziffern durch Einzelziffer-Token.

    Nicht-Zahl-Token bleiben unverändert. Reine Ziffernfolgen ("21")
    werden ebenfalls in Einzelziffern ("2", "1") zerlegt.
    """
    out: list[str] = []
    for tok in tokens:
        low = tok.lower()
        # Reine Ziffernfolge
        if tok.isdigit():
            out.extend(_digits_of(int(tok)))
            continue
        # Mehrdeutige Standalone-Wörter unverändert lassen
        if low in _STANDALONE_NON_NUMBER:
            out.append(tok)
            continue
        # Deutsches Zahlwort?
        if low in _ALL_WORDS or re.fullmatch(r"[a-zäöüß]+", low):
            value = _parse_number_word(tok)
            if value is not None:
                out.extend(_digits_of(value))
                continue
        out.append(tok)
    return out
