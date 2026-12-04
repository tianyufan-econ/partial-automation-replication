"""The worked examples of Tables A3-A5: software developers, economists and welders.

    python3 worked_examples.py <release dir> <onet_core_periph csv> <out csv>

For each task of the three O*NET occupations, from the release's task_measurement.csv and the task weights in measure/tasks/coreness_tasks.csv: the
O*NET task weight (time x value, as the builder uses it) and its share of the occupation's total, the coreness rank and
score, the technology coding (Tier 1 classes and Tier 2 families), the non-AI and AI flags, and each task's
contribution to core and peripheral exposure,
    C_j = 2 sum_t s_t d_t c_t,    P_j = 2 sum_t s_t d_t (1 - c_t),     s_t = w_t / sum_t w_t.
The contributions sum to the O*NET-level exposure of fig_core_periph_onet.py's onet_measures(), which the script checks.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REL, ON, OUT = sys.argv[1:]
OCCS = {"15-1252.00": "Software developers", "19-3011.00": "Economists",
        "51-4121.00": "Welders, cutters, solderers, and brazers"}
K = ["onet_soc_code", "task_number"]
t = pd.read_csv(f"{REL}/data/task_measurement.csv", dtype={"onet_soc_code": str, "task_number": str}, low_memory=False,
                usecols=K + ["task_description", "coreness_rank", "n_tasks", "coreness", "tier1_classes", "tier2_families",
                             "has_rob", "has_equip", "has_soft", "has_ai", "has_any_automation"])
w = pd.read_csv(Path(REL).parents[2] / "measure" / "tasks" / "coreness_tasks.csv", dtype={"onet_soc_code": str, "task_number": str},
                usecols=K + ["task_time", "task_value"])
t = t[t.onet_soc_code.isin(OCCS)].merge(w, on=K, how="left", validate="1:1")
assert t.task_time.notna().all()
t["weight"] = t.task_time * t.task_value
t["share"] = t.weight / t.groupby("onet_soc_code").weight.transform("sum")
for f, s in [("has_any_automation", ""), ("has_ai", "_ai")]:
    t[f"to_core{s}"] = 2 * t.share * t[f] * t.coreness
    t[f"to_peri{s}"] = 2 * t.share * t[f] * (1 - t.coreness)
on = pd.read_csv(ON, dtype={"onet_soc_code": str}).set_index("onet_soc_code")
for c in OCCS:
    x = t[t.onet_soc_code == c]
    for f, s in [("has_any_automation", ""), ("has_ai", "_ai")]:
        assert abs(x[f"to_core{s}"].sum() - on.loc[c, f"{f}_C"]) < 1e-9, (c, f)
        assert abs(x[f"to_peri{s}"].sum() - on.loc[c, f"{f}_P"]) < 1e-9, (c, f)
t["occupation"] = t.onet_soc_code.map(OCCS)
t = t.sort_values(["onet_soc_code", "coreness_rank"])
t.to_csv(OUT, index=False)
for c, n in OCCS.items():
    x = t[t.onet_soc_code == c]
    print(f"{n}: {len(x)} tasks; non-AI C {x.to_core.sum():.3f} P {x.to_peri.sum():.3f}; AI C {x.to_core_ai.sum():.3f} P {x.to_peri_ai.sum():.3f}")
