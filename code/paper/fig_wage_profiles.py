"""Figures 13 and 14: changes in wages along the distribution within occupations.

    python3 fig_wage_profiles.py

For each percentile q = 5, 10, ..., 95 of an occupation's wage distribution, the coefficients on core and peripheral
exposure, entered jointly, from the regression of the change in the log hourly wage at q between the 1980 Census and the
pooled 2017-19 ACS, across 306 occupations weighted by 1980 wage earners (code/regressions/regressions.py, read from
output/results/quantile_coefficients_main.csv).
  Figure 13: no covariates (specification C1), with 95 percent confidence intervals from robust standard errors:
             output/figures/fig_wage_profiles_levels_core.pdf and _peripheral.pdf.
  Figure 14: the same profile and the profiles with the controls added one block at a time (C2 to C4):
             output/figures/fig_wage_profiles_controls_core.pdf and _peripheral.pdf.
Plot style: code/measurement/style.py.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

import sys

from _paths import FIGURES, RESULTS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "measurement"))
import style  # noqa: E402

SOURCE = RESULTS / "quantile_coefficients_main.csv"
PANELS = [("core", style.CORE), ("peri", style.PERIPHERAL)]
# profile -> (y limits, y ticks, y label, file stem). "lev": change in the log wage at the percentile itself.
PROFILES = {
    # levels: no common axis, so the tilt of each profile is visible; the two panels have
    # different vertical scales, set per panel in LEV_AXES.
    "lev": (None, None, "Coefficient, change in log wage", "fig_wage_profiles_levels"),
}
LEV_AXES = {"core": (-0.7, 0.2), "peri": (-0.2, 0.7)}   # equal spans; the peripheral 5th percentile is near -0.18
BASE = "C1"   # baseline specification: no covariates
# Every panel has the same size and margins and is saved uncropped, so the core and peripheral
# panels, shown side by side, have their axes at the same height and scale.
FIGSIZE = (3.0, 2.4)
MARGINS = dict(left=0.21, right=0.975, bottom=0.185, top=0.97)


def own_axis(term: str) -> tuple[tuple[float, float], list[float]]:
    """The panel's fixed limits from LEV_AXES, with ticks at the multiples of 0.2 inside them."""
    lo, hi = LEV_AXES[term]
    ticks = [round(0.2 * k, 1) for k in range(math.ceil(lo / 0.2 - 1e-9), math.floor(hi / 0.2 + 1e-9) + 1)]
    return (lo, hi), ticks


def profile(d: pd.DataFrame, term: str, prof: str) -> pd.DataFrame:
    p = d[["percentile", f"b_{term}", f"se_{term}"]].rename(columns={f"b_{term}": "b", f"se_{term}": "se"})
    assert len(p) == 19
    p = p.sort_values("percentile").reset_index(drop=True)
    p["lo"] = p.b - 1.96 * p.se
    p["hi"] = p.b + 1.96 * p.se
    return p


def main() -> None:
    style.FIGURES = FIGURES
    d0 = pd.read_csv(SOURCE)
    for prof, (ylim, yticks, ylabel, stem) in PROFILES.items():
        d = d0[(d0.profile == prof) & (d0.spec == BASE)]
        if ylim is not None:
            lo = min(profile(d, t, prof).lo.min() for t, _ in PANELS)
            hi = max(profile(d, t, prof).hi.max() for t, _ in PANELS)
            assert ylim[0] <= lo and hi <= ylim[1], (prof, lo, hi)
        for term, colour in PANELS:
            p = profile(d, term, prof)
            pylim, pyticks = own_axis(term) if ylim is None else (ylim, yticks)
            fig, ax = plt.subplots(figsize=FIGSIZE)
            fig.subplots_adjust(**MARGINS)
            ax.axhline(0, color=style.GREY, linewidth=0.6)
            ax.fill_between(p.percentile, p.lo, p.hi, color=colour, alpha=0.18, linewidth=0)
            ax.plot(p.percentile, p.b, color=colour, linewidth=1.4, marker="o", markersize=2.4)
            ax.set_xlim(3, 97)
            ax.set_ylim(*pylim)
            ax.set_xticks([10, 30, 50, 70, 90])
            ax.set_yticks(pyticks)
            ax.set_xlabel("Wage percentile")
            ax.set_ylabel(ylabel)
            # The math minus of newpxmath is lost in matplotlib's usetex output; use an en dash.
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"--{abs(v):.1f}" if v < -1e-12 else f"{v:.1f}"))
            name = "core" if term == "core" else "peripheral"
            style.save_figure(fig, f"{stem}_{name}", [SOURCE], tight=False)
    robustness(d0)


# Robustness to controls, in levels: Figure 13 (the baseline levels profile, same size, colour and
# markers) without the confidence bands, plus the other control sets in grey, from no covariates
# (C1) upward, as in the columns of Table 2. Labels sit inside the plot, in the empty
# corner above the lines, so the figure keeps Figure 13's shape; each is joined to its line by a
# thin leader.
SPECS = [("C1", "No controls"),
         ("C2", "+ Sectoral demand"),
         ("C3", "+ Trade"),
         ("C4", "+ Mfg., high-skill serv.")]
MERGE_TOL = 0.0125  # lines closer than this at every percentile get one label
# Per panel: which side of the plot holds the labels, and for each label group (keyed by the
# group's last spec) the label's height and the percentile where its leader meets the line.
# Labels are stacked longest first, so leaders run away from the labels below them.
LABELS = {
    "core": ("right", {"C3": (0.08, 45), "C4": (0.02, 55), "C1": (-0.04, 75)}),
    "peri": ("left", {"C3": (0.54, 60), "C4": (0.48, 50), "C1": (0.42, 35)}),
}


def robustness(d0: pd.DataFrame) -> None:
    for term, colour in PANELS:
        ylim = LEV_AXES[term]
        fig, ax = plt.subplots(figsize=FIGSIZE)
        fig.subplots_adjust(**MARGINS)
        ax.axhline(0, color=style.GREY, linewidth=0.6)
        ys = {}
        for spec, _ in SPECS:
            p = d0[(d0.profile == "lev") & (d0.spec == spec)].sort_values("percentile")
            assert len(p) == 19 and p[f"b_{term}"].between(*ylim).all(), (term, spec)
            ys[spec] = pd.Series(p[f"b_{term}"].to_numpy(), index=p.percentile.to_numpy())
            if spec == BASE:
                ax.plot(ys[spec].index, ys[spec], color=colour, linewidth=1.4, marker="o",
                        markersize=2.4, zorder=3)
            else:
                ax.plot(ys[spec].index, ys[spec], color=style.GREY, linewidth=0.9, alpha=0.75, zorder=2)
        # A line that never strays more than MERGE_TOL from the previous one shares its label
        # (adding trade to sectoral demand moves no coefficient by more than 0.012).
        groups = []   # [last spec, label, specs]
        for spec, label in SPECS:
            if groups and BASE not in (spec, groups[-1][0]) and (ys[spec] - ys[groups[-1][0]]).abs().max() < MERGE_TOL:
                groups[-1] = [spec, groups[-1][1] + ", " + label, groups[-1][2] + [spec]]
            else:
                groups.append([spec, label, [spec]])
        ax.set_xlim(3, 97)
        ax.set_ylim(*ylim)
        side, place = LABELS[term]
        assert sorted(place) == sorted(g[0] for g in groups), (term, groups)
        fig.canvas.draw()
        inv = ax.transData.inverted()
        for key, label, specs in groups:
            c = colour if key == BASE else style.GREY
            yl, xa = place[key]
            ya = sum(ys[s][xa] for s in specs) / len(specs)
            t = ax.text(6 if side == "left" else 94, yl, label, fontsize=6, color=c, va="center",
                        ha=side)
            bb = t.get_window_extent(fig.canvas.get_renderer())
            (x0, _), (x1, _) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
            xs = x1 + 1 if side == "left" else x0 - 1
            ax.plot([xs, xa], [yl, ya], color=c, linewidth=0.4, zorder=1)
        ax.set_xticks([10, 30, 50, 70, 90])
        ax.set_yticks(own_axis(term)[1])
        ax.set_xlabel("Wage percentile")
        ax.set_ylabel("Coefficient, change in log wage")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"--{abs(v):.1f}" if v < -1e-12 else f"{v:.1f}"))
        name = "core" if term == "core" else "peripheral"
        style.save_figure(fig, f"fig_wage_profiles_controls_{name}", [SOURCE], tight=False)


if __name__ == "__main__":
    main()
