*=============================================================================*
*  gap_p95_p5.do -- the change in the 95th minus the 5th percentile of log wages on core and peripheral
*  exposure, no controls (C1) and column (4) (C4); occupations, 1980 wage-earner weights, robust SEs.
*  The text quotes it with Figure 13. Panel set by $PANEL (main).
*  Output: output/results/gap_p95_p5_$PANEL.csv
*=============================================================================*
if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
if "$PANEL" == "" global PANEL "main"
if "$PANEL" == "main" local S ""
local C4 "icoh_bea21_vadded_87_16 trade_shock_1980 ipums_sector_manufacturing_1980 high_skill_service_1980"
use data/panel/occ_level`S'.dta, clear
gen double gap = change_lev_p95 - change_lev_p5
tempname pf
tempfile res
postfile `pf' str2 spec double(b_core se_core p_core b_peri se_peri p_peri) long n using `res', replace
foreach k in C1 C4 {
    local cv = cond("`k'" == "C1", "", "`C4'")
    quietly reg gap inner_core_wp inner_peri_wp `cv' [aw = ipums_pop_1980], vce(robust)
    post `pf' ("`k'") (_b[inner_core_wp]) (_se[inner_core_wp]) (2 * normal(-abs(_b[inner_core_wp] / _se[inner_core_wp]))) ///
        (_b[inner_peri_wp]) (_se[inner_peri_wp]) (2 * normal(-abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) (e(N))
}
postclose `pf'
use `res', clear
export delimited using output/results/gap_p95_p5_$PANEL.csv, replace
