# data/ – Eingabedaten (nicht im Repository)

Dieser Ordner enthält die Daten, die EvalARCTA auswertet. Die Daten selbst
werden **nicht** zu GitHub hochgeladen (siehe `.gitignore`); versioniert sind
nur diese Hinweisdateien.

```
data/
├── truth/        Referenzen (Wahrheit)       → siehe truth/README.md
└── hypotheses/   Ausgaben von ARCTA (STT/LLM) → siehe hypotheses/README.md
```

Standardaufruf mit diesen Ordnern:

```bash
./run.sh
# entspricht: python evaluate.py --truth data/truth --hyp data/hypotheses/*
```

Die Ordner sind nur ein Vorschlag. Mit `--truth` und `--hyp` kann jeder andere
Pfad angegeben werden, z. B. direkt der Export-Ordner des Aufnahme-Tools.

Weitere Unterordner (z. B. `data/alt/` für ältere Läufe) sind erlaubt und
werden ebenfalls nicht hochgeladen. Sie werden nur ausgewertet, wenn sie
ausdrücklich mit `--hyp` angegeben werden.
