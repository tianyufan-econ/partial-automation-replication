# Exhibits, steps and folders

## Steps

`bash run_all.sh` runs four steps in order; `bash run_all.sh <step> ...` runs only the steps named, which need the
earlier steps' outputs. Each folder under `code/` has a README listing its scripts.

| Step | Script | What it does |
|---|---|---|
| `exposure` | `code/exposure/occupation_exposure.py`, `full_automation_screen.py` | Occupation exposure under each model's measure (`measure/`, `data/alternative_models/<model>/`, `data/exposure/`, the OEWS weights in `data/crosswalks/`); the full-automation list (`output/results/full_automation_*.csv`) |
| `regressions` | `code/regressions/regressions.py` | The regressions: Tables 2 and 3 (`output/tables/`), the estimates behind Figures 13–14 and Tables B12–B16 (`output/results/`) |
| `measurement` | `code/measurement/run_measurement.sh` | Figures 8–12 and 15–18, Tables 1, 4 and B4, and the measurement statistics (`output/results/measurement/`) |
| `paper` | `code/paper/run_paper.sh` | The remaining tables and figures, and the numbers in the text that no table shows (`output/results/text_numbers.csv`) |

`bash run_all.sh stata` reruns the regressions in Stata and checks that they agree (`code/stata/README.md`).

## Where each exhibit comes from

| Exhibit | File in `output/` | Script |
|---|---|---|
| Figure 7 | `figures/fig_coreness_reasoning_edited.tex` | typeset illustration (`measure/examples/`), copied by `code/paper/run_paper.sh` |
| Figure 8 | `figures/fig_coreness_examples.tex` | `code/measurement/fig_coreness_examples.py` |
| Figures 9, 10, 15, 16 | `figures/fig_occupation_map*.pdf` | `code/measurement/fig_occupation_map.py` |
| Figures 11, 17 | `figures/fig_core_periph_onet_*.pdf` | `code/measurement/fig_core_periph_onet.py` |
| Figures 12, 18 | `figures/fig_wage_exposure_*.pdf` | `code/measurement/fig_exposure_by_wage.py` |
| Figures 13, 14 | `figures/fig_wage_profiles_*.pdf` | `code/regressions/regressions.py`, `code/paper/fig_wage_profiles.py` |
| Tables 1, 4 | `tables/tab_technologies_past.tex`, `tab_technologies_ai.tex` | `code/measurement/tab_technologies.py` |
| Table 2 | `tables/out_panel1–5.tex` | `code/regressions/regressions.py` |
| Table 3 | `tables/out_fr_panel1–5.tex` | `code/regressions/regressions.py` |
| B1, B3, B10 | (text of the paper) | the prompts in `measure/prompts/` |
| B2 | `tables/tab_app_val_onet_ratings.tex` | `code/measurement/val_onet_table.py`, `code/paper/tab_app_val_onet.py` |
| B4 | `tables/tab_app_val_existing.tex` | `code/measurement/tab_val_existing.py`, `tab_app_val_existing.py` |
| B5–B7 | `tables/tab_app_example_*.tex` | `code/measurement/worked_examples.py`, `code/paper/tab_app_examples.py` |
| B8, B14 | `tables/tab_app_model_agreement.tex`, `tab_app_model_results.tex` | `code/measurement/agreement_all.py`, `code/regressions/regressions.py`, `code/paper/tab_app_models.py` |
| B9 | `tables/tab_app_summary_stats.tex` | `code/paper/summary_stats.py` |
| B11 | `tables/tab_app_fullauto.tex` | `code/paper/tab_app_fullauto.py` |
| B12, B16 | `tables/tab_app_finer16.tex`, `tab_app_avgexp.tex` | `code/regressions/regressions.py`, `code/paper/tab_app_table2.py` |
| B13, B15 | `tables/tab_app_alt_outcomes.tex`, `tab_app_composition.tex` | `code/regressions/regressions.py`, `code/paper/tab_app_alt.py` |

Figures 7 and 8 are TeX fragments (`.tex`) that the paper typesets. The paper's Table B2 also reports the correlation
of coreness with Autor and Thompson's task-level expertise measure, which was shared with the authors privately; that
row is not reproduced here.

Numbers in the text come from `output/results/`, from the logs in `output/results/measurement/logs/`, and, for the
few that no table shows, from `output/results/text_numbers.csv`.

## Folder map

```
run_all.sh, requirements.txt     every step; the Python packages
code/                            the scripts, one folder per step
  exposure/                        occupation exposure and the full-automation list
  regressions/                     the regressions
  stata/                           the Stata check of the regressions (check.sh)
  measurement/                     measurement figures, tables and statistics
  paper/                           the remaining tables and figures
data/                            the data the estimates use
  panel/                           occupation panel and demographic-cell panels, 1980 to 2017-19
  exposure/                        exposure to past automation under each combination of the models' measures (.dta)
  alternative_models/              Claude Opus 5.5, GPT-6.2 Sol and GPT-6 Astra (README.md)
    task_measures.csv                their coreness and technology flags, one row per model and task
    opus/, sol/, astra/              each model's occupation exposure, written by the exposure step
  crosswalks/                      O*NET-to-Census occupation crosswalk, OEWS wage-bill weights, O*NET-to-SOC codes
  layout/                          positions of the occupations on the occupation map
  raw/                             third-party files: O*NET, OEWS, comparison measures, a Census crosswalk (README.md)
measure/                         the paper's measure, Claude Fable 5.2, and the prompts
  prompts/                         the coreness, technology and full-automation prompts, and the output schema
  onet_tasks.csv                   the 18,796 O*NET tasks: text and task weights
  task_measures.csv                coreness and technology flags, one row per task
  occupation_exposure_*_oews.csv   occupation exposure (past automation, AI, prospective AI), written by the exposure step
  occupation_exposure_ntasks.csv   the same with O*NET occupations weighted by task count, not wage bill (a check)
  descriptive_occupations_c.csv    the three exposure measures in one long table (Table B4)
  full_automation.csv              the full-automation coding: one row per candidate, the decision of each pass
  codebook/                        the technology families' dates
  examples/                        the model's answer for software developers, and Figure 7
output/                          the paper's exhibits and estimates, rewritten by run_all.sh
  tables/, figures/                the paper's tables and figures
  results/                         every estimate (CSV) and log; stata_check/, the Stata check
docs/                            how the data are built (DATA_CONSTRUCTION.md); this guide
```
