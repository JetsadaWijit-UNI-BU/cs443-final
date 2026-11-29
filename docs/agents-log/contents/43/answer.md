# Agent Answer 43

`docs/partials/` holds the HTML snippets that the Agents Log page loads by script: `header.html` (the large "Agents Log" heading under the navigation) and `footer.html`. In the previous change they were moved into `docs/partials/agents-log/` under the "page specific files go in a page subfolder" rule, because only the Agents Log page loads them; the entry page and the dashboard write their navigation and footer inline so they still open from disk, where a script cannot load other files.

On the owner's request, on branch `fix/docs-partials`, both files are back in `docs/partials/`, `content.js` loads them from there, and `.agents/docs_web_view.md` now says all partials stay in `docs/partials/` without page subfolders. Checked through a local server: the log page loads its heading and footer with no missing files.
