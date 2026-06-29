"""Gemeinsame CSV-Konventionen für deutsches Excel.

Alle Ausgabe-CSVs verwenden **Semikolon** (``;``) als Spaltentrenner und
**Komma** (``,``) als Dezimaltrennzeichen. So öffnen sich die Dateien in einem
deutsch eingestellten Excel direkt korrekt in Spalten, und Zahlen werden als
Zahlen (nicht als Text) erkannt.

Wichtig: Es wird ausschließlich der Dezimalpunkt **echter Zahlen** durch ein
Komma ersetzt. Textfelder (z. B. Modellnamen wie ``gemini-3.5-flash``) bleiben
unverändert.
"""

from __future__ import annotations

import csv
from pathlib import Path

# Spaltentrenner für alle Ausgabe-CSVs (deutsches Excel).
DELIMITER = ";"


def de_number(v: float | int | str) -> str:
    """Formatiert eine Zahl mit Komma als Dezimaltrennzeichen.

    ``float`` wird mit Komma statt Punkt ausgegeben (``NaN`` → leer). ``int``
    bleibt ganzzahlig. Bereits als Text vorliegende Zahlen (z. B. aus einer
    eingelesenen CSV) werden lediglich von Punkt auf Komma umgestellt.
    """
    if v is None:
        return ""
    if isinstance(v, float):
        if v != v:  # NaN
            return ""
        return str(v).replace(".", ",")
    if isinstance(v, int):
        return str(v)
    return str(v).replace(".", ",")


def _de_value(v):
    """Wandelt Zahlenwerte für die CSV-Ausgabe um, Text bleibt unangetastet."""
    if isinstance(v, float):
        if v != v:  # NaN -> leer (wie in der Master-CSV)
            return ""
        return str(v).replace(".", ",")
    return v


def write_csv(path: Path, fieldnames: list[str], rows: list[dict],
              *, encoding: str = "utf-8", extrasaction: str = "raise",
              restval: str = "") -> None:
    """Schreibt eine CSV im deutschen Excel-Format (``;`` + Dezimalkomma).

    Nur ``float``-Werte werden auf Dezimalkomma umgestellt; alle übrigen Felder
    (Text, ganze Zahlen) werden unverändert übernommen.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding=encoding) as f:
        writer = csv.DictWriter(
            f, fieldnames=fieldnames, delimiter=DELIMITER,
            extrasaction=extrasaction, restval=restval,
        )
        writer.writeheader()
        for r in rows:
            writer.writerow({k: _de_value(v) for k, v in r.items()})


def read_rows(path: Path, encoding: str = "utf-8") -> list[dict]:
    """Liest eine CSV und erkennt den Trenner automatisch (``;`` oder ``,``).

    Dadurch lassen sich auch ältere, mit Komma getrennte Dateien noch lesen.
    """
    path = Path(path)
    if not path.exists():
        return []
    with open(path, "r", encoding=encoding) as f:
        first = f.readline()
        delimiter = DELIMITER if DELIMITER in first else ","
        f.seek(0)
        return list(csv.DictReader(f, delimiter=delimiter))
