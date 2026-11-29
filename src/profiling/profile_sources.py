"""Step 2: Source profiling.

Builds the Source Inventory (size, types, nulls, duplicates, coverage of every
raw source) and the Data Quality Issue table (problems actually found in the
data, with counts and examples). Results are written to data/profiling/.

Run from the repository root:
    python -m src.profiling.profile_sources
"""
import pandas as pd

from src.config import DATA_DIR, KAGGLE_FILE, OPENMETEO_DIR
from src.profiling import readers

PROFILING_DIR = DATA_DIR / "profiling"
SUBTOTAL_LABELS = {
    "ภาคกลางไม่รวมกรุงเทพฯ", "ภาคกลาง+ตว.ตก", "ภาคตะวันออก", "ภาคตะวันออกเฉียงเหนือ",
    "ภาคเหนือ", "ภาคใต้", "รวมทั้งหมด",
}
# Misspellings found in the MOTS 2024 and 2025 files.
MOTS_TYPOS = {"ประจวบศิรีขันธ์": "ประจวบคีรีขันธ์", "ศรีษะเกษ": "ศรีสะเกษ"}
REVENUE_METRICS = ["revenue_all", "revenue_thai", "revenue_foreign"]


def column_profile(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """One row per column: type, nulls, distinct values, min and max."""
    rows = []
    for col in df.columns:
        s = df[col]
        numeric = pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
        rows.append({
            "source": source,
            "column": col,
            "dtype": str(s.dtype),
            "null_count": int(s.isna().sum()),
            "distinct_count": int(s.nunique(dropna=True)),
            "min": s.min() if numeric else None,
            "max": s.max() if numeric else None,
            "example": s.dropna().iloc[0] if s.notna().any() else None,
        })
    return pd.DataFrame(rows)


def mots_with_dates(mots: pd.DataFrame) -> pd.DataFrame:
    out = mots.copy()
    out["year_ce"] = out["year_be"] - 543
    out["date"] = pd.to_datetime(dict(year=out["year_ce"], month=out["month"], day=1))
    return out


def build_inventory(kaggle: pd.DataFrame, mots: pd.DataFrame, holidays: pd.DataFrame) -> pd.DataFrame:
    weather_files = sorted(OPENMETEO_DIR.glob("*.json")) if OPENMETEO_DIR.exists() else []
    mots_current = mots[mots["is_current_year"]]
    key = ["date", "province_eng", "variable"]
    return pd.DataFrame([
        {
            "source": "Kaggle domestic tourism v2",
            "path": str(KAGGLE_FILE.relative_to(DATA_DIR.parent)),
            "format": "CSV",
            "rows": len(kaggle),
            "columns": kaggle.shape[1],
            "grain": "province x month x variable (long)",
            "coverage": f"{kaggle['date'].min()} to {kaggle['date'].max()}",
            "provinces": kaggle["province_eng"].str.strip().nunique(),
            "null_cells": int(kaggle.isna().sum().sum()),
            "duplicate_keys": int(kaggle.duplicated(key).sum()),
        },
        {
            "source": "MOTS monthly by province",
            "path": "data/raw/mots/{2024,2025,2026}_monthly_province.xlsx",
            "format": "Excel (3 files, 34 monthly sheets)",
            "rows": len(mots),
            "columns": mots.shape[1],
            "grain": "sheet x row label x variable x year column (unpivoted wide sheets)",
            "coverage": f"{mots['date'].min():%Y-%m-%d} to {mots['date'].max():%Y-%m-%d}",
            "provinces": mots_current.loc[~mots_current["row_label"].isin(SUBTOTAL_LABELS), "row_label"]
            .str.strip().replace(MOTS_TYPOS).nunique(),
            "null_cells": int(mots["value"].isna().sum()),
            "duplicate_keys": int(mots.duplicated(["source_file", "sheet", "row_label", "variable", "year_be"]).sum()),
        },
        {
            "source": "Thai public holidays",
            "path": "data/raw/holidays/2019_2026_thai_public_holidays.json",
            "format": "JSON",
            "rows": len(holidays),
            "columns": holidays.shape[1],
            "grain": "holiday x date",
            "coverage": f"{holidays['date'].min()} to {holidays['date'].max()}",
            "provinces": None,
            "null_cells": int(holidays.isna().sum().sum()),
            "duplicate_keys": int(holidays.duplicated("date").sum()),
        },
        {
            "source": "Open Meteo daily weather",
            "path": "data/raw/openmeteo/",
            "format": "JSON",
            "rows": None,
            "columns": None,
            "grain": "province x day",
            "coverage": "not downloaded yet" if not weather_files else ", ".join(f.name for f in weather_files),
            "provinces": None,
            "null_cells": None,
            "duplicate_keys": None,
        },
    ])


def overlap_differences(a: pd.DataFrame, b: pd.DataFrame, label: str) -> dict:
    """Compare two sources on the same province, month and variable."""
    merged = a.merge(b, on=["province", "date", "variable"], suffixes=("_a", "_b"))
    diff = merged[(merged["value_a"] - merged["value_b"]).abs() > 0.01]
    example = diff.iloc[0] if len(diff) else None
    return {
        "overlap": label,
        "compared_values": len(merged),
        "different_values": len(diff),
        "example": None if example is None else
        f"{example['province']} {example['date']:%Y-%m} {example['variable']}: {example['value_a']} vs {example['value_b']}",
    }


def build_dq_issues(kaggle_v1: pd.DataFrame, kaggle: pd.DataFrame, mots: pd.DataFrame,
                    holidays: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    issues = []

    def add(source, dimension, issue, count, example, handling_idea):
        issues.append({"source": source, "dq_dimension": dimension, "issue": issue,
                       "affected_rows": int(count), "example": example, "handling_idea": handling_idea})

    # Kaggle
    trailing = kaggle["province_eng"] != kaggle["province_eng"].str.strip()
    add("Kaggle", "Consistency", "English province names have leading or trailing spaces",
        trailing.sum(), repr(kaggle.loc[trailing, "province_eng"].iloc[0]), "Trim whitespace")
    neg = kaggle["value"] < 0
    add("Kaggle", "Validity", "Negative values in count or revenue variables",
        neg.sum(), "; ".join(f"{r.province_eng.strip()} {r.date} {r.variable}={r.value}" for r in kaggle[neg].itertuples()),
        "Quarantine; cannot be negative")
    zero = kaggle["value"] == 0
    add("Kaggle", "Accuracy", "Zero values (mostly COVID 19 lockdown months)",
        zero.sum(), kaggle.loc[zero, "date"].value_counts().index[0] + " has the most zeros",
        "Keep as real zero but flag the COVID period")
    add("Kaggle", "Consistency", "Version 1 labels revenue as net_profit and stores it in million baht",
        kaggle_v1["variable"].str.startswith("net_profit").sum(), "net_profit_all 81926.49 = revenue_all 81926490000 in v2",
        "Use v2 only")
    over = (kaggle["variable"] == "ratio_tourist_stay") & ~kaggle["value"].between(0, 100)
    add("Kaggle", "Validity", "Occupancy rate outside 0 to 100", over.sum(), "", "Quarantine")

    # Thai plus foreign should equal total, in both sources
    def total_mismatch(df, keys, source, unit_note):
        wide = df.pivot_table(index=keys, columns="variable", values="value", aggfunc="first")
        for metric_all, parts, tol in (("no_tourist_all", ["no_tourist_thai", "no_tourist_foreign"], 1),
                                       ("revenue_all", ["revenue_thai", "revenue_foreign"], 0.05 if unit_note else 50_000)):
            gap = (wide[metric_all] - wide[parts].sum(axis=1)).abs()
            bad = gap[gap > tol]
            add(source, "Consistency", f"{metric_all} differs from Thai plus foreign",
                len(bad), "" if bad.empty else f"{bad.index[0]} gap {bad.iloc[0]:,.2f}",
                "Recalculate total from parts or keep source total and log")

    k = kaggle.assign(province=kaggle["province_eng"].str.strip())
    total_mismatch(k, ["province", "date"], "Kaggle", False)

    # MOTS
    sub = mots["row_label"].isin(SUBTOTAL_LABELS)
    add("MOTS", "Validity", "Regional subtotal and grand total rows mixed with provinces",
        sub.sum(), ", ".join(sorted(mots.loc[sub, "row_label"].unique())), "Exclude; recompute totals in the warehouse")
    names = set(kaggle["province_thai"].str.strip())
    typo = ~sub & ~mots["row_label"].str.strip().isin(names)
    add("MOTS", "Consistency", "Province names misspelled compared with Kaggle",
        typo.sum(), ", ".join(sorted(mots.loc[typo, "row_label"].unique())), "Map to the standard province name")
    region = mots.loc[mots["row_label"] == "ภาคกลาง+ตว.ตก", "source_file"].unique()
    add("MOTS", "Consistency", "Regional subtotal label changes between files",
        (mots["row_label"] == "ภาคกลาง+ตว.ตก").sum(),
        f"ภาคกลางไม่รวมกรุงเทพฯ in 2024 and 2025, ภาคกลาง+ตว.ตก in {', '.join(region)}",
        "Use our own region dimension instead of source subtotals")
    add("MOTS", "Consistency", "Revenue in million baht while Kaggle v2 uses baht",
        mots["variable"].isin(REVENUE_METRICS).sum(), "Bangkok Jan 2024 revenue_all 76337.8 (million baht)",
        "Convert to baht")
    add("MOTS", "Consistency", "Buddhist Era years and Thai month names in sheet names",
        mots["sheet"].nunique(), mots["sheet"].iloc[0], "Convert to Gregorian dates")
    prelim = mots["status"] == "P"
    add("MOTS", "Timeliness", "Preliminary (P) figures that may still be revised",
        prelim.sum(), ", ".join(sorted(mots.loc[prelim, "sheet"].unique())[:3]) + ", ...",
        "Load with a status flag")
    m = mots[~sub].assign(province=mots["row_label"].str.strip())
    total_mismatch(m[m["is_current_year"]], ["province", "date"], "MOTS", True)
    over = (m["variable"] == "ratio_tourist_stay") & ~m["value"].between(0, 100)
    add("MOTS", "Validity", "Occupancy rate outside 0 to 100", over.sum(), "", "Quarantine")

    # Overlaps between and within sources
    name_map = kaggle.assign(province=kaggle["province_eng"].str.strip()).drop_duplicates("province_thai")
    th_to_en = dict(zip(name_map["province_thai"].str.strip(), name_map["province"]))
    th_to_en.update({typo: th_to_en[correct] for typo, correct in MOTS_TYPOS.items()})
    m["province"] = m["province"].map(th_to_en)
    m["value"] = m["value"].where(~m["variable"].isin(REVENUE_METRICS), m["value"] * 1_000_000)
    kag = k.assign(date=pd.to_datetime(k["date"]))[["province", "date", "variable", "value"]]
    cur = m[m["is_current_year"]][["province", "date", "variable", "value"]]
    prev = m[~m["is_current_year"]][["province", "date", "variable", "value"]]
    overlaps = pd.DataFrame([
        overlap_differences(kag, prev, "Kaggle vs MOTS previous year column (Jan to Feb 2023)"),
        overlap_differences(cur, prev, "MOTS current year vs the next file's previous year column (revisions)"),
    ])
    for o in overlaps.itertuples():
        add("Kaggle and MOTS", "Consistency", f"Conflicting values: {o.overlap}",
            o.different_values, o.example or "", "Choose a source of truth per period and log the differences")

    # Holidays
    # National Children's Day is an observance, not a day off.
    observance = holidays["name"].str.contains("Children", case=False)
    add("Holidays", "Accuracy", "Observances that are not days off",
        observance.sum(), ", ".join(holidays.loc[observance, "name"].unique()[:3]), "Flag is_day_off = false")
    lieu = holidays["name"].str.contains("in lieu", case=False)
    add("Holidays", "Uniqueness", "Substitution days listed as separate holidays",
        lieu.sum(), holidays.loc[lieu, "name"].iloc[0], "Keep, mark as substitution")
    add("Holidays", "Uniqueness", "Dates with more than one holiday name",
        holidays.duplicated("date").sum(), "", "Combine names per date")

    # Weather
    add("Open Meteo", "Completeness", "Daily weather not downloaded yet", 0, "data/raw/openmeteo/ is missing",
        "Owner runs python -m src.extract.fetch_weather")
    return pd.DataFrame(issues), overlaps


def main() -> dict[str, pd.DataFrame]:
    kaggle = readers.read_kaggle("v2")
    kaggle_v1 = readers.read_kaggle("v1")
    mots = mots_with_dates(readers.read_all_mots_monthly())
    holidays = readers.read_holidays()

    inventory = build_inventory(kaggle, mots, holidays)
    columns = pd.concat([
        column_profile(kaggle, "Kaggle v2"),
        column_profile(mots.drop(columns="date"), "MOTS monthly"),
        column_profile(holidays, "Holidays"),
    ], ignore_index=True)
    issues, overlaps = build_dq_issues(kaggle_v1, kaggle, mots, holidays)

    PROFILING_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {"source_inventory": inventory, "column_profile": columns, "dq_issues": issues, "source_overlaps": overlaps}
    for name, df in outputs.items():
        df.to_csv(PROFILING_DIR / f"{name}.csv", index=False, encoding="utf-8-sig")
    return outputs


if __name__ == "__main__":
    out = main()
    pd.set_option("display.width", 200, "display.max_colwidth", 70)
    for name, df in out.items():
        print(f"\n== {name} ({len(df)} rows)")
        print(df.to_string(index=False))
