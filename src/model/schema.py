"""Step 5: Dimensional design.

Kimball's four steps for the Thai tourism warehouse:
    1. Business processes: tourism visits and revenue, hotel occupancy, weather
    2. Grain: fact_tourism = one province, one month, one visitor type (Thai or foreign)
              fact_occupancy = one province, one month
              fact_weather = one province, one month
    3. Dimensions: dim_date (month), dim_province (SCD Type 2), dim_visitor_type,
       dim_data_source, dim_rainfall_band, dim_data_quality (junk dimension)
    4. Facts: visitors, revenue_baht, guests_stay, occupancy_rate, rain_mm, ...

SCHEMA_SQL creates every dimension and fact table with primary and foreign
keys. DATA_DICTIONARY describes every column; it is saved to the warehouse as
meta_data_dictionary.
"""

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_tourism;
DROP TABLE IF EXISTS fact_occupancy;
DROP TABLE IF EXISTS fact_weather;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_province;
DROP TABLE IF EXISTS dim_visitor_type;
DROP TABLE IF EXISTS dim_data_source;
DROP TABLE IF EXISTS dim_rainfall_band;
DROP TABLE IF EXISTS dim_data_quality;

CREATE TABLE dim_date (
    date_key          INTEGER PRIMARY KEY,   -- yyyymmdd of the first day of the month
    month_start_date  TEXT    NOT NULL UNIQUE,
    year              INTEGER NOT NULL,
    year_be           INTEGER NOT NULL,
    quarter           INTEGER NOT NULL,
    month_no          INTEGER NOT NULL,
    month_name_en     TEXT    NOT NULL,
    month_name_th     TEXT    NOT NULL,
    year_month        TEXT    NOT NULL,
    tmd_season        TEXT    NOT NULL,
    covid_phase       TEXT    NOT NULL,
    is_covid_period   INTEGER NOT NULL,
    holiday_count     INTEGER NOT NULL,
    holiday_weekdays  INTEGER NOT NULL,
    days_off          INTEGER NOT NULL,
    long_weekend_count INTEGER NOT NULL,
    holiday_names     TEXT
);

CREATE TABLE dim_province (
    province_key      INTEGER PRIMARY KEY,   -- surrogate key, one per version
    province_eng      TEXT    NOT NULL,      -- business key
    province_thai     TEXT    NOT NULL,
    region_eng        TEXT    NOT NULL,
    region_thai       TEXT    NOT NULL,
    is_bangkok        INTEGER NOT NULL,
    is_secondary_city INTEGER NOT NULL,      -- SCD Type 2
    promotion_status  TEXT    NOT NULL,      -- SCD Type 2
    effective_from    TEXT    NOT NULL,
    effective_to      TEXT    NOT NULL,
    is_current        INTEGER NOT NULL,
    version           INTEGER NOT NULL,
    UNIQUE (province_eng, effective_from)
);

CREATE TABLE dim_visitor_type (
    visitor_type_key  INTEGER PRIMARY KEY,
    visitor_type_code TEXT    NOT NULL UNIQUE,
    visitor_type_en   TEXT    NOT NULL,
    visitor_type_th   TEXT    NOT NULL
);

CREATE TABLE dim_data_source (
    source_key        INTEGER PRIMARY KEY,
    source_system     TEXT    NOT NULL,
    source_file       TEXT    NOT NULL,
    data_status       TEXT    NOT NULL,
    status_label      TEXT    NOT NULL,
    UNIQUE (source_system, source_file, data_status)
);

CREATE TABLE dim_rainfall_band (
    rainfall_band_key INTEGER PRIMARY KEY,
    band_name         TEXT    NOT NULL UNIQUE,
    min_rain_mm       REAL,
    max_rain_mm       REAL,
    band_order        INTEGER NOT NULL
);

CREATE TABLE dim_data_quality (
    dq_key            INTEGER PRIMARY KEY,
    is_zero           INTEGER NOT NULL,
    is_preliminary    INTEGER NOT NULL,
    is_total_mismatch INTEGER NOT NULL,
    dq_label          TEXT    NOT NULL,
    UNIQUE (is_zero, is_preliminary, is_total_mismatch)
);

CREATE TABLE fact_tourism (
    date_key          INTEGER NOT NULL REFERENCES dim_date (date_key),
    province_key      INTEGER NOT NULL REFERENCES dim_province (province_key),
    visitor_type_key  INTEGER NOT NULL REFERENCES dim_visitor_type (visitor_type_key),
    source_key        INTEGER NOT NULL REFERENCES dim_data_source (source_key),
    rainfall_band_key INTEGER NOT NULL REFERENCES dim_rainfall_band (rainfall_band_key),
    dq_key            INTEGER NOT NULL REFERENCES dim_data_quality (dq_key),
    visitors          REAL,
    revenue_baht      REAL,
    PRIMARY KEY (date_key, province_key, visitor_type_key)
);

CREATE TABLE fact_occupancy (
    date_key          INTEGER NOT NULL REFERENCES dim_date (date_key),
    province_key      INTEGER NOT NULL REFERENCES dim_province (province_key),
    source_key        INTEGER NOT NULL REFERENCES dim_data_source (source_key),
    rainfall_band_key INTEGER NOT NULL REFERENCES dim_rainfall_band (rainfall_band_key),
    dq_key            INTEGER NOT NULL REFERENCES dim_data_quality (dq_key),
    occupancy_rate    REAL,
    guests_stay       REAL,
    visitors_all      REAL,
    PRIMARY KEY (date_key, province_key)
);

CREATE TABLE fact_weather (
    date_key          INTEGER NOT NULL REFERENCES dim_date (date_key),
    province_key      INTEGER NOT NULL REFERENCES dim_province (province_key),
    rainfall_band_key INTEGER NOT NULL REFERENCES dim_rainfall_band (rainfall_band_key),
    rain_mm           REAL,
    rainy_days        INTEGER,
    temperature_mean  REAL,
    temperature_max   REAL,
    PRIMARY KEY (date_key, province_key)
);
"""

# (table, column, data type, key, description, source or rule)
DATA_DICTIONARY = [
    ("dim_date", "date_key", "INTEGER", "PK", "First day of the month as yyyymmdd; 0 = Unknown", "generated"),
    ("dim_date", "month_start_date", "TEXT", "", "First day of the month (yyyy-mm-dd)", "generated"),
    ("dim_date", "year", "INTEGER", "", "Gregorian year", "generated"),
    ("dim_date", "year_be", "INTEGER", "", "Buddhist Era year (year + 543)", "generated"),
    ("dim_date", "quarter", "INTEGER", "", "Calendar quarter 1 to 4", "generated"),
    ("dim_date", "month_no", "INTEGER", "", "Month number 1 to 12", "generated"),
    ("dim_date", "month_name_en", "TEXT", "", "Month name in English", "generated"),
    ("dim_date", "month_name_th", "TEXT", "", "Abbreviated Thai month name as in the MOTS sheets", "generated"),
    ("dim_date", "year_month", "TEXT", "", "yyyy-mm label for charts", "generated"),
    ("dim_date", "tmd_season", "TEXT", "", "Thai Meteorological Department season: summer (Mar to May), rainy (Jun to Oct), winter (Nov to Feb)", "generated"),
    ("dim_date", "covid_phase", "TEXT", "", "before (to Feb 2020), during (Mar 2020 to Sep 2022) or after COVID 19", "COVID_START, COVID_END"),
    ("dim_date", "is_covid_period", "INTEGER", "", "1 during the COVID 19 period", "COVID_START, COVID_END"),
    ("dim_date", "holiday_count", "INTEGER", "", "Public holidays and observances in the month", "clean_holiday"),
    ("dim_date", "holiday_weekdays", "INTEGER", "", "Days off for a holiday that fall on Monday to Friday", "clean_holiday"),
    ("dim_date", "days_off", "INTEGER", "", "Weekend days plus weekday holidays in the month", "clean_holiday"),
    ("dim_date", "long_weekend_count", "INTEGER", "", "Breaks of 3 or more consecutive days off that start in the month", "clean_holiday"),
    ("dim_date", "holiday_names", "TEXT", "", "Holiday names in the month, separated by semicolons", "clean_holiday"),
    ("dim_province", "province_key", "INTEGER", "PK", "Surrogate key, one per province version; 0 = Unknown", "generated"),
    ("dim_province", "province_eng", "TEXT", "BK", "English province name (business key)", "clean_province"),
    ("dim_province", "province_thai", "TEXT", "", "Thai province name", "clean_province"),
    ("dim_province", "region_eng", "TEXT", "", "Region from the MOTS grouping: central, east, north, northeast, south", "clean_province (DQ05)"),
    ("dim_province", "region_thai", "TEXT", "", "Region in Thai", "clean_province"),
    ("dim_province", "is_bangkok", "INTEGER", "", "1 for Bangkok", "generated"),
    ("dim_province", "is_secondary_city", "INTEGER", "", "1 if the province is on the government list of 55 secondary tourism provinces (SCD Type 2)", "secondary city policy file"),
    ("dim_province", "promotion_status", "TEXT", "", "Promotion in force: main province, secondary city, secondary city with tax incentive (SCD Type 2)", "secondary city policy file"),
    ("dim_province", "effective_from", "TEXT", "", "First day this version is valid", "SCD Type 2"),
    ("dim_province", "effective_to", "TEXT", "", "Last day this version is valid (9999-12-31 for the current version)", "SCD Type 2"),
    ("dim_province", "is_current", "INTEGER", "", "1 for the current version", "SCD Type 2"),
    ("dim_province", "version", "INTEGER", "", "Version number per province, from 1", "SCD Type 2"),
    ("dim_visitor_type", "visitor_type_key", "INTEGER", "PK", "Surrogate key; 0 = Unknown", "generated"),
    ("dim_visitor_type", "visitor_type_code", "TEXT", "BK", "THAI or FOREIGN", "variable suffix _thai or _foreign"),
    ("dim_visitor_type", "visitor_type_en", "TEXT", "", "Thai visitors or Foreign visitors", "generated"),
    ("dim_visitor_type", "visitor_type_th", "TEXT", "", "Name in Thai", "generated"),
    ("dim_data_source", "source_key", "INTEGER", "PK", "Surrogate key; 0 = Unknown", "generated"),
    ("dim_data_source", "source_system", "TEXT", "", "KAGGLE_CSV or MOTS_XLSX", "clean_tourism"),
    ("dim_data_source", "source_file", "TEXT", "", "Raw file name", "clean_tourism"),
    ("dim_data_source", "data_status", "TEXT", "", "R revised, P preliminary, F final (Kaggle)", "clean_tourism"),
    ("dim_data_source", "status_label", "TEXT", "", "Readable status", "generated"),
    ("dim_rainfall_band", "rainfall_band_key", "INTEGER", "PK", "Surrogate key; 0 = Unknown when weather is missing", "generated"),
    ("dim_rainfall_band", "band_name", "TEXT", "", "Unknown, Dry, Moderate, Wet, Very wet", "design choice"),
    ("dim_rainfall_band", "min_rain_mm", "REAL", "", "Lower bound of monthly rain (mm, inclusive)", "design choice"),
    ("dim_rainfall_band", "max_rain_mm", "REAL", "", "Upper bound of monthly rain (mm, exclusive)", "design choice"),
    ("dim_rainfall_band", "band_order", "INTEGER", "", "Sort order", "design choice"),
    ("dim_data_quality", "dq_key", "INTEGER", "PK", "Surrogate key of the flag combination; 0 = Unknown (flags -1)", "generated"),
    ("dim_data_quality", "is_zero", "INTEGER", "", "1 if a measure is zero (DQ11)", "clean_tourism"),
    ("dim_data_quality", "is_preliminary", "INTEGER", "", "1 if MOTS marks the month preliminary (P)", "clean_tourism"),
    ("dim_data_quality", "is_total_mismatch", "INTEGER", "", "1 if the source total differs from Thai plus foreign (DQ12)", "clean_tourism"),
    ("dim_data_quality", "dq_label", "TEXT", "", "Readable flag combination", "generated"),
    ("fact_tourism", "date_key", "INTEGER", "PK, FK", "Month", "dim_date"),
    ("fact_tourism", "province_key", "INTEGER", "PK, FK", "Province version valid in that month", "dim_province"),
    ("fact_tourism", "visitor_type_key", "INTEGER", "PK, FK", "Thai or foreign", "dim_visitor_type"),
    ("fact_tourism", "source_key", "INTEGER", "FK", "Source file and status", "dim_data_source"),
    ("fact_tourism", "rainfall_band_key", "INTEGER", "FK", "Monthly rain band of the province", "dim_rainfall_band"),
    ("fact_tourism", "dq_key", "INTEGER", "FK", "Data quality flags", "dim_data_quality"),
    ("fact_tourism", "visitors", "REAL", "", "Visitors (persons); additive", "no_tourist_thai, no_tourist_foreign"),
    ("fact_tourism", "revenue_baht", "REAL", "", "Tourism revenue (baht); additive", "revenue_thai, revenue_foreign"),
    ("fact_occupancy", "date_key", "INTEGER", "PK, FK", "Month", "dim_date"),
    ("fact_occupancy", "province_key", "INTEGER", "PK, FK", "Province version valid in that month", "dim_province"),
    ("fact_occupancy", "source_key", "INTEGER", "FK", "Source file and status", "dim_data_source"),
    ("fact_occupancy", "rainfall_band_key", "INTEGER", "FK", "Monthly rain band of the province", "dim_rainfall_band"),
    ("fact_occupancy", "dq_key", "INTEGER", "FK", "Data quality flags", "dim_data_quality"),
    ("fact_occupancy", "occupancy_rate", "REAL", "", "Hotel occupancy rate (%); not additive, average it", "ratio_tourist_stay"),
    ("fact_occupancy", "guests_stay", "REAL", "", "Guests staying in accommodation (persons); additive", "no_tourist_stay"),
    ("fact_occupancy", "visitors_all", "REAL", "", "All visitors as reported by the source (persons); additive", "no_tourist_all"),
    ("fact_weather", "date_key", "INTEGER", "PK, FK", "Month", "dim_date"),
    ("fact_weather", "province_key", "INTEGER", "PK, FK", "Province version valid in that month", "dim_province"),
    ("fact_weather", "rainfall_band_key", "INTEGER", "FK", "Band of rain_mm", "dim_rainfall_band"),
    ("fact_weather", "rain_mm", "REAL", "", "Monthly rain (mm); additive over months", "clean_weather rain_sum"),
    ("fact_weather", "rainy_days", "INTEGER", "", "Days with 1 mm of rain or more", "clean_weather rain_sum"),
    ("fact_weather", "temperature_mean", "REAL", "", "Mean daily temperature (C); not additive", "clean_weather"),
    ("fact_weather", "temperature_max", "REAL", "", "Highest daily maximum temperature (C); not additive", "clean_weather"),
]
DICTIONARY_COLS = ["table_name", "column_name", "data_type", "key", "description", "source_or_rule"]

# Which dimension each business process uses (the bus matrix).
BUS_MATRIX = {
    "fact_tourism (visits and revenue)": ["dim_date", "dim_province", "dim_visitor_type", "dim_data_source", "dim_rainfall_band", "dim_data_quality"],
    "fact_occupancy (hotel occupancy)": ["dim_date", "dim_province", "dim_data_source", "dim_rainfall_band", "dim_data_quality"],
    "fact_weather (monthly weather)": ["dim_date", "dim_province", "dim_rainfall_band"],
}
