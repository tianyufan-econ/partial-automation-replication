*=============================================================================*
*  finer16.do -- Table A12: Table 2, Panels B-E (cells), on 16 cells: men or women x college or not x white or non-white x
*  age 16-45 or 46-65; 16 group fixed effects, cell weights = 1980 wage earners, SEs clustered by occupation,
*  columns C1-C4 (the specification of outcomes_table.do). Panel set by $PANEL (main).
*  Output: output/results/finer16_$PANEL.csv
*=============================================================================*
if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
if "$PANEL" == "" global PANEL "main"
if "$PANEL" == "main" local S ""
else {
    display as error "finer16.do: PANEL must be main"
    exit 198
}
local C1 ""
local C2 "icoh_bea21_vadded_87_16"
local C3 "`C2' trade_shock_1980"
local C4 "`C3' ipums_sector_manufacturing_1980 high_skill_service_1980"
use data/panel/occ_group16`S'.dta, clear
encode mgroup, gen(mg)
tempname pf
tempfile res
postfile `pf' str24 outcome str2 spec double(b_core se_core p_core b_peri se_peri p_peri) long n using `res', replace
foreach y in change_var_lnwage change_wage change_cell_p75 change_occ_pop {
    foreach k in 1 2 3 4 {
        quietly reghdfe `y' inner_core_wp inner_peri_wp `C`k'' if ipums_pop_1980 > 0 [aw = ipums_pop_1980], ///
            absorb(mg) vce(cluster occ1990dd_18)
        local df = e(df_r)
        post `pf' ("`y'") ("C`k'") ///
            (_b[inner_core_wp]) (_se[inner_core_wp]) (2 * ttail(`df', abs(_b[inner_core_wp] / _se[inner_core_wp]))) ///
            (_b[inner_peri_wp]) (_se[inner_peri_wp]) (2 * ttail(`df', abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) (e(N))
    }
}
postclose `pf'
use `res', clear
export delimited using output/results/finer16_$PANEL.csv, replace
