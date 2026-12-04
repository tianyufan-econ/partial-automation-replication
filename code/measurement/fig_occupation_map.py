"""Figures 9, 10, 15 and 16: the map of O*NET occupations, coloured by exposure to technology.

    python3 fig_occupation_map.py

One panel above the other, with the example occupations named in the margins and a line to their disc
(draw, draw_bivariate).

The figures share one map:
  - fig_occupation_map.pdf (Figure 9), past waves: robotics and dedicated
    equipment (pooled) and specialized software; fig_occupation_map_core_periph.pdf
    (Figure 10), their core and peripheral exposure;
  - fig_occupation_map_ai.pdf (Figure 15), AI: AI exposure and prospective AI
    exposure (AI plus the tasks whose main constraint is AI capability, the
    current_plus_capability_tooling_ai flag); fig_occupation_map_ai_both_core_periph.pdf
    (Figure 16), their core and peripheral exposure.

Each O*NET occupation is a disc whose area is proportional to its employment.
Discs are placed so that occupations doing similar work sit close together, and
the same layout is used in every panel of both figures:

  - employment: May 2025 OEWS employment, assigned to O*NET occupations as in
    the exposure builder's Stage 1f (exposure_builder.py, INFLATE on):
    OEWS rows with no O*NET counterpart are redistributed to matched siblings in
    the same broad group, and an OEWS row shared by k O*NET codes is split 1/k.
    The script checks that employment x mean wage reproduces the builder's
    oews_weight (exposure_builder.load_oews_weights);
  - similarity: each occupation's O*NET importance ratings for the 41
    generalized work activities, 35 skills, 52 abilities and 33 knowledge areas,
    standardized and reduced to 20 principal components;
  - layout: UMAP on those components (cosine distance), then a relaxation that
    removes overlaps between discs while keeping each near its UMAP point;
  - colour: the share of the occupation's tasks that the technology can
    perform, weighting tasks by frequency x importance x relevance as in Stage
    1e; for the pooled panel a task is exposed if robotics or dedicated
    equipment can perform it;
  - examples: in each panel, the four most exposed occupations with at least
    100,000 workers, except where chosen by hand (CHOSEN), named in gray in the
    margin; SOC major groups are named in black at their centroids.

The 29 occupations that O*NET has not yet rated on these descriptors are placed next to
the rated occupation closest to them in detailed work activities and job title (unrated()). The layout (positions and employment only) is
cached in data/layout/fig_occupation_map_layout.csv, so the map stays fixed when the exposure
measures change; the published figures use it. Rebuilding the layout (build_layout) needs O*NET's descriptor
files (Work Activities, Skills, Abilities, Knowledge and Occupation Data, in data/raw/onet/), scikit-learn and
umap-learn, none of which the package includes, and UMAP is not reproducible across versions. Exposures are recomputed from the task file on every run.
Needs pandas and openpyxl.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import style

sys.path.insert(0, str(style.CODE))  # exposure_builder.py sits next to this script
import exposure_builder as ax  # noqa: E402

ONET = style.RAW / "onet"
TASKS = style.MEASUREMENT / "data" / "task_measurement.csv"
DESCRIPTORS = ["Work Activities", "Skills", "Abilities", "Knowledge"]
CACHE = style.PKG / "data" / "layout" / "fig_occupation_map_layout.csv"
FLAGS = ["has_rob", "has_equip", "has_soft", "has_ai", "current_plus_capability_tooling_ai"]


def oews_employment(onet_codes: pd.Series) -> pd.DataFrame:
    """Employment per O*NET occupation, the TOT_EMP x afac1 of Stage 1f (exposure_builder.oews_by_onet)."""
    return ax.oews_by_onet(onet_codes)[["onet_soc_code", "employment"]]


def occupation_exposure() -> pd.DataFrame:
    """Stage 1e at the O*NET level: weighted share of tasks exposed to each class."""
    t = ax.load_task_frame()
    flags = pd.read_csv(TASKS, low_memory=False, dtype={"onet_soc_code": str},
                        usecols=["onet_soc_code", "task_number"] + FLAGS)
    t = t.merge(flags, on=["onet_soc_code", "task_number"], how="left", validate="one_to_one")
    assert t[FLAGS].notna().all().all()
    w = t.task_time * t.task_value
    num = t[FLAGS].astype(float).mul(w, axis=0).groupby(t.onet_soc_code).sum()
    num["has_rob_equip"] = ((t.has_rob == 1) | (t.has_equip == 1)).astype(float).mul(w).groupby(
        t.onet_soc_code).sum()
    return num.div(w.groupby(t.onet_soc_code).sum(), axis=0).reset_index()


def descriptor_profiles() -> pd.DataFrame:
    frames = []
    for name in DESCRIPTORS:
        d = pd.read_excel(ONET / f"{name}.xlsx")
        d = d[d["Scale ID"] == "IM"]
        frames.append(d.pivot_table(index="O*NET-SOC Code", columns="Element Name",
                                    values="Data Value").add_prefix(f"{name}: "))
    prof = pd.concat(frames, axis=1).dropna()
    prof.index.name = "onet_soc_code"
    return prof.reset_index()


def build_layout() -> pd.DataFrame:
    expo = occupation_exposure()
    emp = oews_employment(expo.onet_soc_code)
    prof = descriptor_profiles()
    titles = pd.read_excel(ONET / "Occupation Data.xlsx")[["O*NET-SOC Code", "Title"]]
    titles.columns = ["onet_soc_code", "title"]
    df = expo.merge(emp, on="onet_soc_code").merge(titles, on="onet_soc_code", how="left")
    n0 = len(df)
    no_emp = df.employment.isna() | (df.employment <= 0)
    df = df[~no_emp].merge(prof, on="onet_soc_code")
    print(f"{n0} O*NET occupations with tasks; {no_emp.sum()} without OEWS employment; "
          f"{n0 - no_emp.sum() - len(df)} without descriptor ratings; {len(df)} plotted, "
          f"{df.employment.sum() / 1e6:.1f} million workers")

    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    import umap
    cols = [c for c in prof.columns if ":" in c]
    pcs = PCA(n_components=20, random_state=0).fit_transform(StandardScaler().fit_transform(df[cols]))
    xy = umap.UMAP(n_neighbors=15, min_dist=0.5, spread=1.5, metric="cosine",
                   random_state=7).fit_transform(pcs)
    df["ux"], df["uy"] = xy[:, 0], xy[:, 1]
    keep = ["onet_soc_code", "title", "employment", "ux", "uy"]
    df[keep].to_csv(CACHE, index=False)
    return df[keep]


# --- occupations without descriptor ratings ---------------------------------------
# O*NET has tasks for 923 occupations but has not yet rated 29 of them, mostly added in
# the 2019 O*NET-SOC revision, on the descriptors behind the layout. Each is placed next
# to the rated occupation closest to it in detailed work activities (DWAs) and job title:
#   - activities: cosine similarity of the occupations' task-weighted DWA mixes, averaged
#     with that of their intermediate work activities (IWAs), which pool similar DWAs; a
#     task's weight (task_time x task_value) is split over its DWAs;
#   - title: overlap of title words (Jaccard, plurals folded, function words dropped),
#     weighted 0.5, plus 0.1 when the two share an SOC broad occupation.
# The matches are written to output/results/measurement/fig_occupation_map_unrated.csv.
DWA = ONET / "Tasks to DWAs.xlsx"
DWA_REF = ONET / "DWA Reference.xlsx"
TITLE_WEIGHT, BROAD_WEIGHT = 0.5, 0.1
_STOP = {"and", "of", "except", "all", "other", "the", "or", "in", "to", "for"}


def _title_words(title: str) -> set[str]:
    import re
    words = re.findall(r"[a-z]+", title.lower())
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in words} - _STOP


def unrated(lay: pd.DataFrame) -> pd.DataFrame:
    """Occupations with tasks but no descriptor ratings, at the layout point of their closest rated occupation."""
    t = ax.load_task_frame()[["onet_soc_code", "onet_task_id", "task_time", "task_value"]]
    dw = pd.read_excel(DWA)[["O*NET-SOC Code", "Title", "Task ID", "DWA ID"]]
    dw.columns = ["onet_soc_code", "title", "onet_task_id", "dwa"]
    ref = pd.read_excel(DWA_REF)[["DWA ID", "IWA ID"]].rename(columns={"DWA ID": "dwa", "IWA ID": "iwa"})
    x = dw.merge(ref, on="dwa", how="left", validate="many_to_one").merge(
        t, on=["onet_soc_code", "onet_task_id"], how="inner", validate="many_to_one")
    x["w"] = x.task_time * x.task_value / x.groupby(["onet_soc_code", "onet_task_id"]).dwa.transform("size")
    titles = dw.drop_duplicates("onet_soc_code").set_index("onet_soc_code").title

    def unit(level):
        m = x.pivot_table(index="onet_soc_code", columns=level, values="w", aggfunc="sum", fill_value=0)
        return m.div(np.sqrt((m ** 2).sum(1)), axis=0)

    D, I = unit("dwa"), unit("iwa")
    rated = lay.onet_soc_code[lay.onet_soc_code.isin(D.index)].reset_index(drop=True)
    new = sorted(set(t.onet_soc_code) - set(lay.onet_soc_code))
    assert set(new) <= set(D.index), "an unrated occupation has no DWAs"
    act = 0.5 * (D.loc[new] @ D.loc[rated].T) + 0.5 * (I.loc[new] @ I.loc[rated].T)
    words = {c: _title_words(titles[c]) for c in list(rated) + new}
    pos = lay.set_index("onet_soc_code")[["ux", "uy"]]
    span = float(lay.uy.max() - lay.uy.min())
    rows = []
    for k, c in enumerate(new):
        jac = np.array([len(words[c] & words[r]) / len(words[c] | words[r]) for r in rated])
        broad = np.array([r[:6] == c[:6] for r in rated], float)
        score = act.loc[c].to_numpy() + TITLE_WEIGHT * jac + BROAD_WEIGHT * broad
        top = np.argsort(-score)[:3]
        near = rated[top[0]]
        a = 2.39996 * k  # golden-angle offsets, so that two occupations matched to the same one do not coincide
        rows.append({"onet_soc_code": c, "title": titles[c],
                     "ux": pos.at[near, "ux"] + 0.002 * span * np.cos(a),
                     "uy": pos.at[near, "uy"] + 0.002 * span * np.sin(a),
                     **{f"match_{j + 1}": titles[rated[i]] for j, i in enumerate(top)},
                     **{f"score_{j + 1}": round(float(score[i]), 3) for j, i in enumerate(top)}})
    out = pd.DataFrame(rows)
    # employment as for the rest of the map: OEWS split over all occupations with tasks, not over these alone
    emp = oews_employment(pd.Series(sorted(set(t.onet_soc_code))))
    out = out.merge(emp, on="onet_soc_code", how="left", validate="one_to_one")
    assert (out.employment > 0).all()
    out.to_csv(style.RESULTS / "fig_occupation_map_unrated.csv", index=False)
    print(f"{len(out)} occupations without descriptor ratings placed by their closest rated occupation, "
          f"{out.employment.sum() / 1e6:.1f} million workers")
    return out[["onet_soc_code", "title", "employment", "ux", "uy"]]


# --- layout --------------------------------------------------------------------
def relax(xy: np.ndarray, r: np.ndarray, pad: float, iters: int = 600) -> np.ndarray:
    """Push overlapping discs apart, with a weak spring back to the UMAP point."""
    from scipy.spatial import cKDTree
    anchor, p = xy.copy(), xy.copy()
    for it in range(iters):
        pairs = cKDTree(p).query_pairs(2 * r.max() + pad, output_type="ndarray")
        i, j = pairs[:, 0], pairs[:, 1]
        d = p[j] - p[i]
        dist = np.hypot(d[:, 0], d[:, 1]) + 1e-12
        over = r[i] + r[j] + pad - dist
        hit = over > 0
        i, j, d, dist, over = i[hit], j[hit], d[hit], dist[hit], over[hit]
        # the smaller disc moves more
        wi = r[j] ** 2 / (r[i] ** 2 + r[j] ** 2)
        step = (over / dist)[:, None] * d * 0.5
        move = np.zeros_like(p)
        np.add.at(move, i, -step * (2 * wi)[:, None])
        np.add.at(move, j, step * (2 * (1 - wi))[:, None])
        p += move + 0.01 * (anchor - p)
        if not hit.any():
            break
    return p


def place(df: pd.DataFrame, fill: float = 0.42) -> pd.DataFrame:
    """Scale UMAP to a unit-height box and size discs to cover `fill` of its area."""
    xy = df[["ux", "uy"]].to_numpy(float)
    xy = (xy - xy.min(0)) / (xy[:, 1].max() - xy[:, 1].min())
    width = xy[:, 0].max()
    r = np.sqrt(df.employment.to_numpy(float))
    r *= np.sqrt(fill * width / (np.pi * (r ** 2).sum()))
    p = relax(xy, r, pad=0.0025)
    return df.assign(x=p[:, 0], y=p[:, 1], r=r)


# --- figure --------------------------------------------------------------------
# Each figure: output name and its panels (exposure column, title).
FIGS = {
    "fig_occupation_map": [("has_rob_equip", "Robotics and dedicated equipment"),
                           ("has_soft", "Specialized software")],
    "fig_occupation_map_ai": [("has_ai", "AI"),
                              ("current_plus_capability_tooling_ai", "Prospective AI")],
}
N_LABELS = 4
MIN_EMPLOYMENT = 100_000
# Panels whose examples are chosen by hand rather than as the most exposed large
# occupations. For robotics and equipment, the top of the ranking includes
# occupations exposed through technologies that have not diffused much
# (autonomous vehicles, cleaning robots), so the examples are production and
# warehouse occupations instead.
CHOSEN = {"has_rob_equip": [
    "Industrial Truck and Tractor Operators",
    "Molding, Coremaking, and Casting Machine Setters, Operators, and Tenders, Metal and Plastic",
    "Cutting, Punching, and Press Machine Setters, Operators, and Tenders, Metal and Plastic",
    "Packers and Packagers, Hand",
    "Welders, Cutters, Solderers, and Brazers"],
    # For AI, well-known occupations among the most exposed; the very top includes
    # occupations such as exercise trainers whose exposure readers would question.
    "has_ai": ["Paralegals and Legal Assistants", "Graphic Designers",
               "Computer Systems Analysts", "Receptionists and Information Clerks",
               "Radiologists", "Customer Service Representatives"],
    "current_plus_capability_tooling_ai": [
        "Market Research Analysts and Marketing Specialists", "Computer Systems Analysts",
        "Paralegals and Legal Assistants", "Graphic Designers", "Radiologists",
        "Accountants and Auditors"]}
EXAMPLE_INK = "#6E6E76"  # examples in gray, group names in black
# Short names for labelled occupations. The script stops if a new occupation is
# selected, so every label is chosen by hand.
SHORT = {
    "Industrial Truck and Tractor Operators": "Forklift and tractor operators",
    "Light Truck Drivers": "Light truck drivers",
    "Maids and Housekeeping Cleaners": "Maids and housekeepers",
    "Bus Drivers, Transit and Intercity": "Bus drivers",
    "Electrical and Electronic Equipment Assemblers": "Electronics assemblers",
    "Coating, Painting, and Spraying Machine Setters, Operators, and Tenders":
        "Painting machine operators",
    "Stockers and Order Fillers": "Stockers and order fillers",
    "Packaging and Filling Machine Operators and Tenders": "Packaging machine operators",
    "Molding, Coremaking, and Casting Machine Setters, Operators, and Tenders, Metal and Plastic":
        "Molding machine operators",
    "Printing Press Operators": "Printing press operators",
    "Cutting, Punching, and Press Machine Setters, Operators, and Tenders, Metal and Plastic":
        "Press machine operators",
    "Packers and Packagers, Hand": "Hand packers and packagers",
    "Water and Wastewater Treatment Plant and System Operators": "Water treatment operators",
    "Payroll and Timekeeping Clerks": "Payroll clerks",
    "Hotel, Motel, and Resort Desk Clerks": "Hotel desk clerks",
    "Bookkeeping, Accounting, and Auditing Clerks": "Bookkeeping clerks",
    "Medical Secretaries and Administrative Assistants": "Medical secretaries",
    "Cost Estimators": "Cost estimators",
    "Insurance Claims and Policy Processing Clerks": "Insurance claims clerks",
    "Paralegals and Legal Assistants": "Paralegals",
    "Graphic Designers": "Graphic designers",
    "Computer Systems Analysts": "Computer systems analysts",
    "Receptionists and Information Clerks": "Receptionists",
    "Market Research Analysts and Marketing Specialists": "Market research analysts",
    "Radiologists": "Radiologists",
    "Interviewers, Except Eligibility and Loan": "Interviewers",  # labelled under the Claude Fable 5.2 measure
}


# Orientation: SOC major groups that form a compact region of the map, labelled at
# their employment-weighted centroid.
GROUPS = {"11": "Management", "13": "Business and\nfinance", "15": "Computer and\nmath",
          "17": "Engineering", "29": "Health\npractitioners", "35": "Food service",
          "43": "Office and\nadministrative", "47": "Construction", "49": "Repair",
          "51": "Production", "53": "Transportation", "25": "Education"}
# Occupations labelled next to their disc rather than in the margin: offset of the
# label from the disc centre, in layout units.
INLINE: dict[str, tuple[float, float]] = {}
# Vertical nudges of margin labels, in layout units, so a leader line clears
# another labelled disc at the same height.
LABEL_DY = {"Industrial Truck and Tractor Operators": 0.1}
# Nudges for group names that would sit on another name or a labelled disc.
GROUP_SHIFT = {"17": (-0.06, 0.0), "15": (0.04, 0.0), "53": (0.0, -0.06),
               "13": (0.01, -0.026)}
MARGIN = 0.5      # width of the label margins, in layout units
LABEL_GAP = 0.085  # minimum vertical spacing of margin labels


def margin_rows(ys: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Spread label heights so they are at least LABEL_GAP apart, near their targets."""
    order = np.argsort(-ys)
    out = ys.copy()
    prev = hi + LABEL_GAP
    for k in order:
        out[k] = min(ys[k], prev - LABEL_GAP)
        prev = out[k]
    shift = lo - out.min()
    return out + max(shift, 0)


def draw(df: pd.DataFrame, name: str, PANELS: list[tuple[str, str]]) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.collections import PatchCollection
    from matplotlib.colors import LinearSegmentedColormap, PowerNorm
    from matplotlib.patches import Circle

    cmap = LinearSegmentedColormap.from_list(
        "expo", ["#ECECEE", "#B9C4DA", "#5D74A8", "#1A2A5E"])
    norm = PowerNorm(gamma=0.6, vmin=0, vmax=1)
    rm = df.r.max()
    x0, x1 = df.x.min() - rm - MARGIN, df.x.max() + rm + MARGIN
    y0, y1 = df.y.min() - rm, df.y.max() + rm
    ph = 2.05  # panel height in inches; the figure is about 7 inches tall
    pw = ph * (x1 - x0) / (y1 - y0)
    H = len(PANELS) * (ph + 0.25) + 0.6
    fig, axes = plt.subplots(len(PANELS), 1, figsize=(pw, H))
    fig.subplots_adjust(left=0, right=1, top=1 - 0.18 / H, bottom=0.55 / H, hspace=0.1)
    big = df[df.employment >= MIN_EMPLOYMENT]
    mid = (df.x.min() + df.x.max()) / 2
    maj = df.onet_soc_code.str.slice(0, 2)
    for ax_, (flag, title) in zip(axes, PANELS):
        order = df.sort_values(flag)  # exposed discs drawn last
        circles = [Circle((a, b), rr) for a, b, rr in zip(order.x, order.y, order.r)]
        ax_.add_collection(PatchCollection(
            circles, facecolors=cmap(norm(order[flag].to_numpy())),
            edgecolors="white", linewidths=0.12))
        for code, gname in GROUPS.items():
            s = df[maj == code]
            dx, dy = GROUP_SHIFT.get(code, (0.0, 0.0))
            ax_.text(np.average(s.x, weights=s.employment) + dx,
                     np.average(s.y, weights=s.employment) + dy,
                     gname, fontsize=5.5, style="italic", color="black", ha="center", va="center",
                     linespacing=0.9, zorder=4,
                     bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
        top = (df[df.title.isin(CHOSEN[flag])] if flag in CHOSEN
               else big.nlargest(N_LABELS, flag))
        missing = [t for t in top.title if t not in SHORT]
        assert not missing, f"add a short name for: {missing}"
        for side in ("left", "right"):
            s = top[((top.x < mid) == (side == "left")) & ~top.title.isin(INLINE)]
            if s.empty:
                continue
            ys = margin_rows((s.y + s.title.map(LABEL_DY).fillna(0)).to_numpy(float),
                             y0 + 0.03, y1 - 0.03)
            tx = df.x.min() - rm - 0.04 if side == "left" else df.x.max() + rm + 0.04
            for (_, o), ty in zip(s.iterrows(), ys):
                ax_.add_patch(Circle((o.x, o.y), o.r, fill=False, edgecolor="black",
                                     linewidth=0.7, zorder=5))
                ax_.annotate(f"{SHORT[o.title]}, {o[flag]:.2f}",
                             xy=(o.x + (-o.r if side == "left" else o.r), o.y), xytext=(tx, ty),
                             fontsize=6.5, ha="right" if side == "left" else "left", va="center", color=EXAMPLE_INK,
                             zorder=6, arrowprops=dict(arrowstyle="-", lw=0.45, color=EXAMPLE_INK,
                                                       shrinkA=1, shrinkB=0))
        for _, o in top[top.title.isin(INLINE)].iterrows():
            dx, dy = INLINE[o.title]
            ax_.add_patch(Circle((o.x, o.y), o.r, fill=False, edgecolor="black",
                                 linewidth=0.7, zorder=5))
            ax_.annotate(f"{SHORT[o.title]}, {o[flag]:.2f}", xy=(o.x + 0.7 * o.r, o.y + 0.7 * o.r),
                         xytext=(o.x + dx, o.y + dy), fontsize=6.5, ha="left", va="center", color=EXAMPLE_INK,
                         zorder=6, bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"),
                         arrowprops=dict(arrowstyle="-", lw=0.45, color=EXAMPLE_INK,
                                         shrinkA=0, shrinkB=0))
        ax_.set_title(title, fontsize=9, loc="left", fontweight="bold", pad=2)
        ax_.set_xlim(x0, x1)
        ax_.set_ylim(y0, y1)
        ax_.set_aspect("equal")
        ax_.axis("off")
    cax = fig.add_axes([0.3, 0.3 / H, 0.4, 0.08 / H])
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_ticks([0, 0.1, 0.25, 0.5, 0.75, 1])
    cb.ax.tick_params(labelsize=7, length=2)
    cb.outline.set_linewidth(0.4)
    cb.set_label("share of the occupation's tasks the technology can perform", fontsize=7.5)
    out = style.FIGURES / f"{name}.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02,
                metadata={"Title": name,
                          "Subject": f"release {style.RELEASE_ID}; script fig_occupation_map.py"})
    print(f"wrote {out}")


# --- core and peripheral exposure on the map -------------------------------------
# Each figure: output name and its panels (exposure flag, title). Discs are blue where core
# exposure is larger and orange where peripheral exposure is larger (the colours
# of the scatter figures), and the colour is the stronger the larger is the gap
# |C - P|; discs with C = P, mostly unexposed occupations, stay light gray.
BIVARIATE = {
    # two panels, the core/peripheral counterpart of fig_occupation_map
    "fig_occupation_map_core_periph": [("has_rob_equip", "Robotics and dedicated equipment"),
                                       ("has_soft", "Specialized software")],
    "fig_occupation_map_ai_both_core_periph": [("has_ai", "AI"),
                                               ("current_plus_capability_tooling_ai", "Prospective AI")],
}
# The core and peripheral colours of the scatter figures (style.CORE, style.PERIPHERAL).
BLUE = np.array([int(style.CORE[i:i + 2], 16) / 255 for i in (1, 3, 5)])
RED = np.array([int(style.PERIPHERAL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
CAP = 0.6      # gap |C - P| at which the colour reaches full strength
GAMMA = 0.75   # < 1 makes low exposure visible
BASE = np.array([0.925, 0.925, 0.933])  # unexposed discs, as in the other maps
# Labelled occupations, as in the scatter figures (fig_core_periph_onet.py). Light
# truck drivers are left out of robotics: their exposure comes from autonomous
# vehicles, which have not diffused.
BIV_LABELS = {
    "has_rob_equip": [
        "Industrial Truck and Tractor Operators",
        "Laborers and Freight, Stock, and Material Movers, Hand",
        "Packers and Packagers, Hand", "Dishwashers", "Fast Food and Counter Workers",
        "Laundry and Dry-Cleaning Workers", "Welders, Cutters, Solderers, and Brazers"],
    "has_soft": [
        "Cost Estimators", "Cashiers", "Computer User Support Specialists",
        "Bookkeeping, Accounting, and Auditing Clerks", "Medical Assistants",
        "Shipping, Receiving, and Inventory Clerks"],
    "has_any_automation": [
        "Industrial Truck and Tractor Operators", "Cost Estimators", "Cashiers",
        "Bookkeeping, Accounting, and Auditing Clerks", "General and Operations Managers",
        "Shipping, Receiving, and Inventory Clerks"],
    "has_ai": [
        "Software Developers", "Customer Service Representatives",
        "Paralegals and Legal Assistants", "Graphic Designers",
        "Bookkeeping, Accounting, and Auditing Clerks", "Management Analysts",
        "Financial Managers", "Radiologists"],
    "current_plus_capability_tooling_ai": [
        "Software Developers", "Customer Service Representatives",
        "Paralegals and Legal Assistants", "Graphic Designers",
        "Bookkeeping, Accounting, and Auditing Clerks", "Cashiers", "Radiologists", "Lawyers"]}
SHORT.update({"Welders, Cutters, Solderers, and Brazers": "Welders",
              "Software Developers": "Software developers",
              "Customer Service Representatives": "Customer service representatives",
              "Cashiers": "Cashiers",
              "Laborers and Freight, Stock, and Material Movers, Hand": "Freight and stock laborers",
              "Dishwashers": "Dishwashers",
              "Fast Food and Counter Workers": "Fast food workers",
              "Postal Service Mail Carriers": "Mail carriers",
              "Laundry and Dry-Cleaning Workers": "Laundry workers",
              "Computer User Support Specialists": "Computer support specialists",
              "Medical Assistants": "Medical assistants",
              "General and Operations Managers": "General managers",
              "Shipping, Receiving, and Inventory Clerks": "Shipping clerks",
              "Management Analysts": "Management analysts",
              "Accountants and Auditors": "Accountants and auditors",
              "Lawyers": "Lawyers",
              "Financial Managers": "Financial managers"})


def core_periph(flags: list[str]) -> pd.DataFrame:
    """Core and peripheral exposure per O*NET occupation.

    C = 2 sum(w d c) / sum(w), P = 2 sum(w d (1 - c)) / sum(w), with w the Stage 1e
    task weight (task_time x task_value) and c the release coreness index
    (K - rank) / (K - 1). The coreness column of load_task_frame is an older
    ranking, so the release column is used.
    """
    t = ax.load_task_frame()[["onet_soc_code", "task_number", "task_time", "task_value"]]
    raw = sorted({x for f in flags for x in (["has_rob", "has_equip"] if f == "has_rob_equip" else [f])})
    rel = pd.read_csv(TASKS, low_memory=False, dtype={"onet_soc_code": str},
                      usecols=["onet_soc_code", "task_number", "coreness"] + raw)
    t = t.merge(rel, on=["onet_soc_code", "task_number"], how="left", validate="one_to_one")
    assert t[["coreness"] + raw].notna().all().all()
    if "has_rob_equip" in flags:
        t["has_rob_equip"] = ((t.has_rob == 1) | (t.has_equip == 1)).astype(float)
    w = t.task_time * t.task_value
    g = t.onet_soc_code
    out = pd.DataFrame(index=w.groupby(g).sum().index)
    for f in flags:
        d = t[f].astype(float)
        out[f"C_{f}"] = 2 * (w * d * t.coreness).groupby(g).sum() / w.groupby(g).sum()
        out[f"P_{f}"] = 2 * (w * d * (1 - t.coreness)).groupby(g).sum() / w.groupby(g).sum()
        # (C + P) / 2 is the weighted share of exposed tasks
        share = (w * d).groupby(g).sum() / w.groupby(g).sum()
        assert np.allclose((out[f"C_{f}"] + out[f"P_{f}"]) / 2, share)
    return out.reset_index()


def tint(c: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Blue where C > P, orange where P > C, fading to gray as |C - P| falls.

    Blue and orange are complements, so mixing them gives gray; each disc takes
    the colour of the larger side instead, as in the scatter figures."""
    gap = np.asarray(c, float) - np.asarray(p, float)
    col = np.where((gap >= 0)[:, None], BLUE, RED)
    s = np.clip(np.abs(gap) / CAP, 0, 1)[:, None] ** GAMMA
    return BASE + s * (col - BASE)


def draw_bivariate(df: pd.DataFrame, name: str, panels: list[tuple[str, str]]) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.collections import PatchCollection
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle

    rm = df.r.max()
    x0, x1 = df.x.min() - rm - MARGIN, df.x.max() + rm + MARGIN
    y0, y1 = df.y.min() - rm, df.y.max() + rm
    n = len(panels)
    ph = 3.0 if n == 1 else 2.05  # as fig_occupation_map when stacked
    pw = ph * (x1 - x0) / (y1 - y0)
    H = n * (ph + 0.25) + 0.3
    fig = plt.figure(figsize=(pw, H))
    maj = df.onet_soc_code.str.slice(0, 2)
    mid = (df.x.min() + df.x.max()) / 2
    for k, (flag, title) in enumerate(panels):
        ax_ = fig.add_axes([0, (0.3 + (n - 1 - k) * (ph + 0.25)) / H, 1, ph / H])
        C, P = df[f"C_{flag}"].to_numpy(), df[f"P_{flag}"].to_numpy()
        order = np.argsort(C + P)  # exposed discs drawn last
        d = df.iloc[order]
        ax_.add_collection(PatchCollection(
            [Circle((a, b), rr) for a, b, rr in zip(d.x, d.y, d.r)],
            facecolors=tint(C[order], P[order]), edgecolors="white", linewidths=0.12))
        for code, gname in GROUPS.items():
            s = df[maj == code]
            dx, dy = GROUP_SHIFT.get(code, (0.0, 0.0))
            ax_.text(np.average(s.x, weights=s.employment) + dx,
                     np.average(s.y, weights=s.employment) + dy,
                     gname, fontsize=5.5, style="italic", color="black", ha="center", va="center",
                     linespacing=0.9, zorder=4,
                     bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
        top = df[df.title.isin(BIV_LABELS[flag])]
        assert len(top) == len(BIV_LABELS[flag]), "a labelled title is not in the layout"
        for side in ("left", "right"):
            s = top[(top.x < mid) == (side == "left")]
            if s.empty:
                continue
            ys = margin_rows(s.y.to_numpy(float), y0 + 0.03, y1 - 0.03)
            tx = df.x.min() - rm - 0.04 if side == "left" else df.x.max() + rm + 0.04
            for (_, o), ty in zip(s.iterrows(), ys):
                ax_.add_patch(Circle((o.x, o.y), o.r, fill=False, edgecolor="black",
                                     linewidth=0.7, zorder=5))
                ax_.annotate(f"{SHORT[o.title]}, {o[f'C_{flag}']:.2f} / {o[f'P_{flag}']:.2f}",
                             xy=(o.x + (-o.r if side == "left" else o.r), o.y), xytext=(tx, ty),
                             fontsize=6.5, ha="right" if side == "left" else "left", va="center",
                             color=EXAMPLE_INK, zorder=6,
                             arrowprops=dict(arrowstyle="-", lw=0.45, color=EXAMPLE_INK,
                                             shrinkA=1, shrinkB=0))
        ax_.set_title(title, fontsize=9, loc="left", fontweight="bold", pad=2)
        ax_.set_xlim(x0, x1)
        ax_.set_ylim(y0, y1)
        ax_.set_aspect("equal")
        ax_.axis("off")
    handles = [Line2D([], [], marker="o", ls="", markersize=6, markerfacecolor=c,
                      markeredgecolor="none", label=l)
               for c, l in [(BLUE, "Core exposure"), (RED, "Peripheral exposure")]]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2,
               fontsize=7.5, frameon=False, handletextpad=0.3, columnspacing=1.5)
    out = style.FIGURES / f"{name}.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02,
                metadata={"Title": name,
                          "Subject": f"release {style.RELEASE_ID}; script fig_occupation_map.py"})
    plt.close(fig)
    print(f"wrote {out}")


def main() -> None:
    """Figures 9, 10, 15 and 16 of the paper."""
    lay = (pd.read_csv(CACHE, dtype={"onet_soc_code": str}) if CACHE.exists() else build_layout())
    lay = lay[["onet_soc_code", "title", "employment", "ux", "uy"]]
    lay = pd.concat([lay, unrated(lay)], ignore_index=True)
    df = lay.merge(occupation_exposure(), on="onet_soc_code", how="left", validate="one_to_one")
    assert df.has_rob_equip.notna().all()
    flags = sorted({f for panels in BIVARIATE.values() for f, _ in panels})
    df = df.merge(core_periph(flags), on="onet_soc_code", how="left", validate="one_to_one")
    df = place(df)
    for name, panels in FIGS.items():
        draw(df, name, panels)
    for name, panels in BIVARIATE.items():
        draw_bivariate(df, name, panels)


if __name__ == "__main__":
    main()
