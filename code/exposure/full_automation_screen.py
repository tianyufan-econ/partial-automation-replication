"""The full-automation coding: candidates, the model's two passes, and the list Table 3 uses (Table B11).

    python3 code/exposure/full_automation_screen.py      (run_all.sh, step "exposure", after occupation_exposure.py)

Candidates are the Census occupations whose average exposure to past automation exceeds 0.4 under Claude Fable 5.2's
measure (measure/occupation_exposure_oews.csv): 137 occupations. The coding exists for this model only, so the
candidates and the list stay Claude Fable 5.2's when code/baseline_model.txt names another model. The model,
Claude Fable 5.2, coded each candidate in two independent passes, one session per
occupation (prompt and procedure: measure/prompts/full_automation_screen.md). An occupation is on the list, and treated
as fully automated in Table 3, if both passes code it DIRECT DISPLACEMENT. There is no manual review.

measure/full_automation.csv holds the coding, one row per candidate: the decision of each pass, whether the prompt's
examples name the occupation, and two answers of pass 1 (how the work is now done, and the technology). The script
stops if the candidates differ from the coded occupations or if a value is not one the prompt allows.

Writes
  output/results/full_automation_screen.csv        one row per candidate: exposure, 1980 wage earners, the two decisions,
                                            full_both (on the list), full_one (displaced in one pass only), and
                                            named_example (the occupation is named in an example of the prompt);
  output/results/full_automation_occupations.csv   the list: occupation, how the work is now done and the technology, in
                                            the model's words (pass 1).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PKG = next(p for p in Path(__file__).resolve().parents if (p / ".package-root").exists())
sys.path.insert(0, str(PKG / "code" / "measurement"))
sys.path.insert(0, str(PKG / "code"))
import baseline  # noqa: E402

OCC = "occ1990dd_18"
THRESHOLD = 0.4
FULL = "DIRECT DISPLACEMENT"
DONE_BY = ["autonomous systems", "end users", "workers with other skills", "a substitute product", "the same workers",
           "none"]


def main() -> None:
    occ = pd.read_csv(PKG / "data" / "panel" / "occ_level.csv", usecols=[OCC, "occ_title", "ipums_pop_1980"])
    expo = pd.read_csv(baseline.release_dir(baseline.PAPER_MODEL) / "occupation_exposure_oews.csv",
                       usecols=[OCC, "avg_exposure_wp"])
    cand = expo[expo.avg_exposure_wp > THRESHOLD].merge(occ, on=OCC, how="left", validate="1:1")
    assert cand.occ_title.notna().all() and len(cand) == 137, len(cand)

    # the coding
    fa = pd.read_csv(PKG / "measure" / "full_automation.csv")
    assert fa[OCC].is_unique and set(fa[OCC]) == set(cand[OCC]), "the coded occupations differ from the candidates"
    for p in ("decision_pass1", "decision_pass2"):
        assert fa[p].isin([FULL, "INTEGRATED", "NO"]).all(), p
    assert fa.work_now_done_by.isin(DONE_BY).all() and fa.named_example.isin([0, 1]).all()

    out = cand.merge(fa[[OCC, "decision_pass1", "decision_pass2"]], on=OCC, how="left", validate="1:1").sort_values(OCC)
    out["full_both"] = ((out.decision_pass1 == FULL) & (out.decision_pass2 == FULL)).astype(int)
    out["full_one"] = ((out.decision_pass1 == FULL) ^ (out.decision_pass2 == FULL)).astype(int)
    out["named_example"] = out[OCC].map(fa.set_index(OCC).named_example)
    out.to_csv(PKG / "output" / "results" / "full_automation_screen.csv", index=False)

    first = fa.set_index(OCC)
    lst = out.loc[out.full_both == 1, [OCC, "occ_title", "avg_exposure_wp", "ipums_pop_1980", "named_example"]].copy()
    lst["occ_title"] = lst.occ_title.str.strip()
    lst["work_now_done_by"] = lst[OCC].map(first.work_now_done_by)
    lst["technology"] = lst[OCC].map(first.technology)
    lst.to_csv(PKG / "output" / "results" / "full_automation_occupations.csv", index=False)

    tot = occ.ipums_pop_1980.sum()
    same = (out.decision_pass1 == out.decision_pass2).sum()
    binary = ((out.decision_pass1 == FULL) == (out.decision_pass2 == FULL)).sum()
    print(f"candidates under the baseline ({baseline.LABEL}): {len(out)}, "
          f"{100 * out.ipums_pop_1980.sum() / tot:.1f} percent of 1980 wage earners")
    print(f"the two passes give the same category for {same} and agree on displaced or not for {binary}")
    for lab, s in (("on the list (DIRECT DISPLACEMENT in both passes)", out.full_both == 1),
                   ("DIRECT DISPLACEMENT in one pass only", out.full_one == 1),
                   ("named in the prompt's examples", out.named_example == 1)):
        print(f"{lab}: {int(s.sum())} occupations, {100 * out.loc[s, 'ipums_pop_1980'].sum() / tot:.2f} percent of "
              "1980 wage earners")
    print("the list:", "; ".join(lst.occ_title))


if __name__ == "__main__":
    main()
