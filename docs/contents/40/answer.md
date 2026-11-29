# Agent Answer 40

There was only a one line description of `wiki/` in `.agents/project_layout.md`, so on branch `docs/wiki-guide` a new instruction file `.agents/wiki.md` (Human Wiki) was added and indexed as entry 12 in `AGENTS.md`. It covers:

* **Layout:** one topic per page in `wiki/{section}/{page}.md`, snake_case names, `wiki/README.md` as the index.
* **Root README:** only a summary, the Documentation link table and the license.
* **Writing:** English, short, facts checked against the code or warehouse, link instead of copy.
* **Adding a page:** the four steps (write, add to both indexes, check links, commit as `docs`).
* **Keeping it current:** a table of which wiki page to update for each kind of change.

`.agents/project_layout.md` now points to `.agents/wiki.md`.
