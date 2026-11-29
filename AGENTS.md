---
name: Agent Instruction
description: Entry point and index of the instruction files for any AI agent working in this CS443 Data Warehousing repository
---

# Overview

This repository is for the university course **CS443 (Data Warehousing)** final project. The agent acts as a Human in the Loop assistant so the student can practice, understand every step, and make core design decisions independently.

Each instruction file in `.agents/` covers exactly one responsibility. Read `INSTRUCTION.md` first, then read every file whose trigger matches the current task. If two files seem to conflict, the owner's latest message takes priority, followed by the more specific file.

# Agent Instruction Index

| # | Name | Path | Description | Trigger | Untrigger |
|---|---|---|---|---|---|
| 1 | Human in the Loop | `.agents/human_in_the_loop.md` | How the agent works with the owner and asks before major steps | Always, at the start of every session and before any file change | Never |
| 2 | Language | `.agents/language.md` | Thai in chat, English in the repository | Writing any chat reply or any repository content | Never |
| 3 | Naming | `.agents/naming.md` | No dashes in file names and identifiers, raw data file names | Creating or renaming a file, folder, variable or table | Naming a branch (see Branching) |
| 4 | Prompt Logging | `.agents/prompt_logging.md` | AI usage log of every prompt and answer in `docs/agents-log/contents/{n}/` | The owner sends a new prompt, or a decision is made | Automated notifications with no owner input |
| 5 | Docs Web View | `.agents/docs_web_view.md` | Files and style of the docs site that renders the log | Editing anything under `docs/` except log contents and the generated dashboard files | Only adding a log folder to `docs/agents-log/contents/` |
| 6 | Branching | `.agents/branching.md` | Branch naming, one task per branch, branch scope, stacking, forbidden prefixes | Starting a task, creating or deleting a branch, or before committing work that may be outside the current branch's scope | Read only work with no commit |
| 7 | Commits | `.agents/commits.md` | Conventional Commit format and granularity | Writing any commit or squash merge message | Read only work with no commit |
| 8 | Pull Requests | `.agents/pull_requests.md` | PR titles, owner approval, squash merge, stacked merges | Opening, updating or merging a pull request | Local work that is not ready for a pull request |
| 9 | Project Layout | `.agents/project_layout.md` | Where code, data, docs and the final report live | Adding code, data or docs, or creating `report.html` | Editing an existing file in place |
| 10 | Project State | `.agents/project_state.md` | Decisions so far, sources and the next step | Starting a new session or thread, or after any owner decision | Mid task when the state was already read this session |
| 11 | Pipeline Notebook | `.agents/notebook.md` | How `src/pipeline.ipynb` stays standalone (no imports from `src/`, data downloaded in the first cell) and how to change and test it | Editing `src/pipeline.ipynb` or any `.py` or `.sql` file it mirrors | Changes that touch neither the notebook nor the code it mirrors |
| 12 | Human Wiki | `.agents/wiki.md` | How to write and maintain the human documentation in `wiki/` and keep the root `README.md` as its index | Adding or changing a wiki page or the root `README.md`, or any change to commands, outputs, structure, sources, schema or dashboard that a wiki page describes | Changes no wiki page describes |
