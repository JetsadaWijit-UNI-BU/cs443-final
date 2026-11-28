// Loads header/footer partials and every contents/{n}/prompt.md and answer.md pair,
// then shows one pair at a time with numbered pagination.
// Folders docs/contents/1, 2, 3, ... are read until the next one is missing.
const CONTENT_DIR = "contents";

async function fetchText(path) {
  const res = await fetch(path, { cache: "no-cache" });
  return res.ok ? res.text() : null;
}

function escapeHtml(s) {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
}

function inline(s) {
  return escapeHtml(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*]+)\*/g, "<em>$1</em>");
}

// Minimal Markdown: headings, paragraphs, ordered/unordered lists, fenced code.
function renderMarkdown(md) {
  const lines = md.replace(/\r/g, "").split("\n");
  const out = [];
  let list = null, para = [], code = null;
  const flushPara = () => { if (para.length) { out.push(`<p>${inline(para.join(" "))}</p>`); para = []; } };
  const flushList = () => { if (list) { out.push(`</${list}>`); list = null; } };
  for (const line of lines) {
    if (/^(```|````)/.test(line)) {
      if (code === null) { flushPara(); flushList(); code = []; }
      else { out.push(`<pre><code>${escapeHtml(code.join("\n"))}</code></pre>`); code = null; }
      continue;
    }
    if (code !== null) { code.push(line); continue; }
    const h = line.match(/^(#{1,6})\s+(.*)/);
    const ul = line.match(/^\s*[*-]\s+(.*)/);
    const ol = line.match(/^\s*\d+\.\s+(.*)/);
    if (h) { flushPara(); flushList(); out.push(`<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`); }
    else if (ul || ol) {
      flushPara();
      const tag = ul ? "ul" : "ol";
      if (list !== tag) { flushList(); out.push(`<${tag}>`); list = tag; }
      out.push(`<li>${inline((ul || ol)[1])}</li>`);
    } else if (!line.trim()) { flushPara(); flushList(); }
    else if (list && /^\s{2,}/.test(line)) { out[out.length - 1] = out[out.length - 1].replace(/<\/li>$/, ` ${inline(line.trim())}</li>`); }
    else { flushList(); para.push(line.trim()); }
  }
  flushPara(); flushList();
  return out.join("\n");
}

async function loadPartial(id, path) {
  const html = await fetchText(path);
  if (html) document.getElementById(id).innerHTML = html;
}

// Pagination state: entries are parsed once into HTML; the page keeps one
// entry card and only swaps the text inside it.
const state = { entries: [], current: -1, view: null };

const NO_ANSWER = '<p class="message__empty">No answer recorded.</p>';

function messageBox(role, label) {
  const box = document.createElement("div");
  box.className = `message message--${role}`;
  box.innerHTML = `<p class="message__role">${label}</p><div class="message__body" tabindex="0"></div>`;
  return box;
}

// Build the card once; later page changes only update its contents.
function buildView() {
  const article = document.createElement("article");
  article.className = "entry";
  const index = document.createElement("p");
  index.className = "entry__index";
  const user = messageBox("user", "User prompt");
  const agent = messageBox("agent", "Agent answer");
  article.append(index, user, agent);
  document.getElementById("log").replaceChildren(article);
  return {
    index,
    user: user.querySelector(".message__body"),
    agent: agent.querySelector(".message__body"),
  };
}

// Page numbers to show: first, last, and a window around the current page.
function pageWindow(current, total) {
  const pages = new Set([1, total, current - 1, current, current + 1]);
  const list = [...pages].filter((p) => p >= 1 && p <= total).sort((a, b) => a - b);
  const out = [];
  list.forEach((p, i) => {
    if (i && p - list[i - 1] > 1) out.push("gap");
    out.push(p);
  });
  return out;
}

function button(label, page, { current = false, disabled = false, aria } = {}) {
  const b = document.createElement("button");
  b.type = "button";
  b.className = "pager__btn" + (current ? " is-current" : "");
  b.textContent = label;
  b.disabled = disabled;
  if (aria) b.setAttribute("aria-label", aria);
  if (current) b.setAttribute("aria-current", "page");
  b.addEventListener("click", () => goTo(page));
  return b;
}

function renderPager() {
  const pager = document.getElementById("pager");
  const total = state.entries.length;
  const page = state.current + 1;
  const pages = document.createElement("div");
  pages.className = "pager__pages";
  for (const p of pageWindow(page, total)) {
    if (p === "gap") {
      const gap = document.createElement("span");
      gap.className = "pager__gap";
      gap.textContent = "…";
      pages.append(gap);
    } else {
      pages.append(button(String(p), p, { current: p === page, aria: `Entry ${p}` }));
    }
  }
  const jump = document.createElement("form");
  jump.className = "pager__jump";
  jump.innerHTML = `<label>Go to <input type="number" min="1" max="${total}" value="${page}" inputmode="numeric" aria-label="Entry number"> of ${total}</label><button type="submit" class="pager__btn">Go</button>`;
  jump.addEventListener("submit", (e) => {
    e.preventDefault();
    const value = Number(jump.querySelector("input").value);
    if (Number.isInteger(value)) goTo(Math.min(Math.max(value, 1), total));
  });
  pager.replaceChildren(
    button("‹ Previous", page - 1, { disabled: page === 1, aria: "Previous entry" }),
    pages,
    button("Next ›", page + 1, { disabled: page === total, aria: "Next entry" }),
    jump,
  );
  pager.hidden = false;
}

function swapContent(body, html, direction) {
  body.classList.remove("is-from-left", "is-from-right");
  body.innerHTML = html;
  body.scrollTop = 0;
  // Restart the CSS transition on the new content only.
  void body.offsetWidth;
  if (direction) body.classList.add(direction > 0 ? "is-from-right" : "is-from-left");
}

function show(index, direction = 0) {
  const view = state.view || (state.view = buildView());
  const entry = state.entries[index];
  view.index.textContent = `Entry ${index + 1} of ${state.entries.length}`;
  swapContent(view.user, entry.prompt, direction);
  swapContent(view.agent, entry.answer, direction);
  state.current = index;
  renderPager();
}

function goTo(page, { updateHash = true } = {}) {
  const index = page - 1;
  if (index < 0 || index >= state.entries.length || index === state.current) return;
  show(index, Math.sign(index - state.current));
  if (updateHash) history.replaceState(null, "", `#${page}`);
  document.getElementById("pager").scrollIntoView({ block: "nearest", behavior: "smooth" });
}

function pageFromHash() {
  const n = Number(location.hash.slice(1));
  return Number.isInteger(n) && n >= 1 ? Math.min(n, state.entries.length) : 1;
}

async function loadLog() {
  const stage = document.getElementById("log");
  for (let n = 1; ; n++) {
    const [prompt, answer] = await Promise.all([
      fetchText(`${CONTENT_DIR}/${n}/prompt.md`),
      fetchText(`${CONTENT_DIR}/${n}/answer.md`),
    ]);
    if (prompt === null) break;
    state.entries.push({ prompt: renderMarkdown(prompt), answer: answer === null ? NO_ANSWER : renderMarkdown(answer) });
  }
  if (!state.entries.length) {
    stage.innerHTML = '<p class="log__status">No log entries yet.</p>';
    return;
  }
  show(pageFromHash() - 1);
}

document.addEventListener("keydown", (e) => {
  if (!state.entries.length || e.target.closest("input, textarea")) return;
  if (e.key === "ArrowLeft") goTo(state.current);
  if (e.key === "ArrowRight") goTo(state.current + 2);
});
window.addEventListener("hashchange", () => goTo(pageFromHash(), { updateHash: false }));

loadPartial("header", "partials/header.html");
loadPartial("footer", "partials/footer.html");
loadLog();
