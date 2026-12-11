"""Épisode 1 — Qualité de transmission (GSNR / OSNR) du backbone DWDM Sénégal.

Calcule avec GNPy :
  * le GSNR de chaque OMS (liaison ROADM -> ROADM),
  * le GSNR du chemin Dakar -> Kidira en nominal (axe sud),
  * le GSNR du même service après une coupure fibre (restauration par le nord).

Usage :  python episodes/ep01_gsnr/run_ep01.py [--cut Kaffrine-Koungheul]
Sorties : results/ep01/*.csv, *.json et figures PNG.

Auteur : Ing. Kabir KA (2026) · DWDM Digital Twin · licence BSD 3-Clause
"""
import argparse
import contextlib
import io
import csv
import json
import logging
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "topology"))

from gnpy.core.elements import Edfa, Fiber, Roadm, Transceiver  # noqa: E402
from gnpy.core.info import create_input_spectral_information  # noqa: E402
from gnpy.tools.json_io import load_equipments_and_configs, load_network  # noqa: E402
from gnpy.tools.worker_utils import designed_network  # noqa: E402
from gnpy.topology.request import compute_constrained_path  # noqa: E402
from gnpy.topology.spectrum_assignment import build_oms_list  # noqa: E402,F401

from build_topology import build  # noqa: E402
from sites import OMS, SITES  # noqa: E402

logging.disable(logging.WARNING)

EQPT = ROOT / "config" / "eqpt_senegal.json"
OUT = ROOT / "results" / "ep01"
TOPO = ROOT / "topology"
B_REF = 12.5e9  # largeur de référence 0,1 nm


def db(x):
    return 10 * np.log10(x)


def load(topo_file):
    with contextlib.redirect_stdout(io.StringIO()):  # masque les avertissements verbeux de GNPy
        eqpt = load_equipments_and_configs(EQPT, [], [])
        net = load_network(topo_file, eqpt)
    return eqpt, net


def run_path(topo_file, src, dst, via=()):
    """Conçoit le réseau (auto-design GNPy), propage le peigne WDM complet sur le chemin
    et renvoie les résultats + l'évolution du GSNR élément par élément."""
    eqpt, net = load(topo_file)
    nodes = [f"roadm {v}" for v in via] + [f"trx {dst}"]
    net, req, ref = designed_network(eqpt, net, f"trx {src}", f"trx {dst}",
                                     nodes_list=nodes, loose_list=["STRICT"] * len(nodes))
    path = compute_constrained_path(net, req)
    if not path:
        raise RuntimeError(f"Pas de chemin {src} -> {dst}")

    si = create_input_spectral_information(
        f_min=req.f_min, f_max=req.f_max, roll_off=req.roll_off, baud_rate=req.baud_rate,
        spacing=req.spacing, tx_osnr=req.tx_osnr, tx_power=req.tx_power, delta_pdb=req.offset_db)
    to_01nm = db(req.baud_rate / B_REF)

    trace, dist, roadm_osnr = [], 0.0, []
    for i, el in enumerate(path):
        if isinstance(el, Roadm):
            si = el(si, degree=path[i + 1].uid, from_degree=path[i - 1].uid)
            roadm_osnr.append(el.get_impairment("roadm-osnr", si.frequency,
                                                from_degree=path[i - 1].uid, degree=path[i + 1].uid))
        else:
            si = el(si)
        if isinstance(el, Fiber):
            dist += el.params.length / 1e3
        if isinstance(el, (Edfa, Roadm)) and np.all(si.ase > 0):
            # GSNR cumulé (ASE + NLI, hors OSNR Tx et ROADM) ramené à 0,1 nm
            trace.append({
                "element": el.uid, "type": type(el).__name__, "city": el.location.city,
                "distance_km": round(dist, 1),
                "gsnr_01nm_db": round(float(np.mean(db(si.signal / (si.ase + si.nli)))) + to_01nm, 2),
                "osnr_ase_01nm_db": round(float(np.mean(db(si.signal / si.ase))) + to_01nm, 2),
            })
    roadm_osnr.append(si.tx_osnr)
    path[0].update_snr(si.tx_osnr)
    path[-1].update_snr(*roadm_osnr)
    trx = path[-1]
    roadms = [e.uid.replace("roadm ", "") for e in path if isinstance(e, Roadm)]
    amps = [e for e in path if isinstance(e, Edfa)]
    res = {
        "source": src, "destination": dst, "route": " > ".join(roadms),
        "length_km": round(dist, 1),
        "spans": sum(isinstance(e, Fiber) for e in path),
        "amplifiers": len(amps),
        "channels": int(si.number_of_channels),
        "gsnr_01nm_db_mean": round(float(np.mean(trx.snr_01nm)), 2),
        "gsnr_01nm_db_worst": round(float(np.min(trx.snr_01nm)), 2),
        "osnr_ase_01nm_db_mean": round(float(np.mean(trx.osnr_ase_01nm)), 2),
        "gsnr_sig_bw_db_mean": round(float(np.mean(trx.snr)), 2),
        "cd_ps_nm": round(float(np.mean(trx.chromatic_dispersion)), 0),
        "pmd_ps": round(float(np.mean(trx.pmd)), 2),
        "latency_ms": round(float(np.mean(trx.latency)), 2),
    }
    per_channel = {"freq_thz": (si.frequency / 1e12).round(4).tolist(),
                   "gsnr_01nm_db": np.round(trx.snr_01nm, 2).tolist()}
    return res, trace, per_channel


def oms_list(cut):
    cutset = {frozenset(cut)} if cut else set()
    for name, (cities, _) in OMS.items():
        broken = any(frozenset(p) in cutset for p in zip(cities, cities[1:]))
        yield name, cities[0], cities[-1], broken


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cut", default="Kaffrine-Koungheul", help="portée coupée pour le scénario de panne")
    a = ap.parse_args()
    cut = tuple(a.cut.split("-", 1))
    OUT.mkdir(parents=True, exist_ok=True)

    topo_nom = TOPO / "senegal_backbone.json"
    topo_cut = TOPO / f"senegal_backbone_cut_{a.cut}.json"
    topo_nom.write_text(json.dumps(build(), indent=2, ensure_ascii=False), encoding="utf-8")
    topo_cut.write_text(json.dumps(build(cut), indent=2, ensure_ascii=False), encoding="utf-8")

    # 1) GSNR par OMS (réseau nominal)
    print("\n=== GSNR par OMS (ROADM -> ROADM), réseau nominal ===")
    oms_rows = []
    for name, a_end, z_end, _ in oms_list(None):
        r, _, _ = run_path(topo_nom, a_end, z_end)
        r = {"oms": name, **r}
        oms_rows.append(r)
        print(f"{name:22s} {r['length_km']:6.0f} km  {r['spans']} spans  "
              f"GSNR {r['gsnr_01nm_db_mean']:5.2f} dB (pire canal {r['gsnr_01nm_db_worst']:5.2f})")
    write_csv(OUT / "oms_gsnr.csv", oms_rows)

    # 2) Dakar -> Kidira : nominal puis après coupure
    print(f"\n=== Service Dakar -> Kidira ===")
    nominal, tr_nom, ch_nom = run_path(topo_nom, "Dakar", "Kidira")
    restored, tr_cut, ch_cut = run_path(topo_cut, "Dakar", "Kidira")
    nominal["scenario"], restored["scenario"] = "nominal", f"coupure {a.cut}"
    for r in (nominal, restored):
        print(f"[{r['scenario']}] {r['route']}\n   {r['length_km']} km, {r['spans']} spans, "
              f"GSNR {r['gsnr_01nm_db_mean']} dB (pire {r['gsnr_01nm_db_worst']}), "
              f"OSNR ASE {r['osnr_ase_01nm_db_mean']} dB, CD {r['cd_ps_nm']:.0f} ps/nm, "
              f"latence {r['latency_ms']} ms")
    print(f"Pénalité de restauration : {nominal['gsnr_01nm_db_mean'] - restored['gsnr_01nm_db_mean']:.2f} dB")
    write_csv(OUT / "dakar_kidira.csv", [nominal, restored])
    (OUT / "dakar_kidira_trace.json").write_text(json.dumps(
        {"nominal": tr_nom, "restored": tr_cut, "per_channel": {"nominal": ch_nom, "restored": ch_cut},
         "cut": a.cut}, indent=1), encoding="utf-8")
    (OUT / "summary.json").write_text(json.dumps(
        {"oms": oms_rows, "dakar_kidira": [nominal, restored], "cut": a.cut}, indent=1), encoding="utf-8")
    print(f"\nRésultats écrits dans {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
