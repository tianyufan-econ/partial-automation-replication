# code/stata: the Stata check of the regressions

The paper's regressions run in Python (`code/regressions/regressions.py`). The do-files here estimate the same
regressions and are kept as an independent check. Step `stata` of `run_all.sh` (after the `regressions` step) runs
`check.sh`, which runs `00_run_all.do` in a scratch folder linked to the package's `code/`, `data/` and `measure/`,
on the occupation panel from 1980 to the pooled 2017–19 ACS. Stata's results files, its log
(`run_all_stata.log`) and its panels of Tables 2 and 3 go to `output/results/stata_check/` (the tables under
`tables/`); `code/regressions/compare_stata.py` then compares them with the Python results and writes
`comparison.txt`. Needs `reghdfe`, `ftools` and `require` (`ssc install ftools`, `ssc install require`,
`ssc install reghdfe`; tested with Stata 19.5, `reghdfe` 6.13.1, `ftools` 2.50.0 and `require` 1.3.1).

| Do-file | Exhibits |
|---|---|
| `0_exposure.do` | Rebuilds occupation exposure from the baseline's task measures (`measure/task_measures.csv`, `measure/onet_tasks.csv`) and stops if it differs from the baseline's exposure files (`exposure_rebuilt.csv`) |
| `outcomes_table.do` | Table 2 (Panel A across occupations, robust standard errors; Panels B–E across cells, group fixed effects, clustered by occupation) |
| `outcomes_table_fr.do` | Table 3, and the same under three variants of the full-automation list (`outcomes_table_fr_checks_main.csv`) |
| `quantile.do` | The wage profiles of Figures 13 and 14 (`quantile_coefficients_main.csv`) |
| `gap_p95_p5.do` | The 95th-minus-5th-percentile gaps quoted with Figure 13 |
| `avg_exposure.do` | Table B16 |
| `finer16.do` | Table B12 |
| `alt_outcomes.do` | Tables B13 and B15 |
| `models_by_measure.do` | Table B14: column (4) of Table 2 under each model's measure (from `data/exposure/`) |
| `programs.do` | Helpers loaded by the others |

Columns (1)–(4) of Tables 2, 3, B12 and B16 are specifications C1–C4: no controls; the sectoral demand shifter; plus Chinese import
competition; plus the 1980 shares in manufacturing and high-skill services. Observations are weighted by 1980 wage
earners.
