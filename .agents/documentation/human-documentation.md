---
name: Human Documentation
description: Rules for the root README and the wiki, the human-facing documentation of this repository.
tags:
  - agents/domain
  - area/documentation
related:
  - "[[update-human-wiki]]"
source-paths:
  - README.md
  - wiki/
updated: 2026-12-04
---

# Human Documentation

## Root README

- The root `README.md` must contain everything the lecturer needs according to `reference/project_guide_th.md`, so the lecturer reads only that file. ^readme-complete
- Required content: group members, introduction and the reason for the Central Region focus, business questions with the question, measure and dimension table and the bus matrix, every source with URL, download date, license and real or created, results of all 10 steps, challenge part, limitations and future work, AI usage, how to run, submission file list, the Documentation table linking every wiki page, and the license.
- When a change affects anything the guide asks for, update the root README in the same branch.

## Wiki

- `wiki/` holds extra detail for people: setup, commands, folder tables, presentation scripts.
- One topic per page: `wiki/{section}/{page}.md`, snake_case names. Sections: `getting_started`, `repository`, `data`, `warehouse`, `dashboard`, `usage_log`, `presentation`.
- `wiki/README.md` indexes every page (section, link, one line).
- English only, except a language version the owner asks for, named by locale (`en_us.md`, `th_th.md`).
- Facts must match the repository; give the build date with row counts. Link to `design/`, `data/raw/README.md`, `ROADMAP.md` instead of copying.

## Page to update per change

| Change | Page |
|---|---|
| Module, command or output | `wiki/getting_started/command_line.md`, `wiki/warehouse/pipeline_steps.md` |
| Notebook setup or outputs | `wiki/getting_started/notebook.md` |
| Notebook cells added, removed or reordered | `wiki/presentation/scripts/en_us.md`, `th_th.md` |
| New package | `wiki/getting_started/installation.md` |
| New folder or top level file | `wiki/repository/structure.md` |
| New raw source or source rule | `wiki/data/sources.md`, `data/raw/README.md` |
| Weather data loaded | `wiki/data/weather_download.md`, `wiki/warehouse/star_schema.md`, `wiki/dashboard/usage.md` |
| Schema, fact or dimension | `wiki/warehouse/star_schema.md`, `wiki/warehouse/querying.md` |
| Dashboard filters, charts or files | `wiki/dashboard/usage.md` |
| Docs site usage | `wiki/usage_log/browsing.md` |

Procedure: [[update-human-wiki]].
