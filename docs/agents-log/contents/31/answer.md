# Agent Answer 31

The first code cell of `src/pipeline.ipynb` no longer clones the repository. It lists every file under `data/raw/` with the GitHub tree API for the `master` branch and downloads each one from `raw.githubusercontent.com`. Files that already exist locally with the same size are skipped, so inside a clone nothing is downloaded, and new raw files pushed later (for example the Open-Meteo weather data) are picked up on the next run. Outside a clone the data is saved to `cs443-final/data/raw/` (`/content/cs443-final` on Colab).

Tested Run All twice with no errors: from `src/` in the repository (0 downloaded, 30 already present) and with the notebook alone in an empty folder (30 files downloaded).
