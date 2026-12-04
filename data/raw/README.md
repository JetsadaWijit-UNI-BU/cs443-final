# Raw Data

Files are kept exactly as downloaded; only the file names were changed to `{year}_{name}` so they are human readable. Do not edit these files. All cleaning happens in code under `src/`.

## kaggle/

Thailand domestic tourism statistics by province and month, January 2019 to February 2023, long format (one row per province, month and variable). 77 provinces x 50 months x 8 variables = 30,800 rows.

| File | Original name | Notes |
|---|---|---|
| `2019_2023_domestic_tourism_v1.csv` / `.parquet` | `thailand_domestic_tourism_2019_2023` | Revenue variables mislabelled as `net_profit_*`, in million baht |
| `2019_2023_domestic_tourism_v2.csv` / `.parquet` | `thailand_domestic_tourism_2019_2023_ver2` | **Preferred.** Revenue as `revenue_*` in baht |

* Source URL: https://www.kaggle.com/datasets/thaweewatboy/thailand-domestic-tourism-statistics
* License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ . Attribution is required and changes must be indicated; all changes are made in code under `src/`, the raw files here are unmodified.
* Downloaded: 2026-11-29

## mots/

Ministry of Tourism and Sports (MOTS), https://www.mots.go.th, tourism statistics. Downloaded 2026-11-29. Years in file names are Gregorian (2024 = B.E. 2567).

| File | Original name | Content |
|---|---|---|
| `2024_monthly_province.xlsx` | `AC2024.xlsx` | Monthly domestic tourism by province, Jan to Dec 2024 (revised), each sheet also has 2023 values. **Main source.** |
| `2025_monthly_province.xlsx` | `v2022_11aeb83a-...xlsx` | Same layout, Jan to Dec 2025 (revised), with 2024 comparison |
| `2026_monthly_province.xlsx` | `v2022_740a373d-...xlsx` | Same layout, Jan to Oct 2026 (preliminary), with 2025 comparison |
| `2024_quarterly_domestic_{region}.xlsx` | `v2022_1757...` (Domestic_Q1-Q4_2567_{region}) and `v2022_a0498837-...xlsx` (northeast) | Quarterly domestic tourism, guest arrivals and spending by region, province and district, 2024 |
| `2025_quarterly_domestic_{region}.xlsx` | `v2022_c829fbe6`, `2b1c90bb`, `2ff048ac`, `c1089722`, `8b103e99`, `ab5b863b` | Same as above for 2025 |
| `2024_quarterly_inbound_receipts.xlsx` | `v2022_c1331820-...xlsx` | Tourism receipts from international arrivals by country, 2024 |
| `2024_quarterly_inbound_receipts_by_item.xlsx` | `v2022_ad042b31-...xlsx` | Same, by expenditure item, 2024 |
| `2025_quarterly_inbound_receipts.xlsx` | `v2022_5a7fbad7-...xlsx` | Tourism receipts from international arrivals by country, 2025 |
| `2025_quarterly_inbound_receipts_by_item.xlsx` | `v2022_44103322-...xlsx` | Same, by expenditure item, 2025 |
| `2024_quarterly_outbound_expenditure.xlsx` | `v2022_25148a84-...xlsx` | Expenditure of outgoing Thai travellers by country, 2024 |
| `2024_quarterly_outbound_expenditure_by_item.xlsx` | `v2022_62866f63-...xlsx` | Same, by expenditure item, 2024 |
| `2025_quarterly_outbound_expenditure.xlsx` | `v2022_e768f02d-...xlsx` | Expenditure of outgoing Thai travellers by country, 2025 |
| `2025_quarterly_outbound_expenditure_by_item.xlsx` | `v2022_7ab4a622-...xlsx` | Same, by expenditure item, 2025 |
| `2026_monthly_international_arrivals.xlsx` | `v2022_b33aa4d6-...xlsx` | International tourist arrivals by nationality, Jan to Oct 2026 (preliminary) |

* Source URLs (statistics pages the workbooks were downloaded from):
  * https://www.mots.go.th/news/category/411
  * https://www.mots.go.th/news/category/704
  * https://www.mots.go.th/news/category/758
  * https://www.mots.go.th/news/category/805
  * https://www.mots.go.th/news/category/816
* License: TODO (check the MOTS website terms)

## Known issues found so far

* MOTS province names contain typos (for example ประจวบศิรีขันธ์, ศรีษะเกษ) and regional subtotal rows.
* MOTS uses Buddhist Era years and Thai month names in sheet names; revenue is in million baht.
* Kaggle English province names have trailing spaces; a few negative and many zero values (mostly during COVID 19).
* Region grouping differs between Kaggle and MOTS.

## holidays/

| File | Content |
|---|---|
| `2019_2026_thai_public_holidays.json` | Thai public holidays 2019 to 2026 (213 records), produced by `python -m src.extract.fetch_holidays` |

* Source: python `holidays` package, https://github.com/vacanza/holidays (official Thai calendar, including lunar holidays and substitution days)
* License: MIT
* Note: includes some observances that are not days off, such as National Children's Day; handled in cleaning.

## policy/

| File | Content |
|---|---|
| `2018_2024_secondary_city_policy.csv` | Government secondary tourism provinces policy, one row per province and policy (110 rows), used for the SCD Type 2 `dim_province` |

* **Compiled by hand, not downloaded:** the agent typed this file from the news reports cited in its `source` and `source_url` columns, because no official machine readable list was found. Verify against the sources before relying on it.
* `SECONDARY_CITY_LIST`: the 55 secondary tourism provinces, effective 2018-01-01 (Bangkok Post report on the tax deduction for touring the 55 provinces; the same 55 provinces are listed by TAT News on 13 June 2024).
* `TAX_INCENTIVE_2024`: the secondary city tax incentive for travel between 2024-05-01 and 2024-11-30 (Daily News, 6 June 2024, on the cabinet resolution of 4 June 2024).
* Not covered: the exact date of the rename from "เมืองรอง" to "เมืองน่าเที่ยว" (first seen 11 June 2024) is not used, because only the name changed.

## openmeteo/

| File | Content |
|---|---|
| `province_coordinates.json` | Coordinates of each province from the Open Meteo Geocoding API |
| `2019_2026_daily_weather.json` | Daily temperature and rainfall per province, 2019-01-01 to 2026-10-31 |

* Produced by `python -m src.extract.fetch_weather` (needs internet access to open-meteo.com)
* Source: Open Meteo, https://open-meteo.com/en/docs/historical-weather-api
* License: CC BY 4.0
