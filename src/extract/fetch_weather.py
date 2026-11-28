"""Extract daily weather for every Thai province from the Open Meteo APIs.

Step 1 geocodes each province (name taken from the Kaggle source) with the
Open Meteo Geocoding API. Step 2 downloads daily weather for the analysis
window from the Open Meteo Historical Weather API. Both responses are saved
unchanged as raw JSON so that profiling and cleaning happen later in the ETL.

Sources (CC BY 4.0): https://open-meteo.com/en/docs/geocoding-api and
https://open-meteo.com/en/docs/historical-weather-api

Run from the repository root (needs internet access):
    python -m src.extract.fetch_weather
"""
import json
import time
from datetime import date

import pandas as pd
import requests

from src.config import END_DATE, KAGGLE_FILE, OPENMETEO_DIR, START_DATE

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
DAILY_VARS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "rain_sum",
    "precipitation_hours",
]

# Search terms for provinces whose Kaggle spelling the geocoder does not resolve.
# Filled in after a first run reports unresolved names.
GEOCODE_OVERRIDES: dict[str, str] = {}


def get_json(url: str, params: dict, retries: int = 4) -> dict:
    for attempt in range(retries):
        try:
            res = requests.get(url, params=params, timeout=60)
            if res.status_code == 429:
                raise requests.HTTPError("rate limited")
            res.raise_for_status()
            return res.json()
        except (requests.RequestException, ValueError):
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt * 5)
    raise RuntimeError("unreachable")


def load_provinces() -> list[str]:
    df = pd.read_csv(KAGGLE_FILE, usecols=["province_eng"])
    return sorted(df["province_eng"].str.strip().unique())


def geocode(province: str) -> dict | None:
    term = GEOCODE_OVERRIDES.get(province, province)
    data = get_json(GEOCODE_URL, {"name": term, "count": 10, "country_code": "TH", "format": "json"})
    results = data.get("results") or []
    # Prefer the province (admin1) itself, then any place inside it.
    for r in results:
        if r.get("feature_code") == "ADM1":
            return r
    return results[0] if results else None


def main() -> None:
    OPENMETEO_DIR.mkdir(parents=True, exist_ok=True)
    provinces = load_provinces()

    coords, unresolved = [], []
    for name in provinces:
        hit = geocode(name)
        if hit is None:
            unresolved.append(name)
            continue
        coords.append({
            "province_eng": name,
            "geocode_name": hit.get("name"),
            "admin1": hit.get("admin1"),
            "latitude": hit["latitude"],
            "longitude": hit["longitude"],
        })
    (OPENMETEO_DIR / "province_coordinates.json").write_text(
        json.dumps({"extracted_on": date.today().isoformat(), "records": coords}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Geocoded {len(coords)} of {len(provinces)} provinces")
    if unresolved:
        print("Unresolved, add to GEOCODE_OVERRIDES:", unresolved)

    responses = []
    for c in coords:
        data = get_json(ARCHIVE_URL, {
            "latitude": c["latitude"],
            "longitude": c["longitude"],
            "start_date": START_DATE,
            "end_date": END_DATE,
            "daily": ",".join(DAILY_VARS),
            "timezone": "Asia/Bangkok",
        })
        data["province_eng"] = c["province_eng"]
        responses.append(data)
        print(f"  {c['province_eng']}: {len(data['daily']['time'])} days")
        time.sleep(1)  # stay well under the free API rate limit

    out = OPENMETEO_DIR / f"{START_DATE[:4]}_{END_DATE[:4]}_daily_weather.json"
    out.write_text(json.dumps({
        "source": "Open Meteo Historical Weather API",
        "source_url": ARCHIVE_URL,
        "license": "CC BY 4.0",
        "extracted_on": date.today().isoformat(),
        "responses": responses,
    }, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
