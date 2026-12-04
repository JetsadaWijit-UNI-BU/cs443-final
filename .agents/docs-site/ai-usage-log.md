---
name: AI Usage Log
description: Where and how every owner prompt and agent answer is recorded as the assignment's AI usage log.
tags:
  - agents/domain
  - area/docs-site
related:
  - "[[log-owner-prompt]]"
  - "[[open-work]]"
source-paths:
  - docs/agents-log/contents/
updated: 2026-12-04
---

# AI Usage Log

- Each owner prompt is stored in `docs/agents-log/contents/{n}/prompt.md` and the agent's answer in `docs/agents-log/contents/{n}/answer.md`, where `{n}` is the next unused integer folder.
- Headings: `# User Prompt {n}` and `# Agent Answer {n}`.
- Write in English; translate Thai chat. Record decisions the owner made.
- Never overwrite or renumber an existing folder.
- A log entry ships in the same pull request as the work it describes.
- This log is appendix A (AI Usage Log) of the report. The guide's table format (number, part of work, tool and prompt, what the AI gave, what the group verified or decided) is not produced yet ([[open-work]]).

Procedure: [[log-owner-prompt]].
