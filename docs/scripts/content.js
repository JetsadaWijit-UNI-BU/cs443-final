// Loads header/footer partials and renders every User_Prompt_n / Agent_Answer_n pair
// from docs/contents until the next index is missing.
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
  div.innerHTML = `<p class="message__role">${label}</p>${renderMarkdown(md)}`;
  return div;
}

async function loadPartial(id, path) {
  const html = await fetchText(path);
  if (html) document.getElementById(id).innerHTML = html;
}

async function loadLog() {
  const log = document.getElementById("log");
  const entries = [];
  for (let n = 1; ; n++) {
    const [prompt, answer] = await Promise.all([
      fetchText(`${CONTENT_DIR}/User_Prompt_${n}.md`),
      fetchText(`${CONTENT_DIR}/Agent_Answer_${n}.md`),
    ]);
    if (prompt === null) break;
    const article = document.createElement("article");
    article.className = "entry";
    article.id = `entry${n}`;
    article.innerHTML = `<p class="entry__index">Entry ${n}</p>`;
    article.append(messageDiv("user", "User prompt", prompt));
    if (answer !== null) article.append(messageDiv("agent", "Agent answer", answer));
    entries.push(article);
  }
  log.replaceChildren(...(entries.length ? entries : [Object.assign(document.createElement("p"), { className: "log__status", textContent: "No log entries yet." })]));
}

loadPartial("header", "partials/header.html");
loadPartial("footer", "partials/footer.html");
loadLog();
