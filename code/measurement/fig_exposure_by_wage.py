"""Figures 12 and 18: core and peripheral exposure by occupational wage percentile, five technologies.

Purpose
    The analogue, for core and peripheral exposure, of Webb (2020)'s figures of
    exposure by occupational wage percentile. Detailed O*NET occupations are
    ranked by their mean wage, and core and peripheral exposure are plotted as
    smooth functions of that rank. The figures show where in the wage
    distribution each technology reaches the core of jobs and where only their
    periphery. One single-panel figure per technology (Figure 12: robeq and soft;
    Figure 18: ai and ai_prospective; past is not in the paper):

        fig_wage_exposure_robeq           robotics and dedicated equipment (pooled)
        fig_wage_exposure_soft            specialized software
        fig_wage_exposure_past            all past waves (robotics, equipment, software)
        fig_wage_exposure_ai              current AI
        fig_wage_exposure_ai_prospective  prospective AI

Inputs
    - the release's task file, style.MEASUREMENT/data/task_measurement.csv: the
      technology flags and the coreness of each task;
    - task weights (task_time, task_value) from the exposure builder,
      exposure_builder.py (this folder);
    - OEWS May 2025 national file, data/raw/oews/
      national_M2025_dl.xlsx, the file the builder's Stage 1f reads: employment
      (through fig_occupation_map.oews_employment) and mean wages;
    - the revised crosswalk (onet_crosswalk.py) and the released occ1990dd exposure
      files, style.MEASUREMENT/data/occupation_exposure*_oews.csv, used only for
      the checks.

Definitions
    Unit: the 923 detailed O*NET-SOC occupations of the release, with no
    aggregation to occ1990dd.

    Exposure. For occupation j with K_j tasks, task x has coreness
        c_j(x) = (K_j - rank_j(x)) / (K_j - 1),
    the release's `coreness` column (the script checks the formula). Task weight
    omega_j(x) = task_time x task_value (Stage 1b), and with d_j(x) = 1 if the
    technology can perform task x,
        C_j = 2 sum_x omega d c / sum_x omega,
        P_j = 2 sum_x omega d (1 - c) / sum_x omega       (Stages 1d-1e),
    so (C_j + P_j)/2 is the weighted share of exposed tasks, plotted as the
    dashed grey "average" curve. A task is exposed to
        robotics and equipment  if has_rob or has_equip;
        software                if has_soft;
        past waves              if has_any_automation (checked equal to rob | equip | soft);
        current AI              if has_ai;
        prospective AI          if current_plus_capability_tooling_ai.

    Employment: May 2025 OEWS TOT_EMP assigned to O*NET occupations as in Stage
    1f (INFLATE on: OEWS rows with no O*NET counterpart are redistributed to
    matched siblings in the same broad group; an OEWS row shared by k O*NET codes
    is split 1/k; the builder's hand-set totals for 11-1031 and 45-3031).

    Mean wage: the OEWS annual mean wage A_MEAN of the occupation's OEWS SOC code,
    with the builder's O*NET-to-OEWS mapping (first six digits of the O*NET code,
    remapped to the OEWS broad or combined code where OEWS publishes only the
    aggregate; exposure_builder._onet_soc6_oews). O*NET codes that share
    an OEWS code share its wage. Where OEWS publishes only an hourly mean (A_MEAN
    "*", performers paid by the hour), the wage is H_MEAN x 2080. OEWS top-codes
    wage percentiles ("#"), not means; the May 2025 means contain no "#" (the
    highest is about $500,000) and the script stops if one appears. Occupations
    with no published mean (the two hand-set codes above, legislators and fishing
    workers) are left out; the script prints how many and their employment.
    Unlike Stage 1f, missing wages are not imputed, since an imputed wage would
    place an occupation at an arbitrary rank.

    Wage percentile: the employment-weighted percentile of the occupation's mean
    wage, 0-100, i.e. the share of workers in occupations paid less, plus half of
    the occupation's own employment (midpoint rule). Occupations with the same
    wage (those sharing an OEWS code) form one tie group and get the group's
    midpoint. The x axis is therefore the percentile of workers ranked by their
    occupation's mean wage, as in Webb (2020).

    Smoothing: employment-weighted local linear regression of C_j (and P_j, and
    the average) on the wage percentile, with a Gaussian kernel of standard
    deviation BANDWIDTH = 10 percentile points, evaluated on a grid of 0-100.
    Weights are employment x kernel, so the curve estimates the mean exposure
    of workers at each point of the wage distribution. Ten points removes the
    wiggles that single large occupations put in a narrower curve (6 points
    left several bumps of 0.05-0.10) while keeping the broad shape; the console
    also reports peaks with twice the bandwidth. Near 0 and 100 the local
    linear fit extrapolates from one side, so values at the very edges are less
    reliable than in the interior. Behind the curves, faint markers are
    employment-weighted means in 20 bins of five percentile points; they are
    noisy because a few very large occupations dominate some bins.

Checks (the script stops if one fails)
    - release coreness equals (K_j - rank)/(K_j - 1), and K_j is the task count;
    - has_any_automation equals has_rob | has_equip | has_soft task by task;
    - aggregating these O*NET C_j, P_j to occ1990dd_18 with the Stage-2 weights
      (oews_weight x afac2, the revised crosswalk) equals ExposureBuilder.build (with the
      release coreness) for all five technologies, and the released
      inner_core_wp, inner_peri_wp for past waves, current AI and prospective AI,
      to 1e-12;
    - employment-weighted percentiles run within (0, 100) and the bins hold
      five percent of employment each, up to tie groups.

Outputs
    Five PDFs in output/figures/ (style.FIGURES, as
    fig_occupation_map.py), written by style.save_figure. The console reports
    coverage and, for each figure, the smoothed curves at selected percentiles,
    their peaks and where core and peripheral exposure cross.

Conventions
    Core exposure blue (style.CORE), peripheral orange (style.PERIPHERAL),
    average dashed grey; x axis "Occupational wage percentile", y axis
    "Exposure". The y axis is common to the five figures (0 to YMAX), so levels
    can be compared across technologies. Run from this folder:
    python fig_exposure_by_wage.py.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style

import fig_occupation_map as omap  # noqa: E402  (also puts code/measurement on the path)

ax_build = omap.ax
import onet_crosswalk  # noqa: E402

TASKS = style.MEASUREMENT / "data" / "task_measurement.csv"
OEWS = ax_build.DS / "national_M2025_dl.xlsx"
OCC = "occ1990dd_18"

# (output file, exposure measure, released occ1990dd file or None)
FIGS = [
    ("fig_wage_exposure_robeq", "has_rob_equip", None),
    ("fig_wage_exposure_soft", "has_soft", None),
    ("fig_wage_exposure_past", "has_any_automation",
     style.MEASUREMENT / "data" / "occupation_exposure_oews.csv"),
    ("fig_wage_exposure_ai", "has_ai",
     style.MEASUREMENT / "data" / "occupation_exposure_current_ai_oews.csv"),
    ("fig_wage_exposure_ai_prospective", "current_plus_capability_tooling_ai",
     style.MEASUREMENT / "data" / "occupation_exposure_current_plus_capability_tooling_ai_oews.csv"),
]
FLAGS = ["has_rob", "has_equip", "has_soft", "has_any_automation", "has_ai",
         "current_plus_capability_tooling_ai"]

BANDWIDTH = 10.0  # Gaussian kernel s.d., in percentile points
N_BINS = 20
HOURS = 2080      # annualizing factor for hourly-only OEWS means
YMAX = 0.8        # common y range, 0 to YMAX
GRID = np.linspace(0, 100, 201)
# Legend corner, away from the curves and binned means; AI exposure rises with the wage.
LEGEND = {"has_ai": "upper left", "current_plus_capability_tooling_ai": "upper left"}


# --- exposure ----------------------------------------------------------------------
def task_frame(builder) -> pd.DataFrame:
    """Release flags and coreness on the builder's task rows (with task_time, task_value)."""
    t = pd.read_csv(TASKS, low_memory=False, dtype={"onet_soc_code": str},
                    usecols=["onet_soc_code", "task_number", "job_title", "coreness", "n_tasks",
                             "coreness_rank"] + FLAGS)
    t = builder.tasks[["onet_soc_code", "task_number", "task_time", "task_value"]].merge(
        t, on=["onet_soc_code", "task_number"], how="left", validate="one_to_one")
    assert len(t) == 18796 and t[["coreness"] + FLAGS].notna().all().all()
    k = t.groupby("onet_soc_code").task_number.transform("size")
    assert (t.n_tasks == k).all(), "n_tasks is not the task count"
    gap = np.abs(t.coreness - (k - t.coreness_rank) / (k - 1)).max()
    assert gap < 1e-9, f"coreness is not (K-rank)/(K-1): {gap}"
    pooled = (t.has_rob == 1) | (t.has_equip == 1) | (t.has_soft == 1)
    n_diff = int(((t.has_any_automation == 1) != pooled).sum())
    assert n_diff == 0, f"has_any_automation differs from rob|equip|soft on {n_diff} tasks"
    t["has_rob_equip"] = ((t.has_rob == 1) | (t.has_equip == 1)).astype(float)
    print(f"checks: coreness = (K-rank)/(K-1) to {gap:.1e}; "
          "has_any_automation = has_rob | has_equip | has_soft on every task")
    return t


def onet_exposure() -> pd.DataFrame:
    """C_j and P_j by O*NET occupation for each measure, checked against the builder."""
    builder = onet_crosswalk.use_revised(ax_build.ExposureBuilder())
    t = task_frame(builder)
    w = t.task_time * t.task_value
    parts = {"_w": w}
    for _, f, _ in FIGS:
        d = t[f].astype(float)
        parts[f"{f}_C"] = 2 * d * t.coreness * w
        parts[f"{f}_P"] = 2 * d * (1 - t.coreness) * w
    g = pd.DataFrame(parts).groupby(t.onet_soc_code).sum()
    on = pd.DataFrame({c: g[c] / g._w for c in g.columns if c != "_w"})
    assert len(on) == 923
    on["title"] = t.groupby("onet_soc_code").job_title.first()

    # Check: aggregated to occ1990dd_18 with the Stage-2 weights, these are the builder's numbers.
    m = builder.cw.merge(on.reset_index(), on="onet_soc_code", how="inner")
    m = m.merge(builder.oews, on="onet_soc_code", how="left")
    m["w2"] = m.oews_weight * m.afac2
    m = m[m.w2.notna() & (m.w2 > 0)]
    for _, f, released in FIGS:
        agg = m.groupby(OCC).apply(lambda s: pd.Series({
            "C": np.average(s[f"{f}_C"], weights=s.w2),
            "P": np.average(s[f"{f}_P"], weights=s.w2)}))
        b = builder.build(t[f], coreness=t.coreness).set_index(OCC)
        assert len(b) == len(agg)
        gap_b = max(np.abs(agg.C - b.inner_core_wp.reindex(agg.index)).max(),
                    np.abs(agg.P - b.inner_peri_wp.reindex(agg.index)).max())
        assert gap_b < 1e-12, (f, "builder", gap_b)
        msg = f"checks: {f}: {len(agg)} occ1990dd, matches ExposureBuilder to {gap_b:.1e}"
        if released is not None:
            ship = pd.read_csv(released).set_index(OCC)
            assert set(ship.index) <= set(agg.index)
            gap_r = max(np.abs(ship.inner_core_wp - agg.C.reindex(ship.index)).max(),
                        np.abs(ship.inner_peri_wp - agg.P.reindex(ship.index)).max())
            assert gap_r < 1e-12, (f, "release", gap_r)
            msg += f", release ({len(ship)} occupations) to {gap_r:.1e}"
        print(msg)
    return on


# --- wages and wage rank -----------------------------------------------------------
def mean_wage(onet_codes: pd.Index) -> pd.Series:
    """OEWS May 2025 annual mean wage of each O*NET occupation's OEWS code (NaN if none)."""
    oews = pd.read_excel(OEWS, sheet_name="national_M2025_dl")
    oews = oews[oews.O_GROUP == "detailed"].drop_duplicates("OCC_CODE").set_index("OCC_CODE")
    for c in ("A_MEAN", "H_MEAN"):
        n_top = int((oews[c].astype(str).str.strip() == "#").sum())
        assert n_top == 0, f"{n_top} top-coded {c} values; set them to the OEWS cap"
    annual = pd.to_numeric(oews.A_MEAN, errors="coerce")
    hourly = pd.to_numeric(oews.H_MEAN, errors="coerce") * HOURS
    wage = annual.fillna(hourly)
    soc = pd.Series(ax_build._onet_soc6_oews(pd.Series(onet_codes)).to_numpy(), index=onet_codes)
    out = soc.map(wage)
    n_hourly = int(soc.map(annual.isna() & hourly.notna()).fillna(False).sum())
    print(f"wages: {n_hourly} O*NET occupations with an hourly mean only (H_MEAN x {HOURS})")
    return out


def wage_percentile(wage: np.ndarray, emp: np.ndarray) -> np.ndarray:
    """Employment-weighted midpoint percentile, 0-100; equal wages share one value."""
    d = pd.DataFrame({"wage": wage, "emp": emp})
    grp = d.groupby("wage").emp.sum().sort_index()
    below = grp.cumsum() - grp
    mid = 100 * (below + 0.5 * grp) / grp.sum()
    return d.wage.map(mid).to_numpy()


# --- smoothing ---------------------------------------------------------------------
def local_linear(x: np.ndarray, y: np.ndarray, w: np.ndarray, grid: np.ndarray, h: float) -> np.ndarray:
    """Weighted local linear regression with a Gaussian kernel of s.d. h."""
    out = np.empty(len(grid))
    for i, g in enumerate(grid):
        k = w * np.exp(-0.5 * ((x - g) / h) ** 2)
        dx = x - g
        s0, s1, s2 = k.sum(), (k * dx).sum(), (k * dx * dx).sum()
        t0, t1 = (k * y).sum(), (k * dx * y).sum()
        out[i] = (s2 * t0 - s1 * t1) / (s0 * s2 - s1 * s1)
    return out


def binned(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> pd.DataFrame:
    b = np.minimum((x // (100 / N_BINS)).astype(int), N_BINS - 1)
    d = pd.DataFrame({"b": b, "x": x * w, "y": y * w, "w": w}).groupby("b").sum()
    return pd.DataFrame({"x": d.x / d.w, "y": d.y / d.w, "share": d.w / d.w.sum()})


def crossings(grid: np.ndarray, c: np.ndarray, p: np.ndarray) -> list[float]:
    s = np.sign(c - p)
    idx = np.where(s[:-1] * s[1:] < 0)[0]
    out = []
    for i in idx:
        d0, d1 = (c - p)[i], (c - p)[i + 1]
        out.append(grid[i] + (grid[i + 1] - grid[i]) * d0 / (d0 - d1))
    return out


def report(name: str, grid: np.ndarray, curves: dict, wide: dict) -> None:
    c, p, a = curves["C"], curves["P"], curves["A"]
    at = [10, 25, 50, 75, 90]
    ix = [int(np.argmin(np.abs(grid - q))) for q in at]
    print(f"{name}:")
    print("    percentile   " + "  ".join(f"{q:>5d}" for q in at))
    for lab, v in (("core", c), ("peripheral", p), ("average", a)):
        print(f"    {lab:<12} " + "  ".join(f"{v[i]:5.3f}" for i in ix))
    for lab, v in (("core", c), ("peripheral", p)):
        i = int(np.argmax(v))
        j = int(np.argmax(wide[lab]))
        print(f"    {lab} peaks at p{grid[i]:.1f} ({v[i]:.3f}); with bandwidth "
              f"{2 * BANDWIDTH:.0f}, at p{grid[j]:.1f}")
    xs = crossings(grid, c, p)
    lead = "core" if c[0] > p[0] else "peripheral"
    print(f"    {lead} above at p0; curves cross at "
          + (", ".join(f"p{v:.1f}" for v in xs) if xs else "no point"))


# --- figure ------------------------------------------------------------------------
def draw(name: str, f: str, x, C, P, w) -> None:
    curves = {"C": local_linear(x, C, w, GRID, BANDWIDTH),
              "P": local_linear(x, P, w, GRID, BANDWIDTH),
              "A": local_linear(x, (C + P) / 2, w, GRID, BANDWIDTH)}
    wide = {"core": local_linear(x, C, w, GRID, 2 * BANDWIDTH),
            "peripheral": local_linear(x, P, w, GRID, 2 * BANDWIDTH)}
    report(name, GRID, curves, wide)
    assert max(curves["C"].max(), curves["P"].max()) < YMAX, (name, "raise YMAX")

    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    for y, colour in ((C, style.CORE), (P, style.PERIPHERAL)):
        bn = binned(x, y, w)
        assert bn.y.max() < YMAX, (name, "binned mean above YMAX")
        ax.scatter(bn.x, bn.y, s=9, color=colour, alpha=0.35, linewidths=0, zorder=2)
    ax.plot(GRID, curves["A"], color=style.GREY, linewidth=1.0, linestyle=(0, (3, 2)),
            zorder=3, label="Average")
    ax.plot(GRID, curves["P"], color=style.PERIPHERAL, linewidth=1.6, zorder=4, label="Peripheral")
    ax.plot(GRID, curves["C"], color=style.CORE, linewidth=1.6, zorder=5, label="Core")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, YMAX)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Occupational wage percentile")
    ax.set_ylabel("Exposure")
    h, lab = ax.get_legend_handles_labels()
    order = [lab.index(s) for s in ("Core", "Peripheral", "Average")]
    ax.legend([h[i] for i in order], [lab[i] for i in order], loc=LEGEND.get(f, "upper right"),
              handlelength=1.8, borderaxespad=0.2)
    style.save_figure(fig, name, [TASKS, OEWS])


def main() -> None:
    on = onet_exposure()
    on["emp"] = omap.oews_employment(pd.Series(on.index)).set_index("onet_soc_code").employment
    assert on.emp.notna().all() and (on.emp > 0).all(), "O*NET occupation without employment"
    on["wage"] = mean_wage(on.index)
    miss = on.wage.isna()
    print(f"coverage: {int((~miss).sum())} of {len(on)} O*NET occupations have a mean wage, "
          f"{100 * on.emp[~miss].sum() / on.emp.sum():.2f}% of {on.emp.sum() / 1e6:.1f} million workers; "
          f"left out: " + "; ".join(f"{c} {t} ({e:,.0f})" for c, t, e in
                                    zip(on.index[miss], on.title[miss], on.emp[miss])))
    d = on[~miss].copy()
    d["pct"] = wage_percentile(d.wage.to_numpy(), d.emp.to_numpy())
    assert d.pct.between(0, 100, inclusive="neither").all()
    share = binned(d.pct.to_numpy(), d.pct.to_numpy(), d.emp.to_numpy()).share
    print(f"bins: {len(share)} with employment shares {share.min():.3f}-{share.max():.3f}; "
          f"{d.wage.nunique()} distinct wages among {len(d)} occupations")
    for name, f, _ in FIGS:
        if name == "fig_wage_exposure_past":   # computed and checked, not drawn: not in the paper
            continue
        draw(name, f, d.pct.to_numpy(), d[f"{f}_C"].to_numpy(), d[f"{f}_P"].to_numpy(),
             d.emp.to_numpy(float))


if __name__ == "__main__":
    main()
