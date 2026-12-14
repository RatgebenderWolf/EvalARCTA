#!/usr/bin/env bash
#
# run.sh – EvalARCTA bequem starten.
#
# Legt (falls nötig) eine virtuelle Umgebung an, installiert die
# Abhängigkeiten und startet die Auswertung. Zusätzliche Argumente werden
# an evaluate.py durchgereicht.
#
# Beispiele:
#   ./run.sh                                  # Standardlauf (beide Modi, alle Hypothesen)
#   ./run.sh --run-id "2026-06-14_test"       # eigene Lauf-ID
#   ./run.sh --modes radio                    # nur Funk-Modus
#   ./run.sh --plots                          # zusätzlich PNG-Diagramme
#   ./run.sh --hyp data/hypotheses/<experiment_id>    # nur ein Experiment
#
# Hauptergebnis: results/exports/<datum_zeit>_auswertung.csv (eine CSV für Excel)
#
set -euo pipefail

# Ins Projektverzeichnis wechseln (dort, wo dieses Skript liegt)
cd "$(dirname "$0")"

VENV_DIR=".venv"
PYTHON="${PYTHON:-python3}"

# 1) Virtuelle Umgebung sicherstellen
if [[ ! -d "$VENV_DIR" ]]; then
  echo "[run.sh] Lege virtuelle Umgebung an ($VENV_DIR) ..."
  "$PYTHON" -m venv "$VENV_DIR"
fi
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

# 2) Abhängigkeiten installieren, falls jiwer/matplotlib fehlen
if ! python -c "import jiwer, matplotlib" >/dev/null 2>&1; then
  echo "[run.sh] Installiere Abhängigkeiten aus requirements.txt ..."
  pip install -q -r requirements.txt
fi

# 3) Standardargumente, falls keine eigenen --truth/--hyp übergeben wurden
ARGS=("$@")
if [[ ! " ${ARGS[*]} " == *" --truth "* ]]; then
  ARGS=(--truth data/truth "${ARGS[@]}")
fi
if [[ ! " ${ARGS[*]} " == *" --hyp "* ]]; then
  ARGS+=(--hyp data/hypotheses/*)
fi

# 4) Auswertung starten
echo "[run.sh] Starte: python evaluate.py ${ARGS[*]}"
exec python evaluate.py "${ARGS[@]}"
