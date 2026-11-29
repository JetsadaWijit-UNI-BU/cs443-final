"""Step 9: OLAP queries.

Each query answers a business question (Q1 to Q5 from step 1) with one or more
OLAP operations: roll-up, drill-down, slice, dice, pivot, and window functions.
Full years 2019 to 2025 are compared; 2026 has data to October only.
The interpretation of each result is in INTERPRETATIONS.
"""
import sqlite3

import pandas as pd

from src.config import DB_PATH

OLAP_QUERIES = [
    {
        "id": "OLAP1",
        "question": "Q1",
        "operation": "Roll-up",
        "title": "Revenue rolled up from region to the whole country, 2019 vs 2025",
        "sql": """
SELECT COALESCE(region_eng, 'ALL REGIONS') AS region,
       ROUND(SUM(CASE WHEN year = 2019 THEN revenue_baht END) / 1e9, 1) AS revenue_2019_bn,
       ROUND(SUM(CASE WHEN year = 2025 THEN revenue_baht END) / 1e9, 1) AS revenue_2025_bn,
       ROUND(100.0 * SUM(CASE WHEN year = 2025 THEN revenue_baht END)
             / SUM(CASE WHEN year = 2019 THEN revenue_baht END), 1) AS recovery_pct
FROM (
    SELECT region_eng, year, SUM(revenue_baht) AS revenue_baht FROM agg_region_year GROUP BY region_eng, year
    UNION ALL
    SELECT NULL, year, SUM(revenue_baht) FROM agg_region_year GROUP BY year
)
GROUP BY region_eng
ORDER BY region_eng IS NULL, revenue_2025_bn DESC
""",
    },
    {
        "id": "OLAP2",
        "question": "Q1",
        "operation": "Window function (LAG, RANK), slice on the Central Region",
        "title": "Central provinces: 2025 revenue, growth over 2024 and rank",
        "sql": """
WITH yearly AS (
    SELECT province_eng, year, SUM(revenue_baht) AS revenue_baht
    FROM mart_central_tourism
    WHERE year BETWEEN 2019 AND 2025
    GROUP BY province_eng, year
), growth AS (
    SELECT province_eng, year, revenue_baht,
           LAG(revenue_baht) OVER (PARTITION BY province_eng ORDER BY year) AS revenue_prev_year
    FROM yearly
)
SELECT province_eng,
       ROUND(revenue_baht / 1e9, 2) AS revenue_2025_bn,
       ROUND(100.0 * (revenue_baht - revenue_prev_year) / revenue_prev_year, 1) AS growth_vs_2024_pct,
       RANK() OVER (ORDER BY revenue_baht DESC) AS revenue_rank,
       RANK() OVER (ORDER BY (revenue_baht - revenue_prev_year) / revenue_prev_year DESC) AS growth_rank
FROM growth
WHERE year = 2025
ORDER BY revenue_rank
""",
    },
    {
        "id": "OLAP3",
        "question": "Q1",
        "operation": "Drill-down (region > province > month)",
        "title": "Drill down from the Central Region to its top non Bangkok province by month, 2025",
        "sql": """
WITH top_province AS (
    SELECT province_eng FROM mart_central_tourism
    WHERE year = 2025 AND is_bangkok = 0
    GROUP BY province_eng ORDER BY SUM(revenue_baht) DESC LIMIT 1
)
SELECT 'region' AS level, 'central' AS member, NULL AS month,
       ROUND(SUM(revenue_baht) / 1e9, 2) AS revenue_bn, SUM(visitors) AS visitors
FROM mart_central_tourism WHERE year = 2025
UNION ALL
SELECT 'province', province_eng, NULL, ROUND(SUM(revenue_baht) / 1e9, 2), SUM(visitors)
FROM mart_central_tourism WHERE year = 2025 AND province_eng IN (SELECT province_eng FROM top_province)
GROUP BY province_eng
UNION ALL
SELECT 'month', province_eng, year_month, ROUND(SUM(revenue_baht) / 1e9, 2), SUM(visitors)
FROM mart_central_tourism WHERE year = 2025 AND province_eng IN (SELECT province_eng FROM top_province)
GROUP BY province_eng, year_month
""",
    },
    {
        "id": "OLAP4",
        "question": "Q2",
        "operation": "Pivot (month x year)",
        "title": "Average hotel occupancy (%) of Central provinces by month and year",
        "sql": """
SELECT month_no, month_name_en,
       ROUND(AVG(CASE WHEN year = 2019 THEN occupancy_rate END), 1) AS y2019,
       ROUND(AVG(CASE WHEN year = 2021 THEN occupancy_rate END), 1) AS y2021,
       ROUND(AVG(CASE WHEN year = 2023 THEN occupancy_rate END), 1) AS y2023,
       ROUND(AVG(CASE WHEN year = 2024 THEN occupancy_rate END), 1) AS y2024,
       ROUND(AVG(CASE WHEN year = 2025 THEN occupancy_rate END), 1) AS y2025
FROM mart_occupancy_monthly
WHERE region_eng = 'central'
GROUP BY month_no, month_name_en
ORDER BY month_no
""",
    },
    {
        "id": "OLAP5",
        "question": "Q2",
        "operation": "Window function (RANK, moving average), dice on Central and after COVID",
        "title": "High and low season: months ranked by Central occupancy, 2023 to 2025",
        "sql": """
WITH monthly AS (
    SELECT year, month_no, month_name_en, AVG(occupancy_rate) AS occupancy
    FROM mart_occupancy_monthly
    WHERE region_eng = 'central' AND year BETWEEN 2023 AND 2025
    GROUP BY year, month_no
)
SELECT month_no, month_name_en,
       ROUND(AVG(occupancy), 1) AS avg_occupancy_2023_2025,
       ROUND(AVG(AVG(occupancy)) OVER (ORDER BY month_no ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING), 1) AS moving_avg_3_months,
       RANK() OVER (ORDER BY AVG(occupancy) DESC) AS season_rank
FROM monthly
GROUP BY month_no, month_name_en
ORDER BY month_no
""",
    },
    {
        "id": "OLAP6",
        "question": "Q3",
        "operation": "Slice (season, rainfall band) on the Central Region after COVID",
        "title": "Occupancy and visitors in the rainy season vs summer and winter",
        "sql": """
SELECT o.tmd_season, o.rainfall_band,
       COUNT(*) AS province_months,
       ROUND(AVG(o.occupancy_rate), 1) AS avg_occupancy,
       ROUND(AVG(o.visitors_all)) AS avg_visitors_per_province_month
FROM mart_occupancy_monthly o
WHERE o.region_eng = 'central' AND o.covid_phase = 'after' AND o.year <= 2025
GROUP BY o.tmd_season, o.rainfall_band
ORDER BY avg_occupancy DESC
""",
    },
    {
        "id": "OLAP7",
        "question": "Q4",
        "operation": "Dice (Central, Thai visitors, after COVID) with a window function",
        "title": "Holiday lift: Thai visitors in months with long weekends vs the province's yearly average",
        "sql": """
WITH monthly AS (
    SELECT province_eng, year, month_no, long_weekend_count, SUM(visitors) AS visitors
    FROM mart_central_tourism
    WHERE visitor_type_code = 'THAI' AND covid_phase = 'after' AND year BETWEEN 2023 AND 2025
    GROUP BY province_eng, year, month_no
), indexed AS (
    SELECT *, 100.0 * visitors / AVG(visitors) OVER (PARTITION BY province_eng, year) AS visitor_index
    FROM monthly
)
SELECT CASE WHEN long_weekend_count = 0 THEN '0 long weekends'
            WHEN long_weekend_count = 1 THEN '1 long weekend'
            ELSE '2 or more long weekends' END AS holiday_group,
       COUNT(*) AS province_months,
       ROUND(AVG(visitor_index), 1) AS avg_visitor_index
FROM indexed
GROUP BY holiday_group
ORDER BY holiday_group
""",
    },
    {
        "id": "OLAP8",
        "question": "Q5",
        "operation": "Dice on the SCD Type 2 status in force at the time (excluding Bangkok)",
        "title": "Secondary vs main provinces: revenue growth in the 2024 tax incentive months (May to Nov) over the same months of 2023",
        "sql": """
WITH period AS (
    SELECT p.is_secondary_city, d.year, SUM(f.revenue_baht) AS revenue_baht, SUM(f.visitors) AS visitors,
           GROUP_CONCAT(DISTINCT p.promotion_status) AS status_in_force
    FROM fact_tourism f
    JOIN dim_date d ON d.date_key = f.date_key
    JOIN dim_province p ON p.province_key = f.province_key
    WHERE d.year IN (2023, 2024) AND d.month_no BETWEEN 5 AND 11 AND p.is_bangkok = 0
    GROUP BY p.is_secondary_city, d.year
)
SELECT CASE is_secondary_city WHEN 1 THEN 'secondary (55)' ELSE 'main (21, excluding Bangkok)' END AS province_group,
       MAX(CASE WHEN year = 2024 THEN status_in_force END) AS status_in_force_2024,
       ROUND(MAX(CASE WHEN year = 2023 THEN revenue_baht END) / 1e9, 1) AS revenue_may_nov_2023_bn,
       ROUND(MAX(CASE WHEN year = 2024 THEN revenue_baht END) / 1e9, 1) AS revenue_may_nov_2024_bn,
       ROUND(100.0 * (MAX(CASE WHEN year = 2024 THEN revenue_baht END) - MAX(CASE WHEN year = 2023 THEN revenue_baht END))
             / MAX(CASE WHEN year = 2023 THEN revenue_baht END), 1) AS revenue_growth_pct,
       ROUND(100.0 * (MAX(CASE WHEN year = 2024 THEN visitors END) - MAX(CASE WHEN year = 2023 THEN visitors END))
             / MAX(CASE WHEN year = 2023 THEN visitors END), 1) AS visitor_growth_pct
FROM period
GROUP BY is_secondary_city
""",
    },
    {
        "id": "OLAP9",
        "question": "Q5",
        "operation": "Roll-up by year with a window function (LAG) on the SCD Type 2 attribute",
        "title": "Yearly revenue growth of secondary vs main provinces (excluding Bangkok), 2019 to 2025",
        "sql": """
WITH yearly AS (
    SELECT d.year, p.is_secondary_city, SUM(f.revenue_baht) AS revenue_baht
    FROM fact_tourism f
    JOIN dim_date d ON d.date_key = f.date_key
    JOIN dim_province p ON p.province_key = f.province_key
    WHERE p.is_bangkok = 0 AND d.year BETWEEN 2019 AND 2025
    GROUP BY d.year, p.is_secondary_city
)
SELECT year,
       ROUND(SUM(CASE WHEN is_secondary_city = 1 THEN revenue_baht END) / 1e9, 1) AS secondary_bn,
       ROUND(SUM(CASE WHEN is_secondary_city = 0 THEN revenue_baht END) / 1e9, 1) AS main_bn,
       ROUND(100.0 * SUM(CASE WHEN is_secondary_city = 1 THEN revenue_baht END) / SUM(revenue_baht), 1) AS secondary_share_pct,
       ROUND(100.0 * (SUM(CASE WHEN is_secondary_city = 1 THEN revenue_baht END)
             / LAG(SUM(CASE WHEN is_secondary_city = 1 THEN revenue_baht END)) OVER (ORDER BY year) - 1), 1) AS secondary_growth_pct,
       ROUND(100.0 * (SUM(CASE WHEN is_secondary_city = 0 THEN revenue_baht END)
             / LAG(SUM(CASE WHEN is_secondary_city = 0 THEN revenue_baht END)) OVER (ORDER BY year) - 1), 1) AS main_growth_pct
FROM yearly
GROUP BY year
ORDER BY year
""",
    },
    {
        "id": "OLAP10",
        "question": "Q1",
        "operation": "Pivot (visitor type as columns) on Central provinces",
        "title": "Thai vs foreign revenue share by Central province, 2025",
        "sql": """
SELECT province_eng,
       ROUND(SUM(CASE WHEN visitor_type_code = 'THAI' THEN revenue_baht END) / 1e9, 2) AS thai_bn,
       ROUND(SUM(CASE WHEN visitor_type_code = 'FOREIGN' THEN revenue_baht END) / 1e9, 2) AS foreign_bn,
       ROUND(100.0 * SUM(CASE WHEN visitor_type_code = 'FOREIGN' THEN revenue_baht END) / SUM(revenue_baht), 1) AS foreign_share_pct,
       ROUND(SUM(revenue_baht) / SUM(visitors)) AS revenue_per_visitor_baht
FROM mart_central_tourism
WHERE year = 2025
GROUP BY province_eng
ORDER BY foreign_share_pct DESC
""",
    },
]

# Written from the results of the data in the repository on 2026-11-29.
INTERPRETATIONS = {
    "OLAP1": "The whole country earned 6.5% more tourism revenue in 2025 than in 2019, but the Central Region is the only "
             "region still below its 2019 level (91.3%). All other regions passed 2019 by 17% to 22%. The Central gap comes "
             "from Bangkok (see OLAP2), so the recovery problem is concentrated in one province.",
    "OLAP2": "Bangkok earns 79% of Central revenue (897 of 1,133 billion baht) but fell 4.8% in 2025 and ranks last on "
             "growth, with Ayutthaya the only other province that shrank (-3.0%). The fastest growers are small provinces: "
             "Nakhon Pathom (+9.9%), Samut Sakhon (+8.6%), Saraburi (+8.5%) and Lopburi (+8.3%).",
    "OLAP3": "Drilling from the region (1,133 billion baht in 2025) to its largest province outside Bangkok, Prachuap "
             "Khiri Khan (53.7 billion), and then to months shows December (5.4 billion) and January (5.0 billion) as the "
             "peak and September (3.6 billion) as the trough.",
    "OLAP4": "Pivoting occupancy by month and year shows the COVID collapse (2.5% in July 2021) and a steady recovery: "
             "2025 is above 2023 in every month but still below 2019 in most months, by up to 10 points in January "
             "(63.3% vs 73.4%), while August, September and December are already back at the 2019 level.",
    "OLAP5": "After COVID (2023 to 2025) December is the high season (64.8%), followed by January, February and April "
             "(Songkran). The rainy season is the low season: May to October fill ranks 7 to 12, with September the lowest (55.5%).",
    "OLAP6": "Central occupancy is highest in winter (60.3%), then summer (58.7%), and lowest in the rainy season (55.9%), "
             "with about 7% fewer visitors per province month than in winter. The rainfall band is Unknown until the Open Meteo data is "
             "downloaded; the same query then splits each season by actual rainfall.",
    "OLAP7": "Within the same province and year, months with two or more long weekends draw 4.4% more Thai visitors than "
             "the province's monthly average (index 104.4), while months with none or one are slightly below average. "
             "Holidays help only when they create several long weekends; part of the effect overlaps with the December "
             "and April peaks.",
    "OLAP8": "During the 2024 tax incentive (May to Nov), the 55 secondary provinces grew revenue 12.1% over the same months "
             "of 2023, while the 21 main provinces outside Bangkok grew 21.4%. The incentive did not make secondary "
             "provinces grow faster than main ones; their visitor growth (9.5% vs 11.7%) was also lower.",
    "OLAP9": "Secondary provinces held up better in COVID (their share rose from 16.2% in 2019 to 32.5% in 2021, because "
             "domestic travel fell less), but main provinces recovered faster afterwards. In 2025 secondary provinces grew "
             "5.8% while main provinces were flat (+0.3%), and their share is back to 18.3%.",
    "OLAP10": "Bangkok is the only Central province that depends on foreign visitors (69% of revenue, 15,746 baht per "
              "visitor). Every other Central province earns at least 63% from Thai visitors, and 11 of the 17 earn 95% or more, "
              "at 1,400 to 4,700 baht per visitor.",
}


def olap_coverage() -> pd.DataFrame:
    """Which business question and OLAP operation each query covers."""
    return pd.DataFrame([{k: q[k] for k in ("id", "question", "operation", "title")} for q in OLAP_QUERIES])


def run_olap() -> dict[str, pd.DataFrame]:
    with sqlite3.connect(DB_PATH) as conn:
        return {q["id"]: pd.read_sql_query(q["sql"], conn) for q in OLAP_QUERIES}


def main() -> dict[str, pd.DataFrame]:
    return run_olap()


if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 20)
    results = main()
    for q in OLAP_QUERIES:
        print(f"\n== {q['id']} ({q['question']}, {q['operation']}): {q['title']}")
        print(results[q["id"]].to_string(index=False))
        print(INTERPRETATIONS[q["id"]])
