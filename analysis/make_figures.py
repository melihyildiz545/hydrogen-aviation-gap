# -*- coding: utf-8 -*-
"""Hydrogen aviation ambition-implementation gap: analysis + figures.

Outputs (../figures): fig1_timeline.png, fig2_survival.png,
fig3_engineering_gaps.png, fig4_receding_horizon.png, stats.txt
"""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from pathlib import Path

rng = np.random.default_rng(42)
BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)

# ---- style ----------------------------------------------------------------
INK, SEC, MUT, GRID, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
BLUE = "#2a78d6"
CRIT, SERI, WARN, GOOD = "#d03b3b", "#ec835a", "#fab219", "#0ca30c"
mpl.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 8,
    "figure.facecolor": SURF, "axes.facecolor": SURF,
    "axes.edgecolor": "#c3c2b7", "axes.labelcolor": SEC,
    "xtick.color": MUT, "ytick.color": MUT,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 300, "savefig.facecolor": SURF,
})

df = pd.read_csv(BASE / "data" / "programs.csv")
stats = {}

# ---- Fig 1: ambition vs implementation timeline ---------------------------
DEAD = {"bankrupt", "terminated", "suspended", "abandoned_concept",
        "cancelled_element", "superseded", "stalled", "shelved"}
t = df[df.orig_target_year.notna() & (df.category != "eu_project") & (df.announce_year >= 2018)].copy()
t = t.sort_values("announce_year").reset_index(drop=True)

fig, ax = plt.subplots(figsize=(7.09, 4.4))
for i, r in t.iterrows():
    y = len(t) - 1 - i
    dead = r.status in DEAD
    col = CRIT if dead else SERI
    x_end = r.current_target_year if pd.notna(r.current_target_year) else 2026
    ax.plot([r.announce_year, r.orig_target_year], [y, y], color=MUT,
            lw=1.2, ls=(0, (2, 2)), zorder=2)
    if pd.notna(r.current_target_year):
        ax.plot([r.orig_target_year, x_end], [y, y], color=col, lw=2, zorder=3)
        ax.scatter([x_end], [y], s=34, color=col, zorder=4)
    ax.scatter([r.announce_year], [y], s=16, color=INK, zorder=4)
    ax.scatter([r.orig_target_year], [y], s=34, facecolor=SURF,
               edgecolor=col, lw=1.4, zorder=4)
    xx = None
    if dead:
        xx = 2026.6 if pd.isna(r.current_target_year) else x_end + 0.4
        ax.scatter([xx], [y], marker="x", s=42, color=CRIT, lw=1.6, zorder=5)
    label = {"bankrupt": "bankrupt", "terminated": "terminated",
             "suspended": "suspended, never flew", "abandoned_concept": "concept abandoned",
             "cancelled_element": "flight test cancelled", "superseded": "superseded",
             "stalled": "stalled, never flew", "shelved": "shelved",
             "pivoted": "pivoted (dual-fuel)", "delayed": "delayed",
             "delayed_descoped": "delayed & de-scoped",
             "completed_no_followup": "study completed, no follow-on",
             "completed_late": "completed late", "research_only": "research, outcome not reported",
             "active": "active, target not yet due"}.get(r.status, r.status)
    if r.program == "MTU Flying Fuel Cell":
        label = "merged into ZEROe line"
    xtxt = max(x_end if pd.notna(x_end) else 0, r.orig_target_year,
               xx if xx else 0, 2026) + 1.1
    ax.text(xtxt, y, f"{r.program} — {label}", va="center", fontsize=7,
            color=INK)
ax.set_yticks([])
ax.set_xlim(2018.8, 2056)
ax.set_xlabel("Year")
ax.set_title("Announced targets versus outcomes, hydrogen-aviation programmes",
             loc="left", fontsize=9.5, color=INK, pad=14)
ax.grid(axis="y", visible=False)
from matplotlib.lines import Line2D
fig.legend(handles=[
    Line2D([], [], marker="o", ls="", mfc=INK, mec=INK, ms=4, label="announced"),
    Line2D([], [], marker="o", ls="", mfc=SURF, mec=SERI, ms=6, label="original target"),
    Line2D([], [], marker="o", ls="", mfc=SERI, mec=SERI, ms=6, label="current target"),
    Line2D([], [], marker="x", ls="", mec=CRIT, ms=6, label="discontinued"),
], loc="lower center", ncol=4, frameon=False, fontsize=7,
    bbox_to_anchor=(0.5, -0.005))
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "fig1_timeline.png")
plt.close(fig)

# ---- Fig 2: Kaplan-Meier survival (modern wave, 2018+) --------------------
m = df[(df.announce_year >= 2018)].copy()
m["event"] = m.status.isin(DEAD).astype(int)
m["time"] = np.where(m.event == 1,
                     np.clip(2025.0 - m.announce_year, 0.5, None),  # approx event yr
                     2026.5 - m.announce_year)
# refine event times where known
evt_year = {"Universal Hydrogen": 2024.5, "TROPHY": 2024.9, "fLHYing Tank": 2025.3,
            "FASTER-H2": 2025.0, "APUS i-2": 2025.2, "Project Fresson": 2025.0,
            "Sirius Jet": 2025.5, "RISE H2 element": 2025.1, "FlyZero": 2025.3,
            "Hydrogen Capability Network": 2025.25, "D328 H2 demonstrator": 2025.5,
            "HERA H2 use-case": 2025.9}
for k, v in evt_year.items():
    m.loc[m.program == k, "time"] = v - m.loc[m.program == k, "announce_year"]
m = m[m.time > 0]
ts = np.sort(m.loc[m.event == 1, "time"].unique())
S, s_vals, n_at = 1.0, [], []
for tt in ts:
    n_risk = ((m.time >= tt)).sum()
    d = ((m.time == tt) & (m.event == 1)).sum()
    S *= (1 - d / n_risk)
    s_vals.append(S)
km_x = np.concatenate([[0], np.repeat(ts, 2), [m.time.max()]])
km_y = np.concatenate([[1, 1], np.repeat(s_vals, 2)])
fig, ax = plt.subplots(figsize=(3.46, 2.8))
ax.plot(km_x, km_y, color=BLUE, lw=2)
cens = m[m.event == 0]
# mark censored (still-active) programmes on the curve
def s_at(x):
    idx = np.searchsorted(ts, x, side="right") - 1
    return 1.0 if idx < 0 else s_vals[idx]
ax.scatter(cens.time, [s_at(x) for x in cens.time], marker="|", s=40,
           color=SEC, zorder=4, label="still active (censored)")
ax.set_ylim(0, 1.02); ax.set_xlim(0, 8.6)
ax.set_xlabel("Years since programme announcement")
ax.set_ylabel("Share of programmes still active")
ax.set_title("Survival of hydrogen-aviation programmes\nannounced 2018–2024",
             loc="left", fontsize=9, color=INK)
five = s_at(5.0)
ax.annotate(f"{five:.0%} survive\n5 years", xy=(5, five), xytext=(5.6, five + 0.18),
            fontsize=7, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUT, lw=0.8))
ax.legend(frameon=False, fontsize=6.5, loc="lower left")
fig.tight_layout()
fig.savefig(FIG / "fig2_survival.png")
plt.close(fig)
stats["km_n"] = int(len(m)); stats["km_events"] = int(m.event.sum())
stats["km_S5"] = round(float(five), 3)

# ---- Fig 3: engineering gaps ----------------------------------------------
gaps = [  # (label, current, required, unit)
    ("LH$_2$ tank gravimetric index\n(achieved vs min. viable design)", 0.35, 0.50, ""),
    ("Fuel-cell system specific power\n(kW kg$^{-1}$, single-aisle need)", 1.5, 2.5, ""),
    ("Flight-demonstrated fuel-cell\npower (MW, vs single-aisle)", 1.0, 15.0, ""),
    ("Aero micromix combustion\nTRL (vs TRL 9)", 4, 9, ""),
    ("Global LH$_2$ liquefaction\n(t d$^{-1}$, vs ~30 hub airports)", 400, 10800, ""),
    ("Announced green-H$_2$ pipeline\nreaching FID (%)", 4, 100, ""),
]
fig, ax = plt.subplots(figsize=(4.72, 3.0))
ys = np.arange(len(gaps))[::-1]
for y, (lab, cur, req, _) in zip(ys, gaps):
    frac = cur / req
    ax.barh(y, 1.0, height=0.55, color=GRID, zorder=2)
    ax.barh(y, frac, height=0.55, color=BLUE, zorder=3)
    ax.text(1.02, y, f"×{req / cur:.1f}".rstrip("0").rstrip("."),
            va="center", fontsize=7.5, color=INK, fontweight="bold")
    ax.text(-0.02, y, lab, va="center", ha="right", fontsize=7, color=INK)
ax.set_xlim(0, 1.14); ax.set_ylim(-0.6, len(gaps) - 0.4)
ax.set_yticks([]); ax.grid(visible=False)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
ax.set_xticklabels(["0%", "25%", "50%", "75%", "requirement"])
ax.set_title("State of the art as a share of the level required\nfor at-scale hydrogen aviation (gap multiple at right)",
             loc="left", fontsize=9, color=INK)
for s in ("left",): ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "fig3_engineering_gaps.png")
plt.close(fig)

# ---- Fig 4: receding horizon (Monte Carlo) --------------------------------
# observed slip rates r = slip years per elapsed year since announcement
obs = {"ZEROe": 7.5 / 5, "Clean Aviation HPA": 7.5 / 3.5, "ZA600": 4 / 6,
       "ZA2000": 4 / 5, "Fokker Next Gen": 6 / 4, "BYA-1": 2 / 3,
       "Stralis B1900D": 4 / 5, "Project Fresson (min)": 3 / 4}
r_obs = np.array(list(obs.values()))
N = 100_000
r = rng.choice(r_obs, N) * rng.normal(1, 0.15, N)        # resample + noise
f = rng.uniform(0.2, 0.8, N)                              # persistence of slip
T0 = rng.uniform(2040, 2045, N)                           # current stated target
rho = np.clip(r * f, 0, None)
conv = rho < 0.999
eis = np.full(N, np.nan)
eis[conv] = 2026 + (T0[conv] - 2026) / (1 - rho[conv])
eis_c = eis[conv]
stats["mc_r_median"] = round(float(np.median(r_obs)), 2)
stats["mc_nonconverge_pct"] = round(100 * (1 - conv.mean()), 1)
stats["mc_eis_median"] = round(float(np.nanmedian(eis_c)), 1)
stats["mc_eis_p10"] = round(float(np.nanpercentile(eis_c, 10)), 1)
stats["mc_eis_p90"] = round(float(np.nanpercentile(eis_c, 90)), 1)
stats["mc_after2060_pct_all"] = round(
    100 * ((~conv).sum() + (eis_c > 2060).sum()) / N, 1)

fig, ax = plt.subplots(figsize=(4.72, 2.9))
bins = np.arange(2040, 2101, 2)
h, edges = np.histogram(np.clip(eis_c, None, 2100), bins=bins)
h = h / N * 100
ax.bar(edges[:-1], h, width=1.7, align="edge", color=BLUE, zorder=3)
nc = 100 * (1 - conv.mean())
ax.bar([2105], [nc], width=3.4, color=CRIT, zorder=3, align="edge")
ax.text(2106.7, nc + 1.2, f"never\nconverges\n{nc:.0f}%", ha="center",
        fontsize=7, color=CRIT)
med = np.nanmedian(eis_c)
ax.axvline(med, color=INK, lw=1, ls=(0, (3, 2)))
ax.text(med + 0.8, 11.8, f"median {med:.0f}\n(of converging draws)",
        fontsize=7, color=INK, va="top")
ax.set_xlim(2039, 2112)
ax.set_xticks([2040, 2050, 2060, 2070, 2080, 2090, 2099, 2106.7])
ax.set_xticklabels(["2040", "2050", "2060", "2070", "2080", "2090", "≥2100", "n.c."])
ax.set_xlabel("Projected entry into service, single-aisle-class hydrogen aircraft")
ax.set_ylabel("Share of simulations (%)")
ax.set_title("If observed schedule slip persists even partially,\nthe stated 2040-45 target keeps receding",
             loc="left", fontsize=9, color=INK)
fig.tight_layout()
fig.savefig(FIG / "fig4_receding_horizon.png")
plt.close(fig)

# ---- headline stats --------------------------------------------------------
prod = df[df.orig_target_year.notna()]
met = 0  # no programme met its originally announced target
stats["n_programs"] = int(len(df))
stats["n_with_targets"] = int(len(prod))
stats["targets_met"] = met
slips = df.slip_years.dropna()
stats["slip_median"] = float(slips.median())
stats["slip_mean"] = round(float(slips.mean()), 1)
dead_n = int(df.status.isin(DEAD).sum())
stats["discontinued_n"] = dead_n
stats["funds_tracked_musd"] = round(float(df.funds_musd.sum()), 0)
(FIG / "stats.txt").write_text(json.dumps(stats, indent=2), encoding="utf-8")
print(json.dumps(stats, indent=2))
