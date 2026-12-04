# code/stata: the regressions

Step `stata` of `run_all.sh`: `00_run_all.do` runs everything below from the package root
(`stata -b do code/stata/00_run_all.do`), on the occupation panel from 1980 to the pooled 2017–19 ACS. Each do-file
writes its estimates to `output/results/` (`<name>_main.csv`, except `exposure_rebuilt.csv`,
`quantile_coefficients_main.csv`, `gap_p95_p5_main.csv` and `models_by_measure.csv`); the table do-files also write the
panels of Tables 2 and 3 to `output/tables/`.
Needs `reghdfe` and `ftools`.

| Do-file | Exhibits |
|---|---|
| `0_exposure.do` | Rebuilds occupation exposure from the baseline's task measures (`measure/task_measures.csv`, `measure/onet_tasks.csv`) and stops if it differs from the baseline's exposure files (`output/results/exposure_rebuilt.csv`) |
| `outcomes_table.do` | Table 2 (Panel A across occupations, robust standard errors; Panels B–E across cells, group fixed effects, clustered by occupation) |
| `outcomes_table_fr.do` | Table 3, and the same under three variants of the full-automation list (`output/results/outcomes_table_fr_checks_main.csv`) |
| `quantile.do` | The wage profiles of Figures 13 and 14 (`output/results/quantile_coefficients_main.csv`) |
| `gap_p95_p5.do` | The 95th-minus-5th-percentile gaps quoted with Figure 13 |
| `avg_exposure.do` | Table A15 |
| `finer16.do` | Table A12 |
| `alt_outcomes.do` | Tables A13 and A14 |
| `models_by_measure.do` | Table A9: column (4) of Table 2 under each model's measure (from `data/exposure/`) |
| `programs.do` | Helpers loaded by the others |

Columns (1)–(4) of Tables 2, 3, A12 and A15 are specifications C1–C4: no controls; the sectoral demand shifter; plus Chinese import
competition; plus the 1980 shares in manufacturing and high-skill services. Observations are weighted by 1980 wage
earners.
