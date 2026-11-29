# Agent Answer 1

I read AGENTS.md, INSTRUCTION.md, the assignment brief and the Data Cafe workshop. The project needs at least 3 real public sources in at least 2 formats (CSV, JSON, Excel) that join on a shared key, a fact table with at least 10,000 rows covering at least one year, at least 5 dimensions including dim_date, and one SCD Type 2 dimension.

Project ideas:

1. **Thai tourism and hotel occupancy (recommended).** Monthly visitors, revenue and occupancy by province from the Ministry of Tourism and Sports (Excel), province master data (CSV), and holidays or weather from an Open API (JSON).
2. **Bangkok air quality (PM2.5) and health.** Hourly station readings (JSON API), station master data (CSV), and hospital or weather data (Excel).
3. **Ecommerce retail (Olist Brazil, Kaggle).** Safe technically but closest to the workshop and less original.
4. **Road accidents in Thailand.** Accident records joined with provinces, road types and a holiday calendar.
5. **Electricity or EV charging usage.** Good time grain, but mostly non Thai data.

Ideas 1 and 2 extend well to a Galaxy Schema bonus with a second fact table sharing dim_date and dim_province.
