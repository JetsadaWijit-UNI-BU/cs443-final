---
name: Log an Owner Prompt
description: Add one AI usage log entry for an owner prompt and the agent's answer. Use for every new owner prompt that leads to repository work or a decision.
tags:
  - agents/skill
  - area/docs-site
related:
  - "[[ai-usage-log]]"
updated: 2026-12-04
---

# Log an Owner Prompt

## Steps

1. Find the next number: `ls docs/agents-log/contents | sort -n | tail -1`, plus one.
2. Create `docs/agents-log/contents/{n}/prompt.md` with `# User Prompt {n}` and the prompt in English (follow-ups appended under the same entry).
3. Create `docs/agents-log/contents/{n}/answer.md` with `# Agent Answer {n}`: what was done, the branch, decisions the owner made, and what was verified.
4. Commit the entry in the same pull request as the work.

## Verification

- The viewer `docs/agents-log/index.html` shows the new entry when served over HTTP.

Rules: [[ai-usage-log]].
