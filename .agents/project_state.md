---
name: Project State
description: Decisions made so far and the next step, so a new session can continue seamlessly
---

# Project State

Read the full log in `docs/contents/{n}/` for detail. Update this file whenever a decision is made.

## Decisions

* **Domain:** Thai tourism and hotel occupancy (coffee domain is forbidden).
* **Target users:** executives of the Tourism Authority of Thailand or the Thai Hotels Association.
* **Focus:** Central Region. The warehouse loads all 77 provinces so the fact table passes 10,000 rows; other regions serve as a benchmark.
* **Business questions:**
  1. Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year?
  2. How does seasonality affect hotel occupancy, and which months are high or low season?
  3. Does weather or rainfall affect visitor numbers and occupancy?
  4. Do long holidays and festivals really increase visitor numbers?
  5. How do government promoted secondary provinces grow compared with main provinces? (SCD Type 2)
* **Code format:** `src/pipeline.ipynb` (Run All) calling `.py` and `.sql` modules.
* **History:** keep git history as is (no rewrite to purge `data.zip`).

## Sources

| Source | Format | Coverage | Status |
|---|---|---|---|
| Kaggle Thailand domestic tourism (`data/raw/kaggle/`, use v2) | CSV | Jan 2019 to Feb 2023, 77 provinces | In repo |
| MOTS monthly by province (`data/raw/mots/*_monthly_province.xlsx`) | Excel | 2023 to Oct 2026 | In repo |
| Thai public holidays (`data/raw/holidays/`) | JSON | 2019 to 2026 | In repo |
| Open Meteo daily weather (`data/raw/openmeteo/`) | JSON | 2019 to Oct 2026 | Pending: owner runs `python -m src.extract.fetch_weather` locally |
| Secondary tourism cities list with revision dates | CSV | for SCD Type 2 | Not sourced yet |

Expected fact grain: province x month x visitor type (Thai, foreign), about 14,476 rows.

## Environment notes

* The cloud container cannot reach data.go.th, mots.go.th or open-meteo.com; PyPI works. The owner downloads blocked sources manually.

## Next step

Step 2, Source Profiling, on a new branch from `master`. Ask the owner before starting.
