#!/usr/bin/env python3
"""Occupation exposure from a task-level flag: the exposure builder (ExposureBuilder).

Builds the occupation-level `_wp` exposure (task weight = task_time x task_value) from a task-level
0/1 flag `has_any`, holding everything else fixed: the task weights, the OEWS wage-bill weights and
the O*NET -> occ1990dd_18 crosswalk, and the coreness passed to build(). Exposure under an
alternative flag (for example Eloundou et al.'s labels) or an alternative coreness therefore
differs from the baseline only through that input. With the baseline's flags and coreness, on
the revised crosswalk (onet_crosswalk.use_revised), it reproduces the baseline's occupation exposure files to machine
precision.

Steps (docs/DATA_CONSTRUCTION.md, sections 1 and 4):
  Stage 1b  merge O*NET Task Ratings -> task_time, task_value (mean-impute unrated tasks)
  Stage 1d  inner_core = 2*has_any*coreness ; inner_peri = 2*has_any*(1-coreness)
            w_wp = task_time*task_value ; numerators = inner*w_wp, has_any*w_wp
  Stage 1e  tasks -> O*NET  (sum of numerators and w_wp ; ratio = weighted mean)
  Stage 1f  OEWS (national May 2025 file) -> oews_weight = employment x mean annual wage. Employment in
            detailed OEWS codes without an O*NET counterpart goes to the matched codes of the same broad group,
            in proportion to their employment, each OEWS code counted once; an OEWS code shared by k O*NET
            occupations is then split equally among them. OEWS publishes no national estimates for legislators
            and fishing and hunting workers (employment set to 44,000 and 22,000); codes without an annual mean
            wage get the employment-weighted mean annual wage of the other codes.
  Stage 2   O*NET -> occ1990dd_18  (weighted mean, [w = oews_weight*afac2])

Coreness defaults to the baseline's (measure/tasks/coreness_tasks.csv); every caller passes the measure's own
coreness to build().

Inputs: measure/tasks/coreness_tasks.csv (the task list), data/raw/oews/national_M2025_dl.xlsx (OEWS),
data/crosswalks/onet_to_occ1990dd.csv and data/raw/onet/Task Ratings.xlsx.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

SCRIPT_DIR   = Path(__file__).resolve().parent
EMPIRICS_DIR = next(p for p in Path(__file__).resolve().parents if (p / ".package-root").exists())  # the package root
DS           = EMPIRICS_DIR / "data" / "raw" / "oews"
TASK_RATINGS = EMPIRICS_DIR / "data" / "raw" / "onet" / "Task Ratings.xlsx"

KEY = ["onet_soc_code", "task_number"]

# OEWS soc6 -> soc6_oews remap: O*NET codes whose OEWS employment is published under another code
_OEWS_REMAP = {
    "13-1021": "13-1020", "13-1022": "13-1020", "13-1023": "13-1020",
    "13-2022": "13-2020", "13-2023": "13-2020",
    "21-1011": "21-1018", "21-1014": "21-1018",
    "25-2055": "25-2052", "25-2056": "25-2052",
    "25-9042": "25-9045", "25-9043": "25-9045",
    "29-2011": "29-2010", "29-2012": "29-2010",
    "31-1121": "31-1120", "31-1122": "31-1120",
    "39-7011": "39-7010", "39-7012": "39-7010",
    "47-4091": "47-4090", "47-4099": "47-4090",
    "51-2022": "51-2028", "51-2023": "51-2028",
    "51-2092": "51-2090",
    "53-1042": "53-1047", "53-1043": "53-1047", "53-1044": "53-1047",
}


# ─────────────────────────────────────────────────────────────────────────────
#  Task-level inputs (coreness, task weights) — built ONCE, shared across variants
# ─────────────────────────────────────────────────────────────────────────────
def load_task_frame() -> pd.DataFrame:
    """The tasks (coreness, onet_task_id) + merged O*NET task_time/task_value.

    Stage 1b: reshape Task Ratings.xlsx, task_value =
    Importance*(Relevance/100), task_time = freq-category weighted count / 100,
    mean-impute the unmatched (merge==1) rows.
    """
    d2 = pd.read_csv(EMPIRICS_DIR / "measure" / "tasks" / "coreness_tasks.csv", low_memory=False,
                     dtype={"onet_soc_code": str, "task_number": str})
    d2 = d2[KEY + ["onet_task_id", "coreness"]].copy()
    d2["coreness"] = pd.to_numeric(d2.coreness, errors="coerce")

    tr = pd.read_excel(TASK_RATINGS, sheet_name="Task Ratings")
    tr = tr.rename(columns={"O*NET-SOC Code": "onet_soc_code", "Task ID": "onet_task_id",
                            "Scale Name": "ScaleName", "Category": "Category",
                            "Data Value": "DataValue"})
    tr["sn"] = tr.ScaleName.str.replace(" ", "", regex=False)
    def scale(row):
        if row.sn == "FrequencyofTask(Categories1-7)":
            return f"f{int(row.Category)}"
        if row.sn == "Importance":      return "Importance"
        if row.sn == "RelevanceofTask": return "RelevanceofTask"
        return None
    tr["scale"] = tr.apply(scale, axis=1)
    tr = tr[tr.scale.notna()]
    w = tr.pivot_table(index=["onet_soc_code", "onet_task_id"], columns="scale",
                       values="DataValue", aggfunc="first").reset_index()
    for c in ["f1","f2","f3","f4","f5","f6","f7","Importance","RelevanceofTask"]:
        if c not in w.columns: w[c] = np.nan
        w[c] = pd.to_numeric(w[c], errors="coerce")
    w["task_value"] = w.Importance * (w.RelevanceofTask / 100.0)
    w["task_time"]  = (w.f1 + 2*w.f2 + 12*w.f3 + 52*w.f4 + 365*w.f5
                       + 1000*w.f6 + 3650*w.f7) / 100.0
    w = w[["onet_soc_code", "onet_task_id", "task_value", "task_time"]]

    df = d2.merge(w, on=["onet_soc_code", "onet_task_id"], how="left")
    # Stage 1b mean-imputation of unmatched task rows (over matched rows)
    for c in ["task_time", "task_value"]:
        df[c] = df[c].fillna(df[c].mean())
    return df


# ─────────────────────────────────────────────────────────────────────────────
#  OEWS oews_weight and the crosswalk apportionment — also shared across variants
# ─────────────────────────────────────────────────────────────────────────────
def _onet_soc6_oews(onet_soc_code: pd.Series) -> pd.Series:
    soc6 = onet_soc_code.str.slice(0, 7)
    return soc6.map(lambda s: _OEWS_REMAP.get(s, s))


def oews_by_onet(onet_codes: pd.Series) -> pd.DataFrame:
    """OEWS employment and mean annual wage of each O*NET occupation (Stage 1f).

    Returns onet_soc_code, employment (the OEWS code's employment after redistribution, split equally among the
    O*NET occupations that share the code: TOT_EMP x afac1), A_MEAN (imputed where OEWS publishes none) and
    oews_weight = employment x A_MEAN, the wage-bill weight.
    """
    on = pd.DataFrame({"onet_soc_code": pd.Index(onet_codes).unique()})
    on["soc6_oews"] = _onet_soc6_oews(on.onet_soc_code)
    on["afac1"] = on.groupby("soc6_oews").onet_soc_code.transform("size").rdiv(1.0)  # 1/_N

    oews = pd.read_excel(DS / "national_M2025_dl.xlsx", sheet_name="national_M2025_dl")
    oews = oews[oews.O_GROUP == "detailed"][["OCC_CODE", "TOT_EMP", "A_MEAN"]].copy()
    oews = oews.rename(columns={"OCC_CODE": "soc6_oews"}).drop_duplicates("soc6_oews")
    oews["TOT_EMP"] = pd.to_numeric(oews.TOT_EMP, errors="coerce")
    oews["A_MEAN"]  = pd.to_numeric(oews.A_MEAN, errors="coerce")   # destring, force

    # Employment in detailed OEWS codes without an O*NET occupation goes to the matched codes of the same
    # broad group, in proportion to their employment. This is done on the OEWS codes themselves, before
    # they are matched to O*NET occupations, so that a code shared by several O*NET occupations counts once.
    u = oews.assign(matched=oews.soc6_oews.isin(on.soc6_oews), TOT_EMP=oews.TOT_EMP.astype(float))
    u["soc6_broad"] = u.soc6_oews.str.slice(0, 6) + "0"
    unm = u[~u.matched].groupby("soc6_broad").TOT_EMP.sum()
    mat = u[u.matched].groupby("soc6_broad").TOT_EMP.sum()
    scale = ((mat + unm.reindex(mat.index).fillna(0.0)) / mat.replace(0, np.nan)).rename("scale")
    u = u[u.matched].merge(scale, left_on="soc6_broad", right_index=True, how="left")
    gain = u.scale.notna()
    u.loc[gain, "TOT_EMP"] = u.loc[gain, "TOT_EMP"] * u.loc[gain, "scale"]
    # employment is conserved within every broad group that has a matched code with employment
    kept = u[gain].groupby("soc6_broad").TOT_EMP.sum()
    target = (mat + unm.reindex(mat.index).fillna(0.0))[kept.index]
    assert np.allclose(kept, target, rtol=1e-12), "OEWS redistribution lost employment"

    # OEWS publishes no national estimates for legislators (11-1031) and fishing and hunting workers (45-3031)
    extra = pd.DataFrame({"soc6_oews": ["11-1031", "45-3031"], "TOT_EMP": [44000.0, 22000.0], "A_MEAN": np.nan})
    extra = extra[extra.soc6_oews.isin(on.soc6_oews) & ~extra.soc6_oews.isin(u.soc6_oews)]
    u = pd.concat([u[["soc6_oews", "TOT_EMP", "A_MEAN"]], extra], ignore_index=True)
    # OEWS codes with no annual mean wage (four performer occupations and the two codes above) get the
    # employment-weighted mean annual wage of the other OEWS codes, each code counted once
    have = u.A_MEAN.notna() & u.TOT_EMP.notna()
    wmean = np.average(u.loc[have, "A_MEAN"], weights=u.loc[have, "TOT_EMP"])
    u["A_MEAN"] = u.A_MEAN.fillna(wmean)

    m = on.merge(u, on="soc6_oews", how="left", validate="m:1")
    m["employment"] = m.TOT_EMP * m.afac1
    m["oews_weight"] = m.employment * m.A_MEAN
    return m[["onet_soc_code", "employment", "A_MEAN", "oews_weight"]]


def load_oews_weights(onet_codes: pd.Series) -> pd.DataFrame:
    """Return per-O*NET oews_weight (Stage 1f) for the given O*NET codes."""
    return oews_by_onet(onet_codes)[["onet_soc_code", "oews_weight"]]


def load_crosswalk() -> pd.DataFrame:
    import onet_crosswalk                                   # in this folder
    return onet_crosswalk.load_revised()


# ─────────────────────────────────────────────────────────────────────────────
#  Full build:  task-level has_any  ->  occ1990dd_18 inner_core_wp / inner_peri_wp
# ─────────────────────────────────────────────────────────────────────────────
class ExposureBuilder:
    """Holds the fixed inputs; .build(has_any) returns occ-level _wp exposure."""

    def __init__(self):
        self.tasks = load_task_frame()
        self.cw    = load_crosswalk()
        self.oews  = load_oews_weights(self.tasks.onet_soc_code)

    def build(self, has_any: pd.Series, coreness: pd.Series | None = None) -> pd.DataFrame:
        t = self.tasks.copy()
        t["has_any"] = pd.to_numeric(has_any, errors="coerce").fillna(0).astype(float).values
        if coreness is not None:                            # optional coreness-rater swap
            t["coreness"] = pd.to_numeric(coreness, errors="coerce").astype(float).values
        w = t.task_time * t.task_value                      # w_wp
        t["_num_core"] = 2 * t.has_any * t.coreness * w
        t["_num_peri"] = 2 * t.has_any * (1 - t.coreness) * w
        t["_num_avg"]  = t.has_any * w
        t["_w"]        = w

        # Stage 1e: tasks -> O*NET (rawsum -> ratio)
        g = t.groupby("onet_soc_code")[["_num_core", "_num_peri", "_num_avg", "_w"]].sum()
        g["inner_core_wp"] = g._num_core / g._w
        g["inner_peri_wp"] = g._num_peri / g._w
        g["avg_exposure_wp"] = g._num_avg / g._w
        g = g[["inner_core_wp", "inner_peri_wp", "avg_exposure_wp"]].reset_index()

        # attach OEWS weight
        g = g.merge(self.oews, on="onet_soc_code", how="left")

        # Stage 2: O*NET -> occ1990dd_18 (weighted mean, w = oews_weight*afac2)
        m = self.cw.merge(g, on="onet_soc_code", how="inner")
        m["_w2"] = m.oews_weight * m.afac2
        m = m[m._w2.notna() & (m._w2 > 0)]

        def wmean(sub, col):
            return np.average(sub[col], weights=sub._w2)
        out = m.groupby("occ1990dd_18").apply(
            lambda s: pd.Series({
                "inner_core_wp":   wmean(s, "inner_core_wp"),
                "inner_peri_wp":   wmean(s, "inner_peri_wp"),
                "avg_exposure_wp": wmean(s, "avg_exposure_wp"),
            })).reset_index()
        return out
