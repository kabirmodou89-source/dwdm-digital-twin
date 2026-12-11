#!/usr/bin/env bash
# Épisode 1 : calcul GSNR/OSNR + figures
set -euo pipefail
. .venv/bin/activate
python episodes/ep01_gsnr/run_ep01.py "$@"
python episodes/ep01_gsnr/plot_ep01.py
