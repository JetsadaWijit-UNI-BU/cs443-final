# Agent Answer 29

On branch `feat/source-profiling` from `master`:

* `src/profiling/readers.py` reads every raw source without cleaning. The MOTS workbooks are unpivoted to one row per sheet, row label, variable and year column (34 monthly sheets, 45,152 values).
* `src/profiling/profile_sources.py` writes four tables to `data/profiling/`: source inventory, column profile, data quality issues (22 checks over 6 DQ dimensions) and source overlaps.
* The notebook section "2. Source profiling" runs the profiling and shows the tables. Run All completes with no errors.

Key findings:

* Kaggle: 30,400 names with trailing spaces, 2 negative values (Nakhon Pathom foreign revenue = -4,250 in July and August 2021) and 1,648 zeros, mostly COVID 19 months.
* MOTS: regional subtotal rows mixed with provinces, two misspelled provinces, revenue in million baht, Buddhist Era sheet names, and preliminary figures for April to October 2026.
* For January and February 2023, Kaggle and MOTS disagree on 1,228 of 1,232 values (for example Bangkok occupancy 75.02 vs 73.53), so one source must be chosen as the source of truth. The MOTS files agree with each other where their years overlap.
* Holidays: 8 National Children's Day entries are not days off; 39 substitution days.
* Weather is still not downloaded.

Decisions for the owner: the source of truth for January and February 2023, and how to handle negative values and zeros.

**Decision (user):** MOTS revised figures are the source of truth from January 2023; Kaggle covers January 2019 to December 2022, and the Kaggle values for January and February 2023 are kept only for the reconciliation log.
