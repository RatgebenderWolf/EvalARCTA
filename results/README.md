# results/ – Ergebnisse (nicht im Repository)

Dieser Ordner wird von `evaluate.py` befüllt; hier muss nichts von Hand
abgelegt werden. Die Ergebnisse werden **nicht** zu GitHub hochgeladen.

```
results/
├── exports/
│   └── <JJJJ-MM-TT_HHMMSS>_auswertung.csv   Master-CSV je Lauf (Hauptergebnis, deutsches Excel)
├── <run-id>/
│   ├── report.md                Report mit Tabellen, Fehler-Alignment, Methoden
│   ├── summary.csv              Kennzahlen je Modell × Modus
│   ├── per_file_metrics.csv     Kennzahlen je Modell × Datei × Modus
│   ├── run_config.json          Einstellungen und Tool-Version des Laufs
│   └── *.png                    Diagramme (nur mit --plots)
└── history.csv                  Verlauf über alle Läufe
```

Spalten der Master-CSV: [`docs/csv-spalten.md`](../docs/csv-spalten.md).
Ein anderer Ausgabeordner lässt sich mit `--out <pfad>` wählen.
