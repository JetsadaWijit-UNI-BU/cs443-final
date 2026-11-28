---
name: Project Handoff
description: Current state of the CS443 final project so a new session can continue seamlessly
---

# Project Handoff

Read `AGENTS.md`, `CONVENTIONS.md`, `INSTRUCTION.md` and the full log in `docs/contents/` before doing anything.

## Decisions so far

* **Domain:** Thai tourism and hotel occupancy (coffee domain is forbidden).
* **Target users:** executives of the Tourism Authority of Thailand or the Thai Hotels Association.
* **Focus:** Central Region. The warehouse loads all 77 provinces (about 13,000 fact rows) so the fact table passes 10,000 rows; other regions serve as a benchmark.
* **Business questions:**
  1. Which Central Region provinces earn the most tourism revenue, and which grow fastest year over year?
  2. How does seasonality affect hotel occupancy, and which months are high or low season?
  3. Does weather or rainfall affect visitor numbers and occupancy?
  4. Do long holidays and festivals really increase visitor numbers?
  5. How do government promoted secondary provinces grow compared with main provinces? (SCD Type 2)

## Candidate sources (not downloaded yet)

1. Ministry of Tourism and Sports monthly tourism statistics by province (CSV or Excel), for example https://data.go.th/en/dataset/dataset_30_185
2. Open Meteo Historical Weather API, daily rainfall and temperature per province capital (JSON): https://open-meteo.com/en/docs/historical-weather-api
3. Nager.Date public holidays for Thailand (JSON): https://date.nager.at/api/v3/PublicHolidays/{year}/TH
4. Province master data and the 55 secondary tourism cities list with revision dates (CSV), for SCD Type 2

## Branches and pull requests

* `docs/usage-log`: prompt and answer log plus docs web view, PR #1 open, awaiting owner approval.
* `docs/source-inventory`: stacked on `docs/usage-log`; holds this handoff and the conventions. No PR yet.

## Next step

Download the raw data with scripts under `src/`, save raw files under `data/raw/` with a README of sources, URLs, download dates and licenses, then run Source Profiling (step 2). Ask the owner before each major step, per `AGENTS.md`.
