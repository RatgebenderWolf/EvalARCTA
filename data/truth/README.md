# data/truth/ – Referenzen (Wahrheit)

Hier liegen die korrekten Transkripte, gegen die verglichen wird. Zwei Formen
sind möglich, auch gemischt.

## a) Export des Aufnahme-Tools (empfohlen)

Den Ordner `export/` von
[Audio_Dataset_creation](https://github.com/RatgebenderWolf/Audio_Dataset_creation)
hierher kopieren (oder direkt mit `--truth <pfad>/export` angeben). EvalARCTA
sucht alle `labels.json` in Unterordnern:

```
data/truth/
└── <szenario>/<besetzung>/<std|dial>/labels.json
```

Jede `labels.json` gilt für beide Spuren derselben Aufnahme,
`<szenario>_<besetzung>_<variante>_mic.wav` und `…_sdr.wav`. Als Referenztext
dienen die `segments[].text` in ihrer Reihenfolge. Die WAV-Dateien werden nicht
gebraucht.

## b) Einzelne JSON-Dateien

Eine Datei `*.json` pro Audio, direkt in diesem Ordner:

```json
{
  "audio": "Brandeinsatz.wav",
  "duration": 31.8,
  "text": "Florian Melk von Tank Leiben kommen …"
}
```

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `audio` | ✔ | Name der Audiodatei; darüber wird mit den Hypothesen gepaart (ohne Endung, Groß-/Kleinschreibung egal) |
| `text` | ✔ | Referenztext. Fehlt er, werden `segments[].text` verbunden |
| `duration` | | Audiodauer in Sekunden (für den Real-Time-Factor) |

Der Dateiname der JSON-Datei ist egal.
