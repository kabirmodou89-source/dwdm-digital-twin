#!/usr/bin/env bash
# Épisode 2 : choix du format de chaque demande (nominal et secours) + figures
set -euo pipefail
. .venv/bin/activate
python episodes/ep02_formats/run_ep02.py
python episodes/ep02_formats/plot_ep02.py
