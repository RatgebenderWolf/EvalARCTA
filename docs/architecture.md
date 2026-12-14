# EvalARCTA – Architektur & Funktionsweise

Technische Beschreibung des Tools: Datenfluss, Module, Datenformate, Kennzahlen
und Designentscheidungen. Für die Bedienung siehe das [README](../README.md).

---

## 1. Überblick

EvalARCTA vergleicht maschinelle Transkriptionen (**Hypothesen** – Ausgabe von
STT-Modellen und/oder LLM-Nachbearbeitung) mit manuell gelabelten **Wahrheitsdaten
(Truth)** auf **Wortebene** und erzeugt daraus wissenschaftlich verwertbare
Kennzahlen, Tabellen und Diagramme. Zielanwendung: deutscher Feuerwehr-/BOS-
Sprechfunk, bei dem Koordinaten und Rufnamen korrekt erkannt werden müssen.

Bewertet werden drei Verarbeitungsstufen von ARCTA – `asr` (reiner STT-Output),
`llm` (STT + LLM ohne Wissensbasis) und `llm_kb` (STT + LLM mit Wissensbasis) –,
jeweils getrennt nach Sprechweise (`std`/`dial`) und Kanal (`mic`/`sdr`).

Das Tool läuft **rein lokal, CPU-only** – keine GPU, kein Internet. Die einzigen
externen Abhängigkeiten sind `jiwer` (ASR-Metriken) und `matplotlib` (Diagramme).

---

## 2. Datenfluss (Pipeline)

```
                 ┌─────────────┐     ┌──────────────────────┐
 data/truth/ ───▶│  loader.py  │     │  data/hypotheses/    │
   *.json        │  load_dir() │◀────│  *.json (flach) oder │
                 └──────┬──────┘     │  <modell>/*.json     │
                        │            └──────────┬───────────┘
                        │                       │ load_hyp_models()
                        ▼                       ▼
                 ┌──────────────────────────────────────┐
                 │  pair_samples()  – paart über `audio` │
                 └──────────────────┬───────────────────┘
                                    │ je Modell × Modus (strict/radio)
                                    ▼
       ┌────────────────┐   ┌───────────────┐   ┌────────────────┐
       │ normalize.py   │──▶│  metrics.py   │──▶│  aggregate()   │
       │ (+numbers_de)  │   │ compute_pair  │   │ +Bootstrap-CI  │
       └────────────────┘   └───────────────┘   │ +RTF/Kosten    │
                                                 └───────┬────────┘
                                                         │
    ┌──────────┬──────────┬──────────┬──────────┬──────────┬──────────────┐
    ▼          ▼          ▼          ▼          ▼          ▼              ▼
 export.py  report.py  report.py  history.py  plots.py  run_config   alignment.py
 exports/   summary    per_file   history     *.png      .json       (Diff im
 *_auswer-  .csv       .csv       .csv      (opt-in,                  report.md)
 tung.csv   report.md            (Verlauf)  --plots)
   ▲ Haupt-Ergebnis (eine flache CSV für Excel)
```

**Ablauf in `evaluate.py:main()`:**

1. Truth-Ordner via `load_dir()` laden → `{audio_key: Sample}`.
2. Hypothese-Quellen via `expand_hyp_sources()` ermitteln (Ordner **und** flache
   `*.json` werden akzeptiert).
3. Je Quelle `load_hyp_models()` → ergibt **Modell-Serien** (`{label: {key: Sample}}`),
   alle in `model_series` zusammengeführt.
4. Pro Modell × Modus: paaren, normalisieren, `compute_pair_metrics()`, dann
   `aggregate()` (gewichtet + Bootstrap-CI + Effizienz). Dabei wird je Paar eine
   flache **Master-Zeile** (`export.master_row()`) gesammelt.
5. Outputs schreiben: **`exports/<datum_zeit>_auswertung.csv`** (flache Master-CSV,
   Hauptergebnis), `per_file_metrics.csv`, `summary.csv`, `history.csv`
   (fortgeschrieben), `report.md`, `run_config.json`. PNG-Diagramme nur mit
   `--plots`.

---

## 3. Datenformate

Ausgewertet wird ausschließlich das Feld **`text`** (fehlt es, werden
`segments[].text` zusammengefügt). Zeitstempel/Segmentierung fließen **nicht** in
die Wortmetriken ein. Gepaart wird Truth ↔ Hypothese über das Feld **`audio`**
(Dateiname ohne Endung, klein, getrimmt) – der JSON-Dateiname selbst ist egal.

### 3.1 Truth (gelabelte Wahrheit)

Entweder `labels.json` aus dem Export des Aufnahme-Tools (siehe 3.3) oder eine
JSON-Datei je Audio:

```json
{
  "audio": "Ausrückemeldung.wav",
  "duration": 20.16,
  "language": "de",
  "model": "",
  "text": "Florian Melk von Tank Leiben kommen. ...",
  "reviewed": true
}
```

### 3.2 Hypothese – reine STT-Ausgabe (ein Modell je Unterordner, Stufe `asr`)

```json
{
  "audio": "FF Funkübung_03.wav",
  "model": "nvidia/parakeet-tdt-0.6b-v3",
  "duration": 31.831,
  "text": "Feuerwehr Leiben von Feuerwehr Lehen. ..."
}
```

### 3.3 Hypothese – Format 2 (drei Stufen, ab 0.2.0)

Eine Datei je Audio mit `format_version: 2` und den Stufen `outputs.asr`
(reiner STT-Output), `outputs.llm` (STT + LLM ohne Wissensbasis) und
`outputs.llm_kb` (STT + LLM mit Wissensbasis), dazu Modell-, Parameter-,
Wissensbasis- und Versionsangaben. Vollständige Spezifikation:
[`hypothesen-format.md`](hypothesen-format.md). Die Referenzen können zusätzlich
als `labels.json` aus dem Export des Aufnahme-Tools gelesen werden
(`loader.load_labels_json`; eine Datei gilt für Mikrofon- und Funkspur).

### 3.4 Hypothese – älteres Pipeline-Format (STT + LLM-Korrektur)

Enthält **rohes STT und korrigierte Fassung in einer Datei**:

```json
{
  "audio": "Ausrückemeldung.wav",
  "text": "... (LLM-korrigierte Ausgabe) ...",
  "text_raw": "... (rohe STT-Ausgabe) ...",
  "stt_model": "nvidia/parakeet-tdt-0.6b-v3",
  "llm_model": "deepseek/deepseek-v4-flash",
  "stt_runtime_seconds": 1.5, "llm_runtime_seconds": 0.9,
  "stt_cost_usd": 0.0001,     "llm_cost_usd": 0.0003
}
```

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `audio` | ja* | Paarungsschlüssel (sonst Dateiname) |
| `text` | ja | ausgewertete (ggf. LLM-korrigierte) Transkription |
| `text_raw` | optional | rohe STT-Ausgabe → eigene Serie `… (STT roh)` |
| `stt_model` / `llm_model` | optional | bilden den Modellnamen |
| `model` | optional | Rückfall-Modellname (klassisch) |
| `stt_runtime_seconds` / `llm_runtime_seconds` | optional | Laufzeit → RTF |
| `stt_cost_usd` / `llm_cost_usd` | optional | Kosten je Stufe |
| `duration` | optional | Audiodauer (sonst aus Truth) |

---

## 4. Ableitung der Modell-Serien (`loader.load_hyp_models`)

Jede Serie gehört zu genau einer **Stufe** (`Sample.stage`):

| Stufe | Bedeutung | Format 2: Quelle / Label | älteres Format: Quelle / Label | Kosten / Laufzeit |
|---|---|---|---|---|
| `asr` | reiner STT-Output | `outputs.asr` / `<stt> \| ASR` | `text_raw` / `<stt> (STT roh)` | nur STT |
| `llm` | STT + LLM ohne Wissensbasis | `outputs.llm` / `<stt> + <llm> \| LLM` | – | STT + LLM |
| `llm_kb` | STT + LLM mit Wissensbasis | `outputs.llm_kb` / `<stt> + <llm> \| LLM+KB` | `text` / `<stt> + <llm>` | STT + LLM |

Im älteren Format gilt die korrigierte Fassung als `llm_kb`, weil ARCTA die
Wissensbasis damals immer im Prompt hatte. Die rohe Serie wird dort **nur**
angelegt, wenn `text_raw` vorhanden ist **und** sich von `text` unterscheidet.
Dateien mit nur `model` (reine STT-Ausgabe) ergeben die Stufe `asr`.

Die Faktoren (Szenario, Besetzung, Sprechweise, Kanal) liest `design.py` aus dem
Audionamen `<szenario>_<besetzung>_<variante>_<kanal>.wav`.

`expand_hyp_sources()` akzeptiert sowohl Ordner als auch einzelne `*.json`-Dateien
(deren Elternordner als Quelle dient), sodass `--hyp data/hypotheses` **und**
`--hyp data/hypotheses/*` funktionieren.

---

## 5. Normalisierung (`normalize.py`, `numbers_de.py`)

Grundnormalisierung beider Texte: Unicode-NFC, Kleinschreibung, Satzzeichen →
Leerzeichen, Mehrfach-Leerzeichen kollabiert (Umlaute/ß bleiben). Darauf zwei Modi:

- **strict** – nur Grundnormalisierung. `einundzwanzig` ≠ `21`, `zwo` ≠ `zwei`.
- **radio** – zusätzlich werden deutsche Zahlwörter/Ziffern in **Einzelziffern**
  zerlegt und Funk-Eigenheiten vereinheitlicht (`zwo` = 2). Misst die inhaltliche
  Korrektheit von Koordinaten unabhängig von der Sprechweise.

`numbers_de.py` kapselt das deutsche Zahlwort-↔-Ziffer-Mapping (inkl. Komposita
wie `einundzwanzig` → `2 1`). Der Konnektor `und` und Artikel `ein/eine/einer`
werden als Einzeltoken **nicht** zu Ziffern umgedeutet.

---

## 6. Kennzahlen (`metrics.py`)

Pro Paar (`compute_pair_metrics`) mit S/D/I/C/N (Subst./Del./Ins./Treffer/Ref-Wörter):

| Kennzahl | Definition |
|---|---|
| WER | (S+D+I)/N |
| Accuracy/WRR | 1 − WER |
| CER | Levenshtein auf Zeichen / Referenzzeichen |
| MER | (S+D+I)/(S+D+I+C) |
| WIL/WIP | Word Information Lost/Preserved |
| Precision / Recall / F1 | C/n_hyp · C/N · harmon. Mittel |
| Zahlen-Accuracy | korrekte Ziffern-Token / Ziffern-Token (radio) |

**Aggregation (`aggregate`):**

- **WER korrekt gewichtet**: Σ(S+D+I) / Σ N – nicht der Mittelwert der Datei-WER.
- CER/WIL gewichtet über Referenzwörter gemittelt.
- **Streuung**: Mittelwert ± Standardabweichung der Datei-WER.
- **95-%-Bootstrap-CI** (`_bootstrap_wer_ci`, 2000 Resamples, fester Seed) – bei
  nur einer Datei nicht definiert (`NaN` → „—").
- **Effizienz**: Σ Kosten, Σ Laufzeit und **RTF = Laufzeit / Audiodauer**
  (< 1 = schneller als Echtzeit). Fehlende Daten → `NaN`, werden im Report
  ausgeblendet bzw. als „—" gezeigt.

---

## 7. Outputs (`export.py`, `report.py`, `plots.py`, `history.py`)

**Hauptergebnis** ist die flache Master-CSV; sie liegt – nach Datum/Uhrzeit
benannt – zentral in `results/exports/`, sodass sich die Exporte chronologisch
sortieren und in Excel auswerten lassen:

| Datei | Ort | Inhalt |
|---|---|---|
| `<JJJJ-MM-TT_HHMMSS>_auswertung.csv` | `results/exports/` | **Master-CSV** – eine Zeile je Audio × Modell × Modus × Stufe, mit getrennten `stt_model`/`llm_model`, allen Kennzahlen, Kosten und Laufzeit (UTF-8 + BOM, `;`-getrennt, Dezimalkomma). Spalten siehe [`csv-spalten.md`](csv-spalten.md). |

Daneben je Lauf in `results/<run_id>/` ein Detail-/Audit-Satz:

| Datei | Inhalt |
|---|---|
| `report.md` | Korpus-Info, Vergleichstabelle je Modus (inkl. RTF/Kosten, falls vorhanden), Per-Datei-Tabellen, Fehler-Alignment, Methoden-Abschnitt |
| `summary.csv` | eine Zeile je Modell × Modus mit allen Aggregaten + CI + Effizienz (gewichtetes Korpus-WER) |
| `per_file_metrics.csv` | eine Zeile je Modell × Datei × Modus (Rohzahlen S/D/I/C/N …) |
| `run_config.json` | Modelle, Modi, Tool-Version, Zeitstempel (Reproduzierbarkeit) |
| `../history.csv` | Aggregate aller Läufe (für den Verlauf) |

**Diagramme sind standardmäßig aus.** Mit `--plots` erzeugt `plots.py` zusätzlich
in `results/<run_id>/`: `wer_vergleich_<modus>.png` (WER + 95-%-CI),
`kennzahlen_vergleich_<modus>.png`, `verlauf_wer_<modus>.png` und
`effizienz_<modus>.png` (WER vs. Kosten/RTF, nur bei vorhandenen Daten).

**Fehler-Alignment** (`alignment.py`) markiert im Report pro Datei:
`~~truth~~→**hyp**` = Substitution · `~~truth~~` = Auslassung · `**+hyp+**` = Einfügung.

**History-Migration** (`history.py`): `append_history()` liest die bestehende
`history.csv`, hängt den neuen Lauf an und schreibt die Datei **komplett neu** mit
dem aktuellen Spaltenschema. Ältere Läufe ohne Effizienz-Spalten werden dabei
automatisch mit Leerwerten aufgefüllt.

---

## 8. Designentscheidungen

- **Nur Wortinhalt zählt.** Groß-/Kleinschreibung, Satzzeichen und Zeitstempel
  haben keinen Einfluss – das misst die für den Funk relevante Information.
- **Zahlen als Einzelziffern (radio).** Bei Koordinaten ist die Ziffernfolge der
  eigentliche Inhalt; `21` und `einundzwanzig` sollen gleich gewertet werden.
- **Drei Stufen getrennt (`asr`, `llm`, `llm_kb`).** Alle aus derselben Datei und
  demselben STT-Lauf → der Beitrag des LLM und der Wissensbasis ist direkt und
  fair vergleichbar (Ablation).
- **Gewichtetes Korpus-WER + Bootstrap-CI.** Statistisch sauber statt naivem
  Mittelwert; das CI zeigt, ob ein Modellunterschied belastbar ist.
- **Effizienz neben Genauigkeit.** Kosten, Laufzeit und RTF erlauben die Abwägung
  „welches Modell ist für uns am besten" jenseits reiner Trefferquote.
- **Robuste Eingabe.** Flache Dateien und Modellordner, Pairing über `audio`,
  fehlende Felder werden tolerant behandelt.

---

## 9. Erweiterungspunkte

| Wunsch | Ansatzpunkt |
|---|---|
| Andere Sprache | `numbers_de.py` (Zahlwort-Mapping) + ggf. `normalize.py` |
| Weitere Metrik | `metrics.py` (`PairMetrics`/`AggregateMetrics` + `aggregate`) |
| Neue Master-CSV-Spalte | `export.py` (`MASTER_COLUMNS` + `master_row`) – danach `docs/csv-spalten.md` ergänzen |
| LaTeX-Export | `report.py` (analog zu `write_summary_csv`) |
| Zusätzliches Diagramm | `plots.py` + Aufruf in `evaluate.py` (`--plots`) |
| Neue History-Spalte | `history.py` (`HISTORY_FIELDS`) – Migration läuft automatisch |

---

## 10. Annahmen & Grenzen

- Nur Text wird verglichen; Segmentierung/Timing fließen nicht ein.
- Sprache Deutsch (Zahl-Normalisierung inkl. Funk-„zwo").
- Zahlen-Accuracy nur im `radio`-Modus aussagekräftig.
- CI erst ab mehreren Dateien definiert.
- Effizienz-Kennzahlen nur, wenn `*_cost_usd` / `*_runtime_seconds` in den Daten
  stehen – konsistent in **allen** Hypothese-Dateien befüllen.
