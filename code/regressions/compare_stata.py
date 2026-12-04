"""Compare the Stata check (output/results/stata_check/, written by code/stata/check.sh) with the Python regressions.

    python3 code/regressions/compare_stata.py

For every results file of code/regressions/regressions.py, each row and column of the Stata check must be in the Python
results (matched on the row labels), with every number within 1e-9 (observation counts exactly); here the two files
have the same rows and columns. The ten table bodies of Tables 2 and 3 must be
identical up to line ends (the Python copies are in output/tables/).
Writes output/results/stata_check/comparison.txt and stops on any difference.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PKG = next(p for p in Path(__file__).resolve().parents if (p / ".package-root").exists())
RES = PKG / "output" / "results"
CHK = RES / "stata_check"
FILES = ["outcomes_table_main", "outcomes_table_fr_main", "outcomes_table_fr_checks_main",
         "quantile_coefficients_main", "gap_p95_p5_main", "avg_exposure_main", "finer16_main",
         "alt_outcomes_main", "models_by_measure"]
TOL = 1e-9


KEYS = {"quantile_coefficients_main": ["profile", "spec", "percentile"]}    # otherwise the text columns


def main() -> None:
    lines, bad = [], []
    for name in FILES:
        py, st = pd.read_csv(RES / f"{name}.csv"), pd.read_csv(CHK / f"{name}.csv")
        # Stata may estimate a subset (a do-file can leave out rows or columns that the paper does not use): every
        # column and row it has must be in the Python results, and every number in them must agree.
        if not set(st.columns) <= set(py.columns):
            bad.append(f"{name}: Stata has columns the Python results lack: {sorted(set(st.columns) - set(py.columns))}")
            continue
        keys = KEYS.get(name, [c for c in st.columns if not pd.api.types.is_numeric_dtype(st[c])])
        num = [c for c in st.columns if c not in keys]
        m = st.merge(py[st.columns], on=keys, how="left", suffixes=("_st", "_py"), indicator=True, validate="1:1")
        if (m._merge != "both").any():
            bad.append(f"{name}: {(m._merge != 'both').sum()} Stata rows have no Python row")
            continue
        a, b = m[[f"{c}_st" for c in num]].to_numpy(float), m[[f"{c}_py" for c in num]].to_numpy(float)
        d = np.nanmax(np.abs(a - b))
        if "n" in num and not (m["n_st"] == m["n_py"]).all():
            bad.append(f"{name}: observation counts differ")
        if not d < TOL or (np.isnan(a) != np.isnan(b)).any():
            bad.append(f"{name}: numbers differ by {d:.2e}")
        cover = "" if st.shape == py.shape else f"   (Stata: {len(st)} of {len(py)} rows, {len(st.columns)} of {len(py.columns)} columns)"
        lines.append(f"{name:34s} {len(st):4d} rows   largest difference {d:.1e}{cover}")
    for stem in ("out", "out_fr"):
        for k in range(1, 6):
            f = f"{stem}_panel{k}.tex"
            py = PKG / "output" / "tables" / f
            py = py if py.exists() else None
            # Stata's file write ends lines with CRLF on Windows and LF elsewhere; compare the text, not the line ends
            same = py is not None and (py.read_bytes().replace(b"\r\n", b"\n")
                                       == (CHK / "tables" / f).read_bytes().replace(b"\r\n", b"\n"))
            lines.append(f"{f:34s} {'identical' if same else 'DIFFERENT'}")
            if not same:
                bad.append(f"{f}: differs from the Stata check" if py else f"{f}: no Python copy")
    report = "\n".join(["Stata check (code/stata/) against the Python regressions (code/regressions/regressions.py)", "",
                        *lines, "", "result: " + ("OK" if not bad else "DIFFERENCES"), *bad]) + "\n"
    (CHK / "comparison.txt").write_text(report)
    print(report, end="")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
