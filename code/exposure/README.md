# code/exposure: occupation exposure and the full-automation list

Step `exposure` of `run_all.sh`.

- `occupation_exposure.py` writes the OEWS wage-bill weights (`data/crosswalks/onet_oews_weights.csv`), each model's
  occupation exposure files (`occupation_exposure_*.csv` and the long table `descriptive_occupations_c.csv` that
  Table B4 reads, in `measure/` for Claude Fable 5.2 and in `data/alternative_models/<model>/` for the others), and
  exposure to past automation under each combination of the models' coreness and technology measures
  (`data/exposure/occ_exposure_models.dta`, Table B14). It stops if the task-count-weighted file, which does not depend
  on the OEWS weights, differs from the one in the folder.
- `full_automation_screen.py` finds the candidates for full automation under Claude Fable 5.2's measure, whatever the
  baseline (137 occupations
  whose average exposure to past automation exceeds 0.4), checks them against the coding in
  `measure/full_automation.csv`, and writes `output/results/full_automation_screen.csv` (both passes, every
  candidate) and `output/results/full_automation_occupations.csv` (the list Table 3 and Table B11 use: the 20
  occupations coded DIRECT DISPLACEMENT in both passes, 5.7 percent of 1980 wage earners).
