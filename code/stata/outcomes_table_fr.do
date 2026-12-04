*=============================================================================*
*  outcomes_table_fr.do -- Table 3: Table 2 with an indicator for fully automated
*  occupations in every specification
*
*  Same data, panels, columns, weights and standard errors as outcomes_table.do.
*  Each regression replaces core and peripheral exposure with
*        FR_j,   (1 - FR_j) x core_j,   (1 - FR_j) x peripheral_j
*  so the core and peripheral coefficients are identified from occupations that are
*  exposed but not fully automated. FR_j is occupation-level; in the cell panels every
*  cell of the occupation gets it.
*
*  FR_j = 1 for the occupations on the list of output/results/full_automation_screen.csv (full_both == 1; 20
*  occupations, 5.7% of 1980 wage earners; Appendix Table A10). The candidates are the occupations whose average
*  exposure to past automation (avg_exposure_wp) exceeds 0.4 under the baseline (137 under the Claude Fable 5.2
*  measure). Claude Fable 5.2 coded every candidate in two independent passes (measure/prompts/full_automation_screen.md),
*  and an occupation is on the list if both passes code it DIRECT DISPLACEMENT: a sizable share of its jobs
*  experienced direct competition from automated systems that do not require, to a large degree, the skills of
*  its workers. There is no manual review. code/exposure/full_automation_screen.py writes the results file.
*
*  The script also reruns the table three ways, for the appendix:
*    either   FR_j = 1 if at least one pass codes the occupation DIRECT DISPLACEMENT
*    sec      secretaries and administrative assistants (313), the largest occupation near the margin, coded the
*             other way
*    xnamed   without the candidates that the prompt's examples name (measure/full_automation/examples_named.csv)
*
*  $PANEL: "main" (1980 to the pooled 2017-19 ACS).
*  Output: output/results/outcomes_table_fr_$PANEL.csv (the list) and output/results/outcomes_table_fr_checks_$PANEL.csv
*          (either, sec, xnamed)
*          output/tables/out_fr_panel<1-5>.tex  (rows: full automation, core,
*          peripheral, observations; Table 3)
*  Needs:  reghdfe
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

*--- Fully automated occupations: the list, and the three variants ----------------------------*
preserve
import delimited using output/results/full_automation_screen.csv, clear varnames(1)
quietly levelsof occ1990dd_18 if full_both == 1, local(FR_main)
assert r(r) == 20
quietly levelsof occ1990dd_18 if full_both == 1 | full_one == 1, local(FR_either)
local FR_xnamed "`FR_main'"
local sec "313"
local hassec : list sec in FR_main
if `hassec' local FR_sec : list FR_main - sec
else local FR_sec "`FR_main' 313"
import delimited using measure/full_automation/examples_named.csv, clear varnames(1)
quietly levelsof occ1990dd_18, local(NAMED) separate(,)
restore

local C1 ""
local C2 "icoh_bea21_vadded_87_16"
local C3 "`C2' trade_shock_1980"
local C4 "`C3' ipums_sector_manufacturing_1980 high_skill_service_1980"

capture program drop mk_fr
program define mk_fr
    syntax , list(string)
    gen byte fr = 0
    foreach o of local list {
        quietly count if occ1990dd_18 == `o'
        if r(N) == 0 {
            display as error "occupation `o' not in data"
            exit 459
        }
        quietly replace fr = 1 if occ1990dd_18 == `o'
    }
    capture confirm variable avg_exposure_wp
    if !_rc assert avg_exposure_wp > 0.4 if fr
    gen double core_p = (1 - fr) * inner_core_wp
    gen double peri_p = (1 - fr) * inner_peri_wp
end

tempname pf
tempfile res
postfile `pf' str6 list int n_full double share_full str10 panel str24 outcome str2 spec double(b_fr se_fr p_fr b_core se_core p_core ///
    b_peri se_peri p_peri) long n using `res', replace

foreach L in main either sec xnamed {
    *--- Panel 1: occupation level --------------------------------------------*
    use data/panel/occ_level`S'.dta, clear
    mk_fr, list(`FR_`L'')
    if "`L'" == "xnamed" drop if inlist(occ1990dd_18, `NAMED')
    quietly count if fr
    local nf = r(N)
    display "`L' list: " r(N) " fully automated occupations"
    quietly summarize ipums_pop_1980
    local tot = r(sum)
    quietly summarize ipums_pop_1980 if fr
    local sh = 100 * r(sum) / `tot'
    display "share of 1980 wage earners: " %5.3f r(sum) / `tot'
    foreach k in 1 2 3 4 {
        quietly reg change_var_lnwage fr core_p peri_p `C`k'' [aw = ipums_pop_1980], vce(robust)
        local v ""
        foreach x in fr core_p peri_p {
            local v "`v' (_b[`x']) (_se[`x']) (2 * normal(-abs(_b[`x'] / _se[`x'])))"
        }
        post `pf' ("`L'") (`nf') (`sh') ("occ_var") ("change_var_lnwage") ("C`k'") `v' (e(N))
    }

    *--- Panels 2-5: occupation x group cells ----------------------------------*
    use data/panel/occ_group`S'.dta, clear
    encode mgroup, gen(mg)
    mk_fr, list(`FR_`L'')
    if "`L'" == "xnamed" drop if inlist(occ1990dd_18, `NAMED')
    foreach y in change_var_lnwage change_wage change_cell_p75 change_occ_pop {
        foreach k in 1 2 3 4 {
            quietly reghdfe `y' fr core_p peri_p `C`k'' if ipums_pop_1980 > 0 ///
                [aw = ipums_pop_1980], absorb(mg) vce(cluster occ1990dd_18)
            local df = e(df_r)
            local v ""
            foreach x in fr core_p peri_p {
                local v "`v' (_b[`x']) (_se[`x']) (2 * ttail(`df', abs(_b[`x'] / _se[`x'])))"
            }
            post `pf' ("`L'") (`nf') (`sh') ("grp") ("`y'") ("C`k'") `v' (e(N))
        }
    }
}
postclose `pf'

use `res', clear
preserve
keep if list != "main"
export delimited using output/results/outcomes_table_fr_checks_$PANEL.csv, replace
restore
keep if list == "main"
drop list n_full share_full
export delimited using output/results/outcomes_table_fr_$PANEL.csv, replace
local D = char(36)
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
    tempname fh
    file open `fh' using `TABLES'/out_fr_panel`i'.tex, write replace
    foreach t in fr core peri {
        local lab = cond("`t'" == "fr", "Full automation", cond("`t'" == "core", "Core exposure", "Peripheral exposure"))
        local top "`lab'"
        local bot ""
        forvalues r = 1/4 {
            pkg_star `=p_`t'[`r']'
            local st "`r(s)'"
            pkg_num `=b_`t'[`r']'
            local top "`top' & `D'`r(s)'`st'`D'"
            pkg_num `=se_`t'[`r']'
            local bot "`bot' & (`r(s)')"
        }
        file write `fh' "`top' \\" _n "`bot' \\" _n
    }
    local row "Observations"
    forvalues r = 1/4 {
        local row "`row' & `=strtrim(string(n[`r'], "%12.0fc"))'"
    }
    file write `fh' "`row' \\" _n
    file close `fh'
    restore
}
format b_* se_* %6.3f
list panel outcome spec b_fr se_fr b_core se_core b_peri se_peri n, noobs sepby(panel outcome) abbreviate(10)
