# Weather Download

Question 3 (does weather affect visitors and occupancy) needs daily rainfall from Open Meteo. The file is not in the repository yet, so the warehouse marks every rainfall band as Unknown and the dashboard uses the Thai Meteorological Department season (winter, summer, rainy) instead.

## Fetch it

On a computer with internet access, from the repository root:

```bash
pip install -r requirements.txt
python -m src.extract.fetch_weather
```

The script saves province coordinates and daily weather for every province to `data/raw/openmeteo/` (`2019_2026_daily_weather.json`). It waits between requests to stay under the free API rate limit, so it takes a few minutes.

## Use it

1. Commit the new files under `data/raw/openmeteo/` and merge them into `master` (the notebook downloads raw data from `master`).
2. Run the pipeline again ([notebook](../getting_started/notebook.md) or [command line](../getting_started/command_line.md)). The staging, cleaning and load steps then fill `stg_weather`, `clean_weather`, `fact_weather` and the rainfall band of every fact row.
