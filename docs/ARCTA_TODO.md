# TODO: Änderungen an ARCTA für die Evaluierung

Stand: 2026-12-14, geprüft gegen ARCTA `b58279f`
(„feat(validation): KI-Vorschlag Einsatzbezeichnung, Parteien als Liste“).

Grundlage ist das Exposé, v2.1, Abschnitte „Research and Evaluation Design“,
„Knowledge Base“ und „Preliminary Work“. Laut Exposé wird ARCTA nur so weit
weiterentwickelt, wie es die Evaluierung erfordert: Abschalten der Wissensbasis,
Ausgabe für die WER-Berechnung, Einfrieren der Version. Die WER selbst berechnet
EvalARCTA.

Das Zielformat der Ausgabe steht in [`hypothesen-format.md`](hypothesen-format.md).

Priorität: **P1** = ohne das sind RQ1–RQ3 nicht auswertbar, **P2** = für die
Gültigkeit der Ergebnisse nötig, **P3** = Komfort.

---

## A. Wissensbasis abschaltbar machen (RQ2, H2a/H2b)

- [ ] **P1 – Schalter `knowledge_base.enabled`** in `config/config.yaml`
  (Standard `true`), auch per Kommandozeile im Stapel-Modus setzbar (siehe B).
- [ ] **P1 – Prompt ohne Wissensbasis.** `llm_client._build_prompt()` bettet
  die Ontologie heute immer über `{ontology_yaml}` ein, und die Systemanweisung
  verweist in Regel 2 und 4 auf „die ONTOLOGIE“. Bei `enabled = false`:
  - den Ontologie-Block weglassen und
  - die Sätze, die sich auf die Ontologie beziehen, durch eine neutrale
    Formulierung ersetzen.

  Alles andere im Prompt bleibt Wort für Wort gleich. Beide Varianten als feste
  Vorlagen ablegen und im Anhang der Arbeit dokumentieren.
- [ ] **P1 – Weitere Stellen, die die Ontologie nutzen**, festlegen und
  dokumentieren:
  - `split_by_keywords()`, Zeile ~489: Segmentierung an Funk-Endwörtern
    („kommen“, „ende“ …) aus `regeln.yaml`.
  - `review_conversation()`, Zeile ~642: zweiter LLM-Durchlauf mit der Ontologie.
  - Klassifikation `message_type`/`priority` (Prompt-Regel 4).

  **Empfehlung:** Die Segmentierung bleibt in *allen* Stufen gleich, weil sie vor
  der Korrektur stattfindet und Teil des gemeinsamen STT-Laufs ist (siehe B).
  Abgeschaltet wird nur der Ontologie-Teil der *Korrektur*.
  `review_conversation()` darf den ausgewerteten `text` nicht verändern, oder
  muss im Experiment aus sein. → **Offen: Was macht `review_conversation()` genau
  mit dem Text?**
- [ ] **P2 – Prüfsumme und Version der Wissensbasis** berechnen (SHA-256 über
  die sortierten YAML-Dateien) und in jede Ausgabe schreiben.

## B. Stapel-Modus ohne Oberfläche (alle Bedingungen)

- [ ] **P1 – Kommandozeilen-Einstieg**, z. B.
  `python -m src.batch --audio <export-ordner> --out <hyp-ordner> --experiment-id <id>`:
  - Liest alle `*_mic.wav` und `*_sdr.wav` aus dem Export des Aufnahme-Tools
    (`export/<szenario>/<besetzung>/<variante>/`).
  - Je Audio: Vorverarbeitung + VAD + STT **einmal**, danach LLM-Korrektur
    **zweimal** auf denselben Rohsegmenten (ohne und mit Wissensbasis).
  - Schreibt eine Datei nach Format-Version 2.
- [ ] **P1 – Kein Streamlit-Zustand im Stapel-Modus.** Die Logik aus
  `frontend/views.py` (STT-Schleife, `_refine_conversations`, Statistik)
  in eine Backend-Funktion verschieben, die Oberfläche und Stapel-Modus
  gemeinsam nutzen. So rechnen beide gleich.
- [ ] **P1 – `user_context` im Experiment leer** (Stapel-Modus setzt `""`).
  Heute kommt er aus dem Textfeld im Browser und landet im Prompt.
- [ ] **P2 – Jede Audiodatei für sich verarbeiten.** Kein LLM-Kontextverlauf
  (`context_window_history_size`) über Dateigrenzen hinweg, Kostenzähler je Datei
  zurücksetzen.
- [ ] **P2 – Fortsetzen nach Abbruch:** Audios, für die schon eine gültige
  Ausgabe vorliegt, überspringen (Online-Kosten, lange Läufe).
- [ ] **P3 – Fortschrittsanzeige und Protokoll** (`work/batch.log`) mit
  Fehlern je Audio.

## C. Ausgabe (Exporter)

- [ ] **P1 – `exporter.build_evaluation_data()` auf Format-Version 2 umstellen**
  (siehe `hypothesen-format.md`): `outputs.asr/llm/llm_kb`, `factors`,
  `stt`/`llm`/`knowledge_base`/`arcta`-Blöcke.
- [ ] **P1 – Vollständigkeit von `text` sicherstellen:** Alle Funksprüche in
  zeitlicher Reihenfolge, keiner doppelt oder verloren. Das gilt auch, wenn
  `_refine_conversations` Gespräche umgruppiert. Heute wird ein Funkspruch ohne
  `refined_text` in `text` stillschweigend weggelassen, bleibt aber in `text_raw`.
  Das erhöht die WER der LLM-Stufe künstlich. Stattdessen den Rohtext einsetzen
  und in `fallbacks` zählen.
- [ ] **P2 – Ablage** unter `<out>/<experiment_id>/<audio-stem>.json` statt
  `<stem>_<datum>_<zeit>.json`.
- [ ] **P2 – Fallback-Zähler**: `_fallback_result()` (ungültiges LLM-JSON)
  je Stufe zählen und ausgeben.

## D. Reproduzierbarkeit / Einfrieren

- [ ] **P1 – Version und Git-Stand** (`git rev-parse --short HEAD`, `dirty`) in
  jede Ausgabe schreiben. Der Stapel-Modus bricht ab, wenn der Arbeitsbaum nicht
  sauber ist (abschaltbar mit `--allow-dirty` für Testläufe).
- [ ] **P1 – Alle Parameter, die die Ausgabe beeinflussen, protokollieren:**
  - STT: Modell und Version, Sprache, Beam, Temperatur, VAD-Parameter.
  - LLM: Modell-Tag (bei Ollama der Digest), `temperature`, `max_tokens`,
    `seed`, Kontextgröße.
  - Prüfsumme des Prompts je Stufe.
- [ ] **P2 – `seed`** an Ollama und, wo unterstützt, an OpenRouter übergeben.
  Online-Modelle können trotz `temperature = 0` schwanken; das als Grenze in der
  Arbeit nennen.
- [ ] **P2 – Git-Tag** für den eingefrorenen Stand, z. B. `eval-freeze-1`, vor
  der Inferenz (Meilenstein M3).

## E. Wissensbasis vervollständigen (Exposé, Abschnitt „Knowledge Base“)

Ist-Stand der Dateien in `config/ontology/`:

| Inhalt laut Exposé | Stand | Offen |
|---|---|---|
| 76 Feuerwehren des BFKDO Melk in 5 Abschnitten | 76 in 5 Abschnitten ✔ | – |
| 3 Betriebsfeuerwehren | `organizations`: 3 – prüfen, ob es die Betriebsfeuerwehren sind | Zuordnung prüfen |
| alle Ortschaften im Bezirk Melk (Wikipedia-Liste) | **fehlt** | ergänzen |
| ca. 20 allgemeine Fahrzeug-Rufnamen | 21 ✔ | – |
| organisationsübergreifende Rufnamen | 7 | Vollständigkeit prüfen |
| Verfahrensregeln NÖ-Funkordnung | `regeln.yaml` (Schlüsselwörter, Buchstabieralphabet …) | Quelle angeben |

- [ ] **P1 – Ortschaften Bezirk Melk** aus der im Exposé genannten Quelle
  (de.wikipedia.org, „Liste der Ortschaften im Bezirk Melk“) ergänzen, mit
  Abrufdatum.
- [ ] **P2 – Unabhängigkeit von den Test-Skripten prüfen.** Die heutige
  Ontologie wurde an den Übungsaufnahmen (Hochwasser, Brand …) entwickelt.
  Einträge, die nur aus den Skripten stammen, sind problematisch: die
  Dialekt-Synonyme (`synonyms`, 4 Einträge) und Beispiele im Prompt wie
  „tank leiding → Tank Leiben“. Sie entfernen oder mit einer öffentlichen Quelle
  belegen. Sonst ist H2a durch Datenleck verzerrt.
- [ ] **P2 – Quelle je Abschnitt** im YAML angeben (URL + Abrufdatum).
- [ ] **P2 – Einfrieren:** Version `2.0` setzen, Prüfsumme notieren, danach
  keine Änderungen mehr (Exposé: „will not be adjusted based on the evaluation
  results“).

## F. Tests

- [ ] **P1 – Ohne Wissensbasis taucht kein Ontologie-Inhalt im Prompt auf**
  (Test auf den gebauten Prompt).
- [ ] **P1 – Bis auf den Wissensbasis-Teil sind beide Prompts identisch.**
- [ ] **P1 – Die Ausgabe ist gültig nach Format-Version 2**, und `text` enthält
  alle Funksprüche, auch bei LLM-Fallback.
- [ ] **P2 – Stapel-Modus** mit einem kurzen Test-Audio und simuliertem
  STT/LLM durchlaufen lassen.

---

## Nicht nötig (laut Exposé außerhalb des Umfangs)

- Training oder Fine-Tuning von ASR-Modellen
- Echtzeitverarbeitung
- Änderungen an Oberfläche, PDF-Protokoll oder Human-in-the-Loop-Validierung,
  soweit sie die Auswertung nicht berühren
- Aufnahme-Werkzeug: das übernimmt
  [Audio_Dataset_creation](https://github.com/RatgebenderWolf/Audio_Dataset_creation)
