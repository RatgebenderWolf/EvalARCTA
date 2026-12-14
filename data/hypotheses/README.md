# data/hypotheses/ – Ausgaben von ARCTA

Hier liegen die maschinellen Transkripte, die bewertet werden. Gepaart wird mit
den Referenzen in `data/truth/` über das Feld `audio`.

## Empfohlen: ein Ordner je Experiment (Format 2)

```
data/hypotheses/
└── <experiment_id>/
    ├── <szenario>_<besetzung>_std_mic.json
    ├── <szenario>_<besetzung>_std_sdr.json
    ├── <szenario>_<besetzung>_dial_mic.json
    └── <szenario>_<besetzung>_dial_sdr.json
```

Jede Datei enthält die drei Stufen `asr`, `llm` (ohne Wissensbasis) und
`llm_kb` (mit Wissensbasis) für ein Audio. Das vollständige Format steht in
[`docs/hypothesen-format.md`](../../docs/hypothesen-format.md).

Minimalbeispiel:

```json
{
  "format_version": 2,
  "experiment_id": "2027-02-15_whisper-l3_qwen3.5-9b",
  "audio": "hochwasser_donau_A_dial_sdr.wav",
  "stt": { "model": "openai/whisper-large-v3", "mode": "local" },
  "llm": { "model": "qwen3.5:9b", "mode": "local" },
  "outputs": {
    "asr":    { "text": "…" },
    "llm":    { "text": "…" },
    "llm_kb": { "text": "…" }
  }
}
```

## Ebenfalls möglich: älteres Format

Dateien mit `text` (LLM-korrigiert) und `text_raw` (STT roh), entweder flach in
diesem Ordner oder in einem Unterordner je Modell. Sie werden als Stufen `asr`
und `llm_kb` ausgewertet (siehe Haupt-README, Abschnitt „Datenformat“).

## Hinweise

- Der Dateiname ist egal; maßgeblich ist das Feld `audio`.
- Pro Experiment-Ordner darf jedes Audio nur einmal vorkommen.
- Ältere Läufe, die nicht mehr mit ausgewertet werden sollen, in einen anderen
  Ordner verschieben (z. B. `data/alt/`). `./run.sh` wertet alles unter
  `data/hypotheses/` aus.
