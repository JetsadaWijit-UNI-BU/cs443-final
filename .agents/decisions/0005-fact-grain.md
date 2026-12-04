---
name: 0005 Fact Grain and Separate Occupancy Fact
description: Set fact_tourism grain to province, month and visitor type, and keep occupancy in its own fact.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0005 Fact Grain and Separate Occupancy Fact

## Context

Sources publish monthly figures per province. Visitors and revenue are split by Thai and foreign visitors; occupancy and guests are not.

## Decision

`fact_tourism` is one province, month and visitor type. `fact_occupancy` and `fact_weather` are one province and month (galaxy schema).

## Consequences

Occupancy is never double counted. Three facts share `dim_date`, `dim_province` and `dim_rainfall_band`.

## Evidence

- `design/star_schema.md`
