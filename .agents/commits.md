---
name: Commits
description: Conventional Commit message format and commit granularity
---

# Commits

Format: `type(optional scope): description`

* Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. A release commit is `chore(release): ...`.
* Scope is a module or subsystem, for example `docs(log):`, `feat(extract):`.
* Subject: imperative mood ("add", not "added"), plain text, no links, no issue IDs, no emoji, no trailing period, specific.
* Body: optional short bullets explaining what and why, not how.
* **No session links or session trailers** anywhere in the message. A `Co-Authored-By:` line naming a tool or model is fine.
* Commit each logical change separately. Never batch a whole session into one commit. Review the diff before every commit.
* Index and log updates ship in the same commit as the change they describe.
