*=============================================================================*
*  avg_exposure.do -- Table A15: average exposure entered alone, in the specification of outcomes_table.do
*  (columns C1-C4): occupations (variance, mean wage, p75, employment) and cells (variance, mean wage, p75,
*  employment). The cells take the occupation's average exposure. Panel set by $PANEL (main). Output: output/results/avg_exposure_$PANEL.csv
*=============================================================================*
if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
if "$PANEL" == "" global PANEL "main"
if "$PANEL" == "main" local S ""
local C1 ""
local C2 "icoh_bea21_vadded_87_16"
local C3 "`C2' trade_shock_1980"
local C4 "`C3' ipums_sector_manufacturing_1980 high_skill_service_1980"
tempname pf
tempfile res
postfile `pf' str10 panel str24 outcome str2 spec double(b_avg se_avg p_avg) long n using `res', replace
use data/panel/occ_level`S'.dta, clear
foreach y in change_var_lnwage change_wage change_lev_p75 change_occ_pop {
    foreach k in 1 2 3 4 {
        quietly reg `y' avg_exposure_wp `C`k'' [aw = ipums_pop_1980], vce(robust)
        post `pf' ("occ") ("`y'") ("C`k'") (_b[avg_exposure_wp]) (_se[avg_exposure_wp]) ///
            (2 * normal(-abs(_b[avg_exposure_wp] / _se[avg_exposure_wp]))) (e(N))
    }
}
keep occ1990dd_18 avg_exposure_wp
tempfile av
save `av'
use data/panel/occ_group`S'.dta, clear
capture drop avg_exposure_wp
merge m:1 occ1990dd_18 using `av', keep(master match) assert(2 3) nogenerate
encode mgroup, gen(mg)
foreach y in change_var_lnwage change_wage change_cell_p75 change_occ_pop {
    foreach k in 1 2 3 4 {
        quietly reghdfe `y' avg_exposure_wp `C`k'' if ipums_pop_1980 > 0 [aw = ipums_pop_1980], ///
            absorb(mg) vce(cluster occ1990dd_18)
        local df = e(df_r)
        post `pf' ("grp") ("`y'") ("C`k'") (_b[avg_exposure_wp]) (_se[avg_exposure_wp]) ///
            (2 * ttail(`df', abs(_b[avg_exposure_wp] / _se[avg_exposure_wp]))) (e(N))
    }
}
postclose `pf'
use `res', clear
export delimited using output/results/avg_exposure_$PANEL.csv, replace
