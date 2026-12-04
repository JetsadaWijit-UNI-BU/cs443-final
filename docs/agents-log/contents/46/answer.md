# Agent Answer 46

The guide was saved as `reference/project_guide_th.md` and checked against the repository on branch `docs/ai-log` (pipeline rebuilt on 2026-12-04: 14 DQ rules, 50 PASS and 3 INFO reconciliation checks, `fact_tourism` 14,476 rows).

## Already meets the guide

| Requirement | Evidence |
|---|---|
| At least 3 sources, at least 2 formats, linked by a common key | Kaggle CSV, MOTS Excel, holidays JSON, policy CSV; linked by province and month |
| Main fact at least 10,000 rows over at least 1 year | `fact_tourism` 14,476 rows, Jan 2019 to Oct 2026 |
| Steps 2 to 4: profiling, `stg_*` with `source_system`, at least 6 rules over at least 4 dimensions, DQ log, quarantine | 14 rules over 4 dimensions (consistency, validity, accuracy, uniqueness), `dq_log`, `quarantine_tourism` |
| Step 5: Kimball 4 steps, grain, 1 fact and at least 5 dimensions with `dim_date`, surrogate keys, Unknown rows | 3 facts, 6 dimensions, key 0 Unknown rows, `design/star_schema.md`, `design/data_dictionary.md` |
| Step 6: SCD Type 2 and the SCD type of every dimension | `dim_province` with `effective_from`, `effective_to`, `is_current`; reasons in `design/star_schema.md` |
| Step 7: DDL in a relational database and reconciliation | SQLite, 50 PASS, 0 FAIL |
| Step 8: at least 1 view and 1 aggregate table with a size comparison | 3 views, 2 aggregate tables |
| Step 9: at least 8 queries with roll-up, drill-down, slice, dice, pivot and a window function | 10 queries with interpretations |
| Step 10: KPIs, at least 5 charts, at least 1 filter, insights and recommendations | 5 KPIs, 7 charts, 4 filters, 6 insight cards |
| Challenge part for an excellent grade | Galaxy schema (three facts share dimensions) |
| Code that runs with Run All | `src/pipeline.ipynb` |

## Still missing

1. **Report** (Word and PDF): chapters 1 to 5, APA 7th bibliography that includes every data source, appendices A (AI usage log), B (member roles), C (full data dictionary).
2. **Group members**: names, sections and the role table (appendix B) are not written anywhere.
3. **Question, measure, dimension table**: the guide asks for a table that breaks each business question into measures and dimensions. `design/star_schema.md` has a process by dimension bus matrix, and notebook section 1 still says the table will be added later.
4. **Source details**: the Kaggle URL is still TODO in `data/raw/README.md`, the MOTS license is TODO, and the MOTS page URLs are not recorded.
5. **Real versus created data**: the policy CSV was compiled by the agent from news reports; the report must say so and how, and the owner should verify it against the cited sources.
6. **Weather data**: Open Meteo is not downloaded, so Q3 uses the TMD season as a proxy and `fact_weather` is empty. Either download it or state this as a limitation.
7. **AI usage log format**: the guide wants a table with the columns number, part of work, tool and prompt, what the AI gave, and what the group checked, changed or decided. The current log has prompts and answers, but no column of what the group verified or decided, which is the Human in the Loop evidence.
8. **Processed data in the submission**: `data/warehouse/` (the `.db` file and the fact and dimension CSV files) is git ignored, so it must be generated and added to the submission ZIP.
9. **Star schema picture**: the diagram is Mermaid text; the report needs it as an image.
10. **Video**: 5 to 10 minutes with every member speaking (a short script is in `wiki/presentation/scripts/`).
11. **Submission package**: one ZIP named after the group.
