---
name: Prompt Logging
description: How every owner prompt and agent answer is recorded as the AI usage log
---

# Prompt Logging

* Record each distinct owner prompt in `docs/contents/{n}/prompt.md` and the agent's answer in `docs/contents/{n}/answer.md`, where `{n}` is the next unused sequential integer folder (`1, 2, 3, ...`).
* Check existing folders in `docs/contents/` first so numbering never collides or overwrites earlier logs. Never duplicate identical content across files.
* Logs are written in English (translate Thai chat when needed) and record decisions the owner made on decision cards.
* Commit every log file. A log entry ships in the same commit or pull request as the work it describes.
* This log is the AI Usage Log required in the report appendix.
* Folder layout example:

  ```
  docs/contents/
    1/prompt.md
    1/answer.md
    2/prompt.md
    2/answer.md
  ```
