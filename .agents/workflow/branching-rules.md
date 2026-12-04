---
name: Branching Rules
description: Branch naming, branch scope and stacking rules for every task in this repository.
tags:
  - agents/domain
  - area/workflow
related:
  - "[[pull-request-rules]]"
  - "[[commit-rules]]"
updated: 2026-12-04
---

# Branching Rules

## Naming

- Branch off `master` for every task. Never commit directly to `master`.
- Name branches `{type}/{primary-noun}` in lowercase kebab-case, for example `docs/usage-log`, `feat/fact-load`.
- Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- Release branches only: `release/{Major.Minor.Patch}` without `v`. The version and any tag need the owner's approval.
- Never use tool prefixes such as `claude/`, `codex/` or `cursor/`. No random suffixes and no session or run identifiers. ^no-tool-prefix

## Scope

- One task per branch and one pull request per branch.
- Work outside the branch's task goes on a new branch from `master`, or stacked on the current branch only when it depends on it.
- Keep on the same branch: fixes to code the branch added, follow-up changes the owner asks for on that task, and the docs, index and log updates that describe the change.
- When unsure whether work is in scope, ask the owner before committing.

## Stacking

- Task 1 branches from `master`; task k branches from task k minus 1.
- After a squash merge of the lower branch, merge `master` into the next branch to resolve add/add conflicts. Do not force push.
- Delete merged branches when the pull request is merged. The cloud proxy refuses branch deletion, so ask the owner to delete them on GitHub.
