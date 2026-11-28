---
name: Branching
description: Branch naming, one task per branch, stacking and forbidden prefixes
---

# Branching

* Branch off the default branch (`master`) for every task. Never commit directly to it.
* One task per branch, one pull request per branch.
* Naming: `{type}/{primary noun}` in lowercase kebab case, singular where it reads naturally, for example `feat/login`, `fix/schema-drift`, `docs/usage-log`.
* Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
* Release branches only: `release/{version}` with a full `Major.Minor.Patch` and no `v`, for example `release/1.0.0`. The version needs the owner's approval. Creating a tag needs its own approval.
* **Strict:** never use tool preset prefixes such as `claude/`, `codex/` or `cursor/`. No random or generated suffixes. No session, run, conversation or trace identifiers.
* If a branch violates the convention, recreate it correctly and delete the wrong one, or ask the owner.
* Keep branches short lived and rebased on (or merged with) the default branch.
* Stacking: for multi task work, task 1 branches from the default branch and task k branches from task k minus 1's branch.
* Delete merged branches locally and on the remote once their pull request is merged.
