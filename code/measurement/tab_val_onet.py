"""Coreness against O*NET's task characteristics (Table A6).

tab_val_onet_ratings: how our coreness ranking relates to O*NET's task ratings
(importance, relevance, frequency), to O*NET's core/supplemental label, and to the two exposure
indicators. Correlations are Spearman for the ratings and point-biserial for the binary
indicators and for O*NET's core label (core = 1, supplemental = 0); "within occupation" is the
average of the correlation computed occupation by occupation, and the positive share is the share
of occupations where it is positive. Every row is a correlation; the area under the ROC curve for
the core label (0.60 pooled, 0.64 within) is also computed, and the text reports it as the
probability that a core-labeled task ranks above a supplemental one.

The functions are used by run_val_onet.py and val_onet_table.py.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

import style

TASKS = style.MEASUREMENT / "data" / "task_measurement.csv"
ONET = style.RAW / "onet"
KEY = ["onet_soc_code", "onet_task_id"]


def task_frame() -> pd.DataFrame:
    t = pd.read_csv(TASKS, low_memory=False, dtype={"onet_soc_code": str},
                    usecols=["onet_soc_code", "onet_task_id", "coreness", "has_any_automation", "has_ai"])
    stm = pd.read_excel(ONET / "Task Statements.xlsx").rename(
        columns={"O*NET-SOC Code": "onet_soc_code", "Task ID": "onet_task_id", "Task Type": "task_type"})
    rt = pd.read_excel(ONET / "Task Ratings.xlsx").rename(
        columns={"O*NET-SOC Code": "onet_soc_code", "Task ID": "onet_task_id", "Scale ID": "scale",
                 "Category": "cat", "Data Value": "val"})
    im = rt[rt.scale == "IM"].groupby(KEY).val.mean().rename("importance")
    rv = rt[rt.scale == "RT"].groupby(KEY).val.mean().rename("relevance")
    fq = rt[rt.scale == "FT"].assign(x=lambda d: d.cat * d.val).groupby(KEY)
    fq = (fq.x.sum() / fq.val.sum()).rename("frequency")
    t = t.merge(pd.concat([im, rv, fq], axis=1).reset_index(), on=KEY, how="left", validate="1:1")
    t = t.merge(stm[KEY + ["task_type"]], on=KEY, how="left", validate="1:1")
    t["core_label"] = t.task_type.map({"Core": 1.0, "Supplemental": 0.0})
    assert len(t) == 18796
    return t


def association(t: pd.DataFrame, col: str, binary: bool) -> dict:
    d = t[["onet_soc_code", "coreness", col]].dropna()
    pooled = (stats.pearsonr if binary else stats.spearmanr)(d.coreness, d[col]).statistic

    def one(g):
        if g[col].nunique() < 2 or len(g) < 3:
            return np.nan
        if binary:
            return stats.pointbiserialr(g[col], g.coreness).statistic
        return stats.spearmanr(g.coreness, g[col]).statistic

    per = d.groupby("onet_soc_code").apply(one, include_groups=False).dropna()
    return dict(pooled=pooled, within=per.mean(), positive=(per > 0).mean(), occupations=len(per),
                tasks=len(d))


def label_auc(t: pd.DataFrame) -> dict:
    d = t[t.task_type.isin(["Core", "Supplemental"])]
    core, supp = d.coreness[d.task_type == "Core"], d.coreness[d.task_type == "Supplemental"]
    pooled = stats.mannwhitneyu(core, supp).statistic / (len(core) * len(supp))

    def one(g):
        a, b = g.coreness[g.task_type == "Core"], g.coreness[g.task_type == "Supplemental"]
        if len(a) == 0 or len(b) == 0:
            return np.nan
        return stats.mannwhitneyu(a, b).statistic / (len(a) * len(b))

    per = d.groupby("onet_soc_code").apply(one, include_groups=False).dropna()
    return dict(pooled=pooled, within=per.mean(), positive=(per > 0.5).mean(), occupations=len(per),
                tasks=len(d))
