"""Table A7: our exposure measures against existing measures (output/results/measurement/tab_val_existing.tex).

Weighted Pearson correlations across the 306 occupations (1980 employment weights) of our
average, core and peripheral exposure, and of core minus peripheral exposure, with existing
occupation-level measures:

  - Panel A, past automation: routine task intensity and routine task input (Autor and Dorn 2013)
    and log automation patents (Autor et al. 2024). These are defined at the Census-occupation level
    and do not use our crosswalk; they are read from the benchmark panel
    data/raw/external/external_measures_occ1990dd_18.csv.
  - Panel A2: Webb's (2020) software and robot exposure, each against our exposure to the matching
    technology class rather than the pooled past-automation measure: Webb software against our
    software (has_soft), Webb robots against our robotics and dedicated equipment pooled (a task is
    exposed if has_rob or has_equip).
  - Panel B, AI: the AI occupational exposure index of Felten, Raj and Seamans (2021), rebuilt here
    on the revised crosswalk (SOC 2010 scores mapped to O*NET occupations, then aggregated with the baseline's
    wage-bill weights); Eloundou et al. (2024) exposure, human-rated and GPT-4-rated, task means
    bridged to the 306 occupations with task-count weights on the revised crosswalk; Webb's AI exposure,
    against our AI exposure; and the suitability for machine learning (SML) of Brynjolfsson,
    Mitchell and Rock (2018).
  - Panel B2, AI across tasks: our task-level AI flag (has_ai) against the task-level Eloundou et al.
    labels (E1 and E1-or-E2, human-rated; E1, GPT-4-rated), unweighted Pearson correlations across the
    O*NET tasks matched by O*NET task ID (Task ID in their file, onet_task_id in ours). Only the
    average-exposure column is filled: core and peripheral exposure are occupation-level objects.
tab_app_val_existing.py letters the panels for the paper (A, A2, B, B2 become A, B, C, D).

Webb's file is his own occ1990dd file (data/raw/external/exposure_by_occ1990dd_lswt2010.dta):
percentile scores (1-100) of software, robot and AI exposure, with 2010 labor-supply weights
lswt2010. Codes map to occ1990dd_18 as in the benchmark panel: identity where the code is one of
the 306 occupations, else the adj_occ1990 -> occ1990dd_18 system map, then an lswt2010-weighted
mean. Codes 270 (sales workers) and 349 (other telecom operators) do not map, and three codes have
no Webb score. Our class exposures are built with the exposure builder (ExposureBuilder on
the revised crosswalk: task time x task value task weights, the baseline's coreness, OEWS wage-bill
aggregation to occ1990dd_18) from the task flags in the baseline's task_measurement.csv.

SML is column mSML of autoScores.csv from the public replication repository of Eloundou et al.
(github.com/openai/GPTs-are-GPTs, data/; saved untouched in
data/raw/external/brynjolfsson_sml_2018/). It is a mean over each occupation's task
scores, given for 737 detailed SOC 2010 codes; the task-level file is in the authors' openICPSR
package (E114436V1), which needs a login and is not used. SML is mapped and aggregated exactly as
the Felten index (same function): SOC 2010 scores to O*NET occupations, broad 2010 codes falling
back to the 2018 code, then the baseline's wage-bill weights to occ1990dd_18. O*NET occupations
whose 2010 code is a broad group (e.g. physicians, 29-1060) get no score, so N = 295.

Checks: the non-crosswalk measures are used as published in that panel. For Panel A2 and the Webb AI row, the
class builder reproduces the baseline's past-automation (has_any_automation) and AI (has_ai)
average, core, peripheral and core-minus-peripheral exposures to machine precision, so the same
code applied to has_soft and to has_rob | has_equip gives the class measures; and the Webb
collapse from the .dta reproduces the benchmark panel's webb_software, webb_robot and webb_ai.
Unweighted correlations of the Webb rows are printed, not tabulated.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import style

sys.path.insert(0, str(style.CODE))  # exposure_builder.py and onet_crosswalk.py sit next to this script
import exposure_builder as ax  # noqa: E402
import onet_crosswalk  # noqa: E402

OCC = "occ1990dd_18"
OCCUPATIONS = style.MEASUREMENT / "normalized" / "descriptive_occupations_c.csv"
PANEL = style.RAW / "external" / "external_measures_occ1990dd_18.csv"
AIOE = style.RAW / "external" / "aioe_appendix.xlsx"
SOC_MAP = style.PKG / "data" / "crosswalks" / "onet_soc_mapping.parquet"
SML = style.RAW / "external" / "brynjolfsson_sml_2018" / "autoScores.csv"
ELOUNDOU = style.RAW / "external" / "full_labelset.tsv"
TASKS = style.MEASUREMENT / "data" / "task_measurement.csv"
WEBB = style.RAW / "external" / "exposure_by_occ1990dd_lswt2010.dta"
ADJ_MAP = style.PKG / "data" / "raw" / "crosswalks" / "adj_occ1990_occ1990dd_18_system.dta"
TD = "tdg_ro33_bea21_t_cd_87_16"  # automation-driven task displacement
OUT = style.RESULTS / "existing_measures_correlations.csv"

PANELS = [
    ("Panel A. Non-AI automation", "automation_nonai", [
        ("rti", "Routine task intensity (Autor and Dorn)"),
        ("task_routine", "Routine task input (Autor and Dorn)"),
        ("ln_aut_patents", "Automation patents, log (Autor et al.)")]),
    ("Panel B. AI", "current_ai", [
        ("aioe", "AI occupational exposure (Felten et al.)"),
        ("h_E1", "LLM exposure E1, human (Eloundou et al.)"),
        ("h_gamma", "LLM exposure E1 or E2, human"),
        ("g_E1", "LLM exposure E1, GPT-4"),
        ("webb_ai", "AI exposure (Webb)"),
        ("sml", "Suitability for machine learning (Brynjolfsson et al.)")]),
]
# Panel A2: (Webb column, our task-level flag, label); each row uses our class-specific exposure.
WEBB_CLASS = [("webb_software", "has_soft", r"Software exposure (Webb), vs.\ our software"),
              ("webb_robot", "has_rob_equip", r"Robot exposure (Webb), vs.\ our robotics and equipment")]
COLUMNS = [("average", "overall"), ("core", "core"), ("peripheral", "peripheral"), ("difference", "tilt")]


def wcorr(x, y, w) -> float:
    x, y, w = (np.asarray(v, float) for v in (x, y, w))
    x, y = x - np.average(x, weights=w), y - np.average(y, weights=w)
    return float(np.average(x * y, weights=w) / np.sqrt(np.average(x * x, weights=w) * np.average(y * y, weights=w)))


def soc_measure(builder, amap: dict, name: str, report: bool = False) -> pd.DataFrame:
    """A SOC 2010 score mapped to O*NET occupations, then to occ1990dd_18 with wage-bill weights."""
    m = pd.read_parquet(SOC_MAP)[["onetsoccode", "soc2010", "soc2018"]].drop_duplicates("onetsoccode")
    m[name] = m.soc2010.map(amap)
    fb = m[name].isna()
    m.loc[fb, name] = m.loc[fb, "soc2018"].map(amap)  # broad 2010 codes fall back to 2018
    used = set(m.loc[~fb, "soc2010"]) | set(m.loc[fb & m[name].notna(), "soc2018"])
    m = m.rename(columns={"onetsoccode": "onet_soc_code"})[["onet_soc_code", name]]
    w = builder.cw.merge(builder.oews, on="onet_soc_code").merge(m, on="onet_soc_code")
    w["w2"] = w.oews_weight * w.afac2
    w = w[w.w2.notna() & (w.w2 > 0)]
    if report:
        u = w.drop_duplicates("onet_soc_code")
        print(f"{name}: {len(amap)} SOC codes, {len(used & set(amap))} used; O*NET occupations scored "
              f"{u[name].notna().sum()} of {len(u)} ({w.loc[w[name].notna(), 'w2'].sum() / w.w2.sum():.3f} "
              f"of wage bill); unscored: {sorted(u.loc[u[name].isna(), 'onet_soc_code'])}")
    w = w[w[name].notna()]
    return (w.groupby(OCC).apply(lambda g: np.average(g[name], weights=g.w2), include_groups=False)
            .rename(name).reset_index())


def felten(builder) -> pd.DataFrame:
    a = pd.read_excel(AIOE, sheet_name="Appendix A").rename(columns={"SOC Code": "soc2010", "AIOE": "aioe"})
    return soc_measure(builder, dict(zip(a.soc2010, a.aioe)), "aioe")


def sml(builder) -> pd.DataFrame:
    """Occupation SML (Brynjolfsson, Mitchell and Rock 2018), mSML in the Eloundou et al. copy."""
    s = pd.read_csv(SML, dtype={"simpleOcc": str})
    assert (s.groupby("simpleOcc").mSML.nunique() == 1).all()  # one score per SOC, repeated by year
    s = s.drop_duplicates("simpleOcc")
    assert len(s) == 737 and s.mSML.notna().all()
    return soc_measure(builder, dict(zip(s.simpleOcc, s.mSML)), "sml", report=True)


def eloundou() -> pd.DataFrame:
    d = pd.read_csv(ELOUNDOU, sep="\t").rename(columns={"O*NET-SOC Code": "soc"}).dropna(subset=["soc"])
    for who, col in [("h", "human_exposure_agg"), ("g", "gpt4_exposure")]:
        d[f"{who}_E1"] = (d[col] == "E1").astype(float)
        d[f"{who}_beta"] = d[f"{who}_E1"] + 0.5 * (d[col] == "E2")
        d[f"{who}_gamma"] = d[f"{who}_E1"] + (d[col] == "E2")
    assert np.allclose(d.g_beta, d.beta) and np.allclose(d.g_gamma, d.gamma)  # file's GPT-4 measures
    cols = ["h_E1", "h_beta", "h_gamma", "g_E1", "g_beta", "g_gamma"]
    e = d.groupby("soc")[cols].mean().join(d.groupby("soc").size().rename("ntask")).reset_index()
    cw = onet_crosswalk.load_revised()[["onet_soc_code", OCC]].drop_duplicates().rename(columns={"onet_soc_code": "soc"})
    e = e.merge(cw, on="soc")
    return (e.groupby(OCC).apply(lambda g: pd.Series({c: np.average(g[c], weights=g.ntask) for c in cols}),
                                 include_groups=False).reset_index())


TASK_ROWS = [("h_E1", "LLM exposure E1, human (Eloundou et al.)"),
             ("h_gamma", "LLM exposure E1 or E2, human"),
             ("g_E1", "LLM exposure E1, GPT-4")]


def eloundou_tasks() -> tuple[dict, int]:
    """Unweighted correlations across matched O*NET tasks of our AI flag with the Eloundou et al. labels."""
    d = pd.read_csv(ELOUNDOU, sep="\t").dropna(subset=["Task ID"])
    for who, col in [("h", "human_exposure_agg"), ("g", "gpt4_exposure")]:
        d[f"{who}_E1"] = (d[col] == "E1").astype(float)
        d[f"{who}_gamma"] = d[f"{who}_E1"] + (d[col] == "E2")
    d["tid"] = d["Task ID"].astype(int)
    assert d.tid.is_unique
    t = pd.read_csv(TASKS, low_memory=False, usecols=["onet_task_id", "has_ai"])
    t["tid"] = pd.to_numeric(t.onet_task_id, errors="raise").astype(int)
    assert t.tid.is_unique and t.has_ai.notna().all()
    m = t.merge(d, on="tid", validate="1:1")
    print(f"Eloundou et al. task match: {len(m)} of our {len(t)} tasks")
    return {c: ucorr(m.has_ai, m[c]) for c, _ in TASK_ROWS}, len(m)


def webb(codes18: set) -> pd.DataFrame:
    """Webb's occ1990dd percentiles collapsed to occ1990dd_18 with his lswt2010 weights."""
    w = pd.read_stata(WEBB)
    w["occ1990dd"] = w.occ1990dd.astype(int)
    adj = pd.read_stata(ADJ_MAP).dropna()
    amap = dict(zip(adj.occ.astype(int), adj.occ1990dd_18.astype(int)))
    w[OCC] = w.occ1990dd.where(w.occ1990dd.isin(codes18), w.occ1990dd.map(amap))
    assert sorted(w.loc[w[OCC].isna(), "occ1990dd"]) == [270, 349]
    w = w.dropna(subset=[OCC]).astype({OCC: int})
    cols = {"pct_software": "webb_software", "pct_robot": "webb_robot", "pct_ai": "webb_ai"}
    return (w.groupby(OCC).apply(lambda g: pd.Series({v: np.average(g[c], weights=g.lswt2010)
                                                      for c, v in cols.items()}), include_groups=False)
            .reset_index())


def by_class(builder, occ: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Occupation exposure (overall, core, peripheral, tilt) for each technology-class flag."""
    flags = ["has_rob", "has_equip", "has_soft", "has_ai", "has_any_automation"]
    t = pd.read_csv(TASKS, low_memory=False, dtype={"onet_soc_code": str},
                    usecols=["onet_soc_code", "task_number", "coreness"] + flags)
    t = builder.tasks[["onet_soc_code", "task_number"]].merge(
        t, on=["onet_soc_code", "task_number"], how="left", validate="one_to_one")
    assert len(t) == len(builder.tasks) and t[["coreness"] + flags].notna().all().all()
    t["has_rob_equip"] = ((t.has_rob == 1) | (t.has_equip == 1)).astype(float)
    out = {}
    for flag in ["has_any_automation", "has_ai", "has_soft", "has_rob_equip"]:
        b = builder.build(t[flag], coreness=t.coreness).rename(columns={
            "avg_exposure_wp": "overall", "inner_core_wp": "core", "inner_peri_wp": "peripheral"})
        b["tilt"] = b.core - b.peripheral
        out[flag] = b
    # Check: the builder reproduces the baseline's exposure files for the two flags they hold.
    for flag, frontier in [("has_any_automation", "automation_nonai"), ("has_ai", "current_ai")]:
        j = occ[occ.technology_frontier == frontier].merge(out[flag], on=OCC, suffixes=("", "_b"),
                                                           validate="1:1")
        assert len(j) == 306
        for _, c in COLUMNS:
            gap = np.abs(j[c] - j[c + "_b"]).max()
            assert gap < 1e-12, (flag, c, gap)
    return out


def ucorr(x, y) -> float:
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def main() -> None:
    panel = pd.read_csv(PANEL)
    occ = pd.read_csv(OCCUPATIONS)
    b2 = onet_crosswalk.use_revised(ax.ExposureBuilder())
    classes = by_class(b2, occ)
    wb = webb(set(occ[OCC]))
    # Check: the Webb collapse from the .dta reproduces the benchmark panel (built from his csv).
    j = panel[[OCC, "webb_software", "webb_robot", "webb_ai"]].merge(wb, on=OCC, how="left",
                                                                     suffixes=("_bench", ""))
    for c in ["webb_software", "webb_robot", "webb_ai"]:
        assert (j[c].isna() == j[c + "_bench"].isna()).all(), c
        assert np.nanmax(np.abs(j[c] - j[c + "_bench"])) < 1e-9, c
    ext = (panel[[OCC, "rti", "task_routine", "ln_aut_patents"]]
           .merge(felten(b2), on=OCC, how="left")
           .merge(eloundou(), on=OCC, how="left")
           .merge(sml(b2), on=OCC, how="left")
           .merge(wb, on=OCC, how="left"))
    rows, body = [], [r"\begin{tabular}{@{}lccccc@{}}", r"\toprule",
                      r" & Average & Core & Peripheral & Core minus & \\",
                      r"Existing measure & exposure & exposure & exposure & peripheral & $N$ \\",
                      r"\midrule"]
    unweighted = []

    def add_row(d, frontier, col, label):
        p = d.dropna(subset=[col])
        r = {k: wcorr(p[v], p[col], p.ipums_pop_1980) for k, v in COLUMNS}
        rows.append(dict(frontier=frontier, measure=col, n=len(p), **r))
        if col.startswith("webb_") or col == "sml":
            unweighted.append(dict(frontier=frontier, measure=col, n=len(p),
                                   **{k: ucorr(p[v], p[col]) for k, v in COLUMNS}))
        body.append(f"{label} & " + " & ".join(style.num(r[k], 2) for k in
                    ["average", "core", "peripheral", "difference"]) + f" & {len(p)} \\\\")

    for i, (title, frontier, measures) in enumerate(PANELS):
        if i:
            body.append(r"\addlinespace")
        body.append(rf"\multicolumn{{6}}{{@{{}}l}}{{\textit{{{title}}}}} \\")
        d = occ[occ.technology_frontier == frontier].merge(ext, on=OCC, how="left", validate="1:1")
        assert len(d) == 306
        for col, label in measures:
            add_row(d, frontier, col, label)
        if i == 0:  # Panel A2: Webb by class, against our exposure to the same class
            body += [r"\addlinespace",
                     r"\multicolumn{6}{@{}l}{\textit{Panel A2. Non-AI automation, by technology class}} \\"]
            for col, flag, label in WEBB_CLASS:
                d = (occ[occ.technology_frontier == "automation_nonai"][[OCC, "ipums_pop_1980"]]
                     .merge(classes[flag], on=OCC, how="left", validate="1:1")
                     .merge(ext[[OCC, col]], on=OCC, how="left", validate="1:1"))
                assert len(d) == 306 and d[["overall", "core", "peripheral"]].notna().all().all()
                add_row(d, flag, col, label)
    # Panel B2: AI across tasks, against the task-level Eloundou et al. labels (average column only).
    tc, ntask = eloundou_tasks()
    body += [r"\addlinespace", r"\multicolumn{6}{@{}l}{\textit{Panel B2. AI, across tasks}} \\"]
    for col, label in TASK_ROWS:
        rows.append(dict(frontier="tasks", measure=col, n=ntask, average=tc[col]))
        body.append(f"{label} & {style.num(tc[col], 2)} &  &  &  & {ntask:,} \\\\")
    body += [r"\bottomrule", r"\end{tabular}"]
    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    style.write_tabular("tab_val_existing", "\n".join(body),
                        [OCCUPATIONS, PANEL, AIOE, SOC_MAP, ELOUNDOU, TASKS, WEBB, ADJ_MAP,
                         SML],
                        "tab_val_existing.py")
    print("Weighted by 1980 wage earners:")
    print(out.round(3).to_string(index=False))
    print("\nUnweighted, Webb and SML rows:")
    print(pd.DataFrame(unweighted).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
