"""Appendix Tables A13 (alternative outcomes) and A14 (job composition).

    python3 tab_app_alt.py

Reads output/results/alt_outcomes_main.csv (code/regressions/regressions.py; 1980 to the pooled 2017-19 ACS) and writes the
table bodies output/tables/tab_app_alt_outcomes.tex (A13: employment and wage outcomes across occupation-group cells)
and output/tables/tab_app_composition.tex (A14: college and graduate-degree shares across occupations). Column (1) is
specification C1 (no controls) and column (4) specification C4 (all controls), as in Table 2.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from _paths import RESULTS, TABLES, head

SRC = RESULTS / "alt_outcomes_main.csv"
OUT = TABLES
HEAD = head("tab_app_alt.py")

A1 = [("Panel A. Employment and hours", [
          ("change_occ_pop", "Log employment, private wage and salary (Table \\ref{tab:outcomes})"),
          ("change_emppaid", "Log paid employment, private and public"),
          ("change_empraw", "Log employment, all employed"),
          ("change_hours", "Log hours")]),
      ("Panel B. Wages", [
          ("change_var_lnwage", "Variance of log wages (Table \\ref{tab:outcomes})"),
          ("change_var_lnwage_res", "Variance of residual log wages"),
          ("change_wage_res", "Log mean residual wage"),
          ("change_wage_ft", "Log mean wage, full-time full-year"),
          ("change_var_lnwage_ft", "Variance of log wages, full-time full-year"),
          ("change_wkwage", "Log mean weekly wage")])]
A2 = [(None, [("change_college_share", "College share"), ("change_grad_share", "Graduate-degree share")])]


def stars(p: float) -> str:
    return ""  # the paper reports no significance stars


def coef(b: float, p: float) -> str:
    s = f"{b:.3f}"
    s = f"-{s[1:]}" if s.startswith("-") else s
    return f"${s}{stars(p)}$"


def body(d: pd.DataFrame, table: str, panels) -> str:
    d = d[d.table.eq(table)].set_index(["outcome", "spec"])
    lines = []
    for i, (title, rows) in enumerate(panels):
        if title:
            if i:
                lines.append(r"\addlinespace")
            lines.append(rf"\multicolumn{{6}}{{@{{}}l}}{{\textit{{{title}}}}} \\")
        for o, label in rows:
            c1, c4 = d.loc[(o, "C1")], d.loc[(o, "C4")]
            assert c1.n == c4.n, o
            lines.append(f"{label} & {coef(c1.b_core, c1.p_core)} & {coef(c1.b_peri, c1.p_peri)} & "
                         f"{coef(c4.b_core, c4.p_core)} & {coef(c4.b_peri, c4.p_peri)} & {int(c4.n):,} \\\\")
            lines.append(f" & ({c1.se_core:.3f}) & ({c1.se_peri:.3f}) & ({c4.se_core:.3f}) & ({c4.se_peri:.3f}) & \\\\")
    return HEAD + "\n".join(lines) + "\n"


def main() -> None:
    d = pd.read_csv(SRC)
    (OUT / "tab_app_alt_outcomes.tex").write_text(body(d, "A1", A1))
    (OUT / "tab_app_composition.tex").write_text(body(d, "A2", A2))
    print((OUT / "tab_app_alt_outcomes.tex").read_text())
    print((OUT / "tab_app_composition.tex").read_text())


if __name__ == "__main__":
    main()
