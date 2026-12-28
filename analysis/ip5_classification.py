# -*- coding: utf-8 -*-
"""Classification cross-tabs + Fisher tests, Greenwood CI on KM,
MC validation (LOO hindcast + 787/A380 historical hindcasts).

Outputs: figures/fig2_survival.png (with 95% CI band), stats3.txt,
table1 counts printed as markdown.
"""
import json
from math import comb
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "figures"
NOW = 2026.5
INK, SEC, MUT, GRID, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
BLUE = "#2a78d6"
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

DEAD = {"bankrupt", "terminated", "suspended", "abandoned_concept",
        "cancelled_element", "superseded", "stalled", "shelved"}
ADVERSE = DEAD | {"descoped", "delayed_descoped", "pivoted"}
df["dead"] = df.status.isin(DEAD)
df["adverse"] = df.status.isin(ADVERSE)

def fisher_2x2(a, b, c, d):
    """One-sided Fisher exact P(>=a) for table [[a,b],[c,d]]."""
    n, r1, c1 = a + b + c + d, a + b, a + c
    denom = comb(n, r1)
    p = 0.0
    for x in range(a, min(r1, c1) + 1):
        if r1 - x <= n - c1:
            p += comb(c1, x) * comb(n - c1, r1 - x) / denom
    return p

def rate_table(frame, col, outcome):
    out = {}
    tmp = frame[frame[col] != "na"].copy()
    tmp = tmp.assign(lab=tmp[col].str.split("|")).explode("lab")
    for lab, g in tmp.groupby("lab"):
        out[lab] = {"n": int(len(g)), outcome: int(g[outcome].sum()),
                    "rate": round(float(g[outcome].mean()), 2)}
    return out

# --- fuel state: LH2-touching vs GH2-only ---------------------------------
fs = df[df.fuel_state != "na"].copy()
fs["lh2"] = fs.fuel_state.str.contains("LH2")
lh2, gh2 = fs[fs.lh2], fs[~fs.lh2]
stats["fuel_state"] = {
    "LH2_touching": {"n": len(lh2), "adverse": int(lh2.adverse.sum()),
                     "rate": round(float(lh2.adverse.mean()), 2)},
    "GH2_only": {"n": len(gh2), "adverse": int(gh2.adverse.sum()),
                 "rate": round(float(gh2.adverse.mean()), 2)},
    "fisher_p_adverse": round(fisher_2x2(int(lh2.adverse.sum()),
                                         int((~lh2.adverse).sum()),
                                         int(gh2.adverse.sum()),
                                         int((~gh2.adverse).sum())), 3),
}
# de-scope events specifically (descoped / delayed_descoped): LH2 share
desc = df[df.status.isin({"descoped", "delayed_descoped"})]
stats["descope_events"] = {"n": len(desc),
                           "touching_LH2": int(desc.fuel_state.str.contains("LH2").sum())}

# --- propulsion / scale / funding / target-type ----------------------------
stats["propulsion_adverse"] = rate_table(df, "propulsion", "adverse")
stats["scale_adverse"] = rate_table(df, "scale_class", "adverse")
stats["funding_dead"] = rate_table(df, "funding_model", "dead")

vc = df[df.funding_model == "VC"]
nvc = df[df.funding_model.isin({"state", "OEM", "mixed"})]
stats["fisher_p_vc_dead"] = round(fisher_2x2(int(vc.dead.sum()), int((~vc.dead).sum()),
                                             int(nvc.dead.sum()), int((~nvc.dead).sum())), 3)

prod = df[df.target_type.isin({"EIS", "certification"})]
demo = df[df.target_type.isin({"demonstration", "ground_test", "first_flight", "flight_test"})]
stats["target_type"] = {
    "product_promise": {"n": len(prod), "adverse": int(prod.adverse.sum()),
                        "rate": round(float(prod.adverse.mean()), 2)},
    "demo_promise": {"n": len(demo), "adverse": int(demo.adverse.sum()),
                     "rate": round(float(demo.adverse.mean()), 2)},
    "fisher_p": round(fisher_2x2(int(prod.adverse.sum()), int((~prod.adverse).sum()),
                                 int(demo.adverse.sum()), int((~demo.adverse).sum())), 3),
}
# scale trend: subMW vs multiMW adverse
sc = stats["scale_adverse"]
stats["fisher_p_scale"] = round(fisher_2x2(
    sc["multiMW"]["adverse"], sc["multiMW"]["n"] - sc["multiMW"]["adverse"],
    sc["subMW"]["adverse"], sc["subMW"]["n"] - sc["subMW"]["adverse"]), 3)

# --- KM with Greenwood 95% CI ---------------------------------------------
evt_year = {"Universal Hydrogen": 2024.5, "TROPHY": 2024.9, "fLHYing Tank": 2025.3,
            "FASTER-H2": 2025.0, "APUS i-2": 2025.2, "Project Fresson": 2025.0,
            "Sirius Jet": 2025.5, "RISE H2 element": 2025.1, "FlyZero": 2025.3,
            "Hydrogen Capability Network": 2025.25, "D328 H2 demonstrator": 2025.5,
            "HERA H2 use-case": 2025.9, "Embraer Energia": 2024.6,
            "ZeroAvia HyperTruck/Q400": 2025.9, "Lingque-H": 2021.0}
m = df[df.announce_year >= 2018].copy()
m["event"] = m.status.isin(DEAD).astype(int)
m["time"] = NOW - m.announce_year
for k, v in evt_year.items():
    i = m.program == k
    if i.any() and m.loc[i, "event"].iloc[0] == 1:
        m.loc[i, "time"] = v - m.loc[i, "announce_year"]
m = m[m.time > 0]
ts = np.sort(m.loc[m.event == 1, "time"].unique())
S, sv, var_sum, lo, hi = 1.0, [], 0.0, [], []
for tt in ts:
    n_risk = (m.time >= tt).sum()
    d = ((m.time == tt) & (m.event == 1)).sum()
    S *= 1 - d / n_risk
    var_sum += d / (n_risk * (n_risk - d))
    se = S * np.sqrt(var_sum)
    sv.append(S); lo.append(max(0, S - 1.96 * se)); hi.append(min(1, S + 1.96 * se))
def s_at(x):
    idx = np.searchsorted(ts, x, side="right") - 1
    return 1.0 if idx < 0 else sv[idx]
stats["km_S5"] = round(float(s_at(5.0)), 3)
i5 = np.searchsorted(ts, 5.0, side="right") - 1
stats["km_S5_ci"] = [round(float(lo[i5]), 3), round(float(hi[i5]), 3)]

fig, ax = plt.subplots(figsize=(3.46, 2.8))
step_x = np.concatenate([[0], np.repeat(ts, 2), [m.time.max()]])
step = lambda vals: np.concatenate([[1, 1], np.repeat(vals, 2)])
ax.fill_between(step_x, step(lo), step(hi), color=BLUE, alpha=0.15, lw=0, zorder=2)
ax.plot(step_x, step(sv), color=BLUE, lw=2, zorder=3)
cens = m[m.event == 0]
ax.scatter(cens.time, [s_at(x) for x in cens.time], marker="|", s=40,
           color=SEC, zorder=4, label="not discontinued (censored)")
ax.set_ylim(0, 1.02); ax.set_xlim(0, 8.9)
ax.set_xlabel("Years since programme announcement")
ax.set_ylabel("Share of programmes not discontinued")
ax.set_title(f"Survival of hydrogen-aviation programmes\nannounced 2018–2025 (n = {len(m)}; 95% CI)",
             loc="left", fontsize=9, color=INK)
five = s_at(5.0)
ax.annotate(f"{five:.0%} survive 5 years\n(95% CI {stats['km_S5_ci'][0]:.0%}–{stats['km_S5_ci'][1]:.0%})",
            xy=(5, five), xytext=(4.4, 0.38), fontsize=7, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUT, lw=0.8))
ax.legend(frameon=False, fontsize=6.5, loc="lower left")
fig.tight_layout()
fig.savefig(FIG / "fig2_survival.png")
plt.close(fig)

# --- MC validation ---------------------------------------------------------
# (a) leave-one-out hindcast of accumulated slip
r_obs = {"ZEROe": (2020, 7.5), "Clean Aviation HPA": (2022, 7.5),
         "ZA600": (2020, 4), "ZA2000": (2021, 4), "Fokker Next Gen": (2022, 6),
         "BYA-1": (2023, 2), "Stralis B1900D": (2021, 4)}
rates = {k: s / (NOW - a) for k, (a, s) in r_obs.items()}
errs = []
for k, (a, s) in r_obs.items():
    med = np.median([v for kk, v in rates.items() if kk != k])
    pred = med * (NOW - a)
    errs.append(abs(pred - s))
stats["loo_slip_mae_years"] = round(float(np.mean(errs)), 2)
stats["loo_slip_maxerr_years"] = round(float(np.max(errs)), 2)

# (b) historical hindcasts: apply recession model at first-delay date
def hindcast(t0, T_curr, r, actual, f_grid=(0.2, 0.5, 0.8, 1.0)):
    out = {}
    for f in f_grid:
        rho = r * f
        out[f"f={f}"] = round(t0 + (T_curr - t0) / (1 - rho), 1) if rho < 1 else None
    out["actual"] = actual
    return out

# 787: launch Apr 2004, orig EIS May 2008; by Apr 2008 announced cum. slip ~1.3y
# (deliveries Q3-2009), elapsed 4.0 -> r=0.33; info date 2008.3, T=2009.7
stats["hindcast_787"] = hindcast(2008.3, 2009.7, 1.3 / 4.0, 2011.7)
# A380: launch Dec 2000, orig EIS early 2006; Jun 2005 first delay ~0.5y,
# elapsed 4.5 -> r=0.11; info date 2005.5, T=2006.7; actual services Oct 2007
stats["hindcast_A380"] = hindcast(2005.5, 2006.7, 0.5 / 4.5, 2007.8)

(FIG / "stats3.txt").write_text(json.dumps(stats, indent=2), encoding="utf-8")
print(json.dumps(stats, indent=2))

# --- Table 1 (markdown) ----------------------------------------------------
print("\n--- TABLE 1 counts ---")
for col in ("propulsion", "fuel_state", "scale_class", "funding_model", "target_type"):
    t = rate_table(df.assign(**{col: df[col].astype(str)}), col, "adverse")
    print(col, t)
