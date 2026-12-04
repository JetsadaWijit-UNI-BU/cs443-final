---
name: Pipeline Notebook
description: How src/pipeline.ipynb stays standalone and in sync with the Python modules.
tags:
  - agents/domain
  - area/pipeline
related:
  - "[[test-pipeline-notebook]]"
  - "[[pipeline-steps]]"
source-paths:
  - src/pipeline.ipynb
updated: 2026-12-04
---

# Pipeline Notebook

`src/pipeline.ipynb` must work with Run All in three places with no manual step: from `src/` in a clone, from the repository root, and alone in an empty folder or on Google Colab.

## Standalone rules

- Never write `from src...` or `import src...` in the notebook. Every function is defined in a notebook cell. ^no-src-imports
- Keep `src/**/*.py` for command line use. When a function changes in a `.py` file, change the same function in the notebook in the same commit, and the other way round. Keep names, constants and output files identical. Only entry points are renamed: a module's `main()` becomes a descriptive name, for example `fetch_holidays.main()` is `extract_holidays()`, `profile_sources.main()` is `run_profiling()`. ^keep-in-sync
- All imports live in the first code cell. A new third party package goes in that cell's install loop and in `requirements.txt`.

## First code cell

1. Imports and installs missing packages.
2. `find_root()`: repository root inside a clone, else the current folder.
3. `download_raw_data(ROOT)`: lists `data/raw/` on `master` with the GitHub tree API and downloads from `raw.githubusercontent.com`, skipping files of the same size.
4. Defines every path constant (`ROOT`, `DATA_DIR`, `RAW_DIR`, `KAGGLE_DIR`, `MOTS_DIR`, `OPENMETEO_DIR`, `HOLIDAYS_DIR`, `PROFILING_DIR`, ...) and the analysis window.

> [!warning] New raw files
> A new raw file reaches the notebook only after it is merged into `master`, because the download reads `master`.

- Never hard code a path; build it from the setup cell constants.
- Outputs are written under `DATA_DIR`.

## Cell layout

- One `## {n}. {Step name}` heading per roadmap step, in order, with a short explanation.
- Function definitions in one cell, the call that runs the step in the next cell, then display cells.
- API steps (holidays, weather) skip when their raw file exists and catch network errors.
- Commit with outputs cleared and `execution_count` null.
- Cell numbers are referenced by `wiki/presentation/scripts/en_us.md` and `th_th.md`; update them when cells are added, removed or reordered.

Test procedure: [[test-pipeline-notebook]].
