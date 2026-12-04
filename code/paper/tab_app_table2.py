"""Appendix Tables A12 (sixteen cells) and A15 (average exposure), in Table 2's layout.

    python3 tab_app_table2.py

Reads output/results/finer16_main.csv (code/stata/finer16.do) and avg_exposure_main.csv (avg_exposure.do) and writes the
table bodies output/tables/tab_app_finer16.tex and tab_app_avgexp.tex; columns (1) to (4) are specifications C1 to
C4. Check first: the same code on output/results/outcomes_table_main.csv reproduces Table 2's five panel files
(output/tables/out_panel1-5.tex) exactly.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from _paths import RESULTS, TABLES, head

RES = RESULTS
OUT = TABLES
HEAD = head("tab_app_table2.py")
SPECS = ["C1", "C2", "C3", "C4"]
PANELS = [("A", "occ_var", "change_var_lnwage", "Change in the variance of log wages, occupations"),
          ("B", "grp", "change_var_lnwage", "Change in the variance of log wages, occupation-group cells"),
          ("C", "grp", "change_wage", "Change in the log mean wage, occupation-group cells"),
          ("D", "grp", "change_cell_p75", "Change in the log 75th-percentile wage, occupation-group cells"),
          ("E", "grp", "change_occ_pop", "Change in log employment, occupation-group cells")]


def stars(p: float) -> str:
    return ""  # the paper reports no significance stars


def coef(b: float, p: float) -> str:
    s = f"{b:.3f}"
    s = f"-{s[1:]}" if s.startswith("-") else s
    return f"${s}{stars(p)}$"


def panel_rows(rows: pd.DataFrame, terms) -> list[str]:
    """rows: the four specifications of one outcome; terms: [(column stem, label)]."""
    r = rows.set_index("spec").loc[SPECS]
    out = []
    for stem, label in terms:
        out.append(f"{label} & " + " & ".join(coef(x[f"b_{stem}"], x[f"p_{stem}"]) for _, x in r.iterrows()) + r" \\")
        out.append(" & " + " & ".join(f"({x[f'se_{stem}']:.3f})" for _, x in r.iterrows()) + r" \\")
    out.append("Observations & " + " & ".join(f"{int(x.n):,}" for _, x in r.iterrows()) + r" \\")
    return out


def body(d: pd.DataFrame, panels, terms, sub=None, title=lambda t: t) -> str:
    lines = []
    for i, (letter, lev, y, ttl) in enumerate(panels):
        if i:
            lines.append(r"\addlinespace")
        lines.append(rf"\multicolumn{{5}}{{@{{}}l}}{{\textit{{Panel {letter}. {title(ttl)}}}}} \\")
        rows = d[(d.outcome == y) & (d.panel == (sub(lev) if sub else lev))] if "panel" in d else d[d.outcome == y]
        assert len(rows) == 4, (letter, y, len(rows))
        lines += panel_rows(rows, terms)
    return HEAD + "\n".join(lines) + "\n"


CORE_PERI = [("core", "Core exposure"), ("peri", "Peripheral exposure")]


def check_table2() -> None:
    d = pd.read_csv(RES / "outcomes_table_main.csv")
    for k, (letter, lev, y, _) in enumerate(PANELS, 1):
        mine = panel_rows(d[(d.panel == lev) & (d.outcome == y)], CORE_PERI)
        ref = [l.rstrip() for l in (OUT / f"out_panel{k}.tex").read_text().splitlines()
               if l.strip() and not l.startswith("%")]
        assert mine == ref, (letter, mine, ref)
    print("check: Table 2's five panel files reproduced exactly")


def main() -> None:
    check_table2()
    f16 = pd.read_csv(RES / "finer16_main.csv")
    (OUT / "tab_app_finer16.tex").write_text(
        body(f16, PANELS[1:], CORE_PERI, title=lambda t: t.replace("occupation-group cells", "16 cells")))
    av = pd.read_csv(RES / "avg_exposure_main.csv")
    (OUT / "tab_app_avgexp.tex").write_text(
        body(av, PANELS, [("avg", "Average exposure")], sub=lambda lev: "occ" if lev == "occ_var" else lev))
    for f in ["tab_app_finer16.tex", "tab_app_avgexp.tex"]:
        print(f, len((OUT / f).read_text().splitlines()), "lines")


if __name__ == "__main__":
    main()
