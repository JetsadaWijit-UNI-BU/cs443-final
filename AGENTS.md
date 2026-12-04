---
name: Agent Entry File
description: Entry point for AI agents working in the CS443 Thai tourism mini data warehouse repository. Summarizes the repository and links to detailed docs, skills, state and history.
tags:
  - agents/entry
updated: 2026-12-04
---

# Agent Entry File

> [!info] Audience
> This file and everything under `.agents/` are written for AI agents. Human documentation lives in `README.md`, `wiki/`, `design/` and `data/raw/README.md`.

CS443 Data Warehousing final project: a SQLite mini data warehouse of Thai tourism and hotel occupancy by province and month (January 2019 to October 2026), focused on the Central Region. `src/pipeline.ipynb` runs all 10 steps from raw files to an HTML dashboard. The student owner must explain every decision, so work is Human in the Loop.

## Tech Stack

- Python 3 with `pandas`, `openpyxl`, `pyarrow`, `requests`, `holidays`, `plotly` (`requirements.txt`)
- SQLite warehouse `data/warehouse/tourism_dw.db` (generated, ignored by git)
- Static HTML, CSS and JS site under `docs/`

## Repository Map

| Path | Purpose |
|---|---|
| `src/` | Pipeline notebook and step modules |
| `data/raw/` | Raw source files, never edited |
| `data/profiling/` | Profiling outputs |
| `design/` | Star schema and data dictionary |
| `docs/` | Dashboard and agents log site |
| `wiki/` | Human documentation |
| `reference/` | Assignment brief and workshop |

## Key Boundaries

- The notebook never imports from `src/`; modules and notebook stay in sync: [Pipeline Notebook](.agents/pipeline/pipeline-notebook.md).
- Files under `docs/dashboard/`, `docs/css/dashboard/`, `docs/scripts/dashboard/` are generated: [Pipeline Steps](.agents/pipeline/pipeline-steps.md).
- Raw files under `data/raw/` are never edited: [Repository Layout](.agents/project/repository-layout.md).
- Merge only with the owner's approval: [Pull Request Rules](.agents/workflow/pull-request-rules.md).

## Documentation

### Workflow

- [Human in the Loop](.agents/workflow/human-in-the-loop.md): how to work with the owner
- [Language Rules](.agents/workflow/language-rules.md): Thai in chat, English in the repository
- [Naming Rules](.agents/workflow/naming-rules.md): file, folder and raw data names
- [Branching Rules](.agents/workflow/branching-rules.md): branch names, scope, stacking
- [Commit Rules](.agents/workflow/commit-rules.md): Conventional Commits
- [Pull Request Rules](.agents/workflow/pull-request-rules.md): titles, approval, squash merge

### Project

- [Repository Layout](.agents/project/repository-layout.md): what lives where
- [Assignment Requirements](.agents/project/assignment-requirements.md): brief and hard constraints

### Pipeline

- [Pipeline Steps](.agents/pipeline/pipeline-steps.md): modules and tables per step
- [Pipeline Notebook](.agents/pipeline/pipeline-notebook.md): standalone notebook rules

### Docs Site and Documentation

- [Docs Site](.agents/docs-site/docs-site.md): pages, assets, log viewer
- [AI Usage Log](.agents/docs-site/ai-usage-log.md): prompt and answer log
- [Human Documentation](.agents/documentation/human-documentation.md): root README and wiki rules

## Skills

- [Maintain Agent Docs](.agents/skills/agent-docs/maintain-agent-docs.md): at the start and end of every task
- [Run the Pipeline](.agents/skills/pipeline/run-pipeline.md): rebuild the warehouse and dashboard
- [Test the Pipeline Notebook](.agents/skills/pipeline/test-pipeline-notebook.md): before committing notebook changes
- [Log an Owner Prompt](.agents/skills/logging/log-owner-prompt.md): for every owner prompt
- [Update the Human Wiki](.agents/skills/documentation/update-human-wiki.md): when a wiki page or the README changes

## State and History

- [Project Status](.agents/state/project-status.md): current state of the repository
- [Open Work](.agents/state/open-work.md): unfinished deliverables
- [Known Issues](.agents/state/known-issues.md): known limitations
- [History Index](.agents/history/history-index.md): chronological record of changes
- [Decisions Index](.agents/decisions/decisions-index.md): significant decisions

## Working Rules

- Before starting a task, read Project Status and Open Work.
- After changing the repository, update the affected `.agents/` files, log the prompt and add a history entry, as described in [Maintain Agent Docs](.agents/skills/agent-docs/maintain-agent-docs.md).
