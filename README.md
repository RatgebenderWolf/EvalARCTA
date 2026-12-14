# EvalARCTA

> [!WARNING]
> **⚠️ Hinweis: KI-generierter Code – keine Haftung**
>
> Dieses Projekt (Quellcode, Tests und Dokumentation) wurde vollständig mit KI
> (Claude Code von Anthropic) erstellt. Der Quellcode wurde keinem manuellen
> Code-Review unterzogen, sondern ausschließlich durch automatisierte Tests und
> praktische Erprobung geprüft. Die Software wird **ohne jede Gewähr** bereitgestellt;
> für die Richtigkeit der berechneten Kennzahlen und für Schäden, die aus der Nutzung
> entstehen, wird **keine Haftung** übernommen (siehe [LICENSE](LICENSE), Abschnitte 7
> und 8). Ergebnisse vor einer Veröffentlichung selbst nachprüfen. Nutzung auf eigene
> Verantwortung.

**Eval**uation of **ARCTA** – **A**utomated **R**adio **C**ommunication **T**ranscription & **A**nalysis

Ein lokal laufendes Python-Werkzeug, das **Speech-to-Text- (STT) und LLM-Transkriptionen**
mit gelabelten **Wahrheitsdaten (truth)** auf **Wortebene** vergleicht und daraus
wissenschaftlich verwertbare Kennzahlen, Tabellen und Diagramme erzeugt.

Entwickelt für die Auswertung von **Feuerwehr-/BOS-Sprechfunk** (deutsche Sprache),
bei dem Koordinaten und Rufnamen korrekt erkannt werden müssen, und für die
Masterarbeit „Evaluating Knowledge-Based LLM Post-Correction for Automatic Speech
Recognition of Dialectal Fire Department Radio Communications in Lower Austria“.
Ziel: **objektiv messen, wie viel die LLM-Nachkorrektur und die Wissensbasis von
ARCTA bringen** – getrennt nach Dialekt/Standarddeutsch und Mikrofon/Funk.

---

## Inhaltsverzeichnis

1. [Was macht das Tool?](#was-macht-das-tool)
2. [Schnellstart](#schnellstart)
3. [Datenformat & Ordnerstruktur](#datenformat--ordnerstruktur)
4. [Normalisierung: strict vs. radio](#normalisierung-strict-vs-radio)
5. [Kennzahlen (Metriken)](#kennzahlen-metriken)
6. [Ausgaben](#ausgaben)
7. [Verlaufsvergleich über mehrere Läufe](#verlaufsvergleich-über-mehrere-läufe)
8. [CLI-Referenz](#cli-referenz)
9. [Wie binde ich das in ein Protokoll ein?](#wie-binde-ich-das-in-ein-protokoll-ein)
10. [Architektur / Module](#architektur--module)
11. [Annahmen & Grenzen](#annahmen--grenzen)
12. [FAQ](#faq)
13. [Lizenz](#lizenz)

---

## Was macht das Tool?

ARCTA verarbeitet jede Aufnahme in bis zu **drei Stufen**. EvalARCTA bewertet jede
Stufe für sich, sodass der Beitrag jeder Komponente sichtbar wird:

| Stufe | Was wird bewertet | Frage |
|---|---|---|
| `asr` | reiner Output der Spracherkennung (STT) | Wie gut ist das STT-Modell allein? |
| `llm` | STT + LLM-Nachkorrektur **ohne** Wissensbasis | Was bringt das LLM? (`llm` vs. `asr`, H2b) |
| `llm_kb` | STT + LLM-Nachkorrektur **mit** Wissensbasis | Was bringt die Wissensbasis? (`llm_kb` vs. `llm`, H2a) |

Alle drei Stufen beruhen auf demselben STT-Lauf. Unterschiede in der WER gehen
deshalb nur auf das LLM bzw. die Wissensbasis zurück.

Zusätzlich werden die Aufnahmen nach **Faktoren** unterschieden, die aus dem
Audionamen `<szenario>_<besetzung>_<variante>_<kanal>.wav` gelesen werden:

| Faktor | Werte | Frage |
|---|---|---|
| Sprechweise (`variant`) | `std` = Standarddeutsch, `dial` = Dialekt | Wie stark erhöht Dialekt die WER? (RQ3) |
| Kanal (`channel`) | `mic` = Mikrofon, `sdr` = Funk (PMR446 → SDR) | Wie stark erhöht die Funkstrecke die WER? (RQ1) |

Pro Audioaufnahme liegt eine **Hypothese** (Ausgabe von ARCTA, je Stufe) und eine
**Truth** (manuell gelabelte, korrekte Transkription) vor. EvalARCTA:

1. lädt beide als JSON, paart sie über den Audio-Dateinamen,
2. **normalisiert** den Text (Kleinschreibung, Satzzeichen weg, Zahlbehandlung),
3. berechnet pro Datei und aggregiert pro Modell und Stufe die **Fehler-Kennzahlen**
   (WER, CER, …),
4. schreibt als **Hauptergebnis eine flache Master-CSV** (`results/exports/<datum_zeit>_auswertung.csv`)
   mit Spalten für Stufe, Faktoren, `stt_model`/`llm_model`, alle Kennzahlen, Kosten und
   Laufzeit – fertig für Pivot-Auswertungen in **Excel**; daneben Detail-CSVs und
   einen **Markdown-Report** (Diagramme optional mit `--plots`),
5. führt einen **Verlauf** (`history.csv`) fort, sodass neue Läufe gegen frühere
   Projektstände verglichen werden können.

> 📊 Die Spalten der Master-CSV sind in **[`docs/csv-spalten.md`](docs/csv-spalten.md)**
> ausführlich beschrieben (inkl. Formeln).

> **Wichtig:** Es zählt ausschließlich der **Wortinhalt**. Groß-/Kleinschreibung,
> Satzzeichen und Zeitstempel haben **keinen** Einfluss auf das Ergebnis. Beispiel:
> `"Deutschland ist schön"` und `"deutschland, ist schön"` werden als identisch gewertet.

---

## Schnellstart

```bash
# 1) In den Projektordner wechseln
cd EvalARCTA

# 2) Virtuelle Umgebung anlegen und Abhängigkeiten installieren (Python >= 3.10)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3) Auswertung über alle Hypothesen starten
#    (ein Ordner je Experiment; jede Datei liefert die Stufen asr, llm, llm_kb)
python evaluate.py --truth data/truth --hyp data/hypotheses/*

# Hauptergebnis: results/exports/<datum_zeit>_auswertung.csv  (eine CSV für Excel)
# Detail/Audit je Lauf:  results/<run-id>/
```

**Noch einfacher – mit `run.sh`:** Das Skript legt automatisch die virtuelle
Umgebung an, installiert die Abhängigkeiten und startet die Auswertung. Zusätzliche
Argumente werden an `evaluate.py` durchgereicht.

```bash
./run.sh                                # Standardlauf (beide Modi, alle Hypothesen)
./run.sh --run-id "2026-06-14_test"     # eigene Lauf-ID
./run.sh --modes radio                  # nur Funk-Modus
./run.sh --plots                        # zusätzlich PNG-Diagramme erzeugen
```

**Funktionstest:** `python tests/test_functions.py` prüft alle Module
(Normalisierung, Zahlwörter, Loader, Metriken, Alignment, Report, History, Plots,
**Master-Export** und einen End-to-End-CLI-Lauf) ohne externes Test-Framework.

Es werden **keine GPU und keine Internetverbindung** zur Auswertung benötigt – die
Metrik-Berechnung ist leichtgewichtig und läuft auf der CPU. (Die GPU bleibt für die
vorgelagerten STT-Läufe frei.)

---

## Datenformat & Ordnerstruktur

Was in welchen Ordner gehört, steht auch in den README-Dateien in
[`data/`](data/README.md), [`data/truth/`](data/truth/README.md),
[`data/hypotheses/`](data/hypotheses/README.md) und [`results/`](results/README.md).
Daten und Ergebnisse werden nicht zu GitHub hochgeladen.

### Referenzen (Truth)

**a) Export des Aufnahme-Tools** (empfohlen):
[Audio_Dataset_creation](https://github.com/RatgebenderWolf/Audio_Dataset_creation)
legt je Aufnahme eine `labels.json` ab
(`export/<szenario>/<besetzung>/<std|dial>/labels.json`). EvalARCTA liest alle
`labels.json` im Truth-Ordner rekursiv. Jede gilt für die Mikrofon- **und** die
Funkspur derselben Aufnahme (`…_mic.wav` und `…_sdr.wav`).

```bash
python evaluate.py --truth ~/Funk_Datensatz/export --hyp data/hypotheses/<experiment_id>
```

**b) Einzelne JSON-Dateien** direkt im Truth-Ordner, eine je Audio:

```json
{ "audio": "Brandeinsatz.wav", "duration": 31.8, "text": "Florian Melk von Tank Leiben kommen …" }
```

Ausgewertet wird das Feld **`text`**; fehlt es, werden die `segments[].text`
zusammengefügt.

### Hypothesen (Ausgaben von ARCTA)

**Format 2 – drei Stufen in einer Datei** (empfohlen, ab 0.2.0): eine Datei je
Audio mit `outputs.asr`, `outputs.llm` und `outputs.llm_kb`.

```json
{
  "format_version": 2,
  "experiment_id": "2027-02-15_whisper-l3_qwen3.5-9b",
  "audio": "hochwasser_donau_A_dial_sdr.wav",
  "stt": { "model": "openai/whisper-large-v3", "mode": "local", "runtime_seconds": 31.2 },
  "llm": { "model": "qwen3.5:9b", "mode": "local", "params": { "temperature": 0 } },
  "knowledge_base": { "version": "1.0", "sha256": "1c7e…" },
  "outputs": {
    "asr":    { "text": "… reiner STT-Output …" },
    "llm":    { "text": "… STT + LLM ohne Wissensbasis …", "runtime_seconds": 48.0 },
    "llm_kb": { "text": "… STT + LLM mit Wissensbasis …",  "runtime_seconds": 55.3 }
  }
}
```

Daraus entstehen drei Serien, z. B. `openai/whisper-large-v3 | ASR`,
`… + qwen3.5:9b | LLM` und `… + qwen3.5:9b | LLM+KB`. Das vollständige Format
(Pflichtfelder, Regeln für `text`, Reproduzierbarkeit) steht in
**[`docs/hypothesen-format.md`](docs/hypothesen-format.md)**; was dafür in ARCTA
noch umzusetzen ist, in [`docs/ARCTA_TODO.md`](docs/ARCTA_TODO.md).

**Älteres Pipeline-Format** (ARCTA bis Format 1): `text_raw` (STT) und `text`
(LLM-korrigiert) in einer Datei.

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

Daraus entstehen zwei Serien: `text_raw` als Stufe `asr` (`… (STT roh)`) und
`text` als Stufe `llm_kb` (`… + <llm_model>`), weil ARCTA damals die
Wissensbasis immer im Prompt hatte. Die Stufe `llm` gibt es in diesem Format nicht.

**Reine STT-Ausgabe** (ein Modell je Unterordner, Feld `model`): wird als Stufe
`asr` ausgewertet.

### Zuordnung und Kosten

Die **Zuordnung Truth ↔ Hypothese** erfolgt über das Feld `audio` (Dateiname ohne
Endung, Groß-/Kleinschreibung egal); der Dateiname der JSON-Datei ist egal. Sind
Laufzeit und Kosten angegeben, fließen sie als **Laufzeit, Kosten und
Real-Time-Factor** in die Auswertung ein: bei `asr` nur der STT-Anteil, bei `llm`
und `llm_kb` STT + LLM der jeweiligen Stufe.

### Ordnerstruktur

```
EvalARCTA/
├── data/                                   # nicht im Repository
│   ├── truth/                              # Referenzen: labels.json-Export oder *.json
│   │   └── <szenario>/<besetzung>/<std|dial>/labels.json
│   └── hypotheses/                         # Ausgaben von ARCTA
│       └── <experiment_id>/                # ein Ordner je Experiment …
│           └── <szenario>_<besetzung>_<variante>_<kanal>.json   # … eine Datei je Audio
├── results/                                # nicht im Repository, vom Tool erzeugt
│   ├── exports/                            # ← Master-CSVs (eine je Lauf, nach Datum/Zeit)
│   ├── <run-id>/                           # Detail/Audit je Lauf (report.md, summary.csv …)
│   └── history.csv                         # Verlauf über alle Läufe
├── docs/                                   # Architektur, CSV-Spalten, Format, ARCTA-TODO
├── eval_stt/                               # Python-Paket (Logik)
├── evaluate.py                             # CLI-Einstiegspunkt
└── run.sh                                  # Komfort-Starter
```

---

## Normalisierung: strict vs. radio

Vor jedem Vergleich werden beide Texte grundnormalisiert: **Unicode-NFC,
Kleinschreibung, alle Satzzeichen → Leerzeichen, Mehrfach-Leerzeichen kollabiert.**
Umlaute und ß bleiben erhalten. Es werden **zwei Modi** berechnet und nebeneinander
ausgegeben:

| Modus | Zusätzlich zur Grundnormalisierung | Zweck |
|---|---|---|
| **strict** | nichts | Wortwörtlicher Vergleich. `einundzwanzig` ≠ `21`, `zwo` ≠ `zwei`. Zeigt die rohe sprachliche Übereinstimmung. |
| **radio** | Zahlwörter & Ziffern werden zu **Einzelziffern** zerlegt, Funk-Eigenheiten vereinheitlicht (`zwo`=2) | Misst die **inhaltliche** Korrektheit von Koordinaten, unabhängig von der Sprechweise. |

**Beispiel (Funk-Modus):**

| Eingabe | strict | radio |
|---|---|---|
| `Einundzwanzig Neun Einundvierzig Acht` | `einundzwanzig neun einundvierzig acht` | `2 1 9 4 1 8` |
| `Zwo Eins Neun Vier Eins Acht` | `zwo eins neun vier eins acht` | `2 1 9 4 1 8` |

Beide ergeben im `radio`-Modus dieselbe Ziffernfolge `2 1 9 4 1 8` und gelten damit
als inhaltlich gleich – genau das, was für Koordinaten zählt. Im `strict`-Modus
hingegen werden sie als verschieden gewertet.

> **Maßgeblich für die Masterarbeit ist der `radio`-Modus**, weil der Inhalt
> zählt: „einundzwanzig“, „21“ und „zwo eins“ ergeben alle `2 1`. `strict` wird
> nur ergänzend ausgegeben.

> **Designentscheidung:** Zahlen werden bewusst in **Einzelziffern** zerlegt, weil
> bei Koordinaten die Ziffernfolge der eigentliche Inhalt ist. Der Konnektor `und`
> und die Artikel `ein/eine/einer` werden als Einzeltoken **nicht** zu Ziffern
> umgedeutet (in Komposita wie `einundzwanzig` aber sehr wohl).

---

## Kennzahlen (Metriken)

Mit S = Substitutionen, D = Deletionen, I = Insertionen, C = korrekte Wörter,
N = Wörter in der Referenz (Truth):

| Kennzahl | Definition | Interpretation |
|---|---|---|
| **WER** (Word Error Rate) | (S+D+I) / N | **Die** Standardmetrik der Spracherkennung. **Niedriger = besser.** Kann >100 % werden. |
| **Accuracy / WRR** | 1 − WER | Worterkennungsrate. Höher = besser. |
| **CER** (Character Error Rate) | Levenshtein-Distanz auf Zeichen / Referenzzeichen | Feiner als WER, robust bei Endungen/Komposita. |
| **MER** (Match Error Rate) | (S+D+I) / (S+D+I+C) | Wie WER, aber garantiert im Intervall [0, 1]. |
| **WIL / WIP** | Word Information Lost / Preserved | Informationstheoretisches Maß, das S/D/I gewichtet. |
| **Precision** | C / (Wörter in der Hypothese) | Anteil der Hypothesewörter, die korrekt sind. |
| **Recall** | C / N | Anteil der Referenzwörter, die getroffen wurden. |
| **F1** | 2·P·R / (P+R) | Harmonisches Mittel aus Precision und Recall. |
| **Zahlen-Accuracy** | korrekt erkannte Ziffern-Token / Ziffern-Token gesamt | **Missionskritisch:** misst speziell die Koordinaten-/Zahlentreue (nur im `radio`-Modus aussagekräftig). |
| **RTF** (Real-Time-Factor) | Laufzeit / Audiodauer | **Geschwindigkeit:** < 1 = schneller als Echtzeit. Nur, wenn `*_runtime_seconds` in den Daten stehen. |
| **Kosten / Laufzeit** | Summe `*_cost_usd` bzw. `*_runtime_seconds` je Modell | Erlaubt die Abwägung **Genauigkeit vs. Kosten vs. Tempo**. Nur bei vorhandenen Daten ausgewiesen. |

**Aggregation über den Korpus** ist statistisch sauber umgesetzt:

* Das **aggregierte WER** wird **korrekt gewichtet** berechnet
  (Σ Fehler / Σ Referenzwörter) – **nicht** als naiver Mittelwert der Datei-WER.
* Zusätzlich werden **Mittelwert ± Standardabweichung** der Datei-WER (Streuung) und
  ein **95-%-Bootstrap-Konfidenzintervall** (2000 Resamples) für das WER angegeben.
  Das CI hilft einzuschätzen, ob ein Unterschied zwischen zwei Modellen belastbar ist.

> **Welche Metrik ist „die richtige"?** Für STT-Benchmarks ist **WER** der Standard
> und sollte primär berichtet werden. **CER** ergänzt sie bei deutscher Morphologie.
> Für diese Anwendung ist zusätzlich die **Zahlen-Accuracy** entscheidend, weil eine
> einzige falsche Koordinatenziffer einen Einsatz fehlleiten kann.

---

## Ausgaben

**Hauptergebnis** ist eine einzige flache CSV pro Lauf – zentral in
`results/exports/`, nach **Datum und Uhrzeit** benannt, damit die Exporte
chronologisch sortieren:

| Datei | Ort | Inhalt |
|---|---|---|
| `<JJJJ-MM-TT_HHMMSS>_auswertung.csv` | `results/exports/` | **Master-CSV** – eine Zeile je **Audio × Modell × Modus × Stufe**, mit getrennten Spalten `stt_model`/`llm_model`, allen Kennzahlen, **Kosten und Laufzeit**. UTF-8 mit BOM (Excel-Umlaute), **Semikolon-getrennt mit Dezimalkomma** (deutsches Excel). Damit alle Excel-Pivot-Auswertungen ohne Tool-Anpassung. **Spalten + Formeln: [`docs/csv-spalten.md`](docs/csv-spalten.md).** |

Daneben je Lauf ein Detail-/Audit-Satz in `results/<run-id>/`:

| Datei | Inhalt |
|---|---|
| `report.md` | **Protokollfertiger** Markdown-Report: Korpus-Info, Vergleichstabellen (je Modus), Per-Datei-Tabellen, **Fehler-Alignment** (Diff) und ein **Methoden-Abschnitt** mit allen Definitionen. |
| `summary.csv` | Eine Zeile je Modell × Modus mit allen aggregierten Kennzahlen + CI (gewichtetes Korpus-WER). |
| `per_file_metrics.csv` | Eine Zeile je Modell × Datei × Modus mit allen Rohzahlen (S/D/I/C/N …). |
| `run_config.json` | Reproduzierbarkeit: welche Modelle, Modi, Tool-Version, Zeitstempel. |

Zusätzlich, eine Ebene höher: `results/history.csv` (siehe nächster Abschnitt).

**Diagramme sind standardmäßig aus.** Mit `--plots` erzeugt der Lauf zusätzlich in
`results/<run-id>/`:

| Datei | Inhalt |
|---|---|
| `wer_vergleich_<modus>.png` | WER je Modell (mit 95-%-CI als Fehlerbalken). |
| `kennzahlen_vergleich_<modus>.png` | WER / CER / Fehlerrate / Zahlen-Fehler je Modell. |
| `verlauf_wer_<modus>.png` | WER je Modell **über alle bisherigen Läufe** (Verlauf). |
| `effizienz_<modus>.png` | Genauigkeit (WER) **vs.** Kosten bzw. RTF je Modell (nur bei vorhandenen Effizienzdaten). |

### Fehler-Alignment (Diff)

Im Report wird pro Datei der Wortvergleich farblich markiert dargestellt:

* `~~truth~~→**hyp**` – **Substitution** (falsches Wort)
* `~~truth~~` – **Deletion** (vom Modell ausgelassen)
* `**+hyp+**` – **Insertion** (vom Modell zusätzlich erzeugt)

So ist auf einen Blick erkennbar, **welche** Wörter ein Modell falsch macht – etwa
ein Rufname (`leiben`→`leuben`) oder eine Ziffer (`8`→`ach`).

---

## Verlaufsvergleich über mehrere Läufe

Jeder Lauf hängt seine Aggregat-Kennzahlen an **`results/history.csv`** an
(Spalten: `run_id, timestamp, model, mode, wer, cer, …`). Das Diagramm
`verlauf_wer_<modus>.png` zeichnet daraus das WER je Modell gruppiert nach Lauf –
so siehst du sofort, **wie eine neue Evaluierung gegen frühere Projektstände
abschneidet**.

Vergib dazu sprechende Lauf-IDs:

```bash
python evaluate.py --truth data/truth --hyp data/hypotheses/* --run-id "2026-06-06_aktuell"
```

Ohne `--run-id` wird automatisch ein Zeitstempel verwendet.

---

## CLI-Referenz

```text
python evaluate.py --truth TRUTH_DIR --hyp HYP_DIR [HYP_DIR ...] [Optionen]

  --truth   PFAD        Ordner mit Truth-JSONs (Pflicht)
  --hyp     PFAD [...]  Ein oder mehrere Hypothese-Ordner (Pflicht).
                        Globs wie data/hypotheses/* sind erlaubt.
  --out     PFAD        Basis-Ausgabeordner (Standard: results/)
  --modes   {strict,radio} [...]   Normalisierungsmodi (Standard: beide)
  --run-id  TEXT        Bezeichnung des Laufs (Standard: Zeitstempel)
  --plots               Zusätzlich PNG-Diagramme erzeugen (Standard: aus)
```

Die Master-CSV (`results/exports/<datum_zeit>_auswertung.csv`) wird immer erzeugt.

**Beispiele:**

```bash
# Alle Experiment-Ordner, beide Modi, automatische Lauf-ID
python evaluate.py --truth data/truth --hyp data/hypotheses/*

# Ein Experiment gegen den Export des Aufnahme-Tools, nur Funk-Modus, eigene Lauf-ID
python evaluate.py --truth ~/Funk_Datensatz/export \
  --hyp data/hypotheses/2027-02-15_whisper-l3_qwen3.5-9b \
  --modes radio --run-id "2027-02-15_hauptlauf"
```

---

## Wie binde ich das in ein Protokoll ein?

1. **Methodik:** Den Abschnitt „Methoden" aus `report.md` (Definitionen von WER,
   CER, Normalisierung …) direkt übernehmen – er ist als Fließtext + Tabelle formuliert.
2. **Ergebnis:** Die Vergleichstabelle aus `report.md` bzw. `summary.csv` einfügen,
   oder eigene Tabellen/Pivots aus der **Master-CSV** (`results/exports/…`) bauen.
   Modelle nach WER sortiert, mit 95-%-CI – das ist publikationstauglich.
3. **Abbildungen:** Mit `--plots` erzeugen und z. B. `wer_vergleich_radio.png` und
   `kennzahlen_vergleich_radio.png` einbinden; `verlauf_wer_radio.png` für die
   Fortschrittsdokumentation. (Alternativ Diagramme direkt in Excel aus der Master-CSV.)
4. **Fehleranalyse:** Das Alignment aus `report.md` zitieren, um typische Fehler
   (Rufnamen, Ziffern) qualitativ zu belegen.

> Für eine fertige LaTeX-`tabular`-Umgebung lässt sich `summary.csv` mit gängigen
> Tools (z. B. `pandas.DataFrame.to_latex` oder csv2latex) in Sekunden konvertieren.
> Auf Wunsch kann ein direkter LaTeX-Export ergänzt werden.

---

## Architektur / Module

```
eval_stt/
├── numbers_de.py   Deutsche Zahlwörter <-> Ziffern (Funk-Normalisierung, "zwo"=2)
├── normalize.py    Textnormalisierung (strict + radio)
├── design.py       Versuchsdesign: Faktoren aus dem Audionamen, Stufen asr/llm/llm_kb
├── loader.py       JSON/labels.json laden; Serien je Stufe ableiten; über Audio paaren
├── metrics.py      WER/CER/MER/WIL/P/R/F1/Zahlen-Acc + RTF/Kosten + Bootstrap-CI
├── alignment.py    Visuelles Fehler-Alignment (Diff) für den Report
├── plots.py        Balkendiagramme: Lauf, Verlauf, Effizienz (opt-in via --plots)
├── history.py      Fortschreiben/Lesen von results/history.csv (Schema-Migration)
├── export.py       Flache Master-CSV (Excel) – stt/llm-Spalten, Kennzahlen, Kosten
└── report.py       Erzeugt CSV + Markdown-Report
evaluate.py         CLI-Einstiegspunkt, der alles zusammenführt
run.sh              Komfort-Starter (venv + Abhängigkeiten + Lauf)
```

> 📖 Eine ausführliche Beschreibung von Datenfluss, Modulen und Designentscheidungen
> findet sich in **[`docs/architecture.md`](docs/architecture.md)**.

**Abhängigkeiten:** [`jiwer`](https://github.com/jitsi/jiwer) (etablierter
ASR-Metrik-Standard: WER/MER/WIL + Wort-Alignment) und
[`matplotlib`](https://matplotlib.org/) (Diagramme). Beide rein lokal, CPU-only.
Siehe `requirements.txt` (Python >= 3.10).

---

## Annahmen & Grenzen

- **Nur Text wird verglichen.** Zeitstempel/Segmentierung fließen nicht ein.
- **Sprache Deutsch.** Die Zahl-Normalisierung ist auf deutsche Zahlwörter
  ausgelegt (inkl. Funk-„zwo"). Für andere Sprachen müsste `numbers_de.py` erweitert
  werden.
- Der **`radio`-Modus** zerlegt Zahlen in Einzelziffern. Das ist für Koordinaten
  ideal; wer „21" als eine Einheit gegen „einundzwanzig" werten will, nutzt den
  `strict`-Modus (beide werden ohnehin ausgegeben).
- Die **Zahlen-Accuracy** ist nur im `radio`-Modus aussagekräftig (im `strict`-Modus
  sind Zahlen meist Wörter und werden mit „—" ausgewiesen).
- Bei nur **einer** Datei ist das Konfidenzintervall nicht definiert („—"). Für
  belastbare CIs werden mehrere Dateien benötigt.

---

## FAQ

**Wie füge ich ein neues Modell oder Experiment hinzu?**
ARCTA mit der neuen Modellkombination laufen lassen und die Ausgabe als eigenen
Ordner `data/hypotheses/<experiment_id>/` ablegen (gleiche Audio-Namen wie in den
Referenzen). Dann `evaluate.py` erneut starten. Jede Datei liefert automatisch die
drei Stufen `asr`, `llm` und `llm_kb`.

**Wie füge ich neue Audios hinzu?**
Die Referenz (`labels.json` aus dem Aufnahme-Tool oder Truth-JSON) nach
`data/truth/` legen und die zugehörige Hypothese in jeden Experiment-Ordner.
Gepaart wird automatisch über den Audio-Namen; fehlende Paare werden im Report als
Hinweis gemeldet.

**Wie sehe ich, was das LLM und die Wissensbasis bringen?**
In der Master-CSV nach `stufe` vergleichen: `llm` − `asr` ist der Beitrag des LLM,
`llm_kb` − `llm` der Beitrag der Wissensbasis. Für Dialekt und Funk zusätzlich nach
`variant` bzw. `channel` aufteilen.

**Warum sehe ich bei einem Modell „—" bei der Zahlen-Accuracy?**
Das passiert im `strict`-Modus (dort sind Zahlen Wörter, keine Ziffern-Token) oder
wenn die Referenz keine Ziffern enthält.

**Wo ist die eine CSV für Excel?**
`results/exports/<datum_zeit>_auswertung.csv` – eine flache Tabelle mit allem
(getrennte `stt_model`/`llm_model`, alle Kennzahlen, Kosten, Laufzeit). Die Spalten
sind in [`docs/csv-spalten.md`](docs/csv-spalten.md) erklärt. Die Datei ist nach
Datum/Uhrzeit benannt, sodass mehrere Läufe chronologisch sortieren.

**Wie bekomme ich die Diagramme?**
Diagramme sind standardmäßig **aus**. Mit `--plots` (bzw. `./run.sh --plots`) werden
sie zusätzlich in `results/<run-id>/` erzeugt.

---

## Lizenz

Copyright 2026 Ralf Hörhager. Lizenziert unter der
[Apache License 2.0](LICENSE). Änderungen je Version: [CHANGELOG.md](CHANGELOG.md).

### Verwendete Software von Dritten

Das Projekt enthält **keinen** Quellcode Dritter; die folgenden Pakete werden nur
als Abhängigkeiten installiert (`requirements.txt`). Es gelten deren Lizenzen.

| Software | Verwendung | Lizenz |
|---|---|---|
| [jiwer](https://github.com/jitsi/jiwer) | WER/MER/WIL, Wort-Alignment | Apache-2.0 |
| [matplotlib](https://matplotlib.org/) | Diagramme (`--plots`) | Matplotlib-Lizenz (PSF-basiert) |
