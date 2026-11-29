// Loads header/footer partials and every contents/{n}/prompt.md and answer.md pair,
// then shows one pair at a time with numbered pagination.
// Folders docs/agents-log/contents/1, 2, 3, ... are read until the next one is missing.
// Paths are relative to docs/agents-log/index.html.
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

// The shared navigation does not know which page it is on; mark this page's link.
function markCurrentNav() {
  const here = location.href.split("#")[0];
  document.querySelectorAll("#nav .site-nav__links a").forEach((a) => {
    if (a.href === here) a.setAttribute("aria-current", "page");
  });
}

// Pagination state: entries are parsed once into HTML; the page keeps one
// entry card and only swaps the text inside it.
const state = { entries: [], current: -1, view: null, pager: null };

const TYPE_DELAY_MS = 600;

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

// Pager: a page number field on top and Previous / Next below. It is built
// once; page changes only update its values.
function buildPager() {
  const pager = document.getElementById("pager");
  pager.innerHTML = `
    <label class="pager__number">
      <span class="visually-hidden">Entry number</span>
      <input type="number" min="1" inputmode="numeric">
      <span class="pager__total"></span>
    </label>
    <div class="pager__nav">
      <button type="button" class="pager__btn" data-step="-1" aria-label="Previous entry">‹ Previous</button>
      <button type="button" class="pager__btn" data-step="1" aria-label="Next entry">Next ›</button>
    </div>`;
  const input = pager.querySelector("input");
  // Jump once the number is complete: after a short pause in typing, or at
  // once on Enter. Jumping on every keystroke would open page 1 on the way to
  // 12, or page 9 when 99 is out of range.
  let timer;
  const commit = () => {
    clearTimeout(timer);
    const value = Number(input.value);
    if (input.value !== "" && Number.isInteger(value) && value >= 1 && value <= state.entries.length) goTo(value);
  };
  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(commit, TYPE_DELAY_MS);
  });
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") commit(); });
  // Restore the current number if the field is left empty or out of range.
  input.addEventListener("blur", () => { clearTimeout(timer); input.value = state.current + 1; });
  pager.querySelectorAll("[data-step]").forEach((btn) =>
    btn.addEventListener("click", () => goTo(state.current + 1 + Number(btn.dataset.step))));
  pager.hidden = false;
  return {
    input,
    total: pager.querySelector(".pager__total"),
    prev: pager.querySelector('[data-step="-1"]'),
    next: pager.querySelector('[data-step="1"]'),
  };
}

function renderPager() {
  const pager = state.pager || (state.pager = buildPager());
  const total = state.entries.length;
  const page = state.current + 1;
  pager.input.max = total;
  // Do not overwrite what the user is typing.
  if (document.activeElement !== pager.input) pager.input.value = page;
  pager.total.textContent = `/ ${total}`;
  pager.prev.disabled = page === 1;
  pager.next.disabled = page === total;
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
  const page = pageFromHash();
  show(page - 1);
  // Replace an invalid or out of range hash (#abc, #999) with the page shown.
  if (location.hash !== `#${page}`) history.replaceState(null, "", `#${page}`);
}

document.addEventListener("keydown", (e) => {
  if (!state.entries.length || e.target.closest("input, textarea")) return;
  if (e.key === "ArrowLeft") goTo(state.current);
  if (e.key === "ArrowRight") goTo(state.current + 2);
});
window.addEventListener("hashchange", () => {
  const page = pageFromHash();
  goTo(page, { updateHash: false });
  if (location.hash !== `#${page}`) history.replaceState(null, "", `#${page}`);
});

loadPartial("nav", "../partials/nav.html").then(markCurrentNav);
loadPartial("header", "../partials/header.html");
loadPartial("footer", "../partials/footer.html");
loadLog();
