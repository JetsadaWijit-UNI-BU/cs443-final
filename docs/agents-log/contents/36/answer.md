# Agent Answer 36

The pager bug mentioned in the branch scope rule was only an example, so the docs site was tested in a headless browser (desktop and phone width) to find real bugs. Two were found and fixed on branch `fix/log-pager`:

1. **Partial numbers opened pages.** The number field jumped on every keystroke, so typing 12 opened entry 1 first, and typing 99 (out of range) opened entry 9. It now jumps after a 600 ms pause in typing, or at once on Enter.
2. **Invalid hashes stayed in the address bar.** Opening `#999` or `#abc` showed entry 32 or 1 but kept the wrong hash, so a copied link was wrong. The hash is now replaced with the page shown.

Previous, Next, arrow keys, `#n` links and the phone layout were tested and work. `.agents/docs_web_view.md` describes the new behaviour. Not changed: the two 404 requests in the console are expected, because the loader probes the next missing log folder to find the end.
