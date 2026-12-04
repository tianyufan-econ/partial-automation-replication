#!/usr/bin/env bash
# The Stata check: run every do-file of code/stata/ (00_run_all.do) and compare its results with those of
# code/regressions/regressions.py, which produce the paper's exhibits.
#
#   bash code/stata/check.sh        (from anywhere; run_all.sh's stata step calls it, after the regressions step)
#
# Stata runs in a scratch folder that links to the package's code/, data/ and measure/, so it never writes over the
# Python results in output/. Its results files, its log and the table bodies of Tables 2 and 3 are copied to
# output/results/stata_check/ (the tables under tables/); then code/regressions/compare_stata.py compares them with
# output/results/ and output/tables/, and stops unless every number agrees within 1e-9 and the tables are identical.
# 0_exposure.do also rebuilds the exposure measures from the task measures and stops if they differ.
# Environment: STATA (default stata-mp), PYTHON (default python3). Needs reghdfe, ftools and require.
set -euo pipefail
PKG=$(cd "$(dirname "$0")/../.." && pwd)
[ -f "$PKG/.package-root" ] || { echo "no .package-root in $PKG"; exit 1; }
STATA=${STATA:-stata-mp}
PY=${PYTHON:-python3}
W=$(mktemp -d "${TMPDIR:-/tmp}/stata_check.XXXXXX")
trap 'rm -rf "$W"' EXIT
for d in code data measure; do ln -s "$PKG/$d" "$W/$d"; done
mkdir -p "$W/output/results"
cp "$PKG/output/results/full_automation_screen.csv" "$W/output/results/"   # input of outcomes_table_fr.do

(cd "$W" && "$STATA" -b do code/stata/00_run_all.do) || true
LOG="$W/output/results/run_all_stata.log"
# Stata's batch mode exits with 0 even when a do-file stops: require a complete, error-free log.
if [ ! -f "$LOG" ] || grep -qE '^r\([0-9]+\);' "$LOG" || ! grep -q "closed on:" "$LOG"; then
  mkdir -p "$PKG/output/results/stata_check"
  cp "$LOG" "$PKG/output/results/stata_check/failed_run_all_stata.log" 2>/dev/null \
    || cp "$W/00_run_all.log" "$PKG/output/results/stata_check/failed_run_all_stata.log" 2>/dev/null || true
  echo "Stata did not finish: see output/results/stata_check/failed_run_all_stata.log"
  exit 1
fi

C="$PKG/output/results/stata_check"
mkdir -p "$C/tables"
rm -f "$W/output/results/full_automation_screen.csv"
cp "$W"/output/results/* "$C/"
cp "$W"/output/tables/out_*panel*.tex "$C/tables/"
"$PY" "$PKG/code/regressions/compare_stata.py"
