#!/bin/bash
# The measurement exhibits on the baseline measure (code/baseline_model.txt: Claude Fable 5.2), in order: Figures 8-12 and 15-18, Tables 1 and 4,
# appendix Tables B2, B4-B8 inputs.
#
#   bash code/measurement/run_measurement.sh          (from any directory; PYTHON=... to pick the interpreter)
#
# Reads the package only. Writes the paper's figures to output/figures/ and tables to output/tables/, and
# intermediate tables, statistics and logs to output/results/measurement/. See README.md in this folder.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PKG=$(cd "$HERE/../.." && pwd)
[ -f "$PKG/.package-root" ] || { echo "no .package-root in $PKG"; exit 1; }
PY=${PYTHON:-python3}
RES="$PKG/output/results/measurement"; LOG="$RES/logs"
REL="$("$PY" "$PKG/code/baseline.py" dir)"   # the baseline's measurement files (measure/ for Claude Fable 5.2)
[ -d "$REL" ] || { echo "no baseline measurement folder $REL"; exit 1; }
MPL=$(mktemp -d "${TMPDIR:-/tmp}/pa_measurement_mpl.XXXXXX")   # matplotlib and LaTeX caches, removed at the end
trap 'rm -rf "$MPL"' EXIT
export MPLCONFIGDIR="$MPL" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$RES" "$LOG" "$PKG/output/figures" "$PKG/output/tables"
"$PY" -c "import matplotlib.pyplot" > /dev/null 2>&1   # build the font cache here, not in the first log

step() {  # step <log name> <script> [args...]: run one script, its console output to logs/<log name>.log
  local name=$1; shift
  echo "== $name"
  "$PY" "$HERE/$1" "${@:2}" > "$LOG/$name.log" 2>&1 || { echo "$name failed:"; tail -20 "$LOG/$name.log"; exit 1; }
}

# 1. Figures: the occupation maps, the O*NET scatters, exposure by wage percentile.
step fig_occupation_map fig_occupation_map.py
step fig_core_periph_onet fig_core_periph_onet.py
step fig_exposure_by_wage fig_exposure_by_wage.py

# 2. Tables: the codebook's task counts (Table 1), existing measures (B4).
step tab_codebook_families tab_codebook_families.py
step tab_val_existing tab_val_existing.py

# 3. Coreness against O*NET's task ratings (B2): the statistics, and the table.
export OUTCSV="$RES/onet_ratings.csv"; step run_val_onet run_val_onet.py; unset OUTCSV
step val_onet_table val_onet_table.py "$HERE" "$RES/tab_val_onet_ratings.tex" "$RES/onet_ratings_table.csv"

# 4. Numbers in the text.
step onet_core_periph onet_core_periph.py "$HERE" "$RES/onet_core_periph.csv"
step agreement_all agreement_all.py "$PKG" "$RES"
step group_and_welder_checks group_and_welder_checks.py "$PKG" "$RES"
step ai_checks ai_checks.py "$PKG" "$RES"
step coreness_examples coreness_examples.py "$PKG" "$RES/coreness_examples.csv"
step worked_examples worked_examples.py "$RES/onet_core_periph.csv" "$RES/worked_examples.csv"

# 5. The remaining paper exhibits (the figures above are written to output/figures/ directly).
step fig_coreness_examples fig_coreness_examples.py "$RES/coreness_examples.csv" "$PKG/output/figures/fig_coreness_examples.tex"
step tab_technologies tab_technologies.py "$RES/tab_codebook_families.tex" "$PKG/output/tables"
step tab_app_val_existing tab_app_val_existing.py "$RES/tab_val_existing.tex" "$PKG/output/tables/tab_app_val_existing.tex"
echo "measurement exhibits written to output/results/measurement/, output/figures/ and output/tables/"
