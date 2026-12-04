---
name: 0009 Agent Docs Layout
description: Organize agent docs as AGENTS.md plus kebab-case folders, skills, state, history and decisions under .agents/.
tags:
  - agents/decision
date: 2026-12-04
status: accepted
updated: 2026-12-04
---

# 0009 Agent Docs Layout

## Context

The owner asked to rebuild the agent instructions per a standard for modular agent docs.

## Decision

Replace the flat `.agents/*.md` files with domain folders, skills, state, history and decisions. Files under `.agents/` use kebab-case although the rest of the repository avoids dashes.

## Consequences

Agents follow [[maintain-agent-docs]] on every task.

## Evidence

- [[2026-12-04-rebuild-agent-docs]]
