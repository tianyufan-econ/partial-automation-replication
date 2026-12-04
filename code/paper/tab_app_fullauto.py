"""Appendix Table A10: the occupations coded as fully automated.

    python3 tab_app_fullauto.py

The occupations are those of output/results/full_automation_occupations.csv (code/exposure/full_automation_screen.py): the
candidates that Claude Fable 5.2 codes DIRECT DISPLACEMENT in both passes, the list Table 3 uses. They are grouped by
how the model says their work is now done, and the technology is given in the model's words (first pass). Average
exposure to past automation is the baseline measure. The script also prints the list's share of 1980 wage earners,
quoted in the notes. Writes output/tables/tab_app_fullauto.tex (the table body).
"""
from __future__ import annotations

import pandas as pd

from _paths import PKG, RESULTS, TABLES, head

OUT = TABLES / "tab_app_fullauto.tex"
PANELS = [("autonomous systems", "Work now done by autonomous systems"),
          ("end users", "Work now done by end users"),
          ("workers with other skills", "Work now done by workers with other skills"),
          ("a substitute product", "Need now met by a substitute product")]
ESCAPE = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_"}


def tex(s: str) -> str:
    for a, b in ESCAPE.items():
        s = s.replace(a, b)
    return s


def main() -> None:
    fa = pd.read_csv(RESULTS / "full_automation_occupations.csv")
    base = pd.read_csv(PKG / "data" / "panel" / "occ_level.csv", usecols=["occ1990dd_18", "ipums_pop_1980"])
    assert fa.occ1990dd_18.is_unique and (fa.avg_exposure_wp > 0.4).all()
    assert set(fa.work_now_done_by) <= {k for k, _ in PANELS}
    lines = []
    for i, (key, title) in enumerate(PANELS):
        d = fa[fa.work_now_done_by == key].sort_values("ipums_pop_1980", ascending=False)
        if d.empty:
            continue
        if lines:
            lines.append(r"\addlinespace")
        lines.append(rf"\multicolumn{{3}}{{@{{}}l}}{{\textit{{Panel {'ABCD'[i]}. {title}}}}} \\")
        for r in d.itertuples():
            lines.append(f"{tex(r.occ_title)} & {tex(r.technology)} & {r.avg_exposure_wp:.2f}" + r" \\")
    share = 100 * fa.ipums_pop_1980.sum() / base.ipums_pop_1980.sum()
    print(f"{len(fa)} occupations; 1980 share of wage earners: {share:.2f} percent; "
          f"named in the prompt's examples: {int(fa.named_example.sum())}")
    OUT.write_text(head("tab_app_fullauto.py") + "\n".join(lines) + "\n")
    print(OUT.read_text())


if __name__ == "__main__":
    main()
