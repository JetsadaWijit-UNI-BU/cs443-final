# Agent Answer 37

The three steps are built on stacked branches, one pull request each, none merged.

## Step 4: Transform and data quality (`feat/transform`)

`src/transform/clean.py` and notebook section 4 read the `stg_*` tables and apply 14 rules, each logged in `dq_log` with the rows affected and the action:

| Rule | Dimension | Rows | Action |
|---|---|---|---|
| DQ01 trim province names | Consistency | 30,400 | strip |
| DQ02 MOTS subtotal rows | Validity | 3,264 | excluded |
| DQ03 misspelled MOTS names | Consistency | 768 | mapped |
| DQ04 English names for MOTS rows | Consistency | 41,888 | lookup |
| DQ05 region from MOTS grouping | Accuracy | 1 | Sisaket south to northeast |
| DQ06 Buddhist Era and text dates | Consistency | 72,688 | converted |
| DQ07 million baht to baht | Consistency | 15,708 | converted |
| DQ08 source of truth and latest revision | Uniqueness | 14,784 | dropped |
| DQ09 negative values | Validity | 2 | quarantined |
| DQ10 occupancy outside 0 to 100 | Validity | 0 | quarantine rule |
| DQ11 zero values | Accuracy | 1,648 | kept, flagged (all in the COVID 19 period) |
| DQ12 total differs from parts | Consistency | 0 | flag rule |
| DQ13 unique keys | Uniqueness | 0 | check |
| DQ14 holiday observances and substitutions | Accuracy | 47 | flagged |

`clean_tourism` has 57,902 rows (77 provinces x 94 months, Jan 2019 to Oct 2026, x 8 variables, minus the 2 quarantined values). The COVID 19 period is Mar 2020 to Sep 2022 (emergency decree start to end). Notebook Run All passes from `src/` and alone in an empty folder.

## Step 5: Dimensional design (`feat/dimensional-model`)

`design/star_schema.md` records Kimball's four steps, the grain, the bus matrix and an ER diagram. `src/model/schema.py` holds the DDL (primary and foreign keys) and the data dictionary (71 columns, also saved as `meta_data_dictionary` and generated into `design/data_dictionary.md`). Notebook section 5 creates the schema and fills the dimensions that do not change.

| Table | Grain | Rows now |
|---|---|---|
| `fact_tourism` | province x month x visitor type | loaded in step 7 (14,476) |
| `fact_occupancy` | province x month | loaded in step 7 (7,238) |
| `fact_weather` | province x month | after the weather download |
| `dim_date` | month, 2019 to 2026 | 96 |
| `dim_province` | province version (SCD Type 2) | step 6 |
| `dim_visitor_type` | Thai, foreign | 2 |
| `dim_data_source` | file and status | 5 |
| `dim_rainfall_band` | rain band | 5 |
| `dim_data_quality` | flag combination (junk) | 8 |

Occupancy is not split by visitor type, so it has its own fact table instead of being repeated on each visitor type row. Choices for the owner to review are listed at the end of the design file.

## Step 6: Slowly changing dimension (`feat/scd-province`)

`dim_province` is SCD Type 2 on `is_secondary_city` and `promotion_status`; names, region and `is_bangkok` are Type 1. No machine readable list of the government's 55 secondary tourism provinces was found, so `data/raw/policy/2018_2024_secondary_city_policy.csv` was compiled from news reports (sources in the file and in `data/raw/README.md`): the list from 2018 and the 2024 tax incentive for travel from 1 May to 30 Nov 2024. It is staged as `stg_policy` (`POLICY_CSV`).

`src/model/scd_province.py` and notebook section 6 replay a snapshot of every province on each policy start or end date through `apply_scd2()`, which closes a changed row and inserts a new version with a new surrogate key. Result: 187 rows; 22 main provinces with 1 version, 55 secondary provinces with 3 versions. A check confirms every province has exactly one version for each of the 96 months (7,392 of 7,392).

The policy file reaches the notebook download only after it is merged into `master`; the empty folder test used a local copy of it.
