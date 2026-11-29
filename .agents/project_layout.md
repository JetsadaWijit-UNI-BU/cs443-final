---
name: Project Layout
description: Where code, data, docs and the final report live
---

# Project Layout

| Path | Content |
|---|---|
| `src/` | All code. `src/pipeline.ipynb` runs the whole pipeline with Run All; logic lives in `.py` and `.sql` files it calls. |
| `src/extract/` | Scripts that download raw sources. |
| `data/raw/` | Raw files exactly as downloaded, described in `data/raw/README.md`. Never edit them. |
| `src/profiling/` | Raw readers and source profiling (step 2). |
| `data/profiling/` | Profiling outputs: source inventory, column profile, DQ issues, source overlaps. |
| `docs/` | Prompt and answer log and its web view. |
| `reference/` | Assignment brief, Data Cafe workshop and its sample data (do not use its domain or data). |
| `README.md` | Explains the repository only (structure, setup, license). |
| `ROADMAP.md` | Progress checklist, scope and deliverables. Tick items as steps finish. |
| `report.html` | Final report in the root. Create it **only after all work is finished**, with CSS and script inline. |

Python dependencies are listed in `requirements.txt`.
