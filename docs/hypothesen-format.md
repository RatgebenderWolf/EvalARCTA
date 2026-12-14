# Ausgabeformat für EvalARCTA (Hypothesen, Format-Version 2)

Diese Datei legt fest, **wie ARCTA seine Ergebnisse schreiben muss**, damit
EvalARCTA ab Version 0.2.0 das Versuchsdesign der Masterarbeit auswerten kann
(RQ1 Kanal, RQ2 LLM/Wissensbasis, RQ3 Dialekt).

Das bisherige Format (Version 1: `text` + `text_raw`, flache Felder
`stt_model`, `llm_model` …) wird weiterhin gelesen, reicht aber für RQ2 nicht
aus: Es kennt keine Stufe „LLM ohne Wissensbasis“ und keine Angaben zur
Reproduzierbarkeit.

---

## 1. Grundprinzip

* **Eine JSON-Datei pro Audiodatei und Experiment-Lauf.**
* Die Datei enthält **alle drei Stufen** derselben Aufnahme:

  | Schlüssel | Stufe | Inhalt |
  |---|---|---|
  | `asr` | ASR allein | STT-Rohtext, ohne LLM |
  | `llm` | LLM-Nachkorrektur **ohne** Wissensbasis | korrigierter Text |
  | `llm_kb` | LLM-Nachkorrektur **mit** Wissensbasis | korrigierter Text |

* **Alle drei Stufen beruhen auf demselben STT-Lauf.** STT wird pro Audio genau
  einmal ausgeführt, und beide LLM-Stufen bekommen exakt denselben Rohtext und
  dieselbe Segmentierung. Nur so lässt sich ein WER-Unterschied zwischen `llm`
  und `llm_kb` allein der Wissensbasis zuschreiben (H2a).
* Zwischen `llm` und `llm_kb` darf sich **nur** der Wissensbasis-Teil des Prompts
  unterscheiden. Modell, Parameter, Systemanweisung, Kontext-Verlauf und
  Segmentierung sind identisch.

## 2. Dateiname und Ablage

```
<ausgabeordner>/<experiment_id>/<audio-stem>.json
```

Beispiel: `hyp/2027-02-15_whisper-l3_qwen3.5-9b/hochwasser_donau_A_dial_sdr.json`

Der Dateiname ist für EvalARCTA nicht maßgeblich (zugeordnet wird über das Feld
`audio`), er soll aber eindeutig sein: Pro `experiment_id` darf es jede Audiodatei
nur einmal geben.

## 3. Audio-Dateinamen und Faktoren

Die Audiodateien stammen aus dem Export des Aufnahme-Tools
[Audio_Dataset_creation](https://github.com/RatgebenderWolf/Audio_Dataset_creation)
und heißen dort:

```
<szenario>_<besetzung>_<variante>_<kanal>.wav
   │          │          │          └─ mic = Mikrofon,  sdr = Funk (PMR446 → SDR)
   │          │          └──────────── std = Standarddeutsch, dial = Dialekt
   │          └─────────────────────── Besetzung A, B, …
   └────────────────────────────────── Szenario-ID, z. B. hochwasser_donau
```

ARCTA übernimmt den Namen **unverändert** in das Feld `audio`. EvalARCTA liest
die Faktoren daraus ab. Zusätzlich schreibt ARCTA sie ausdrücklich in `factors`
(siehe unten); bei einem Widerspruch gewinnt `factors`, und EvalARCTA warnt.

Die Referenz (Wahrheit) kommt aus `labels.json` desselben Exports. Mikrofon- und
Funkspur einer Aufnahme teilen sich eine Referenz, Standard und Dialekt haben je
eine eigene.

## 4. Felder

```json
{
  "format_version": 2,
  "experiment_id": "2027-02-15_whisper-l3_qwen3.5-9b",
  "created_at": "2027-02-15T14:03:11",

  "audio": "hochwasser_donau_A_dial_sdr.wav",
  "audio_sha256": "9f2c…",
  "audio_duration_s": 412.7,
  "factors": {
    "scenario": "hochwasser_donau",
    "cast": "A",
    "variant": "dial",
    "channel": "sdr"
  },

  "arcta": {
    "version": "1.4.0",
    "git_commit": "b58279f",
    "git_dirty": false
  },

  "user_context": "",

  "stt": {
    "model": "openai/whisper-large-v3",
    "mode": "local",
    "params": { "language": "de", "beam_size": 5, "temperature": 0.0 },
    "vad": { "model": "silero-vad", "params": { "threshold": 0.5 } },
    "runtime_seconds": 31.2,
    "cost_usd": 0.0
  },

  "llm": {
    "model": "qwen3.5:9b",
    "mode": "local",
    "params": { "temperature": 0.0, "max_tokens": 2048, "seed": 42,
                "context_window_history_size": 3 }
  },

  "knowledge_base": {
    "version": "1.0",
    "sha256": "1c7e…",
    "entries": 812,
    "files": ["regeln.yaml", "funkbegriffe.yaml", "lokal.yaml"]
  },

  "outputs": {
    "asr": {
      "text": "kommando marbach von florian melk kommen …",
      "segments": [ { "start": 0.82, "end": 3.10, "text": "…" } ]
    },
    "llm": {
      "text": "Kommando Marbach von Florian Melk, kommen. …",
      "segments": [ { "start": 0.82, "end": 3.10, "text": "…" } ],
      "prompt_sha256": "77ab…",
      "runtime_seconds": 48.0,
      "cost_usd": 0.0,
      "fallbacks": 0
    },
    "llm_kb": {
      "text": "Kommando Marbach von Florian Melk, kommen. …",
      "segments": [ { "start": 0.82, "end": 3.10, "text": "…" } ],
      "prompt_sha256": "e41d…",
      "runtime_seconds": 55.3,
      "cost_usd": 0.0,
      "fallbacks": 0
    }
  }
}
```

### Pflichtfelder

| Feld | Bedeutung |
|---|---|
| `format_version` | immer `2` |
| `experiment_id` | frei wählbar, eindeutig je Experiment-Lauf (Modellkombination + Datum) |
| `audio` | Dateiname der Audiodatei, unverändert aus dem Export |
| `arcta.version`, `arcta.git_commit`, `arcta.git_dirty` | eingefrorener Software-Stand; für die Auswertung muss `git_dirty` = `false` sein |
| `stt.model`, `stt.mode` | STT-Modell mit exakter Version/Tag und local/online |
| `llm.model`, `llm.mode`, `llm.params` | LLM mit exakter Version/Tag und allen Parametern, die die Ausgabe beeinflussen |
| `knowledge_base.version`, `.sha256` | Version und Prüfsumme der eingefrorenen Wissensbasis (SHA-256 über die sortierten Dateien) |
| `outputs.asr.text` | STT-Rohtext |
| `outputs.llm.text`, `outputs.llm_kb.text` | korrigierte Texte; fehlt eine Stufe, wird sie weggelassen, nicht leer geschrieben |

### Optionale Felder

`audio_sha256`, `audio_duration_s` (für den Real-Time-Factor), `factors`,
`segments`, `stt.params`, `stt.vad`, `knowledge_base.entries`/`files`,
`*.runtime_seconds`, `*.cost_usd`, `prompt_sha256` und `fallbacks`.
`fallbacks` zählt die Funksprüche, bei denen das LLM keine gültige Antwort
lieferte und ARCTA den Rohtext übernommen hat.

## 5. Regeln für das Feld `text`

1. **Alle Funksprüche der Audiodatei, in zeitlicher Reihenfolge**, mit einem
   Leerzeichen verbunden. Kein Funkspruch darf fehlen oder doppelt vorkommen,
   auch wenn das LLM Gespräche neu gruppiert.
2. **Nur der gesprochene Wortlaut**: keine Zeitstempel, Sprecher, Rufzeichen-
   Präfixe, Nachrichtentypen, Prioritäten, Korrektur-Markierungen oder Kommentare
   des LLM.
3. Leere Segmente und Squelch-/Rausch-Platzhalter weglassen, und zwar in allen
   drei Stufen auf gleiche Weise.
4. Wenn das LLM für einen Funkspruch keine gültige Antwort liefert, gilt der
   Rohtext dieses Funkspruchs als Ausgabe. Das wird in `fallbacks` gezählt.
5. Groß- und Kleinschreibung, Satzzeichen und Zahlen als Ziffern oder Wörter sind
   egal. EvalARCTA normalisiert beides selbst.

## 6. Was für das Experiment fest sein muss

| Punkt | Vorgabe |
|---|---|
| `user_context` | leer (`""`) für alle Aufnahmen. Ein freier Kontext wäre zusätzliches Wissen, das H2a verfälscht. |
| Wissensbasis | für das ganze Experiment dieselbe `sha256`; vor der Inferenz eingefroren, danach nicht mehr geändert |
| ARCTA-Version | für das ganze Experiment derselbe `git_commit`, `git_dirty = false` |
| LLM-Parameter | `temperature = 0`; `seed` setzen, wo das Backend es erlaubt |
| Abhängigkeit zwischen Aufnahmen | keine: Jede Audiodatei wird für sich verarbeitet, kein Kontext aus anderen Aufnahmen |

## 7. Abwärtskompatibilität

EvalARCTA erkennt Version 1 daran, dass `format_version` fehlt. Solche Dateien
werden weiter wie bisher als „STT roh“ und „+ LLM“ ausgewertet, ohne Stufe
`llm_kb`.
