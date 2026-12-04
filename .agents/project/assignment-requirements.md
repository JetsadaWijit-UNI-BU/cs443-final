---
name: Assignment Requirements
description: Where the CS443 final project requirements are stated and how the repository maps to them.
tags:
  - agents/domain
  - area/project
related:
  - "[[project-status]]"
  - "[[open-work]]"
source-paths:
  - reference/project_guide_th.md
  - INSTRUCTION.md
  - ROADMAP.md
updated: 2026-12-04
---

# Assignment Requirements

## Sources of truth

- `reference/project_guide_th.md`: full Thai text of `reference/Final_Project_CS443_Data_Warehousing.docx` (10 steps, minimums, report template, submission files, rubric, AI usage rules).
- `INSTRUCTION.md`: English summary, due date 2026-12-20 23:59.

## Hard constraints

- At least 3 real sources in at least 2 of CSV, JSON, Excel, linked by a common key.
- Main fact at least 10,000 rows over at least 1 year.
- At least 6 DQ rules over at least 4 DQ dimensions, with DQ log and quarantine.
- Kimball design: 1 fact and at least 5 dimensions including `dim_date`, surrogate keys, Unknown rows; at least 1 SCD Type 2.
- At least 1 data mart view and 1 aggregate table; at least 8 OLAP queries covering roll-up, drill-down, slice, dice, pivot and a window function.
- Dashboard with KPIs, at least 5 charts and at least 1 filter.
- Code runs end to end with Run All without edits.
- Coffee shop domain and the workshop data are forbidden.

## Mapping

- Progress per step: `ROADMAP.md`. Current status: [[project-status]]. Missing deliverables: [[open-work]].
