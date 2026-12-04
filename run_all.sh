#!/usr/bin/env bash
# Reproduce the tables, figures and numbers of the paper from the data in this package.
#
#   bash run_all.sh                 all steps (about 2 minutes)
#   bash run_all.sh <step> ...      only the named steps, in the order given
#
# Steps: exposure stata measurement paper. Environment: PYTHON (default python3) and STATA (default stata-mp).
# The baseline measure (Claude Fable 5.2) is set in code/baseline_model.txt. Python packages: requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
STATA=${STATA:-stata-mp}
STEPS=${*:-exposure stata measurement paper}
mkdir -p output/results output/tables output/figures

for s in $STEPS; do
  echo "=== $s"
  case $s in
    exposure)     # occupation exposure under each model's measure, and the full-automation list
      "$PY" code/exposure/occupation_exposure.py
      "$PY" code/exposure/full_automation_screen.py ;;
    stata)        # Tables 2 and 3; the estimates behind Figures 13-14 and Tables A9, A12-A15
      LOG=output/results/run_all_stata.log
      rm -f "$LOG"
      "$STATA" -b do code/stata/00_run_all.do || true
      rm -f 00_run_all.log
      # Stata's batch mode exits with 0 even when a do-file stops: require a complete, error-free log.
      if [ ! -f "$LOG" ] || grep -qE '^r\([0-9]+\);' "$LOG" || ! grep -q "closed on:" "$LOG"; then
        echo "Stata did not finish: see $LOG"; exit 1
      fi ;;
    measurement)  # Figures 8-12 and 15-18, Tables 1, 4 and A7, the inputs of A3-A6 and A8
      PYTHON="$PY" bash code/measurement/run_measurement.sh ;;
    paper)        # the remaining tables and figures
      PYTHON="$PY" bash code/paper/run_paper.sh ;;
    *) echo "unknown step: $s"; exit 1 ;;
  esac
done
