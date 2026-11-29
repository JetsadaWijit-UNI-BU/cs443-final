---
name: Docs Web View
description: Files and style rules for the docs site that renders the prompt and answer log
---

# Docs Web View

* Maintain `docs/index.html`, `docs/css/main.css`, `docs/css/content.css`, `docs/css/header.css`, `docs/css/footer.css`, `docs/scripts/content.js`, `docs/partials/header.html` and `docs/partials/footer.html`.
* In `docs/index.html`, render the user prompt and the agent answer inside separate `<div>` elements without duplicating content. `content.js` discovers log folders by index and shows **one entry at a time**. The pager has an entry number field on top (a valid number jumps after a short pause in typing or at once on Enter, no Go button; partial numbers such as the 1 in 12 never open a page) and Previous and Next buttons below; `#n` links and arrow keys also work, and an invalid or out of range hash is replaced by the page shown. The pager is built once and only its values change.
* Use modern CSS (custom properties, dark mode) and keep the layout responsive with no horizontal scroll on phones.
* The entry card and both boxes are built once; a page change only swaps the text inside the boxes. Page changes use a CSS slide and fade transition on that text that respects `prefers-reduced-motion`.
* The prompt and answer boxes have a fixed, equal height on every entry; long content scrolls inside the box (`.message__body`).
