*=============================================================================*
*  programs.do -- helpers shared by the do-files (loaded by each of them)
*
*  pkg_star p             returns r(s), empty (the paper reports no significance stars)
*  pkg_num x              returns r(s), x formatted to three decimals
*  pkg_rows using f, ...  writes the core and peripheral rows of one table panel
*                         from a results dataset in memory
*=============================================================================*

capture program drop pkg_star
program define pkg_star, rclass
    args p
    * The paper reports no significance stars, so this returns an empty string.
    local s ""
    return local s "`s'"
end

capture program drop pkg_num
program define pkg_num, rclass
    args x
    return local s = strtrim(string(`x', "%9.3f"))
end

* pkg_rows: the dataset in memory holds one row per column of the panel, already sorted, with
* variables b_core se_core p_core b_peri se_peri p_peri n (and r2 when the r2 option is given).
* Writes:  Core exposure & b ... \\ & (se) ... \\ Peripheral exposure ... [R^2] Observations.
capture program drop pkg_rows
program define pkg_rows
    syntax using/ [, r2 noobs]
    local D = char(36)
    tempname fh
    file open `fh' using `"`using'"', write replace
    foreach t in core peri {
        local lab = cond("`t'" == "core", "Core exposure", "Peripheral exposure")
        local top "`lab'"
        local bot ""
        forvalues i = 1/`=_N' {
            pkg_star `=p_`t'[`i']'
            local st "`r(s)'"
            pkg_num `=b_`t'[`i']'
            local top "`top' & `D'`r(s)'`st'`D'"
            pkg_num `=se_`t'[`i']'
            local bot "`bot' & (`r(s)')"
        }
        file write `fh' "`top' \\" _n "`bot' \\" _n
    }
    if "`r2'" != "" {
        local row "\(R^2\)"
        forvalues i = 1/`=_N' {
            local row "`row' & `=strtrim(string(r2[`i'], "%9.2f"))'"
        }
        file write `fh' "`row' \\" _n
    }
    if "`obs'" != "noobs" {
        local row "Observations"
        forvalues i = 1/`=_N' {
            local row "`row' & `=strtrim(string(n[`i'], "%9.0fc"))'"
        }
        file write `fh' "`row' \\" _n
    }
    file close `fh'
end
