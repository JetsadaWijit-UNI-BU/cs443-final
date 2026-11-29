# Query the Warehouse

After the pipeline runs, the warehouse is a single SQLite file: `data/warehouse/tourism_dw.db`. It is not committed, so run the [notebook](../getting_started/notebook.md) or the [command line steps](../getting_started/command_line.md) first.

## Open it

Any SQLite client works, for example DB Browser for SQLite, or Python:

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect("data/warehouse/tourism_dw.db")
pd.read_sql_query("SELECT * FROM mart_central_tourism LIMIT 5", conn)
```

## Where to start

| Object | Use it for |
|---|---|
| `mart_tourism_monthly` | Fact rows joined with every dimension, ready for analysis |
| `mart_central_tourism` | The same, Central Region only |
| `mart_occupancy_monthly` | Occupancy joined with every dimension |
| `agg_region_year` | Visitors and revenue by region, year and visitor type |
| `agg_province_month` | Province and month totals with occupancy |
| `recon_results` | Reconciliation checks of the load (PASS or INFO) |
| `dq_log` | What each cleaning rule changed |

## Example

Revenue by Central province in 2025:

```sql
SELECT province_eng, ROUND(SUM(revenue_baht) / 1e9, 1) AS revenue_bn
FROM mart_central_tourism
WHERE year = 2025
GROUP BY province_eng
ORDER BY revenue_bn DESC;
```

More queries with interpretations are in `src/olap/queries.py` and section 9 of the notebook.

## CSV exports

Every fact and dimension is also saved as CSV in `data/warehouse/csv/`, for tools that cannot read SQLite.
