"""Step 6: dim_province as a Slowly Changing Dimension Type 2.

Tracked attributes:
    Type 2 (new version on change): is_secondary_city, promotion_status
    Type 1 (overwritten in place):  province_thai, region_eng, region_thai, is_bangkok

The policy file (stg_policy) lists the 55 secondary tourism provinces (from
2018) and the 2024 secondary city tax incentive (1 May to 30 Nov 2024). The
dimension is built by replaying a snapshot of every province on each date a
policy starts or ends, and merging each snapshot with apply_scd2(): a changed
row is closed (effective_to = day before, is_current = 0) and a new version is
inserted with a new surrogate key. Facts join the version valid in their month.
"""
import sqlite3

import pandas as pd

from src.config import DB_PATH

SCD2_COLUMNS = ["is_secondary_city", "promotion_status"]
TYPE1_COLUMNS = ["province_thai", "region_eng", "region_thai", "is_bangkok"]
OPEN_END = "9999-12-31"  # stored in the dimension as text
# 9999-12-31 does not fit a pandas nanosecond Timestamp (pandas 2.x, as on Colab), so
# open ended policies use the largest Timestamp day while dates are compared in memory.
OPEN_END_TS = pd.Timestamp.max.normalize()
DIM_PROVINCE_COLS = ["province_key", "province_eng", *TYPE1_COLUMNS[:3], "is_bangkok", *SCD2_COLUMNS,
                     "effective_from", "effective_to", "is_current", "version"]
UNKNOWN_PROVINCE = {"province_key": 0, "province_eng": "Unknown", "province_thai": "ไม่ทราบ", "region_eng": "unknown",
                    "region_thai": "ไม่ทราบ", "is_bangkok": 0, "is_secondary_city": 0, "promotion_status": "unknown",
                    "effective_from": "1900-01-01", "effective_to": OPEN_END, "is_current": 1, "version": 0}


def clean_policy(stg: pd.DataFrame) -> pd.DataFrame:
    p = stg.copy()
    p["province_thai"] = p["province_thai_raw"].str.strip()
    p["effective_from"] = pd.to_datetime(p["effective_from_raw"], format="%Y-%m-%d")
    open_end = p["effective_to_raw"].fillna("").str.strip().isin(["", OPEN_END])
    p["effective_to"] = pd.to_datetime(p["effective_to_raw"].where(~open_end), format="%Y-%m-%d").fillna(OPEN_END_TS)
    return p[["policy_id", "province_thai", "promotion_status", "effective_from", "effective_to"]]


def policy_snapshot(provinces: pd.DataFrame, policy: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    """Every province with the attributes valid on as_of. A later policy wins over an earlier one."""
    active = policy[(policy["effective_from"] <= as_of) & (policy["effective_to"] >= as_of)]
    active = active.sort_values("effective_from").drop_duplicates("province_thai", keep="last")
    snap = provinces.merge(active[["province_thai", "promotion_status"]], on="province_thai", how="left")
    listed = policy[(policy["policy_id"] == "SECONDARY_CITY_LIST") & (policy["effective_from"] <= as_of)
                    & (policy["effective_to"] >= as_of)]["province_thai"]
    snap["is_secondary_city"] = snap["province_thai"].isin(listed).astype(int)
    snap["promotion_status"] = snap["promotion_status"].fillna("main province")
    snap["is_bangkok"] = (snap["province_eng"] == "Bangkok").astype(int)
    return snap[["province_eng", *TYPE1_COLUMNS, *SCD2_COLUMNS]]


def apply_scd2(dim: pd.DataFrame, snapshot: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    """Merge one snapshot into the dimension as of a date (the SCD Type 2 algorithm)."""
    as_of_text = as_of.strftime("%Y-%m-%d")
    day_before = (as_of - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    dim = dim.copy()
    current = dim[dim["is_current"] == 1].set_index("province_eng")
    snap = snapshot.set_index("province_eng")

    # Type 1: overwrite in every version of the province
    for col in TYPE1_COLUMNS:
        new_values = dim["province_eng"].map(snap[col])
        dim[col] = new_values.where(new_values.notna(), dim[col])

    # Type 2: new rows for new provinces and changed provinces
    new = snap.index.difference(current.index)
    common = snap.index.intersection(current.index)
    changed = [p for p in common if any(snap.at[p, c] != current.at[p, c] for c in SCD2_COLUMNS)]
    close = dim["province_eng"].isin(changed) & (dim["is_current"] == 1)
    dim.loc[close, "effective_to"] = day_before
    dim.loc[close, "is_current"] = 0

    inserts = snap.loc[list(new) + changed].reset_index()
    if len(inserts):
        next_key = int(dim["province_key"].max()) + 1 if len(dim) else 1
        versions = dim.groupby("province_eng")["version"].max()
        inserts["version"] = inserts["province_eng"].map(versions).astype(float).fillna(0).astype(int) + 1
        inserts["province_key"] = range(next_key, next_key + len(inserts))
        inserts["effective_from"] = as_of_text
        inserts["effective_to"] = OPEN_END
        inserts["is_current"] = 1
        dim = pd.concat([dim, inserts[DIM_PROVINCE_COLS]], ignore_index=True)
    return dim


def change_dates(policy: pd.DataFrame) -> list[pd.Timestamp]:
    """Dates where some attribute may change: each policy start and the day after each policy end."""
    ends = policy.loc[policy["effective_to"] < OPEN_END_TS, "effective_to"] + pd.Timedelta(days=1)
    return sorted(set(policy["effective_from"]) | set(ends))


def build_dim_province(provinces: pd.DataFrame, policy: pd.DataFrame) -> pd.DataFrame:
    dim = pd.DataFrame(columns=DIM_PROVINCE_COLS)
    for as_of in change_dates(policy):
        dim = apply_scd2(dim, policy_snapshot(provinces, policy, as_of), as_of)
    dim = pd.concat([pd.DataFrame([UNKNOWN_PROVINCE]), dim], ignore_index=True)  # Unknown member, key 0
    dim = dim.astype({"province_key": int, "is_bangkok": int, "is_secondary_city": int, "is_current": int, "version": int})
    return dim.sort_values("province_key").reset_index(drop=True)


def run_scd_province() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        provinces = pd.read_sql_query("SELECT * FROM clean_province", conn)
        policy = clean_policy(pd.read_sql_query("SELECT * FROM stg_policy", conn))
        dim = build_dim_province(provinces, policy)
        conn.execute("DELETE FROM dim_province")
        dim.to_sql("dim_province", conn, if_exists="append", index=False)  # keep the DDL from step 5
    return dim


def main() -> pd.DataFrame:
    return run_scd_province()


if __name__ == "__main__":
    out = main()
    print(f"dim_province: {len(out)} rows including Unknown, {out['is_current'].sum()} current")
    print(out.groupby(["effective_from", "effective_to", "promotion_status"]).size().to_string())
    print(out[out["province_eng"] == "Lopburi"].to_string(index=False))
