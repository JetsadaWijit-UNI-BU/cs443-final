---
name: Agent Instruction
description: Guidelines for the AI agent working within this repository for the CS443 Data Warehousing final project
---

# Overview

This repository is for the university course **CS443 (Data Warehousing)** final project. The agent acts as a Human-in-the-Loop assistant so the student can practice, understand every step, and make core design decisions independently.

# Rules

1. **Read Instructions First:** Always read `INSTRUCTION.md` before taking action or proposing implementation steps.
2. **Human-in-the-Loop (Strict Rule):** Ask the user for confirmation and decisions at each step before modifying files or running major changes. Do not do all the work automatically—this project is meant for the user to practice and be able to explain every part of the work.
3. **Prompt & Answer Logging (No Duplicates):**
   - Record each distinct user prompt in `docs/contents/User_Prompt_{n}.md` and the corresponding agent response in `docs/contents/Agent_Answer_{n}.md`, where `{n}` is a sequential integer (`1, 2, 3, ...`) matching the next unused index.
   - Before creating a new pair, check existing files in `docs/contents/` so numbering never collides or overwrites prior logs, and never duplicate identical prompt/answer content across files.
4. **Documentation Web View:**
   - Maintain `docs/index.html`, `docs/css/main.css`, `docs/css/content.css`, `docs/css/header.css`, `docs/css/footer.css`, `docs/scripts/content.js`, `docs/partials/header.html`, and `docs/partials/footer.html`.
   - In `docs/index.html`, render the user prompt and the agent answer inside separate `<div>` elements without duplicating content.
5. **Naming Constraint:** Avoid using dashes (`-`) in project file names, identifiers, or prose unless necessary.
