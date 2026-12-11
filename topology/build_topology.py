"""Génère le fichier de topologie GNPy (JSON) du backbone Sénégal.

Usage :
    python topology/build_topology.py                 # réseau nominal
    python topology/build_topology.py --cut Kaffrine-Koungheul   # avec coupure

Auteur : Ing. Kabir KA (2026) · DWDM Digital Twin · licence BSD 3-Clause
"""
import argparse
import json
from pathlib import Path

from sites import SITES, OMS, FIBER

HERE = Path(__file__).resolve().parent


def loc(city):
    lat, lon, _ = SITES[city]
    return {"location": {"city": city, "region": "Senegal", "latitude": lat, "longitude": lon}}


def build(cut=None):
    """cut = (villeA, villeB) : la fibre entre ces deux villes est coupée (dans les 2 sens)."""
    elements, connections = [], []
    for city, (_, _, role) in SITES.items():
        if role == "ROADM":
            elements.append({"uid": f"trx {city}", "type": "Transceiver", "metadata": loc(city)})
            elements.append({"uid": f"roadm {city}", "type": "Roadm", "metadata": loc(city)})
            connections.append({"from_node": f"trx {city}", "to_node": f"roadm {city}"})
            connections.append({"from_node": f"roadm {city}", "to_node": f"trx {city}"})

    cut_set = {frozenset(cut)} if cut else set()

    for oms, (cities, lengths) in OMS.items():
        spans = {frozenset(p) for p in zip(cities, cities[1:])}
        if spans & cut_set:
            # une coupure sur n'importe quelle portée rend toute l'OMS (ROADM à ROADM) indisponible
            print(f"OMS {oms} coupée -> retirée du graphe")
            continue
        for direction in (cities, cities[::-1]):
            lens = lengths if direction is cities else lengths[::-1]
            a_end, z_end = direction[0], direction[-1]
            prev = f"roadm {a_end}"
            for i, length in enumerate(lens):
                src, dst = direction[i], direction[i + 1]
                fuid = f"fiber {src} -> {dst}"
                lat = (SITES[src][0] + SITES[dst][0]) / 2
                lon = (SITES[src][1] + SITES[dst][1]) / 2
                elements.append({
                    "uid": fuid, "type": "Fiber", "type_variety": FIBER["type_variety"],
                    "params": {"length": length, "length_units": "km", "loss_coef": FIBER["loss_coef"],
                               "con_in": FIBER["con_in"], "con_out": FIBER["con_out"],
                               "pmd_coef": FIBER["pmd_coef"], "att_in": 0},
                    "metadata": {"location": {"city": "", "region": "Senegal", "latitude": lat, "longitude": lon}},
                })
                connections.append({"from_node": prev, "to_node": fuid})
                if i < len(lens) - 1:
                    # amplificateur en ligne dans la ville étape ; modèle choisi par l'auto-design GNPy
                    auid = f"ila {dst} ({a_end} -> {z_end})"
                    elements.append({"uid": auid, "type": "Edfa", "type_variety": "", "metadata": loc(dst)})
                    connections.append({"from_node": fuid, "to_node": auid})
                    prev = auid
                else:
                    connections.append({"from_node": fuid, "to_node": f"roadm {z_end}"})
    return {"network_name": "DWDM Digital Twin - Senegal backbone", "elements": elements,
            "connections": connections}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cut", help="coupure fibre, ex: Kaffrine-Koungheul")
    p.add_argument("-o", "--output", default=None)
    a = p.parse_args()
    cut = tuple(a.cut.split("-", 1)) if a.cut else None
    out = Path(a.output) if a.output else HERE / ("senegal_backbone.json" if not cut else
                                                   f"senegal_backbone_cut_{a.cut}.json")
    out.write_text(json.dumps(build(cut), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Topologie écrite : {out}")
