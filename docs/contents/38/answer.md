# Agent Answer 38

Before step 7, the assignment brief was checked again. Step 5 requires surrogate keys **and an Unknown row** in the dimensions, and step 6 asks for the reason of the SCD type of **every** dimension. Both were missing, and they belong to steps 5 and 6, so they are fixed on their own branch `fix/dimension-requirements` (from `master`) before the fact load:

* Every dimension now has an Unknown member with surrogate key 0 (`dim_date`, `dim_province`, `dim_visitor_type`, `dim_data_source`, `dim_data_quality`; `dim_rainfall_band` already had one). Fact rows whose lookup fails will point to it.
* `design/star_schema.md` lists the SCD type of each dimension with the reason: `dim_province` Type 2 (Type 1 on names and region), `dim_data_source` Type 1, the others Type 0.

Steps 7 to 10 follow on stacked branches, each with its own pull request.

## Step 7: Load and reconciliation (`feat/fact-load`)

`src/load/load_facts.py` and notebook section 7 load the three facts into the step 5 DDL with surrogate key lookups (the province key is the version valid in the month; a failed lookup gets key 0): `fact_tourism` 14,476 rows, `fact_occupancy` 7,238, `fact_weather` 0 until the weather download.

`recon_results`: 50 checks PASS, 3 INFO, 0 FAIL.

* Row counts: 75,952 staging rows = 57,902 clean + 2 quarantined + 18,048 excluded; facts = 7,238 province months (x 2 visitor types).
* Totals: visitors, revenue and guests equal the clean data; yearly visitors and revenue computed straight from `stg_tourism` equal the facts for every year 2019 to 2026; national revenue is within 0.1% of the MOTS grand total row in all 34 MOTS months.
* Foreign keys: no orphans, `PRAGMA foreign_key_check` clean, no row uses an Unknown member except the rainfall band (INFO, no weather data yet).

The first version of the raw source check failed for 2025 because it took each year from the latest file that contains the year; the 2026 file only repeats Jan to Oct 2025. The check now takes the latest file per month, the same rule as the transform, and passes. Every dimension and fact is exported to CSV in `data/warehouse/csv/`.

## Step 8: Data mart and aggregate (`feat/data-mart`)

`src/mart/build_mart.py` and notebook section 8 create three views (`mart_tourism_monthly`, `mart_occupancy_monthly`, and the Central Region data mart `mart_central_tourism`) and two aggregate tables:

| Object | Rows | Yearly revenue per region query |
|---|---|---|
| `fact_tourism` (with joins) | 14,476 | about 5 ms |
| `agg_province_month` | 7,238 (50%) | about 2 ms |
| `agg_region_year` | 80 (0.55%) | under 0.1 ms |

All three give the same revenue total (15.55 trillion baht over Jan 2019 to Oct 2026).
