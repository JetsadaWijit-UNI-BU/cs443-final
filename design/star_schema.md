# Star Schema

Dimensional design of the Thai tourism warehouse (roadmap step 5), following Kimball's four steps. The DDL and the data dictionary live in `src/model/schema.py`; [`data_dictionary.md`](data_dictionary.md) is generated from it.

## 1. Business processes

| Business process | Source | Answers |
|---|---|---|
| Tourism visits and revenue | Kaggle CSV (2019 to 2022), MOTS Excel (2023 to Oct 2026) | Q1 revenue and growth, Q4 holidays, Q5 secondary provinces |
| Hotel occupancy | same sources | Q2 seasonality, Q3 weather |
| Weather | Open Meteo JSON (pending download) | Q3 weather |

## 2. Grain

| Fact table | One row is | Rows |
|---|---|---|
| `fact_tourism` | one province, one month, one visitor type (Thai or foreign) | 77 x 94 x 2 = 14,476 |
| `fact_occupancy` | one province, one month | 77 x 94 = 7,238 |
| `fact_weather` | one province, one month | 77 x 94 once the weather data is downloaded |

The sources are monthly per province, so this is the most detailed (atomic) grain available. Visitors and revenue are split by visitor type in both sources, while occupancy and guests are not, so they live in a separate fact table instead of being repeated on every visitor type row (which would double count them).

## 3. Dimensions

| Dimension | Grain | Notes |
|---|---|---|
| `dim_date` | month | Calendar, Buddhist Era year, TMD season, COVID 19 phase, holiday counts, days off, long weekends (Q2, Q4) |
| `dim_province` | province version | **SCD Type 2** on `is_secondary_city` and `promotion_status` (Q5, step 6); region from the MOTS grouping |
| `dim_visitor_type` | visitor type | Thai, foreign |
| `dim_data_source` | source file and status | Lineage: Kaggle final, MOTS revised, MOTS preliminary |
| `dim_rainfall_band` | rain band | Unknown, Dry (< 50 mm), Moderate (50 to 150), Wet (150 to 300), Very wet (>= 300) per month (Q3) |
| `dim_data_quality` | flag combination | Junk dimension: zero, preliminary, total mismatch |

### Surrogate keys and Unknown members

Every dimension has an integer surrogate key and an **Unknown** row with key 0 (`dim_date` 0, `dim_province` 0, `dim_visitor_type` 0, `dim_data_source` 0, `dim_rainfall_band` 0, `dim_data_quality` 0). When a fact row's lookup fails, it points to key 0 instead of being dropped or breaking a foreign key, and reconciliation counts how many rows use it.

### SCD type of every dimension

| Dimension | SCD type | Reason |
|---|---|---|
| `dim_date` | Type 0 (fixed) | A calendar month never changes |
| `dim_province` | **Type 2** on `is_secondary_city`, `promotion_status`; Type 1 on names and region | Promotion status changes over time and Q5 must compare provinces under the status in force at the time; name and region fixes are corrections that need no history |
| `dim_visitor_type` | Type 0 | Thai and foreign are fixed categories |
| `dim_data_source` | Type 1 | A label correction should apply to all history; each file and status is its own row anyway |
| `dim_rainfall_band` | Type 0 | Thresholds are fixed by design; changing them means rebuilding the facts |
| `dim_data_quality` | Type 0 | Junk dimension of every flag combination, never changes |

## 4. Facts (measures)

| Measure | Fact table | Additivity |
|---|---|---|
| `visitors` | `fact_tourism` | additive |
| `revenue_baht` | `fact_tourism` | additive |
| `guests_stay`, `visitors_all` | `fact_occupancy` | additive |
| `occupancy_rate` | `fact_occupancy` | not additive (average) |
| `rain_mm`, `rainy_days` | `fact_weather` | additive over months |
| `temperature_mean`, `temperature_max` | `fact_weather` | not additive |

Revenue per visitor and growth rates are derived in the data mart (step 8), not stored.

## Bus matrix

| Business process | dim_date | dim_province | dim_visitor_type | dim_data_source | dim_rainfall_band | dim_data_quality |
|---|---|---|---|---|---|---|
| fact_tourism | X | X | X | X | X | X |
| fact_occupancy | X | X |  | X | X | X |
| fact_weather | X | X |  |  | X |  |

## Diagram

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

## Design choices to review

* `dim_date` is at month grain because every fact is monthly; holiday effects are month attributes (holiday count, days off, long weekends).
* TMD seasons are fixed by month (summer Mar to May, rainy Jun to Oct, winter Nov to Feb). High and low tourism seasons are found from the data in step 9, not assumed.
* Rainfall band thresholds are a design choice; facts use the Unknown band (key 0) until the weather data is downloaded.
* Load order: dimensions in steps 5 and 6, facts in step 7 (each fact row joins the `dim_province` version valid in its month).
