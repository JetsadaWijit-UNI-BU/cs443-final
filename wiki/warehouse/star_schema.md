# Star Schema

Three fact tables share the same dimensions (a galaxy schema):

| Fact | Grain | Measures |
|---|---|---|
| `fact_tourism` | province x month x visitor type (Thai, foreign) | visitors, revenue in baht |
| `fact_occupancy` | province x month | occupancy rate, guests staying, all visitors |
| `fact_weather` | province x month | rain in mm, rainy days, mean and maximum temperature (empty until the [weather download](../data/weather_download.md)) |

| Dimension | Notes |
|---|---|
| `dim_date` | Month grain, with season, COVID 19 phase, holiday and long weekend counts |
| `dim_province` | SCD Type 2 on secondary city status and the 2024 tax incentive |
| `dim_visitor_type` | Thai or foreign |
| `dim_data_source` | Source file and status: Kaggle published, MOTS revised or MOTS preliminary |
| `dim_rainfall_band` | Monthly rainfall grouped into Dry, Moderate, Wet and Very wet |
| `dim_data_quality` | Zero, preliminary and total mismatch flags |

Every dimension uses surrogate keys and has an Unknown member with key 0.

The full design (business processes, bus matrix, diagram and design choices) is in [`design/star_schema.md`](../../design/star_schema.md), and every column is described in [`design/data_dictionary.md`](../../design/data_dictionary.md).
