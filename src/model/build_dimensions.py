"""Step 5: create the star schema and fill the dimensions that do not change.

Runs SCHEMA_SQL (drops and recreates every dimension and fact table), then
fills dim_date, dim_visitor_type, dim_data_source, dim_rainfall_band and
dim_data_quality from the clean_* tables. dim_province is the SCD Type 2
dimension and is filled in step 6; the facts are loaded in step 7.
Also saves the data dictionary as meta_data_dictionary.
"""
import sqlite3

import pandas as pd

from src.config import COVID_END, COVID_START, DB_PATH, END_YEAR, START_YEAR
from src.model.schema import BUS_MATRIX, DATA_DICTIONARY, DICTIONARY_COLS, SCHEMA_SQL
from src.profiling.readers import THAI_MONTHS

TMD_SEASONS = {12: "winter", 1: "winter", 2: "winter", 11: "winter",
               3: "summer", 4: "summer", 5: "summer"}  # June to October: rainy
RAINFALL_BANDS = [  # (key, name, min mm inclusive, max mm exclusive)
    (0, "Unknown", None, None),
    (1, "Dry", 0, 50),
    (2, "Moderate", 50, 150),
    (3, "Wet", 150, 300),
    (4, "Very wet", 300, None),
]
VISITOR_TYPES = [(1, "THAI", "Thai visitors", "นักท่องเที่ยวชาวไทย"),
                 (2, "FOREIGN", "Foreign visitors", "นักท่องเที่ยวชาวต่างชาติ")]
STATUS_LABELS = {"F": "Kaggle published figure", "R": "MOTS revised figure", "P": "MOTS preliminary figure"}

# Unknown member (surrogate key 0) of each dimension: a fact row whose lookup
# fails points here instead of being dropped or breaking a foreign key.
UNKNOWN_ROWS = {
    "dim_date": {"date_key": 0, "month_start_date": "unknown", "year": 0, "year_be": 0, "quarter": 0,
                 "month_no": 0, "month_name_en": "Unknown", "month_name_th": "Unknown", "year_month": "unknown",
                 "tmd_season": "unknown", "covid_phase": "unknown", "is_covid_period": 0, "holiday_count": 0,
                 "holiday_weekdays": 0, "days_off": 0, "long_weekend_count": 0, "holiday_names": None},
    "dim_visitor_type": {"visitor_type_key": 0, "visitor_type_code": "UNKNOWN", "visitor_type_en": "Unknown",
                         "visitor_type_th": "ไม่ทราบ"},
    "dim_data_source": {"source_key": 0, "source_system": "UNKNOWN", "source_file": "unknown",
                        "data_status": "U", "status_label": "Unknown"},
    "dim_data_quality": {"dq_key": 0, "is_zero": -1, "is_preliminary": -1, "is_total_mismatch": -1, "dq_label": "Unknown"},
}


def with_unknown(name: str, df: pd.DataFrame) -> pd.DataFrame:
    """Put the Unknown member (key 0) first."""
    return pd.concat([pd.DataFrame([UNKNOWN_ROWS[name]]), df], ignore_index=True)


def build_dim_date(holidays: pd.DataFrame) -> pd.DataFrame:
    days = pd.DataFrame({"day": pd.date_range(f"{START_YEAR}-01-01", f"{END_YEAR}-12-31", freq="D")})
    off = set(pd.to_datetime(holidays.loc[holidays["is_day_off"] == 1, "holiday_date"]))
    days["is_weekend"] = days["day"].dt.dayofweek >= 5
    days["is_holiday_off"] = days["day"].isin(off)
    days["is_day_off"] = days["is_weekend"] | days["is_holiday_off"]
    # Breaks of 3 or more consecutive days off, counted in the month they start.
    run_id = (days["is_day_off"] != days["is_day_off"].shift()).cumsum()
    runs = days[days["is_day_off"]].groupby(run_id).agg(start=("day", "min"), length=("day", "size"))
    long_breaks = runs[runs["length"] >= 3]["start"].dt.to_period("M").value_counts()

    days["month"] = days["day"].dt.to_period("M")
    monthly = days.groupby("month").agg(
        days_off=("is_day_off", "sum"),
        holiday_weekdays=("is_holiday_off", lambda s: int((s & ~days.loc[s.index, "is_weekend"]).sum())),
    )
    h = holidays.assign(month=pd.to_datetime(holidays["holiday_date"]).dt.to_period("M"))
    names = h.groupby("month").agg(holiday_count=("holiday_name", "size"),
                                   holiday_names=("holiday_name", lambda s: "; ".join(s)))
    dim = monthly.join(names).join(long_breaks.rename("long_weekend_count")).reset_index()
    start = dim["month"].dt.to_timestamp()
    thai_names = {v: k for k, v in THAI_MONTHS.items()}
    covid = start.between(COVID_START, COVID_END)
    return pd.DataFrame({
        "date_key": start.dt.strftime("%Y%m%d").astype(int),
        "month_start_date": start.dt.strftime("%Y-%m-%d"),
        "year": start.dt.year,
        "year_be": start.dt.year + 543,
        "quarter": start.dt.quarter,
        "month_no": start.dt.month,
        "month_name_en": start.dt.month_name(),
        "month_name_th": start.dt.month.map(thai_names),
        "year_month": start.dt.strftime("%Y-%m"),
        "tmd_season": start.dt.month.map(TMD_SEASONS).fillna("rainy"),
        "covid_phase": pd.Series("after", index=dim.index).mask(covid, "during").mask(start < COVID_START, "before"),
        "is_covid_period": covid.astype(int),
        "holiday_count": dim["holiday_count"].fillna(0).astype(int),
        "holiday_weekdays": dim["holiday_weekdays"].astype(int),
        "days_off": dim["days_off"].astype(int),
        "long_weekend_count": dim["long_weekend_count"].fillna(0).astype(int),
        "holiday_names": dim["holiday_names"],
    })


def build_dim_visitor_type() -> pd.DataFrame:
    return pd.DataFrame(VISITOR_TYPES, columns=["visitor_type_key", "visitor_type_code", "visitor_type_en", "visitor_type_th"])


def build_dim_data_source(tourism: pd.DataFrame) -> pd.DataFrame:
    src = (tourism.assign(data_status=tourism["data_status"].fillna("F"))
           [["source_system", "source_file", "data_status"]].drop_duplicates()
           .sort_values(["source_system", "source_file", "data_status"]).reset_index(drop=True))
    src.insert(0, "source_key", range(1, len(src) + 1))
    src["status_label"] = src["data_status"].map(STATUS_LABELS)
    return src


def build_dim_rainfall_band() -> pd.DataFrame:
    bands = pd.DataFrame(RAINFALL_BANDS, columns=["rainfall_band_key", "band_name", "min_rain_mm", "max_rain_mm"])
    bands["band_order"] = bands["rainfall_band_key"]
    return bands


def build_dim_data_quality() -> pd.DataFrame:
    rows = []
    for zero in (0, 1):
        for prelim in (0, 1):
            for mismatch in (0, 1):
                flags = [name for name, on in (("zero", zero), ("preliminary", prelim), ("total mismatch", mismatch)) if on]
                rows.append((zero, prelim, mismatch, ", ".join(flags) or "clean"))
    dq = pd.DataFrame(rows, columns=["is_zero", "is_preliminary", "is_total_mismatch", "dq_label"])
    dq.insert(0, "dq_key", range(1, len(dq) + 1))
    return dq


def data_dictionary() -> pd.DataFrame:
    return pd.DataFrame(DATA_DICTIONARY, columns=DICTIONARY_COLS)


def bus_matrix() -> pd.DataFrame:
    dims = ["dim_date", "dim_province", "dim_visitor_type", "dim_data_source", "dim_rainfall_band", "dim_data_quality"]
    return pd.DataFrame([{d: ("X" if d in used else "") for d in dims} for used in BUS_MATRIX.values()],
                        index=pd.Index(list(BUS_MATRIX), name="business_process"))


def run_dimensions() -> dict[str, pd.DataFrame]:
    with sqlite3.connect(DB_PATH) as conn:
        tourism = pd.read_sql_query("SELECT source_system, source_file, data_status FROM clean_tourism", conn)
        holidays = pd.read_sql_query("SELECT * FROM clean_holiday", conn)
        conn.executescript(SCHEMA_SQL)
        dims = {
            "dim_date": build_dim_date(holidays),
            "dim_visitor_type": build_dim_visitor_type(),
            "dim_data_source": build_dim_data_source(tourism),
            "dim_rainfall_band": build_dim_rainfall_band(),
            "dim_data_quality": build_dim_data_quality(),
        }
        dims = {name: (with_unknown(name, df) if name in UNKNOWN_ROWS else df) for name, df in dims.items()}
        for name, df in dims.items():
            df.to_sql(name, conn, if_exists="append", index=False)  # keep the DDL types and keys
        dictionary = data_dictionary()
        dictionary.to_sql("meta_data_dictionary", conn, if_exists="replace", index=False)
    return {**dims, "meta_data_dictionary": dictionary}


def markdown_table(df: pd.DataFrame) -> str:
    cells = df.astype(str).replace({"None": "", "nan": ""})
    rows = [" | ".join(df.columns), " | ".join("---" for _ in df.columns)]
    rows += [" | ".join(r) for r in cells.itertuples(index=False)]
    return "\n".join(f"| {r} |" for r in rows)


def write_dictionary_markdown(path) -> None:
    """Write the data dictionary and bus matrix to a Markdown file (command line only)."""
    d = data_dictionary()
    lines = ["# Data Dictionary", "", "Generated by `python -m src.model.build_dimensions` from `src/model/schema.py`.", ""]
    lines += ["## Bus matrix", "", markdown_table(bus_matrix().reset_index()), ""]
    for table, cols in d.groupby("table_name", sort=False):
        lines += [f"## {table}", "", markdown_table(cols.drop(columns="table_name")), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> dict[str, pd.DataFrame]:
    return run_dimensions()


if __name__ == "__main__":
    from src.config import ROOT
    out = main()
    write_dictionary_markdown(ROOT / "design" / "data_dictionary.md")
    for name, df in out.items():
        print(f"{name}: {len(df):,} rows")
