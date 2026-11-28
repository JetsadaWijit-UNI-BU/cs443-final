---
name: Docs Web View
description: Files and style rules for the docs site that renders the prompt and answer log
---

# Docs Web View

* Maintain `docs/index.html`, `docs/css/main.css`, `docs/css/content.css`, `docs/css/header.css`, `docs/css/footer.css`, `docs/scripts/content.js`, `docs/partials/header.html` and `docs/partials/footer.html`.
* In `docs/index.html`, render the user prompt and the agent answer inside separate `<div>` elements without duplicating content. `content.js` discovers log folders by index and shows **one entry at a time** with Previous and Next buttons, numbered page buttons, a Go to page field, `#n` links and arrow key navigation.
* Use modern CSS (custom properties, dark mode) and keep the layout responsive with no horizontal scroll on phones.
* The entry card and both boxes are built once; a page change only swaps the text inside the boxes. Page changes use a CSS slide and fade transition on that text that respects `prefers-reduced-motion`.
* The prompt and answer boxes have a fixed, equal height on every entry; long content scrolls inside the box (`.message__body`).
