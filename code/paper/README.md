# code/paper: the remaining tables and figures

Step `paper` of `run_all.sh`: `run_paper.sh` runs the scripts below in order, after the exposure, regressions
and measurement steps. Each writes the file the manuscript reads, under the same name, to `output/tables/` or
`output/figures/`. The tables are bodies only (captions and notes are in the manuscript); most column heads are in the manuscript
too, while A6, A11 and the panels of Tables 2 and 3 carry their own.

| Script | Exhibits | Reads |
|---|---|---|
| `summary_stats.py` | A11 | `data/panel/occ_level.csv` |
| `tab_app_table2.py` | A12, A15 | `output/results/finer16_main.csv`, `avg_exposure_main.csv` |
| `tab_app_alt.py` | A13, A14 | `output/results/alt_outcomes_main.csv` |
| `tab_app_fullauto.py` | A10 | `output/results/full_automation_occupations.csv`, `data/panel/occ_level.csv` |
| `tab_app_models.py` | A8, A9 | `output/results/measurement/agreement_all_pairs.csv`, `output/results/models_by_measure.csv` |
| `tab_app_examples.py` | A3, A4, A5 | `output/results/measurement/worked_examples.csv`, `measure/task_measures.csv`, `measure/onet_tasks.csv` |
| `fig_wage_profiles.py` | Figures 13, 14 | `output/results/quantile_coefficients_main.csv` |
| `text_numbers.py` | numbers in the text that no table shows | `data/`, `output/results/` → `output/results/text_numbers.csv` |
| `tab_app_val_onet.py` | A6 | `output/results/measurement/tab_val_onet_ratings.tex` |

`run_paper.sh` also copies Figure 7 (`measure/examples/fig_coreness_reasoning_edited.tex`, a typeset illustration of
the baseline model's answer for software developers) to `output/figures/`. `tab_app_table2.py` first checks that it
reproduces Table 2's panel files, and `tab_app_examples.py` recomputes every number from the task files.
