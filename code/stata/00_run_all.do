*=============================================================================*
*  00_run_all.do -- the regression results of the paper, from data/ to output/results/ and output/tables/
*
*      stata -b do code/stata/00_run_all.do      (from the package root)
*
*  Panel: main (1980 to the pooled 2017-19 ACS, $180 cap).
*  Needs reghdfe (ssc install reghdfe; ssc install ftools).
*=============================================================================*
clear all
set more off
global PKG "`c(pwd)'"
cd "$PKG"
cap mkdir output/results
cap log close
log using output/results/run_all_stata.log, replace text
do code/stata/0_exposure.do
global PANEL "main"
do code/stata/outcomes_table.do
do code/stata/outcomes_table_fr.do
do code/stata/quantile.do
do code/stata/avg_exposure.do
do code/stata/gap_p95_p5.do
do code/stata/finer16.do
do code/stata/alt_outcomes.do
do code/stata/models_by_measure.do
log close
