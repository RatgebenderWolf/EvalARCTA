# Master-CSV – Spaltenbeschreibung

Diese Datei beschreibt jede Spalte der **Master-CSV**, die EvalARCTA bei jedem
Lauf erzeugt:

```
results/exports/<JJJJ-MM-TT_HHMMSS>_auswertung.csv
```

Der Dateiname enthält Datum und Uhrzeit, damit die Exporte chronologisch
sortieren. Die Datei ist **UTF-8 mit BOM** kodiert (Excel zeigt Umlaute korrekt),
verwendet **Semikolon (`;`) als Spaltentrenner** und **Komma (`,`) als
Dezimaltrennzeichen** – so öffnet ein deutsch eingestelltes Excel die Datei
direkt korrekt in Spalten, mit Zahlen als Zahlen. (Dasselbe Format gilt für die
Detail-CSVs `summary.csv`/`per_file_metrics.csv` und für `history.csv`.)

**Granularität:** Eine Zeile = ein **Audio** × ein **Modell** × ein
**Normalisierungsmodus** × eine **Stufe**. Beispiel Masterarbeit: 12 Szenarien ×
4 Audios (std/dial × mic/sdr) = 48 Audios, 1 STT- + 1 LLM-Modell mit 3 Stufen
(`asr`, `llm`, `llm_kb`) und 2 Modi ergeben 48 × 3 × 2 = **288 Zeilen**.

## Grundbegriffe (für die Fehlerformeln)

Der Vergleich erfolgt auf **Wortebene** nach Normalisierung. Aus dem Wort-
Alignment (jiwer) ergeben sich vier Zählgrößen:

| Symbol | Bedeutung |
|---|---|
| **C** | *hits* – korrekt erkannte Wörter |
| **S** | *substitutions* – ersetzte Wörter (falsches Wort an richtiger Stelle) |
| **D** | *deletions* – ausgelassene Wörter (in Truth, fehlen in Hypothese) |
| **I** | *insertions* – zusätzliche Wörter (in Hypothese, nicht in Truth) |
| **N** | Referenzwörter der Truth, `N = C + S + D` |

**Normalisierungsmodus** (Spalte `mode`):
- **strict** – wörtlicher Vergleich (klein, Satzzeichen entfernt, Umlaute bleiben).
- **radio** – wie strict, zusätzlich deutsche Zahlwörter → einzelne Ziffern
  (z. B. „einundzwanzig" → `2 1`, „zwo" → `2`). Für Funk-/Koordinatengenauigkeit.

**Stufe** (Spalte `stufe`, ab 0.2.0):
- **asr** – die rohe Ausgabe des Spracherkenners, ohne LLM.
- **llm** – LLM-Nachkorrektur **ohne** Wissensbasis.
- **llm_kb** – LLM-Nachkorrektur **mit** Wissensbasis.

Bis 0.1.0 hießen die Werte `STT roh` und `STT+LLM`. Korrigierte Ausgaben im alten
Dateiformat werden als `llm_kb` geführt, weil ARCTA die Wissensbasis bis dahin
immer im Prompt hatte.

**Faktoren** (Spalten `scenario`, `cast`, `variant`, `channel`): aus dem
Audionamen `<szenario>_<besetzung>_<variante>_<kanal>.wav` des Aufnahme-Tools
gelesen. `variant` = `std` (Standarddeutsch) / `dial` (Dialekt), `channel` =
`mic` (Mikrofon) / `sdr` (Funk). Bei Audios mit anderem Namensschema leer.

---

## Spalten im Detail

### Identifikation & Kontext

| Spalte | Beschreibung |
|---|---|
| `run_id` | Bezeichnung des Laufs (z. B. `2026-06-16_4modelle`). |
| `timestamp` | Startzeitpunkt des Laufs (`JJJJ-MM-TT HH:MM:SS`). |
| `mode` | Normalisierungsmodus: `strict` oder `radio` (s. o.). |
| `stufe` | `asr`, `llm` oder `llm_kb` (s. o.). |
| `stt_model` | Verwendetes Spracherkennungsmodell. |
| `llm_model` | Verwendetes Korrektur-LLM; **leer** bei Stufe `asr`. |
| `experiment_id` | Experiment-Lauf von ARCTA (nur Format 2, sonst leer). |
| `scenario` | Szenario-ID, z. B. `hochwasser_donau`. |
| `cast` | Besetzung (`A`, `B`, …). |
| `variant` | `std` oder `dial`. |
| `channel` | `mic` oder `sdr`. |
| `audio` | Dateiname des Audios (Paarungsschlüssel zu den Truth-Daten). |
| `duration_s` | Audiodauer in Sekunden (aus den Truth-Daten). |

### Zählgrößen des Wort-Alignments

| Spalte | Beschreibung | Formel |
|---|---|---|
| `n_ref` | Referenzwörter der Truth (N) | `N = C + S + D` |
| `n_hyp` | Wörter in der Hypothese | `n_hyp = C + S + I` |
| `hits` | Korrekt erkannte Wörter (C) | — |
| `substitutions` | Ersetzungen (S) | — |
| `deletions` | Auslassungen (D) | — |
| `insertions` | Einfügungen (I) | — |

### Fehler- und Genauigkeitskennzahlen (0–1, je niedriger der Fehler, desto besser)

| Spalte | Name | Formel | Hinweis |
|---|---|---|---|
| `wer` | Word Error Rate | `(S + D + I) / N` | Standard-ASR-Maß. Kann >1 werden (viele Einfügungen). |
| `cer` | Character Error Rate | `Zeichen-Editierdistanz / Referenzzeichen` | Auf normalisiertem Text; robuster bei kleinen Tippfehlern. |
| `mer` | Match Error Rate | `(S + D + I) / (S + D + I + C)` | Wie WER, aber auf 0–1 begrenzt. |
| `wil` | Word Information Lost | `1 − (C/N) · (C/n_hyp)` | Anteil verlorener Wortinformation. |
| `wip` | Word Information Preserved | `(C/N) · (C/n_hyp)` | `wip = 1 − wil`. |
| `accuracy` | Wortgenauigkeit (WRR) | `1 − WER` | „Word Recognition Rate". |
| `precision` | Präzision | `C / n_hyp` | Anteil korrekter Wörter an allen ausgegebenen. |
| `recall` | Trefferquote | `C / N` | Anteil korrekt erkannter an allen Referenzwörtern. |
| `f1` | F1-Maß | `2 · (P · R) / (P + R)` | Harmonisches Mittel aus Precision (P) und Recall (R). |

### Zahlen-/Zifferngenauigkeit (für Koordinaten, Rufnamen, Mengen)

| Spalte | Beschreibung | Formel |
|---|---|---|
| `num_ref` | Anzahl Ziffern-Token in der Referenz (nach Radio-Normalisierung). | — |
| `num_hits` | Davon korrekt erkannte Ziffern (im Alignment als „gleich" markiert). | — |
| `num_accuracy` | Ziffern-Trefferquote | `num_hits / num_ref` |

> `num_accuracy` ist **leer**, wenn das Audio keine Ziffern enthält (`num_ref = 0`).
> Im Modus `strict` gibt es i. d. R. keine Ziffern-Token (Zahlwörter bleiben
> Wörter), daher ist die Spalte dort meist leer – aussagekräftig im Modus `radio`.

### Effizienz: Kosten und Laufzeit

| Spalte | Beschreibung | Formel |
|---|---|---|
| `stt_cost_usd` | Kosten der STT-Stufe in USD (aus `stt_cost_usd`). | — |
| `llm_cost_usd` | Kosten der LLM-Stufe in USD (aus `llm_cost_usd`); leer bei Stufe `asr`. | — |
| `cost_usd_total` | Gesamtkosten der Zeile | `asr`: `stt_cost_usd` · `llm`/`llm_kb`: `stt_cost_usd + llm_cost_usd` |
| `stt_runtime_s` | Laufzeit der STT-Stufe in Sekunden (aus `stt_runtime_seconds`). | — |
| `llm_runtime_s` | Laufzeit der LLM-Stufe in Sekunden; leer bei Stufe `asr`. | — |
| `runtime_s_total` | Gesamtlaufzeit der Zeile | `asr`: `stt_runtime_s` · `llm`/`llm_kb`: `stt_runtime_s + llm_runtime_s` |
| `rtf` | Real-Time-Factor | `runtime_s_total / duration_s` |

> **RTF-Lesart:** `rtf < 1` = schneller als Echtzeit, `rtf > 1` = langsamer.
> Leere Zellen bei Kosten/Laufzeit bedeuten, dass das Feld in den Eingabedaten
> nicht vorhanden war.

---

## Auswertung in Excel – typische Pivot-Tabellen

- **Modelle vergleichen:** Pivot mit Zeilen = `stt_model`, Filter `stufe = llm_kb`
  und `mode = radio`, Werte = Mittelwert von `wer`, `accuracy`, `num_accuracy`,
  `cost_usd_total`, `rtf`.
- **Dateien vergleichen:** Pivot mit Zeilen = `audio` (gleiche Filter), Werte =
  Mittelwert von `wer` → zeigt, welche Audios generell schwer sind.
- **Nutzen der LLM-Korrektur und der Wissensbasis (RQ2):** Zeilen = `stt_model`,
  Spalten = `stufe`, Werte = Mittelwert `wer` → asr vs. llm vs. llm_kb.
- **Dialekt und Funk (RQ1, RQ3):** Zeilen = `variant`, Spalten = `channel`,
  Filter `stufe`, Werte = Mittelwert `wer`.

> **Hinweis zur Mittelung:** Ein Pivot-Mittelwert über die Dateien ist der
> *Makro-Durchschnitt* (jede Datei gleich gewichtet). Das tool-interne
> Korpus-WER in `results/<run_id>/summary.csv` ist dagegen *gewichtet*
> (`Σ Fehler / Σ Referenzwörter`) und kann daher leicht abweichen.
