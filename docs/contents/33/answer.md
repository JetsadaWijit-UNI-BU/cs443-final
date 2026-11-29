# Agent Answer 33

The work is split into two stacked branches, one task each.

**`docs/notebook-guide`** (from `master`): step 2 is ticked in `ROADMAP.md`. A new instruction file `.agents/notebook.md` explains how `src/pipeline.ipynb` stays standalone: no imports from `src/`, the `.py` files are kept and synced function by function, what the first code cell does (install packages, find the root, download `data/raw/` from `master` through `raw.githubusercontent.com`, define every path), the cell layout, and the two Run All tests. It is listed as entry 11 in the `AGENTS.md` index.

**`feat/staging`** (from `docs/notebook-guide`): `src/staging/build_staging.py` and notebook section 3 copy every raw source into the SQLite warehouse `data/warehouse/tourism_dw.db`, changing only the shape:

| Table | `source_system` | Rows |
|---|---|---|
| `stg_tourism` | `KAGGLE_CSV` | 30,800 |
| `stg_tourism` | `MOTS_XLSX` | 45,152 |
| `stg_holiday` | `HOLIDAYS_JSON` | 213 |
| `stg_weather` | `OPENMETEO_JSON` | 0 until the weather data is downloaded |

Both tourism sources share one schema (`source_file`, `source_sheet`, `source_row`, `period_raw`, `year_be`, `month_no`, `data_status`, `is_current_year`, raw province and region names, `variable`, `value`). Values, spellings, units and subtotal rows are unchanged; cleaning is step 4. `stg_extract_log` records the row count per table and file. The step replaces the tables on every run, so it is idempotent. The database is generated, so `data/warehouse/` is ignored by git for now. Notebook Run All passes from `src/` and alone in an empty folder.
