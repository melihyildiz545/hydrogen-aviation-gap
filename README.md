# The hydrogen aviation ambition and implementation gap — data & code

Data, analysis code and figures accompanying:

> Yıldız, M. & Öztürk, O. **The hydrogen aviation ambition and implementation gap.** Manuscript under submission (2026).

We assemble and classify 53 hydrogen-aviation programmes, projects and demonstrators announced since 1988 across three continents, track every publicly dated target against its outcome, benchmark schedule behaviour against reference classes (conventional airliners, eVTOL, first-of-a-kind nuclear), and project entry into service with a hindcast-validated receding-horizon Monte Carlo model.

## Headline results

- **None of 39** dated targets is documented as met in full (five are not yet due); **12 of 53** undertakings discontinued
- Five-year discontinuation ≈ **24%** for the 2018–2025 cohort (Kaplan–Meier, 95% CI 10–39%); 18–42% under alternative codings
- Median schedule slip **0.73 yr/yr** vs 0.21 for conventional airliners (permutation p = 0.009); close to three first-of-a-kind nuclear projects (median 0.61)
- **6 of 7** formal de-scope events removed or downgraded a liquid-hydrogen element
- Projected single-aisle entry into service: median **2053**; no specification recovers a date before 2047

## Update, December 2026

Every record coded as discontinued was re-examined, and six did not meet the definition in the coding manual. Embraer Energia, the D328 H2 demonstrator, the HERA H2 use-case and the RISE H2 element are now `delayed`; FlyZero and the Hydrogen Capability Network are now `completed_no_followup`.

| | August 2026 | December 2026 |
|---|---|---|
| Undertakings discontinued | 18 of 53 | 12 of 53 |
| Five-year discontinuation (95% CI) | 42% (25–59%) | 24% (10–39%) |

Counting the six records as discontinued returns the earlier 42%. Slip rates of ongoing reference programmes are now all measured to mid-2026, and the conventional cohort is correctly described as 12 programmes, not 13. The median slip rates (0.73 and 0.21), p = 0.009 and the 2053 projection are unchanged. The August 2026 version remains available in the commit history (`955aad8`).

## Repository structure

```
data/
  programs.csv            # 53 hydrogen-aviation undertakings (Supplementary Data 1)
  reference_cohorts.csv   # conventional / eVTOL / nuclear reference cohorts (Supplementary Data 2)
analysis/
  make_figures.py         # fig1 and fig3; preliminary versions of fig2 and fig4 (overwritten below)
  ip1_ip3_analysis.py     # reference-class analysis, projection and sensitivity suite (fig4, fig5, fig6)
  ip5_classification.py   # classification cross-tabs, Fisher tests, Greenwood CI (fig2), model validation
  ncc_emissions_delta.py  # climate cost of delay
  add_classification.py   # classification labels (documented mapping)
docs/
  coding_manual.md        # coding manual (Supplementary Note 1)
figures/                  # generated figures (PNG, 300 dpi) + statistics (JSON)
```

## Reproducing the analysis

```bash
pip install -r requirements.txt
python analysis/make_figures.py
python analysis/ip1_ip3_analysis.py
python analysis/ip5_classification.py
python analysis/ncc_emissions_delta.py
```

All random processes are seeded; outputs are written to `figures/`. Run the scripts in this order, because later scripts overwrite preliminary figures.

The values reported in the paper are in `stats2.txt`, `stats3.txt` and `stats_ncc_emissions.txt`. The survival and projection values in `stats.txt` come from an earlier, simplified calculation with approximate event years and are not used in the paper.

## Data notes

- Every row carries a `key_source` field; the coding manual (`docs/coding_manual.md`) defines inclusion criteria, status categories, the slip-rate metric and the source hierarchy.
- Status is coded as of **July 2026** and was re-examined in **December 2026**.
- Multi-label classification fields use `|` separators; programmes spanning classes are counted once per label in cross-tabulations.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — reuse freely with attribution. Please cite the paper above.
