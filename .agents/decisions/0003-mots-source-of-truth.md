---
name: 0003 MOTS Source of Truth from 2023
description: Use Kaggle until December 2022 and MOTS revised figures from January 2023.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0003 MOTS Source of Truth from 2023

## Context

Kaggle and MOTS overlap in January and February 2023 and 1,228 of 1,232 values differ; MOTS files revise earlier years.

## Decision

Kaggle covers January 2019 to December 2022. MOTS covers January 2023 onward, and the latest MOTS file wins. Kaggle January and February 2023 values are kept for reconciliation only.

## Consequences

Implemented as rule DQ08 in `src/transform/clean.py`.

## Evidence

- `src/transform/clean.py`, `data/profiling/source_overlaps.csv`
