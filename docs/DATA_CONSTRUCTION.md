# How the data are built

This document describes each step from the sources to the analysis files, and names the script that does it. The
paper's Appendix A.1 describes the measures and Appendix A.2.1 the samples; this file adds the implementation
details.

```
O*NET 30.2 tasks (923 occupations, 18,796 tasks)
   ├─ coreness ranking (language model) ──────────┐
   ├─ technology classification (language model) ─┤  measure/models/<model>/, measure/tasks/
   └─ task weights (O*NET task ratings) ──────────┘
          │  exposure within each O*NET occupation
          │  × May 2025 OEWS wage bills, O*NET → Census crosswalk
          ▼
   core / peripheral / average exposure, 306 Census occupations ─────────────┐
                                                                             │
IPUMS USA: 1980 Census, 2017–19 ACS                                         │
          │  screens, hourly wages, occupation coding                        ▼
          ▼                                                          data/panel/occ_level (306 occupations)
   occupation and cell outcomes, controls, weights ─────────────────► data/panel/occ_group, data/panel/occ_group16 (cells)
```

## 1. O\*NET tasks and task weights

**Source.** O\*NET 30.2 (February 2026), on the O\*NET-SOC 2019 taxonomy. Of its 1,016 occupations, 923 have task
statements; these 923 occupations and their 18,796 tasks are the units of measurement. Each occupation has 4 to 40
tasks.

**Task weights.** Each task gets the weight ω = task time × task value, from the O\*NET task ratings:

- task value = importance (1–5) × relevance / 100, where relevance is the percent of incumbents who perform the task;
- task time = (f1 + 2·f2 + 12·f3 + 52·f4 + 365·f5 + 1,000·f6 + 3,650·f7) / 100, where fk is the percent of
  incumbents in frequency category k, from "yearly or less" to "hourly or more".

The 845 tasks without ratings, in 86 occupations, take the mean task time and the mean task value over rated tasks
(so their weight, 2,156.5, is the product of the two means). Columns `task_time`, `task_value`
and `task_weight` of `measure/tasks/coreness_tasks.csv`, next to the O\*NET inputs (`importance`, `relevance`,
`freq_cat1`–`freq_cat7`, `onet_task_type`, `onet_rated`). Script: `load_task_frame` in
`code/measurement/exposure_builder.py`.

## 2. Coreness ranking

Within each occupation, the model ranks the tasks from most core to most peripheral with the prompt in
`measure/prompts/coreness_prompt.md` (summarized in Table A1). It sees the occupation's title, description and task list, and
nothing on technology. The normalized ranking is c = (K − rank)/(K − 1), from 0 for the most peripheral task to 1 for
the most core, where K is the occupation's number of tasks.

Columns `coreness_rank` and `coreness` of `measure/tasks/coreness_tasks.csv` (the baseline, Claude Fable 5.2, set in
`code/baseline_model.txt`) and of each model's `measure/models/<model>/data/task_measurement.csv`. The baseline file also carries the model's short
label for each task, its one-clause reason for each placement, and its statement of the occupation's scarce
contribution.

## 3. Technology classification

For each task, the model records whether a technology that can be deployed today performs nearly the whole task
(`FULL_TASK`) or a substantial identifiable component of it (`MAJOR_COMPONENT`), in a way that materially reduces the
human input, with the prompt in
`measure/prompts/technology_prompt.md` (summarized in Table A2; output schema `measure/prompts/technology_output_schema.json`). It
sees the occupation's title, description, sample job titles and task list, and nothing on coreness. There are four
classes (robotics, dedicated equipment, specialized software, AI) and 36 subclasses (Tables 1 and 4). For each task
that no technology performs in full, the model names the main bottleneck: capability, embodiment, authority or
interpersonal.

Baseline flags (Claude Fable 5.2) in `measure/tasks/technology_tasks.csv` (18,796 tasks):

| Flag | Definition | Tasks |
|---|---|---|
| `has_soft` | a specialized-software subclass performs the task in full or a substantial part of it | 3,318 (17.7%) |
| `has_equip` | a dedicated-equipment subclass does | 2,405 (12.8%) |
| `has_rob` | a robotics subclass does | 258 (1.4%) |
| `has_any_automation` | **past automation**: any of the three above | 5,871 (31.2%) |
| `has_ai` | **AI**: an AI subclass does | 2,162 (11.5%) |
| `prospective_ai` | **prospective AI**: AI, or capability as the main bottleneck | 6,581 (35.0%) |

`full_task` marks the 2,272 tasks a technology performs in full; the others have a `bottleneck_primary`
(embodiment 6,175, capability 5,688, authority 2,629, interpersonal 2,032). `tier1_classes` and `tier2_families` list
the classes and subclasses; `rationales` holds the model's reasons.

**Each model's task file.** `measure/models/<model>/data/task_measurement.csv` holds, for each of the four models,
the coreness ranking, the same technology flags and the fields behind them: the model's answer for each task
(`overall_exposure`, `substitution_scope`, `tier1_classes`, `tier2_families`, `automated_components`, `rationales`),
the bottleneck fields, and the prospective-AI fields. There the prospective-AI flag is
`current_plus_capability_tooling_ai`, the same definition as `prospective_ai` above.

## 4. From tasks to occupations

**Within an O\*NET occupation**, for a technology class with task flag d(x), weight ω(x) and coreness c(x):

- core exposure C = 2 Σ ω d c / Σ ω;
- peripheral exposure P = 2 Σ ω d (1 − c) / Σ ω;
- average exposure A = Σ ω d / Σ ω = (C + P)/2.

The factor of two makes C = P = A when exposure is unrelated to coreness and the weighted mean of c is one half.

**Crosswalk.** O\*NET occupations map to the 306 Census occupations (a slightly aggregated version of the occupation
system of Autor and Dorn 2013, adjusted for recent ACS codes) through the official crosswalks: O\*NET-SOC 2019 to SOC 2018, SOC 2010, Census 2010 and these
occupations, following the IPUMS list where the ACS folds a Census code into a broader one. All 923 O\*NET
occupations map, through 947 links; an O\*NET occupation with k Census destinations counts 1/k toward each (`afac2`).
File: `data/crosswalks/onet_to_occ1990dd.csv`.

**Wage-bill weights.** A Census occupation's exposure averages its O\*NET occupations' exposures, weighted by their
wage bill: employment times mean annual wage in the May 2025 national OEWS. OEWS employment in detailed codes without
an O\*NET counterpart goes to the matched codes of the same broad group, in proportion to their employment, with each
OEWS code counted once; O\*NET occupations sharing an OEWS code then split its wage bill equally. OEWS publishes no
national estimates for legislators (11-1031) and for fishing and hunting workers (45-3031); the code sets their
employment to 44,000 and 22,000. Codes without an annual mean wage (these two and four performer occupations paid by
the hour) get the employment-weighted mean annual wage of the other matched codes, each counted once
(`oews_by_onet` in `code/measurement/exposure_builder.py`). File: `data/crosswalks/onet_oews_weights.csv`
(`oews_weight`), written by `code/exposure/occupation_exposure.py`, which also writes each model's occupation exposure
files.

The occupation files in `measure/models/<model>/data/` hold the result. `code/stata/0_exposure.do`
repeats the aggregation from `measure/tasks/` and stops if it differs from them. Variables in `data/panel/occ_level`:
`inner_core_wp`, `inner_peri_wp`, `avg_exposure_wp` (past automation), `*_ai` (AI) and `*_aip` (prospective AI).

## 5. The Census and ACS occupation panel

The panels in `data/panel/occ_level*` and `data/panel/occ_group*` are built from the microdata as described here. The microdata
and the code of this step are not part of the package.

**Samples.** The 5 percent sample of the 1980 Census and the 2017, 2018 and 2019 ACS, pooled into one endpoint with
person weights divided by three; each year is deflated with its own price index.

**Screens.** Ages 16–65, outside institutional group quarters, excluding Alaska and Hawaii. People with missing
education are dropped, and from 2014 also non-Hispanic people coded as two or more races.

**Wage sample.** People who worked in the previous year with positive usual hours, weeks and wage and salary income,
excluding the self-employed and unpaid family workers.

**Hourly wages.** Annual wage and salary income divided by usual weekly hours times weeks worked, with weeks at the
midpoints of the reported interval (7, 20, 33, 43.5, 48.5, 51). Incomes at or above the top code ($75,000 in 1980,
$210,000 in each ACS year used) are set to 1.5 times the top code. Wages are in 2007 dollars, deflated by the PCE
price index (income year for the Census, survey year for the ACS), capped at 1.5 × top code / 1,750 hours in
1980 ($158) and at a flat $180 in the ACS, and floored at
$2. Within an occupation, each wage earner is weighted by person weight × usual hours × weeks.

**Occupation coding.** Each sample's codes map to the 306 occupations through the crosswalk for its classification
(the crosswalks of Autor, Chin, Salomons and Seegmiller 2024: the 1980 codes for the 1980 Census; the native 2010
codes for the 2017 ACS; the 2018 codes for the 2018 and 2019 ACS). Military occupations and people without an occupation are dropped. People out of work are counted in the
occupation of their current or last job, which IPUMS reports for those who worked in about the previous five years.

**Outcomes** (changes between 1980 and the pooled 2017–19 ACS):

| Variable | Definition |
|---|---|
| `change_wage` | log of the hours-weighted mean hourly wage (the log of the mean) |
| `change_lev_p{q}` | log hourly wage at percentile q = 5, 10, …, 95 |
| `change_var_lnwage` | variance of log hourly wages |
| `change_var_lnwage_res` | variance of the log wage minus the mean log wage of the worker's demographic group (gender × five age groups × five race and ethnicity groups × five education groups × nativity) |
| `change_occ_pop` | log private-sector wage and salary employment; undefined for five occupations with no private wage and salary workers in 1980 (codes 4, 227, 354, 355 and 423: chief executives, a code that holds public administrators; air traffic controllers and airfield operations specialists; postal service clerks; postal service mail carriers; and first-line supervisors of correctional officers, a code that holds sheriffs), which leaves 301 |
| `change_hours` | log annual hours worked by the occupation's wage earners |
| `change_college_share`, `change_grad_share` | shares of the occupation's hours worked by wage earners with a bachelor's degree or more, and with a graduate degree (five or more years of college in 1980), in levels (Table A14) |

The cell files add the outcomes of Table A13: `change_emppaid` (log paid employment, private and public),
`change_empraw` (log employment of all workers except unpaid family workers), `change_wage_res` (log mean residual
wage), `change_wage_ft` and `change_var_lnwage_ft` (full-time full-year workers, 35+ usual hours and 40+ weeks) and
`change_wkwage` (log mean weekly wage). They also carry `change_participation` (the employment-to-population ratio:
employment over employment plus unemployment plus people out of the labor force with a current or last occupation, in
levels), which `code/stata/alt_outcomes.do` estimates but the table does not report.

**Weight.** The number of wage earners in 1980 (`ipums_pop_1980`).

**Controls** (column (4) of Table 2 includes the first four):

| Variable | Definition |
|---|---|
| `icoh_bea21_vadded_87_16` | sectoral demand shifter: change in log value added, 1987–2016, across 21 BEA industries (Acemoglu and Restrepo 2022), averaged with the occupation's 1980 hours shares across industries and multiplied by 37/30 |
| `trade_shock_1980` | exposure to Chinese import competition: the 1991–2014 rise in industry exposure to imports from China (Autor, Dorn and Hanson 2013), averaged with the occupation's 1980 hours shares across industries |
| `ipums_sector_manufacturing_1980` | 1980 share of hours worked in manufacturing (1990 Census industries 100–392) |
| `high_skill_service_1980` | 1980 share of hours worked in finance, insurance and real estate, business and repair services and professional services (1990 Census industries 700–712, 721–760, 812–893) |

The demand shifter, trade exposure and high-skill-service share, with the occupation titles and broad groups, come
from the occupation file of Acemoglu and Restrepo (2022); the manufacturing share and the weight come from the 1980
Census.

## 6. Demographic cells

**Four cells** within each occupation: men or women × college degree or not (`data/panel/occ_group`). Cell outcomes follow
the occupation definitions, computed over the cell's workers; the percentiles are those of the cell's own wage
distribution. The weight is the cell's 1980 wage earners (`ipums_pop_1980`); exposure and controls are the
occupation's. Of 1,223 cells in 1980, 1,196 have wage outcomes at both endpoints.

**Sixteen cells** (`data/panel/occ_group16.dta`) split each cell further by race (white or not) and age (16–45 or 46–65); 4,497
have wage outcomes at both endpoints (Table A12).

## 7. Measurement statistics

`code/measurement/` computes the statistics of Section 2 and Appendix A.1 from the task-level files: the occupation
maps and scatters, exposure by wage percentile, the counts in Tables 1 and 4, the validation tables A6 and A7, the
agreement between models (A8) and the worked examples (A3–A5). Its README lists every input and output.
