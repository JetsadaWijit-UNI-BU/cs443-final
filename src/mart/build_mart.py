"""Step 8: data mart views and aggregate tables.

Views (always current, no extra storage):
    mart_tourism_monthly    fact_tourism joined with every dimension, ready for analysis
    mart_occupancy_monthly  fact_occupancy joined with every dimension
    mart_central_tourism    the Central Region data mart for the target users (a slice of the view)
Aggregate tables (precomputed, much smaller):
    agg_region_year         region x year x visitor type
    agg_province_month      province x month with Thai and foreign rolled up, joined with occupancy
The size comparison shows rows of the fact against each aggregate and the time
of the same question on both.
"""
import sqlite3
import time

import pandas as pd

from src.config import DB_PATH

MART_SQL = """
DROP VIEW IF EXISTS mart_central_tourism;
DROP VIEW IF EXISTS mart_tourism_monthly;
DROP VIEW IF EXISTS mart_occupancy_monthly;
DROP TABLE IF EXISTS agg_region_year;
DROP TABLE IF EXISTS agg_province_month;

CREATE VIEW mart_tourism_monthly AS
SELECT d.date_key, d.month_start_date, d.year, d.quarter, d.month_no, d.month_name_en, d.year_month,
       d.tmd_season, d.covid_phase, d.holiday_count, d.holiday_weekdays, d.days_off, d.long_weekend_count,
       p.province_key, p.province_eng, p.province_thai, p.region_eng, p.is_bangkok,
       p.is_secondary_city, p.promotion_status,
       v.visitor_type_code, v.visitor_type_en,
       s.source_system, s.status_label,
       r.band_name AS rainfall_band,
       q.dq_label, q.is_zero, q.is_preliminary,
       f.visitors, f.revenue_baht,
       CASE WHEN f.visitors > 0 THEN f.revenue_baht / f.visitors END AS revenue_per_visitor
FROM fact_tourism f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_province p ON p.province_key = f.province_key
JOIN dim_visitor_type v ON v.visitor_type_key = f.visitor_type_key
JOIN dim_data_source s ON s.source_key = f.source_key
JOIN dim_rainfall_band r ON r.rainfall_band_key = f.rainfall_band_key
JOIN dim_data_quality q ON q.dq_key = f.dq_key;

CREATE VIEW mart_occupancy_monthly AS
SELECT d.date_key, d.month_start_date, d.year, d.month_no, d.month_name_en, d.year_month,
       d.tmd_season, d.covid_phase, d.holiday_count, d.long_weekend_count,
       p.province_key, p.province_eng, p.province_thai, p.region_eng, p.is_secondary_city, p.promotion_status,
       r.band_name AS rainfall_band,
       f.occupancy_rate, f.guests_stay, f.visitors_all
FROM fact_occupancy f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_province p ON p.province_key = f.province_key
JOIN dim_rainfall_band r ON r.rainfall_band_key = f.rainfall_band_key;

CREATE VIEW mart_central_tourism AS
SELECT * FROM mart_tourism_monthly WHERE region_eng = 'central';

CREATE TABLE agg_region_year AS
SELECT p.region_eng, d.year, v.visitor_type_code,
       COUNT(DISTINCT p.province_eng) AS provinces,
       COUNT(DISTINCT d.date_key) AS months,
       SUM(f.visitors) AS visitors,
       SUM(f.revenue_baht) AS revenue_baht
FROM fact_tourism f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_province p ON p.province_key = f.province_key
JOIN dim_visitor_type v ON v.visitor_type_key = f.visitor_type_key
GROUP BY p.region_eng, d.year, v.visitor_type_code;

CREATE TABLE agg_province_month AS
SELECT t.date_key, d.year, d.month_no, d.year_month, p.province_eng, p.region_eng,
       p.is_secondary_city, p.promotion_status,
       SUM(t.visitors) AS visitors,
       SUM(CASE WHEN v.visitor_type_code = 'THAI' THEN t.visitors END) AS visitors_thai,
       SUM(CASE WHEN v.visitor_type_code = 'FOREIGN' THEN t.visitors END) AS visitors_foreign,
       SUM(t.revenue_baht) AS revenue_baht,
       MAX(o.occupancy_rate) AS occupancy_rate,
       MAX(o.guests_stay) AS guests_stay
FROM fact_tourism t
JOIN dim_date d ON d.date_key = t.date_key
JOIN dim_province p ON p.province_key = t.province_key
JOIN dim_visitor_type v ON v.visitor_type_key = t.visitor_type_key
LEFT JOIN fact_occupancy o ON o.date_key = t.date_key AND o.province_key = t.province_key
GROUP BY t.date_key, p.province_eng;
"""

# The same question (yearly revenue per region) asked of the fact and of the aggregate.
SIZE_QUESTION = {
    "fact_tourism": """SELECT p.region_eng, d.year, SUM(f.revenue_baht) FROM fact_tourism f
                       JOIN dim_date d ON d.date_key = f.date_key JOIN dim_province p ON p.province_key = f.province_key
                       GROUP BY p.region_eng, d.year""",
    "agg_province_month": "SELECT region_eng, year, SUM(revenue_baht) FROM agg_province_month GROUP BY region_eng, year",
    "agg_region_year": "SELECT region_eng, year, SUM(revenue_baht) FROM agg_region_year GROUP BY region_eng, year",
}


def size_comparison(conn, repeats: int = 20) -> pd.DataFrame:
    fact_rows = conn.execute("SELECT COUNT(*) FROM fact_tourism").fetchone()[0]
    rows = []
    for table, query in SIZE_QUESTION.items():
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        start = time.perf_counter()
        for _ in range(repeats):
            result = conn.execute(query).fetchall()
        elapsed_ms = (time.perf_counter() - start) / repeats * 1000
        rows.append({"table_name": table, "row_count": count, "rows_vs_fact": round(count / fact_rows, 4),
                     "query_ms": round(elapsed_ms, 2), "result_rows": len(result),
                     "revenue_total": sum(r[2] or 0 for r in result)})
    return pd.DataFrame(rows)


def run_mart() -> dict[str, pd.DataFrame]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(MART_SQL)
        sizes = size_comparison(conn)
        objects = pd.read_sql_query(
            "SELECT type, name FROM sqlite_master WHERE name LIKE 'mart_%' OR name LIKE 'agg_%' ORDER BY type, name", conn)
    return {"size_comparison": sizes, "mart_objects": objects}


def main() -> dict[str, pd.DataFrame]:
    return run_mart()


if __name__ == "__main__":
    out = main()
    print(out["mart_objects"].to_string(index=False))
    print(out["size_comparison"].to_string(index=False))
