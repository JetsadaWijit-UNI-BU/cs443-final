---
name: 0008 Keep Git History
description: Keep git history as is and do not purge the removed data.zip.
tags:
  - agents/decision
date: 2026-11-29
status: accepted
updated: 2026-12-04
---

# 0008 Keep Git History

## Context

`data.zip` was committed early and later removed. Purging it needs a force push to `master`.

## Decision

Keep history unchanged.

## Consequences

The repository history contains the old archive.

## Evidence

- git log: `chore(reference): remove data.zip duplicated by the extracted folder`
