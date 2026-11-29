"""Step 4: Transform and data quality.

Reads the stg_* tables, applies the cleaning rules below, and writes:
    clean_tourism       province x month x variable, one value per key
    clean_province      77 provinces with Thai and English names and region
    clean_holiday       one row per holiday date
    clean_weather       one row per province and day (empty until downloaded)
    dq_log              one row per rule: rows affected and the action taken
    quarantine_tourism  rows rejected by a validity rule, with the reason

Rules (rule_id, data quality dimension):
    DQ01 Consistency   trim spaces in province names
    DQ02 Validity      exclude MOTS regional subtotal and grand total rows
    DQ03 Consistency   correct misspelled MOTS province names
    DQ04 Consistency   map Thai province names to one English name
    DQ05 Accuracy      take the region from the MOTS regional grouping
    DQ06 Consistency   convert Buddhist Era sheet names and text dates to month dates
    DQ07 Consistency   convert MOTS revenue from million baht to baht
    DQ08 Uniqueness    one source of truth per period and the latest MOTS revision
    DQ09 Validity      quarantine negative values
    DQ10 Validity      quarantine occupancy rates outside 0 to 100
    DQ11 Accuracy      flag zero values (COVID 19 period or not)
    DQ12 Consistency   flag totals that differ from Thai plus foreign
    DQ13 Uniqueness    check that every key is unique after cleaning
    DQ14 Accuracy      flag holiday observances and substitution days
Running it again replaces every output table, so the step is idempotent.
"""
import sqlite3
from datetime import datetime

import pandas as pd

from src.config import COVID_END, COVID_START, DB_PATH, MOTS_FROM
from src.profiling.profile_sources import MOTS_TYPOS, REVENUE_METRICS, SUBTOTAL_LABELS

# English names for the regional subtotal rows of the MOTS workbooks. Each
# province belongs to the subtotal row printed below it.
MOTS_REGIONS = {
    "ภาคกลางไม่รวมกรุงเทพฯ": "central",
    "ภาคกลาง+ตว.ตก": "central",
    "ภาคตะวันออก": "east",
    "ภาคเหนือ": "north",
    "ภาคตะวันออกเฉียงเหนือ": "northeast",
    "ภาคใต้": "south",
}
REGION_THAI = {
    "central": "ภาคกลาง", "east": "ภาคตะวันออก", "north": "ภาคเหนือ",
    "northeast": "ภาคตะวันออกเฉียงเหนือ", "south": "ภาคใต้",
}
VARIABLE_UNITS = {
    "ratio_tourist_stay": "percent",
    "no_tourist_stay": "persons", "no_tourist_all": "persons",
    "no_tourist_thai": "persons", "no_tourist_foreign": "persons",
    "revenue_all": "baht", "revenue_thai": "baht", "revenue_foreign": "baht",
}
TOURISM_KEY = ["month_date", "province_eng", "variable"]


class DQLog:
    """Collects one row per cleaning rule."""

    def __init__(self):
        self.rows = []
        self.run_at = datetime.now().isoformat(timespec="seconds")

    def add(self, rule_id, rule_name, dimension, table, rows_affected, action):
        self.rows.append({
            "rule_id": rule_id, "rule_name": rule_name, "dq_dimension": dimension,
            "table_name": table, "rows_affected": int(rows_affected), "action": action,
            "run_at": self.run_at,
        })

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)


def read_table(conn, name: str) -> pd.DataFrame:
    return pd.read_sql_query(f"SELECT * FROM {name}", conn)


def mots_region_map(stg: pd.DataFrame) -> pd.DataFrame:
    """Thai province name -> region, from the order of rows in each MOTS sheet."""
    mots = stg[stg["source_system"] == "MOTS_XLSX"]
    first = mots[mots["source_sheet"] == mots["source_sheet"].iloc[0]]
    first = first[first["source_file"] == first["source_file"].iloc[0]]
    rows = first.drop_duplicates("source_row").sort_values("source_row")
    regions, pending = {}, []
    for label in rows["province_thai_raw"].str.strip():
        if label in MOTS_REGIONS:
            regions.update({p: MOTS_REGIONS[label] for p in pending})
            pending = []
        elif label not in SUBTOTAL_LABELS:
            pending.append(MOTS_TYPOS.get(label, label))
    return pd.DataFrame({"province_thai": list(regions), "region_eng": list(regions.values())})


def clean_tourism(stg: pd.DataFrame, log: DQLog) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    t = stg.copy()

    # DQ01 trim spaces
    for col in ("province_thai_raw", "province_eng_raw", "region_eng_raw"):
        t[col] = t[col].astype("string")
    spaced = (t["province_eng_raw"] != t["province_eng_raw"].str.strip()) | \
             (t["province_thai_raw"] != t["province_thai_raw"].str.strip())
    log.add("DQ01", "Trim spaces in province names", "Consistency", "stg_tourism",
            spaced.fillna(False).sum(), "strip")
    t["province_thai"] = t["province_thai_raw"].str.strip()
    t["province_eng"] = t["province_eng_raw"].str.strip()

    # DQ02 subtotal rows
    subtotal = t["province_thai"].isin(SUBTOTAL_LABELS)
    log.add("DQ02", "Exclude MOTS regional subtotal and grand total rows", "Validity", "stg_tourism",
            subtotal.sum(), "excluded; totals are recomputed from provinces in the warehouse")
    t = t[~subtotal].copy()

    # DQ03 misspelled names
    typo = t["province_thai"].isin(MOTS_TYPOS)
    log.add("DQ03", "Correct misspelled MOTS province names", "Consistency", "stg_tourism",
            typo.sum(), "mapped: " + ", ".join(f"{k} -> {v}" for k, v in MOTS_TYPOS.items()))
    t["province_thai"] = t["province_thai"].replace(MOTS_TYPOS)

    # Province reference: English names from Kaggle, region from MOTS
    kaggle = t[t["source_system"] == "KAGGLE_CSV"]
    names = kaggle.drop_duplicates("province_thai")[["province_thai", "province_eng", "region_eng_raw"]]
    regions = mots_region_map(stg)
    province = names.merge(regions, on="province_thai", how="outer", validate="one_to_one")

    # DQ04 English names for MOTS rows
    missing_eng = t["province_eng"].isna()
    t = t.drop(columns="province_eng").merge(province[["province_thai", "province_eng"]], on="province_thai", how="left")
    log.add("DQ04", "Add the English province name to MOTS rows (from the Kaggle names)", "Consistency",
            "stg_tourism", missing_eng.sum(), "lookup by Thai name")

    # DQ05 region from MOTS grouping
    wrong = province[province["region_eng_raw"].notna() &
                     (province["region_eng_raw"].replace({"east_northeast": "northeast"}) != province["region_eng"])]
    log.add("DQ05", "Take the region from the MOTS regional grouping", "Accuracy", "clean_province",
            len(wrong), "Kaggle region replaced: " + ", ".join(
                f"{r.province_eng} {r.region_eng_raw} -> {r.region_eng}" for r in wrong.itertuples()))
    province["region_thai"] = province["region_eng"].map(REGION_THAI)
    province = province.drop(columns="region_eng_raw").sort_values(["region_eng", "province_eng"]).reset_index(drop=True)

    # DQ06 month dates
    is_mots = t["source_system"] == "MOTS_XLSX"
    t["month_date"] = pd.to_datetime(t["period_raw"].where(~is_mots), errors="coerce")
    mots_dates = pd.to_datetime(dict(year=t.loc[is_mots, "year_be"] - 543, month=t.loc[is_mots, "month_no"], day=1))
    t.loc[is_mots, "month_date"] = mots_dates
    log.add("DQ06", "Convert Buddhist Era sheet names and text dates to month dates", "Consistency",
            "stg_tourism", len(t), "MOTS year_be minus 543; Kaggle text parsed")

    # DQ07 million baht to baht
    revenue = is_mots & t["variable"].isin(REVENUE_METRICS)
    t.loc[revenue, "value"] = t.loc[revenue, "value"] * 1_000_000
    log.add("DQ07", "Convert MOTS revenue from million baht to baht", "Consistency", "stg_tourism",
            revenue.sum(), "multiplied by 1,000,000")

    # DQ08 one source per period, latest MOTS revision
    kaggle_late = (~is_mots) & (t["month_date"] >= MOTS_FROM)
    t = t[~kaggle_late].copy()
    is_mots = t["source_system"] == "MOTS_XLSX"
    t["file_year"] = t["source_file"].str[:4].astype(int)
    t = t.sort_values(["file_year", "is_current_year"], ascending=[False, False])
    before = len(t)
    t = t.drop_duplicates(TOURISM_KEY, keep="first")
    log.add("DQ08", "Keep one value per key: Kaggle to Dec 2022, MOTS from Jan 2023 using the latest file",
            "Uniqueness", "stg_tourism", kaggle_late.sum() + before - len(t),
            f"dropped {kaggle_late.sum()} Kaggle rows from {MOTS_FROM} and {before - len(t)} older MOTS revisions")

    # DQ09 / DQ10 quarantine
    negative = t["value"] < 0
    occupancy = (t["variable"] == "ratio_tourist_stay") & ~t["value"].between(0, 100)
    quarantine = pd.concat([
        t[negative].assign(rule_id="DQ09", reason="negative value"),
        t[occupancy].assign(rule_id="DQ10", reason="occupancy rate outside 0 to 100"),
    ], ignore_index=True)
    log.add("DQ09", "Quarantine negative values", "Validity", "stg_tourism", negative.sum(), "moved to quarantine_tourism")
    log.add("DQ10", "Quarantine occupancy rates outside 0 to 100", "Validity", "stg_tourism",
            occupancy.sum(), "moved to quarantine_tourism")
    t = t[~(negative | occupancy)].copy()

    # DQ11 zero flags
    t["is_zero"] = (t["value"] == 0).astype(int)
    t["is_covid_period"] = t["month_date"].between(COVID_START, COVID_END).astype(int)
    covid_zero = (t["is_zero"] == 1) & (t["is_covid_period"] == 1)
    log.add("DQ11", "Flag zero values; zeros in the COVID 19 period are kept as real values", "Accuracy",
            "clean_tourism", t["is_zero"].sum(),
            f"kept with is_zero = 1 ({covid_zero.sum()} in the COVID 19 period, {t['is_zero'].sum() - covid_zero.sum()} outside)")

    # DQ12 totals vs parts
    wide = t.pivot_table(index=["month_date", "province_eng"], columns="variable", values="value", aggfunc="first")
    gaps = []
    for total, parts, tol in (("no_tourist_all", ["no_tourist_thai", "no_tourist_foreign"], 1),
                              ("revenue_all", ["revenue_thai", "revenue_foreign"], 50_000)):
        gap = (wide[total] - wide[parts].sum(axis=1, min_count=2)).abs()
        gaps.append(gap[gap > tol].rename(total))
    mismatch = pd.concat(gaps, axis=1).reset_index().melt(id_vars=["month_date", "province_eng"], var_name="variable").dropna()
    t = t.merge(mismatch.assign(is_total_mismatch=1)[TOURISM_KEY + ["is_total_mismatch"]], on=TOURISM_KEY, how="left")
    t["is_total_mismatch"] = t["is_total_mismatch"].fillna(0).astype(int)
    log.add("DQ12", "Flag totals that differ from Thai plus foreign", "Consistency", "clean_tourism",
            t["is_total_mismatch"].sum(), "flagged; the fact table stores Thai and foreign separately")

    # DQ13 unique keys
    dup = t.duplicated(TOURISM_KEY).sum()
    log.add("DQ13", "Check that province, month and variable are unique", "Uniqueness", "clean_tourism",
            dup, "none needed" if dup == 0 else "error")
    if dup:
        raise ValueError(f"{dup} duplicate keys in clean_tourism")

    t["unit"] = t["variable"].map(VARIABLE_UNITS)
    t["month_date"] = t["month_date"].dt.strftime("%Y-%m-%d")
    clean = t[["month_date", "province_thai", "province_eng", "variable", "value", "unit",
               "source_system", "source_file", "source_sheet", "source_row", "data_status",
               "is_zero", "is_covid_period", "is_total_mismatch"]]
    clean = clean.sort_values(TOURISM_KEY).reset_index(drop=True)
    quarantine["month_date"] = quarantine["month_date"].dt.strftime("%Y-%m-%d")
    quarantine = quarantine[["rule_id", "reason", "source_system", "source_file", "source_sheet", "source_row",
                             "month_date", "province_thai", "province_eng", "variable", "value"]]
    return clean, province, quarantine


def clean_holidays(stg: pd.DataFrame, log: DQLog) -> pd.DataFrame:
    h = stg.rename(columns={"holiday_name_raw": "holiday_name"})
    h["holiday_date"] = pd.to_datetime(h["date_raw"]).dt.strftime("%Y-%m-%d")
    h["is_observance"] = h["holiday_name"].str.contains("Children", case=False).astype(int)
    h["is_substitution"] = h["holiday_name"].str.contains("in lieu", case=False).astype(int)
    h["is_day_off"] = 1 - h["is_observance"]
    log.add("DQ14", "Flag holiday observances (not days off) and substitution days", "Accuracy", "stg_holiday",
            h["is_observance"].sum() + h["is_substitution"].sum(),
            f"{h['is_observance'].sum()} observances with is_day_off = 0, {h['is_substitution'].sum()} substitution days flagged")
    return h[["holiday_date", "holiday_name", "is_day_off", "is_observance", "is_substitution", "source_file", "source_row"]]


def clean_weather(stg: pd.DataFrame) -> pd.DataFrame:
    w = stg.copy()
    w["province_eng"] = w["province_eng_raw"].astype("string").str.strip()
    w["weather_date"] = pd.to_datetime(w["date_raw"]).dt.strftime("%Y-%m-%d") if len(w) else w["date_raw"]
    keep = ["weather_date", "province_eng", "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
            "precipitation_sum", "rain_sum", "precipitation_hours", "source_file", "source_row"]
    return w[keep]


def run_transform() -> dict[str, pd.DataFrame]:
    log = DQLog()
    with sqlite3.connect(DB_PATH) as conn:
        tourism, province, quarantine = clean_tourism(read_table(conn, "stg_tourism"), log)
        tables = {
            "clean_tourism": tourism,
            "clean_province": province,
            "clean_holiday": clean_holidays(read_table(conn, "stg_holiday"), log),
            "clean_weather": clean_weather(read_table(conn, "stg_weather")),
            "quarantine_tourism": quarantine,
        }
        tables["dq_log"] = log.frame().sort_values("rule_id").reset_index(drop=True)
        for name, df in tables.items():
            df.to_sql(name, conn, if_exists="replace", index=False)
    return tables


def main() -> dict[str, pd.DataFrame]:
    return run_transform()


if __name__ == "__main__":
    out = main()
    pd.set_option("display.width", 220, "display.max_colwidth", 90)
    print(out["dq_log"].drop(columns="run_at").to_string(index=False))
    print(out["quarantine_tourism"].to_string(index=False))
    for name, df in out.items():
        print(f"{name}: {len(df):,} rows")
