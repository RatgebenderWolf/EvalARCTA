# Änderungsprotokoll

Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
Versionsnummern nach [Semantic Versioning](https://semver.org/lang/de/).

## [0.2.0] – in Arbeit

Ziel: EvalARCTA bildet das Versuchsdesign des Exposés ab (Masterarbeit „Evaluating
Knowledge-Based LLM Post-Correction for ASR of Dialectal Fire Department Radio
Communications in Lower Austria“, RQ1–RQ3 / H1–H3).

### Hinzugefügt
- `LICENSE` (Apache License 2.0), KI-/Haftungshinweis am Anfang des README,
  Abschnitt „Lizenz“ mit Drittsoftware im README.
- `CHANGELOG.md` (diese Datei).
- `docs/hypothesen-format.md`: verbindliche Spezifikation, wie ARCTA seine
  Ausgabe schreiben muss, damit EvalARCTA sie auswerten kann (Faktoren
  Sprechweise/Kanal/Stufe, Metadaten zur Reproduzierbarkeit).
- `docs/ARCTA_TODO.md`: Liste der nötigen Änderungen an ARCTA (KB-Schalter,
  Stapel-Modus, Ausgabeformat, Einfrieren der Version und der Wissensbasis).
- Neues Modul `eval_stt/design.py`: liest Szenario, Besetzung, Sprechweise
  (`std`/`dial`) und Kanal (`mic`/`sdr`) aus dem Audionamen
  `<szenario>_<besetzung>_<variante>_<kanal>.wav` des Aufnahme-Tools.
- Referenzen direkt aus dem Export von
  [Audio_Dataset_creation](https://github.com/RatgebenderWolf/Audio_Dataset_creation):
  Alle `labels.json` im Truth-Ordner werden rekursiv gelesen; jede gilt für
  Mikrofon- und Funkspur derselben Aufnahme.
- Hypothesen im Format 2 (`format_version: 2`): je Datei die Stufen `asr`, `llm`
  und `llm_kb` als getrennte Serien, z. B. `whisper + qwen | LLM+KB`.
- Master-CSV: neue Spalten `experiment_id`, `scenario`, `cast`, `variant`,
  `channel`.
- Funktionstest: eigener Testdatensatz (2 Szenarien × std/dial × mic/sdr,
  Format 2) und Prüfungen für Faktoren, `labels.json` und Format 2.

### Geändert
- Versionsnummer neu angesetzt: Der bisherige Stand (intern `1.0.0`) heißt jetzt
  `0.1.0`; in Arbeit ist `0.2.0` (`__version__ = "0.2.0.dev0"`).
- **Master-CSV, Spalte `stufe`:** Werte heißen jetzt `asr` / `llm` / `llm_kb`
  statt `STT roh` / `STT+LLM`. Korrigierte Ausgaben im alten Format werden als
  `llm_kb` geführt, weil ARCTA die Wissensbasis bis dahin immer genutzt hat.
  Excel-Pivots mit Filter auf die alten Werte müssen angepasst werden.
- README, `docs/architecture.md`, `docs/csv-spalten.md` und der Methodentext im
  Report beschreiben die Auswertung jetzt in drei Stufen: `asr` (reiner
  STT-Output), `llm` (STT + LLM ohne Wissensbasis) und `llm_kb` (STT + LLM mit
  Wissensbasis).
- Der End-to-End-Test nutzt nicht mehr `data/hypotheses/`, sondern erzeugt
  seine Testdaten selbst. Bisher schlug er fehl, sobald dort keine
  Modell-Unterordner lagen.

### Geplant (noch offen)
- Gepaarter Bootstrap auf Szenario-Ebene (Bisani & Ney 2004) für die Effekte
  Dialekt, Kanal, LLM und Wissensbasis; Ergebnistabelle H1–H3.
- Entity-Fehlerrate für Rufnamen und Ortsnamen.
- Normalisierung nach Exposé: einheitliche Schreibweise von Rufnamen/Orten.

### Festgelegt
- **Zahlen-Regel für die Masterarbeit:** maßgeblich ist der `radio`-Modus, weil
  der Inhalt zählt. Alle Zahlen werden in Einzelziffern zerlegt:
  „einundzwanzig“, „21“ und „zwo eins“ ergeben alle `2 1`. Der bestehende
  `radio`-Modus tut das bereits; `strict` bleibt als Zusatzangabe.

## [0.1.0] – 2026-06-29

Erster Stand, entstanden in der Projektphase (Commits `a703762`, `d823c9e`,
`00180e4`). Intern damals als `1.0.0` geführt.

### Funktionsumfang
- Vergleich von STT- und STT+LLM-Transkriptionen mit gelabelten Referenzen
  (JSON) auf Wortebene; Paarung über den Audio-Dateinamen.
- Zwei Eingabeformate: ein Ordner je Modell oder flache Pipeline-Dateien von
  ARCTA mit `text_raw` (STT roh) und `text` (LLM-korrigiert); daraus werden
  automatisch zwei Serien „STT roh“ und „+ LLM“ gebildet.
- Normalisierung in zwei Modi: `strict` (wortwörtlich) und `radio` (Zahlwörter
  → Einzelziffern, Funk-„zwo“ = 2).
- Kennzahlen: WER, CER, MER, WIL/WIP, Precision/Recall/F1, Zahlen-Accuracy,
  Laufzeit, Real-Time-Factor und Kosten. Korpus-WER gewichtet
  (Σ Fehler / Σ Referenzwörter), dazu Mittelwert ± Streuung und
  95-%-Bootstrap-Konfidenzintervall je Modell (Resampling über Dateien).
- Ausgaben: Master-CSV je Lauf in `results/exports/` (deutsches Excel-Format:
  `;` und Dezimalkomma, UTF-8 mit BOM), `summary.csv`, `per_file_metrics.csv`,
  `report.md` mit Fehler-Alignment und Methodenteil, `run_config.json`,
  Verlauf über alle Läufe in `results/history.csv`.
- Diagramme (WER-Vergleich, Kennzahlen, Verlauf, Effizienz) optional mit `--plots`.
- Funktionstest ohne Test-Framework: `python tests/test_functions.py`.
- Testdaten: 7 Übungsaufnahmen, ausgewertet mit vier STT-Modellen
  (parakeet, Whisper large-v3, Voxtral Mini, mai-transcribe) + DeepSeek V4.

[0.2.0]: https://github.com/RatgebenderWolf/EvalARCTA/compare/00180e4...HEAD
[0.1.0]: https://github.com/RatgebenderWolf/EvalARCTA/commit/00180e4
