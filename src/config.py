"""Shared paths and constants for the CS443 tourism data warehouse."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
KAGGLE_DIR = RAW_DIR / "kaggle"
MOTS_DIR = RAW_DIR / "mots"
OPENMETEO_DIR = RAW_DIR / "openmeteo"
HOLIDAYS_DIR = RAW_DIR / "holidays"
POLICY_DIR = RAW_DIR / "policy"
WAREHOUSE_DIR = DATA_DIR / "warehouse"
DB_PATH = WAREHOUSE_DIR / "tourism_dw.db"
CSV_DIR = WAREHOUSE_DIR / "csv"
DOCS_DIR = ROOT / "docs"
DASHBOARD_DIR = DOCS_DIR / "dashboard"

KAGGLE_FILE = KAGGLE_DIR / "2019_2023_domestic_tourism_v2.csv"

# Analysis window: first Kaggle month to last MOTS month available.
START_DATE = "2019-01-01"
END_DATE = "2026-10-31"
START_YEAR, END_YEAR = 2019, 2026

# Source of truth per period (decided after profiling): Kaggle until Dec 2022,
# MOTS revised figures from Jan 2023.
MOTS_FROM = "2023-01-01"

# COVID 19 period: from the emergency decree (Mar 2020) until it ended (30 Sep 2022).
COVID_START, COVID_END = "2020-03-01", "2022-09-30"
