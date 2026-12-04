*=============================================================================*
*  outcomes_table.do -- Table 2: core and peripheral exposure and the change in
*  occupation outcomes, 1980 to the endpoint of the panel
*
*  One table, five panels, the same four columns in every panel:
*    Panel A (panel1)  change in the variance of log wages, occupations
*    Panel B (panel2)  change in the variance of log wages, occupation x group cells
*    Panel C (panel3)  change in the log mean wage, cells
*    Panel D (panel4)  change in the log 75th-percentile wage, cells
*    Panel E (panel5)  change in log employment, cells
*
*  Occupations (Panel A): WLS weighted by the occupation's 1980 wage earners
*  (ipums_pop_1980), robust (HC1) standard errors, normal p-values.
*
*  Cells (Panels B-E): each cell is weighted by its own 1980 wage earners (ipums_pop_1980
*  in occ_group); every column absorbs the four group fixed effects; standard errors are
*  clustered by occupation, with t p-values on the regression's residual degrees of
*  freedom. Sample: cells with 1980 wage earners > 0.
*
*  Columns, identical across panels (controls are occupation-level throughout):
*    (1) none
*    (2) + sectoral demand shifter (icoh_bea21_vadded_87_16)
*    (3) + Chinese import competition (trade_shock_1980)
*    (4) + 1980 manufacturing and high-skill-service shares
*  No column has demographic shares or broad occupation effects; in the cells the group
*  fixed effects absorb demographic composition.
*
*  $PANEL (set by 00_run_all.do): "main", the default, reads data/panel/occ_level.dta and
*  data/panel/occ_group.dta (1980 to the pooled 2017-19 ACS).
*
*  Output: output/results/outcomes_table_$PANEL.csv
*          output/tables/out_panel<1-5>.tex  (panel bodies)
*  Needs:  reghdfe (ssc install reghdfe; ssc install ftools)
*=============================================================================*

if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
do code/stata/programs.do
cap mkdir output/results
* panel: "main" (1980 to the pooled 2017-19 ACS).
if "$PANEL" == "" global PANEL "main"
cap mkdir output/tables
local TABLES "output/tables"
if "$PANEL" == "main" local S ""
else {
    display as error "PANEL must be main"
    exit 198
}

local C1 ""
local C2 "icoh_bea21_vadded_87_16"
local C3 "`C2' trade_shock_1980"
local C4 "`C3' ipums_sector_manufacturing_1980 high_skill_service_1980"

tempname pf
tempfile res
postfile `pf' str10 panel str24 outcome str2 spec double(b_core se_core p_core b_peri se_peri p_peri r2) ///
    long n using `res', replace

*--- Panel 1: occupation level ------------------------------------------------*
use data/panel/occ_level`S'.dta, clear
encode broad_category, gen(bcodes)
foreach k in 1 2 3 4 {
    quietly reg change_var_lnwage inner_core_wp inner_peri_wp `C`k'' [aw = ipums_pop_1980], vce(robust)
    local bc = _b[inner_core_wp]
    local sc = _se[inner_core_wp]
    local bp = _b[inner_peri_wp]
    local sp = _se[inner_peri_wp]
    post `pf' ("occ_var") ("change_var_lnwage") ("C`k'") (`bc') (`sc') (2 * normal(-abs(`bc' / `sc'))) ///
        (`bp') (`sp') (2 * normal(-abs(`bp' / `sp'))) (e(r2)) (e(N))
}

*--- Panels 2-5: occupation x group cells --------------------------------------*
use data/panel/occ_group`S'.dta, clear
encode broad_category, gen(bcodes)
encode mgroup, gen(mg)
foreach y in change_var_lnwage change_wage change_cell_p75 change_occ_pop {
    foreach k in 1 2 3 4 {
        quietly reghdfe `y' inner_core_wp inner_peri_wp `C`k'' if ipums_pop_1980 > 0 ///
            [aw = ipums_pop_1980], absorb(mg) vce(cluster occ1990dd_18)
        local df = e(df_r)
        post `pf' ("grp") ("`y'") ("C`k'") ///
            (_b[inner_core_wp]) (_se[inner_core_wp]) (2 * ttail(`df', abs(_b[inner_core_wp] / _se[inner_core_wp]))) ///
            (_b[inner_peri_wp]) (_se[inner_peri_wp]) (2 * ttail(`df', abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) ///
            (e(r2)) (e(N))
    }
}
postclose `pf'

use `res', clear
export delimited using output/results/outcomes_table_$PANEL.csv, replace
local i = 0
foreach p in "occ_var change_var_lnwage" "grp change_var_lnwage" "grp change_wage" ///
             "grp change_cell_p75" "grp change_occ_pop" {
    local ++i
    gettoken lev y : p
    local y = strtrim("`y'")
    preserve
    keep if panel == "`lev'" & outcome == "`y'"
    sort spec
    assert _N == 4
    pkg_rows using `TABLES'/out_panel`i'.tex
    restore
}
list panel outcome spec b_core se_core b_peri se_peri n, noobs sepby(panel outcome)
