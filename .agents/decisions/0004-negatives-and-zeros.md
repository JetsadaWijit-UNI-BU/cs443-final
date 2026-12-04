---
name: 0004 Quarantine Negatives and Keep Zeros
description: Quarantine negative values and keep zero values as real, flagged values.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0004 Quarantine Negatives and Keep Zeros

## Context

Kaggle has 2 negative revenue values (Nakhon Pathom, July and August 2021) and 1,648 zeros, all in the COVID 19 period.

## Decision

Move negatives to `quarantine_tourism` (DQ09). Keep zeros with `is_zero` and `is_covid_period` flags (DQ11); the COVID 19 period is March 2020 to September 2022.

## Consequences

Reconciliation counts the quarantined rows; COVID zeros stay in the facts.

## Evidence

- `src/transform/clean.py`
