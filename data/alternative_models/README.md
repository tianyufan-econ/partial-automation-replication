# data/alternative_models: the three alternative models

The paper's measure is Claude Fable 5.2, in `measure/`. Claude Opus 5.5, GPT-6.2 Sol and GPT-6 Astra answered the
same coreness and technology prompts (`measure/prompts/`), one answer per occupation and prompt. Their measures are
here, in the same format as the baseline's:

- `task_measures.csv`: coreness and technology flags, one row per model (`model`: opus, sol, astra) and task, with the
  columns of `measure/task_measures.csv`.
- `opus/`, `sol/`, `astra/`: each model's occupation exposure, the files `measure/` holds for the baseline, written by
  the exposure step (`code/exposure/occupation_exposure.py`).

They enter two appendix tables: the agreement between the models (Table B8, `code/measurement/agreement_all.py`) and
Table 2 under each model's measure (Table B14, through `data/exposure/occ_exposure_models.dta`). Naming one of them in
`code/baseline_model.txt` switches the measurement exhibits (task measures, occupation exposure, and the figures
and tables built on them) to that model. The regression tables read the occupation panels in `data/panel/`, which
carry Claude Fable 5.2's exposure, and the full-automation coding of Table 3 is Claude Fable 5.2's only.
