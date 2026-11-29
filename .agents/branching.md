---
name: Branching
description: Branch naming, one task per branch, branch scope, stacking and forbidden prefixes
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

## Branch scope

* Each branch works only inside its own scope: the one task named by its branch name and pull request.
* Work outside that scope goes on a **new branch** with its own pull request, even when it is small. Branch it from the default branch, or stack it on the current branch only when it depends on that work.
* **Exception, continued work:** anything needed to finish the task itself stays on the same branch: fixing errors in code the branch added, follow up changes the owner asks for on that task, and the docs, index or log updates that describe the change.
* When unsure, ask the owner before committing.

Examples:

1. **Same branch (fix):** on `feat/staging`, Run All fails because the new staging cell has a typo or a missing import. Fix it on `feat/staging`, since the error comes from this branch's own work.
2. **Same branch (follow up):** on `feat/staging`, the owner asks to add a `source_row` column to `stg_holiday` while reviewing. It is a change to the same task, so commit it on `feat/staging`, together with the README and log update that describe it.
3. **New branch (outside scope):** on `feat/staging`, you notice the docs site pager has a layout bug, or the owner asks for a new agent rule. Neither belongs to staging, so create `fix/log-pager` or `docs/branch-scope` from `master` and open a separate pull request.

