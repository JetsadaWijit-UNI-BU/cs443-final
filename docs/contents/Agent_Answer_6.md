# Agent Answer 6

Created branch `docs/source-inventory` from `docs/usage-log`. Pull requests will only be merged after explicit approval.

Candidate real data sources for the Central Region (to be confirmed before download):

1. **Monthly tourism by province (CSV or Excel):** Ministry of Tourism and Sports domestic tourism statistics, also published on data.go.th. Visitors, revenue and occupancy rate by province, split into Thai and foreign visitors.
2. **Daily weather (JSON):** Open Meteo Historical Weather API, daily rainfall and temperature for each province capital coordinate.
3. **Public holidays (JSON):** Nager.Date public holiday API for Thailand, used to flag long holiday months.
4. **Province master and secondary city status (CSV or Excel):** province codes and region from data.go.th, plus the government list of 55 secondary tourism cities and its revision dates for SCD Type 2.

Open issue: the Central Region has about 26 provinces. At a grain of province by month by visitor type over 2019 to 2025 the fact table has about 26 x 84 x 2 = 4,368 rows, below the 10,000 row minimum. The user needs to choose how to reach it.

**Decision (user):** load all 77 provinces into the warehouse (about 13,000 fact rows) and focus the business questions and dashboard on the Central Region, using other regions as a benchmark.
