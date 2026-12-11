#!/usr/bin/env bash
# Écran de simulation : régénère le modèle depuis GNPy puis ouvre l'écran dans le navigateur
set -euo pipefail
. .venv/bin/activate
python app/export_twin.py
python app/build_app.py
xdg-open app/dwdm_twin.html >/dev/null 2>&1 &
echo "Écran ouvert dans le navigateur : app/dwdm_twin.html"
