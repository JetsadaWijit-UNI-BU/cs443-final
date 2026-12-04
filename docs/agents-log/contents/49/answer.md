# Agent Answer 49

Plan shared before work, then done on branch `docs/agent-docs` and squash merged on the owner's instruction.

* `AGENTS.md` is now a short entry point and index with frontmatter.
* The twelve flat files in `.agents/` were split by responsibility into `workflow/`, `project/`, `pipeline/`, `docs-site/`, `documentation/`, five skills under `skills/`, state files (`project-status`, `open-work`, `known-issues`), nine decision records with an index, and a history with a baseline from the commit log and an entry for this rebuild.
* Conflicts resolved: files under `.agents/` use kebab-case as the standard requires, while the rest of the repository still avoids dashes; personal data stays out of `.agents/` and remains only in the root `README.md`.
* Checked: unique file names, frontmatter on line 1 with `name` and `description` first (parsed as YAML), every wikilink and every link in `AGENTS.md` resolves, `AGENTS.md` is 87 lines.
