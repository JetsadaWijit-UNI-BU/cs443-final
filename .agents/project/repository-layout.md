---
name: Repository Layout
description: Where code, data, design, docs and deliverables live in this repository.
tags:
  - agents/domain
  - area/project
related:
  - "[[pipeline-notebook]]"
  - "[[docs-site]]"
  - "[[human-documentation]]"
source-paths:
  - src/
  - data/
  - design/
  - docs/
  - wiki/
  - reference/
updated: 2026-12-04
---

# Repository Layout

| Path | Content |
|---|---|
| `src/pipeline.ipynb` | Self contained end to end pipeline, the main deliverable ([[pipeline-notebook]]) |
| `src/config.py` | Shared paths and the analysis window (January 2019 to October 2026) |
| `src/extract/` | Download raw sources (`fetch_holidays.py`, `fetch_weather.py`) |
| `src/profiling/` | Raw readers and source profiling, step 2 |
| `src/staging/` | `stg_*` tables with `source_system`, `source_file`, `source_row`, step 3 |
| `src/transform/` | `clean_*` tables, `dq_log`, `quarantine_tourism`, step 4 |
| `src/model/` | `schema.py` (DDL, data dictionary, bus matrix), dimension builds, `scd_province.py`, steps 5 and 6 |
| `src/load/` | Facts, `recon_results`, CSV export, step 7 |
| `src/mart/` | `mart_*` views, `agg_*` tables, size comparison, step 8 |
| `src/olap/` | `OLAP_QUERIES` and `INTERPRETATIONS`, step 9 |
| `src/dashboard/` | Builds the dashboard files under `docs/`, step 10 |
| `data/raw/` | Raw files exactly as downloaded, described in `data/raw/README.md`. Never edit them |
| `data/profiling/` | Profiling outputs (`source_inventory.csv`, `column_profile.csv`, `dq_issues.csv`, `source_overlaps.csv`) |
| `data/warehouse/` | Generated SQLite `tourism_dw.db` and `csv/`; ignored by `.gitignore` |
| `design/` | `star_schema.md` and generated `data_dictionary.md` |
| `docs/` | Static site: dashboard and agents log ([[docs-site]]) |
| `wiki/` | Human documentation ([[human-documentation]]) |
| `reference/` | Assignment brief (`.docx` and `project_guide_th.md`) and the Data Cafe workshop; never use its domain or data |
| `README.md` | Everything the lecturer needs ([[human-documentation]]) |
| `ROADMAP.md` | Progress checklist and deliverables; tick items as steps finish |
| `INSTRUCTION.md` | Course requirements summary |
| `requirements.txt` | Python dependencies |

## Rules

- Put all code under `src/`.
- Create `report.html` in the root only after all work is finished, with CSS and JS inline.
- Regenerate `design/data_dictionary.md` whenever `src/model/schema.py` changes.
- Update an entry in `INTERPRETATIONS` (`src/olap/`) whenever its query result changes.
