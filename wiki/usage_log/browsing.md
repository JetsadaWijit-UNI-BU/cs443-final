# Browse the AI Usage Log

Every prompt given to the AI assistant and its answer is recorded in `docs/agents-log/contents/{n}/prompt.md` and `docs/agents-log/contents/{n}/answer.md`. This log is the AI usage log required in the report appendix.

## View it in a browser

From the repository root:

```bash
python -m http.server -d docs
```

Then open http://localhost:8000 and choose **Agents Log** (or open http://localhost:8000/agents-log/index.html). Use the pager to move between entries, and the navigation bar to switch to the dashboard.

The log viewer loads the Markdown files, so it needs a local server; the entry page and the dashboard also open straight from disk. The Markdown files can also be read directly on GitHub or in any editor.
