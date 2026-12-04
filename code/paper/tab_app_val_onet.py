"""Appendix Table A6: coreness and task characteristics.

    python3 tab_app_val_onet.py

Starts from output/results/measurement/tab_val_onet_ratings.tex (code/measurement/val_onet_table.py: coreness against
O*NET's importance, relevance and frequency ratings, its core label and the exposure flags), relabels "Non-AI
automation" "Past automation", and drops the share-positive column and the exposure panel, which the paper does not
show. Writes output/tables/tab_app_val_onet_ratings.tex.

The paper's Table A6 has a further panel with Autor and Thompson's task-level expertise measure, which was shared with
the authors privately and is not part of this package; that panel is not reproduced here.
"""
from __future__ import annotations

from _paths import MEASUREMENT, TABLES, head

SRC = MEASUREMENT / "tab_val_onet_ratings.tex"
OUT = TABLES / "tab_app_val_onet_ratings.tex"
def num(x: float) -> str:  # style.num(x, 2)
    s = f"{x:.2f}"
    return f"$-${s[1:]}" if s.startswith("-") else s


def drop_share_positive(body: str) -> str:
    """Remove the fourth column, the share of occupations with a positive within-occupation correlation."""
    reps = [(r"\begin{tabular}{@{}lccccc@{}}", r"\begin{tabular}{@{}lcccc@{}}"),
            (r" & \multicolumn{3}{c}{Association with coreness} & & \\", r" & \multicolumn{2}{c}{Association with coreness} & & \\"),
            (r"\cmidrule(lr){2-4}", r"\cmidrule(lr){2-3}")]
    for a, b in reps:
        assert body.count(a) == 1, a
        body = body.replace(a, b)
    body = body.replace(r"\multicolumn{6}{@{}l}", r"\multicolumn{5}{@{}l}")
    out = []
    for line in body.splitlines():
        cells = line.removesuffix(r" \\").split(" & ")
        if line.endswith(r"\\") and len(cells) == 6 and "multicolumn" not in line:
            del cells[3]
            line = " & ".join(cells) + r" \\"
        out.append(line)
    return "\n".join(out) + "\n"


def main() -> None:
    body = "\n".join(l for l in SRC.read_text().splitlines() if not l.startswith("%")) + "\n"
    body = body.replace("Non-AI automation", "Past automation")
    i = body.index(r"\addlinespace" + "\n" + r"\multicolumn{6}{@{}l}{\textit{Panel C. Exposure to technology}}")
    body = body[:i] + body[body.index(r"\bottomrule"):]   # the paper drops the exposure panel
    body = drop_share_positive(body)
    OUT.write_text(head("tab_app_val_onet.py") + "% Source: output/results/measurement/tab_val_onet_ratings.tex; \"Non-AI automation\"\n"
                   "% relabelled \"Past automation\"; the share-positive column and the exposure panel dropped.\n" + body)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
