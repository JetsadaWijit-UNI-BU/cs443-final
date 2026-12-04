---
name: Known Issues
description: Known limitations currently present in the data warehouse and repository.
tags:
  - agents/state
related:
  - "[[open-work]]"
updated: 2026-12-04
---

# Known Issues

## Weather data missing ^weather-missing

- **Where:** `data/raw/openmeteo/`, `fact_weather`, `dim_rainfall_band`
- **Symptom:** every fact row has rainfall band key 0 (Unknown); Q3 uses the TMD season as a proxy.
- **Workaround:** run `python -m src.extract.fetch_weather` where open-meteo.com is reachable, then [[run-pipeline]].
- **Evidence:** `recon_results` INFO rows for the Unknown member.

## Preliminary 2026 figures ^preliminary-figures

- **Where:** `data/raw/mots/2026_monthly_province.xlsx`
- **Symptom:** April to October 2026 values are preliminary and may be revised.
- **Workaround:** flagged by `is_preliminary` in `dim_data_quality`; full year comparisons stop at 2025.

## Merged branches cannot be deleted from the cloud container ^branch-delete

- **Where:** GitHub remote
- **Symptom:** `git push --delete` and the refs API return HTTP 403 through the proxy.
- **Workaround:** the owner deletes merged branches on GitHub.
