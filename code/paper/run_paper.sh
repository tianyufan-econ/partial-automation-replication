#!/usr/bin/env bash
# The paper's tables and figures, written to output/tables/ and output/figures/ (run from anywhere; after the exposure,
# regressions and measurement steps of run_all.sh).
# Figure 7 is a typeset illustration, not generated: measure/examples/fig_coreness_reasoning_edited.tex summarizes the
# baseline Claude Fable 5.2's answer for software developers (measure/examples/coreness_answer_software_developers.md);
# it is copied to output/figures/ with the other figures.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
$PY summary_stats.py            # A11 (Tables 2 and 3 are written by the regressions step)
$PY tab_app_table2.py           # A12, A15 (checks it reproduces Table 2)
$PY tab_app_alt.py              # A13, A14
$PY tab_app_fullauto.py         # A10
$PY tab_app_models.py           # A8, A9
$PY tab_app_examples.py         # A3, A4, A5
$PY fig_wage_profiles.py        # Figures 13, 14
$PY text_numbers.py            # numbers in the text that no table shows (output/results/text_numbers.csv)
$PY tab_app_val_onet.py         # A6 (without the Autor-Thompson panel; see docs/EXHIBITS.md)
mkdir -p ../../output/figures
cp ../../measure/examples/fig_coreness_reasoning_edited.tex ../../output/figures/   # Figure 7
