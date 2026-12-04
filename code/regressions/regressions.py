"""Every regression of the paper: Tables 2 and 3, the wage profiles (Figures 13, 14) and Tables A9, A12-A15.

    python3 code/regressions/regressions.py

Reads data/panel/occ_level.dta, occ_group.dta, occ_group16.dta, data/exposure/occ_exposure_models.dta and
output/results/full_automation_screen.csv (the full-automation list and the occupations named in the prompt's examples,
named_example, written from measure/full_automation/examples_named.csv by the exposure step). Writes

  output/results/outcomes_table_main.csv            Table 2
  output/results/outcomes_table_fr_main.csv         Table 3
  output/results/outcomes_table_fr_checks_main.csv  Table 3 under three variants of the full-automation list (appendix)
  output/results/quantile_coefficients_main.csv     the wage profiles (Figures 13, 14)
  output/results/gap_p95_p5_main.csv                the 95th-minus-5th-percentile gap quoted with Figure 13
  output/results/avg_exposure_main.csv              Table A15
  output/results/finer16_main.csv                   Table A12
  output/results/alt_outcomes_main.csv              Tables A13 (rows A1) and A14 (rows A2)
  output/results/models_by_measure.csv                      Table A9
  output/tables/out_panel1-5.tex              the bodies of Table 2's five panels
  output/tables/out_fr_panel1-5.tex           the bodies of Table 3's five panels

Two estimators, as in the Stata do-files of code/stata/ (which run the same regressions as a check: run_all.sh stata):

  occupations  WLS weighted by 1980 wage earners (ipums_pop_1980), robust (HC1) standard errors, normal p-values
               (Stata: reg ... [aw = ipums_pop_1980], vce(robust))
  cells        WLS weighted by the cell's 1980 wage earners, cells with ipums_pop_1980 > 0, group fixed effects
               (4 groups, 16 in finer16), standard errors clustered by occupation with the small-sample factor
               (N-1)/(N-K) x G/(G-1), K counting the fixed effects, and t p-values on G-1 degrees of freedom
               (Stata: reghdfe ... [aw = ipums_pop_1980], absorb(mg) vce(cluster occ1990dd_18))

Columns C1-C4 add occupation-level controls: (1) none; (2) the sectoral demand shifter; (3) + Chinese import
competition; (4) + 1980 manufacturing and high-skill-service shares. The specifications are documented in the header
of each do-file named below.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

PKG = next(p for p in Path(__file__).resolve().parents if (p / ".package-root").exists())
RES = PKG / "output" / "results"
TAB = PKG / "output" / "tables"
W = "ipums_pop_1980"
CL = "occ1990dd_18"

C = {
    "C1": [],
    "C2": ["icoh_bea21_vadded_87_16"],
    "C3": ["icoh_bea21_vadded_87_16", "trade_shock_1980"],
    "C4": ["icoh_bea21_vadded_87_16", "trade_shock_1980", "ipums_sector_manufacturing_1980",
           "high_skill_service_1980"],
}
CP = {"inner_core_wp": "core", "inner_peri_wp": "peri"}            # regressor -> suffix of b_, se_, p_
AV = {"avg_exposure_wp": "avg"}
FR = {"fr": "fr", "core_p": "core", "peri_p": "peri"}
CELL_OUTCOMES = ["change_var_lnwage", "change_wage", "change_cell_p75", "change_occ_pop"]


def occ_reg(df: pd.DataFrame, y: str, xs: dict, ctl: list) -> tuple[dict, float, int]:
    """Occupation-level WLS, HC1 standard errors, normal p-values."""
    d = df[[y, *xs, *ctl, W]].dropna()
    X = sm.add_constant(d[[*xs, *ctl]], has_constant="add")
    m = sm.WLS(d[y], X, weights=d[W]).fit(cov_type="HC1")
    out = {}
    for x, t in xs.items():
        b, se = m.params[x], m.bse[x]
        out |= {f"b_{t}": b, f"se_{t}": se, f"p_{t}": 2 * stats.norm.sf(abs(b / se))}
    return out, m.rsquared, int(m.nobs)


def cell_reg(df: pd.DataFrame, y: str, xs: dict, ctl: list) -> tuple[dict, float, int]:
    """Cell-level WLS with group fixed effects, standard errors clustered by occupation, t p-values on G-1."""
    d = df.loc[df[W] > 0, [y, *xs, *ctl, W, "mgroup", CL]].dropna().reset_index(drop=True)
    X = pd.concat([d[[*xs, *ctl]], pd.get_dummies(d["mgroup"], prefix="fe", dtype=float)], axis=1)
    m = sm.WLS(d[y], X, weights=d[W]).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(d[CL])[0], "use_correction": True})
    df_r = d[CL].nunique() - 1
    out = {}
    for x, t in xs.items():
        b, se = m.params[x], m.bse[x]
        out |= {f"b_{t}": b, f"se_{t}": se, f"p_{t}": 2 * stats.t.sf(abs(b / se), df_r)}
    return out, m.rsquared, int(m.nobs)


def num(x: float) -> str:
    return f"{x:.3f}"


def write_panel(path: Path, d: pd.DataFrame, terms: list[tuple[str, str]], obs_width: str = "") -> None:
    """One table panel body: b and (se) rows per term, then Observations, as programs.do's pkg_rows writes it."""
    lines = []
    for t, lab in terms:
        lines.append(lab + "".join(f" & ${num(b)}$" for b in d[f"b_{t}"]) + " \\\\")
        lines.append("".join(f" & ({num(s)})" for s in d[f"se_{t}"]) + " \\\\")
    lines.append("Observations" + "".join(f" & {int(n):,}" for n in d["n"]) + " \\\\")
    path.write_bytes(("\n".join(lines) + "\n").encode())


def table2(occ: pd.DataFrame, grp: pd.DataFrame) -> pd.DataFrame:
    """outcomes_table.do: Panel A on occupations, Panels B-E on cells."""
    rows = []
    for k, ctl in C.items():
        r, r2, n = occ_reg(occ, "change_var_lnwage", CP, ctl)
        rows.append({"panel": "occ_var", "outcome": "change_var_lnwage", "spec": k, **r, "r2": r2, "n": n})
    for y in CELL_OUTCOMES:
        for k, ctl in C.items():
            r, r2, n = cell_reg(grp, y, CP, ctl)
            rows.append({"panel": "grp", "outcome": y, "spec": k, **r, "r2": r2, "n": n})
    return pd.DataFrame(rows)


def table3(occ: pd.DataFrame, grp: pd.DataFrame) -> pd.DataFrame:
    """outcomes_table_fr.do: Table 2 with the full-automation indicator FR_j, core and peripheral times (1 - FR_j)."""
    scr = pd.read_csv(RES / "full_automation_screen.csv")
    main = set(scr.loc[scr.full_both == 1, CL])
    assert len(main) == 20, len(main)
    lists = {
        "main": main,
        "either": set(scr.loc[(scr.full_both == 1) | (scr.full_one == 1), CL]),
        "sec": main - {313} if 313 in main else main | {313},   # secretaries (313) coded the other way
        "xnamed": main,                                         # without the candidates the prompt's examples name
    }
    named = set(scr.loc[scr.named_example == 1, CL])

    def mk_fr(df: pd.DataFrame, L: str) -> pd.DataFrame:
        missing = lists[L] - set(df[CL])
        assert not missing, f"occupations not in data: {missing}"
        df = df.assign(fr=df[CL].isin(lists[L]).astype(float))
        if "avg_exposure_wp" in df:
            assert (df.loc[df.fr == 1, "avg_exposure_wp"] > 0.4).all()
        df = df.assign(core_p=(1 - df.fr) * df.inner_core_wp, peri_p=(1 - df.fr) * df.inner_peri_wp)
        return df[~df[CL].isin(named)] if L == "xnamed" else df

    rows = []
    for L in lists:
        o = mk_fr(occ, L)
        nf = int(o.fr.sum())
        sh = 100 * o.loc[o.fr == 1, W].sum() / o[W].sum()
        print(f"{L} list: {nf} fully automated occupations, {sh / 100:.3f} of 1980 wage earners")
        base = {"list": L, "n_full": nf, "share_full": sh}
        for k, ctl in C.items():
            r, _, n = occ_reg(o, "change_var_lnwage", FR, ctl)
            rows.append({**base, "panel": "occ_var", "outcome": "change_var_lnwage", "spec": k, **r, "n": n})
        g = mk_fr(grp, L)
        for y in CELL_OUTCOMES:
            for k, ctl in C.items():
                r, _, n = cell_reg(g, y, FR, ctl)
                rows.append({**base, "panel": "grp", "outcome": y, "spec": k, **r, "n": n})
    return pd.DataFrame(rows)


def profiles(occ: pd.DataFrame) -> pd.DataFrame:
    """quantile.do: the change in the log wage at each percentile (lev) and relative to the 30th (wrel)."""
    rows = []
    for prof in ("lev", "wrel"):
        for q in range(5, 100, 5):
            if prof == "wrel" and q == 30:
                continue
            for k, ctl in C.items():
                y = f"change_{prof}_p{q}"
                r, _, n = occ_reg(occ, y, CP, ctl)
                ra, _, _ = occ_reg(occ, y, AV, ctl)
                rows.append({"profile": prof, "spec": k, "percentile": q, **r, **ra, "n": n})
    return pd.DataFrame(rows).sort_values(["profile", "spec", "percentile"], kind="stable")


def gap(occ: pd.DataFrame) -> pd.DataFrame:
    """gap_p95_p5.do: the change in the 95th minus the 5th percentile of log wages, C1 and C4."""
    o = occ.assign(gap=occ.change_lev_p95 - occ.change_lev_p5)
    rows = []
    for k in ("C1", "C4"):
        r, _, n = occ_reg(o, "gap", CP, C[k])
        rows.append({"spec": k, **r, "n": n})
    return pd.DataFrame(rows)


def avg_exposure(occ: pd.DataFrame, grp: pd.DataFrame) -> pd.DataFrame:
    """avg_exposure.do (Table A15): average exposure entered alone; cells take the occupation's average exposure."""
    rows = []
    for y in ("change_var_lnwage", "change_wage", "change_lev_p75", "change_occ_pop"):
        for k, ctl in C.items():
            r, _, n = occ_reg(occ, y, AV, ctl)
            rows.append({"panel": "occ", "outcome": y, "spec": k, **r, "n": n})
    g = grp.drop(columns="avg_exposure_wp", errors="ignore").merge(
        occ[[CL, "avg_exposure_wp"]], on=CL, how="left", validate="m:1")
    for y in CELL_OUTCOMES:
        for k, ctl in C.items():
            r, _, n = cell_reg(g, y, AV, ctl)
            rows.append({"panel": "grp", "outcome": y, "spec": k, **r, "n": n})
    return pd.DataFrame(rows)


def finer16(grp16: pd.DataFrame) -> pd.DataFrame:
    """finer16.do (Table A12): Table 2's Panels B-E on 16 cells."""
    rows = []
    for y in CELL_OUTCOMES:
        for k, ctl in C.items():
            r, _, n = cell_reg(grp16, y, CP, ctl)
            rows.append({"outcome": y, "spec": k, **r, "n": n})
    return pd.DataFrame(rows)


def alt_outcomes(occ: pd.DataFrame, grp: pd.DataFrame) -> pd.DataFrame:
    """alt_outcomes.do: Table A13 (cells, rows A1) and Table A14 (occupations, rows A2)."""
    rows = []
    for y in ("change_occ_pop", "change_emppaid", "change_empraw", "change_hours", "change_participation",
              "change_var_lnwage", "change_var_lnwage_res", "change_wage_res", "change_wage_ft",
              "change_var_lnwage_ft", "change_wkwage"):
        for k, ctl in C.items():
            r, _, n = cell_reg(grp, y, CP, ctl)
            rows.append({"table": "A1", "level": "grp", "outcome": y, "spec": k, **r, "n": n})
    for y in ("change_college_share", "change_grad_share"):
        for k, ctl in C.items():
            r, _, n = occ_reg(occ, y, CP, ctl)
            rows.append({"table": "A2", "level": "occ", "outcome": y, "spec": k, **r, "n": n})
    return pd.DataFrame(rows)


def wcorr(a: pd.Series, b: pd.Series, w: pd.Series) -> float:
    """Pearson correlation with analytic weights (Stata: corr a b [aw = w])."""
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    cov = np.average((a - ma) * (b - mb), weights=w)
    return cov / np.sqrt(np.average((a - ma) ** 2, weights=w) * np.average((b - mb) ** 2, weights=w))


def models(occ: pd.DataFrame, grp: pd.DataFrame) -> pd.DataFrame:
    """models_by_measure.do (Table A9): Table 2's column (4) under each version of the exposure measure."""
    ex = pd.read_stata(PKG / "data" / "exposure" / "occ_exposure_models.dta")
    base = ex.loc[ex.version == "baseline", [CL, "inner_core_wp", "inner_peri_wp"]].rename(
        columns={"inner_core_wp": "base_core", "inner_peri_wp": "base_peri"})
    rows = []
    for v in ["baseline", *sorted(set(ex.version) - {"baseline"})]:
        e = ex[ex.version == v].drop(columns="version")
        o = occ.drop(columns=["inner_core_wp", "inner_peri_wp", "avg_exposure_wp"]).merge(
            e, on=CL, validate="1:1").merge(base, on=CL, validate="1:1")
        assert len(o) == len(occ) == len(e), v
        rc = wcorr(o.inner_core_wp, o.base_core, o[W])
        rp = wcorr(o.inner_peri_wp, o.base_peri, o[W])
        corr = {"corr_core": rc, "corr_peri": rp}
        r, _, n = occ_reg(o, "change_var_lnwage", CP, C["C4"])
        rows.append({"version": v, "panel": "occ_var", "outcome": "change_var_lnwage", **r, **corr, "n": n})
        g = grp.drop(columns=["inner_core_wp", "inner_peri_wp"]).merge(
            o[[CL, "inner_core_wp", "inner_peri_wp"]], on=CL, how="left", validate="m:1")
        for y in CELL_OUTCOMES:
            r, _, n = cell_reg(g, y, CP, C["C4"])
            rows.append({"version": v, "panel": "grp", "outcome": y, **r, **corr, "n": n})
    return pd.DataFrame(rows)


PANELS = [("occ_var", "change_var_lnwage"), ("grp", "change_var_lnwage"), ("grp", "change_wage"),
          ("grp", "change_cell_p75"), ("grp", "change_occ_pop")]


def main() -> None:
    occ = pd.read_stata(PKG / "data" / "panel" / "occ_level.dta")
    grp = pd.read_stata(PKG / "data" / "panel" / "occ_group.dta")
    grp16 = pd.read_stata(PKG / "data" / "panel" / "occ_group16.dta")
    RES.mkdir(exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)

    t2 = table2(occ, grp)
    t3all = table3(occ, grp)
    t3 = t3all[t3all.list == "main"].drop(columns=["list", "n_full", "share_full"])
    out = {
        "outcomes_table_main": t2,
        "outcomes_table_fr_main": t3,
        "outcomes_table_fr_checks_main": t3all[t3all.list != "main"],
        "quantile_coefficients_main": profiles(occ),
        "gap_p95_p5_main": gap(occ),
        "avg_exposure_main": avg_exposure(occ, grp),
        "finer16_main": finer16(grp16),
        "alt_outcomes_main": alt_outcomes(occ, grp),
        "models_by_measure": models(occ, grp),
    }
    for name, d in out.items():
        d.to_csv(RES / f"{name}.csv", index=False)

    for i, (lev, y) in enumerate(PANELS, 1):
        d2 = t2[(t2.panel == lev) & (t2.outcome == y)].sort_values("spec")
        d3 = t3[(t3.panel == lev) & (t3.outcome == y)].sort_values("spec")
        assert len(d2) == len(d3) == 4
        write_panel(TAB / f"out_panel{i}.tex", d2, [("core", "Core exposure"), ("peri", "Peripheral exposure")])
        write_panel(TAB / f"out_fr_panel{i}.tex", d3,
                    [("fr", "Full automation"), ("core", "Core exposure"), ("peri", "Peripheral exposure")])

    with pd.option_context("display.width", 160, "display.float_format", "{:.3f}".format):
        print(t2[["panel", "outcome", "spec", "b_core", "se_core", "b_peri", "se_peri", "n"]].to_string(index=False))
    print(f"wrote {len(out)} results files to output/results/ and Tables 2 and 3 (10 panel files) to output/tables/")


if __name__ == "__main__":
    main()
