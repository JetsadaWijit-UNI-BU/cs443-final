# Agent Answer 42

On branch `refactor/docs-assets`:

* **Log entries** moved from `docs/contents/` to `docs/agents-log/contents/`. The prompt logging rule, `AGENTS.md`, ROADMAP and the wiki now use the new path.
* **Shared assets** stay at the top of `docs/css/` (`main.css`, `header.css`, `footer.css`). **Page specific assets** moved into subfolders named after the page:

  | Page | Files |
  |---|---|
  | Entry | `docs/css/home/portal.css` |
  | Agents log | `docs/css/agents-log/content.css`, `docs/scripts/agents-log/content.js`, `docs/partials/agents-log/` |
  | Dashboard | `docs/css/dashboard/style.css`, `docs/scripts/dashboard/script.js`, `docs/scripts/dashboard/plotly.min.js` |

* **The dashboard** now uses the shared `main.css` and `header.css` for its navigation instead of a copy of the rules. `main.css` honours the dashboard theme switch (`data-theme`), and the dashboard's own bar color token was renamed to `--bar-muted` so it no longer overrides the shared `--muted`.
* **Notebook outside a clone:** when the notebook runs outside a clone, it downloads the two shared stylesheets from the repository once.
* `.agents/docs_web_view.md` documents where shared and page specific assets go.

**Checks:**

* Chromium, from disk and through a local server: every page, its cards and its navigation work, with no script errors.
* The dashboard theme switch also switches the navigation.
* Run All passes from `src/` and from an empty folder.
