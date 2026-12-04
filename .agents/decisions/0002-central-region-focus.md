---
name: 0002 Central Region Focus
description: Focus analysis on the Central Region and load all 77 provinces as a benchmark.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0002 Central Region Focus

## Context

The owner lives in Samut Prakan, a Central Region province. Central only data gives fewer than 10,000 fact rows.

## Decision

Answer the business questions for the Central Region (MOTS grouping, 18 provinces). Load all 77 provinces.

## Consequences

`fact_tourism` has 14,476 rows; the dashboard defaults to the Central Region; other regions serve as a benchmark.

## Evidence

- `README.md` section Why the Central Region
