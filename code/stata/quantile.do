*=============================================================================*
*  quantile.do -- core and peripheral exposure and the change in wages along each
*  occupation's wage distribution (Figures 13 and 14)
*
*  For each percentile q = 5, 10, ..., 95 of an occupation's hourly-wage distribution:
*      the change in the log wage at q, 1980 to the pooled 2017-19 ACS,
*  regressed on core and peripheral exposure jointly, one regression per percentile and
*  specification C1-C4 (Figure 13: C1, without covariates; Figure 14: C1 to C4). 306 occupations, WLS by 1980 wage earners,
*  robust (HC1) standard errors, 95% intervals = b +/- 1.96 se, p-values from the normal.
*  $PANEL: "main" (default) reads data/panel/occ_level.dta (1980 to the pooled 2017-19 ACS);
*          output/results/quantile_coefficients<SFX>.csv  (code/paper/fig_wage_profiles.py
*                                                           draws Figures 13 and 14 from the csv)
*=============================================================================*

if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
do code/stata/programs.do
cap mkdir output/results

* panel: "main" (1980 to the pooled 2017-19 ACS) is the default; outputs carry the panel name.
if "$PANEL" == "" global PANEL "main"
if "$PANEL" == "main" {
    use data/panel/occ_level.dta, clear
    local SFX "_main"
}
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
postfile `pf' str4 profile str2 spec int percentile double(b_core se_core p_core b_peri se_peri p_peri) long n using `res', replace
foreach prof in lev {
    forvalues q = 5(5)95 {
        foreach s in C1 C2 C3 C4 {    // C2 and C3 for the profiles with controls (Figure 14)
            quietly reg change_`prof'_p`q' inner_core_wp inner_peri_wp ``s'' [aw = ipums_pop_1980], vce(robust)
            local bc = _b[inner_core_wp]
            local sc = _se[inner_core_wp]
            local bp = _b[inner_peri_wp]
            local sp = _se[inner_peri_wp]
            local nn = e(N)
            post `pf' ("`prof'") ("`s'") (`q') ///
                (`bc') (`sc') (2 * normal(-abs(`bc' / `sc'))) (`bp') (`sp') (2 * normal(-abs(`bp' / `sp'))) (`nn')
        }
    }
}
postclose `pf'
use `res', clear
sort profile spec percentile
export delimited using output/results/quantile_coefficients`SFX'.csv, replace

