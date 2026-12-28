# -*- coding: utf-8 -*-
"""IP-1 (reference-class) + IP-3 (sensitivity suite) on the expanded dataset.

Outputs: figures/fig2_survival.png (updated), fig4_receding_horizon.png (updated),
fig5_reference_class.png (new), fig6_sensitivity.png (new ED), stats2.txt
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
NOW = 2026.5

INK, SEC, MUT, GRID, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
CRIT, SERI = "#d03b3b", "#ec835a"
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
ref = pd.read_csv(BASE / "data" / "reference_cohorts.csv")
stats = {}

DEAD = {"bankrupt", "terminated", "suspended", "abandoned_concept",
        "cancelled_element", "superseded", "stalled", "shelved"}

stats["n_programs"] = int(len(df))
stats["n_with_targets"] = int(df.orig_target_year.notna().sum())
stats["discontinued_n"] = int(df.status.isin(DEAD).sum())

# ---- consistent slip-rate definition -------------------------------------
# r = announced-schedule slip observed by mid-2026, per year since announcement
AIRCRAFT_TT = {"EIS", "certification", "first_flight"}
sl = df[df.slip_years.notna() & df.current_target_year.notna()].copy()
sl["slip_rate"] = sl.slip_years / (NOW - sl.announce_year)
r_air = sl[sl.target_type.isin(AIRCRAFT_TT) | (sl.program == "Clean Aviation HPA")]
r_obs = dict(zip(r_air.program, r_air.slip_rate.round(3)))
# drop zero-slip active rows (Kawasaki, Conscious) from the observed-slip set:
r_obs = {k: v for k, v in r_obs.items() if v > 0}
r_vals = np.array(list(r_obs.values()))
stats["r_obs"] = r_obs
stats["r_median"] = round(float(np.median(r_vals)), 2)

# demo-target slip rates (sensitivity S7)
r_demo = sl[~sl.index.isin(r_air.index)]
r_demo_vals = r_demo.slip_rate.values

# ---- IP-1: permutation test vs conventional cohort ------------------------
conv = ref[(ref.cohort == "conventional") & ref.slip_rate.notna()]
conv_clean = conv[conv.external_shock == 0].slip_rate.values
conv_all = conv.slip_rate.values
evtol = ref[(ref.cohort == "evtol") & ref.slip_rate.notna()].slip_rate.values
nuc = ref[(ref.cohort == "nuclear_foak") & ref.slip_rate.notna()].slip_rate.values

def perm_test(a, b, n=100_000, statfun=np.median):
    obs = statfun(a) - statfun(b)
    pool = np.concatenate([a, b])
    k = len(a)
    cnt = 0
    for _ in range(n):
        rng.shuffle(pool)
        if statfun(pool[:k]) - statfun(pool[k:]) >= obs:
            cnt += 1
    return obs, cnt / n

d_med, p_med = perm_test(r_vals.copy(), conv_clean.copy())
stats["perm_median_diff"] = round(float(d_med), 2)
stats["perm_p"] = round(float(p_med), 4)
d_s, p_shock = perm_test(r_vals.copy(), conv_all.copy())
stats["perm_p_shock_included"] = round(float(p_shock), 4)
stats["conv_median"] = round(float(np.median(conv_clean)), 2)
stats["conv_median_all"] = round(float(np.median(conv_all)), 2)
stats["evtol_median"] = round(float(np.median(evtol)), 2)
stats["nuclear_median"] = round(float(np.median(nuc)), 2)

# ---- Fig 5: reference-class strip plot ------------------------------------
groups = [
    ("Conventional airliners\n(clean-sheet & derivative)", conv_clean, MUT, conv[conv.external_shock == 1].slip_rate.values, "1 of 12 cancelled"),
    ("eVTOL / electric\naviation", evtol, AQUA, None, "3 of 7 bankrupt or paused"),
    ("First-of-a-kind\nnuclear", nuc, ORANGE, None, None),
    ("Hydrogen aviation\n(this study)", r_vals, CRIT, None, f"{stats['discontinued_n']} of 53 discontinued"),
]
fig, ax = plt.subplots(figsize=(4.72, 3.2))
for i, (lab, vals, col, shock, note) in enumerate(groups):
    jit = rng.uniform(-0.13, 0.13, len(vals))
    ax.scatter(vals, np.full(len(vals), i) + jit, s=26, color=col, zorder=4,
               edgecolor=SURF, linewidth=0.6)
    if shock is not None and len(shock):
        ax.scatter(shock, np.full(len(shock), i) + rng.uniform(-0.13, 0.13, len(shock)),
                   s=26, facecolor=SURF, edgecolor=col, linewidth=1.2, zorder=4)
    m = np.median(vals)
    ax.plot([m, m], [i - 0.24, i + 0.24], color=INK, lw=1.6, zorder=5)
    ax.text(1.92, i + 0.26, f"median {m:.2f}", fontsize=7, color=INK,
            ha="right", va="bottom")
    if note:
        ax.text(1.92, i - 0.34, note, fontsize=6.3, color=SEC, ha="right",
                style="italic")
ax.set_yticks(range(len(groups)))
ax.set_yticklabels([g[0] for g in groups], fontsize=7.2, color=INK)
ax.set_xlim(-0.05, 1.95)
ax.set_xlabel("Schedule slip rate (years of slip per year since announcement)")
ax.set_title("Hydrogen-aviation programmes slip like first-of-a-kind\nenergy megaprojects, not like aircraft programmes",
             loc="left", fontsize=9, color=INK)
ax.grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(FIG / "fig5_reference_class.png")
plt.close(fig)

# ---- updated KM (expanded cohort, 2018+) ----------------------------------
evt_year = {"Universal Hydrogen": 2024.5, "TROPHY": 2024.9, "fLHYing Tank": 2025.3,
            "FASTER-H2": 2025.0, "APUS i-2": 2025.2, "Project Fresson": 2025.0,
            "Sirius Jet": 2025.5, "RISE H2 element": 2025.1, "FlyZero": 2025.3,
            "Hydrogen Capability Network": 2025.25, "D328 H2 demonstrator": 2025.5,
            "HERA H2 use-case": 2025.9, "Embraer Energia": 2024.6,
            "ZeroAvia HyperTruck/Q400": 2025.9, "Lingque-H": 2021.0}

def km(frame, dead_set):
    m = frame.copy()
    m["event"] = m.status.isin(dead_set).astype(int)
    m["time"] = NOW - m.announce_year
    for k, v in evt_year.items():
        if k in set(m.program):
            i = m.program == k
            if m.loc[i, "event"].iloc[0] == 1:
                m.loc[i, "time"] = v - m.loc[i, "announce_year"]
    m = m[m.time > 0]
    ts = np.sort(m.loc[m.event == 1, "time"].unique())
    S, sv = 1.0, []
    for tt in ts:
        n_risk = (m.time >= tt).sum()
        d = ((m.time == tt) & (m.event == 1)).sum()
        S *= 1 - d / n_risk
        sv.append(S)
    def s_at(x):
        idx = np.searchsorted(ts, x, side="right") - 1
        return 1.0 if idx < 0 else sv[idx]
    return m, ts, sv, s_at

modern = df[df.announce_year >= 2018]
m, ts, sv, s_at = km(modern, DEAD)
stats["km_n"] = int(len(m)); stats["km_events"] = int(m.event.sum())
stats["km_S5"] = round(float(s_at(5.0)), 3)

fig, ax = plt.subplots(figsize=(3.46, 2.8))
km_x = np.concatenate([[0], np.repeat(ts, 2), [m.time.max()]])
km_y = np.concatenate([[1, 1], np.repeat(sv, 2)])
ax.plot(km_x, km_y, color=BLUE, lw=2)
cens = m[m.event == 0]
ax.scatter(cens.time, [s_at(x) for x in cens.time], marker="|", s=40,
           color=SEC, zorder=4, label="still active (censored)")
ax.set_ylim(0, 1.02); ax.set_xlim(0, 8.9)
ax.set_xlabel("Years since programme announcement")
ax.set_ylabel("Share of programmes still active")
ax.set_title(f"Survival of hydrogen-aviation programmes\nannounced 2018–2025 (n = {len(m)})",
             loc="left", fontsize=9, color=INK)
five = s_at(5.0)
ax.annotate(f"{five:.0%} survive\n5 years", xy=(5, five), xytext=(5.7, five + 0.2),
            fontsize=7, color=INK, arrowprops=dict(arrowstyle="-", color=MUT, lw=0.8))
ax.legend(frameon=False, fontsize=6.5, loc="lower left")
fig.tight_layout()
fig.savefig(FIG / "fig2_survival.png")
plt.close(fig)

# ---- MC engine ------------------------------------------------------------
def run_mc(r_pool, f_lo=0.2, f_hi=0.8, N=100_000, seed=7):
    g = np.random.default_rng(seed)
    r = g.choice(r_pool, N) * g.normal(1, 0.15, N)
    f = g.uniform(f_lo, f_hi, N)
    T0 = g.uniform(2040, 2045, N)
    rho = np.clip(r * f, 0, None)
    conv_mask = rho < 0.999
    eis = np.full(N, np.nan)
    eis[conv_mask] = 2026 + (T0[conv_mask] - 2026) / (1 - rho[conv_mask])
    return eis, conv_mask

eis, cmask = run_mc(r_vals)
stats["mc_eis_median"] = round(float(np.nanmedian(eis[cmask])), 1)
stats["mc_eis_p10"] = round(float(np.nanpercentile(eis[cmask], 10)), 1)
stats["mc_eis_p90"] = round(float(np.nanpercentile(eis[cmask], 90)), 1)
stats["mc_nonconverge_pct"] = round(100 * (1 - cmask.mean()), 1)

# Fig 4 (updated) -----------------------------------------------------------
fig, ax = plt.subplots(figsize=(4.72, 2.9))
bins = np.arange(2040, 2101, 2)
h, edges = np.histogram(np.clip(eis[cmask], None, 2100), bins=bins)
h = h / len(eis) * 100
ax.bar(edges[:-1], h, width=1.7, align="edge", color=BLUE, zorder=3)
nc = 100 * (1 - cmask.mean())
ax.bar([2105], [nc], width=3.4, color=CRIT, zorder=3, align="edge")
ax.text(2106.7, nc + 1.2, f"never\nconverges\n{nc:.0f}%", ha="center", fontsize=7, color=CRIT)
med = np.nanmedian(eis[cmask])
ax.axvline(med, color=INK, lw=1, ls=(0, (3, 2)))
ax.text(med + 0.8, 11.8, f"median {med:.0f}\n(of converging draws)", fontsize=7,
        color=INK, va="top")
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

# ---- IP-3: sensitivity suite ---------------------------------------------
sens = {}

# S1 censoring assumptions on KM
_, _, _, s_b = km(modern, DEAD - {"stalled", "shelved"})
sens["S1a_KM_S5_ambiguous_censored"] = round(float(s_b(5.0)), 3)
_, _, _, s_c = km(modern, DEAD | {"completed_no_followup", "pivoted"})
sens["S1b_KM_S5_broad_event"] = round(float(s_c(5.0)), 3)
sens["S1_base_KM_S5"] = stats["km_S5"]

# S1c contested codings counted as discontinued (six records recoded in Dec 2026)
CONTESTED = ["Embraer Energia", "HERA H2 use-case", "Hydrogen Capability Network",
             "FlyZero", "D328 H2 demonstrator", "RISE H2 element"]
alt = modern.copy(); alt.loc[alt.program.isin(CONTESTED), "status"] = "stalled"
ma, _, _, s_d = km(alt, DEAD)
sens["S1c_KM_S5_contested_as_events"] = round(float(s_d(5.0)), 3)
sens["S1c_events"] = int(ma.event.sum())
# S1d zero-slip Conscious, and D328 with its 2027 date, added to the slip pool
for lab, extra in {"conscious": [0.0], "D328_2027": [2/5.5], "both": [0.0, 2/5.5]}.items():
    pool = np.concatenate([r_vals, extra]); e, cm = run_mc(pool)
    sens[f"pool+{lab}"] = [round(float(np.median(pool)), 2), round(perm_test(pool.copy(), conv_clean.copy())[1], 4),
        round(perm_test(pool.copy(), conv_all.copy())[1], 4), round(float(np.nanmedian(e[cm])), 1)]

# S2 scope: aircraft programmes only
air_only = modern[modern.category == "aircraft_program"]
_, _, _, s_a = km(air_only, DEAD)
sens["S2_KM_S5_aircraft_only"] = round(float(s_a(5.0)), 3)

# S3 leave-one-out on MC median
loo = {}
for k in r_obs:
    pool = np.array([v for kk, v in r_obs.items() if kk != k])
    e, cm = run_mc(pool)
    loo[k] = round(float(np.nanmedian(e[cm])), 1)
sens["S3_LOO_mc_median_range"] = [min(loo.values()), max(loo.values())]
sens["S3_LOO_detail"] = loo

# S4 persistence ranges
for lab, (lo, hi) in {"low_persistence_0.1-0.5": (0.1, 0.5),
                      "high_persistence_0.5-1.0": (0.5, 1.0)}.items():
    e, cm = run_mc(r_vals, lo, hi)
    sens[f"S4_{lab}_median"] = round(float(np.nanmedian(e[cm])), 1)
    sens[f"S4_{lab}_nonconv_pct"] = round(100 * (1 - cm.mean()), 1)

# S5 optimistic: hydrogen behaves like conventional programmes henceforth
e, cm = run_mc(conv_clean, 1.0, 1.0)   # full persistence of *conventional* rates
sens["S5_conventional_rates_median"] = round(float(np.nanmedian(e[cm])), 1)
sens["S5_conventional_rates_p90"] = round(float(np.nanpercentile(e[cm], 90)), 1)

# S6 permutation with shock programmes included -> already computed
sens["S6_perm_p_shock_included"] = stats["perm_p_shock_included"]

# S7 include demonstration-target slip rates
pool7 = np.concatenate([r_vals, r_demo_vals[r_demo_vals > 0]])
e, cm = run_mc(pool7)
sens["S7_incl_demo_targets_median"] = round(float(np.nanmedian(e[cm])), 1)
sens["S7_r_median_incl_demo"] = round(float(np.median(pool7)), 2)

stats["sensitivity"] = sens

# ---- Fig 6 (ED): sensitivity of the headline MC median --------------------
rows = [
    ("Base case", stats["mc_eis_median"], BLUE),
    ("Low slip persistence (10–50%)", sens["S4_low_persistence_0.1-0.5_median"], MUT),
    ("High slip persistence (50–100%)", sens["S4_high_persistence_0.5-1.0_median"], MUT),
    ("Leave-one-out (min)", sens["S3_LOO_mc_median_range"][0], MUT),
    ("Leave-one-out (max)", sens["S3_LOO_mc_median_range"][1], MUT),
    ("Incl. demonstration-target rates", sens["S7_incl_demo_targets_median"], MUT),
    ("Slip like conventional airliners\n(optimistic bound)", sens["S5_conventional_rates_median"], AQUA),
]
fig, ax = plt.subplots(figsize=(4.72, 2.9))
ys = np.arange(len(rows))[::-1]
for y, (lab, v, col) in zip(ys, rows):
    ax.barh(y, v - 2040, left=2040, height=0.55, color=col, zorder=3)
    ax.text(v + 0.6, y, f"{v:.0f}", va="center", fontsize=7.5, color=INK,
            fontweight="bold")
    ax.text(2039.4, y, lab, va="center", ha="right", fontsize=7, color=INK)
ax.axvline(2050, color=CRIT, lw=1, ls=(0, (3, 2)))
ax.text(2050.4, 0.55, "2050 climate\ntarget", fontsize=6.5, color=CRIT, va="center")
ax.set_yticks([]); ax.grid(axis="y", visible=False)
ax.set_xlim(2026, 2078)
ax.set_xticks([2040, 2050, 2060, 2070])
ax.set_xlabel("Median projected entry into service (converging draws)")
ax.set_title("No specification recovers the original 2035 promise;\neven the optimistic bound lands in the late 2040s",
             loc="left", fontsize=9, color=INK)
for s in ("left",):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "fig6_sensitivity.png")
plt.close(fig)

(FIG / "stats2.txt").write_text(json.dumps(stats, indent=2), encoding="utf-8")
print(json.dumps(stats, indent=2))
