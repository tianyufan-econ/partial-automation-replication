"""The baseline measure and the alternative models, in one place.

    import baseline                      (after sys.path.insert(0, <package>/code))
    python3 code/baseline.py [what]      what: model (default), release, dir, label, alternatives, models

The baseline is set in code/baseline_model.txt (one word: opus, fable, sol or astra). Everything else here
follows from it:

  BASELINE       the baseline's model key, e.g. "fable"
  RELEASE_ID     its measurement folder name, the model key
  LABEL          its name in the paper, e.g. "Claude Fable 5.2"
  ALTERNATIVES   the other models: ORDER (Claude Opus 5.5, Claude Fable 5.2, GPT-6.2 Sol, GPT-6 Astra) without the
                 baseline, so Claude Opus 5.5, GPT-6.2 Sol, GPT-6 Astra under the Claude Fable 5.2 baseline
  MODELS         the baseline, then the alternatives (the rows and columns of the model tables)
  release_dir(m) where model m's occupation exposure files are: measure/ for Claude Fable 5.2, the paper's measure,
                 and data/alternative_models/<m>/ for the other three
  task_file(m)   model m's task measures: measure/task_measures.csv for Claude Fable 5.2, and
                 data/alternative_models/task_measures.csv (one row per model and task) for the other three
  key(m)         the measure label used in the results files, the model key
  tasks(m, cols) the model's task measures on the O*NET task list, one row per task (18,796)

The files stay where they are when code/baseline_model.txt names another model: the switch changes which measure the
exhibits use, not the layout.
"""
from __future__ import annotations

import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
PKG = CODE.parent
LABELS = {"opus": "Claude Opus 5.5", "fable": "Claude Fable 5.2", "sol": "GPT-6.2 Sol", "astra": "GPT-6 Astra"}
SHORT = {"opus": "Opus", "fable": "Fable", "sol": "Sol", "astra": "Astra"}
ORDER = list(LABELS)   # the paper's order of the models after the baseline
PAPER_MODEL = "fable"                                  # the paper's measure, whose files are in measure/
TASK_LIST = PKG / "measure" / "onet_tasks.csv"         # the O*NET tasks and their weights, the same under every model
ALTERNATIVE_DIR = PKG / "data" / "alternative_models"   # the other three models' task measures and exposure files


def _read() -> str:
    words = [ln.strip() for ln in (CODE / "baseline_model.txt").read_text().splitlines()
             if ln.strip() and not ln.lstrip().startswith("#")]
    assert len(words) == 1 and words[0] in LABELS, f"code/baseline_model.txt must name one of {list(LABELS)}: {words}"
    return words[0]


BASELINE = _read()
ALTERNATIVES = [m for m in ORDER if m != BASELINE]
MODELS = [BASELINE] + ALTERNATIVES
LABEL = LABELS[BASELINE]


def release_id(m: str = BASELINE) -> str:
    return m


def release_dir(m: str = BASELINE) -> Path:
    return PKG / "measure" if m == PAPER_MODEL else ALTERNATIVE_DIR / release_id(m)


def task_file(m: str = BASELINE) -> Path:
    return PKG / "measure" / "task_measures.csv" if m == PAPER_MODEL else ALTERNATIVE_DIR / "task_measures.csv"


def key(m: str = BASELINE) -> str:
    return m


def tasks(m: str = BASELINE, cols: list[str] | None = None):
    """Model m's task measures joined to the O*NET task list: one row per task. cols selects columns (file order)."""
    import pandas as pd
    dt = {"onet_soc_code": str, "task_number": str}
    t = pd.read_csv(TASK_LIST, dtype=dt)
    q = pd.read_csv(task_file(m), dtype=dt)
    if m != PAPER_MODEL:
        q = q[q.model == m].drop(columns="model")
    d = t.merge(q, on=["onet_soc_code", "task_number"], how="inner", validate="1:1")
    assert len(t) == len(q) == len(d) == 18796, m
    return d if cols is None else d[[c for c in d.columns if c in cols]]


RELEASE_ID = release_id()
RELEASE = release_dir()

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "model"
    print({"model": BASELINE, "release": RELEASE_ID, "dir": str(RELEASE), "label": LABEL, "alternatives": " ".join(ALTERNATIVES),
           "models": " ".join(MODELS)}[what])
