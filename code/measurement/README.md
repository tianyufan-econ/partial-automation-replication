# code/measurement: measurement figures, tables and statistics

Step `measurement` of `run_all.sh` (`bash code/measurement/run_measurement.sh`, about 2 minutes). Everything runs on
the baseline measure, Claude Fable 5.2 (`measure/`; set in `code/baseline_model.txt` and read through
`code/baseline.py`); the agreement statistics also read the other three models in `data/alternative_models/`. The paper's
figures go to `output/figures/` and its tables to `output/tables/`; intermediate tables, statistics and the console
output of each script (`logs/`) go to `output/results/measurement/`.

| Script | Writes |
|---|---|
| `fig_occupation_map.py` | Figures 9, 10, 15 and 16; `fig_occupation_map_unrated.csv` (where the 29 occupations without O\*NET descriptor ratings sit on the map) |
| `fig_core_periph_onet.py` | Figures 11 and 17 |
| `fig_exposure_by_wage.py` | Figures 12 and 18 |
| `tab_codebook_families.py` | `tab_codebook_families.tex`: the technology families, their dates and task counts |
| `tab_val_existing.py` | `tab_val_existing.tex`, `existing_measures_correlations.csv`: our exposure against existing measures |
| `run_val_onet.py`, `val_onet_table.py` | `onet_ratings.csv`, `onet_ratings_table.csv`, `tab_val_onet_ratings.tex`: coreness against O\*NET's task ratings (Table B2) |
| `onet_core_periph.py` | `onet_core_periph.csv`: core and peripheral exposure of every O\*NET occupation |
| `agreement_all.py` | `agreement_all_pairs.csv`: agreement between the four models (Table B8) |
| `group_and_welder_checks.py`, `ai_checks.py` | statistics quoted in the text |
| `coreness_examples.py`, `fig_coreness_examples.py` | Figure 8 |
| `worked_examples.py` | `worked_examples.csv` (Tables B5–B7) |
| `tab_technologies.py` | Tables 1 and 4, from `tab_codebook_families.tex` and the row templates in `templates/` |
| `tab_app_val_existing.py` | Table B4 |

Helpers: `style.py` (paths, figure style, table writer), `exposure_builder.py` (task weights, OEWS weights and the
task-to-occupation aggregation), `onet_crosswalk.py` (the O\*NET-to-Census crosswalk), `tab_val_onet.py` (the
statistics behind Table B2).

Inputs: the baseline's task measures in `measure/task_measures.csv` (and the other three models' in
`data/alternative_models/task_measures.csv` for `agreement_all.py`) and the O\*NET task list `measure/onet_tasks.csv`;
the baseline's exposure files in `measure/`;
`measure/prompts/technology_prompt.md` (family labels and definitions) and `measure/codebook/` (family dates);
`data/raw/onet/`, `data/raw/oews/`, `data/raw/external/`, `data/raw/crosswalks/`; `data/crosswalks/`;
`data/layout/fig_occupation_map_layout.csv` (the positions of the occupations on the map).

The occupation map places occupations with a UMAP projection of their O\*NET ratings of work activities, skills,
abilities and knowledge, computed once and kept in `data/layout/`; the published figures use it. Rebuilding it needs
O\*NET's descriptor files (Work Activities, Skills, Abilities, Knowledge, Occupation Data), scikit-learn and
umap-learn, none of which the package includes. The figures embed their creation date, so rebuilt PDFs
differ in bytes from the ones here but render identically.
