"""Occupation exposure under each model's measure, from the task-level files and the OEWS wage bill.

    python3 code/exposure/occupation_exposure.py      (run_all.sh, step "exposure")

Reads, for each model, measure/models/<model>/data/task_measurement.csv (coreness and the
technology flags of every task); the task weights (task time and task value) in measure/tasks/coreness_tasks.csv; the
May 2025 OEWS national file and the crosswalk. Writes:

  data/crosswalks/onet_oews_weights.csv          the wage-bill weight of each O*NET occupation
  measure/models/<model>/data/occupation_exposure_<definition>_oews.csv
                                                      occupation exposure for three technology definitions
  measure/models/<model>/normalized/descriptive_occupations_c.csv
                                                      the same exposure, three definitions in one long table
  data/exposure/occ_exposure_models.dta    exposure to past automation under the baseline (code/baseline.py)
                                                      and, for each alternative model, its coreness with the
                                                      baseline's technology, the baseline's coreness with its
                                                      technology, and both of its own (Table A9)

Exposure of O*NET occupation o, with task weight w, technology flag d and coreness c (docs/DATA_CONSTRUCTION.md, sections
1 to 4): C_o = 2 sum(w d c) / sum(w), P_o = 2 sum(w d (1 - c)) / sum(w), A_o = sum(w d) / sum(w). The suffix of a
column gives the task weight: _wp task time x task value (the paper's measure), _wt task time, _wv task value, _unw
equal weights; core_expo and periph_expo repeat the _unw columns. Census occupations average their O*NET
occupations with weights equal to the O*NET occupation's OEWS wage bill (exposure_builder.load_oews_weights)
times 1/(number of Census occupations it maps to). occupation_exposure_ntasks.csv, which weights O*NET occupations
by their number of tasks instead, does not depend on the OEWS file; the script rebuilds it as a check of the
aggregation and stops if it differs from the file in the folder.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PKG = next(p for p in Path(__file__).resolve().parents if (p / ".package-root").exists())
sys.path.insert(0, str(PKG / "code" / "measurement"))
sys.path.insert(0, str(PKG / "code"))
import exposure_builder as ase  # noqa: E402
import baseline  # noqa: E402
import onet_crosswalk  # noqa: E402

MODELS = baseline.MODELS   # the baseline first, then the alternatives
B = baseline.BASELINE
KEY = ["onet_soc_code", "task_number"]
OCC = "occ1990dd_18"
FLAGS = {"oews": "has_any_automation", "current_ai_oews": "has_ai",
         "current_plus_capability_tooling_ai_oews": "current_plus_capability_tooling_ai"}
NORMALIZED = {"automation_nonai": "oews", "current_ai": "current_ai_oews",
              "current_plus_capability_tooling_ai": "current_plus_capability_tooling_ai_oews"}
COLUMNS = [OCC, "n_onet_codes", "ntasks", "core_expo", "periph_expo",
           "avg_exposure_unw", "inner_core_unw", "inner_peri_unw", "avg_exposure_wt", "inner_core_wt", "inner_peri_wt",
           "avg_exposure_wv", "inner_core_wv", "inner_peri_wv", "avg_exposure_wp", "inner_core_wp", "inner_peri_wp"]
VERSIONS = [("baseline", B, B)] + [v for m in baseline.ALTERNATIVES for v in
                                    ((f"coreness_{m}", m, B), (f"technology_{m}", B, m), (f"both_{m}", m, m))]
# (version, coreness from, technology from)


def release(m: str) -> Path:
    return PKG / "measure" / "models" / f"{m}"


def tasks(m: str) -> pd.DataFrame:
    d = release(m) / "data"
    t = pd.read_csv(d / "task_measurement.csv", dtype={"onet_soc_code": str, "task_number": str}, low_memory=False,
                    usecols=KEY + ["coreness"] + list(FLAGS.values()))
    w = pd.read_csv(PKG / "measure" / "tasks" / "coreness_tasks.csv", dtype={"onet_soc_code": str, "task_number": str},
                    usecols=KEY + ["task_time", "task_value"])     # the task weights, the same under every model
    t = t.merge(w, on=KEY, how="inner", validate="1:1")
    assert len(t) == 18796, m
    return t.sort_values(KEY).reset_index(drop=True)


def onet_exposure(t: pd.DataFrame, flag: str, coreness: pd.Series) -> pd.DataFrame:
    """Exposure of each O*NET occupation under the four task weightings."""
    d = pd.DataFrame({"onet_soc_code": t.onet_soc_code, "f": t[flag].astype(float), "c": coreness.astype(float)})
    for s, w in (("unw", np.ones(len(t))), ("wt", t.task_time), ("wv", t.task_value),
                 ("wp", t.task_time * t.task_value)):
        d["w_" + s] = w
        d["c_" + s] = 2 * d.f * d.c * w
        d["p_" + s] = 2 * d.f * (1 - d.c) * w
        d["a_" + s] = d.f * w
    g = d.groupby("onet_soc_code")
    o = pd.DataFrame({"ntasks": g.size()})
    for s in ("unw", "wt", "wv", "wp"):
        S = g[["c_" + s, "p_" + s, "a_" + s, "w_" + s]].sum()
        o["inner_core_" + s] = S["c_" + s] / S["w_" + s]
        o["inner_peri_" + s] = S["p_" + s] / S["w_" + s]
        o["avg_exposure_" + s] = S["a_" + s] / S["w_" + s]
    return o.reset_index()


def census(o: pd.DataFrame, weights: pd.DataFrame, cw: pd.DataFrame) -> pd.DataFrame:
    """Census-occupation averages of O*NET exposure, with weight = O*NET weight x afac2."""
    m = cw.merge(o.merge(weights, on="onet_soc_code", how="left"), on="onet_soc_code", how="inner")
    m["w2"] = m.oews_weight * m.afac2
    m = m[m.w2.notna() & (m.w2 > 0)]
    vals = [c for c in o.columns if c != "onet_soc_code"]
    s = m[vals].mul(m.w2, axis=0).groupby(m[OCC]).sum().div(m.groupby(OCC).w2.sum(), axis=0)
    s["n_onet_codes"] = m.groupby(OCC).onet_soc_code.nunique()
    s["core_expo"], s["periph_expo"] = s.inner_core_unw, s.inner_peri_unw
    return s.reset_index()[COLUMNS].sort_values(OCC).reset_index(drop=True)


def main() -> None:
    T = {m: tasks(m) for m in MODELS}
    base = T[B]
    for m in MODELS:   # one task frame: the same tasks, task weights and order under every model
        assert T[m][KEY].equals(base[KEY]) and np.allclose(T[m][["task_time", "task_value"]],
                                                           base[["task_time", "task_value"]], rtol=0, atol=0), m
    cw = onet_crosswalk.load_revised()
    oews = ase.load_oews_weights(base.onet_soc_code.drop_duplicates())
    assert len(oews) == 923 and oews.oews_weight.notna().all()
    oews.to_csv(PKG / "data" / "crosswalks" / "onet_oews_weights.csv", index=False)
    ntask_w = base.groupby("onet_soc_code").size().rename("oews_weight").reset_index()

    for m in MODELS:
        t, data = T[m], release(m) / "data"
        nt = census(onet_exposure(t, "has_any_automation", t.coreness), ntask_w, cw)
        kept = pd.read_csv(data / "occupation_exposure_ntasks.csv")[COLUMNS].sort_values(OCC).reset_index(drop=True)
        dev = float(np.nanmax(np.abs(nt.to_numpy(float) - kept.to_numpy(float))))
        assert dev < 1e-12, (m, "ntasks", dev)
        built = {}
        for stem, flag in FLAGS.items():
            e = census(onet_exposure(t, flag, t.coreness), oews, cw)
            assert len(e) == 306, (m, stem, len(e))
            e.to_csv(data / f"occupation_exposure_{stem}.csv", index=False)
            built[stem] = e.set_index(OCC)
        # the long table of the three frontiers that code/measurement/tab_val_existing.py reads
        norm = release(m) / "normalized" / "descriptive_occupations_c.csv"
        d = pd.read_csv(norm)
        for frontier, stem in NORMALIZED.items():
            sel = d.technology_frontier == frontier
            e = built[stem].loc[d.loc[sel, OCC]]
            d.loc[sel, "core"], d.loc[sel, "peripheral"] = e.inner_core_wp.to_numpy(), e.inner_peri_wp.to_numpy()
            d.loc[sel, "overall"] = e.avg_exposure_wp.to_numpy()
        d["tilt"] = d.core - d.peripheral
        d.to_csv(norm, index=False)
        print(f"{m}: exposure files written; ntasks file reproduced (max difference {dev:.1e})")

    rows = []
    for version, cm, tm in VERSIONS:
        o = onet_exposure(T[tm], "has_any_automation", T[cm].coreness)
        e = census(o, oews, cw)[[OCC, "inner_core_wp", "inner_peri_wp", "avg_exposure_wp"]]
        if cm == tm:   # a model's own measure equals its exposure file
            r = pd.read_csv(release(cm) / "data" / "occupation_exposure_oews.csv")
            assert np.abs(r[["inner_core_wp", "inner_peri_wp", "avg_exposure_wp"]].to_numpy()
                          - e[["inner_core_wp", "inner_peri_wp", "avg_exposure_wp"]].to_numpy()).max() < 1e-15
        rows.append(e.assign(version=version))
    out = PKG / "data" / "exposure"
    d = pd.concat(rows, ignore_index=True)[["version", OCC, "inner_core_wp", "inner_peri_wp", "avg_exposure_wp"]]
    d = d.sort_values(["version", OCC]).reset_index(drop=True)
    d.to_stata(out / "occ_exposure_models.dta", write_index=False, version=118,
               variable_labels={"version": "measure version", OCC: "Census occupation (occ1990dd, 2018 vintage)",
                                "inner_core_wp": "Core exposure, past automation",
                                "inner_peri_wp": "Peripheral exposure, past automation",
                                "avg_exposure_wp": "Average exposure, past automation"})
    print("exposure versions written:", ", ".join(d.version.unique()))


if __name__ == "__main__":
    main()
