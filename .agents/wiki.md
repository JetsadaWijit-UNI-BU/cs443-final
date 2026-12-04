---
name: Human Wiki
description: How to write and maintain the human documentation in wiki/ and keep the root README as its index
---

# Human Wiki

`wiki/` is the documentation for people (the owner, the lecturer, classmates). Instructions for AI agents stay in `.agents/`; the AI usage log stays in `docs/`.

## Layout

* One page per topic (single responsibility): `wiki/{section}/{page}.md`. Sections today: `getting_started`, `repository`, `data`, `warehouse`, `dashboard`, `usage_log`, `presentation`.
* Folder and file names are lower case snake_case with no dashes (see `.agents/naming.md`), for example `wiki/data/weather_download.md`.
* `wiki/README.md` is the wiki index: one table row per page with its section, a link and one line on what it explains.
* Split a page that starts covering two topics. Add a new section only when no existing section fits.

## Root README

* **Strict (owner rule):** the root `README.md` must contain everything the lecturer needs according to the project guide (`reference/project_guide_th.md`), so the lecturer can read only that file: group members, introduction and the reason for the Central focus, business questions with the question, measure and dimension table and the bus matrix, every data source with URL, download date, license and whether it is real or created, the results of all 10 steps (DQ rules, grain, star schema, SCD, reconciliation, data mart, OLAP queries, dashboard, insights and recommendations), the challenge part, limitations and future work, AI usage, how to run, the submission file list, the **Documentation** table that links every wiki page, and the license.
* `wiki/` holds the extra detail (setup steps, commands, folder tables, presentation scripts). When a change affects anything the guide asks for, update the root README in the same branch as well as the wiki page.

## Writing a page

* English, plain and short. Exception: the owner may ask for a Thai version of a page; name each language version by its locale, for example `presentation/scripts/en_us.md` and `th_th.md`. Start with a `#` title, then what the reader needs to do or know. Use tables for lists of files, tables or options and fenced code blocks for commands.
* Every fact must match the repository: run the command, read the code or query the warehouse before writing a number, path or table name. Give the build date with row counts.
* Link instead of copying: point to `design/`, `data/raw/README.md`, `ROADMAP.md` or another wiki page rather than repeating their content. Use relative links.

## Adding or changing a page

1. Write or edit the page under `wiki/{section}/`.
2. Add or update its row in `wiki/README.md` and in the **Documentation** table of the root `README.md`.
3. Check that every relative link in `README.md` and `wiki/` points to an existing file.
4. Commit with type `docs`.

## Keeping it current

Update the matching page in the same branch whenever a change affects what it describes:

| Change | Page to update |
|---|---|
| New or renamed module, command or output | `getting_started/command_line.md`, `warehouse/pipeline_steps.md` |
| Notebook setup or outputs | `getting_started/notebook.md` |
| New package | `getting_started/installation.md` |
| New folder or top level file | `repository/structure.md` |
| New raw source or source rule | `data/sources.md` |
| Weather data loaded | `data/weather_download.md`, `warehouse/star_schema.md`, `dashboard/usage.md` |
| Schema, fact or dimension change | `warehouse/star_schema.md`, `warehouse/querying.md` |
| Dashboard filters, charts or files | `dashboard/usage.md` |
| Docs site usage | `usage_log/browsing.md` |
| Notebook cells added, removed or reordered | `presentation/scripts/en_us.md`, `presentation/scripts/th_th.md` |
