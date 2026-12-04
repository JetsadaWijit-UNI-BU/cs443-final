---
name: 0007 Self Contained Notebook
description: Keep src/pipeline.ipynb runnable alone while keeping the Python modules.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0007 Self Contained Notebook

## Context

The lecturer runs the notebook with Run All, possibly on Google Colab without the repository.

## Decision

Define every function in the notebook, download raw data in the first cell, and keep `.py` modules in sync for command line use.

## Consequences

Every function change is made twice ([[pipeline-notebook]]).

## Evidence

- `src/pipeline.ipynb`
