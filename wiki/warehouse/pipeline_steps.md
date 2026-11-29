# Pipeline Steps

The pipeline follows the 10 steps of the assignment. Row counts are from the build of 29 November 2026.

| Step | Code | Writes |
|---|---|---|
| 1. Business requirements | `ROADMAP.md` | Five business questions (Q1 to Q5) for the Central Region |
| 2. Source profiling | `src/profiling/` | `data/profiling/*.csv` |
| 3. Extract to staging | `src/staging/` | `stg_tourism` (75,952), `stg_holiday` (213), `stg_policy` (110), `stg_weather` (0), `stg_extract_log` |
| 4. Transform and data quality | `src/transform/` | `clean_tourism` (57,902), `clean_province` (77), `clean_holiday`, `clean_weather`, `dq_log` (14 rules), `quarantine_tourism` (2) |
| 5. Dimensional design | `src/model/`, `design/` | `dim_date`, `dim_visitor_type`, `dim_data_source`, `dim_rainfall_band`, `dim_data_quality`, `meta_data_dictionary`, `design/data_dictionary.md` |
| 6. Slowly changing dimension | `src/model/scd_province.py` | `dim_province` (188 rows, SCD Type 2) |
| 7. Load and reconciliation | `src/load/` | `fact_tourism` (14,476), `fact_occupancy` (7,238), `fact_weather` (0), `recon_results`, `data/warehouse/csv/` |
| 8. Data mart and aggregate | `src/mart/` | Views `mart_tourism_monthly`, `mart_occupancy_monthly`, `mart_central_tourism`; tables `agg_region_year`, `agg_province_month` |
| 9. OLAP queries | `src/olap/` | 10 queries with interpretations (shown in the notebook) |
| 10. Dashboard and insight | `src/dashboard/` | `docs/dashboard/index.html`, `docs/css/dashboard/style.css`, `docs/scripts/dashboard/script.js`, `docs/scripts/dashboard/plotly.min.js` |

## Business questions

1. Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year?
2. How does seasonality affect hotel occupancy, and which months are high or low season?
3. Does weather or rainfall affect visitor numbers and occupancy?
4. Do long holidays and festivals really increase visitor numbers?
5. How do government promoted secondary provinces grow compared with main provinces?

Progress on each step is tracked in [`ROADMAP.md`](../../ROADMAP.md).
