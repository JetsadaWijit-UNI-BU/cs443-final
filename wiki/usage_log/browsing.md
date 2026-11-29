# Browse the AI Usage Log

Every prompt given to the AI assistant and its answer is recorded in `docs/contents/{n}/prompt.md` and `docs/contents/{n}/answer.md`. This log is the AI usage log required in the report appendix.

## View it in a browser

From the repository root:

```bash
python -m http.server -d docs
```

Then open http://localhost:8000. Use the pager to move between entries.

The Markdown files can also be read directly on GitHub or in any editor.
