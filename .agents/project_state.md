---
name: Project State
description: Decisions made so far and the next step, so a new session can continue seamlessly
---

# Project State

Read the full log in `docs/agents-log/contents/{n}/` for detail. Update this file whenever a decision is made.

## Decisions

* **Domain:** Thai tourism and hotel occupancy (coffee domain is forbidden).
* **Target users:** executives of the Tourism Authority of Thailand or the Thai Hotels Association.
* **Focus:** Central Region, because the owner lives in Samut Prakan (a Central Region province). The warehouse loads all 77 provinces so the fact table passes 10,000 rows; other regions serve as a benchmark.
* **Business questions:**
  1. Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year?
  2. How does seasonality affect hotel occupancy, and which months are high or low season?
  3. Does weather or rainfall affect visitor numbers and occupancy?
  4. Do long holidays and festivals really increase visitor numbers?
  5. How do government promoted secondary provinces grow compared with main provinces? (SCD Type 2)
* **Code format:** `src/pipeline.ipynb` is self contained (runs alone, including on Google Colab); the `.py` and `.sql` files are kept with the same logic.
* **History:** keep git history as is (no rewrite to purge `data.zip`).

## Sources

| Source | Format | Coverage | Status |
|---|---|---|---|
| Kaggle Thailand domestic tourism (`data/raw/kaggle/`, use v2) | CSV | Jan 2019 to Feb 2023, 77 provinces | In repo |
| MOTS monthly by province (`data/raw/mots/*_monthly_province.xlsx`) | Excel | 2023 to Oct 2026 | In repo |
| Thai public holidays (`data/raw/holidays/`) | JSON | 2019 to 2026 | In repo |
| Open Meteo daily weather (`data/raw/openmeteo/`) | JSON | 2019 to Oct 2026 | Pending: owner runs `python -m src.extract.fetch_weather` locally |
| Secondary tourism cities policy (`data/raw/policy/`) | CSV | 2018 list and 2024 tax incentive, for SCD Type 2 | In repo (compiled from news reports) |

Expected fact grain: province x month x visitor type (Thai, foreign), about 14,476 rows.

## Environment notes

* The cloud container cannot reach data.go.th, mots.go.th or open-meteo.com; PyPI works. The owner downloads blocked sources manually.

## Source profiling findings (step 2)

Outputs in `data/profiling/`. 22 checks across 6 DQ dimensions; key problems:

* Kaggle: trailing spaces in English names (30,400 rows), 2 negative values (Nakhon Pathom revenue_foreign = -4,250 in Jul and Aug 2021), 1,648 zeros (COVID 19).
* MOTS: subtotal rows mixed with provinces, two misspelled provinces (ประจวบศิรีขันธ์, ศรีษะเกษ), revenue in million baht, Buddhist Era sheet names, 2026 Apr to Oct preliminary.
* Kaggle vs MOTS for Jan and Feb 2023: 1,228 of 1,232 values differ (Kaggle holds earlier figures; MOTS holds revised ones). MOTS files agree with each other on overlapping years.
* Holidays: 8 National Children's Day observances are not days off; 39 substitution days.

**Decision:** MOTS revised figures are the source of truth from Jan 2023; Kaggle covers Jan 2019 to Dec 2022. Kaggle Jan and Feb 2023 values are logged for reconciliation only.

**Decision (negatives and zeros):** quarantine the 2 negative values with a DQ log entry; keep the 1,648 zeros as real values flagged `is_zero` and `is_covid_period` (COVID 19 period Mar 2020 to Sep 2022).

## Transform findings (step 4)

14 rules in `src/transform/clean.py`, logged in `dq_log`. `clean_tourism` has 57,902 rows (77 provinces x 94 months x 8 variables, minus 2 quarantined). Kaggle puts Sisaket in the south, so regions come from the MOTS regional grouping (central 18 including Bangkok and the west, east 8, north 17, northeast 20, south 14).

## Dimensional design (step 5)

Design in `design/star_schema.md`. Facts: `fact_tourism` (province x month x visitor type, 14,476 rows), `fact_occupancy` and `fact_weather` (province x month). Dimensions: `dim_date` (month grain with season, COVID phase, holidays, long weekends), `dim_province` (SCD Type 2), `dim_visitor_type`, `dim_data_source`, `dim_rainfall_band`, `dim_data_quality` (junk). DDL and data dictionary in `src/model/schema.py`; facts are loaded in step 7. Every dimension has an Unknown row with surrogate key 0; SCD type per dimension is in the design file.

## Slowly changing dimension (step 6)

`dim_province` is SCD Type 2 on `is_secondary_city` and `promotion_status` (Type 1 on names and region), built by `src/model/scd_province.py` from `data/raw/policy/2018_2024_secondary_city_policy.csv` (compiled by hand from cited news reports; owner should verify). 188 rows (Unknown member plus 187): 22 main provinces with 1 version; 55 secondary provinces with 3 versions (secondary city from 2018, tax incentive 1 May to 30 Nov 2024, secondary city again from 1 Dec 2024). Every province has exactly one version for every month.

## Load and reconciliation (step 7)

`src/load/load_facts.py` loads `fact_tourism` (14,476 rows), `fact_occupancy` (7,238) and `fact_weather` (0 until the weather download) with surrogate key lookups (SCD Type 2 lookup for the province, Unknown = 0). `recon_results` has 50 PASS and 3 INFO checks: row counts from staging to facts, totals against clean data, yearly totals computed straight from staging, national monthly revenue within 0.1% of the MOTS grand total row, and no orphan foreign keys. The rainfall band is Unknown for every row until the weather data exists. CSV exports go to `data/warehouse/csv/`.

## Data mart and aggregate (step 8)

`src/mart/build_mart.py`: views `mart_tourism_monthly`, `mart_occupancy_monthly`, `mart_central_tourism` (Central Region data mart); aggregate tables `agg_region_year` (80 rows) and `agg_province_month` (7,238 rows, Thai and foreign rolled up with occupancy). The same yearly revenue per region question gives the same total from the fact (14,476 rows) and both aggregates.

## OLAP queries (step 9)

10 queries in `src/olap/queries.py` cover roll-up, drill-down, slice, dice, pivot and window functions for Q1 to Q5. Key findings (data as of 2026-11-29): Central is the only region below 2019 revenue in 2025 (91.3%) because Bangkok fell; small Central provinces grow fastest; December is the high season and the rainy season (May to Oct) the low; months with 2 or more long weekends draw 4.4% more Thai visitors; during the 2024 tax incentive secondary provinces grew less than main ones (12.1% vs 21.4%). Q3 by rainfall waits for the weather data.

## Dashboard and insight (step 10)

`src/dashboard/build_dashboard.py` writes `docs/dashboard/index.html`, `docs/css/dashboard/style.css` and `docs/scripts/dashboard/` (`script.js`, `plotly.min.js`): 5 KPI tiles, 7 charts (revenue and growth by province, monthly revenue, occupancy heatmap, occupancy by season, long weekend visitor index, secondary vs main indexed to 2019), filters for region, province, visitor type and year, a table view, and 6 insight cards with recommendations whose numbers are computed from the warehouse. Default view: Central Region, 2025. Q3 uses the TMD season until the weather data is loaded.

## Next step

Steps 7 to 10 are built on stacked branches `feat/fact-load`, `feat/data-mart`, `feat/olap-queries` and `feat/dashboard` (on top of `fix/dimension-requirements`), each with a pull request the owner reviews before merging. After that: load the weather data, then the report, `report.html` and the presentation.
