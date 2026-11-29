---
name: Project Layout
description: Where code, data, docs and the final report live
---

# Project Layout

| Path | Content |
|---|---|
| `src/` | All code. `src/pipeline.ipynb` runs the whole pipeline with Run All and is **self contained** (no imports from `src/`), so it also runs on Google Colab; its first code cell downloads `data/raw/` from the public repository through `raw.githubusercontent.com`. The `.py` and `.sql` files keep the same logic for command line use. |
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

**Keep in sync:** when a function in a `.py` file changes, update the same function in `src/pipeline.ipynb` in the same commit, and the other way round. The full notebook rules are in `.agents/notebook.md`.
