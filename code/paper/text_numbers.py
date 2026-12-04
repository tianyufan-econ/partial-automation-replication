"""Numbers quoted in the text that no table shows, written to output/results/text_numbers.csv.

    python3 text_numbers.py

- The 1980 mean variance of log wages across the 306 occupations and across the cells of Table 2, Panel B (1,187
  estimation cells), each weighted by 1980 wage earners, and the column (4) variance coefficients of Table 2 as
  percentages of them (Section 2.3).
- The full-automation coding (Section 2.3, Table 3 note and the appendix on the coding): the number of candidates
  (average exposure to past automation above 0.4 under the baseline), the list (coded DIRECT DISPLACEMENT in both
  passes) and its 1980 share of wage earners, the agreement between the two passes, the candidates named in the
  prompt's examples, the full-automation coefficients of Table 3, column (4), and column (4) under the three
  variants of the list that code/stata/outcomes_table_fr.do runs.
- The share of employment in the management, business and professional groups whose exposure to software, AI and
  prospective AI is more core than peripheral (Section 3.2).
"""
from __future__ import annotations

import pandas as pd

from _paths import PKG, RESULTS



def wmean(x: pd.Series, w: pd.Series) -> float:
    m = x.notna() & w.notna()
    return float((x[m] * w[m]).sum() / w[m].sum())


def main() -> None:
    occ = pd.read_csv(PKG / "data" / "panel" / "occ_level.csv", low_memory=False)
    grp = pd.read_csv(PKG / "data" / "panel" / "occ_group.csv", low_memory=False)
    t2 = pd.read_csv(RESULTS / "outcomes_table_main.csv")
    rows = []
    v_occ = wmean(occ.ipums_var_lnhrwage_1980, occ.ipums_pop_1980)
    est = grp[grp.change_var_lnwage.notna()]
    assert len(est) == 1187
    v_grp = wmean(est.ipums_var_lnhrwage_1980, est.ipums_pop_1980)
    rows += [("1980 mean variance of log wages, occupations", v_occ, "data/panel/occ_level.csv"),
             ("1980 mean variance of log wages, cells (variance sample)", v_grp, "data/panel/occ_group.csv")]
    for panel, base, lab in (("occ_var", v_occ, "occupations"), ("grp", v_grp, "cells")):
        r = t2[(t2.panel == panel) & (t2.outcome == "change_var_lnwage") & (t2.spec == "C4")].iloc[0]
        rows += [(f"Table 2 column (4) core variance coefficient / 1980 mean, {lab}", abs(r.b_core) / base, "output/results/outcomes_table_main.csv"),
                 (f"Table 2 column (4) peripheral variance coefficient / 1980 mean, {lab}", r.b_peri / base, "output/results/outcomes_table_main.csv")]
    scr = pd.read_csv(RESULTS / "full_automation_screen.csv")
    tot = occ.ipums_pop_1980.sum()
    src = "output/results/full_automation_screen.csv"
    full = "DIRECT DISPLACEMENT"
    rows.append(("occupations with average exposure to past automation above 0.4 (candidates)", len(scr), src))
    rows.append(("1980 share of wage earners, candidates", scr.ipums_pop_1980.sum() / tot, src))
    for lab, sel in (("the list (DIRECT DISPLACEMENT in both passes)", scr.full_both == 1),
                     ("DIRECT DISPLACEMENT in at least one pass", (scr.full_both == 1) | (scr.full_one == 1)),
                     ("candidates named in the prompt's examples", scr.named_example == 1),
                     ("the list, named in the prompt's examples", (scr.full_both == 1) & (scr.named_example == 1))):
        rows += [(f"fully automated occupations: {lab}", int(sel.sum()), src),
                 (f"1980 share of wage earners: {lab}", scr.loc[sel, "ipums_pop_1980"].sum() / tot, src)]
    rows += [("candidates given the same category in both passes", int((scr.decision_pass1 == scr.decision_pass2).sum()), src),
             ("candidates on which the passes agree on DIRECT DISPLACEMENT or not",
              int(((scr.decision_pass1 == full) == (scr.decision_pass2 == full)).sum()), src),
             ("the same, among candidates not named in the prompt's examples",
              int((((scr.decision_pass1 == full) == (scr.decision_pass2 == full)) & (scr.named_example == 0)).sum()), src)]
    for p1 in (full, "INTEGRATED", "NO"):
        for p2 in (full, "INTEGRATED", "NO"):
            rows.append((f"candidates coded {p1} in pass 1 and {p2} in pass 2",
                         int(((scr.decision_pass1 == p1) & (scr.decision_pass2 == p2)).sum()), src))
    t3 = pd.read_csv(RESULTS / "outcomes_table_fr_main.csv")
    t3 = t3[t3.spec == "C4"]
    chk = pd.read_csv(RESULTS / "outcomes_table_fr_checks_main.csv")
    chk = chk[chk.spec == "C4"]
    outcomes = {("occ_var", "change_var_lnwage"): "variance, occupations",
                ("grp", "change_var_lnwage"): "variance, cells", ("grp", "change_wage"): "log mean wage",
                ("grp", "change_cell_p75"): "log p75 wage", ("grp", "change_occ_pop"): "employment"}
    for (panel, y), lab in outcomes.items():
        r = t3[(t3.panel == panel) & (t3.outcome == y)].iloc[0]
        rows += [(f"Table 3 column (4), {lab}, full automation coefficient", r.b_fr, "output/results/outcomes_table_fr_main.csv"),
                 (f"Table 3 column (4), {lab}, full automation standard error", r.se_fr, "output/results/outcomes_table_fr_main.csv")]
    names = {"either": "DIRECT DISPLACEMENT in at least one pass", "sec": "secretaries coded the other way",
             "xnamed": "without the candidates named in the prompt's examples"}
    for key, name in names.items():
        c = chk[chk.list == key]
        rows += [(f"Table 3 check, {name}: fully automated occupations", int(c.n_full.iloc[0]),
                  "output/results/outcomes_table_fr_checks_main.csv"),
                 (f"Table 3 check, {name}: their 1980 share of wage earners", c.share_full.iloc[0] / 100,
                  "output/results/outcomes_table_fr_checks_main.csv")]
        for (panel, y), lab in outcomes.items():
            r = c[(c.panel == panel) & (c.outcome == y)].iloc[0]
            for t in ("core", "peri"):
                rows += [(f"Table 3 column (4), {name}, {lab}, {t} coefficient", r[f"b_{t}"],
                          "output/results/outcomes_table_fr_checks_main.csv"),
                         (f"Table 3 column (4), {name}, {lab}, {t} p-value", r[f"p_{t}"],
                          "output/results/outcomes_table_fr_checks_main.csv")]
    # Section 3.2: where exposure to software, AI and prospective AI is more core than peripheral, in the management,
    # business and professional groups (SOC 11 to 29), weighted by O*NET employment (Figures 11 and 17)
    oc = pd.read_csv(PKG / "output" / "results" / "measurement" / "onet_core_periph.csv", dtype={"onet_soc_code": str})
    prof = oc[oc.onet_soc_code.str[:2].astype(int).between(11, 29)]
    for f, lab in (("has_soft", "software"), ("has_ai", "AI"), ("current_plus_capability_tooling_ai", "prospective AI")):
        gap = prof[f + "_C"] - prof[f + "_P"]
        rows.append((f"share of employment in SOC groups 11-29 with {lab} exposure more core than peripheral",
                     prof.emp[gap > 1e-12].sum() / prof.emp.sum(), "output/results/measurement/onet_core_periph.csv"))
    out = pd.DataFrame(rows, columns=["number", "value", "source"])
    out.to_csv(RESULTS / "text_numbers.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
