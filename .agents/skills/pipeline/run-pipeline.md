---
name: Run the Pipeline
description: Rebuild the warehouse, outputs and dashboard from the raw files. Use after changing pipeline code or data, or to get current numbers.
tags:
  - agents/skill
  - area/pipeline
related:
  - "[[pipeline-steps]]"
  - "[[test-pipeline-notebook]]"
updated: 2026-12-04
---

# Run the Pipeline

## Prerequisites

- Python 3 with `requirements.txt` installed: `pip install -r requirements.txt`.
- Raw files under `data/raw/` (in the repository).

## Steps

Run from the repository root, in order:

```bash
python -m src.profiling.profile_sources
python -m src.staging.build_staging
python -m src.transform.clean
python -m src.model.build_dimensions
python -m src.model.scd_province
python -m src.load.load_facts
python -m src.mart.build_mart
python -m src.olap.queries
python -m src.dashboard.build_dashboard
```

Extract commands are only needed when raw files are missing: `python -m src.extract.fetch_holidays`, `python -m src.extract.fetch_weather` (needs access to open-meteo.com, blocked in the cloud container).

## Verification

```bash
python -c "import sqlite3;c=sqlite3.connect('data/warehouse/tourism_dw.db');print(c.execute(\"select status,count(*) from recon_results group by status\").fetchall())"
```

Expect no `FAIL` row. `git status` should show no change to `design/data_dictionary.md` unless the schema changed.

To test the notebook instead: [[test-pipeline-notebook]].
