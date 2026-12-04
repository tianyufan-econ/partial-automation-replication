# code/regressions: the regressions

Step `regressions` of `run_all.sh`: `regressions.py` runs every regression of the paper on the panels in
`data/panel/` (1980 to the pooled 2017–19 ACS) and writes the estimates to `output/results/` and the panels of Tables 2
and 3 to `output/tables/`.

| Results file | Exhibit |
|---|---|
| `outcomes_table_main.csv` | Table 2 (`output/tables/out_panel1–5.tex`) |
| `outcomes_table_fr_main.csv` | Table 3 (`output/tables/out_fr_panel1–5.tex`) |
| `outcomes_table_fr_checks_main.csv` | Table 3 under three variants of the full-automation list: displaced in at least one pass, secretaries coded the other way, and without the occupations named in the prompt's examples |
| `quantile_coefficients_main.csv` | The wage profiles of Figures 13 and 14 |
| `gap_p95_p5_main.csv` | The 95th-minus-5th-percentile gaps quoted with Figure 13 |
| `avg_exposure_main.csv` | Table B16 |
| `finer16_main.csv` | Table B12 |
| `alt_outcomes_main.csv` | Tables B13 (rows `A1`) and B15 (rows `A2`) |
| `models_by_measure.csv` | Table B14: column (4) of Table 2 under each model's measure (from `data/exposure/`) |

Two estimators. Across occupations: least squares weighted by 1980 wage earners, robust (HC1) standard errors. Across
occupation-by-demographic cells: least squares weighted by each cell's 1980 wage earners, with group fixed effects
and standard errors clustered by occupation (small-sample factor (N−1)/(N−K) × G/(G−1), t p-values on G−1 degrees
of freedom). Columns (1)–(4) of Tables 2, 3, B12 and B16 are specifications C1–C4: no controls; the sectoral demand
shifter; plus Chinese import competition; plus the 1980 shares in manufacturing and high-skill services.

`compare_stata.py` compares these results with the Stata check (`code/stata/`, `bash run_all.sh stata`).
