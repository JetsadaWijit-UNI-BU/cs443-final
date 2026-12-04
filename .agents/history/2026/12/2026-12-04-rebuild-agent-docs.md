---
name: 2026-12-04 Rebuild Agent Docs
description: Replaced the flat agent instruction files with modular docs, skills, state, history and decisions.
tags:
  - agents/history
related:
  - "[[maintain-agent-docs]]"
date: 2026-12-04
updated: 2026-12-04
---

# 2026-12-04 Rebuild Agent Docs

## Summary

The owner asked to rebuild the agent instructions to a modular standard. The twelve flat files in `.agents/` were split by responsibility into domain folders, skills, state, history and decisions, and `AGENTS.md` became a short index.

## Changes

- `AGENTS.md`: rewritten as entry point and index with frontmatter.
- Removed `.agents/branching.md`, `commits.md`, `docs_web_view.md`, `human_in_the_loop.md`, `language.md`, `naming.md`, `notebook.md`, `project_layout.md`, `project_state.md`, `prompt_logging.md`, `pull_requests.md`, `wiki.md`; their content moved to the files below.
- Added `.agents/workflow/`, `.agents/project/`, `.agents/pipeline/`, `.agents/docs-site/`, `.agents/documentation/`, `.agents/skills/`, `.agents/state/`, `.agents/decisions/`, `.agents/history/`.
- `wiki/repository/structure.md`: no change needed (it names `AGENTS.md` and `.agents/` generally).
- `docs/agents-log/contents/49/`: log entry for this task.

## Verification

- Duplicate name, frontmatter and wikilink checks from [[maintain-agent-docs]]: clean.
- Pipeline steps 2 to 8 run on 2026-12-04: 0 FAIL in `recon_results`.

## Agent Docs Updated

- All files under `.agents/` and `AGENTS.md`.

## Follow-ups

- [ ] Items listed in [[open-work]].
