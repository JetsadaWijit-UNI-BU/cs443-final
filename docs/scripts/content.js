// Loads header/footer partials and every User_Prompt_n / Agent_Answer_n pair,
// then shows one pair at a time with numbered pagination.
// Pairs are read from docs/contents until the next index is missing.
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

function messageDiv(role, label, md) {
  const div = document.createElement("div");
  div.className = `message message--${role}`;
  div.innerHTML = `<p class="message__role">${label}</p><div class="message__body" tabindex="0">${renderMarkdown(md)}</div>`;
  return div;
}

async function loadPartial(id, path) {
  const html = await fetchText(path);
  if (html) document.getElementById(id).innerHTML = html;
}

// Pagination state: every entry is loaded once, one entry is shown at a time.
const state = { entries: [], current: 0 };

function buildEntry(n, prompt, answer) {
  const article = document.createElement("article");
  article.className = "entry";
  article.id = `entry${n}`;
  article.innerHTML = `<p class="entry__index">Entry ${n} of <span class="entry__total"></span></p>`;
  article.append(messageDiv("user", "User prompt", prompt));
  if (answer !== null) article.append(messageDiv("agent", "Agent answer", answer));
  return article;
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

function show(index, direction = 0) {
  const stage = document.getElementById("log");
  const entry = state.entries[index];
  entry.querySelector(".entry__total").textContent = state.entries.length;
  entry.classList.remove("is-from-left", "is-from-right");
  // Restart the CSS transition on every page change.
  void entry.offsetWidth;
  if (direction) entry.classList.add(direction > 0 ? "is-from-right" : "is-from-left");
  stage.replaceChildren(entry);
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
      fetchText(`${CONTENT_DIR}/User_Prompt_${n}.md`),
      fetchText(`${CONTENT_DIR}/Agent_Answer_${n}.md`),
    ]);
    if (prompt === null) break;
    state.entries.push(buildEntry(n, prompt, answer));
  }
  if (!state.entries.length) {
    stage.innerHTML = '<p class="log__status">No log entries yet.</p>';
    return;
  }
  state.current = -1;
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
