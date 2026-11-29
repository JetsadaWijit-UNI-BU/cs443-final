# Agent Answer 38

Before step 7, the assignment brief was checked again. Step 5 requires surrogate keys **and an Unknown row** in the dimensions, and step 6 asks for the reason of the SCD type of **every** dimension. Both were missing, and they belong to steps 5 and 6, so they are fixed on their own branch `fix/dimension-requirements` (from `master`) before the fact load:

* Every dimension now has an Unknown member with surrogate key 0 (`dim_date`, `dim_province`, `dim_visitor_type`, `dim_data_source`, `dim_data_quality`; `dim_rainfall_band` already had one). Fact rows whose lookup fails will point to it.
* `design/star_schema.md` lists the SCD type of each dimension with the reason: `dim_province` Type 2 (Type 1 on names and region), `dim_data_source` Type 1, the others Type 0.

Steps 7 to 10 follow on stacked branches, each with its own pull request.
