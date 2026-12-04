---
name: Commit Rules
description: Commit message format and commit granularity in this repository.
tags:
  - agents/domain
  - area/workflow
related:
  - "[[branching-rules]]"
updated: 2026-12-04
---

# Commit Rules

Format: `type(optional scope): description`.

- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. A release commit is `chore(release): ...`.
- Scope is a module or subsystem, for example `docs(log):`, `feat(extract):`.
- Subject: imperative mood, plain text, specific, no links, no issue IDs, no emoji, no trailing period.
- Body: optional short bullets on what and why.
- No session links or session trailers. A `Co-Authored-By:` line naming a tool or model is allowed.
- Commit each logical change separately. Review the diff before every commit.
- Index and log updates ship in the same commit as the change they describe.
