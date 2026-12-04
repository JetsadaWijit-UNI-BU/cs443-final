---
name: Project Status
description: "Current state of the repository: implemented capabilities, build health and environment, as last verified."
tags:
  - agents/state
related:
  - "[[open-work]]"
  - "[[known-issues]]"
updated: 2026-12-04
---

# Project Status

> [!abstract] Snapshot
> All 10 pipeline steps are implemented and merged. The warehouse builds from the raw files with 0 reconciliation failures. Remaining work is the weather data, the report, the formatted AI usage log and the video ([[open-work]]).

## Implemented Capabilities

- Sources: Kaggle CSV (Jan 2019 to Feb 2023), MOTS Excel (Jan 2023 to Oct 2026), holidays JSON, policy CSV (created from news reports): complete. Weather JSON: not downloaded.
- Profiling: 22 checks across 6 DQ dimensions: complete.
- Staging: `stg_tourism` 75,952, `stg_holiday` 213, `stg_policy` 110, `stg_weather` 0.
- Transform: 14 rules, `clean_tourism` 57,902, `quarantine_tourism` 2.
- Model: 3 facts, 6 dimensions, `dim_province` 188 rows (SCD Type 2), see [[pipeline-steps]].
- Load: `fact_tourism` 14,476, `fact_occupancy` 7,238, `fact_weather` 0; `recon_results` 50 PASS, 3 INFO, 0 FAIL.
- Mart: 3 views, `agg_region_year` 80, `agg_province_month` 7,238.
- OLAP: 10 queries. Dashboard: 5 KPIs, 7 charts, 4 filters, 6 insight cards.
- Docs: root `README.md` covers the project guide; wiki and presentation scripts in `wiki/`.

## Build and Test Health

| Check | Command | Last Result | Verified |
|---|---|---|---|
| Pipeline steps 2 to 8 | [[run-pipeline]] | pass, 0 FAIL in `recon_results` | 2026-12-04 |
| Notebook Run All | [[test-pipeline-notebook]] | not run | |

## Versions and Environment

- Python 3.13 in the cloud container; packages from `requirements.txt` (`pandas>=2.0`, `openpyxl>=3.1`, `pyarrow>=14.0`, `requests>=2.31`, `holidays>=0.60`, `plotly>=5.24`).
- The cloud container cannot reach data.go.th, mots.go.th or open-meteo.com; the owner downloads blocked sources manually.
- No CI is configured.

## Last Change

- [[2026-12-04-rebuild-agent-docs|Rebuild agent docs]]
