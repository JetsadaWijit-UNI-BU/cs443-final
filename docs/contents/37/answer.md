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
