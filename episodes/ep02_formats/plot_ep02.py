"""Figures de l'épisode 2 (GSNR nominal/secours par demande, longueurs d'onde par stratégie).

Auteur : Ing. Kabir KA (2026) · TERANGA-NET · licence BSD 3-Clause
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "ep02"
NOM, SEC = "#257de0", "#f47230"
INK, INK2, GRID, BAD = "#191919", "#666666", "#e6e6e6", "#c62828"
NICE = {"Thies": "Thiès", "Kedougou": "Kédougou", "Tambacounda": "Tamba"}
nice = lambda c: NICE.get(c, c)
AUTHOR = "© Ing. Kabir KA · TERANGA-NET"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})

S = json.loads((RES / "summary.json").read_text(encoding="utf-8"))
plan, tot = S["plan"], S["totaux"]
labels = [f"{r['service']}  {nice(r['a'])} → {nice(r['z'])}  ·  {r['demande_gbps']}G  ·  {r['classe']}" for r in plan]
ys = list(range(len(plan)))[::-1]


def sign(fig):
    fig.text(0.99, -0.045, AUTHOR, ha="right", va="top", fontsize=9, color=NOM, fontweight="bold")


# ---------------------------------------------------------------- 1. GSNR nominal vs secours
fig, ax = plt.subplots(figsize=(12, 7.2), dpi=150)
for f in S["formats"]:
    ax.axvline(f["thr"], color="#9c9c9c", lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(f["thr"] + 0.1, len(plan) - 0.35, f"{f['name']}\n{f['thr']:.0f} dB", fontsize=8.5, color=INK2, va="bottom")
for y, r in zip(ys, plan):
    gn, gs = r["gsnr_nominal_db"], r["gsnr_secours_db"]
    if gs is not None:
        ax.plot([gs, gn], [y, y], color="#c9c9c9", lw=2.5, zorder=2)
        low = not r["passe_en_secours"]
        ax.plot(gs, y, "o", ms=10, color=SEC, mec=BAD if low else "white", mew=2.2 if low else 1.5, zorder=4)
        ax.text(gs - 0.25, y, f"{gs:.1f}", ha="right", va="center", fontsize=9,
                color=BAD if low else INK, fontweight="bold" if low else "normal")
    else:
        ax.text(gn - 0.35, y, "pas de secours (antenne)", ha="right", va="center", fontsize=8.5, color=INK2, style="italic")
    ax.plot(gn, y, "o", ms=10, color=NOM, mec="white", mew=1.5, zorder=5)
    ax.text(gn + 0.25, y, f"{gn:.1f}", ha="left", va="center", fontsize=9, color=INK)
ax.set_yticks(ys, labels, fontsize=9.5)
ax.tick_params(axis="y", length=0)
ax.set_xlim(13, 28)
ax.set_ylim(-0.7, len(plan) + 0.4)
ax.set_xlabel("GSNR au récepteur (dB, dans 0,1 nm), calculé avec GNPy")
ax.grid(axis="x", color=GRID, lw=0.8)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=9, color=NOM, label="Route nominale (plus courte)"),
                   Line2D([], [], marker="o", ls="", ms=9, color=SEC, label="Route de secours (disjointe)"),
                   Line2D([], [], marker="o", ls="", ms=9, color=SEC, mec=BAD, mew=2.2,
                          label="Secours sous le seuil 200G : le 200G ne tient pas")],
          loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=3, frameon=False, fontsize=9)
ax.set_title("Aucune demande n'atteint le 400G, et deux secours ratent le 200G de 0,2 dB",
             fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=28)
sign(fig)
fig.savefig(RES / "fig1_gsnr_nominal_secours.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- 2. longueurs d'onde par stratégie
fig, ax = plt.subplots(figsize=(12, 7.2), dpi=150)
h = 0.36
for y, r in zip(ys, plan):
    n1, n2 = r["lambdas_nominal_seul"], r["lambdas_robuste"]
    ax.barh(y + h / 2, n1, h, color="#a9c9ef", edgecolor="white", lw=2, zorder=3,
            hatch="//" if not r["passe_en_secours"] else None)
    ax.barh(y - h / 2, n2, h, color=NOM, edgecolor="white", lw=2, zorder=3)
    t1 = f"{n1} × {r['format_nominal_seul']}" + ("   ✗ perdu en secours" if not r["passe_en_secours"] else "")
    ax.text(n1 + 0.06, y + h / 2, t1, va="center", fontsize=8.5, color=BAD if not r["passe_en_secours"] else INK2)
    ax.text(n2 + 0.06, y - h / 2, f"{n2} × {r['format_robuste']}", va="center", fontsize=8.5, color=INK,
            fontweight="bold")
ax.set_yticks(ys, labels, fontsize=9.5)
ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 6.2)
ax.set_xticks(range(0, 5))
ax.set_xlabel("Longueurs d'onde (transpondeurs par extrémité)")
ax.grid(axis="x", color=GRID, lw=0.8)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.legend(handles=[Patch(fc="#a9c9ef", label=f"Nominal seul : {tot['lambdas_nominal_seul']} λ, mais S3 et S4 tombent si on bascule"),
                   Patch(fc=NOM, label=f"Robuste (nominal + secours) : {tot['lambdas_robuste']} λ, tout tient")],
          loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=2, frameon=False, fontsize=9.5)
ax.set_title(f"Garantir le secours coûte {tot['lambdas_robuste'] - tot['lambdas_nominal_seul']} longueurs d'onde "
             f"de plus (+{100 * (tot['lambdas_robuste'] / tot['lambdas_nominal_seul'] - 1):.0f} %) pour 2,2 Tb/s",
             fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=12)
sign(fig)
fig.savefig(RES / "fig2_lambdas_strategies.png", bbox_inches="tight", facecolor="white")
plt.close(fig)
print("Figures écrites dans results/ep02/")
