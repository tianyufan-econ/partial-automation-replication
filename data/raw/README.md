# Third-party files

Every file here is public. Each keeps its source's terms; please cite the source when you use it.

| File | Source | Original | Terms |
|---|---|---|---|
| `onet/Task Ratings.xlsx`, `Task Statements.xlsx`, `Tasks to DWAs.xlsx`, `DWA Reference.xlsx` | O\*NET 30.2 Database, U.S. Department of Labor, Employment and Training Administration, https://www.onetcenter.org/database.html | the files of the same names | CC BY 4.0; attribution in `LICENSE.md` |
| `oews/national_M2025_dl.xlsx` | U.S. Bureau of Labor Statistics, Occupational Employment and Wage Statistics, May 2025 national estimates, https://www.bls.gov/oes/tables.htm | `oesm25nat.zip` | Public domain; BLS asks to be cited |
| `external/full_labelset.tsv` | Eloundou, Manning, Mishkin and Rock (2024), "GPTs are GPTs", *Science*; https://github.com/openai/GPTs-are-GPTs (commit 0471612) | `data/full_labelset.tsv` | MIT License, Copyright (c) 2024 OpenAI; full notice in `external/LICENSE-GPTs-are-GPTs.txt` |
| `external/brynjolfsson_sml_2018/autoScores.csv` | Suitability for machine learning of Brynjolfsson, Mitchell and Rock (2018), *AEA Papers and Proceedings*, as carried in the same repository | `data/autoScores.csv` | MIT License, Copyright (c) 2024 OpenAI; full notice in `external/LICENSE-GPTs-are-GPTs.txt`; details in `external/brynjolfsson_sml_2018/README.txt` |
| `external/aioe_appendix.xlsx` | Felten, Raj and Seamans (2021), "Occupational, industry, and geographic exposure to artificial intelligence", *Strategic Management Journal* 42(12); https://github.com/AIOE-Data/AIOE | `AIOE_DataAppendix.xlsx` | No licence stated; the authors ask users to cite the paper |
| `external/exposure_by_occ1990dd_lswt2010.dta` | Webb (2020), "The Impact of Artificial Intelligence on the Labor Market"; the author's occupation file, as posted at https://github.com/demirev/ai-products | `exposure_by_occ1990dd_lswt2010.csv` (saved as .dta, values unchanged) | No licence stated; cite the paper |
| `external/external_measures_occ1990dd_18.csv` | Assembled by the authors on the 306 occupations from: routine task intensity and task inputs of Autor and Dorn (2013), https://www.ddorn.net/data.htm; automation patents and new work of Autor, Chin, Salomons and Seegmiller (2024), https://doi.org/10.7910/DVN/7RYD2E; the Felten and Webb measures above | | Cite the source papers |
| `crosswalks/adj_occ1990_occ1990dd_18_system.dta` | Autor, Chin, Salomons and Seegmiller (2024), "New Frontiers: The Origins and Content of New Work, 1940–2018", *Quarterly Journal of Economics*; replication package https://doi.org/10.7910/DVN/7RYD2E | the file of the same name | Dataverse record under CC0 1.0; cite the paper |

## Sources used but not in this folder

| Source | Use | Where |
|---|---|---|
| IPUMS USA, version 16.0 (1980 Census 5% sample; ACS 2017–2019) | Outcomes, controls and weights of the panels | Not redistributed; the panels in `data/panel/` are aggregates of it (citation in `LICENSE.md`) |
| Acemoglu and Restrepo (2022); Autor, Dorn and Hanson (2013) | Controls: sectoral demand shifter, Chinese import competition, high-skill-service share | Columns of the panels in `data/panel/` |
| O\*NET task text and task weights | The tasks the models ranked | `measure/onet_tasks.csv`, built from `onet/` |

`docs/DATA_CONSTRUCTION.md` describes how each was used.
