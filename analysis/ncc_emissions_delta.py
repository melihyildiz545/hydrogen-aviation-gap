# -*- coding: utf-8 -*-
"""Climate cost of the receding horizon: cumulative CO2 mitigation forfeited
by hydrogen aviation arriving in 2053 (median projection) instead of 2035
(original promise).

Model: after entry into service E, hydrogen's abatement share of aviation CO2
ramps linearly from 0 to a cap over a fleet-penetration period (default 15 y,
consistent with Oesingmann et al. 2024: ~9% of aviation CO2 by 2050 for
mid-2030s EIS and ~27% route-suitable market share limited by fleet turnover),
then stays at the cap. Aviation CO2 baseline 1.0 Gt/yr (2019 level), with a
growth variant. Deliberately simple and transparent; a scenario grid spans the
cap (6% Destination-2050-revised, 9% central, 20% original industry ambition),
horizon (2060/2070/2080), ramp (10/15/20 y) and growth (0%/+2%/yr).
"""
import json
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
E0 = 1.0  # GtCO2/yr aviation, 2019-level baseline


def cumulative_abatement(eis, cap, horizon, ramp=15, growth=0.0):
    years = np.arange(2026, horizon + 1)
    emis = E0 * (1 + growth) ** (years - 2019)
    frac = np.clip((years - eis) / ramp, 0, 1) * cap
    return float((emis * frac).sum())


grid = {}
for cap in (0.06, 0.09, 0.20):
    for horizon in (2060, 2070, 2080):
        for ramp in (10, 15, 20):
            for growth in (0.0, 0.02):
                a35 = cumulative_abatement(2035, cap, horizon, ramp, growth)
                a53 = cumulative_abatement(2053, cap, horizon, ramp, growth)
                grid[f"cap{int(cap*100)}_h{horizon}_r{ramp}_g{int(growth*100)}"] = {
                    "eis2035_Gt": round(a35, 2), "eis2053_Gt": round(a53, 2),
                    "forfeited_Gt": round(a35 - a53, 2)}

central = grid["cap9_h2070_r15_g0"]
deltas = [v["forfeited_Gt"] for v in grid.values()]
res = {
    "central_forfeited_Gt_2070": central["forfeited_Gt"],
    "central_eis2035_Gt": central["eis2035_Gt"],
    "central_eis2053_Gt": central["eis2053_Gt"],
    "range_forfeited_Gt": [round(min(deltas), 2), round(max(deltas), 2)],
    "abatement_before_2050_eis2053_Gt": round(
        cumulative_abatement(2053, 0.09, 2050), 3),
    "abatement_before_2050_eis2035_Gt": round(
        cumulative_abatement(2035, 0.09, 2050), 3),
    "grid": grid,
}
(BASE / "figures" / "stats_ncc_emissions.txt").write_text(
    json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "grid"}, indent=2))
