*=============================================================================*
*  models_by_measure.do -- the main results under each model's measure (Table B14)
*
*  For each version in data/exposure/occ_exposure_models.dta (code/exposure/occupation_exposure.py), replace
*  core, peripheral and average exposure in the 2017-19 files and rerun Table 2's column (4) (outcomes_table.do's
*  specification). Every model answered the same two prompts (measure/prompts/). With the baseline of
*  code/baseline_model.txt (Claude Fable 5.2) and each alternative model <m> (opus Claude Opus 5.5, sol GPT-6.2
*  Sol, astra GPT-6 Astra):
*      baseline          the baseline's coreness and technology
*      coreness_<m>      <m>'s coreness with the baseline's technology
*      technology_<m>    the baseline's coreness with <m>'s technology
*      both_<m>          <m>'s coreness and technology
*  Table B14 (code/paper/tab_app_models.py) reports the baseline and the both_<m> rows. Also the correlation of each
*  version's core and peripheral exposure with the baseline, across the 306 occupations weighted by 1980 wage earners.
*  Output: output/results/models_by_measure.csv
*=============================================================================*
if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
local C4 "icoh_bea21_vadded_87_16 trade_shock_1980 ipums_sector_manufacturing_1980 high_skill_service_1980"
use data/exposure/occ_exposure_models.dta, clear
quietly levelsof version if version != "baseline", local(OTHERS) clean
local VERSIONS "baseline `OTHERS'"
keep if version == "baseline"
keep occ1990dd_18 inner_core_wp inner_peri_wp
rename (inner_core_wp inner_peri_wp) (base_core base_peri)
tempfile base
save `base'
tempname pf
tempfile res
postfile `pf' str20 version str10 panel str24 outcome double(b_core se_core p_core b_peri se_peri p_peri ///
    corr_core corr_peri) long n using `res', replace
foreach v of local VERSIONS {
    use data/exposure/occ_exposure_models.dta, clear
    keep if version == "`v'"
    drop version
    tempfile ex
    save `ex'
    use data/panel/occ_level.dta, clear
    drop inner_core_wp inner_peri_wp avg_exposure_wp
    merge 1:1 occ1990dd_18 using `ex', assert(3) nogenerate
    merge 1:1 occ1990dd_18 using `base', assert(3) nogenerate
    quietly corr inner_core_wp base_core [aw = ipums_pop_1980]
    local rc = r(rho)
    quietly corr inner_peri_wp base_peri [aw = ipums_pop_1980]
    local rp = r(rho)
    quietly reg change_var_lnwage inner_core_wp inner_peri_wp `C4' [aw = ipums_pop_1980], vce(robust)
    post `pf' ("`v'") ("occ_var") ("change_var_lnwage") (_b[inner_core_wp]) (_se[inner_core_wp]) ///
        (2 * normal(-abs(_b[inner_core_wp] / _se[inner_core_wp]))) (_b[inner_peri_wp]) (_se[inner_peri_wp]) ///
        (2 * normal(-abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) (`rc') (`rp') (e(N))
    keep occ1990dd_18 inner_core_wp inner_peri_wp
    tempfile ex2
    save `ex2'
    use data/panel/occ_group.dta, clear
    drop inner_core_wp inner_peri_wp
    merge m:1 occ1990dd_18 using `ex2', keep(master match) assert(2 3) nogenerate
    encode mgroup, gen(mg)
    foreach y in change_var_lnwage change_wage change_cell_p75 change_occ_pop {
        quietly reghdfe `y' inner_core_wp inner_peri_wp `C4' if ipums_pop_1980 > 0 [aw = ipums_pop_1980], ///
            absorb(mg) vce(cluster occ1990dd_18)
        local df = e(df_r)
        post `pf' ("`v'") ("grp") ("`y'") (_b[inner_core_wp]) (_se[inner_core_wp]) ///
            (2 * ttail(`df', abs(_b[inner_core_wp] / _se[inner_core_wp]))) (_b[inner_peri_wp]) (_se[inner_peri_wp]) ///
            (2 * ttail(`df', abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) (`rc') (`rp') (e(N))
    }
}
postclose `pf'
use `res', clear
export delimited using output/results/models_by_measure.csv, replace
