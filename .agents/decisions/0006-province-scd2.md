---
name: 0006 Province Dimension as SCD Type 2
description: Track secondary city status and promotion status of provinces as SCD Type 2.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0006 Province Dimension as SCD Type 2

## Context

Q5 compares secondary and main provinces under the policy in force at the time; the 2024 tax incentive ran from 1 May to 30 November 2024.

## Decision

`dim_province` is Type 2 on `is_secondary_city` and `promotion_status`, Type 1 on names and region. The policy file was compiled from cited news reports because no official machine readable list exists.

## Consequences

55 secondary provinces have 3 versions; facts join the version valid in their month.

## Evidence

- `src/model/scd_province.py`, `data/raw/policy/2018_2024_secondary_city_policy.csv`
