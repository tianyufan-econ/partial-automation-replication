*=============================================================================*
*  0_exposure.do -- occupation exposure from the task-level measures
*
*  Rebuilds core, peripheral and average exposure for the three technology definitions from the
*  baseline's task measures (measure/onet_tasks.csv, measure/task_measures.csv), and checks the result against the baseline's occupation
*  exposure files, which the analysis reads (measure/occupation_exposure_*_oews.csv; with another baseline named in
*  code/baseline_model.txt, data/alternative_models/task_measures.csv and data/alternative_models/<model>/); it stops
*  if the two differ by 1e-9 or more.
*
*  Within an O*NET occupation o, with task weight w = task time x task value, exposure flag d,
*  and coreness c in [0, 1]:
*      C_o = 2 sum(w d c) / sum(w),   P_o = 2 sum(w d (1 - c)) / sum(w),   A_o = sum(w d) / sum(w)
*  so A_o = (C_o + P_o) / 2. Census occupations average their O*NET occupations with weights
*  = the O*NET occupation's wage bill in the May 2025 OEWS (employment x mean annual wage, split
*  equally among O*NET occupations that share an OEWS code) x 1/(number of Census occupations the
*  O*NET occupation maps to).
*  Flags: has_any_automation (past automation: robotics, dedicated equipment, specialized
*         software), has_ai (AI), prospective_ai (AI, or capability as the main bottleneck).
*  See docs/DATA_CONSTRUCTION.md, sections 1-4.
*  Output: output/results/exposure_rebuilt.csv
*=============================================================================*

if "$PKG" == "" global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
import delimited using data/crosswalks/onet_oews_weights.csv, clear varnames(1) ///
    stringcols(1) asdouble
tempfile oews
save `oews'
import delimited using data/crosswalks/onet_to_occ1990dd.csv, clear varnames(1) ///
    stringcols(1) asdouble
tempfile crosswalk
save `crosswalk'

local file_has_any_automation "occupation_exposure_oews.csv"
local file_has_ai             "occupation_exposure_current_ai_oews.csv"
local file_prospective_ai     "occupation_exposure_prospective_ai_oews.csv"
* the baseline measure: the one word of code/baseline_model.txt that is not a comment
local BASE ""
tempname bl
file open `bl' using code/baseline_model.txt, read text
file read `bl' line
while r(eof) == 0 {
    local line = strtrim(`"`macval(line)'"')
    if `"`line'"' != "" & substr(`"`line'"', 1, 1) != "#" & "`BASE'" == "" local BASE "`line'"
    file read `bl' line
}
file close `bl'
assert inlist("`BASE'", "opus", "fable", "sol", "astra")
global BASELINE "`BASE'"
display as text "baseline measure: " as result "`BASE'"
* Claude Fable 5.2 (fable), the paper's measure, is in measure/; the other models in data/alternative_models/
local REL = cond("`BASE'" == "fable", "measure", "data/alternative_models/`BASE'")  // the baseline's exposure files
local TASKFILE = cond("`BASE'" == "fable", "measure/task_measures.csv", "data/alternative_models/task_measures.csv")

* the baseline's task measures on the O*NET task list
import delimited using measure/onet_tasks.csv, clear varnames(1) stringcols(1 2) asdouble
keep onet_soc_code task_number task_time task_value
gen double task_weight = task_time * task_value
tempfile list
save `list'
if "`BASE'" == "fable" {
    import delimited using `TASKFILE', clear varnames(1) stringcols(1 2) asdouble
}
else {
    import delimited using `TASKFILE', clear varnames(1) stringcols(1 2 3) asdouble
    keep if model == "`BASE'"
}
keep onet_soc_code task_number coreness has_any_automation has_ai prospective_ai
merge 1:1 onet_soc_code task_number using `list', assert(3) nogenerate
assert _N == 18796
tempfile tasks
save `tasks'

tempfile all
local first 1
foreach f in has_any_automation has_ai prospective_ai {
    use `tasks', clear
    gen double nc = 2 * `f' * coreness * task_weight
    gen double np = 2 * `f' * (1 - coreness) * task_weight
    gen double na = `f' * task_weight
    collapse (sum) nc np na w = task_weight, by(onet_soc_code)
    gen double core = nc / w
    gen double peri = np / w
    gen double avg  = na / w
    merge 1:1 onet_soc_code using `oews', keep(1 3) nogenerate
    joinby onet_soc_code using `crosswalk'
    gen double w2 = oews_weight * afac2
    keep if !missing(w2) & w2 > 0
    collapse (mean) core peri avg [aw = w2], by(occ1990dd_18)
    gen str20 technology = "`f'"

    * check against the exposure file the analysis reads
    preserve
    import delimited using "`REL'/`file_`f''", clear varnames(1) asdouble
    keep occ1990dd_18 inner_core_wp inner_peri_wp avg_exposure_wp
    tempfile rel
    save `rel'
    restore
    merge 1:1 occ1990dd_18 using `rel', assert(3) nogenerate
    foreach p in core peri avg {
        local r = cond("`p'" == "core", "inner_core_wp", cond("`p'" == "peri", "inner_peri_wp", "avg_exposure_wp"))
        gen double d = abs(`p' - `r')
        quietly summarize d
        display as text "`f' `p': max |rebuilt - exposure file| = " as result r(max)
        assert r(max) < 1e-9
        drop d
    }
    drop inner_core_wp inner_peri_wp avg_exposure_wp
    if `first' == 0 append using `all'
    save `all', replace
    local first 0
}
use `all', clear
order technology occ1990dd_18 core peri avg
sort technology occ1990dd_18
export delimited using output/results/exposure_rebuilt.csv, replace
display as result "exposure rebuilt from the task files matches the exposure files for all three technologies"
