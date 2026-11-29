# Agent Answer 44

On branch `feat/nav-partial`, the site navigation is now one shared partial, `docs/partials/nav.html`:

* The Agents Log page loads it with `content.js` and marks its own link as the current page.
* The dashboard generator (`src/dashboard/build_dashboard.py`) copies it into `docs/dashboard/index.html` at build time and marks the Dashboard link. A script cannot load files when a page is opened from disk, so a build time copy keeps the dashboard working offline.
* The entry page `docs/index.html` is one folder higher, so its links differ and it keeps its own copy of the markup.
* When the notebook runs outside a clone, it downloads `nav.html` once, as it already does for the shared styles.

On the follow up: `docs/dashboard/index.html` is generated, so this change had to edit `build_dashboard.py`. The notebook keeps a copy of that module (see `.agents/notebook.md`), so the notebook was updated and Run All was tested. Changes to hand written HTML or CSS alone do not need a notebook run.

Checked in Chromium: the current page is marked in the navigation on both pages, and every page works with no script errors. The Agents Log page still needs a local server, as before. Run All passes from `src/` and from an empty folder.
