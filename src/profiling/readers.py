"""Read every raw source into a long, untouched pandas DataFrame for profiling.

No cleaning happens here: values, spellings and units are kept exactly as they
appear in the raw files so that profiling can report the real problems.
"""
import json
import re
from pathlib import Path

import openpyxl
import pandas as pd

from src.config import HOLIDAYS_DIR, KAGGLE_DIR, MOTS_DIR

THAI_MONTHS = {
    "ม.ค.": 1, "ก.พ.": 2, "มี.ค.": 3, "เม.ย.": 4, "พ.ค.": 5, "มิ.ย.": 6,
    "ก.ค.": 7, "ส.ค.": 8, "ก.ย.": 9, "ต.ค.": 10, "พ.ย.": 11, "ธ.ค.": 12,
}

# Column order of the eight measures in every MOTS monthly sheet, mapped to
# the variable names used by the Kaggle v2 file.
MOTS_METRICS = [
    "ratio_tourist_stay",   # occupancy rate (%)
    "no_tourist_stay",      # guests at accommodation (persons)
    "no_tourist_all",       # all visitors (persons)
    "no_tourist_thai",      # Thai visitors (persons)
    "no_tourist_foreign",   # foreign visitors (persons)
    "revenue_all",          # revenue (million baht)
    "revenue_thai",         # revenue from Thai visitors (million baht)
    "revenue_foreign",      # revenue from foreign visitors (million baht)
]
MOTS_FIRST_VALUE_COL = 2  # column C
MOTS_HEADER_ROWS = 4

SHEET_PATTERN = re.compile(r"^(?P<month>[^\d]+?)\s*(?P<year>25\d\d)\s*\(?(?P<status>[RrPp])?\)?$")


def read_kaggle(version: str = "v2") -> pd.DataFrame:
    return pd.read_csv(KAGGLE_DIR / f"2019_2023_domestic_tourism_{version}.csv")


def parse_sheet_name(name: str) -> tuple[int, int, str] | None:
    """Return (month, Buddhist Era year, status) for a monthly sheet, else None."""
    m = SHEET_PATTERN.match(name.strip())
    if not m or m["month"].strip() not in THAI_MONTHS:
        return None
    return THAI_MONTHS[m["month"].strip()], int(m["year"]), (m["status"] or "").upper()


def read_mots_monthly(path: Path) -> pd.DataFrame:
    """Unpivot one MOTS monthly workbook into one row per sheet, row label,
    metric and year column (current year and the previous year comparison)."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    records = []
    for ws in wb.worksheets:
        parsed = parse_sheet_name(ws.title)
        if parsed is None:  # cumulative or approval sheets
            continue
        month, year_be, status = parsed
        for row_no, row in enumerate(ws.iter_rows(min_row=MOTS_HEADER_ROWS + 1, values_only=True),
                                     start=MOTS_HEADER_ROWS + 1):
            label = row[1] if len(row) > 1 else None
            if not isinstance(label, str) or not isinstance(row[MOTS_FIRST_VALUE_COL], (int, float)):
                continue  # blank lines and footnotes
            for k, metric in enumerate(MOTS_METRICS):
                col = MOTS_FIRST_VALUE_COL + 3 * k
                for offset, year in ((0, year_be), (1, year_be - 1)):
                    records.append({
                        "source_file": path.name,
                        "sheet": ws.title,
                        "excel_row": row_no,
                        "row_label": label,
                        "year_be": year,
                        "month": month,
                        "is_current_year": offset == 0,
                        "status": status if offset == 0 else "R",
                        "variable": metric,
                        "value": row[col + offset] if col + offset < len(row) else None,
                    })
    return pd.DataFrame.from_records(records)


def read_all_mots_monthly() -> pd.DataFrame:
    files = sorted(MOTS_DIR.glob("*_monthly_province.xlsx"))
    return pd.concat([read_mots_monthly(f) for f in files], ignore_index=True)


def read_holidays() -> pd.DataFrame:
    path = next(HOLIDAYS_DIR.glob("*_thai_public_holidays.json"))
    return pd.DataFrame(json.loads(path.read_text(encoding="utf-8"))["records"])
