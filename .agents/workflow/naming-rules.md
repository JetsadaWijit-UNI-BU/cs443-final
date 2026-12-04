---
name: Naming Rules
description: Naming rules for files, folders, identifiers and raw data files in this repository.
tags:
  - agents/domain
  - area/workflow
related:
  - "[[branching-rules]]"
  - "[[maintain-agent-docs]]"
updated: 2026-12-04
---

# Naming Rules

## Rules

- Use underscores, not dashes, in file names, folder names and identifiers outside `.agents/`, for example `src/extract/fetch_weather.py`, `wiki/getting_started/`.
- Raw data files are named `{year}_{content}.{ext}` and grouped by source folder under `data/raw/`, for example `data/raw/mots/2024_monthly_province.xlsx`.
- Language versions of a page use the locale in snake case: `en_us.md`, `th_th.md`.

## Exceptions

- Files under `.agents/` use lowercase kebab-case and must be unique across `.agents/` ([[maintain-agent-docs]]).
- Branch names use kebab-case ([[branching-rules]]).
- `docs/agents-log/` keeps its dash because the owner chose that URL path.
