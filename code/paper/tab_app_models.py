"""Appendix Tables B8 (agreement between models) and B14 (main results across models).

    python3 tab_app_models.py

One column (B8) or one row (B14) per model, the baseline first (code/baseline.py): Claude Fable 5.2 (baseline), Claude
Opus 5.5, GPT-6.2 Sol, GPT-6 Astra. Every comparison is of a model with the baseline.
  B8: task-level agreement with the baseline, from output/results/measurement/agreement_all_pairs.csv
      (code/measurement/agreement_all.py): the median within-occupation rank correlation of coreness; for each
      technology flag, the share of tasks exposed, the share coded as the baseline does and the correlation of codes.
  B14: column (4) of Table 2 with each model's own coreness and technology measure, from output/results/models_by_measure.csv
      (code/regressions/regressions.py), with the correlation of each model's core and peripheral exposure with the baseline's
      across the 306 occupations, weighted by 1980 wage earners.
Writes output/tables/tab_app_model_agreement.tex and tab_app_model_results.tex (table bodies).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from _paths import MEASUREMENT, PKG, RESULTS, TABLES, head

sys.path.insert(0, str(PKG / "code"))
import baseline  # noqa: E402

OUT = TABLES
AGREE = MEASUREMENT / "agreement_all_pairs.csv"
MODELS = RESULTS / "models_by_measure.csv"
HEAD = head("tab_app_models.py")
BASE = baseline.key()
# (label in agreement_all_pairs.csv, version in models_by_measure.csv, row label)
MODELS_ORDER = [(BASE, "baseline", f"{baseline.LABEL} (baseline)")] + [
    (baseline.key(m), f"both_{m}", baseline.LABELS[m]) for m in baseline.ALTERNATIVES]
FLAGS = [("rob_equip", "Robotics or equipment"), ("has_soft", "Software"), ("has_any_automation", "Past automation"),
         ("has_ai", "AI"), ("prospective_ai", "Prospective AI")]
OUTCOMES = [("occ_var", "change_var_lnwage"), ("grp", "change_var_lnwage"), ("grp", "change_wage"),
            ("grp", "change_cell_p75"), ("grp", "change_occ_pop")]
DASH = "--"


def f2(x: float) -> str:
    s = f"{x:.2f}"
    return f"$-${s[1:]}" if s.startswith("-") else s


def agreement() -> str:
    a = pd.read_csv(AGREE)
    a = a[a.a.eq(BASE)].set_index(["b", "measure"])
    others = [m for m, _, _ in MODELS_ORDER[1:]]
    assert all((m, "coreness_rank") in a.index for m in others), "a model is not compared with the baseline"

    def get(model, measure, col):
        return f2(a.loc[(model, measure), col]) if (model, measure) in a.index else DASH

    def share(model, measure):
        if model == BASE:  # the baseline's share, from any pair it is in
            pairs = [m for m in others if (m, measure) in a.index]
            return f2(a.loc[(pairs[0], measure), "share_a"])
        return get(model, measure, "share_b")

    rows = [r"\multicolumn{5}{@{}l}{\textit{Panel A. Coreness ranking}} \\",
            "Median rank correlation within occupations & " + " & ".join([""] + [get(m, "coreness_rank", "median") for m in others])
            + r" \\"]
    for title, fn in [("Panel B. Share of tasks exposed", lambda m, f: share(m, f)),
                      ("Panel C. Share of tasks coded alike with the baseline",
                       lambda m, f: "" if m == BASE else get(m, f, "share_alike")),
                      ("Panel D. Correlation with the baseline across tasks",
                       lambda m, f: "" if m == BASE else get(m, f, "corr"))]:
        rows += [r"\addlinespace", rf"\multicolumn{{5}}{{@{{}}l}}{{\textit{{{title}}}}} \\"]
        for f, label in FLAGS:
            rows.append(f"{label} & " + " & ".join(fn(m, f) for m, _, _ in MODELS_ORDER) + r" \\")
    return HEAD + "\n".join(rows) + "\n"


def stars(p: float) -> str:
    return ""  # the paper reports no significance stars


def coef(b: float, p: float) -> str:
    s = f"{b:.3f}"
    s = f"-{s[1:]}" if s.startswith("-") else s
    return f"${s}{stars(p)}$"


def results() -> str:
    d = pd.read_csv(MODELS).set_index(["version", "panel", "outcome"])
    rows = []
    for side, title in [("core", "Panel A. Core exposure"), ("peri", "Panel B. Peripheral exposure")]:
        if rows:
            rows.append(r"\addlinespace")
        rows.append(rf"\multicolumn{{7}}{{@{{}}l}}{{\textit{{{title}}}}} \\")
        for _, key, label in MODELS_ORDER:
            if not all((key, p, o) in d.index for p, o in OUTCOMES):
                rows.append(f"{label} & " + " & ".join([DASH] * 6) + r" \\")
                continue
            cells = [d.loc[(key, p, o)] for p, o in OUTCOMES]
            rows.append(f"{label} & {f2(cells[0][f'corr_{side}'])} & "
                        + " & ".join(coef(c[f'b_{side}'], c[f'p_{side}']) for c in cells) + r" \\")
            rows.append(" & & " + " & ".join(f"({c[f'se_{side}']:.3f})" for c in cells) + r" \\")
    return HEAD + "\n".join(rows) + "\n"


def main() -> None:
    (OUT / "tab_app_model_agreement.tex").write_text(agreement())
    (OUT / "tab_app_model_results.tex").write_text(results())
    print((OUT / "tab_app_model_agreement.tex").read_text())
    print((OUT / "tab_app_model_results.tex").read_text())


if __name__ == "__main__":
    main()
