# Data Sources

| Source | Folder | Format | Coverage | Used for |
|---|---|---|---|---|
| Kaggle Thailand domestic tourism (v2) | `data/raw/kaggle/` | CSV | Jan 2019 to Feb 2023, 77 provinces | Visitors, revenue and occupancy until Dec 2022 |
| Ministry of Tourism and Sports (MOTS) monthly by province | `data/raw/mots/` | Excel | Jan 2023 to Oct 2026, 77 provinces | Visitors, revenue and occupancy from Jan 2023 (revised figures) |
| Thai public holidays | `data/raw/holidays/` | JSON | 2019 to 2026 | Holiday and long weekend counts in `dim_date` |
| Secondary tourism cities policy | `data/raw/policy/` | CSV | 2018 list and the 2024 tax incentive | `dim_province` as SCD Type 2 |
| Open Meteo daily weather | `data/raw/openmeteo/` | JSON | 2019 to Oct 2026 | Rainfall bands; not downloaded yet, see [Weather download](weather_download.md) |

## Download pages

Kaggle (https://www.kaggle.com):

* https://www.kaggle.com/datasets/thaweewatboy/thailand-domestic-tourism-statistics

MOTS (https://www.mots.go.th):

* https://www.mots.go.th/news/category/411
* https://www.mots.go.th/news/category/704
* https://www.mots.go.th/news/category/758
* https://www.mots.go.th/news/category/805
* https://www.mots.go.th/news/category/816

## Why the Central Region

The owner lives in Samut Prakan, a Central Region province, so the analysis focuses on the Central Region. All 77 provinces are still loaded as a benchmark.

## Rules

Rules that apply to every source:

* Raw files are kept exactly as downloaded; only file names are changed to `{year}_{content}`. All cleaning happens in code.
* Where Kaggle and MOTS overlap (Jan and Feb 2023), MOTS is the source of truth.
* The policy file was compiled by hand from cited news reports, because no official machine readable list exists.

Original file names, licenses and known issues are listed in [`data/raw/README.md`](../../data/raw/README.md). Profiling results are in `data/profiling/` (`source_inventory.csv`, `column_profile.csv`, `dq_issues.csv`, `source_overlaps.csv`).
