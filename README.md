# The hydrogen aviation ambition and implementation gap — data & code

Data, analysis code and figures accompanying:

> Yıldız, M. & Öztürk, O. **The hydrogen aviation ambition and implementation gap.** Manuscript under submission (2026).

We assemble and classify 53 hydrogen-aviation programmes, projects and demonstrators announced since 1988 across three continents, track every publicly dated target against its outcome, benchmark schedule behaviour against reference classes (conventional airliners, eVTOL, first-of-a-kind nuclear), and project entry into service with a hindcast-validated receding-horizon Monte Carlo model.

## Headline results

- **0 of 39** dated targets met; **18 of 53** undertakings discontinued
- Five-year discontinuation ≈ **42%** (Kaplan–Meier, 95% CI 25–59%)
- Median schedule slip **0.73 yr/yr** vs 0.21 for conventional airliners (permutation p = 0.009); indistinguishable from first-of-a-kind nuclear
- **6 of 7** formal de-scope events removed or downgraded a liquid-hydrogen element
- Projected single-aisle entry into service: median **2053**; no specification recovers a date before 2047

## Repository structure

```
data/
  programs.csv            # 53 hydrogen-aviation undertakings (Supplementary Data 1)
  reference_cohorts.csv   # conventional / eVTOL / nuclear reference cohorts (Supplementary Data 2)
analysis/
  make_figures.py         # Figs 1, 4, 5 + headline statistics
  ip1_ip3_analysis.py     # reference-class analysis, Fig 3, sensitivity suite, ED Fig 1
  ip5_classification.py   # classification cross-tabs, Fisher tests, Greenwood CI (Fig 2), model validation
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
```

All random processes are seeded; outputs are written to `figures/`.

## Data notes

- Every row carries a `key_source` field; the coding manual (`docs/coding_manual.md`) defines inclusion criteria, status categories, the slip-rate metric and the source hierarchy.
- Status is coded as of **July 2026**.
- Multi-label classification fields use `|` separators; programmes spanning classes are counted once per label in cross-tabulations.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — reuse freely with attribution. Please cite the paper above.
