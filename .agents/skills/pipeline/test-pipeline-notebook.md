---
name: Test the Pipeline Notebook
description: Confirm src/pipeline.ipynb runs end to end. Use before every commit that touches the notebook or a module it mirrors.
tags:
  - agents/skill
  - area/pipeline
related:
  - "[[pipeline-notebook]]"
updated: 2026-12-04
---

# Test the Pipeline Notebook

## Steps

1. Execute the notebook headless (for example with `nbclient`) from `src/` inside the repository. No cell may raise an error.
2. Copy only `src/pipeline.ipynb` into an empty folder and execute it there. It must finish with only `pipeline.ipynb` and `data/` in the folder.
3. Clear outputs and set `execution_count` to null before committing.

## Notes

- Changes to hand written HTML or CSS alone do not need a notebook run.
- Rules being tested: [[pipeline-notebook]].
