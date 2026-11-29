"""Extract every raw source into the stg_* tables of the SQLite warehouse.

Staging only changes the shape of the data: each source is mapped to a common
set of column names and every row gets source_system, source_file and
source_row for traceability. Values, spellings, units and subtotal rows are
kept exactly as in the raw files; cleaning happens in step 4 (transform).
Running it again replaces the stg_* tables, so the step is idempotent.
"""
import json
import sqlite3
from datetime import datetime

import pandas as pd

from src.config import DB_PATH, HOLIDAYS_DIR, KAGGLE_FILE, OPENMETEO_DIR, POLICY_DIR, WAREHOUSE_DIR
from src.profiling import readers

# Column order shared by both tourism sources (Kaggle CSV and MOTS Excel).
STG_TOURISM_COLS = [
    "source_system", "source_file", "source_sheet", "source_row",
    "period_raw", "year_be", "month_no", "data_status", "is_current_year",
    "province_thai_raw", "province_eng_raw", "region_thai_raw", "region_eng_raw",
    "variable", "value",
]
WEATHER_VARS = [
    "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
    "precipitation_sum", "rain_sum", "precipitation_hours",
]
STG_WEATHER_COLS = [
    "source_system", "source_file", "source_row", "province_eng_raw",
    "latitude", "longitude", "date_raw", *WEATHER_VARS,
]


def stage_kaggle() -> pd.DataFrame:
    raw = readers.read_kaggle("v2")
    stg = raw.rename(columns={
        "date": "period_raw",
        "province_thai": "province_thai_raw",
        "province_eng": "province_eng_raw",
        "region_thai": "region_thai_raw",
        "region_eng": "region_eng_raw",
    }).assign(
        source_system="KAGGLE_CSV",
        source_file=KAGGLE_FILE.name,
        source_sheet=None,
        source_row=raw.index + 2,  # line number in the CSV, after the header
        year_be=None,
        month_no=None,
        data_status=None,
        is_current_year=None,
    )
    return stg[STG_TOURISM_COLS]


def stage_mots() -> pd.DataFrame:
    raw = readers.read_all_mots_monthly()
    stg = raw.rename(columns={
        "sheet": "source_sheet",
        "excel_row": "source_row",
        "row_label": "province_thai_raw",
        "month": "month_no",
        "status": "data_status",
    }).assign(
        source_system="MOTS_XLSX",
        period_raw=raw["sheet"],
        province_eng_raw=None,
        region_thai_raw=None,
        region_eng_raw=None,
    )
    return stg[STG_TOURISM_COLS]


def stage_holidays() -> pd.DataFrame:
    path = next(HOLIDAYS_DIR.glob("*_thai_public_holidays.json"))
    records = json.loads(path.read_text(encoding="utf-8"))["records"]
    stg = pd.DataFrame(records).rename(columns={"date": "date_raw", "name": "holiday_name_raw"})
    stg.insert(0, "source_row", range(1, len(stg) + 1))  # position in the records list
    stg.insert(0, "source_file", path.name)
    stg.insert(0, "source_system", "HOLIDAYS_JSON")
    return stg


def stage_weather() -> pd.DataFrame:
    """Flatten Open Meteo responses to one row per province and day.
    Returns an empty table with the same columns when the data is not downloaded yet."""
    files = sorted(OPENMETEO_DIR.glob("*_daily_weather.json")) if OPENMETEO_DIR.exists() else []
    frames = []
    for path in files:
        for response in json.loads(path.read_text(encoding="utf-8"))["responses"]:
            daily = pd.DataFrame(response["daily"]).rename(columns={"time": "date_raw"})
            frames.append(daily.assign(
                source_system="OPENMETEO_JSON",
                source_file=path.name,
                province_eng_raw=response.get("province_eng"),
                latitude=response.get("latitude"),
                longitude=response.get("longitude"),
            ))
    if not frames:
        text_cols = {"source_system", "source_file", "province_eng_raw", "date_raw"}
        return pd.DataFrame({
            c: pd.Series(dtype="object" if c in text_cols else "Int64" if c == "source_row" else "float64")
            for c in STG_WEATHER_COLS
        })
    stg = pd.concat(frames, ignore_index=True)
    stg["source_row"] = stg.groupby("source_file").cumcount() + 1
    return stg.reindex(columns=STG_WEATHER_COLS)


def stage_policy() -> pd.DataFrame:
    """Secondary city policy periods (one row per province and policy)."""
    path = next(POLICY_DIR.glob("*_secondary_city_policy.csv"))
    stg = pd.read_csv(path, dtype=str, keep_default_na=False).rename(columns={
        "province_thai": "province_thai_raw",
        "effective_from": "effective_from_raw",
        "effective_to": "effective_to_raw",
    })
    stg.insert(0, "source_row", range(2, len(stg) + 2))  # line number in the CSV, after the header
    stg.insert(0, "source_file", path.name)
    stg.insert(0, "source_system", "POLICY_CSV")
    return stg


def build_staging() -> dict[str, pd.DataFrame]:
    """Write every stg_* table and the extract log; return the tables."""
    tables = {
        "stg_tourism": pd.concat([stage_kaggle(), stage_mots()], ignore_index=True),
        "stg_holiday": stage_holidays(),
        "stg_weather": stage_weather(),
        "stg_policy": stage_policy(),
    }
    extracted_at = datetime.now().isoformat(timespec="seconds")
    log = pd.concat([
        df.groupby(["source_system", "source_file"], dropna=False).size().rename("row_count").reset_index()
        .assign(table_name=name)
        for name, df in tables.items() if len(df)
    ], ignore_index=True)
    log = log.assign(extracted_at=extracted_at)[["table_name", "source_system", "source_file", "row_count", "extracted_at"]]

    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for name, df in tables.items():
            df.to_sql(name, conn, if_exists="replace", index=False)
        log.to_sql("stg_extract_log", conn, if_exists="replace", index=False)
    return {**tables, "stg_extract_log": log}


def main() -> dict[str, pd.DataFrame]:
    return build_staging()


if __name__ == "__main__":
    out = main()
    pd.set_option("display.width", 200)
    print(out["stg_extract_log"].to_string(index=False))
    for name in ("stg_tourism", "stg_holiday", "stg_weather", "stg_policy"):
        print(f"{name}: {len(out[name]):,} rows")
