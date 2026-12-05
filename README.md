# A Theory of Partial Automation: replication package

Tianyu Fan (Princeton University) and Pascual Restrepo (Yale University).
**A Theory of Partial Automation: Will Jobs be Commoditized or Winner-Take-All?**

This package reproduces the tables, figures and numbers of the paper's empirical sections (Sections 2 and 3) and its
empirical appendix (Appendix B). The paper: `paper.pdf` (version of 5 December 2026). Website:
https://partialautomation.org.

## What the package does

For each of the 923 occupations in O\*NET 30.2, a language model ranks the occupation's tasks (18,796 in all) from most
core to most peripheral and records which technologies can perform each task. The baseline model is Claude Fable 5.2;
Claude Opus 5.5, GPT-6.2 Sol and GPT-6 Astra answered the same prompts. The package aggregates these task measures to
core and peripheral exposure of the paper's 306 Census occupations, and relates long differences from the 1980 Census
to the pooled 2017–19 ACS, across occupations and occupation-by-demographic cells, to that exposure.

It starts from the models' final measures and the built occupation panels (`data/panel/`, aggregates of IPUMS USA
microdata, which are not redistributed); running the models again is not part of the package. `measure/` holds the
paper's measure, Claude Fable 5.2: its task measures (`measure/task_measures.csv`) and occupation exposure. The three
alternative models are in `data/alternative_models/`. `docs/DATA_CONSTRUCTION.md` describes how each was built.

## Requirements

- **Python** 3.10 or later. From the package root:

  ```
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install -r requirements.txt
  ```

- **TeX** (for example TeX Live or MacTeX) with the `newpxtext` and `newpxmath` packages, for the figures' text.
- **Stata** (optional), 16 or later with `reghdfe`, `ftools` and `require`, only for the Stata check below.

Tested with Python 3.14 and Stata 19.5. `PYTHON` and `STATA` select the interpreters (defaults `python3` and `stata-mp`).

## Running it

```
bash run_all.sh
```

writes the paper's tables to `output/tables/`, its figures to `output/figures/`, and every underlying estimate to
`output/results/`, in about two minutes. It runs four steps in order, `exposure`, `regressions`, `measurement` and
`paper`; `bash run_all.sh <step> ...` runs only the steps named, which need the earlier steps' outputs.
`bash run_all.sh stata` reruns the regressions in Stata and checks that they agree (`code/stata/README.md`).

`MANIFEST.sha256` lists the SHA-256 of every input file; check them with `shasum -a 256 -c MANIFEST.sha256` before a
run, which rewrites the exposure files in `measure/`, `data/alternative_models/` and `data/exposure/` and everything in
`output/`.

## Where to find things

- `docs/EXHIBITS.md`: the output file and script behind each table and figure, and a map of the folders.
- `code/<step>/README.md`: the scripts of each step.
- `docs/DATA_CONSTRUCTION.md`: how the measures, the exposure files and the panels were built.
- `data/raw/README.md`: the third-party data, with each file's source and terms.

## Licence and citation

Code: MIT. The authors' data: CC BY 4.0. Third-party files keep their own terms. `LICENSE.md` gives the details and the
notices for O\*NET, BLS, OpenAI's files and IPUMS. Please cite the paper (`CITATION.cff`).

## Contact

Tianyu Fan (tianyu.fan@princeton.edu) and Pascual Restrepo (pascual.restrepo@yale.edu).
