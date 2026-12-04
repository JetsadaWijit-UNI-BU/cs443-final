---
name: Pull Request Rules
description: Pull request titles, approval and merge method in this repository.
tags:
  - agents/domain
  - area/workflow
related:
  - "[[branching-rules]]"
updated: 2026-12-04
---

# Pull Request Rules

- One pull request per branch.
- Titles are plain readable text, never a Conventional Commit prefix.
- Assign the owner (`JetsadaWijit`) to every pull request and request their review.
- Merge only when the owner explicitly approves. ^merge-approval
- Merge method: squash merge with a Conventional Commit squash title.
- Stacked pull requests merge in dependency order ([[branching-rules#Stacking]]).
