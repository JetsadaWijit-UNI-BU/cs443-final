---
name: Repository Conventions
description: Branching strategy and commit message rules for this repository, set by the project owner
---

# Repository Conventions

These rules are mandatory for every human or AI contributor. They complement `AGENTS.md`.

## Language

* Chat with the owner in Thai.
* Everything written inside the repository is in English only.

## Branching Strategy

* Branch off the default branch (`master`) for every task. Never commit directly to it.
* One task per branch, one pull request per branch.
* Naming: `{type}/{primary noun}` in lowercase kebab case, singular where it reads naturally, for example `feat/login`, `fix/schema-drift`, `docs/usage-log`.
* Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. `release` is allowed only as `release/{version}` with a full `Major.Minor.Patch` and no `v` (for example `release/1.0.0`); the version needs the owner's approval.
* **Strict:** never use tool preset prefixes such as `claude/`, `codex/` or `cursor/`. No random or generated suffixes. No session, run, conversation or trace identifiers.
* If a branch violates the convention, recreate it correctly and delete the wrong one, or ask the owner.
* Keep branches short lived and rebased on the default branch.
* Stacking: for multi task work, task 1 branches from the default branch and task k branches from task k minus 1's branch, so merges stay conflict free.
* **Merge only when the owner explicitly approves.**

## Commit Conventions

Format: `type(optional scope): description`

* Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. A release commit is `chore(release): ...`.
* Scope is a module or subsystem, for example `docs(log):`, `feat(etl):`.
* Subject: imperative mood ("add", not "added"), plain text, no links, no issue IDs, no emoji, no trailing period, specific.
* Body: optional short bullets explaining what and why, not how.
* **No session links or session trailers** anywhere in the message. A `Co-Authored-By:` line naming a tool or model is fine.
* Commit each logical change separately. Never batch a whole session into one commit. Review the diff before every commit.
* Index and log updates ship in the same commit as the change they describe.
* Pull request titles are plain, human readable text, never a Conventional Commit prefix.

## Project Layout Rules

* Every prompt and answer is logged in `docs/contents/User_Prompt_{n}.md` and `docs/contents/Agent_Answer_{n}.md` and committed (see `AGENTS.md`).
* The docs web view (`docs/`) uses modern, responsive CSS.
* All code lives under `src/`.
* `report.html` in the root is created only after all work is finished, with its CSS and script inline.
