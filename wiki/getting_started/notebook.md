# Run the Notebook

`src/pipeline.ipynb` runs the whole pipeline, from raw files to the dashboard, with **Run All**. It is self contained: it does not import anything from `src/`, so it also runs on its own.

## In a clone

1. Open `src/pipeline.ipynb` in Jupyter or VS Code.
2. Choose **Run All**.

The notebook finds the repository root, so outputs go to `data/` and `docs/dashboard/` in the repository.

## On Google Colab or in an empty folder

1. Upload `src/pipeline.ipynb` to Colab (or copy it into any empty folder).
2. Choose **Run All**.

The first code cell installs missing packages and downloads every file under `data/raw/` from the `master` branch on GitHub into `data/raw/` next to the notebook. Files that already exist are skipped. Outputs are written next to the notebook:

| Output | Path |
|---|---|
| Profiling tables | `data/profiling/` |
| SQLite warehouse | `data/warehouse/tourism_dw.db` |
| CSV of every fact and dimension | `data/warehouse/csv/` |
| Dashboard | `docs/dashboard/index.html` |

## Sections

The notebook follows the 10 project steps, one section each. See [Pipeline steps](../warehouse/pipeline_steps.md) for what each section produces.
