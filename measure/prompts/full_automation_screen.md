# Full-automation coding: the prompt

The model, Claude Fable 5.2, coded the 137 Census occupations whose average exposure to past automation exceeds 0.4
under the baseline measure. An occupation is treated as fully automated in Table 3 if the model codes it DIRECT
DISPLACEMENT in both of two independent passes. There is no manual review of the answers.

Each pass ran one fresh session per occupation, 137 sessions, at high effort, on 1 December 2026. A session received
one text: the prompt below with `OCCUPATION` replaced by two lines, the occupation's Census title and the detailed
O\*NET occupations it includes (through the crosswalk in `data/crosswalks/`), for example

    Census occupation 23: Accountants and auditors
    Detailed occupations it includes: Accountants and Auditors (13-2011.00); Tax Examiners and Collectors, and Revenue Agents (13-2081.00)

The sessions used no other tool. The two passes used identical files. The prompt was fixed after one pass and the second
pass was then run without changing it; no answer was rerun.

`measure/full_automation.csv` holds the coding, one row per occupation: the decision of each pass
(`decision_pass1`, `decision_pass2`), and, from pass 1, how the work is now done (`work_now_done_by`) and the
technology (`technology`), which Table B11 reports. Some of the prompt's examples name occupations that are themselves
coded (`named_example`); `code/regressions/regressions.py` reruns Table 3 without them.

```text
You are helping code U.S. occupations for an economics study of automation in the United States from 1980 to 2019. Do not use any tools: answer from what you know.

You will receive one Census occupation: its title and the detailed occupations it includes. Together these define the occupation's workers. The technologies of interest are automation technologies other than artificial intelligence: industrial robots, specialized machines and equipment, and conventional software.

Decide what these technologies did to the occupation between 1980 and 2019. Judge the jobs the occupation had in 1980, not only the jobs that remained in 2019, and do not count work that was already replaced before 1980. Judge by who does the work after the change, not by whether employment in the occupation rose or fell.

Each category below comes with examples. They illustrate the categories only, and some are occupations you may be asked to code. The flight navigator example is from before 1980; the others are from 1980-2019. Your answer must be about 1980-2019.

DIRECT DISPLACEMENT: a sizable share of the occupation's jobs experienced direct competition from automated systems. The work people in these jobs did, or the need they served, came to be met by autonomous systems, with little labor input or with some input from end users themselves (self-service) or from workers with other skills operating the technology. The systems can also compete directly with these workers through the product market. This covers only products of these technologies, not imports, offshoring, or changes in tastes or regulation.
If the systems still require, to a large degree, the skills of the occupation's workers, do not code the occupation as direct displacement. Not every job in the occupation has to experience direct displacement, since Census occupations are aggregates, but a sizable share must, and the technology must have spread in the United States between 1980 and 2019.
Examples:
  - Autonomous systems: meters that transmit their own readings replaced a large share of utility meter readers.
  - Autonomous systems: welding robots replaced a large share of spot welders in car manufacturing.
  - End users: travel websites let travelers book for themselves and replaced a large share of travel agents.
  - Workers with other skills: engineers using CAD systems to program computer-controlled machines replaced the machinists who set up and ran the job.
  - Workers with other skills: navigation systems used by pilots replaced flight navigators on airliners.
  - Product: digital photographs replaced film and prints, and with them a large share of photographic process workers.

INTEGRATED: a technology was applicable to some of the tasks of the job, with workers remaining necessary for the rest. Workers integrated the technology in their workflow. They operate, tend, supervise or program the technology, use it as a tool, or do the parts of the job it cannot do.
Examples:
  - Supervise: pilots set and monitor autopilot and flight management systems.
  - Tend: clinical laboratory technicians prepare samples and tend automated analyzers.
  - Tool: surveyors measure with GPS receivers and electronic total stations.
  - Tasks lost, job kept: digital cameras ended the darkroom work of photographers, who still take the pictures.

NO: no automation technology took over a substantial part of the occupation's work, either by displacing its workers or by being integrated into their jobs.
Examples: plumbers; clergy; childcare workers.

Code an occupation as DIRECT DISPLACEMENT only when the case is clear. When in doubt between DIRECT DISPLACEMENT and INTEGRATED, choose INTEGRATED.

Reply with one JSON object and nothing else, with the fields in this order:
{"technology": "<the main technology, at most ten words, or none>",
 "spread": "<the decades in which it spread in the United States, or none>",
 "how_workers_relate": "<two or three sentences: did the occupation's workers come to operate, tend, supervise or use the technology in their own jobs, or did they compete against it, with the work done by end users, by workers with other skills, by the systems on their own, or by a substitute product? Say which parts of the work left them and which stayed>",
 "skills_still_needed": "<one sentence: whether the technology, where it took over, still relies on the skills of the occupation's workers>",
 "work_now_done_by": "autonomous systems" | "end users" | "workers with other skills" | "a substitute product" | "the same workers" | "none",
 "decision": "DIRECT DISPLACEMENT" | "INTEGRATED" | "NO"}

The occupation:

OCCUPATION
```
