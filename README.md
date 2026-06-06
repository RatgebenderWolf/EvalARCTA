# EvalARCTA

**Eval**uation of **A**utomatic **R**adio **C**ommunication **T**ranscription **A**ssessment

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

---

## Was macht das Tool?

Pro Audioaufnahme liegt eine **Hypothese** (Ausgabe eines STT-Modells oder einer
LLM-Nachbearbeitung) und eine **Truth** (manuell gelabelte, korrekte Transkription)
vor. EvalARCTA:

1. lädt beide als JSON, paart sie über den Audio-Dateinamen,
2. **normalisiert** den Text (Kleinschreibung, Satzzeichen weg, Zahlbehandlung),
3. berechnet pro Datei und aggregiert pro Modell die **Fehler-Kennzahlen** (WER, CER, …),
4. schreibt **CSV-Tabellen**, einen **Markdown-Report** und **PNG-Balkendiagramme**,
5. führt einen **Verlauf** (`history.csv`) fort, sodass neue Läufe gegen frühere
   Projektstände verglichen werden können.

> **Wichtig:** Es zählt ausschließlich der **Wortinhalt**. Groß-/Kleinschreibung,
> Satzzeichen und Zeitstempel haben **keinen** Einfluss auf das Ergebnis. Beispiel:
> `"Deutschland ist schön"` und `"deutschland, ist schön"` werden als identisch gewertet.

---

## Schnellstart

```bash
# 1) In den Projektordner wechseln
cd Evaluierungs_Tool

# 2) Virtuelle Umgebung anlegen und Abhängigkeiten installieren
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3) Auswertung über alle Modellordner starten
python evaluate.py --truth data/truth --hyp data/hypotheses/*

# Ergebnisse liegen anschließend unter results/<zeitstempel>/
```

Es werden **keine GPU und keine Internetverbindung** zur Auswertung benötigt – die
Metrik-Berechnung ist leichtgewichtig und läuft auf der CPU. (Die GPU bleibt für die
vorgelagerten STT-Läufe frei.)

---

## Datenformat & Ordnerstruktur

Sowohl Truth- als auch Hypothese-Dateien sind **JSON im selben Format** (so wie es
das Audiolabeling-/STT-Tool ausgibt). Ausgewertet wird nur das Feld **`text`**;
fehlt es, werden die `segments[].text` zusammengefügt. Alles andere (Zeitstempel,
Kosten …) wird ignoriert.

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

Die **Zuordnung Truth ↔ Hypothese** erfolgt über das Feld `audio` (bzw. den
Dateinamen ohne Endung, case-insensitive). Der **Modellname** in den Reports wird
aus dem Feld `model` übernommen (falls in allen Dateien eines Ordners gleich),
sonst aus dem Ordnernamen.

Empfohlene Struktur (ein Unterordner je Modell/Projektstand):

```
Evaluierungs_Tool/
├── data/
│   ├── truth/                          # gelabelte Wahrheitsdaten (*.json)
│   │   └── FF Funkübung_03.json
│   └── hypotheses/
│       ├── parakeet-tdt-0.6b-v3/       # STT-Modell A
│       │   └── FF Funkübung_03.json
│       ├── whisper-large-v3/           # STT-Modell B
│       │   └── FF Funkübung_03.json
│       └── llm-korrektur-gpt4o/        # LLM-Nachbearbeitung
│           └── FF Funkübung_03.json
├── results/                            # erzeugte Outputs je Lauf + history.csv
├── eval_stt/                           # Python-Paket (Logik)
└── evaluate.py                         # CLI-Einstiegspunkt
```

> Eine **LLM-Nachbearbeitung** (das LLM korrigiert den STT-Text) wird einfach als
> weiterer Hypothese-Ordner behandelt. So lassen sich STT-Modelle **und** LLMs in
> derselben Tabelle vergleichen.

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

Jeder Lauf erzeugt einen Ordner `results/<run-id>/` mit:

| Datei | Inhalt |
|---|---|
| `report.md` | **Protokollfertiger** Markdown-Report: Korpus-Info, Vergleichstabellen (je Modus), Per-Datei-Tabellen, **Fehler-Alignment** (Diff) und ein **Methoden-Abschnitt** mit allen Definitionen. |
| `summary.csv` | Eine Zeile je Modell × Modus mit allen aggregierten Kennzahlen + CI. **Master-Vergleichstabelle.** |
| `per_file_metrics.csv` | Eine Zeile je Modell × Datei × Modus mit allen Rohzahlen (S/D/I/C/N …) für eigene Auswertungen/Plots. |
| `wer_vergleich_<modus>.png` | Balkendiagramm: WER je Modell (mit 95-%-CI als Fehlerbalken). |
| `kennzahlen_vergleich_<modus>.png` | Gruppiertes Balkendiagramm: WER / CER / Fehlerrate / Zahlen-Fehler je Modell. |
| `verlauf_wer_<modus>.png` | WER je Modell **über alle bisherigen Läufe** (Verlauf). |
| `run_config.json` | Reproduzierbarkeit: welche Modelle, Modi, Tool-Version, Zeitstempel. |

Zusätzlich, eine Ebene höher: `results/history.csv` (siehe nächster Abschnitt).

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
  --no-plots            Keine PNG-Diagramme erzeugen
```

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
2. **Ergebnis:** Die Vergleichstabelle aus `report.md` bzw. `summary.csv` einfügen.
   Modelle nach WER sortiert, mit 95-%-CI – das ist publikationstauglich.
3. **Abbildungen:** `wer_vergleich_radio.png` und `kennzahlen_vergleich_radio.png`
   als Abbildungen einbinden; `verlauf_wer_radio.png` für die Fortschrittsdokumentation.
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
├── loader.py       JSON laden, Truth/Hypothese über Audio-Namen paaren
├── metrics.py      WER/CER/MER/WIL/P/R/F1/Zahlen-Acc + Aggregation + Bootstrap-CI
├── alignment.py    Visuelles Fehler-Alignment (Diff) für den Report
├── plots.py        Balkendiagramme (aktueller Lauf + Verlauf) als PNG
├── history.py      Fortschreiben/Lesen von results/history.csv
└── report.py       Erzeugt CSV + Markdown-Report
evaluate.py         CLI-Einstiegspunkt, der alles zusammenführt
```

**Abhängigkeiten:** [`jiwer`](https://github.com/jitsi/jiwer) (etablierter
ASR-Metrik-Standard: WER/MER/WIL + Wort-Alignment) und
[`matplotlib`](https://matplotlib.org/) (Diagramme). Beide rein lokal, CPU-only.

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

**Kann ich die Diagramme abschalten?**
Ja, mit `--no-plots`. Die CSVs und der Markdown-Report werden trotzdem erzeugt.
