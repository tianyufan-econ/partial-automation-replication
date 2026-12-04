"""Checks behind the AI section's text, on the baseline measure (code/baseline.py): task shares, example occupations
and their tasks, exposure by SOC major group.

    python3 ai_checks.py <package root> <measurement dir: output/results/measurement>
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
E, M = sys.argv[1:]
sys.path.insert(0, str(Path(E) / "code"))
import baseline  # noqa: E402
TM = {baseline.key(): f"{baseline.release_dir()}/data/task_measurement.csv"}
EX = {"Financial Managers": "AI", "Chief Executives": "AI", "Operating Engineers": "prospective",
      "Automotive Service Technicians": "AI", "Hosts and Hostesses": "AI"}
G = {"11": "Management", "13": "Business and financial", "15": "Computer and mathematical", "17": "Architecture and engineering",
     "19": "Science", "21": "Community and social service", "23": "Legal", "25": "Education", "27": "Arts and media",
     "29": "Healthcare practitioners", "31": "Healthcare support", "33": "Protective service", "35": "Food service",
     "37": "Cleaning and grounds", "39": "Personal care", "41": "Sales", "43": "Office and administrative", "45": "Farming",
     "47": "Construction", "49": "Installation and repair", "51": "Production", "53": "Transportation"}
shares, examples, tasks, groups = [], [], [], []
for lab, p in TM.items():
    t = pd.read_csv(p, dtype={"onet_soc_code": str}, low_memory=False,
                    usecols=["onet_soc_code", "job_title", "task_number", "task_description", "coreness_rank", "n_tasks",
                             "has_ai", "current_plus_capability_tooling_ai"])
    shares.append(dict(measure=lab, ai_share_of_tasks=t.has_ai.mean(),
                       prospective_share_of_tasks=t.current_plus_capability_tooling_ai.mean()))
    on = pd.read_csv(f"{M}/onet_core_periph.csv", dtype={"onet_soc_code": str}).set_index("onet_soc_code")
    for name, kind in EX.items():
        hit = on[on.title.str.startswith(name)]
        for code, r in hit.iterrows():
            f = "has_ai" if kind == "AI" else "current_plus_capability_tooling_ai"
            examples.append(dict(measure=lab, onet_soc_code=code, title=r.title, measure_kind=kind,
                                 core=r[f"{f}_C"], peripheral=r[f"{f}_P"]))
            x = t[t.onet_soc_code == code].sort_values("coreness_rank")
            for _, q in x.iterrows():
                tasks.append(dict(measure=lab, onet_soc_code=code, title=r.title, rank=q.coreness_rank, n_tasks=q.n_tasks,
                                  task_number=q.task_number, has_ai=q.has_ai,
                                  prospective=q.current_plus_capability_tooling_ai, task_description=q.task_description))
    on["group"] = on.index.str[:2].map(G)
    for g, d in on.groupby("group"):
        w = d.emp.fillna(0)
        if w.sum() == 0:
            continue
        row = dict(measure=lab, group=g)
        for f in ("has_ai", "current_plus_capability_tooling_ai", "has_soft"):
            c, pp = np.average(d[f"{f}_C"], weights=w), np.average(d[f"{f}_P"], weights=w)
            row[f"{f}_avg"], row[f"{f}_tilt"] = (c + pp) / 2, c - pp
        groups.append(row)
pd.DataFrame(shares).to_csv(f"{M}/ai_task_shares.csv", index=False)
pd.DataFrame(examples).to_csv(f"{M}/ai_example_occupations.csv", index=False)
pd.DataFrame(tasks).to_csv(f"{M}/ai_example_tasks.csv", index=False)
pd.DataFrame(groups).to_csv(f"{M}/ai_exposure_by_major_group.csv", index=False)
print(pd.DataFrame(shares).round(3).to_string(index=False))
print(pd.DataFrame(examples).round(2).to_string(index=False))
