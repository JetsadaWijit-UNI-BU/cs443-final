# Roadmap

Progress of the CS443 Data Warehousing final project. Due **December 20, 2026 at 23:59**.

## Scope

Thai tourism and hotel occupancy, focused on the **Central Region** with the other regions as a benchmark.

## Steps

- [x] **1. Business requirements**: target users and business questions
  1. Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year?
  2. How does seasonality affect hotel occupancy, and which months are high or low season?
  3. Does weather or rainfall affect visitor numbers and occupancy?
  4. Do long holidays and festivals really increase visitor numbers?
  5. How do government promoted secondary provinces grow compared with main provinces?
- [x] **2. Source profiling**: source inventory and data quality issue table (outputs in `data/profiling/`)
- [x] **3. Extract to staging**: `stg_*` tables with `source_system` (`src/staging/`, notebook section 3)
- [x] **4. Transform and data quality**: at least 6 cleaning rules, DQ log and quarantine (14 rules in `src/transform/`, notebook section 4)
- [x] **5. Dimensional design**: star schema, grain, data dictionary (`design/`, `src/model/`, notebook section 5)
- [x] **6. Slowly changing dimension**: at least one SCD Type 2 dimension (`dim_province`, notebook section 6)
- [x] **7. Load and reconciliation**: DDL, row count, totals and foreign key checks (`src/load/`, notebook section 7)
- [x] **8. Data mart and aggregate**: at least one view and one aggregate table (`src/mart/`, notebook section 8)
- [x] **9. OLAP queries**: at least 8 queries with roll up, drill down, slice, dice, pivot and a window function (10 queries in `src/olap/`, notebook section 9)
- [x] **10. Dashboard and insight**: KPIs, at least 5 charts, a filter, insights and recommendations (`docs/dashboard/index.html`, 7 charts and 4 filters, notebook section 10)

## Data Collection

- [x] Kaggle domestic tourism, Jan 2019 to Feb 2023
- [x] MOTS monthly tourism by province, 2023 to Oct 2026
- [x] Thai public holidays, 2019 to 2026
- [ ] Open Meteo daily weather (run `python -m src.extract.fetch_weather` with internet access)
- [x] Secondary tourism cities policy for SCD Type 2 (compiled from news reports, `data/raw/policy/`)

## Deliverables

- [ ] Report (PDF and Word) and `report.html`, created only after all work is finished
- [ ] Raw data with README of sources
- [ ] Database file and CSV of every fact and dimension table
- [ ] Code that runs end to end with Run All
- [x] Dashboard
- [ ] AI usage log (in `docs/agents-log/contents/{n}/`)
- [ ] Presentation video, 5 to 10 minutes
