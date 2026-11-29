# Run from the Command Line

Every step also exists as a Python module under `src/`. Run them from the repository root, in this order, after [installation](installation.md):

```bash
python -m src.extract.fetch_holidays     # Thai public holidays
python -m src.extract.fetch_weather      # daily weather, needs internet access
python -m src.profiling.profile_sources  # source profiling
python -m src.staging.build_staging      # stg_* tables in data/warehouse/tourism_dw.db
python -m src.transform.clean            # clean_* tables, dq_log and quarantine_tourism
python -m src.model.build_dimensions     # star schema and dimensions, writes design/data_dictionary.md
python -m src.model.scd_province         # dim_province as SCD Type 2
python -m src.load.load_facts            # facts, recon_results and CSV export to data/warehouse/csv/
python -m src.mart.build_mart            # mart_* views and agg_* tables
python -m src.olap.queries               # OLAP query results and interpretations
python -m src.dashboard.build_dashboard  # docs/dashboard/index.html with its CSS and JS in docs/css and docs/scripts
```

The two extract commands are only needed when the raw files are missing or out of date; the repository already contains the holiday file. Each later step reads what the step before it wrote, so run them in order.

Shared paths and the analysis window (January 2019 to October 2026) are set in `src/config.py`.
