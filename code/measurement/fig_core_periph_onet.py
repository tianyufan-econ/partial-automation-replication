"""Figures 11 and 17: core against peripheral exposure across detailed O*NET occupations, five technologies.

Purpose
    Every marker is one of the 923 detailed O*NET-SOC occupations of the
    baseline measure, before any aggregation to occ1990dd, so the figure shows the
    raw spread of core and peripheral exposure. One single-panel figure per
    technology (Figure 11: robeq and soft; Figure 17: ai and ai_prospective; past is
    not in the paper):

        fig_core_periph_onet_robeq           robotics and dedicated equipment (pooled)
        fig_core_periph_onet_soft            specialized software
        fig_core_periph_onet_past            all past waves (robotics, equipment, software)
        fig_core_periph_onet_ai              current AI
        fig_core_periph_onet_ai_prospective  prospective AI

Inputs
    - the release's task file, style.MEASUREMENT/data/task_measurement.csv: the
      technology flags and the coreness of each task;
    - task weights and OEWS employment from the exposure builder,
      exposure_builder.py (this folder), through
      fig_occupation_map.oews_employment;
    - the revised crosswalk (onet_crosswalk.py), used only for the checks below;
    - the released occ1990dd exposure files, style.MEASUREMENT/data/
      occupation_exposure{,_current_ai,_current_plus_capability_tooling_ai}_oews.csv,
      used only for the checks.

Definitions
    For occupation j with K_j tasks, task x has coreness
        c_j(x) = (K_j - rank_j(x)) / (K_j - 1),
    the release's `coreness` column (the script checks the formula). Task weight
        omega_j(x) = task_time x task_value       (Stage 1b of the builder),
    and with d_j(x) = 1 if the technology can perform task x,
        C_j = 2 sum_x omega d c / sum_x omega,
        P_j = 2 sum_x omega d (1 - c) / sum_x omega       (Stage 1d-1e),
    so C_j + P_j = 2 x the weighted share of exposed tasks. A task is exposed to
        robotics and equipment  if has_rob or has_equip;
        software                if has_soft;
        past waves              if has_any_automation (checked equal to rob | equip | soft);
        current AI              if has_ai;
        prospective AI          if current_plus_capability_tooling_ai (current AI plus
                                the tasks whose binding constraint is AI capability).
    Marker area is proportional to May 2025 OEWS employment assigned to the O*NET
    occupation as in Stage 1f (INFLATE on; fig_occupation_map.oews_employment, which
    asserts that employment x mean wage reproduces the builder's oews_weight).

Checks (the script stops if one fails)
    - release coreness equals (K_j - rank)/(K_j - 1), and K_j is the task count;
    - has_any_automation equals has_rob | has_equip | has_soft task by task;
    - aggregating these O*NET C_j, P_j to occ1990dd_18 with the Stage-2 weights
      (oews_weight x afac2, the revised crosswalk) reproduces the released inner_core_wp and
      inner_peri_wp for past waves, current AI and prospective AI, to 1e-12;
    - the same aggregation equals ExposureBuilder.build (on the revised crosswalk, with the
      release coreness, as tab_val_existing.by_class does) for all five technologies.

Conventions
    x = core exposure, y = peripheral exposure, same axes in every figure; dashed
    45-degree line C_j = P_j; blue if C_j > P_j, orange if P_j > C_j, grey if equal
    (in practice, no exposed task); large markers drawn first. Named occupations
    are circled and labelled in gray, as the examples of the occupation map; the
    choice is in LABELS below and is meant to be edited by hand. Welders (51-4121)
    are labelled in the robotics and equipment figure, as in the occupation map. Each figure is a separate PDF in output/figures/
    (style.FIGURES, as fig_occupation_map.py), written by
    style.save_figure. Run from this folder: python fig_core_periph_onet.py.
"""
from __future__ import annotations

import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

import style

import fig_occupation_map as omap  # noqa: E402  (also puts code/measurement on the path)

ax_build = omap.ax
import onet_crosswalk  # noqa: E402

TASKS = style.MEASUREMENT / "data" / "task_measurement.csv"
OCC = "occ1990dd_18"
EXAMPLE_INK = omap.EXAMPLE_INK

# (output file, exposure measure, released occ1990dd file or None)
FIGS = [
    ("fig_core_periph_onet_robeq", "has_rob_equip", None),
    ("fig_core_periph_onet_soft", "has_soft", None),
    ("fig_core_periph_onet_past", "has_any_automation",
     style.MEASUREMENT / "data" / "occupation_exposure_oews.csv"),
    ("fig_core_periph_onet_ai", "has_ai",
     style.MEASUREMENT / "data" / "occupation_exposure_current_ai_oews.csv"),
    ("fig_core_periph_onet_ai_prospective", "current_plus_capability_tooling_ai",
     style.MEASUREMENT / "data" / "occupation_exposure_current_plus_capability_tooling_ai_oews.csv"),
]
FLAGS = ["has_rob", "has_equip", "has_soft", "has_any_automation", "has_ai",
         "current_plus_capability_tooling_ai"]

# Labelled occupations, per figure: O*NET-SOC code -> (label, label position in data units,
# horizontal alignment). Chosen by hand: large, familiar occupations on both sides of the
# 45-degree line, kept the same across figures where the occupation is informative there.
# Avoided: exercise trainers and similar AI outliers.
# Labels sit next to their disc in the empty parts of the square, placed so that no leader
# crosses another leader or label; a leader leaves its label from the point of the label's box
# nearest the disc (see draw).
LABELS = {
    "has_rob_equip": {
        "53-7051.00": ("Forklift\noperators", (1.08, 0.86), "left"),
        "53-3033.00": ("Light truck drivers", (0.02, 0.74), "left"),
        "53-7062.00": ("Freight and\nstock laborers", (0.97, 0.24), "left"),
        "35-9021.00": ("Dishwashers", (0.68, 0.32), "left"),
        "35-3023.00": ("Fast food workers", (0.45, 0.62), "center"),
        "43-5052.00": ("Mail carriers", (0.62, 0.06), "left"),
        "51-6011.00": ("Laundry workers", (0.33, 0.98), "center"),
        "51-4121.00": ("Welders", (0.62, 0.50), "left"),
    },
    "has_soft": {
        "13-1051.00": ("Cost estimators", (1.33, 0.05), "right"),
        "41-2011.00": ("Cashiers", (0.45, 0.06), "left"),
        "15-1232.00": ("Computer support\nspecialists", (0.92, 0.58), "left"),
        "43-3031.00": ("Bookkeeping\nclerks", (0.72, 1.22), "left"),
        "31-9092.00": ("Medical assistants", (0.02, 0.90), "left"),
        "53-3033.00": ("Light truck drivers", (0.62, 0.30), "left"),
    },
    "has_any_automation": {
        "53-7051.00": ("Forklift operators", (1.10, 0.38), "center"),
        "13-1051.00": ("Cost estimators", (1.15, 0.10), "center"),
        "41-2011.00": ("Cashiers", (0.80, 0.09), "center"),
        "53-3033.00": ("Light truck drivers", (1.18, 1.00), "center"),
        "43-3031.00": ("Bookkeeping clerks", (0.75, 1.25), "center"),
        "11-1021.00": ("General managers", (0.02, 1.06), "left"),
        "43-5071.00": ("Shipping clerks", (0.22, 0.90), "left"),
    },
    "has_ai": {
        "15-1252.00": ("Software developers", (0.72, 0.05), "left"),
        "43-4051.00": ("Customer service\nrepresentatives", (0.80, 0.72), "left"),
        "23-2011.00": ("Paralegals", (1.00, 0.28), "left"),
        "27-1024.00": ("Graphic designers", (1.10, 0.50), "left"),
        "43-3031.00": ("Bookkeeping clerks", (0.16, 0.71), "left"),
        "13-1111.00": ("Management analysts", (0.02, 0.95), "left"),
        "11-3031.00": ("Financial managers", (0.08, 0.83), "left"),
        "29-1224.00": ("Radiologists", (0.80, 0.14), "left"),
    },
    "current_plus_capability_tooling_ai": {
        "15-1252.00": ("Software developers", (1.08, 0.20), "left"),
        "43-4051.00": ("Customer service\nrepresentatives", (1.02, 0.92), "left"),
        "23-2011.00": ("Paralegals", (1.28, 0.45), "left"),
        "27-1024.00": ("Graphic\ndesigners", (1.28, 0.72), "left"),
        "43-3031.00": ("Bookkeeping clerks", (0.10, 0.98), "left"),
        "41-2011.00": ("Cashiers", (0.46, 0.62), "center"),
        "29-1224.00": ("Radiologists", (0.90, 0.10), "left"),
    },
}

LABEL_FS = 6.3  # labels of the named occupations, in points
LIM = 1.62  # AI and prospective AI; prospective AI reaches C_j = 1.58 (judicial law clerks)
# Past waves end at 1.37, with ticks up to 1.25: robotics and equipment reach C_j = 1.30
# (forklift operators) and software 1.23 (cost estimators).
LIMS = {"has_rob_equip": 1.37, "has_soft": 1.37, "has_any_automation": 1.37}
SMAX = 260.0  # marker area, in points^2, of the largest occupation (retail salespersons)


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


def onet_measures() -> pd.DataFrame:
    """C_j and P_j for each figure's measure, by O*NET occupation, with title and employment."""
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

    # Check: aggregate to occ1990dd_18 with the Stage-2 weights (the revised crosswalk).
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

    emp = omap.oews_employment(pd.Series(on.index)).set_index("onet_soc_code").employment
    on["emp"] = emp
    assert on.emp.notna().all() and (on.emp > 0).all(), "O*NET occupation without employment"
    return on


TOL = 1e-12   # core and peripheral exposure closer than this are equal (floating-point ties)

def report(on: pd.DataFrame, f: str) -> None:
    c, p, w = on[f"{f}_C"], on[f"{f}_P"], on.emp
    tie = np.isclose(c, p, rtol=0, atol=TOL)
    groups = {"C>P": (c > p) & ~tie, "P>C": (p > c) & ~tie, "C=P": tie}
    parts = [f"{k} {int(s.sum())} ({100 * w[s].sum() / w.sum():.1f}% of employment)"
             for k, s in groups.items()]
    zero = (c == 0) & (p == 0)
    print(f"{f}: {len(on)} occupations; " + "; ".join(parts)
          + f"; of which no exposed task {int(zero.sum())} ({100 * w[zero].sum() / w.sum():.1f}%)")


def draw(on: pd.DataFrame, f: str):
    c, p = on[f"{f}_C"].to_numpy(), on[f"{f}_P"].to_numpy()
    w = on.emp.to_numpy(float)
    lim = LIMS.get(f, LIM)
    assert c.max() < lim and p.max() < lim, (f, c.max(), p.max())
    size = SMAX * w / w.max()  # area proportional to employment
    tie = np.isclose(c, p, rtol=0, atol=TOL)
    colour = np.where(tie, style.GREY, np.where(c > p, style.CORE, style.PERIPHERAL))
    order = np.argsort(-w)  # large markers first, so small ones stay visible

    fig, ax = plt.subplots(figsize=(3.25, 3.25))
    fig.subplots_adjust(left=0.2, right=0.98, bottom=0.16, top=0.98)
    ax.plot([0, lim], [0, lim], ls=(0, (4, 3)), lw=0.7, color=style.GREY, zorder=1)
    ax.scatter(c[order], p[order], s=size[order], c=colour[order], alpha=0.5, linewidths=0.3,
               edgecolors="white", zorder=2)
    codes = on.index.to_numpy()
    for code, (label, (tx, ty), ha) in LABELS[f].items():
        k = np.flatnonzero(codes == code)
        assert len(k) == 1, f"label code not plotted: {code}"
        k = k[0]
        ax.scatter([c[k]], [p[k]], s=size[k] + 14, facecolors="none", edgecolors=style.INK,
                   linewidths=0.7, zorder=3)
        # The leader leaves the label from the point of its box nearest the disc.
        probe = ax.text(tx, ty, label, ha=ha, va="center", fontsize=LABEL_FS, linespacing=1.0)
        bb = probe.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted())
        probe.remove()
        rx = float(np.clip((c[k] - bb.x0) / bb.width, 0, 1))
        ry = float(np.clip((p[k] - bb.y0) / bb.height, 0, 1))
        relpos = ((0, ry) if c[k] < bb.x0 else (1, ry) if c[k] > bb.x1 else
                  (rx, 0) if p[k] < bb.y0 else (rx, 1))
        ax.annotate(label, xy=(c[k], p[k]), xytext=(tx, ty), ha=ha, va="center", fontsize=LABEL_FS,
                    color=EXAMPLE_INK, zorder=4, linespacing=1.0,
                    bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none", alpha=0.75),
                    arrowprops=dict(arrowstyle="-", lw=0.45, color=EXAMPLE_INK,
                                    shrinkA=1, shrinkB=3, relpos=relpos))
    tx, ty = (1.44, 1.50) if lim == LIM else (lim - 0.27, lim - 0.21)  # inside the smaller square
    ax.text(tx, ty, "$C_j = P_j$", rotation=45, rotation_mode="anchor",
            ha="center", va="bottom", fontsize=8, color=style.GREY)

    ticks = np.arange(0, lim - 0.1 + 1e-9, 0.25)
    ax.set(xlim=(0, lim), ylim=(0, lim), xticks=ticks, yticks=ticks, aspect="equal")
    ax.set_xticklabels([f"{t:.2f}" for t in ticks])
    ax.set_yticklabels([f"{t:.2f}" for t in ticks])
    ax.set_xlabel("Core exposure, $C_j$")
    ax.set_ylabel("Peripheral exposure, $P_j$")
    for sp in ax.spines.values():  # keep the axes visible over the discs on C_j = 0 or P_j = 0
        sp.set_zorder(5)
    handles = [Line2D([], [], ls="", marker="o", ms=5, mfc=col, mec="none", alpha=0.7, label=lab)
               for col, lab in [(style.CORE, r"$C_j > P_j$"), (style.PERIPHERAL, r"$P_j > C_j$"),
                                (style.GREY, r"$C_j = P_j$")]]
    ax.legend(handles=handles, loc="upper left", handletextpad=0.1, borderaxespad=0.3,
              labelspacing=0.35, fontsize=8)
    return fig


def main() -> None:
    on = onet_measures()
    print(f"{len(on)} O*NET occupations, {on.emp.sum() / 1e6:.1f} million workers")
    for name, f, released in FIGS:
        if name == "fig_core_periph_onet_past":   # computed and checked, not drawn: not in the paper
            continue
        report(on, f)
        for code in LABELS[f]:
            print(f"    {on.at[code, 'title'][:50]:50s} C={on.at[code, f + '_C']:.2f} "
                  f"P={on.at[code, f + '_P']:.2f}")
        sources = [TASKS] + ([released] if released is not None else [])
        style.save_figure(draw(on, f), name, sources)


if __name__ == "__main__":
    main()
