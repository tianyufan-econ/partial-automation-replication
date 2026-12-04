"""The full-automation coding: candidates, the model's two passes, and the list Table 3 uses (Table A10).

    python3 code/exposure/full_automation_screen.py      (run_all.sh, step "exposure", after occupation_exposure.py)

Candidates are the Census occupations whose average exposure to past automation exceeds 0.4 under the baseline
measure (measure/models/<baseline>/data/occupation_exposure_oews.csv; code/baseline.py): 137 under
Claude Fable 5.2. The model, Claude Fable 5.2, coded each candidate in two independent passes, one session per
occupation (prompt and procedure: measure/prompts/full_automation_screen.md; answers: measure/full_automation/screen_answers.csv). An occupation is on the list, and treated as fully automated
in Table 3, if both passes code it DIRECT DISPLACEMENT. There is no manual review.

For each candidate the input the model received is its Census title and the titles of the detailed O*NET occupations
it includes (the revised crosswalk, O*NET Task Statements); the script rebuilds them and stops if they differ from
measure/full_automation/screen_inputs.csv. It also stops if the answers do not cover every candidate once per pass, or if a
value is not one the prompt allows.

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
import onet_crosswalk  # noqa: E402

OCC = "occ1990dd_18"
FA = PKG / "measure" / "full_automation"
THRESHOLD = 0.4
FULL = "DIRECT DISPLACEMENT"
FIELDS = ["technology", "spread", "how_workers_relate", "skills_still_needed", "work_now_done_by", "decision"]
DONE_BY = ["autonomous systems", "end users", "workers with other skills", "a substitute product", "the same workers",
           "none"]


def main() -> None:
    occ = pd.read_csv(PKG / "data" / "panel" / "occ_level.csv", usecols=[OCC, "occ_title", "ipums_pop_1980"])
    expo = pd.read_csv(baseline.release_dir(baseline.BASELINE) / "data" / "occupation_exposure_oews.csv",
                       usecols=[OCC, "avg_exposure_wp"])
    cand = expo[expo.avg_exposure_wp > THRESHOLD].merge(occ, on=OCC, how="left", validate="1:1")
    assert cand.occ_title.notna().all() and len(cand) == 137, len(cand)

    # the input each session received
    cw = onet_crosswalk.load_revised()
    titles = pd.read_excel(PKG / "data" / "raw" / "onet" / "Task Statements.xlsx", usecols=["O*NET-SOC Code", "Title"])
    titles = titles.drop_duplicates().rename(columns={"O*NET-SOC Code": "onet_soc_code", "Title": "title"})
    cw = cw.merge(titles, on="onet_soc_code", how="left")
    assert cw.title.notna().all()

    def text(o: int, title: str) -> str:
        d = cw[cw[OCC] == o].sort_values("onet_soc_code")
        det = "; ".join(f"{a} ({b})" for a, b in zip(d.title, d.onet_soc_code))
        return f"Census occupation {o}: {title.strip()}\nDetailed occupations it includes: {det}"

    inputs = pd.read_csv(FA / "screen_inputs.csv")
    rebuilt = {o: text(o, t) for o, t in zip(cand[OCC], cand.occ_title)}
    assert set(inputs[OCC]) == set(rebuilt), "the coded occupations differ from the candidates"
    assert all(rebuilt[o] == s for o, s in zip(inputs[OCC], inputs.input)), "the inputs differ"

    # the answers
    ans = pd.read_csv(FA / "screen_answers.csv")
    assert list(ans.columns) == [OCC, "pass"] + FIELDS and set(ans["pass"]) == {1, 2}
    assert ans.groupby("pass")[OCC].apply(lambda s: s.is_unique and set(s) == set(cand[OCC])).all()
    assert ans.decision.isin([FULL, "INTEGRATED", "NO"]).all() and ans.work_now_done_by.isin(DONE_BY).all()
    w = ans.pivot(index=OCC, columns="pass", values="decision").rename(columns=lambda p: f"decision_pass{p}")
    named = pd.read_csv(FA / "examples_named.csv")
    assert set(named[OCC]) <= set(cand[OCC])

    out = cand.merge(w.reset_index(), on=OCC, how="left", validate="1:1").sort_values(OCC)
    out["full_both"] = ((out.decision_pass1 == FULL) & (out.decision_pass2 == FULL)).astype(int)
    out["full_one"] = ((out.decision_pass1 == FULL) ^ (out.decision_pass2 == FULL)).astype(int)
    out["named_example"] = out[OCC].isin(named[OCC]).astype(int)
    out.to_csv(PKG / "output" / "results" / "full_automation_screen.csv", index=False)

    first = ans[ans["pass"] == 1].set_index(OCC)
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
