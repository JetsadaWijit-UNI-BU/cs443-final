# Agent Answer 30

On branch `refactor/standalone-notebook` (stacked on `feat/source-profiling`), `src/pipeline.ipynb` no longer imports anything from `src/`. Every function (paths, holiday and weather extraction, raw readers, profiling) is now defined in notebook cells. The setup cell installs missing packages and, when the raw data is not next to the notebook (for example on Colab), clones the repository to get it. The `.py` files are unchanged and kept for command line use; `.agents/project_layout.md` now says to keep both copies in sync.

Tested Run All twice: from `src/` in the repository, and with the notebook alone in an empty folder, where it cloned the repository and completed with no errors.
