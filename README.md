# CS443 Final Project: Thai Tourism Mini Data Warehouse

Final project for **CS443 Data Warehousing**, Faculty of Information Technology and Innovation, Bangkok University, semester 1, academic year 2569 (2026). Due **20 December 2026, 23:59**.

A mini data warehouse built from real, public Thai tourism data, focused on the **Central Region** with the other regions as a benchmark. This README covers everything the project guide ([`reference/project_guide_th.md`](reference/project_guide_th.md)) asks for. The [`wiki/`](wiki/README.md) only adds detail for people who want to run or extend the project.

Numbers below are from the pipeline build of 4 December 2026.

## Group members

This project was done by one person.

| Name | Student ID | Section | Responsibilities |
|---|---|---|---|
| Jetsada Wijit | 1640705339 | 427B | Everything: business questions, data collection, pipeline, warehouse design, dashboard, report and presentation |

## 1. Introduction

### Background

Tourism is one of Thailand's largest sources of income, but the official figures are spread over several publishers, file formats and periods: a Kaggle dataset up to early 2023 and Ministry of Tourism and Sports (MOTS) Excel workbooks after it, each with its own units, spellings and calendar. Executives cannot compare provinces, seasons or policies without first integrating and cleaning these sources. This warehouse does that integration once and answers the questions below from one consistent model.

### Target users

Executives of the **Tourism Authority of Thailand (TAT)** and the **Thai Hotels Association**, who decide where to promote, when to run campaigns and how to price rooms.

### Why the Central Region

The owner lives in **Samut Prakan**, a province of the Central Region, so the Central Region is the area the group knows best and can judge the results for. The warehouse still loads all 77 provinces: the other regions serve as a benchmark, and the full country keeps the main fact table above 10,000 rows.

The Central Region here follows the MOTS regional grouping (18 provinces, including Bangkok and the west): Ang Thong, Bangkok, Chainat, Kanchanaburi, Lopburi, Nakhon Pathom, Nonthaburi, Pathum Thani, Phetchaburi, Phra Nakhon Si Ayutthaya, Prachuap Khiri Khan, Ratchaburi, Samut Prakan, Samut Sakhon, Samut Songkhram, Saraburi, Sing Buri and Suphan Buri.

### Objectives

1. Integrate at least three real sources in at least two formats into one warehouse with clear data quality rules.
2. Design a dimensional model (Kimball) with surrogate keys, Unknown members and an SCD Type 2 dimension.
3. Answer five business questions with OLAP queries and a dashboard that executives can use.

### Scope

* **Period:** January 2019 to October 2026 (94 months). Full year comparisons stop at 2025, because 2026 has data to October only.
* **Grain:** province and month (the most detailed level the sources publish).
* **Area:** all 77 provinces loaded; analysis and dashboard default to the Central Region.

## 2. Business questions (step 1)

| # | Business question |
|---|---|
| Q1 | Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year? |
| Q2 | How does seasonality affect hotel occupancy, and which months are high or low season? |
| Q3 | Does weather or rainfall affect visitor numbers and occupancy? |
| Q4 | Do long holidays and festivals really increase visitor numbers? |
| Q5 | How do government promoted secondary provinces grow compared with main provinces? |

### Question, measure and dimension

| # | Measures | Dimensions (attributes) | Fact |
|---|---|---|---|
| Q1 | `revenue_baht`, `visitors`; derived growth and revenue per visitor | `dim_province` (region, province), `dim_date` (year, month), `dim_visitor_type` | `fact_tourism` |
| Q2 | `occupancy_rate` | `dim_date` (month, TMD season, COVID phase), `dim_province` (region) | `fact_occupancy` |
| Q3 | `occupancy_rate`, `visitors_all`, `rain_mm`, `rainy_days` | `dim_rainfall_band`, `dim_date` (TMD season), `dim_province` | `fact_occupancy`, `fact_weather` |
| Q4 | `visitors` | `dim_date` (long weekend count, holiday count, days off), `dim_visitor_type`, `dim_province` | `fact_tourism` |
| Q5 | `revenue_baht`, `visitors` | `dim_province` (`is_secondary_city`, `promotion_status`, SCD Type 2), `dim_date` | `fact_tourism` |

### Bus matrix

| Business process (fact) | dim_date | dim_province | dim_visitor_type | dim_data_source | dim_rainfall_band | dim_data_quality |
|---|---|---|---|---|---|---|
| Tourism visits and revenue (`fact_tourism`) | X | X | X | X | X | X |
| Hotel occupancy (`fact_occupancy`) | X | X |  | X | X | X |
| Weather (`fact_weather`) | X | X |  |  | X |  |

## 3. Data sources

| Source | Publisher and URL | Format | Coverage | Downloaded | License | Real or created |
|---|---|---|---|---|---|---|
| Thailand domestic tourism statistics (v2) | Kaggle: https://www.kaggle.com/datasets/thaweewatboy/thailand-domestic-tourism-statistics | CSV | Jan 2019 to Feb 2023, 77 provinces, 30,800 rows | 2026-11-29 | CC BY 4.0 | Real |
| Monthly domestic tourism by province | Ministry of Tourism and Sports (https://www.mots.go.th), statistics pages: [411](https://www.mots.go.th/news/category/411), [704](https://www.mots.go.th/news/category/704), [758](https://www.mots.go.th/news/category/758), [805](https://www.mots.go.th/news/category/805), [816](https://www.mots.go.th/news/category/816) | Excel (.xlsx) | Jan 2023 to Oct 2026 (2026 Apr to Oct preliminary) | 2026-11-29 | Thai government open statistics; terms to be confirmed on the MOTS site | Real |
| Thai public holidays | Python `holidays` package 0.109, https://github.com/vacanza/holidays | JSON | 2019 to 2026, 213 records | 2026-11-28 | MIT | Real (official calendar, extracted by code) |
| Secondary tourism cities policy | Compiled from news reports cited in each row (Bangkok Post, TAT News, Daily News) | CSV | 55 provinces from 2018, tax incentive 1 May to 30 Nov 2024, 110 rows | 2026-11-29 | Facts from the cited reports | **Created:** typed by the AI assistant from the cited reports, because no official machine readable list exists; used only for SCD Type 2 history |
| Daily weather | Open Meteo historical weather API, https://open-meteo.com/en/docs/historical-weather-api | JSON | 2019 to Oct 2026 | Not yet (see Limitations) | CC BY 4.0 | Real |

The sources link through **province** (Thai name mapped to one English name) and **month**. Raw files are kept exactly as downloaded under `data/raw/`; the original file names and known issues are in [`data/raw/README.md`](data/raw/README.md).

## 4. Pipeline: the 10 steps

Everything runs in [`src/pipeline.ipynb`](src/pipeline.ipynb) with **Run All**; the first cell downloads the raw data, so it also runs on Google Colab. The warehouse is SQLite: `data/warehouse/tourism_dw.db`.

| Step | Result | Evidence |
|---|---|---|
| 1. Business requirements | 5 questions, question, measure and dimension table, bus matrix | Section 2 above, notebook section 1 and 5 |
| 2. Source profiling | Rows, types, nulls, duplicates and inconsistent formats per source; 22 checks over 6 DQ dimensions | `data/profiling/source_inventory.csv`, `column_profile.csv`, `dq_issues.csv`, `source_overlaps.csv` |
| 3. Extract to staging | `stg_tourism` (75,952), `stg_holiday` (213), `stg_policy` (110), `stg_weather` (0), each row with `source_system`, `source_file`, `source_row` | Notebook section 3 |
| 4. Transform and data quality | 14 rules over 4 DQ dimensions, `dq_log`, `quarantine_tourism` (2 rows), `clean_tourism` (57,902) | Section 5 below |
| 5. Dimensional design | 3 facts, 6 dimensions, surrogate keys, Unknown rows | Section 6 below, [`design/star_schema.md`](design/star_schema.md), [`design/data_dictionary.md`](design/data_dictionary.md) |
| 6. Slowly changing dimension | `dim_province` SCD Type 2, 188 rows | Section 6 below |
| 7. Load and reconciliation | DDL with primary and foreign keys; 50 PASS, 3 INFO, 0 FAIL | Section 7 below |
| 8. Data mart and aggregate | 3 views, 2 aggregate tables, size comparison | Section 8 below |
| 9. OLAP queries | 10 queries with SQL, result and interpretation | Section 9 below |
| 10. Dashboard and insight | 5 KPIs, 7 charts, 4 filters, 6 insights with recommendations | Section 10 below |

## 5. Data quality rules (step 4)

Profiling found the problems; each rule writes one row to `dq_log`, and invalid rows move to `quarantine_tourism` with a reason instead of being deleted.

| Rule | DQ dimension | Problem found | Rows | Action and reason |
|---|---|---|---|---|
| DQ01 | Consistency | Kaggle English province names have trailing spaces | 30,400 | Trim, so names join across sources |
| DQ02 | Validity | MOTS regional subtotal and grand total rows mixed with provinces | 3,264 | Exclude; totals are recomputed in the warehouse to avoid double counting |
| DQ03 | Consistency | Two MOTS provinces misspelled (ประจวบศิรีขันธ์, ศรีษะเกษ) | 768 | Map to the standard Thai name |
| DQ04 | Consistency | MOTS has Thai names only | 41,888 | Add the English name from the Kaggle names, so both sources share one key |
| DQ05 | Accuracy | Kaggle puts Sisaket in the south | 1 province | Take the region from the MOTS regional grouping |
| DQ06 | Consistency | Buddhist Era sheet names and text dates | 72,688 | Convert to Gregorian month dates (year minus 543) |
| DQ07 | Consistency | MOTS revenue in million baht, Kaggle in baht | 15,708 | Multiply MOTS revenue by 1,000,000 |
| DQ08 | Uniqueness | Kaggle and MOTS overlap in Jan and Feb 2023; MOTS files revise earlier years | 14,784 | Kaggle until Dec 2022, MOTS from Jan 2023, latest MOTS file wins (MOTS holds revised figures) |
| DQ09 | Validity | Negative revenue (Nakhon Pathom, Jul and Aug 2021) | 2 | Quarantine |
| DQ10 | Validity | Occupancy outside 0 to 100 | 0 | Quarantine |
| DQ11 | Accuracy | Zero values | 1,648 | Keep with `is_zero` = 1; all are in the COVID 19 period, so they are real |
| DQ12 | Consistency | Totals that differ from Thai plus foreign | 0 | Flag; the fact stores Thai and foreign separately |
| DQ13 | Uniqueness | Duplicate province, month and variable keys | 0 | Check only |
| DQ14 | Accuracy | Holiday observances that are not days off, and substitution days | 47 | Flag, so only real days off count toward long weekends |

## 6. Dimensional design and SCD (steps 5 and 6)

Kimball's four steps:

1. **Business processes:** tourism visits and revenue, hotel occupancy, weather.
2. **Grain:** `fact_tourism` is one province, one month, one visitor type (77 x 94 x 2 = **14,476 rows**). `fact_occupancy` (7,238 rows) and `fact_weather` are one province, one month. The sources publish monthly province figures, so this is the most detailed grain available. Occupancy is not split by visitor type, so it has its own fact instead of being repeated (and double counted) on each visitor type row.
3. **Dimensions:** six, each with an integer surrogate key and an **Unknown** row with key 0, so a failed lookup is never dropped.
4. **Facts:** `visitors`, `revenue_baht` (additive); `guests_stay`, `visitors_all` (additive), `occupancy_rate` (average); `rain_mm`, `rainy_days` (additive), temperatures (not additive).

| Dimension | Content | SCD type and reason |
|---|---|---|
| `dim_date` | Month, Buddhist Era year, TMD season, COVID phase, holiday counts, days off, long weekends | Type 0: a calendar month never changes |
| `dim_province` | Province, region, Bangkok flag, secondary city flag, promotion status | **Type 2** on `is_secondary_city` and `promotion_status`, because Q5 must compare each month under the policy in force at the time; Type 1 on names and region, which are corrections |
| `dim_visitor_type` | Thai, foreign | Type 0: fixed categories |
| `dim_data_source` | Kaggle published, MOTS revised, MOTS preliminary | Type 1: a label correction applies to all history |
| `dim_rainfall_band` | Dry (< 50 mm), Moderate, Wet, Very wet (>= 300 mm) | Type 0: thresholds fixed by design |
| `dim_data_quality` | Junk dimension of flags (zero, preliminary, total mismatch) | Type 0: every combination is fixed |

**SCD Type 2 example:** `dim_province` uses `effective_from`, `effective_to` (`9999-12-31` when open) and `is_current`, with a new surrogate key and `version` for each change. The 22 main provinces have 1 version; the 55 secondary provinces have 3: secondary city from 2018, tax incentive from 1 May to 30 Nov 2024, secondary city again from 1 Dec 2024. Lopburi, for example, has three rows with three keys, while Bangkok has one. A check confirms every province matches exactly one version in every month.

```mermaid
erDiagram
    dim_date ||--o{ fact_tourism : date_key
    dim_province ||--o{ fact_tourism : province_key
    dim_visitor_type ||--o{ fact_tourism : visitor_type_key
    dim_data_source ||--o{ fact_tourism : source_key
    dim_rainfall_band ||--o{ fact_tourism : rainfall_band_key
    dim_data_quality ||--o{ fact_tourism : dq_key
    dim_date ||--o{ fact_occupancy : date_key
    dim_province ||--o{ fact_occupancy : province_key
    dim_data_source ||--o{ fact_occupancy : source_key
    dim_rainfall_band ||--o{ fact_occupancy : rainfall_band_key
    dim_data_quality ||--o{ fact_occupancy : dq_key
    dim_date ||--o{ fact_weather : date_key
    dim_province ||--o{ fact_weather : province_key
    dim_rainfall_band ||--o{ fact_weather : rainfall_band_key
```

The full data dictionary is [`design/data_dictionary.md`](design/data_dictionary.md).

## 7. Load and reconciliation (step 7)

Tables are created with DDL (primary and foreign keys) in SQLite. Business keys are replaced by surrogate keys; the province key is the `dim_province` version valid in the fact's month. Results are saved to `recon_results`:

| Check group | Checks | What is compared |
|---|---|---|
| Row count | 4 | Staging = clean + quarantined + excluded; fact rows = province months (x 2 visitor types) |
| Total vs clean | 3 | Visitors, revenue and guests in the facts equal the clean data |
| Total vs raw source | 17 | Yearly totals computed straight from `stg_tourism`; national monthly revenue within 0.1% of the MOTS grand total row |
| Foreign key | 15 | No orphan keys, `PRAGMA foreign_key_check` clean |
| Unknown member | 14 | Rows pointing to key 0 are counted (INFO: rainfall band is Unknown until the weather data is loaded) |

**Result: 50 PASS, 3 INFO, 0 FAIL.** Fact and dimension tables are exported to `data/warehouse/csv/`.

## 8. Data mart and aggregate (step 8)

| Object | Type | Content |
|---|---|---|
| `mart_tourism_monthly` | View | `fact_tourism` joined to every dimension, with `revenue_per_visitor` |
| `mart_occupancy_monthly` | View | `fact_occupancy` joined to every dimension |
| `mart_central_tourism` | View | Central Region data mart for the target users |
| `agg_region_year` | Table, 80 rows | Region x year x visitor type |
| `agg_province_month` | Table, 7,238 rows | Province x month, Thai and foreign rolled up, with occupancy (feeds the dashboard) |

Size comparison: yearly revenue per region gives the same answer from the fact (14,476 rows), `agg_province_month` (7,238) and `agg_region_year` (80).

## 9. OLAP queries (step 9)

SQL, results and interpretations are in notebook section 9 and [`src/olap/queries.py`](src/olap/queries.py).

| Query | Q | Operation | Finding |
|---|---|---|---|
| OLAP1 | Q1 | Roll-up | Thailand is at 106.5% of 2019 revenue in 2025, but the Central Region only 91.3% |
| OLAP2 | Q1 | Window (LAG, RANK), slice | Bangkok is 79% of Central revenue but fell 4.8%; Nakhon Pathom (+9.9%), Samut Sakhon, Saraburi and Lopburi grow fastest |
| OLAP3 | Q1 | Drill-down | Region to Prachuap Khiri Khan to months: peak in December and January, trough in September |
| OLAP4 | Q2 | Pivot | Occupancy by month x year: COVID low of 2.5% (Jul 2021), 2025 still below 2019 in most months |
| OLAP5 | Q2 | Window (RANK, moving average), dice | December is the high season (64.8%); May to October rank 7 to 12, September lowest (55.5%) |
| OLAP6 | Q3 | Slice | Winter 60.3%, summer 58.7%, rainy season 55.9% occupancy after COVID |
| OLAP7 | Q4 | Dice, window | Months with 2 or more long weekends draw 4.4% more Thai visitors (index 104.4) |
| OLAP8 | Q5 | Dice on SCD Type 2 status | During the 2024 incentive, secondary provinces grew 12.1%, main provinces 21.4% |
| OLAP9 | Q5 | Roll-up, window (LAG) | Secondary provinces held up better in COVID, main provinces recovered faster after |
| OLAP10 | Q1 | Pivot | Only Bangkok depends on foreign visitors (69% of revenue) |

## 10. Dashboard, insights and recommendations (step 10)

Open [`docs/dashboard/index.html`](docs/dashboard/index.html) in a browser (no server or internet needed). It has 5 KPIs (revenue, growth, visitors, occupancy, foreign share), 7 charts covering Q1 to Q5, filters for region, province, visitor type and year, and a table view. Default view: Central Region, 2025.

| Q | Insight | Recommendation to executives |
|---|---|---|
| Q1 | The Central Region earned only 91.3% of its 2019 revenue in 2025 (country 106.5%). Bangkok makes 79% of it, fell 4.8%, and earns 69% from foreign visitors. | Treat Bangkok as its own segment and track foreign arrivals monthly. |
| Q1 | Nakhon Pathom (+9.9%), Samut Sakhon (+8.6%), Saraburi (+8.5%) and Lopburi (+8.3%) grow fastest; all are near Bangkok and 99% Thai visitors. | Promote short trips and weekend packages from Bangkok. |
| Q2 | Occupancy peaks in December (64.8%) and is lowest in September (55.5%), 2023 to 2025. | Plan events and discounts for May to October. |
| Q3 | Rainy season occupancy is lowest (winter 62.5%, summer 60.3%, rainy 56.9% outside COVID). | Load the weather data to measure rain directly; offer indoor attractions in rainy months. |
| Q4 | Thai visitor index is 104.4 in months with 2 or more long weekends, about 98 otherwise. | Launch campaigns before months with several long weekends and add transport capacity. |
| Q5 | During the 2024 tax incentive, secondary provinces grew 12.1% against 21.4% for main provinces. | Pair future incentives with marketing and transport links; the tax deduction alone did not speed growth. |

## 11. Challenge part

**Galaxy schema:** three fact tables (`fact_tourism`, `fact_occupancy`, `fact_weather`) share the conformed dimensions `dim_date`, `dim_province` and `dim_rainfall_band`.

## 12. Limitations and future work

* **Weather not loaded yet:** the Open Meteo download needs internet access the build environment does not have, so `fact_weather` is empty, the rainfall band is Unknown, and Q3 uses the TMD season as a proxy. Run `python -m src.extract.fetch_weather` to load it.
* **Created policy data:** the secondary city policy file was compiled from news reports, not an official dataset.
* **Preliminary figures:** MOTS April to October 2026 are preliminary and may be revised; they are flagged in `dim_data_quality`.
* **Monthly grain only:** daily holiday or weather effects cannot be measured because the tourism sources are monthly.
* **Future work:** incremental monthly load of new MOTS files, district level data from the quarterly MOTS files, and forecasting occupancy (data mining).

## 13. AI usage and Human in the Loop

An AI assistant (Claude Code) helped with code, documentation and data checks. The group made the design decisions (domain, Central focus, business questions, grain, SCD type, source of truth, handling of negatives and zeros) and verified the outputs by running the pipeline, reading reconciliation results and checking numbers against the raw files. Every prompt and answer is logged in [`docs/agents-log/contents/`](docs/agents-log/) (viewable at `docs/agents-log/index.html`); this is the AI Usage Log for appendix A of the report.

## 14. How to run

Open `src/pipeline.ipynb` and choose **Run All** (locally or on Google Colab). Details: [run the notebook](wiki/getting_started/notebook.md), [installation](wiki/getting_started/installation.md), [command line](wiki/getting_started/command_line.md).

## 15. Submission files

| Required file | Location | Status |
|---|---|---|
| Report (PDF and Word) | [`reference/work/Final_Project_CS443_Data_Warehousing_2.docx`](reference/work/Final_Project_CS443_Data_Warehousing_2.docx) (Thai, complete) | Done in Word; export to PDF before submission |
| Raw data with README of sources | `data/raw/`, [`data/raw/README.md`](data/raw/README.md) | Done |
| Database and CSV of every fact and dimension | `data/warehouse/tourism_dw.db`, `data/warehouse/csv/` (generated by Run All) | Generated, add to the ZIP |
| Code that runs with Run All | `src/pipeline.ipynb` | Done |
| Dashboard | `docs/dashboard/index.html` | Done |
| AI usage log | `docs/agents-log/contents/` | Done, to be formatted as the report table |
| Presentation video (5 to 10 minutes) | to be added | Not started; script in [`wiki/presentation/scripts/`](wiki/presentation/scripts/en_us.md) |

Progress is tracked in [`ROADMAP.md`](ROADMAP.md).

## Documentation

| Topic | Page |
|---|---|
| Wiki index | [`wiki/README.md`](wiki/README.md) |
| Installation | [`wiki/getting_started/installation.md`](wiki/getting_started/installation.md) |
| Run the notebook | [`wiki/getting_started/notebook.md`](wiki/getting_started/notebook.md) |
| Run from the command line | [`wiki/getting_started/command_line.md`](wiki/getting_started/command_line.md) |
| Repository structure | [`wiki/repository/structure.md`](wiki/repository/structure.md) |
| Data sources | [`wiki/data/sources.md`](wiki/data/sources.md) |
| Weather download | [`wiki/data/weather_download.md`](wiki/data/weather_download.md) |
| Pipeline steps | [`wiki/warehouse/pipeline_steps.md`](wiki/warehouse/pipeline_steps.md) |
| Star schema | [`wiki/warehouse/star_schema.md`](wiki/warehouse/star_schema.md) |
| Query the warehouse | [`wiki/warehouse/querying.md`](wiki/warehouse/querying.md) |
| Use the dashboard | [`wiki/dashboard/usage.md`](wiki/dashboard/usage.md) |
| Browse the AI usage log | [`wiki/usage_log/browsing.md`](wiki/usage_log/browsing.md) |
| Presentation script (English) | [`wiki/presentation/scripts/en_us.md`](wiki/presentation/scripts/en_us.md) |
| Presentation script (Thai) | [`wiki/presentation/scripts/th_th.md`](wiki/presentation/scripts/th_th.md) |

## License

See [`LICENSE`](LICENSE). Third party data keeps its original license as listed in [`data/raw/README.md`](data/raw/README.md).
