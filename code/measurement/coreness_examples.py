"""The eight coreness examples (Figure 8): the two most core and the two least core tasks of eight occupations.

    python3 coreness_examples.py <package root> <out csv>

On the baseline measure (code/baseline.py: Claude Fable 5.2); fig_coreness_examples.py typesets Figure 8 from the
result.
"""
import sys
from pathlib import Path

import pandas as pd

E, OUT = sys.argv[1:]
sys.path.insert(0, str(Path(E) / "code"))
import baseline  # noqa: E402
LAB = baseline.key()
TM = {LAB: f"{baseline.release_dir()}/data/task_measurement.csv"}

# 2. the eight coreness examples (Figure 8)
cols = ["onet_soc_code", "job_title", "task_number", "task_description", "coreness_rank", "n_tasks"]
names = {"19-3011.00": "Economists", "23-1011.00": "Lawyers", "13-2011.00": "Accountants and auditors",
         "27-3043.00": "Writers and authors", "25-2031.00": "Secondary school teachers", "47-2111.00": "Electricians",
         "53-3032.00": "Truck drivers", "41-2011.00": "Cashiers"}
rows = []
tm = {lab: pd.read_csv(p, dtype={"onet_soc_code": str}, low_memory=False, usecols=cols) for lab, p in TM.items()}
for c, nm in names.items():
    for lab in (LAB,):
        x = tm[lab][tm[lab].onet_soc_code == c].sort_values("coreness_rank")
        n = len(x)
        for pos in [0, 1, n - 2, n - 1]:
            r = x.iloc[pos]
            rows.append(dict(occupation=nm, onet_soc_code=c, n_tasks=n, measure=lab, rank=int(r.coreness_rank),
                             task_number=r.task_number, task_description=r.task_description))
pd.DataFrame(rows).to_csv(OUT, index=False)
print(f"{len(rows)} rows written to {OUT}")
