"""Figures de l'épisode 1 (carte du réseau, évolution du GSNR, GSNR par OMS).

Auteur : Ing. Kabir KA (2026) · DWDM Digital Twin · licence BSD 3-Clause
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "topology"))
from sites import AXIS, OMS, SITES  # noqa: E402

RES = ROOT / "results" / "ep01"
GEO = ROOT / "data" / "geo"

SOUTH, NORTH = "#257de0", "#f47230"   # axe sud (nominal) / route de secours nord
CUT = "#ec4647"
INK, INK2, GRID, LAND, LAND2 = "#191919", "#666666", "#e6e6e6", "#f1efe9", "#f7f7f5"
AXCOL = {"sud": SOUTH, "nord": NORTH, "centre": "#00a888", "casamance": "#6a4ce2", "antenne": "#e24d8b"}
AXLAB = {"sud": "Axe sud Dakar–Kidira", "nord": "Route nord (fleuve)", "centre": "Centre / Ferlo (Touba)",
         "casamance": "Casamance", "antenne": "Antenne Kédougou (non protégée)"}
NICE = {"Thies": "Thiès", "Linguere": "Linguère", "Ranerou": "Ranérou", "Velingara": "Vélingara", "Kedougou": "Kédougou"}
nice = lambda c: NICE.get(c, c)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2})

summary = json.loads((RES / "summary.json").read_text(encoding="utf-8"))
trace = json.loads((RES / "dakar_kidira_trace.json").read_text(encoding="utf-8"))
cut = tuple(summary["cut"].split("-", 1))
nom, rest = summary["dakar_kidira"]
gsnr_oms = {r["oms"]: r for r in summary["oms"]}


AUTHOR = "© Ing. Kabir KA · DWDM Digital Twin"


def sign(fig):
    fig.text(0.99, 0.005, AUTHOR, ha="right", va="bottom", fontsize=9, color="#257de0", fontweight="bold")


def draw_country(ax, code, face, edge, lw):
    gj = json.loads((GEO / f"{code}.geo.json").read_text())
    for feat in gj["features"]:
        g = feat["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            xs, ys = zip(*poly[0])
            ax.fill(xs, ys, facecolor=face, edgecolor=edge, linewidth=lw, zorder=1)


# ---------------------------------------------------------------- 1. carte
fig, ax = plt.subplots(figsize=(12, 9.4), dpi=150)
fig.patch.set_facecolor("white")
ax.set_facecolor("#eaf2fb")
for c in ("MRT", "MLI", "GIN", "GNB"):
    draw_country(ax, c, LAND2, "#c9c9c9", 0.8)
draw_country(ax, "SEN", LAND, "#9c9c9c", 1.2)
draw_country(ax, "GMB", LAND2, "#c9c9c9", 0.8)

for name, (cities, lengths) in OMS.items():
    col = AXCOL[AXIS[name]]
    xs = [SITES[c][1] for c in cities]
    ys = [SITES[c][0] for c in cities]
    ax.plot(xs, ys, color="white", lw=7, zorder=2, solid_capstyle="round")
    ax.plot(xs, ys, color=col, lw=3.2, zorder=3, solid_capstyle="round")
    for (a, b), L in zip(zip(cities, cities[1:]), lengths):
        mx, my = (SITES[a][1] + SITES[b][1]) / 2, (SITES[a][0] + SITES[b][0]) / 2
        if abs(SITES[a][1] - SITES[b][1]) + abs(SITES[a][0] - SITES[b][0]) < 0.3:
            mx -= 0.2  # span court à l'écran : étiquette décalée
        ax.text(mx, my, f"{L}", fontsize=7.5, color=INK2, ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))

# coupure
a, b = cut
cx, cy = (SITES[a][1] + SITES[b][1]) / 2 + 0.12, (SITES[a][0] + SITES[b][0]) / 2 - 0.06
ax.plot(cx, cy, marker="X", ms=17, color=CUT, mec="white", mew=1.8, zorder=8)
ax.annotate(f"Coupure fibre\n{a} – {b}", (cx, cy), xytext=(cx + 0.35, cy + 0.6), fontsize=9.5,
            color=INK, ha="center", fontweight="bold", zorder=8,
            arrowprops=dict(arrowstyle="-", color=CUT, lw=1.2))

label_off = {"Dakar": (-0.05, 0.16, "right"), "Thies": (0.05, 0.13, "left"), "Mbour": (0.0, -0.2, "center"),
             "Fatick": (0, 0.15, "center"), "Kaolack": (-0.12, -0.12, "right"), "Kaffrine": (0, -0.2, "center"),
             "Koungheul": (0.05, 0.17, "center"), "Tambacounda": (0.0, 0.2, "center"),
             "Goudiry": (-0.05, 0.13, "right"), "Kidira": (0.1, -0.05, "left"), "Louga": (0.1, 0, "left"),
             "Saint-Louis": (-0.1, 0.1, "right"), "Richard-Toll": (0, 0.14, "center"),
             "Ndioum": (0, 0.14, "center"), "Thilogne": (0.1, 0.05, "left"), "Matam": (-0.12, 0.08, "right"),
             "Kanel": (0.1, -0.08, "left"), "Bakel": (0.1, 0.02, "left"),
             "Touba": (0.0, 0.2, "center"), "Diourbel": (0.0, 0.15, "center"), "Linguere": (0, 0.15, "center"),
             "Ranerou": (0, 0.15, "center"), "Ziguinchor": (0, -0.24, "center"), "Nioro du Rip": (0.1, 0, "left"),
             "Bounkiling": (0.1, 0.05, "left"), "Kolda": (0, -0.24, "center"), "Tanaff": (0, -0.16, "center"),
             "Velingara": (0, -0.17, "center"), "Kedougou": (0, -0.24, "center"), "Dialakoto": (0.1, 0.05, "left"),
             "Mako": (-0.1, 0, "right")}
for city, (lat, lon, role) in SITES.items():
    if role == "ROADM":
        ax.plot(lon, lat, "s", ms=12, mfc=INK, mec="white", mew=1.8, zorder=7)
    else:
        ax.plot(lon, lat, "o", ms=7.5, mfc="white", mec=INK, mew=1.6, zorder=7)
    dx, dy, ha = label_off.get(city, (0.1, 0.1, "left"))
    ax.text(lon + dx, lat + dy, nice(city), fontsize=10 if role == "ROADM" else 8.5,
            fontweight="bold" if role == "ROADM" else "normal", color=INK, ha=ha, va="center", zorder=9)

ax.text(-11.95, 14.0, "MALI", color="#9c9c9c", fontsize=11, fontweight="bold")
ax.text(-14.4, 16.85, "MAURITANIE", color="#9c9c9c", fontsize=11, fontweight="bold")
ax.text(-15.9, 13.45, "GAMBIE", color="#9c9c9c", fontsize=9)
ax.text(-17.7, 13.4, "Océan\nAtlantique", color="#7da7d0", fontsize=10, style="italic")

ax.set_xlim(-17.8, -11.4)
ax.set_ylim(12.2, 17.0)
ax.set_aspect(1 / 0.97)
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)

leg = [Line2D([], [], color=AXCOL[k], lw=3.2, label=AXLAB[k]) for k in AXCOL] + [
       Line2D([], [], marker="s", ls="", ms=10, mfc=INK, mec="white", label="Site ROADM"),
       Line2D([], [], marker="o", ls="", ms=7, mfc="white", mec=INK, mew=1.5, label="Amplificateur en ligne (ILA)")]
ax.legend(handles=leg, loc="upper left", bbox_to_anchor=(1.01, 1.0), title=f"Dakar → Kidira : {nom['gsnr_01nm_db_mean']:.1f} dB nominal, {rest['gsnr_01nm_db_mean']:.1f} dB après coupure", title_fontsize=9, frameon=True, facecolor="white", edgecolor="#d0d0d0", fontsize=9.5)
ax.set_title("DWDM Digital Twin — backbone optique national fictif du Sénégal",
             fontsize=15, fontweight="bold", color=INK, loc="left", pad=12)
ax.text(0.0, -0.03, "Fibre G.652 · longueurs de span en km (fictives) · GSNR dans 0,1 nm calculé avec GNPy "
         "(Telecom Infra Project) · 62 canaux 64 GBd / 75 GHz · fond de carte Natural Earth", fontsize=8.5, color=INK2, transform=ax.transAxes, va="top")
sign(fig)
fig.savefig(RES / "fig1_carte_reseau.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- 2. évolution GSNR
REQ = [("400G 16QAM", 24 + 2), ("200G QPSK", 16 + 2), ("100G QPSK", 12 + 2)]
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=150)
for key, col, lab, r in (("nominal", SOUTH, "Nominal (sud)", nom), ("restored", NORTH, "Restauration (Touba–Ferlo)", rest)):
    t = trace[key]
    xs = [p["distance_km"] for p in t]
    ys = [p["gsnr_01nm_db"] for p in t]
    ax.plot(xs, ys, color=col, lw=2.2, zorder=3, drawstyle="default")
    rx = [p["distance_km"] for p in t if p["type"] == "Roadm"]
    ry = [p["gsnr_01nm_db"] for p in t if p["type"] == "Roadm"]
    ax.plot(xs, ys, "o", ms=5, color=col, mec="white", mew=1, zorder=4)
    ax.plot(rx, ry, "s", ms=9, color=col, mec="white", mew=1.5, zorder=5)
    for p in t[:-1]:  # le dernier ROADM est nommé par l'étiquette de fin de courbe
        if p["type"] == "Roadm":
            ax.annotate(nice(p["city"]), (p["distance_km"], p["gsnr_01nm_db"]),
                        xytext=(0, 10) if key == "nominal" else (7, -15), textcoords="offset points",
                        ha="center" if key == "nominal" else "left", fontsize=8.5, color=INK2)
    ax.annotate(f"{lab} → Kidira\nGSNR final {r['gsnr_01nm_db_mean']:.1f} dB", (xs[-1], ys[-1]), xytext=(10, 0),
                textcoords="offset points", va="center", fontsize=10, color=INK, fontweight="bold")

for name, thr in REQ:
    ax.axhline(thr, color="#9c9c9c", lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(1030, thr + 0.18, f"Seuil {name} + 2 dB de marge ({thr} dB)", fontsize=8.5, color=INK2, ha="right")
ax.set_xlim(-10, 1060)
ax.set_ylim(12.5, 32.5)
ax.set_xlabel("Distance depuis Dakar (km)")
ax.set_ylabel("GSNR cumulé (dB, dans 0,1 nm)")
ax.grid(axis="y", color=GRID, lw=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Dakar → Kidira : le GSNR se dégrade à chaque span ; la restauration par Touba coûte "
             f"{nom['gsnr_01nm_db_mean'] - rest['gsnr_01nm_db_mean']:.1f} dB",
             fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=12)
fig.text(0.125, -0.01, "Points : sorties d'amplificateurs · carrés : ROADM · courbe = ASE + non-linéarités (hors OSNR Tx/ROADM) ; "
         "GSNR final = valeur au récepteur calculée par GNPy", fontsize=8.5, color=INK2)
sign(fig)
fig.savefig(RES / "fig2_evolution_gsnr.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- 3. GSNR par OMS
rows = sorted(summary["oms"], key=lambda r: r["gsnr_01nm_db_mean"])
fig, ax = plt.subplots(figsize=(11, 7.4), dpi=150)
labels = [r["oms"].replace("Thies", "Thiès").replace("-", " → ", 1) if r["oms"].count("-") == 1 else
          r["oms"].replace("Thies", "Thiès") for r in rows]
labels = []
for r in rows:
    cities = OMS[r["oms"]][0]
    labels.append(f"{nice(cities[0])} → {nice(cities[-1])}")
vals = [r["gsnr_01nm_db_mean"] for r in rows]
cols = [AXCOL[AXIS[r["oms"]]] for r in rows]
bars = ax.barh(labels, vals, color=cols, height=0.62, edgecolor="white", linewidth=2, zorder=3)
for bar, r in zip(bars, rows):
    ax.text(bar.get_width() + 0.25, bar.get_y() + bar.get_height() / 2,
            f"{r['gsnr_01nm_db_mean']:.1f} dB   ·   {r['length_km']:.0f} km, {r['spans']} span{'s' if r['spans'] > 1 else ''}",
            va="center", fontsize=9.5, color=INK, zorder=4,
            bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none"))
ax.axvline(26, color="#9c9c9c", lw=1, ls=(0, (4, 3)), zorder=2)
ax.text(26.1, -0.62, "seuil 400G + marge (26 dB)", fontsize=8.5, color=INK2)
ax.set_xlim(0, 36)
ax.set_xlabel("GSNR au récepteur (dB, dans 0,1 nm)")
ax.grid(axis="x", color=GRID, lw=0.8)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(handles=[Line2D([], [], color=AXCOL[k], lw=8, label=AXLAB[k]) for k in AXCOL],
          loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, frameon=False, fontsize=9)
ax.set_title("GSNR de chaque liaison ROADM → ROADM (réseau nominal)", fontsize=13.5, fontweight="bold",
             color=INK, loc="left", pad=12)
sign(fig)
fig.savefig(RES / "fig3_gsnr_par_oms.png", bbox_inches="tight", facecolor="white")
plt.close(fig)
print("Figures écrites dans results/ep01/")
