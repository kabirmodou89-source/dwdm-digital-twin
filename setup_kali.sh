#!/usr/bin/env bash
# Installation sur Kali Linux / Debian / Ubuntu.
# GNPy dépend de oopt-gnpy-libyang, publié pour Python 3.11 à 3.13 seulement :
# on utilise uv pour installer un Python 3.13 isolé, même si le système est en 3.14.
set -euo pipefail
sudo apt-get update -qq
sudo apt-get install -y -qq python3-venv
rm -rf .venv .tools
python3 -m venv .tools
.tools/bin/pip install -q uv
.tools/bin/uv venv -q --python 3.13 .venv
.tools/bin/uv pip install -q --python .venv/bin/python -r requirements.txt
echo "OK : environnement prêt (Python $(.venv/bin/python -V | cut -d' ' -f2), GNPy installé)."
