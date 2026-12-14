"""Épisode 2 — Choisir le format (100G, 200G, 400G) de chaque demande, en nominal et en secours.

Pour chacune des 9 demandes du réseau :
  * route nominale = plus courte route ROADM -> ROADM (en km),
  * route de secours = plus courte route sans aucune liaison (OMS) commune avec la nominale,
  * GSNR des deux routes calculé avec GNPy (réseau conçu automatiquement, peigne de 62 canaux),
  * choix du format selon deux stratégies :
      - « nominal seul » : le format le plus capacitif qui passe sur la route nominale ;
      - « robuste »      : le format qui passe aussi sur la route de secours.

Usage :  python episodes/ep02_formats/run_ep02.py
Sorties : results/ep02/plan_formats.csv, summary.json

Auteur : Ing. Kabir KA (2026) · TERANGA-NET · licence BSD 3-Clause
"""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "topology"))
sys.path.insert(0, str(ROOT / "episodes" / "ep01_gsnr"))

from build_topology import build  # noqa: E402
from run_ep01 import run_path  # noqa: E402
from sites import OMS  # noqa: E402

OUT = ROOT / "results" / "ep02"
TOPO = ROOT / "topology" / "senegal_backbone.json"

# Seuils = OSNR requis du transpondeur (config/eqpt_senegal.json) + 2 dB de marge système, dans 0,1 nm
FORMATS = [
    {"name": "400G 16QAM", "rate": 400, "thr": 26.0},
    {"name": "200G QPSK", "rate": 200, "thr": 18.0},
    {"name": "100G QPSK", "rate": 100, "thr": 14.0},
]
CLASSES = {"DIA": "DIAMANT", "OR": "OR", "ARG": "ARGENT", "CUI": "CUIVRE"}
DEMANDS = [  # identiques à l'écran NOC (app/template.html)
    ("S1", "Dakar", "Kidira", 400, "DIA"),
    ("S2", "Dakar", "Touba", 400, "DIA"),
    ("S3", "Dakar", "Ziguinchor", 200, "OR"),
    ("S4", "Dakar", "Saint-Louis", 400, "OR"),
    ("S5", "Dakar", "Tambacounda", 200, "ARG"),
    ("S6", "Dakar", "Matam", 200, "ARG"),
    ("S7", "Tambacounda", "Kedougou", 100, "ARG"),
    ("S8", "Ziguinchor", "Kidira", 100, "CUI"),
    ("S9", "Touba", "Kaolack", 200, "OR"),
]


# ---------------------------------------------------------------- routes sur le graphe des ROADM
def links():
    for name, (cities, km) in OMS.items():
        yield name, cities[0], cities[-1], sum(km)


def all_paths(a, z):
    """Toutes les routes simples a -> z : liste de (km, [OMS], [ROADM])."""
    res = []

    def dfs(node, seen, oms, nodes, dist):
        if node == z:
            res.append((dist, oms[:], nodes[:]))
            return
        for name, x, y, km in links():
            nxt = y if x == node else x if y == node else None
            if nxt and nxt not in seen:
                dfs(nxt, seen | {nxt}, oms + [name], nodes + [nxt], dist + km)

    dfs(a, {a}, [], [a], 0)
    return sorted(res, key=lambda p: p[0])


def routes(a, z):
    paths = all_paths(a, z)
    work = paths[0]
    backup = next((p for p in paths[1:] if not set(p[1]) & set(work[1])), None)
    return work, backup


# ---------------------------------------------------------------- choix du format
def best(gsnr, gbps):
    """Format qui demande le moins de longueurs d'onde ; à égalité, le plus robuste."""
    ok = [(math.ceil(gbps / f["rate"]), f["rate"], f) for f in FORMATS if gsnr >= f["thr"]]
    if not ok:
        return None, 0
    n, _, f = min(ok, key=lambda t: (t[0], t[1]))
    return f, n


def gsnr_of(path):
    _, _, nodes = path
    r, _, _ = run_path(TOPO, nodes[0], nodes[-1], via=nodes[1:-1])
    return r


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    TOPO.write_text(json.dumps(build(), indent=2, ensure_ascii=False), encoding="utf-8")
    rows = []
    for sid, a, z, gbps, cls in DEMANDS:
        w, b = routes(a, z)
        rw = gsnr_of(w)
        rb = gsnr_of(b) if b else None
        gw = rw["gsnr_01nm_db_mean"]
        gb = rb["gsnr_01nm_db_mean"] if rb else None
        f_opt, n_opt = best(gw, gbps)                      # stratégie « nominal seul »
        f_rob, n_rob = best(min(gw, gb) if gb else gw, gbps)  # stratégie « robuste »
        row = {
            "service": sid, "a": a, "z": z, "demande_gbps": gbps, "classe": CLASSES[cls],
            "route_nominale": " > ".join(w[2]), "km_nominal": w[0], "gsnr_nominal_db": gw,
            "gsnr_nominal_pire_canal_db": rw["gsnr_01nm_db_worst"],
            "route_secours": " > ".join(b[2]) if b else "aucune (antenne)",
            "km_secours": b[0] if b else None, "gsnr_secours_db": gb,
            "format_nominal_seul": f_opt["name"] if f_opt else "aucun", "lambdas_nominal_seul": n_opt,
            "passe_en_secours": (gb is None) or (f_opt is not None and gb >= f_opt["thr"]),
            "format_robuste": f_rob["name"] if f_rob else "aucun", "lambdas_robuste": n_rob,
            "marge_nominal_db": round(gw - f_rob["thr"], 2) if f_rob else None,
            "marge_secours_db": round(gb - f_rob["thr"], 2) if (f_rob and gb) else None,
        }
        rows.append(row)
        print(f"{sid} {a}->{z} {gbps}G [{row['classe']}]\n"
              f"   nominal {row['route_nominale']} ({w[0]} km) GSNR {gw} dB\n"
              f"   secours {row['route_secours']} ({row['km_secours']} km) GSNR {gb} dB\n"
              f"   nominal seul : {n_opt} x {row['format_nominal_seul']} "
              f"({'OK' if row['passe_en_secours'] else 'ÉCHEC'} en secours) | robuste : {n_rob} x {row['format_robuste']}")
    with open(OUT / "plan_formats.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    tot = {
        "lambdas_nominal_seul": sum(r["lambdas_nominal_seul"] for r in rows),
        "lambdas_robuste": sum(r["lambdas_robuste"] for r in rows),
        "services_perdus_en_secours_si_nominal_seul": [r["service"] for r in rows if not r["passe_en_secours"]],
        "capacite_gbps": sum(r["demande_gbps"] for r in rows),
    }
    (OUT / "summary.json").write_text(json.dumps({"formats": FORMATS, "plan": rows, "totaux": tot},
                                                  indent=1, ensure_ascii=False), encoding="utf-8")
    print("\nTotaux :", tot)


if __name__ == "__main__":
    main()
