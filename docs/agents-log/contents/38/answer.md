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

## Step 9: OLAP queries (`feat/olap-queries`)

`src/olap/queries.py` and notebook section 9 hold 10 queries, each with the business question, the OLAP operation, the SQL, the result and an interpretation:

| Query | Question | Operation | Finding |
|---|---|---|---|
| OLAP1 | Q1 | Roll-up | Country revenue 2025 is 106.5% of 2019, but Central is the only region below (91.3%) |
| OLAP2 | Q1 | Window (LAG, RANK) | Bangkok is 79% of Central revenue but fell 4.8%; Nakhon Pathom grew fastest (+9.9%) |
| OLAP3 | Q1 | Drill-down | Prachuap Khiri Khan peaks in December and January, lowest in September |
| OLAP4 | Q2 | Pivot | 2025 occupancy above 2023 in every month, still up to 10 points below 2019 |
| OLAP5 | Q2 | Window (RANK, moving average) | December is the high season; May to October the low season |
| OLAP6 | Q3 | Slice | Rainy season occupancy 55.9% vs winter 60.3%; rainfall bands wait for weather data |
| OLAP7 | Q4 | Dice + window | Months with 2 or more long weekends: Thai visitor index 104.4 |
| OLAP8 | Q5 | Dice on SCD Type 2 | 2024 incentive months: secondary +12.1% vs main +21.4% revenue |
| OLAP9 | Q5 | Roll-up + window | Secondary share rose in COVID (32.5% in 2021) and is back to 18.3% |
| OLAP10 | Q1 | Pivot | Only Bangkok depends on foreign visitors (69% of revenue) |

## Step 10: Dashboard and insight (`feat/dashboard`)

`src/dashboard/build_dashboard.py` and notebook section 10 build `dashboard/tourism_dashboard.html`, one self contained page (Plotly.js and the province x month rows are both embedded, so it opens offline) with:

- **5 KPIs**: revenue, growth over the same months of the previous year, visitors, average hotel occupancy, foreign share of revenue
- **7 charts**: revenue by province and growth by province (Q1), monthly revenue with the COVID period shaded (Q1), occupancy month x year heatmap (Q2), occupancy by season (Q3), Thai visitor index by long weekends (Q4), secondary vs main provinces indexed to 2019 with the 2024 incentive shaded (Q5)
- **4 filters**: region, province, visitor type and year (default Central, 2025), plus a table view
- **6 insights with recommendations**, computed from the warehouse so the numbers always match

The palette (blue and orange, sequential blue for the heatmap) passes the colorblind and contrast checks in light and dark mode. The page was checked at desktop and phone width in both themes with no script errors. Run All passes from `src/` and from an empty folder.

The first version loaded Plotly from cdnjs, so the charts stayed empty when the page was opened without internet access or in a viewer that blocks outside scripts. Plotly.js is now inlined from the `plotly` Python package (added to `requirements.txt` and the notebook setup), and the page shows a message instead of empty boxes if Plotly is ever missing. The file is about 5 MB.

Owner follow up: the dashboard is now split into `dashboard/index.html` (layout, insights and the data as JSON), `dashboard/style.css` and `dashboard/script.js`, and `tourism_dashboard.html` is deleted. `plotly.min.js` sits next to them (copied from the `plotly` Python package) so the page still opens offline. The module keeps the CSS and JS as strings so the standalone notebook can write all files; its preview inlines them into one iframe.

Owner follow up: on Google Colab (pandas 2.x) `run_scd_province()` failed with `OutOfBoundsDatetime: 9999-12-31`, because pandas 2.x keeps Timestamps in nanoseconds, which end in the year 2262. Open ended policies now use the largest Timestamp day while dates are compared in memory; `dim_province` still stores `9999-12-31` and is identical to before. The fix is on `fix/dimension-requirements` and merged up the stack. The whole notebook was then run with pandas 2.2.3 from an empty folder with no errors.
