---
name: Maintain Agent Docs
description: How the agent docs of this repository are organized and kept current. Use at the start and end of every task that changes the repository.
tags:
  - agents/skill
  - area/agent-docs
related:
  - "[[project-status]]"
  - "[[history-index]]"
updated: 2026-12-04
---

# Maintain Agent Docs

`AGENTS.md` and everything under `.agents/` are written for AI agents. Human documentation lives in `README.md`, `wiki/`, `design/`, `data/raw/README.md` and `ROADMAP.md`. These docs describe only this repository.

## Folder map

| Folder | Content |
|---|---|
| `.agents/workflow/` | Working rules: human in the loop, language, naming, branches, commits, pull requests |
| `.agents/project/` | Repository layout and assignment requirements |
| `.agents/pipeline/` | Pipeline steps and notebook rules |
| `.agents/docs-site/` | Docs site and AI usage log |
| `.agents/documentation/` | Root README and wiki rules |
| `.agents/skills/` | Procedures, one per file |
| `.agents/state/` | `project-status.md`, `open-work.md`, `known-issues.md` (present only) |
| `.agents/history/` | `history-index.md` and `{YYYY}/{MM}/{YYYY-MM-DD}-{slug}.md` (append only) |
| `.agents/decisions/` | `decisions-index.md` and `{NNNN}-{slug}.md` |

## Conventions

- File names: lowercase kebab-case, `.md`, unique across all of `.agents/`.
- Frontmatter on line 1: `name` (title) then `description`, then optional `tags` (exactly one type tag: `agents/entry`, `agents/overview`, `agents/domain`, `agents/skill`, `agents/state`, `agents/history`, `agents/decision`), `related` (quoted wikilinks), `updated`, `date`, `status`, `source-paths`.
- Links: wikilinks by file name without folder or extension inside `.agents/` (`[[pipeline-notebook]]`); relative Markdown links in `AGENTS.md`; inline code for repository source paths.
- No personal data, secrets or chat transcripts. Personal facts belong in the root `README.md` only.

## Per-task procedure

1. Read `AGENTS.md`, [[project-status]], [[open-work]], [[known-issues]] and the docs whose `source-paths` cover the paths you will change.
2. While working, update the owning doc as soon as a change makes it inaccurate; record new decisions in `.agents/decisions/` and the index.
3. Log the owner's prompt ([[log-owner-prompt]]).
4. At the end, write a history entry, add it to the top of [[history-index]], update [[project-status]] (snapshot, health, Last Change) and the `updated` date of every changed file.
5. Run the checks below and fix every failure.

```bash
find .agents -name '*.md' -exec basename {} \; | sort | uniq -d
for f in AGENTS.md $(find .agents -name '*.md'); do head -n1 "$f" | grep -qx -- '---' || echo "$f"; done
grep -rhoE '\[\[[^]|#\\]+' .agents | sed 's/\[\[//' | sort -u
```
