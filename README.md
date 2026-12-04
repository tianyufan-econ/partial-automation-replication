# A Theory of Partial Automation: replication package

Tianyu Fan (Princeton University) and Pascual Restrepo (Yale University).
**A Theory of Partial Automation: Will Jobs be Commoditized or Winner-Take-All?**

This package reproduces the tables, figures and numbers of the paper's empirical sections (Sections 2 and 3) and its
empirical appendix (Appendix A). Website: https://partialautomation.org.

```
bash run_all.sh
```

writes the paper's tables to `output/tables/`, its figures to `output/figures/`, and every underlying estimate to
`output/results/`, in about two minutes.

## What the package does

- **The measures.** For each of the 923 occupations in O\*NET 30.2, a language model ranks the occupation's tasks
  (18,796 in all) from most core to most peripheral, and records which technologies can perform each task. The
  baseline model is Claude Fable 5.2; Claude Opus 5.5, GPT-6.2 Sol and GPT-6 Astra answered the same prompts. The
  four models' final measures are in one task-level file, `measure/task_measures.csv`, beside the O\*NET task list
  `measure/onet_tasks.csv`; running the models again is not part of the package.
- **Exposure.** Task weights from the O\*NET task ratings and May 2025 OEWS wage bills aggregate the task measures to
  core, peripheral and average exposure of O\*NET occupations and of the 306 Census occupations of the paper.
- **Estimates.** Long differences from the 1980 Census to the pooled 2017–19 ACS, across the 306 occupations and
  across occupation-by-demographic cells, related to core and peripheral exposure to past automation.

The package starts from the built occupation panels (`data/panel/`). They are aggregates of IPUMS USA microdata, which
are not redistributed; `docs/DATA_CONSTRUCTION.md` describes how they were built.

## Requirements and installation

- **Python** 3.10 or later. From the package root:

  ```
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install -r requirements.txt
  ```

- **TeX** (for example TeX Live or MacTeX) with the `newpxtext` and `newpxmath` packages: the figures set their text
  with LaTeX in the paper's typeface. Figures 7 and 8 are TeX fragments (`.tex`) that the paper typesets.
- **Stata** 16 or later with `reghdfe`, `ftools` and `require`, only for the optional Stata check of the regressions
  (every exhibit is produced in Python):

  ```
  ssc install ftools
  ssc install require
  ssc install reghdfe
  ```

Tested with Python 3.14 (package versions in `requirements.txt`), Stata 19.5 (StataNow MP), `reghdfe` 6.13.1,
`ftools` 2.50.0 and `require` 1.3.1. `PYTHON` and `STATA` select the interpreters (defaults `python3` and
`stata-mp`), for example `STATA=stata-se bash run_all.sh stata`.

## Steps

`bash run_all.sh` runs four steps in order; `bash run_all.sh <step> ...` runs only the steps named, which need the
earlier steps' outputs.

| Step | Script | What it does |
|---|---|---|
| `exposure` | `code/exposure/occupation_exposure.py`, `full_automation_screen.py` | Occupation exposure under each model's measure (`measure/models/<model>/data/`, `data/exposure/`, the OEWS weights in `data/crosswalks/`); the full-automation list (`output/results/full_automation_*.csv`) |
| `regressions` | `code/regressions/regressions.py` | The regressions: Tables 2 and 3 (`output/tables/`), the estimates behind Figures 13–14 and Tables A9 and A12–A15 (`output/results/`) |
| `measurement` | `code/measurement/run_measurement.sh` | Figures 8–12 and 15–18, Tables 1, 4 and A7, and the measurement statistics (`output/results/measurement/`) |
| `paper` | `code/paper/run_paper.sh` | The remaining tables and figures, and the numbers in the text that no table shows (`output/results/text_numbers.csv`) |

**The Stata check.** `bash run_all.sh stata`, after the `regressions` step, runs the same regressions in Stata
(`code/stata/`: `reg` with robust standard errors across occupations, `reghdfe` with group fixed effects and
occupation clusters across cells) in a scratch folder, writes Stata's results to `output/results/stata_check/`, and
stops unless every coefficient, standard error and p-value agrees with the Python results within 1e-9 and the panels
of Tables 2 and 3 are identical (`output/results/stata_check/comparison.txt`).

Each folder under `code/` has a README listing its scripts. `MANIFEST.sha256` lists the SHA-256 of every input file
(`code/`, `data/`, `measure/`); check them before a run with `shasum -a 256 -c MANIFEST.sha256`. A run rewrites the
generated exposure files in `measure/models/` and `data/exposure/` and everything in `output/`.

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
| A1, A2 | (text of the paper) | the prompts in `measure/prompts/` |
| A3–A5 | `tables/tab_app_example_*.tex` | `code/measurement/worked_examples.py`, `code/paper/tab_app_examples.py` |
| A6 | `tables/tab_app_val_onet_ratings.tex` | `code/measurement/val_onet_table.py`, `code/paper/tab_app_val_onet.py` |
| A7 | `tables/tab_app_val_existing.tex` | `code/measurement/tab_val_existing.py`, `tab_app_val_existing.py` |
| A8, A9 | `tables/tab_app_model_agreement.tex`, `tab_app_model_results.tex` | `code/measurement/agreement_all.py`, `code/regressions/regressions.py`, `code/paper/tab_app_models.py` |
| A10 | `tables/tab_app_fullauto.tex` | `code/paper/tab_app_fullauto.py` |
| A11 | `tables/tab_app_summary_stats.tex` | `code/paper/summary_stats.py` |
| A12, A15 | `tables/tab_app_finer16.tex`, `tab_app_avgexp.tex` | `code/regressions/regressions.py`, `code/paper/tab_app_table2.py` |
| A13, A14 | `tables/tab_app_alt_outcomes.tex`, `tab_app_composition.tex` | `code/regressions/regressions.py`, `code/paper/tab_app_alt.py` |

The paper's Table A6 also reports the correlation of coreness with Autor and Thompson's task-level expertise measure,
which was shared with the authors privately; that row is not reproduced here.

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
  crosswalks/                      O*NET-to-Census occupation crosswalk, OEWS wage-bill weights, O*NET-to-SOC codes
  layout/                          positions of the occupations on the occupation map
  raw/                             third-party files: O*NET, OEWS, comparison measures, a Census crosswalk (README.md)
measure/                         the language-model measures
  prompts/                         the coreness, technology and full-automation prompts, and the output schema
  onet_tasks.csv                   the 18,796 O*NET tasks: text and task weights
  task_measures.csv                each model's coreness and technology flags, one row per model and task
  full_automation.csv              the full-automation coding: one row per candidate, the decision of each pass
  models/<model>/                  each model's occupation exposure, written by the exposure step (fable is the baseline)
  codebook/                        the technology families' dates
  examples/                        the model's answer for software developers, and Figure 7
output/                          the paper's exhibits and estimates, rewritten by run_all.sh
  tables/, figures/                the paper's tables and figures
  results/                         every estimate (CSV) and log; stata_check/, the Stata check
docs/                            how the data are built
```

## Data

**Constructed for the paper.** The measures in `measure/` (the models' final task-level measures), the occupation
exposure files, the full-automation coding, and the panels in `data/panel/`. `docs/DATA_CONSTRUCTION.md` describes each.

**Third-party data**, all publicly available (sources, original files and terms in `data/raw/README.md`):

| Source | Use | Files |
|---|---|---|
| IPUMS USA, version 16.0 (1980 Census 5% sample; ACS 2017–2019) | Outcomes, controls and weights of the panels | Not included; the panels in `data/panel/` are aggregates of it |
| O\*NET 30.2 Database (USDOL/ETA) | Tasks, task ratings, task types | `data/raw/onet/`, task text in `measure/` |
| BLS Occupational Employment and Wage Statistics, May 2025 | Wage-bill weights; occupational wages (Figures 12, 18) | `data/raw/oews/` |
| Acemoglu and Restrepo (2022); Autor, Dorn and Hanson (2013) | Controls: sectoral demand shifter, Chinese import competition, high-skill-service share | Columns of the panels |
| Felten, Raj and Seamans (2021), *Strategic Management Journal* | AI occupational exposure (Table A7) | `data/raw/external/aioe_appendix.xlsx` |
| Webb (2020) | Software, robot and AI exposure (Table A7) | `data/raw/external/exposure_by_occ1990dd_lswt2010.dta` |
| Eloundou, Manning, Mishkin and Rock (2024) | Task-level AI exposure labels (Table A7) | `data/raw/external/full_labelset.tsv` |
| Brynjolfsson, Mitchell and Rock (2018) | Suitability for machine learning (Table A7) | `data/raw/external/brynjolfsson_sml_2018/` |
| Autor and Dorn (2013); Autor, Chin, Salomons and Seegmiller (2024) | Routine task intensity, automation patents (Table A7) | `data/raw/external/external_measures_occ1990dd_18.csv` |
| Autor, Chin, Salomons and Seegmiller (2024) | Census 1990 occupation codes to the 306 occupations | `data/raw/crosswalks/` |

## Licence and citation

Code: MIT. The authors' data (everything in `measure/`, `data/` outside `data/raw/`, and `output/`): CC BY 4.0. See
`LICENSE.md`. Please cite the paper (`CITATION.cff`).

- This package includes information from the O\*NET 30.2 Database by the U.S. Department of Labor, Employment and
  Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O\*NET® is a trademark of USDOL/ETA. The
  authors have modified all or some of this information. USDOL/ETA has not approved, endorsed, or tested these
  modifications.
- Occupational Employment and Wage Statistics: U.S. Bureau of Labor Statistics, May 2025 national estimates,
  https://www.bls.gov/oes/.
- `data/raw/external/full_labelset.tsv` and `data/raw/external/brynjolfsson_sml_2018/autoScores.csv` come from
  https://github.com/openai/GPTs-are-GPTs under the MIT License, Copyright (c) 2024 OpenAI; the full notice is in
  `data/raw/external/LICENSE-GPTs-are-GPTs.txt`.
- The other third-party files belong to the papers listed above; `data/raw/README.md` gives each file's source and
  terms. Please cite them when you use them.
- IPUMS USA: Steven Ruggles, Sarah Flood, Matthew Sobek, Daniel Backman, Grace Cooper, Julia A. Rivera Drew, Stephanie
  Richards, Renae Rodgers, Jonathan Schroeder, and Kari C.W. Williams. IPUMS USA: Version 16.0 [dataset]. Minneapolis,
  MN: IPUMS, 2025. https://doi.org/10.18128/D010.V16.0

## Contact

Tianyu Fan (tianyu.fan@princeton.edu) and Pascual Restrepo (pascual.restrepo@yale.edu).
