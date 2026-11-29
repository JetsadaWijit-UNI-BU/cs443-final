"""Step 10: dashboard and insight.

Builds the HTML dashboard from the data mart into the docs site (docs/index.html
links it and the agents log through the same top navigation):
    docs/dashboard/index.html               layout, KPI tiles, insights and the province x month rows as JSON
    docs/css/dashboard/style.css            dashboard layout and light and dark theme
    docs/scripts/dashboard/script.js        filters, KPIs and charts
    docs/scripts/dashboard/plotly.min.js    Plotly.js copied from the plotly Python package
The page also uses the shared site styles docs/css/main.css and docs/css/header.css,
and the navigation from docs/partials/nav.html is copied into index.html at build
time; outside a clone these files are downloaded from the repository once.
Every file is local, so index.html opens from disk with no server and no
internet access.
    KPIs     revenue, growth over the same months of the previous year,
             visitors, average hotel occupancy, foreign share of revenue
    Charts   1 revenue by province (Q1)       2 revenue growth by province (Q1)
             3 monthly revenue trend (Q1)     4 occupancy month x year heatmap (Q2)
             5 occupancy by season (Q3)       6 visitor index by long weekends (Q4)
             7 secondary vs main provinces, indexed to 2019 (Q5)
    Filters  region, province, visitor type and year
The insights and recommendations are computed from the same rows, so their
numbers always match the warehouse.
"""
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd
import plotly
import requests

from src.config import DASHBOARD_DIR, DB_PATH, DOCS_DIR

DASHBOARD_FILE = DASHBOARD_DIR / "index.html"
# Site wide files kept in the repository: shared styles and the navigation partial.
SHARED_FILES = ["css/main.css", "css/header.css", "partials/nav.html"]
SHARED_URL = "https://raw.githubusercontent.com/JetsadaWijit-UNI-BU/cs443-final/master/docs/"
FULL_YEAR = 2025  # last complete year; 2026 has data to October only

ROWS_SQL = """
WITH t AS (
    SELECT date_key, province_eng,
           MAX(region_eng) AS region_eng, MAX(is_bangkok) AS is_bangkok, MAX(is_secondary_city) AS is_secondary_city,
           SUM(CASE WHEN visitor_type_code = 'THAI' THEN visitors END) AS visitors_thai,
           SUM(CASE WHEN visitor_type_code = 'FOREIGN' THEN visitors END) AS visitors_foreign,
           SUM(CASE WHEN visitor_type_code = 'THAI' THEN revenue_baht END) AS revenue_thai,
           SUM(CASE WHEN visitor_type_code = 'FOREIGN' THEN revenue_baht END) AS revenue_foreign
    FROM mart_tourism_monthly
    GROUP BY date_key, province_eng
)
SELECT t.*, d.year, d.month_no, d.tmd_season, d.covid_phase, d.long_weekend_count, o.occupancy_rate
FROM t
JOIN dim_date d ON d.date_key = t.date_key
LEFT JOIN mart_occupancy_monthly o ON o.date_key = t.date_key AND o.province_eng = t.province_eng
WHERE t.region_eng <> 'unknown'
ORDER BY t.date_key, t.province_eng
"""


def load_rows(conn) -> pd.DataFrame:
    df = pd.read_sql_query(ROWS_SQL, conn)
    df["visitors"] = df["visitors_thai"].fillna(0) + df["visitors_foreign"].fillna(0)
    df["revenue"] = df["revenue_thai"].fillna(0) + df["revenue_foreign"].fillna(0)
    return df


def to_payload(df: pd.DataFrame) -> dict:
    """Columnar JSON: provinces and months listed once, rows refer to them by index."""
    provinces = (df[["province_eng", "region_eng", "is_bangkok"]].drop_duplicates("province_eng")
                 .sort_values("province_eng").reset_index(drop=True))
    months = (df[["date_key", "year", "month_no", "tmd_season", "covid_phase", "long_weekend_count"]]
              .drop_duplicates("date_key").sort_values("date_key").reset_index(drop=True))
    p_index = {name: i for i, name in enumerate(provinces["province_eng"])}
    m_index = {key: i for i, key in enumerate(months["date_key"])}

    def column(name, digits=0, scale=1.0):
        values = (df[name] / scale).round(digits)
        return [None if pd.isna(v) else (int(v) if digits == 0 else float(v)) for v in values]

    return {
        "provinces": [{"name": r.province_eng, "region": r.region_eng, "bkk": int(r.is_bangkok)}
                      for r in provinces.itertuples()],
        "months": [{"y": int(r.year), "m": int(r.month_no), "season": r.tmd_season, "covid": r.covid_phase,
                    "lw": int(r.long_weekend_count)} for r in months.itertuples()],
        "fullYear": FULL_YEAR,
        "rows": {
            "p": [p_index[v] for v in df["province_eng"]],
            "t": [m_index[v] for v in df["date_key"]],
            "sec": [int(v) for v in df["is_secondary_city"]],
            "tv": column("visitors_thai"), "fv": column("visitors_foreign"),
            # revenue in million baht keeps the page small
            "tr": column("revenue_thai", 3, 1e6), "fr": column("revenue_foreign", 3, 1e6),
            "occ": column("occupancy_rate", 2),
        },
    }


def pct(a, b):
    return 100.0 * (a / b - 1)


def compute_insights(df: pd.DataFrame) -> dict:
    """The headline numbers quoted in the insight cards (Central Region unless said otherwise)."""
    y, prev = FULL_YEAR, FULL_YEAR - 1
    central = df[df["region_eng"] == "central"]
    rev = lambda d, year: d.loc[d["year"] == year, "revenue"].sum()

    by_prov = central.groupby(["province_eng", "year"])["revenue"].sum().unstack()
    growth = (by_prov[y] / by_prov[prev] - 1).mul(100).sort_values(ascending=False)
    top = central[central["province_eng"].isin(growth.head(4).index) & (central["year"] == y)]
    bkk = central[central["is_bangkok"] == 1]

    after = central[(central["covid_phase"] == "after") & central["year"].between(2023, y)]
    occ_month = after.groupby("month_no")["occupancy_rate"].mean()
    not_covid = central[central["covid_phase"] != "during"]
    occ_season = not_covid.groupby("tmd_season")["occupancy_rate"].mean()

    monthly = after.groupby(["province_eng", "year", "month_no", "long_weekend_count"])["visitors_thai"].sum().reset_index()
    monthly["index"] = 100 * monthly["visitors_thai"] / monthly.groupby(["province_eng", "year"])["visitors_thai"].transform("mean")
    lw_index = monthly.groupby(monthly["long_weekend_count"].clip(upper=2))["index"].mean()

    window = df[(df["is_bangkok"] == 0) & df["month_no"].between(5, 11)]
    def incentive_growth(sec):
        g = window[window["is_secondary_city"] == sec]
        return pct(rev(g, 2024), rev(g, 2023))

    month_name = lambda m: pd.Timestamp(2000, int(m), 1).strftime("%B")
    return {
        "national_recovery": 100 * rev(df, y) / rev(df, 2019),
        "central_recovery": 100 * rev(central, y) / rev(central, 2019),
        "central_revenue_bn": rev(central, y) / 1e9,
        "bkk_share": 100 * rev(bkk, y) / rev(central, y),
        "bkk_growth": pct(rev(bkk, y), rev(bkk, prev)),
        "bkk_foreign_share": 100 * bkk.loc[bkk["year"] == y, "revenue_foreign"].sum() / rev(bkk, y),
        "top_growers": [(name, value) for name, value in growth.head(4).items()],
        "top_thai_share": 100 * top["revenue_thai"].sum() / top["revenue"].sum(),
        "peak_month": (month_name(occ_month.idxmax()), occ_month.max()),
        "low_month": (month_name(occ_month.idxmin()), occ_month.min()),
        "season_occ": occ_season.round(1).to_dict(),
        "lw_index": lw_index.round(1).to_dict(),
        "incentive_secondary": incentive_growth(1),
        "incentive_main": incentive_growth(0),
    }


def insight_cards(s: dict) -> list[dict]:
    growers = ", ".join(f"{n} {v:+.1f}%" for n, v in s["top_growers"])
    season = s["season_occ"]
    lw = s["lw_index"]
    return [
        {"q": "Q1", "title": "Central revenue still below 2019",
         "text": f"Thailand earned {s['national_recovery']:.1f}% of its 2019 tourism revenue in {FULL_YEAR}, but the Central "
                 f"Region only {s['central_recovery']:.1f}%. Bangkok makes {s['bkk_share']:.0f}% of Central revenue and fell "
                 f"{abs(s['bkk_growth']):.1f}% in {FULL_YEAR}; {s['bkk_foreign_share']:.0f}% of its revenue comes from foreign visitors.",
         "action": "Treat Bangkok as its own segment and track foreign arrivals monthly, because it moves the whole region."},
        {"q": "Q1", "title": "Fastest growing provinces",
         "text": f"Revenue growth {FULL_YEAR} over {FULL_YEAR - 1}: {growers}. All four are near Bangkok, and "
                 f"{s['top_thai_share']:.0f}% of their revenue comes from Thai visitors.",
         "action": "Promote short trips and weekend packages from Bangkok to these provinces."},
        {"q": "Q2", "title": "Clear high and low season",
         "text": f"Central hotel occupancy peaks in {s['peak_month'][0]} ({s['peak_month'][1]:.1f}%) and is lowest in "
                 f"{s['low_month'][0]} ({s['low_month'][1]:.1f}%), average of 2023 to {FULL_YEAR}.",
         "action": "Plan events and price discounts for May to October to fill rooms in the low season."},
        {"q": "Q3", "title": "Rainy season has the lowest occupancy",
         "text": f"Average occupancy by TMD season outside COVID: winter {season.get('winter', 0):.1f}%, summer "
                 f"{season.get('summer', 0):.1f}%, rainy {season.get('rainy', 0):.1f}%. Daily rainfall is not loaded yet, so the "
                 "season is used as the weather proxy.",
         "action": "Load the Open Meteo weather data to measure rain directly, and offer indoor attractions in the rainy months."},
        {"q": "Q4", "title": "Long weekends lift Thai visitors",
         "text": f"Thai visitor index (100 = the province's monthly average in the year): {lw.get(0, 0):.1f} with no long "
                 f"weekend, {lw.get(1, 0):.1f} with one, {lw.get(2, 0):.1f} with two or more (Central, 2023 to {FULL_YEAR}).",
         "action": "Announce campaigns before months with two or more long weekends and add transport capacity."},
        {"q": "Q5", "title": "Secondary provinces grew slower during the 2024 incentive",
         "text": f"In May to November 2024, when the tax incentive was in force, revenue of the 55 secondary provinces grew "
                 f"{s['incentive_secondary']:.1f}% over the same months of 2023, against {s['incentive_main']:.1f}% for main "
                 "provinces (excluding Bangkok).",
         "action": "Pair future incentives with marketing and transport links; the tax deduction alone was not followed by faster growth."},
    ]


def kpi_table(df: pd.DataFrame, region: str = "central", year: int = FULL_YEAR) -> pd.DataFrame:
    """The KPI tiles for the dashboard's default filter, as a table for the notebook."""
    d = df[df["region_eng"] == region]
    cur, prev = d[d["year"] == year], d[d["year"] == year - 1]
    return pd.DataFrame([
        {"kpi": "Revenue (billion baht)", "value": round(cur["revenue"].sum() / 1e9, 1)},
        {"kpi": f"Revenue growth over {year - 1} (%)", "value": round(pct(cur["revenue"].sum(), prev["revenue"].sum()), 1)},
        {"kpi": "Visitors (million)", "value": round(cur["visitors"].sum() / 1e6, 1)},
        {"kpi": "Average hotel occupancy (%)", "value": round(cur["occupancy_rate"].mean(), 1)},
        {"kpi": "Foreign share of revenue (%)", "value": round(100 * cur["revenue_foreign"].sum() / cur["revenue"].sum(), 1)},
    ]).assign(region=region, year=year)


INDEX_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Thai Tourism Dashboard</title>
<link rel="stylesheet" href="../css/main.css">
<link rel="stylesheet" href="../css/header.css">
<link rel="stylesheet" href="../css/dashboard/style.css">
</head>
<body>
__NAV__
<div class="wrap">
  <header>
    <div>
      <h1>Thai Tourism Dashboard</h1>
      <p class="sub">Province tourism and hotel occupancy, January 2019 to October 2026. Source: Kaggle (to 2022) and MOTS (from 2023).</p>
    </div>
    <button class="theme" id="theme" type="button">Switch theme</button>
  </header>

  <div class="filters" role="group" aria-label="Filters">
    <label>Region <select id="f-region"></select></label>
    <label>Province <select id="f-province"></select></label>
    <label>Visitor type <select id="f-visitor">
      <option value="all">Thai and foreign</option><option value="thai">Thai</option><option value="foreign">Foreign</option>
    </select></label>
    <label>Year <select id="f-year"></select></label>
  </div>

  <section class="kpis" id="kpis" aria-live="polite"></section>

  <section class="grid">
    <div class="card chart tall"><h2>Revenue by province</h2><p class="q" id="c1-sub">Q1</p><div class="plot" id="c1"></div></div>
    <div class="card chart tall"><h2>Revenue growth by province</h2><p class="q" id="c2-sub">Q1</p><div class="plot" id="c2"></div></div>
    <div class="card chart wide"><h2>Monthly revenue</h2><p class="q">Q1 · million baht; shaded band is the COVID 19 period (Mar 2020 to Sep 2022)</p><div class="plot" id="c3"></div></div>
    <div class="card chart wide"><h2>Hotel occupancy by month and year</h2><p class="q">Q2 · average occupancy rate (%) of the selected provinces</p><div class="plot" id="c4"></div></div>
    <div class="card chart"><h2>Occupancy by season</h2><p class="q">Q3 · average occupancy (%) by TMD season, COVID months excluded; rainfall bands appear once weather data is loaded</p><div class="plot" id="c5"></div></div>
    <div class="card chart"><h2>Visitors in months with long weekends</h2><p class="q">Q4 · visitor index of the selected visitor type, 100 = the province's monthly average in that year, 2023 onwards</p><div class="plot" id="c6"></div></div>
    <div class="card chart wide"><h2>Secondary vs main provinces</h2><p class="q">Q5 · revenue per month indexed to 2019 = 100, Bangkok excluded; shaded band is the 2024 tax incentive (May to Nov)</p><div class="plot" id="c7"></div></div>
  </section>

  <details class="card">
    <summary>Table view: provinces in the selected region and year</summary>
    <div class="table-wrap"><table id="table"></table></div>
  </details>

  <h2 class="section">Insights and recommendations</h2>
  <section class="insights">__INSIGHTS__</section>

  <footer>Generated by <code>src/dashboard/build_dashboard.py</code> from the SQLite warehouse. 2026 covers January to October, so growth for 2026 compares the same months of 2025.</footer>
</div>

<script src="../scripts/dashboard/plotly.min.js"></script>
<script id="dashboard-data" type="application/json">__DATA__</script>
<script src="../scripts/dashboard/script.js"></script>
</body>
</html>
"""

STYLE_CSS = r"""/* Navigation comes from the shared docs/css/header.css; --max and --space align it with .wrap. */
:root {
  --max: 1280px; --space: 16px;
  color-scheme: light;
  --page: #f9f9f9; --surface: #ffffff; --ink: #191919; --ink-2: #666666;
  --grid: #e7e7e7; --axis: #c2c2c2; --border: rgba(11,11,11,0.10);
  --s1: #257de0; --s2: #f47230; --bar-muted: #c9c9c9;
  --up: #006c10; --down: #dc3c3d; --mid: #efefef; --shade: rgba(102,102,102,0.10);
  --seq: #cce3fd,#9dc8f7,#6aabf1,#338ced,#2370cd,#1757ac,#0e3d7e;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --page: #0b0b0b; --surface: #191919; --ink: #efefef; --ink-2: #9c9c9c;
    --grid: #303030; --axis: #474747; --border: rgba(255,255,255,0.10);
    --s1: #338ced; --s2: #e76624; --bar-muted: #4a4a4a;
    --up: #53c556; --down: #eb6263; --mid: #383838; --shade: rgba(156,156,156,0.12);
    --seq: #0e3d7e,#0f4a96,#1b64be,#257de0,#519ced,#84b9f3,#b6d5f8;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --page: #0b0b0b; --surface: #191919; --ink: #efefef; --ink-2: #9c9c9c;
  --grid: #303030; --axis: #474747; --border: rgba(255,255,255,0.10);
  --s1: #338ced; --s2: #e76624; --bar-muted: #4a4a4a;
  --up: #53c556; --down: #eb6263; --mid: #383838; --shade: rgba(156,156,156,0.12);
  --seq: #0e3d7e,#0f4a96,#1b64be,#257de0,#519ced,#84b9f3,#b6d5f8;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--ink);
  font: 15px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
.wrap { width: 100%; max-width: 1280px; margin: 0 auto; padding: 24px 16px 48px; }
header { display: flex; flex-wrap: wrap; gap: 8px 24px; align-items: flex-end; justify-content: space-between; }
h1 { font-size: 1.6rem; margin: 0; }
.sub { color: var(--ink-2); margin: 4px 0 0; }
.theme { border: 1px solid var(--border); background: var(--surface); color: var(--ink);
  border-radius: 8px; padding: 6px 12px; cursor: pointer; font: inherit; }
.filters { position: sticky; top: 0; z-index: 5; display: flex; flex-wrap: wrap; gap: 12px;
  margin: 20px 0; padding: 12px 0; background: var(--page); border-bottom: 1px solid var(--border); }
.filters label { display: flex; flex-direction: column; font-size: 0.8rem; color: var(--ink-2); gap: 4px; }
.filters select { min-width: 160px; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--surface); color: var(--ink); font: inherit; font-size: 0.95rem; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
.kpi .label { color: var(--ink-2); font-size: 0.85rem; }
.kpi .value { font-size: 1.9rem; font-weight: 650; margin-top: 4px; }
.kpi .unit { font-size: 0.95rem; font-weight: 500; color: var(--ink-2); margin-left: 6px; }
.kpi .note { color: var(--ink-2); font-size: 0.8rem; }
.up { color: var(--up); } .down { color: var(--down); }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 12px; }
.grid .wide { grid-column: 1 / -1; }
.chart h2 { font-size: 1rem; margin: 0; }
.chart .q { color: var(--ink-2); font-size: 0.8rem; margin: 2px 0 8px; }
.plot { width: 100%; height: 340px; }
.tall .plot { height: 460px; }
h2.section { font-size: 1.2rem; margin: 32px 0 12px; }
.insights { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; }
.insights .tag { display: inline-block; font-size: 0.75rem; font-weight: 600; color: var(--ink-2);
  border: 1px solid var(--border); border-radius: 999px; padding: 0 8px; }
.insights h3 { font-size: 1rem; margin: 8px 0 4px; }
.insights p { margin: 0 0 8px; }
.insights .action { color: var(--ink-2); }
details { margin-top: 12px; }
summary { cursor: pointer; color: var(--ink-2); }
table { width: 100%; border-collapse: collapse; margin-top: 8px; font-variant-numeric: tabular-nums; font-size: 0.9rem; }
th, td { text-align: right; padding: 6px 8px; border-bottom: 1px solid var(--grid); }
th:first-child, td:first-child { text-align: left; }
.table-wrap { overflow-x: auto; }
footer { margin-top: 32px; color: var(--ink-2); font-size: 0.85rem; }
@media (max-width: 800px) { .grid { grid-template-columns: 1fr; } .filters select { min-width: 140px; } }
"""

SCRIPT_JS = r"""if (typeof Plotly === "undefined") {
  document.querySelectorAll(".plot").forEach(el => el.textContent = "Plotly could not be loaded, so the charts cannot be drawn.");
  throw new Error("Plotly is missing");
}
const DATA = JSON.parse(document.getElementById("dashboard-data").textContent);
const $ = id => document.getElementById(id);
const P = DATA.provinces, M = DATA.months, R = DATA.rows, N = R.p.length;
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const REGIONS = ["all","central","north","northeast","east","south"];
const REGION_LABEL = {all: "All regions", central: "Central", north: "North", northeast: "Northeast", east: "East", south: "South"};
const YEARS = [...new Set(M.map(m => m.y))];
const state = {region: "central", province: "all", visitor: "all", year: DATA.fullYear};

const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const fmt = (v, d = 1) => v == null || !isFinite(v) ? "n/a" : v.toLocaleString("en-US", {maximumFractionDigits: d, minimumFractionDigits: d});
const rev = i => state.visitor === "thai" ? R.tr[i] : state.visitor === "foreign" ? R.fr[i] : (R.tr[i] || 0) + (R.fr[i] || 0);
const vis = i => state.visitor === "thai" ? R.tv[i] : state.visitor === "foreign" ? R.fv[i] : (R.tv[i] || 0) + (R.fv[i] || 0);
const inRegion = i => state.region === "all" || P[R.p[i]].region === state.region;
const inScope = i => inRegion(i) && (state.province === "all" || P[R.p[i]].name === state.province);
const maxMonth = y => Math.max(...M.filter(m => m.y === y).map(m => m.m));
const mean = a => a.length ? a.reduce((s, v) => s + v, 0) / a.length : null;

function populate() {
  $("f-region").innerHTML = REGIONS.map(r => `<option value="${r}">${REGION_LABEL[r]}</option>`).join("");
  $("f-year").innerHTML = YEARS.slice().reverse().map(y => `<option value="${y}">${y}${maxMonth(y) < 12 ? " (Jan to " + MONTHS[maxMonth(y) - 1] + ")" : ""}</option>`).join("");
  $("f-region").value = state.region; $("f-year").value = state.year;
  provinceOptions();
}
function provinceOptions() {
  const list = P.filter(p => state.region === "all" || p.region === state.region).map(p => p.name);
  if (!list.includes(state.province)) state.province = "all";
  $("f-province").innerHTML = `<option value="all">All provinces</option>` + list.map(n => `<option>${n}</option>`).join("");
  $("f-province").value = state.province;
}

function layout(extra = {}) {
  const ink2 = css("--ink-2");
  return Object.assign({
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: {family: "system-ui, -apple-system, Segoe UI, sans-serif", color: ink2, size: 12},
    margin: {l: 56, r: 16, t: 8, b: 40}, hovermode: "closest",
    hoverlabel: {bgcolor: css("--surface"), bordercolor: css("--axis"), font: {color: css("--ink")}},
    xaxis: {gridcolor: css("--grid"), linecolor: css("--axis"), zerolinecolor: css("--axis"), automargin: true},
    yaxis: {gridcolor: css("--grid"), linecolor: css("--axis"), zerolinecolor: css("--axis"), automargin: true},
    legend: {orientation: "h", y: 1.12, x: 0, font: {color: ink2}},
    bargap: 0.25,
  }, extra);
}
const CONFIG = {displaylogo: false, responsive: true, modeBarButtonsToRemove: ["lasso2d", "select2d"]};
const draw = (id, traces, extra) => Plotly.react(id, traces, layout(extra), CONFIG);

// Revenue and visitors of province i for year y, months 1..upTo.
function provinceYear(y, upTo) {
  const out = {};
  for (let i = 0; i < N; i++) {
    const m = M[R.t[i]];
    if (m.y !== y || m.m > upTo || !inRegion(i)) continue;
    const name = P[R.p[i]].name;
    const o = out[name] || (out[name] = {rev: 0, vis: 0, foreign: 0, total: 0, occ: []});
    o.rev += rev(i) || 0; o.vis += vis(i) || 0;
    o.foreign += R.fr[i] || 0; o.total += (R.tr[i] || 0) + (R.fr[i] || 0);
    if (R.occ[i] != null) o.occ.push(R.occ[i]);
  }
  return out;
}

function kpis() {
  const upTo = maxMonth(state.year);
  const cur = provinceYear(state.year, upTo), prev = provinceYear(state.year - 1, upTo);
  const pick = obj => Object.entries(obj).filter(([n]) => state.province === "all" || n === state.province).map(([, v]) => v);
  const c = pick(cur), p = pick(prev);
  const sum = (a, k) => a.reduce((s, v) => s + v[k], 0);
  const revenue = sum(c, "rev"), revenuePrev = sum(p, "rev");
  const growth = revenuePrev ? 100 * (revenue / revenuePrev - 1) : null;
  const occ = mean(c.flatMap(v => v.occ));
  const share = sum(c, "total") ? 100 * sum(c, "foreign") / sum(c, "total") : null;
  const scope = state.province === "all" ? REGION_LABEL[state.region] : state.province;
  const period = upTo < 12 ? `Jan to ${MONTHS[upTo - 1]} ${state.year}` : `${state.year}`;
  const tiles = [
    ["Revenue", `${fmt(revenue / 1000, 1)}<span class="unit">bn baht</span>`, `${scope}, ${period}`],
    ["Revenue growth", growth == null ? "n/a" : `${growth >= 0 ? "▲" : "▼"} ${fmt(Math.abs(growth), 1)}%`, `vs the same months of ${state.year - 1}`, growth == null ? "" : growth >= 0 ? "up" : "down"],
    ["Visitors", `${fmt(sum(c, "vis") / 1e6, 2)}<span class="unit">million</span>`, state.visitor === "all" ? "Thai and foreign" : state.visitor === "thai" ? "Thai visitors" : "Foreign visitors"],
    ["Hotel occupancy", `${fmt(occ, 1)}%`, "average of province months"],
    ["Foreign share of revenue", `${fmt(share, 1)}%`, "foreign revenue / total revenue"],
  ];
  $("kpis").innerHTML = tiles.map(([l, v, n, cls]) =>
    `<div class="card kpi"><div class="label">${l}</div><div class="value ${cls || ""}">${v}</div><div class="note">${n}</div></div>`).join("");
  return {cur, prev, upTo, period};
}

function provinceCharts({cur, prev, upTo, period}) {
  const rows = Object.entries(cur).map(([n, v]) => ({name: n, rev: v.rev, vis: v.vis, occ: mean(v.occ),
    growth: prev[n] && prev[n].rev ? 100 * (v.rev / prev[n].rev - 1) : null})).sort((a, b) => b.rev - a.rev);
  const top = rows.slice(0, 15).reverse();
  const sel = n => state.province === "all" || n === state.province;
  $("c1-sub").textContent = `Q1 · billion baht, ${period}, top ${Math.min(15, rows.length)} of ${rows.length} provinces`;
  draw("c1", [{type: "bar", orientation: "h", y: top.map(r => r.name), x: top.map(r => r.rev / 1000),
    marker: {color: top.map(r => sel(r.name) ? css("--s1") : css("--bar-muted")), line: {color: css("--surface"), width: 2}},
    text: top.map(r => fmt(r.rev / 1000, 1)), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "<b>%{y}</b><br>Revenue %{x:,.2f} bn baht<extra></extra>"}],
    {xaxis: {...layout().xaxis, title: {text: "billion baht"}}, margin: {l: 120, r: 40, t: 8, b: 40}});

  const g = rows.filter(r => r.growth != null).sort((a, b) => b.growth - a.growth).slice(0, 15).reverse();
  $("c2-sub").textContent = `Q1 · % change of ${period} over the same months of ${state.year - 1}, top ${g.length} by growth`;
  draw("c2", [{type: "bar", orientation: "h", y: g.map(r => r.name), x: g.map(r => r.growth),
    marker: {color: g.map(r => !sel(r.name) ? css("--bar-muted") : r.growth >= 0 ? css("--s1") : css("--down")), line: {color: css("--surface"), width: 2}},
    text: g.map(r => (r.growth >= 0 ? "+" : "") + fmt(r.growth, 1) + "%"), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "<b>%{y}</b><br>Growth %{x:+.1f}%<extra></extra>"}],
    {xaxis: {...layout().xaxis, title: {text: "% growth"}, ticksuffix: "%"}, margin: {l: 120, r: 48, t: 8, b: 40}});

  $("table").innerHTML = `<thead><tr><th>Province</th><th>Revenue (m baht)</th><th>Growth (%)</th><th>Visitors</th><th>Occupancy (%)</th></tr></thead><tbody>` +
    rows.map(r => `<tr><td>${r.name}</td><td>${fmt(r.rev, 0)}</td><td>${fmt(r.growth, 1)}</td><td>${fmt(r.vis, 0)}</td><td>${fmt(r.occ, 1)}</td></tr>`).join("") + `</tbody>`;
}

function trendChart() {
  const n = M.length, thai = new Array(n).fill(0), foreign = new Array(n).fill(0);
  for (let i = 0; i < N; i++) if (inScope(i)) { thai[R.t[i]] += R.tr[i] || 0; foreign[R.t[i]] += R.fr[i] || 0; }
  const x = M.map(m => `${m.y}-${String(m.m).padStart(2, "0")}-01`);
  const line = (name, y, color) => ({type: "scatter", mode: "lines", name, x, y, line: {color, width: 2},
    hovertemplate: `${name}: %{y:,.0f} m baht<extra></extra>`});
  const traces = [];
  if (state.visitor !== "foreign") traces.push(line("Thai visitors", thai, css("--s1")));
  if (state.visitor !== "thai") traces.push(line("Foreign visitors", foreign, css("--s2")));
  const covid = M.filter(m => m.covid === "during");
  const first = covid[0], last = covid[covid.length - 1];
  draw("c3", traces, {hovermode: "x unified", showlegend: traces.length > 1,
    xaxis: {...layout().xaxis, type: "date", hoverformat: "%b %Y"}, yaxis: {...layout().yaxis, title: {text: "million baht"}, rangemode: "tozero"},
    shapes: first ? [{type: "rect", xref: "x", yref: "paper", x0: `${first.y}-${String(first.m).padStart(2, "0")}-01`,
      x1: `${last.y}-${String(last.m).padStart(2, "0")}-28`, y0: 0, y1: 1, fillcolor: css("--shade"), line: {width: 0}, layer: "below"}] : []});
}

function heatmap() {
  const cells = {};
  for (let i = 0; i < N; i++) {
    if (!inScope(i) || R.occ[i] == null) continue;
    const m = M[R.t[i]], k = `${m.y}-${m.m}`;
    (cells[k] = cells[k] || []).push(R.occ[i]);
  }
  const z = YEARS.map(y => MONTHS.map((_, j) => { const c = cells[`${y}-${j + 1}`]; return c ? +mean(c).toFixed(1) : null; }));
  const seq = css("--seq").split(",").map(s => s.trim());
  draw("c4", [{type: "heatmap", x: MONTHS, y: YEARS.map(String), z, xgap: 2, ygap: 2, hoverongaps: false,
    colorscale: seq.map((c, k) => [k / (seq.length - 1), c]), colorbar: {title: {text: "%", side: "right"}, thickness: 12, outlinewidth: 0},
    hovertemplate: "%{x} %{y}<br>Occupancy %{z:.1f}%<extra></extra>"}],
    {xaxis: {...layout().xaxis, showgrid: false}, yaxis: {...layout().yaxis, showgrid: false, autorange: "reversed", type: "category"}});
}

function seasonChart() {
  const order = ["winter", "summer", "rainy"], acc = {winter: [], summer: [], rainy: []};
  for (let i = 0; i < N; i++) {
    const m = M[R.t[i]];
    if (inScope(i) && m.covid !== "during" && R.occ[i] != null && acc[m.season]) acc[m.season].push(R.occ[i]);
  }
  const y = order.map(s => mean(acc[s]));
  draw("c5", [{type: "bar", x: ["Winter (Nov to Feb)", "Summer (Mar to May)", "Rainy (Jun to Oct)"], y,
    marker: {color: css("--s1"), line: {color: css("--surface"), width: 2}},
    text: y.map(v => fmt(v, 1) + "%"), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "%{x}<br>Occupancy %{y:.1f}%<br>%{customdata:,} province months<extra></extra>", customdata: order.map(s => acc[s].length)}],
    {yaxis: {...layout().yaxis, title: {text: "occupancy %"}, rangemode: "tozero"}});
}

function holidayChart() {
  const monthly = {};
  for (let i = 0; i < N; i++) {
    const m = M[R.t[i]];
    if (!inScope(i) || m.covid !== "after" || m.y < 2023) continue;
    const k = `${R.p[i]}|${m.y}`;
    (monthly[k] = monthly[k] || []).push({v: vis(i) || 0, lw: Math.min(m.lw, 2)});
  }
  const groups = [[], [], []];
  Object.values(monthly).forEach(list => {
    const avg = mean(list.map(r => r.v));
    if (avg > 0) list.forEach(r => groups[r.lw].push(100 * r.v / avg));
  });
  const y = groups.map(mean);
  draw("c6", [{type: "bar", x: ["No long weekend", "1 long weekend", "2 or more"], y,
    marker: {color: css("--s1"), line: {color: css("--surface"), width: 2}},
    text: y.map(v => fmt(v, 1)), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "%{x}<br>Visitor index %{y:.1f}<br>%{customdata:,} province months<extra></extra>", customdata: groups.map(g => g.length)}],
    {yaxis: {...layout().yaxis, title: {text: "index (100 = average)"}, rangemode: "tozero"},
     shapes: [{type: "line", xref: "paper", x0: 0, x1: 1, y0: 100, y1: 100, line: {color: css("--axis"), width: 1, dash: "dot"}}]});
}

function secondaryChart() {
  const sums = {}, months = {};
  for (let i = 0; i < N; i++) {
    if (!inRegion(i) || P[R.p[i]].bkk) continue;
    const y = M[R.t[i]].y, k = `${R.sec[i]}|${y}`;
    sums[k] = (sums[k] || 0) + (rev(i) || 0);
    months[y] = maxMonth(y);
  }
  const series = sec => {
    const base = sums[`${sec}|${YEARS[0]}`] / months[YEARS[0]];
    return YEARS.map(y => sums[`${sec}|${y}`] != null && base ? +(100 * sums[`${sec}|${y}`] / months[y] / base).toFixed(1) : null);
  };
  const x = YEARS.map(String);
  const line = (name, sec, color) => ({type: "scatter", mode: "lines+markers", name, x, y: series(sec),
    line: {color, width: 2}, marker: {size: 8, color, line: {color: css("--surface"), width: 2}},
    hovertemplate: `${name}: %{y:.1f}<extra></extra>`});
  draw("c7", [line("Secondary provinces", 1, css("--s2")), line("Main provinces", 0, css("--s1"))],
    {hovermode: "x unified", xaxis: {...layout().xaxis, type: "category"}, yaxis: {...layout().yaxis, title: {text: "index (2019 = 100)"}, rangemode: "tozero"},
     shapes: [{type: "rect", xref: "x", yref: "paper", x0: x.indexOf("2024") - 0.4, x1: x.indexOf("2024") + 0.4, y0: 0, y1: 1,
       fillcolor: css("--shade"), line: {width: 0}, layer: "below"}]});
}

function render() {
  const ctx = kpis();
  provinceCharts(ctx); trendChart(); heatmap(); seasonChart(); holidayChart(); secondaryChart();
}

$("f-region").addEventListener("change", e => { state.region = e.target.value; provinceOptions(); render(); });
$("f-province").addEventListener("change", e => { state.province = e.target.value; render(); });
$("f-visitor").addEventListener("change", e => { state.visitor = e.target.value; render(); });
$("f-year").addEventListener("change", e => { state.year = +e.target.value; render(); });
$("theme").addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme
    ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.dataset.theme = dark ? "light" : "dark";
  render();
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
populate();
render();
"""


def plotly_js() -> str:
    """The Plotly.js bundle shipped inside the plotly Python package, so the page works offline."""
    return (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text(encoding="utf-8")


def render_index(payload: dict, cards: list[dict]) -> str:
    insights = "\n".join(
        f'<article class="card"><span class="tag">{c["q"]}</span><h3>{c["title"]}</h3>'
        f'<p>{c["text"]}</p><p class="action"><b>Recommendation:</b> {c["action"]}</p></article>'
        for c in cards)
    data = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")  # cannot close the script tag
    return (INDEX_TEMPLATE.replace("__NAV__", nav_html())
            .replace("__INSIGHTS__", insights).replace("__DATA__", data))


def nav_html() -> str:
    """The shared navigation partial, copied into the page at build time so it still opens from disk."""
    nav = (DOCS_DIR / "partials" / "nav.html").read_text(encoding="utf-8")
    nav = re.sub(r"<!--.*?-->\n?", "", nav, flags=re.S).strip()
    return nav.replace('<a href="../dashboard/index.html">', '<a href="../dashboard/index.html" aria-current="page">')


def ensure_shared_files() -> None:
    """The shared site files exist in a clone; when the notebook runs elsewhere, fetch them once."""
    for name in SHARED_FILES:
        path = DOCS_DIR / name
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            res = requests.get(SHARED_URL + name, timeout=30)
            res.raise_for_status()
            path.write_text(res.text, encoding="utf-8")


def inline_page() -> str:
    """index.html with every stylesheet and script inlined, for a one file preview (the notebook uses it)."""
    read = lambda href: (DASHBOARD_DIR / href).resolve().read_text(encoding="utf-8")
    page = read("index.html")
    page = re.sub(r'<link rel="stylesheet" href="([^"]+)">', lambda m: "<style>" + read(m.group(1)) + "</style>", page)
    return re.sub(r'<script src="([^"]+)"></script>',
                  lambda m: "<script>" + read(m.group(1)).replace("</script", "<\\/script") + "</script>", page)


def run_dashboard() -> dict:
    with sqlite3.connect(DB_PATH) as conn:
        df = load_rows(conn)
    cards = insight_cards(compute_insights(df))
    ensure_shared_files()
    files = {
        DASHBOARD_FILE: render_index(to_payload(df), cards),
        DOCS_DIR / "css" / "dashboard" / "style.css": STYLE_CSS,
        DOCS_DIR / "scripts" / "dashboard" / "script.js": SCRIPT_JS,
        DOCS_DIR / "scripts" / "dashboard" / "plotly.min.js": plotly_js(),
    }
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return {"path": DASHBOARD_FILE, "rows": len(df), "kpis": kpi_table(df),
            "insights": pd.DataFrame(cards)}


def main() -> dict:
    return run_dashboard()


if __name__ == "__main__":
    out = main()
    print(f"Wrote {out['path']} ({out['path'].stat().st_size / 1024:.0f} KB, {out['rows']} province months)")
    print(out["kpis"].to_string(index=False))
    for card in out["insights"].itertuples():
        print(f"\n[{card.q}] {card.title}\n{card.text}\nRecommendation: {card.action}")
