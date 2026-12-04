#!/usr/bin/env bash
# Reproduce the tables, figures and numbers of the paper from the data in this package, in Python.
#
#   bash run_all.sh                 all steps (about 2 minutes)
#   bash run_all.sh <step> ...      only the named steps, in the order given
#   bash run_all.sh stata           the Stata check: rerun every regression in Stata and compare (needs Stata)
#
# Steps: exposure regressions measurement paper, and the optional check stata (after regressions).
# Environment: PYTHON (default python3) and STATA (default stata-mp). The baseline measure (Claude Fable 5.2) is set
# in code/baseline_model.txt. Python packages: requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
STEPS=${*:-exposure regressions measurement paper}
mkdir -p output/results output/tables output/figures

for s in $STEPS; do
  echo "=== $s"
  case $s in
    exposure)     # occupation exposure under each model's measure, and the full-automation list
      "$PY" code/exposure/occupation_exposure.py
      "$PY" code/exposure/full_automation_screen.py ;;
    regressions)  # Tables 2 and 3; the estimates behind Figures 13-14 and Tables A9, A12-A15
      "$PY" code/regressions/regressions.py ;;
    stata)        # the check: the same regressions in Stata (code/stata/), compared with the Python results
      STATA="${STATA:-stata-mp}" PYTHON="$PY" bash code/stata/check.sh ;;
    measurement)  # Figures 8-12 and 15-18, Tables 1, 4 and A7, the inputs of A3-A6 and A8
      PYTHON="$PY" bash code/measurement/run_measurement.sh ;;
    paper)        # the remaining tables and figures
      PYTHON="$PY" bash code/paper/run_paper.sh ;;
    *) echo "unknown step: $s"; exit 1 ;;
  esac
done
