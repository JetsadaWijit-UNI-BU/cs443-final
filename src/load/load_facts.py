"""Step 7: load the fact tables and reconcile them with the sources.

Loads fact_tourism (province x month x visitor type), fact_occupancy and
fact_weather (province x month) into the DDL created in step 5. Each business
key is looked up to a surrogate key; a failed lookup gets the Unknown member
(key 0). The province key is the dim_province version valid in the month
(SCD Type 2 lookup). Then reconciliation checks row counts, totals against the
clean data and against the raw sources, and orphan foreign keys, and saves the
results as recon_results. Every dimension and fact table is also exported to
CSV in data/warehouse/csv/.
"""
import sqlite3

import pandas as pd

from src.config import CSV_DIR, DB_PATH
from src.model.build_dimensions import RAINFALL_BANDS
from src.profiling.profile_sources import MOTS_TYPOS, SUBTOTAL_LABELS

VISITOR_MEASURES = {  # visitor type code -> (visitors variable, revenue variable)
    "THAI": ("no_tourist_thai", "revenue_thai"),
    "FOREIGN": ("no_tourist_foreign", "revenue_foreign"),
}
FACT_KEYS = {
    "fact_tourism": ["date_key", "province_key", "visitor_type_key", "source_key", "rainfall_band_key", "dq_key"],
    "fact_occupancy": ["date_key", "province_key", "source_key", "rainfall_band_key", "dq_key"],
    "fact_weather": ["date_key", "province_key", "rainfall_band_key"],
}
KEY_DIMENSION = {
    "date_key": "dim_date", "province_key": "dim_province", "visitor_type_key": "dim_visitor_type",
    "source_key": "dim_data_source", "rainfall_band_key": "dim_rainfall_band", "dq_key": "dim_data_quality",
}


def rainfall_band_key(rain_mm: pd.Series) -> pd.Series:
    key = pd.Series(0, index=rain_mm.index)
    for band_key, _, low, high in RAINFALL_BANDS:
        if low is None:
            continue
        inside = rain_mm >= low
        if high is not None:
            inside &= rain_mm < high
        key = key.mask(inside, band_key)
    return key.astype(int)


def province_key_lookup(rows: pd.DataFrame, dim_province: pd.DataFrame) -> pd.Series:
    """SCD Type 2 lookup: the province version whose validity covers month_date (Unknown = 0)."""
    merged = rows[["province_eng", "month_date"]].reset_index().merge(
        dim_province[["province_key", "province_eng", "effective_from", "effective_to"]], on="province_eng", how="left")
    valid = merged[(merged["month_date"] >= merged["effective_from"]) & (merged["month_date"] <= merged["effective_to"])]
    return valid.set_index("index")["province_key"].reindex(rows.index).fillna(0).astype(int)


def month_rows(clean: pd.DataFrame) -> pd.DataFrame:
    """One row per province and month with every variable as a column, plus lineage and flags."""
    wide = clean.pivot_table(index=["month_date", "province_eng"], columns="variable", values="value", aggfunc="first")
    meta = clean.groupby(["month_date", "province_eng"]).agg(
        source_system=("source_system", "first"), source_file=("source_file", "first"),
        data_status=("data_status", "first"), is_total_mismatch=("is_total_mismatch", "max"))
    rows = wide.join(meta).reset_index()
    rows["data_status"] = rows["data_status"].fillna("F")
    return rows


def lookup_keys(rows: pd.DataFrame, dims: dict[str, pd.DataFrame], weather: pd.DataFrame) -> pd.DataFrame:
    rows = rows.copy()
    date_keys = dims["dim_date"].set_index("month_start_date")["date_key"]
    rows["date_key"] = rows["month_date"].map(date_keys).fillna(0).astype(int)
    rows["province_key"] = province_key_lookup(rows, dims["dim_province"])
    source = dims["dim_data_source"]
    rows = rows.merge(source[["source_key", "source_system", "source_file", "data_status"]],
                      on=["source_system", "source_file", "data_status"], how="left")
    rows["source_key"] = rows["source_key"].fillna(0).astype(int)
    rain = weather.set_index(["month_date", "province_eng"])["rainfall_band_key"] if len(weather) else pd.Series(dtype=int)
    rows["rainfall_band_key"] = [int(rain.get((m, p), 0)) for m, p in zip(rows["month_date"], rows["province_eng"])]
    rows["is_preliminary"] = (rows["data_status"] == "P").astype(int)
    return rows


def dq_key_lookup(rows: pd.DataFrame, is_zero: pd.Series, dim_dq: pd.DataFrame) -> pd.Series:
    flags = pd.DataFrame({"is_zero": is_zero.astype(int), "is_preliminary": rows["is_preliminary"],
                          "is_total_mismatch": rows["is_total_mismatch"].astype(int)})
    keys = flags.merge(dim_dq, on=["is_zero", "is_preliminary", "is_total_mismatch"], how="left")["dq_key"]
    return keys.fillna(0).astype(int).set_axis(rows.index)


def monthly_weather(clean_weather: pd.DataFrame) -> pd.DataFrame:
    if clean_weather.empty:
        return pd.DataFrame(columns=["month_date", "province_eng", "rain_mm", "rainy_days", "temperature_mean",
                                     "temperature_max", "rainfall_band_key"])
    w = clean_weather.assign(month_date=pd.to_datetime(clean_weather["weather_date"]).dt.strftime("%Y-%m-01"))
    m = w.groupby(["month_date", "province_eng"]).agg(
        rain_mm=("rain_sum", "sum"), rainy_days=("rain_sum", lambda s: int((s >= 1).sum())),
        temperature_mean=("temperature_2m_mean", "mean"), temperature_max=("temperature_2m_max", "max")).reset_index()
    m["rainfall_band_key"] = rainfall_band_key(m["rain_mm"])
    return m


def build_facts(clean: pd.DataFrame, clean_weather: pd.DataFrame, dims: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    weather = monthly_weather(clean_weather)
    rows = lookup_keys(month_rows(clean), dims, weather)
    visitor_keys = dims["dim_visitor_type"].set_index("visitor_type_code")["visitor_type_key"]

    tourism = []
    for code, (visitors_var, revenue_var) in VISITOR_MEASURES.items():
        part = rows.assign(visitor_type_key=int(visitor_keys.get(code, 0)),
                           visitors=rows[visitors_var], revenue_baht=rows[revenue_var])
        part["dq_key"] = dq_key_lookup(part, (part["visitors"] == 0) | (part["revenue_baht"] == 0), dims["dim_data_quality"])
        tourism.append(part)
    fact_tourism = pd.concat(tourism, ignore_index=True)[FACT_KEYS["fact_tourism"] + ["visitors", "revenue_baht"]]

    occ = rows.assign(occupancy_rate=rows["ratio_tourist_stay"], guests_stay=rows["no_tourist_stay"],
                      visitors_all=rows["no_tourist_all"])
    zero = (occ[["occupancy_rate", "guests_stay", "visitors_all"]] == 0).any(axis=1)
    occ["dq_key"] = dq_key_lookup(occ, zero, dims["dim_data_quality"])
    fact_occupancy = occ[FACT_KEYS["fact_occupancy"] + ["occupancy_rate", "guests_stay", "visitors_all"]]

    if len(weather):
        weather["date_key"] = weather["month_date"].map(dims["dim_date"].set_index("month_start_date")["date_key"]).fillna(0).astype(int)
        weather["province_key"] = province_key_lookup(weather, dims["dim_province"])
    fact_weather = weather.reindex(columns=FACT_KEYS["fact_weather"] + ["rain_mm", "rainy_days", "temperature_mean", "temperature_max"])
    return {"fact_tourism": fact_tourism, "fact_occupancy": fact_occupancy, "fact_weather": fact_weather}


def raw_source_totals(stg: pd.DataFrame) -> pd.DataFrame:
    """Thai plus foreign visitors and revenue per year, computed straight from stg_tourism
    (independent of the transform code): Kaggle to 2022, and for each later year the
    latest MOTS file that contains the month."""
    t = stg[stg["variable"].isin(["no_tourist_thai", "no_tourist_foreign", "revenue_thai", "revenue_foreign"])].copy()
    t = t[~t["province_thai_raw"].str.strip().isin(SUBTOTAL_LABELS)]
    kaggle = t[(t["source_system"] == "KAGGLE_CSV") & (t["period_raw"] < "2023")].copy()
    kaggle["year"] = kaggle["period_raw"].str[:4].astype(int)
    mots = t[t["source_system"] == "MOTS_XLSX"].copy()
    mots["year"] = mots["year_be"] - 543
    mots = mots[mots["year"] >= 2023]
    latest = mots.groupby(["year", "month_no"])["source_file"].transform("max")
    mots = mots[mots["source_file"] == latest]
    mots["value"] = mots["value"].where(~mots["variable"].str.startswith("revenue"), mots["value"] * 1_000_000)
    both = pd.concat([kaggle, mots])
    both["measure"] = both["variable"].str.startswith("revenue").map({True: "revenue_baht", False: "visitors"})
    both = both[both["value"] >= 0]  # the quarantined negatives are excluded on purpose
    return both.pivot_table(index="year", columns="measure", values="value", aggfunc="sum")


def reconcile(conn) -> pd.DataFrame:
    q = lambda s: pd.read_sql_query(s, conn)
    one = lambda s: q(s).iloc[0, 0]
    checks = []

    def add(group, check, expected, actual, tolerance=0.0, info=False):
        diff = abs((actual or 0) - (expected or 0))
        status = "INFO" if info else ("PASS" if diff <= tolerance else "FAIL")
        checks.append({"check_group": group, "check_name": check, "expected": expected, "actual": actual,
                       "difference": actual - expected, "status": status})

    # Row counts
    stg_rows = one("SELECT COUNT(*) FROM stg_tourism")
    clean_rows = one("SELECT COUNT(*) FROM clean_tourism")
    quarantined = one("SELECT COUNT(*) FROM quarantine_tourism")
    excluded = one("SELECT SUM(rows_affected) FROM dq_log WHERE rule_id IN ('DQ02', 'DQ08')")
    add("row count", "stg_tourism = clean + quarantine + excluded (DQ02, DQ08)", stg_rows, clean_rows + quarantined + excluded)
    province_months = one("SELECT COUNT(*) FROM (SELECT DISTINCT month_date, province_eng FROM clean_tourism)")
    add("row count", "fact_tourism = province months x 2 visitor types", province_months * 2, one("SELECT COUNT(*) FROM fact_tourism"))
    add("row count", "fact_occupancy = province months", province_months, one("SELECT COUNT(*) FROM fact_occupancy"))
    add("row count", "fact_weather = province months with weather", one("SELECT COUNT(*) FROM (SELECT DISTINCT substr(weather_date, 1, 7), province_eng FROM clean_weather)"),
        one("SELECT COUNT(*) FROM fact_weather"))

    # Totals against the clean data
    for measure, variables in (("visitors", "'no_tourist_thai', 'no_tourist_foreign'"),
                               ("revenue_baht", "'revenue_thai', 'revenue_foreign'")):
        add("total vs clean", f"fact_tourism {measure}", one(f"SELECT SUM(value) FROM clean_tourism WHERE variable IN ({variables})"),
            one(f"SELECT SUM({measure}) FROM fact_tourism"), tolerance=0.5)
    add("total vs clean", "fact_occupancy guests_stay", one("SELECT SUM(value) FROM clean_tourism WHERE variable = 'no_tourist_stay'"),
        one("SELECT SUM(guests_stay) FROM fact_occupancy"), tolerance=0.5)

    # Totals per year against the raw staging data
    raw = raw_source_totals(q("SELECT * FROM stg_tourism"))
    fact_year = q("""SELECT d.year, SUM(f.visitors) AS visitors, SUM(f.revenue_baht) AS revenue_baht
                     FROM fact_tourism f JOIN dim_date d ON d.date_key = f.date_key GROUP BY d.year""").set_index("year")
    for year in raw.index:
        for measure in ("visitors", "revenue_baht"):
            add("total vs raw source", f"{int(year)} {measure}", float(raw.at[year, measure]), float(fact_year.at[year, measure]), tolerance=1.0)

    # National monthly revenue against the source's own grand total row (MOTS "รวมทั้งหมด")
    grand = q("""SELECT year_be - 543 AS year, month_no, value * 1000000 AS source_total, source_file
                 FROM stg_tourism WHERE province_thai_raw = 'รวมทั้งหมด' AND variable = 'revenue_all' AND is_current_year = 1""")
    grand = grand[grand["source_file"] == grand.groupby("year")["source_file"].transform("max")]
    ours = q("""SELECT d.year, d.month_no, SUM(f.revenue_baht) AS fact_total FROM fact_tourism f
                JOIN dim_date d ON d.date_key = f.date_key GROUP BY d.year, d.month_no""")
    m = grand.merge(ours, on=["year", "month_no"])
    within = ((m["fact_total"] - m["source_total"]).abs() <= m["source_total"] * 0.001).sum()
    add("total vs raw source", "MOTS months where national revenue is within 0.1% of the grand total row", len(m), int(within))

    # Foreign keys
    for fact, keys in FACT_KEYS.items():
        for key in keys:
            dim = KEY_DIMENSION[key]
            orphans = one(f"SELECT COUNT(*) FROM {fact} f LEFT JOIN {dim} d ON d.{key} = f.{key} WHERE d.{key} IS NULL")
            add("foreign key", f"{fact}.{key} has no orphan", 0, orphans)
            unknown = one(f"SELECT COUNT(*) FROM {fact} WHERE {key} = 0")
            expected_unknown = one(f"SELECT COUNT(*) FROM {fact}") if key == "rainfall_band_key" and one("SELECT COUNT(*) FROM fact_weather") == 0 else 0
            add("unknown member", f"{fact}.{key} rows pointing to Unknown", expected_unknown, unknown,
                info=key == "rainfall_band_key")
    add("foreign key", "PRAGMA foreign_key_check violations", 0, len(q("PRAGMA foreign_key_check")))
    return pd.DataFrame(checks)


def export_csv(conn) -> list[str]:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    tables = pd.read_sql_query(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND (name LIKE 'dim_%' OR name LIKE 'fact_%') ORDER BY name", conn)["name"]
    for name in tables:
        pd.read_sql_query(f"SELECT * FROM {name}", conn).to_csv(CSV_DIR / f"{name}.csv", index=False, encoding="utf-8-sig")
    return list(tables)


def run_load() -> dict[str, pd.DataFrame]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        clean = pd.read_sql_query("SELECT * FROM clean_tourism", conn)
        clean_weather = pd.read_sql_query("SELECT * FROM clean_weather", conn)
        dims = {name: pd.read_sql_query(f"SELECT * FROM {name}", conn) for name in
                ("dim_date", "dim_province", "dim_visitor_type", "dim_data_source", "dim_data_quality")}
        facts = build_facts(clean, clean_weather, dims)
        for name, df in facts.items():
            conn.execute(f"DELETE FROM {name}")
            df.to_sql(name, conn, if_exists="append", index=False)  # DDL keeps the keys and constraints
        conn.commit()
        recon = reconcile(conn)
        recon.to_sql("recon_results", conn, if_exists="replace", index=False)
        export_csv(conn)
    return {**facts, "recon_results": recon}


def main() -> dict[str, pd.DataFrame]:
    return run_load()


if __name__ == "__main__":
    out = main()
    pd.set_option("display.width", 220, "display.max_colwidth", 80)
    print(out["recon_results"].to_string(index=False))
    for name in FACT_KEYS:
        print(f"{name}: {len(out[name]):,} rows")
