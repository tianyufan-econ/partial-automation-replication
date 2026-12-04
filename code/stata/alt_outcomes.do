*=============================================================================*
*  alt_outcomes.do -- Tables B13 (alternative outcomes) and B15 (job composition), in the specification of
*  outcomes_table.do (columns C1-C4; core and peripheral exposure entered jointly)
*
*  Table B13 (rows "A1" of the output), occupation x group cells, as Table 2's Panels B-E: group fixed effects,
*  1980 wage-earner weights, standard errors clustered by occupation, t p-values.
*     employment: change_occ_pop (Table 2's, private wage and salary), change_emppaid (private plus public),
*                 change_empraw (all employed but unpaid family workers), change_hours (log hours); also
*                 change_participation (employed / (employed + unemployed + not in the labor force); people are
*                 counted in the occupation of their current or last job, which IPUMS reports for those who
*                 worked in about the last five years), estimated here but not reported in the table
*     wages:      change_var_lnwage (Table 2's), change_var_lnwage_res (residual variance), change_wage_res
*                 (log mean residual wage), change_wage_ft and change_var_lnwage_ft (full-time full-year workers:
*                 35+ usual hours, 40+ weeks; log mean and variance), change_wkwage (log mean weekly wage)
*  Table B15 (rows "A2" of the output), occupations, as Table 2's Panel A: 1980 wage-earner weights, robust standard
*     errors, normal p-values. change_college_share and change_grad_share: the changes in the college and
*     graduate-degree shares of the occupation's hours. The 16-34 and female shares and mean years of schooling are
*     in data/panel/occ_level but not used in the paper.
*  Panel set by $PANEL (main). Output: output/results/alt_outcomes_$PANEL.csv
*=============================================================================*
if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
if "$PANEL" == "" global PANEL "main"
if "$PANEL" == "main" local S ""
else {
    display as error "alt_outcomes.do: PANEL must be main"
    exit 198
}
local C1 ""
local C2 "icoh_bea21_vadded_87_16"
local C3 "`C2' trade_shock_1980"
local C4 "`C3' ipums_sector_manufacturing_1980 high_skill_service_1980"
tempname pf
tempfile res
postfile `pf' str10 table str4 level str24 outcome str2 spec double(b_core se_core p_core b_peri se_peri p_peri) ///
    long n using `res', replace

*--- Table B13: cells -----------------------------------------------------------------------------------------*
use data/panel/occ_group`S'.dta, clear
encode mgroup, gen(mg)
foreach y in change_occ_pop change_emppaid change_empraw change_hours change_participation ///
             change_var_lnwage change_var_lnwage_res change_wage_res change_wage_ft change_var_lnwage_ft change_wkwage {
    foreach k in 1 2 3 4 {
        quietly reghdfe `y' inner_core_wp inner_peri_wp `C`k'' if ipums_pop_1980 > 0 ///
            [aw = ipums_pop_1980], absorb(mg) vce(cluster occ1990dd_18)
        local df = e(df_r)
        post `pf' ("A1") ("grp") ("`y'") ("C`k'") ///
            (_b[inner_core_wp]) (_se[inner_core_wp]) (2 * ttail(`df', abs(_b[inner_core_wp] / _se[inner_core_wp]))) ///
            (_b[inner_peri_wp]) (_se[inner_peri_wp]) (2 * ttail(`df', abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) ///
            (e(N))
    }
}

*--- Table B15: occupations -----------------------------------------------------------------------------------*
use data/panel/occ_level`S'.dta, clear
foreach y in change_college_share change_grad_share {
    foreach k in 1 2 3 4 {
        quietly reg `y' inner_core_wp inner_peri_wp `C`k'' [aw = ipums_pop_1980], vce(robust)
        post `pf' ("A2") ("occ") ("`y'") ("C`k'") ///
            (_b[inner_core_wp]) (_se[inner_core_wp]) (2 * normal(-abs(_b[inner_core_wp] / _se[inner_core_wp]))) ///
            (_b[inner_peri_wp]) (_se[inner_peri_wp]) (2 * normal(-abs(_b[inner_peri_wp] / _se[inner_peri_wp]))) ///
            (e(N))
    }
}
postclose `pf'
use `res', clear
export delimited using output/results/alt_outcomes_$PANEL.csv, replace
