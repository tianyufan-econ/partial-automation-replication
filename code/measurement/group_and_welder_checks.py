"""Checks behind the measurement text: exposure by SOC major group, and welders' robot tasks (baseline measure,
code/baseline.py).

    python3 group_and_welder_checks.py <package root> <out dir>
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
E, OUT = sys.argv[1:]
sys.path.insert(0, str(Path(E) / "code"))
import baseline  # noqa: E402
G = {"11": "Management", "13": "Business and financial", "15": "Computer and mathematical", "17": "Architecture and engineering",
     "19": "Science", "21": "Community and social service", "23": "Legal", "25": "Education", "27": "Arts and media",
     "29": "Healthcare practitioners", "31": "Healthcare support", "33": "Protective service", "35": "Food service",
     "37": "Cleaning and grounds", "39": "Personal care", "41": "Sales", "43": "Office and administrative", "45": "Farming",
     "47": "Construction", "49": "Installation and repair", "51": "Production", "53": "Transportation"}
oews = pd.read_csv(f"{E}/data/crosswalks/onet_oews_weights.csv", dtype={"onet_soc_code": str})
groups, welders = [], []
for lab, p in [(baseline.key(), f"{baseline.release_dir()}/data/task_measurement.csv")]:
    t = pd.read_csv(p, dtype={"onet_soc_code": str}, low_memory=False,
                    usecols=["onet_soc_code", "coreness", "has_rob", "has_equip", "has_soft"])
    t["rob_equip"] = t[["has_rob", "has_equip"]].max(axis=1)
    for f in ("rob_equip", "has_soft"):
        t[f + "_tilt"] = 2 * t[f] * t.coreness - 2 * t[f] * (1 - t.coreness)
    o = t.groupby("onet_soc_code")[["rob_equip", "has_soft", "rob_equip_tilt", "has_soft_tilt"]].mean().reset_index()
    o = o.merge(oews, on="onet_soc_code", how="left")
    o["group"], o["w"] = o.onet_soc_code.str[:2].map(G), o.oews_weight.fillna(0)
    for g, d in o.groupby("group"):
        groups.append(dict(measure=lab, group=g, **{c: np.average(d[c], weights=d.w) for c in
                                                   ["rob_equip", "has_soft", "rob_equip_tilt", "has_soft_tilt"]}))
    for c in ("51-4121.00", "51-4122.00"):
        x = t[t.onet_soc_code == c]
        welders.append(dict(measure=lab, onet_soc_code=c, tasks=len(x), robot=int(x.has_rob.sum()),
                            equipment=int(x.has_equip.sum()), software=int(x.has_soft.sum())))
pd.DataFrame(groups).to_csv(f"{OUT}/exposure_by_major_group.csv", index=False)
pd.DataFrame(welders).to_csv(f"{OUT}/welders_tasks_by_class.csv", index=False)
print("written")
