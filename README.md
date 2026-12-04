# CS443 Final Project: Thai Tourism Mini Data Warehouse

Final project for **CS443 Data Warehousing**: a mini data warehouse built from public Thai tourism data, focused on the **Central Region** with the other regions as a benchmark. It answers five business questions for tourism executives: revenue and growth by province, seasonality of hotel occupancy, the effect of weather, the effect of long holidays, and the growth of government promoted secondary provinces.

## Contents

* **Data:** Kaggle domestic tourism (2019 to 2022) and Ministry of Tourism and Sports figures (2023 to October 2026) for all 77 provinces, Thai public holidays, and the secondary tourism cities policy.
* **Warehouse:** a SQLite star schema with three facts (tourism, occupancy, weather), six dimensions with Unknown members, and a province dimension kept as SCD Type 2.
* **Pipeline:** `src/pipeline.ipynb` runs all 10 steps with Run All, from staging and data quality rules to reconciliation, a data mart, OLAP queries and the dashboard. It runs on its own, including on Google Colab.
* **Docs site:** `docs/index.html` links the **Dashboard** (`docs/dashboard/`: KPIs, seven charts, four filters, and insights with recommendations) and the **Agents Log** (`docs/agents-log/`: every prompt and answer), with a navigation bar on every page.

Progress and deliverables are tracked in [`ROADMAP.md`](ROADMAP.md).

## Documentation

| Topic | Page |
|---|---|
| Wiki index | [`wiki/README.md`](wiki/README.md) |
| Installation | [`wiki/getting_started/installation.md`](wiki/getting_started/installation.md) |
| Run the notebook | [`wiki/getting_started/notebook.md`](wiki/getting_started/notebook.md) |
| Run from the command line | [`wiki/getting_started/command_line.md`](wiki/getting_started/command_line.md) |
| Repository structure | [`wiki/repository/structure.md`](wiki/repository/structure.md) |
| Data sources | [`wiki/data/sources.md`](wiki/data/sources.md) |
| Weather download | [`wiki/data/weather_download.md`](wiki/data/weather_download.md) |
| Pipeline steps | [`wiki/warehouse/pipeline_steps.md`](wiki/warehouse/pipeline_steps.md) |
| Star schema | [`wiki/warehouse/star_schema.md`](wiki/warehouse/star_schema.md) |
| Query the warehouse | [`wiki/warehouse/querying.md`](wiki/warehouse/querying.md) |
| Use the dashboard | [`wiki/dashboard/usage.md`](wiki/dashboard/usage.md) |
| Browse the AI usage log | [`wiki/usage_log/browsing.md`](wiki/usage_log/browsing.md) |
| Presentation script (English) | [`wiki/presentation/scripts/en_us.md`](wiki/presentation/scripts/en_us.md) |
| Presentation script (Thai) | [`wiki/presentation/scripts/th_th.md`](wiki/presentation/scripts/th_th.md) |

## License

See [`LICENSE`](LICENSE). Third party data keeps its original license as listed in [`data/raw/README.md`](data/raw/README.md).
