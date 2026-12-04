# Presentation Script (English): `src/pipeline.ipynb`

Walk through the notebook top to bottom. Cell numbers below count every cell (markdown and code) from 0, as they appear in Jupyter. "Show" is what is on screen; "Say" is the script. A full walk through takes 15 to 20 minutes; the video must be **5 to 10 minutes**, so use the short version at the end of this page for the recording.

---

## Opening (cell 0, title)

**Show:** the title cell and the 10 step table.

**Say:** "Our project is a mini data warehouse for Thai tourism and hotel occupancy. The target users are executives at the Tourism Authority of Thailand and the Thai Hotels Association. We focus on the Central Region and use the other regions as a benchmark. The whole pipeline is this one notebook, following the 10 steps in the table, and it runs end to end with Run All."

---

## Step 0. Setup (cells 1 to 2)

**Cell 1 (markdown):** "The notebook is self contained, so it also runs on Google Colab."

**Cell 2 (code):** installs missing packages (`holidays`, `openpyxl`, `plotly`, `requests`), finds the repository root, and downloads every file under `data/raw/` from GitHub, skipping files that already exist.

**Say:** "Anyone can reproduce our results. The first cell fetches the raw data from our public repository, so no manual download is needed."

---

## Step 1. Business requirements (cell 3)

**Say:** "We answer five business questions:
1. Which Central provinces earn the most revenue and grow fastest?
2. How does seasonality affect hotel occupancy?
3. Does rain affect visitors and occupancy?
4. Do long holidays really increase visitors?
5. Do government promoted secondary provinces grow faster than main provinces? This one needs a Slowly Changing Dimension Type 2."

---

## Extract raw sources (cells 4 to 9)

| Cell | What it does | Say |
|---|---|---|
| 4 | Explains the sources | "Tourism data comes from Kaggle (CSV, 2019 to 2023) and the Ministry of Tourism and Sports, MOTS (Excel, 2024 to 2026). Holidays and weather are extracted by code." |
| 5 | `fetch_thai_holidays`, `extract_holidays` | "Thai public holidays come from the Python `holidays` package and are saved as JSON with source, license and extraction date." |
| 6 | Runs the holiday extract only if the file is missing | "Every extract step is skipped when the file exists, so the notebook also works offline." |
| 7 | Open Meteo geocoding and daily weather archive (`temperature`, `precipitation_sum`, `rain_sum`, `precipitation_hours`) with retry on rate limit | "Weather comes from the Open Meteo API, per province and per day, also saved as JSON." |
| 8 | Runs the weather extract, skips on no internet | |
| 9 | Lists all raw files | "So we have at least three real sources in three formats: CSV, Excel and JSON." |

---

## Step 2. Source profiling (cells 10 to 21)

**Cell 10:** "Before cleaning anything, we profile every source as it is and save four files to `data/profiling/`."

**Cells 11 to 12, raw readers:** "We read values exactly as they are. The MOTS workbook has one sheet per month with Thai month names and Buddhist Era years, such as `ม.ค. 2567 (R)`. `parse_sheet_name` turns that into month, year and status (R revised, P preliminary). `MOTS_METRICS` maps the eight MOTS columns to the Kaggle variable names."

**Cells 13 to 14, profiling functions:** "`column_profile` gives type, nulls, distinct values, min and max per column. We also list known MOTS problems: regional subtotal rows and two misspelled provinces."

**Cell 15, `source_inventory` table.** Key columns:
- `source`, `rows`, `columns`: size of each raw source.
- `grain`: what one row means.
- coverage (first and last month), `provinces`, null counts and duplicate keys.

**Cell 16, `column_profile` table.** Key columns: `column`, `dtype`, `null_count`, `distinct_count`, `min`, `max`, `example`.
**Say:** "This is where we found, for example, that MOTS revenue is in million baht while Kaggle is in baht."

**Cells 17 to 19, DQ issues.** Key columns: `issue`, `dq_dimension` (accuracy, consistency, validity, uniqueness, completeness), `affected_rows`, `example`.
**Say:** "These are problems we actually found in the data, not theoretical ones. Cell 19 counts them by DQ dimension."

**Cells 20 to 21, `source_overlaps`.** "Where Kaggle and MOTS cover the same province and month, we compare the values. This tells us which source to trust for overlapping periods."

---

## Step 3. Extract to staging (cells 22 to 27)

**Cell 22:** "Staging changes only the shape, never the values. Every row gets `source_system`, `source_file` and `source_row`, so any number in the warehouse can be traced back to the exact file, sheet and row. Re-running replaces the tables, so it is idempotent."

**Cell 23:** staging functions. `STG_TOURISM_COLS` is the shared schema for both tourism sources: `period_raw`, `year_be`, `month_no`, `data_status`, raw province and region names, `variable`, `value` (long format).

**Cell 24, `stg_extract_log`:** one row per load with table, source and row count.

**Cell 26:** row counts per staging table and source read back from SQLite. Also defines the `sql()` helper used for the rest of the notebook.
**Cell 27:** three sample rows from each tourism source. "Note the raw Thai names and the raw units are still here."

---

## Step 4. Transform and data quality (cells 28 to 34)

**Cell 28 (rule table):** "We apply data quality rules DQ01 onward. Each rule writes a row to `dq_log`, and invalid rows go to `quarantine_tourism` with a reason instead of being silently deleted." Highlight a few:
- DQ02: drop MOTS subtotal rows; totals are recomputed in the warehouse.
- DQ03: fix the two misspelled provinces.
- DQ05: Kaggle puts Sisaket in the south; we take the region from MOTS.
- DQ06: Buddhist Era to Common Era dates.
- DQ07: MOTS revenue x 1,000,000 to baht.
- DQ08: Kaggle until Dec 2022, MOTS from Jan 2023; the latest file wins.

**Cell 29:** the transform code (`DQLog` class, region mapping, units).

**Cell 30, `dq_log` table.** Key columns: `rule_id`, `rule_name`, `dq_dimension`, `table_name`, `rows_affected`, `action`.
**Say:** "This is our audit trail: how many rows each rule touched."

**Cell 32, `quarantine_tourism`:** the rejected rows with their reason.

**Cell 33, clean data summary.** Key columns: `source_system`, `first_month`, `last_month`, `provinces` (77), `row_count`, `zero_values`, `covid_period_values`.
**Say:** "Zeros are flagged, not removed, because during COVID a zero is a real value."

**Cell 34:** provinces per region after the fix.

---

## Step 5. Dimensional design (cells 35 to 44)

**Cell 35:** "We follow Kimball's four steps.
- Grain: `fact_tourism` is one province, one month, one visitor type: 77 x 94 months x 2 = 14,476 rows, Jan 2019 to Oct 2026.
- Occupancy has no visitor type, so it gets its own `fact_occupancy`, to avoid double counting. Weather has `fact_weather`. Three facts sharing dimensions is a galaxy schema.
- Six dimensions: `dim_date`, `dim_province` (SCD2), `dim_visitor_type`, `dim_data_source`, `dim_rainfall_band`, and `dim_data_quality` as a junk dimension.
- Every dimension has an Unknown row with key 0, so a failed lookup is never dropped."

**Cell 36, DDL:** "Real primary and foreign keys in SQLite." Point at `dim_date`: `date_key` (yyyymmdd), `year_be`, `tmd_season`, `covid_phase`, `holiday_count`, `long_weekend_count`. These are the attributes that answer Q2 and Q4.

**Cell 37:** constants: Thai Meteorological Department seasons, rainfall bands (Dry < 50 mm, Moderate, Wet, Very wet >= 300 mm), visitor types, Unknown rows.

**Cell 38, bus matrix:** "Rows are business processes, columns are dimensions; a mark means the fact uses that dimension. This shows which dimensions are conformed across facts."

**Cell 40, data dictionary:** table, column, type, description for every warehouse column.

**Cell 42, `dim_date` for 2024:** "One row per month. For example April shows Songkran in `holiday_names` and its `long_weekend_count`."

**Cell 43:** the three small dimensions. `dim_data_source` has the status label (Kaggle published, MOTS revised, MOTS preliminary).

**Cell 44, `dim_data_quality`:** flag combinations such as `is_zero` and `is_preliminary`, so the dashboard can filter out preliminary figures.

---

## Step 6. Slowly changing dimension (cells 45 to 51)

**Cell 45:** "`dim_province` is SCD Type 2. `is_secondary_city` and `promotion_status` keep history, because we want to compare growth before and during a campaign. Names and region are Type 1, simply overwritten. The policy source is the list of 55 secondary provinces from 2018 and the 2024 tax incentive, May 1 to Nov 30, 2024."

**Cell 46:** `apply_scd2()`: when a Type 2 attribute changes, close the current row (`effective_to` = day before, `is_current` = 0) and insert a new row with a new surrogate key and `version + 1`. Open ended rows use `9999-12-31`.

**Cell 47, versions summary.** Columns: `effective_from`, `effective_to`, `promotion_status`, `provinces`.
**Say:** "You can see the periods: before the incentive, during it, and after."

**Cell 49, Lopburi vs Bangkok.** Key columns: `province_key` (surrogate), `province_eng`, `is_secondary_city`, `promotion_status`, `effective_from`, `effective_to`, `is_current`, `version`.
**Say:** "Lopburi is a secondary province, so it has several versions with different keys. Bangkok never changed, so it has one."

**Cell 51, check.** Columns: `province_months`, `with_one_version`, `with_gap_or_overlap`. "The last column must be 0: every province matches exactly one version in every month."

---

## Step 7. Load and reconciliation (cells 52 to 57)

**Cell 52:** "Business keys become surrogate keys. The province key is the version valid in that month. Then we reconcile: row counts, totals against clean data, totals against the raw staging data computed independently, national revenue against the MOTS grand total within 0.1%, and foreign key checks."

**Cell 53:** load code: `rainfall_band_key`, `province_key_lookup`, and which keys each fact has.

**Cell 54, summary:** count of checks per `check_group` and `status` (PASS, WARN, FAIL).

**Cell 55, `recon_results`.** Key columns: `check_group`, `check_name`, `expected`, `actual`, `difference`, `status`.
**Say:** "Every check passes, so the numbers in the warehouse equal the source."

**Cell 56:** asserts no FAIL, then row counts of the three facts (14,476 for `fact_tourism`).

**Cell 57, Lopburi sample:** April, May and December 2024. "The same province shows a different `promotion_status` in May (during the incentive) than in April. That is SCD2 working in the fact table."

---

## Step 8. Data mart and aggregate (cells 58 to 65)

**Cell 58:** "Views for the mart: `mart_tourism_monthly`, `mart_occupancy_monthly`, and `mart_central_tourism` for our target users. Views store no data, so they are always in sync. Aggregates: `agg_region_year` and `agg_province_month`, which feeds the dashboard."

**Cell 59:** mart SQL; note the derived `revenue_per_visitor`.

**Cell 60:** list of mart objects with type and row count.

**Cell 62, size comparison.** Columns: source object, rows scanned, time, and the answer. "Same question, same answer, from far fewer rows and less time."

**Cell 64, `agg_region_year` 2025:** `region_eng`, `year`, `visitor_type`, `visitors`, `revenue_baht`.
**Cell 65, Central in Dec 2025:** `province_eng`, `visitors`, `revenue_baht`, `occupancy_rate`.

---

## Step 9. OLAP queries (cells 66 to 98)

**Cell 66:** "Ten queries answer the five questions using roll-up, drill-down, slice, dice, pivot and window functions. We compare full years up to 2025, because 2026 only goes to October."

**Cells 67 to 68:** query definitions and `olap_coverage()`: a table showing which operations and which questions each query covers.

For each query: show the SQL, run the result, then read the interpretation.

| Cells | Query | Operation | Key result columns | Say (insight) |
|---|---|---|---|---|
| 69 to 71 | OLAP1 | Roll-up | `region`, `revenue_2019_bn`, `revenue_2025_bn`, `recovery_pct` | "The country is 6.5% above 2019, but Central is the only region still below (91.3%)." |
| 72 to 74 | OLAP2 | LAG, RANK, slice | `revenue_2025_bn`, `growth_vs_2024_pct`, `revenue_rank`, `growth_rank` | "Bangkok is 79% of Central revenue but fell 4.8% and ranks last on growth. Nakhon Pathom, Samut Sakhon, Saraburi and Lopburi grow fastest." |
| 75 to 77 | OLAP3 | Drill-down | `level`, `member`, `month`, `revenue_bn`, `visitors` | "Region to Prachuap Khiri Khan to months: peak in December and January, trough in September." |
| 78 to 80 | OLAP4 | Pivot | `month_name_en`, `y2019` ... `y2025` (avg occupancy %) | "COVID collapse to 2.5% in July 2021, then recovery; 2025 still below 2019 in most months." |
| 81 to 83 | OLAP5 | RANK, moving average, dice | `avg_occupancy_2023_2025`, `moving_avg_3_months`, `season_rank` | "December is high season (64.8%); the rainy months May to October rank 7 to 12." |
| 84 to 86 | OLAP6 | Slice | `tmd_season`, `rainfall_band`, `province_months`, `avg_occupancy`, `avg_visitors_per_province_month` | "Winter 60.3%, summer 58.7%, rainy season 55.9%." |
| 87 to 89 | OLAP7 | Dice + window | `holiday_group`, `province_months`, `avg_visitor_index` (100 = province's yearly average) | "Months with two or more long weekends get about 4.4% more Thai visitors." |
| 90 to 92 | OLAP8 | Dice on SCD2 status | `province_group`, `status_in_force_2024`, revenue May to Nov 2023 and 2024, growth | "Secondary provinces grew 12.1% during the incentive, main provinces 21.4%. The incentive did not make them grow faster." |
| 93 to 95 | OLAP9 | Roll-up + LAG on SCD2 attribute | `secondary_bn`, `main_bn`, `secondary_share_pct`, growth columns | "Secondary provinces held up better in COVID, main provinces recovered faster after." |
| 96 to 98 | OLAP10 | Pivot by visitor type | `thai_bn`, `foreign_bn`, `foreign_share_pct`, `revenue_per_visitor_baht` | "Only Bangkok depends on foreign visitors (69%); most other provinces earn 95% or more from Thai visitors." |

Tip: you do not need to read every SQL line. For each query, point at the operation (the `GROUP BY`, `CASE WHEN` pivot, or `OVER (...)` window) and then the insight.

---

## Step 10. Dashboard and insight (cells 99 to 105)

**Cell 99:** "The dashboard is a static HTML page under `docs/dashboard/`, built from the data mart. All files are local, so it opens without a server or internet. It has five KPIs, seven charts covering all five questions, and filters."

**Cell 100:** `ROWS_SQL` pivots Thai and foreign into columns per province and month; this JSON feeds the charts.

**Cell 101, KPIs.** Revenue, growth over the same months of the previous year, visitors, average occupancy, foreign share of revenue.

**Cell 103, insights and recommendations:** read one recommendation per question.

**Cell 105, dashboard preview:** demo live. Suggested order:
1. Change the region or province filter and show the KPIs update.
2. Revenue by province and growth by province (Q1).
3. Occupancy heatmap month x year (Q2).
4. Occupancy by season (Q3) and visitor index by long weekends (Q4).
5. Secondary vs main provinces indexed to 2019 (Q5).

---

## Closing

**Say:** "To summarize: three real sources in three formats, profiled and cleaned with logged DQ rules, loaded into a galaxy schema with six dimensions and an SCD Type 2 province dimension, reconciled back to the source, and served through a data mart, ten OLAP queries and an interactive dashboard. The main finding for executives: the Central Region's recovery gap is a Bangkok and foreign visitor problem, while smaller Central provinces are already growing."

## Likely questions

- **Why a separate occupancy fact?** Occupancy is not split by visitor type; repeating it on each row would double count.
- **Why SCD Type 2?** To analyse each month with the promotion status in force at that time.
- **How do you know the numbers are right?** Cell 55: reconciliation against clean data, raw staging, and the MOTS grand total.
- **Why is the rainfall band Unknown?** Weather data is optional when the API is unreachable; failed lookups go to the Unknown member (key 0) instead of being dropped.

## Short version for the 5 to 10 minute video

The assignment asks for a 5 to 10 minute video in which every member presents. Keep this order and skip the code cells:

| Minutes | Part | Cells |
|---|---|---|
| 0:00 to 1:00 | Title, target users, five business questions | 0, 3 |
| 1:00 to 2:00 | Sources and profiling (source inventory, DQ issues) | 9, 15, 18 |
| 2:00 to 3:00 | Staging and DQ rules (dq_log, quarantine) | 22, 30, 32 |
| 3:00 to 4:30 | Grain, star schema, bus matrix, SCD Type 2 (Lopburi) | 35, 38, 49 |
| 4:30 to 5:30 | Reconciliation (all PASS) | 54, 55 |
| 5:30 to 6:30 | Data mart, aggregate and size comparison | 58, 62 |
| 6:30 to 8:00 | Three or four OLAP queries (OLAP1, OLAP2, OLAP5, OLAP8) | 69 to 74, 81 to 83, 90 to 92 |
| 8:00 to 9:30 | Dashboard demo, insights and recommendations, closing | 103, 105 |

Split the parts between members so each one speaks.
