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

Entwickelt für die Auswertung von **Feuerwehr-/BOS-Sprechfunk-Übungen** (deutsche
Sprache), bei denen Koordinaten und Rufnamen korrekt erkannt werden müssen. Ziel:
**objektiv vergleichen, welches STT-Modell und welches LLM für die eigene Anwendung
am besten geeignet sind** – und den Fortschritt über mehrere Projektstände dokumentieren.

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

Pro Audioaufnahme liegt eine **Hypothese** (Ausgabe eines STT-Modells oder einer
LLM-Nachbearbeitung) und eine **Truth** (manuell gelabelte, korrekte Transkription)
vor. EvalARCTA:

1. lädt beide als JSON, paart sie über den Audio-Dateinamen,
2. **normalisiert** den Text (Kleinschreibung, Satzzeichen weg, Zahlbehandlung),
3. berechnet pro Datei und aggregiert pro Modell die **Fehler-Kennzahlen** (WER, CER, …),
4. schreibt als **Hauptergebnis eine flache Master-CSV** (`results/exports/<datum_zeit>_auswertung.csv`)
   mit getrennten Spalten für `stt_model`/`llm_model`, alle Kennzahlen, Kosten und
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
#    (flache Pipeline-Dateien ODER ein Ordner je Modell – beides geht)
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

Truth- und Hypothese-Dateien sind **JSON**. Ausgewertet wird das Feld **`text`**;
fehlt es, werden die `segments[].text` zusammengefügt. Es werden **zwei Formate**
unterstützt:

**a) Klassisch** (ein Modell je Unterordner):

```json
{
  "audio": "FF Funkübung_03.wav",
  "duration": 31.831,
  "language": "de",
  "model": "nvidia/parakeet-tdt-0.6b-v3",
  "text": "Feuerwehr Leiben von Feuerwehr Lehen. ...",
  "segments": [ { "start": 0.0, "end": 2.19, "text": "..." } ]
}
```

**b) Pipeline-Format** (rohes STT **und** optionale LLM-Korrektur in *einer*
Datei, flach in `data/hypotheses/` abgelegt):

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

Aus einer Pipeline-Datei werden **automatisch bis zu zwei Auswertungs-Serien**
abgeleitet: die rohe STT-Ausgabe (`… (STT roh)`, aus `text_raw`) und die
korrigierte Ausgabe (`… + <llm_model>`, aus `text`). So ist direkt ablesbar, wie
viel die LLM-Nachbearbeitung verbessert. Sind `*_runtime_seconds`/`*_cost_usd`
befüllt, fließen sie als **Laufzeit, Kosten und Real-Time-Factor** in Report und
`summary.csv` ein (roh = nur STT-Anteil, korrigiert = STT + LLM).

Die **Zuordnung Truth ↔ Hypothese** erfolgt über das Feld `audio` (bzw. den
Dateinamen ohne Endung, case-insensitive) – der Hypothese-Dateiname selbst (z. B.
mit Zeitstempel) ist egal. Der **Modellname** wird aus `stt_model`/`llm_model`
gebildet, sonst aus `model`, sonst aus dem Ordnernamen.

Mögliche Strukturen (beide funktionieren, auch gemischt):

```
EvalARCTA/
├── data/
│   ├── truth/                              # gelabelte Wahrheitsdaten (*.json)
│   │   ├── Ausrückemeldung_gelabelt.json
│   │   └── Brandeinsatz_gelabelt.json
│   └── hypotheses/
│       ├── parakeet und deepseek v4/       # ein Ordner je Modell(-Pipeline) …
│       │   ├── Ausrückemeldung_….json      #   … mit je einer Pipeline-Datei pro Audio
│       │   └── Brandeinsatz_….json
│       ├── whisper-large-v3 und deepseek v4/
│       │   └── …
│       └── Ausrückemeldung_….json          # ODER flache Pipeline-Dateien direkt hier
├── results/
│   ├── exports/                            # ← Master-CSVs (eine je Lauf, nach Datum/Zeit)
│   ├── <run-id>/                           # Detail/Audit je Lauf (report.md, summary.csv …)
│   └── history.csv                         # Verlauf über alle Läufe
├── docs/                                   # architecture.md, csv-spalten.md
├── eval_stt/                               # Python-Paket (Logik)
├── evaluate.py                             # CLI-Einstiegspunkt
└── run.sh                                  # Komfort-Starter
```

> **STT vs. STT+LLM:** Liegen in einer Datei sowohl `text_raw` (rohes STT) als auch
> `text` (LLM-korrigiert), erzeugt das Tool daraus **zwei Serien** (`… (STT roh)` und
> `… + <llm_model>`). So stehen reine STT-Modelle **und** die LLM-Korrektur in
> derselben Vergleichstabelle. Die Modell-Unterordner dürfen Leerzeichen enthalten.

---

### Neu in 0.2.0: Daten aus dem Versuchsdesign der Masterarbeit

* **Referenzen direkt aus dem Aufnahme-Tool:** Liegt im Truth-Ordner der Export von
  [Audio_Dataset_creation](https://github.com/RatgebenderWolf/Audio_Dataset_creation)
  (`export/<szenario>/<besetzung>/<variante>/labels.json`), werden alle
  `labels.json` rekursiv gelesen. Jede gilt für die Mikrofon- **und** die Funkspur
  derselben Aufnahme.

  ```bash
  python evaluate.py --truth ~/Funk_Datensatz/export --hyp hyp/<experiment_id>
  ```

* **Hypothesen im Format 2:** eine Datei je Audio mit den Stufen `asr`, `llm` (ohne
  Wissensbasis) und `llm_kb` (mit Wissensbasis). Spezifikation für ARCTA:
  **[`docs/hypothesen-format.md`](docs/hypothesen-format.md)**. Was dafür in ARCTA
  noch zu tun ist: [`docs/ARCTA_TODO.md`](docs/ARCTA_TODO.md).
* **Faktoren** (Szenario, Besetzung, Sprechweise `std`/`dial`, Kanal `mic`/`sdr`)
  werden aus dem Audionamen `<szenario>_<besetzung>_<variante>_<kanal>.wav`
  gelesen und als eigene Spalten in die Master-CSV geschrieben.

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
# Alle Modellordner, beide Modi, automatische Lauf-ID
python evaluate.py --truth data/truth --hyp data/hypotheses/*

# Nur zwei bestimmte Modelle, nur Funk-Modus, eigene Lauf-ID
python evaluate.py --truth data/truth \
  --hyp data/hypotheses/whisper-large-v3 data/hypotheses/parakeet-tdt-0.6b-v3 \
  --modes radio --run-id "2026-06-06_stt_only"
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

**Wie füge ich ein neues Modell hinzu?**
Neuen Unterordner unter `data/hypotheses/<modellname>/` anlegen, die JSONs hineinlegen
(gleiche Audio-Dateinamen wie in `data/truth/`) und `evaluate.py` erneut laufen lassen.

**Wie füge ich neue Audios hinzu?**
Truth-JSON nach `data/truth/` legen und die zugehörige Hypothese-JSON in jeden
Modellordner. Gepaart wird automatisch über den Audio-Namen; fehlende Paare werden
im Report als Hinweis gemeldet.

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
