---
name: Pipeline Steps
description: The 10 warehouse steps, the module that implements each one and the tables it writes.
tags:
  - agents/domain
  - area/pipeline
related:
  - "[[run-pipeline]]"
  - "[[pipeline-notebook]]"
source-paths:
  - src/
updated: 2026-12-04
---

# Pipeline Steps

Each step reads what the previous step wrote in `data/warehouse/tourism_dw.db`. Run order: [[run-pipeline]].

| Step | Module | Writes |
|---|---|---|
| 2 Profiling | `src/profiling/profile_sources.py` | `data/profiling/*.csv` |
| 3 Staging | `src/staging/build_staging.py` | `stg_tourism`, `stg_holiday`, `stg_policy`, `stg_weather`, `stg_extract_log` |
| 4 Transform | `src/transform/clean.py` | `clean_tourism`, `clean_province`, `clean_holiday`, `clean_weather`, `dq_log` (DQ01 to DQ14), `quarantine_tourism` |
| 5 Dimensions | `src/model/build_dimensions.py`, `src/model/schema.py` | `dim_date`, `dim_visitor_type`, `dim_data_source`, `dim_rainfall_band`, `dim_data_quality`, `meta_data_dictionary`, `design/data_dictionary.md` |
| 6 SCD | `src/model/scd_province.py` | `dim_province` (SCD Type 2) |
| 7 Load | `src/load/load_facts.py` | `fact_tourism`, `fact_occupancy`, `fact_weather`, `recon_results`, `data/warehouse/csv/` |
| 8 Mart | `src/mart/build_mart.py` | `mart_tourism_monthly`, `mart_occupancy_monthly`, `mart_central_tourism`, `agg_region_year`, `agg_province_month` |
| 9 OLAP | `src/olap/queries.py` | Query results and interpretations (printed) |
| 10 Dashboard | `src/dashboard/build_dashboard.py` | `docs/dashboard/index.html`, `docs/css/dashboard/style.css`, `docs/scripts/dashboard/script.js`, `docs/scripts/dashboard/plotly.min.js` |

## Rules and Invariants

- Every dimension has an Unknown row with surrogate key 0; a failed lookup points to key 0, never drops the row.
- Facts join the `dim_province` version valid in their month (`month_start_date BETWEEN effective_from AND effective_to`).
- `recon_results` must have 0 FAIL rows.
- Design detail and SCD type per dimension: `design/star_schema.md`.
- Dashboard charts follow: one axis per chart, fixed series colors, a legend for two or more series, dark mode. Its CSS and JS are strings in `src/dashboard/build_dashboard.py`; never edit the generated files.
