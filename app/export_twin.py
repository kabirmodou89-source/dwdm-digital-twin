"""Exporte depuis GNPy le modèle du jumeau numérique utilisé par l'écran de simulation.

Pour chaque OMS, GNPy fait l'auto-design et la propagation ; on en extrait la
contribution de bruit (1/GSNR linéaire) de chaque span. L'écran recompose ensuite
le GSNR de n'importe quel chemin en additionnant ces contributions (les bruits
s'additionnent en linéaire), plus l'OSNR des transpondeurs et des ROADM.
Le script vérifie cette recomposition contre un calcul GNPy de bout en bout.

Auteur : Ing. Kabir KA (2026) · DWDM Digital Twin · licence BSD 3-Clause
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "topology"))
sys.path.insert(0, str(ROOT / "episodes" / "ep01_gsnr"))

from build_topology import build  # noqa: E402
from run_ep01 import run_path  # noqa: E402
from sites import AXIS, OMS, SITES, FIBER  # noqa: E402



def lin(db):
    return 10 ** (db / 10)


def main():
    topo = ROOT / "topology" / "senegal_backbone.json"
    topo.write_text(json.dumps(build(), indent=2, ensure_ascii=False), encoding="utf-8")
    oms_out = {}
    for name, (cities, lengths) in OMS.items():
        res, trace, _ = run_path(topo, cities[0], cities[-1])
        inv = [1 / lin(p["gsnr_01nm_db"]) for p in trace if p["type"] == "Edfa"]
        # trace : booster, ILA..., préampli -> contributions = incréments de 1/GSNR
        contrib = [inv[0]] + [b - a for a, b in zip(inv, inv[1:])]
        # booster en tête : on le rattache au 1er span ; ILA i -> span i ; préampli -> dernier span
        spans = []
        for i, L in enumerate(lengths):
            c = contrib[i + 1] + (contrib[0] if i == 0 else 0.0)
            spans.append({"from": cities[i], "to": cities[i + 1], "km": L,
                          "loss_db": round(L * FIBER["loss_coef"] + FIBER["con_in"] + FIBER["con_out"], 2),
                          "inv_gsnr": c})
        oms_out[name] = {"axis": AXIS[name], "cities": cities, "km": sum(lengths), "spans": spans,
                         "gsnr_line_db": round(-10 * np.log10(inv[-1]), 2),
                         "gsnr_trx_db": res["gsnr_01nm_db_mean"]}
        print(f"{name:22s} ligne {oms_out[name]['gsnr_line_db']:.2f} dB, trx-trx GNPy {res['gsnr_01nm_db_mean']:.2f} dB")

    # terme d'extrémité (Tx + add/drop ROADM), calibré sur GNPy : 1/GSNR_trx - 1/GSNR_ligne
    inv_end = float(np.mean([1 / lin(o["gsnr_trx_db"]) - 1 / lin(o["gsnr_line_db"]) for o in oms_out.values()]))
    print(f"Terme d'extrémité (Tx + add/drop) : {-10*np.log10(inv_end):.2f} dB")

    # validation : recomposition vs GNPy de bout en bout
    validation = []
    cut = ("Kaffrine", "Koungheul")
    topo_cut = ROOT / "topology" / "senegal_backbone_cut_Kaffrine-Koungheul.json"
    topo_cut.write_text(json.dumps(build(cut), indent=2, ensure_ascii=False), encoding="utf-8")
    for label, omsl, tp in (("Dakar-Kidira sud", ["Dakar-Kaolack", "Kaolack-Tambacounda", "Tambacounda-Kidira"], topo),
                            ("Dakar-Kidira via Touba", ["Dakar-Thies", "Thies-Touba", "Touba-Matam",
                                                        "Matam-Kidira"], topo_cut)):
        inv = sum(sp["inv_gsnr"] for o in omsl for sp in oms_out[o]["spans"]) + inv_end
        full, _, _ = run_path(tp, "Dakar", "Kidira")
        rec = round(float(-10 * np.log10(inv)), 2)
        validation.append({"path": label, "recomposed_db": rec, "gnpy_db": full["gsnr_01nm_db_mean"]})
        print(f"Validation {label} : recomposé {rec:.2f} dB / GNPy {full['gsnr_01nm_db_mean']:.2f} dB")

    data = {
        "generated_with": "GNPy 2.14 (Telecom Infra Project)",
        "end_osnr_db": round(float(-10 * np.log10(inv_end)), 2),
        "sites": {k: {"lat": v[0], "lon": v[1], "role": v[2]} for k, v in SITES.items()},
        "oms": oms_out,
        "validation": validation,
    }
    (ROOT / "app" / "twin_data.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print("app/twin_data.json écrit")


if __name__ == "__main__":
    main()
