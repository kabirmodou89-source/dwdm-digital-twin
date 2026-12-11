"""Assemble l'écran de simulation en un seul fichier HTML autonome (app/dwdm_twin.html).

Auteur : Ing. Kabir KA (2026) · DWDM Digital Twin · licence BSD 3-Clause
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"


def geo():
    out = {}
    for code in ("MRT", "MLI", "GIN", "GNB", "SEN", "GMB"):
        g = json.loads((ROOT / "data" / "geo" / f"{code}.geo.json").read_text())["features"][0]["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        out[code] = [[[round(x, 3), round(y, 3)] for x, y in p[0]] for p in polys]
    return out


def main():
    data = json.loads((APP / "twin_data.json").read_text(encoding="utf-8"))
    html = (APP / "template.html").read_text(encoding="utf-8")
    html = html.replace("/*__TWIN_DATA__*/null", json.dumps(data, separators=(",", ":")))
    html = html.replace("/*__GEO__*/null", json.dumps(geo(), separators=(",", ":")))
    (APP / "dwdm_twin.html").write_text(html, encoding="utf-8")
    print("Écran généré : app/dwdm_twin.html")


if __name__ == "__main__":
    main()
