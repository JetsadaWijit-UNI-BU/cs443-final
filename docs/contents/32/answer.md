# Agent Answer 32

Outside a clone, the first code cell of `src/pipeline.ipynb` now uses the current folder as the project root, so the raw data is saved to `data/raw/` next to the notebook (`/content/data/raw/` on Colab) and the profiling output to `data/profiling/`. Inside a clone it still uses the repository root.

Tested Run All with no errors from `src/` in the repository and with the notebook alone in an empty folder, which ended with only `data/` and `pipeline.ipynb` in it.
