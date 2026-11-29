---
name: Pipeline Notebook
description: How src/pipeline.ipynb stays standalone and how to change it correctly
---

# Pipeline Notebook

`src/pipeline.ipynb` is the deliverable that the lecturer runs. It must work with **Run All** in three places with no manual step: from `src/` in a clone, from the repository root, and alone in an empty folder or on Google Colab.

## Standalone rules

* **No imports from `src/`.** Never write `from src...` or `import src...` in the notebook. Every function the pipeline needs is defined in a notebook cell.
* **The `.py` files stay.** `src/**/*.py` and `.sql` files keep the same logic for command line use (`python -m src.<module>`). They are not removed or moved.
* **Keep in sync.** When a function changes in a `.py` file, change the same function in the notebook in the same commit, and the other way round. Keep the same function names, constants and output files. The only allowed renames are the entry points: a module's `main()` becomes a descriptive name in the notebook, for example `fetch_holidays.main()` is `extract_holidays()` and `profile_sources.main()` is `run_profiling()`.
* **Imports and packages.** All imports live in the first code cell. A new third party package is added to the install loop in that cell (installed only when missing) and to `requirements.txt`.

## First code cell (setup)

The first code cell, in order:

1. Imports the standard library and installs missing packages.
2. `find_root()`: uses the repository root when the notebook runs inside a clone (it finds `src/pipeline.ipynb` and `data/` in the current folder or its parent); otherwise uses the current folder (`/content` on Colab).
3. `download_raw_data(ROOT)`: lists every file under `data/raw/` on the `master` branch with the GitHub tree API and downloads it from `raw.githubusercontent.com` into `ROOT/data/raw/`. Files that already exist with the same size are skipped, so a clone downloads nothing.
4. Defines every path constant (`ROOT`, `DATA_DIR`, `RAW_DIR`, `KAGGLE_DIR`, `MOTS_DIR`, `OPENMETEO_DIR`, `HOLIDAYS_DIR`, `PROFILING_DIR`, ...) and the analysis window.

Consequences:

* A new raw file becomes available to the notebook only after it is **merged into `master`**, because the download reads `master`. No code change is needed for new files under `data/raw/`.
* Never hard code a path. Build every path from the constants in the setup cell, and add a new constant there when a new output folder is needed (for example `WAREHOUSE_DIR`).
* Outputs (profiling CSV files, the warehouse database) are written under `DATA_DIR`, so they land in `data/` next to the notebook outside a clone.

## Cell layout

* One `## {n}. {Step name}` markdown heading per roadmap step, in roadmap order, each followed by a short explanation of what the step does and why.
* Put function definitions in one cell (or one per topic) and the call that runs the step in a separate cell after it, followed by cells that display the results.
* Steps that call an external API (holidays, weather) skip when their raw file exists and catch network errors, so Run All also works offline.
* Commit the notebook with **outputs cleared** and `execution_count` set to null.

## Testing before every commit that touches the notebook

Run the notebook headless (for example with `nbclient`) twice and confirm no cell raises an error:

1. From `src/` inside the repository.
2. With only `pipeline.ipynb` copied into an empty folder, which must end with only `pipeline.ipynb` and `data/` in it.
