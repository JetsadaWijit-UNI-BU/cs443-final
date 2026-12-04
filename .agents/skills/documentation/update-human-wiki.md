---
name: Update the Human Wiki
description: Add or change a wiki page and keep both indexes and the root README correct.
tags:
  - agents/skill
  - area/documentation
related:
  - "[[human-documentation]]"
updated: 2026-12-04
---

# Update the Human Wiki

## Steps

1. Write or edit the page under `wiki/{section}/` ([[human-documentation]]).
2. Add or update its row in `wiki/README.md` and in the Documentation table of the root `README.md`.
3. If the change affects anything the project guide asks for, update the matching section of the root `README.md`.
4. Check every relative link in `README.md` and `wiki/`:
   ```bash
   python3 -c "import re,os;[print('BROKEN',f,l) for f in ['README.md']+[os.path.join(d,x) for d,_,fs in os.walk('wiki') for x in fs] for l in re.findall(r'\]\(([^)#]+)\)',open(f).read()) if not l.startswith('http') and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f),l))))]"
   ```
5. Commit with type `docs`.
