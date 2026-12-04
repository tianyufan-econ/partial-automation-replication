"""Agreement between every pair of measures (Table A8).

    python3 agreement_all.py <package root> <out dir>

Measures: the four models' measures in measure/models/, the baseline first (code/baseline.py: Claude Fable 5.2,
then Claude Opus 5.5, GPT-6.2 Sol, GPT-6 Astra; each answered the same two prompts), so that every pair with the
baseline has it as measure a. The definitions:
  coreness       median and mean within-occupation Spearman correlation of the ranks (occupations with 2+ tasks);
  technology     share of tasks with the same flag, and the correlation of the flags, for robotics and equipment
                 (ROB or EQUIP), software, any non-AI, AI and prospective AI (current plus capability or tooling AI).
Writes agreement_all_pairs.csv.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

E, OUT = sys.argv[1:]
sys.path.insert(0, str(Path(E) / "code"))
import baseline  # noqa: E402

KEY = ["onet_soc_code", "task_number"]
REL = {baseline.key(m): str(baseline.release_dir(m)) for m in baseline.MODELS}   # the baseline first
COLS = KEY + ["coreness_rank", "coreness", "has_rob", "has_equip", "has_soft", "has_ai", "has_any_automation",
              "current_plus_capability_tooling_ai", "margin", "bottleneck_primary"]
T = {}
for lab, r in REL.items():
    t = pd.read_csv(f"{r}/data/task_measurement.csv", dtype={"onet_soc_code": str, "task_number": str},
                    low_memory=False, usecols=lambda c: c in COLS)
    t["rob_equip"] = t[["has_rob", "has_equip"]].max(axis=1)
    t["prospective_ai"] = t.current_plus_capability_tooling_ai
    cap = (t.margin.ne("ECHO") & t.bottleneck_primary.isin(["CAPABILITY", "TOOLING"])).astype(int)
    assert (np.maximum(t.has_ai, cap) == t.prospective_ai).all(), lab
    assert len(t) == 18796
    T[lab] = t


def within_spearman(a, b, ka, kb, min_tasks):
    m = a[KEY + [ka]].merge(b[KEY + [kb]], on=KEY, validate="1:1", suffixes=("_a", "_b"))
    ka2, kb2 = (ka + "_a", kb + "_b") if ka == kb else (ka, kb)
    rs = []
    for _, g in m.groupby("onet_soc_code"):
        if len(g) >= min_tasks and g[ka2].nunique() > 1 and g[kb2].nunique() > 1:
            rs.append(stats.spearmanr(g[ka2], g[kb2]).statistic)
    rs = np.array(rs)
    return len(rs), float(np.median(rs)), float(rs.mean())


rows = []
for a, b in itertools.combinations(REL, 2):
    k, med, mean = within_spearman(T[a], T[b], "coreness_rank", "coreness_rank", 2)
    rows.append(dict(a=a, b=b, measure="coreness_rank", median=med, mean=mean, n=k))
    m = T[a].merge(T[b], on=KEY, validate="1:1", suffixes=("_a", "_b"))
    for f in ["rob_equip", "has_soft", "has_any_automation", "has_ai", "prospective_ai"]:
        x, y = m[f + "_a"], m[f + "_b"]
        rows.append(dict(a=a, b=b, measure=f, share_alike=float(np.mean(x == y)), corr=float(np.corrcoef(x, y)[0, 1]),
                         share_a=float(x.mean()), share_b=float(y.mean())))
pd.DataFrame(rows).to_csv(f"{OUT}/agreement_all_pairs.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
