if (typeof Plotly === "undefined") {
  document.querySelectorAll(".plot").forEach(el => el.textContent = "Plotly could not be loaded, so the charts cannot be drawn.");
  throw new Error("Plotly is missing");
}
const DATA = JSON.parse(document.getElementById("dashboard-data").textContent);
const $ = id => document.getElementById(id);
const P = DATA.provinces, M = DATA.months, R = DATA.rows, N = R.p.length;
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const REGIONS = ["all","central","north","northeast","east","south"];
const REGION_LABEL = {all: "All regions", central: "Central", north: "North", northeast: "Northeast", east: "East", south: "South"};
const YEARS = [...new Set(M.map(m => m.y))];
const state = {region: "central", province: "all", visitor: "all", year: DATA.fullYear};

const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const fmt = (v, d = 1) => v == null || !isFinite(v) ? "n/a" : v.toLocaleString("en-US", {maximumFractionDigits: d, minimumFractionDigits: d});
const rev = i => state.visitor === "thai" ? R.tr[i] : state.visitor === "foreign" ? R.fr[i] : (R.tr[i] || 0) + (R.fr[i] || 0);
const vis = i => state.visitor === "thai" ? R.tv[i] : state.visitor === "foreign" ? R.fv[i] : (R.tv[i] || 0) + (R.fv[i] || 0);
const inRegion = i => state.region === "all" || P[R.p[i]].region === state.region;
const inScope = i => inRegion(i) && (state.province === "all" || P[R.p[i]].name === state.province);
const maxMonth = y => Math.max(...M.filter(m => m.y === y).map(m => m.m));
const mean = a => a.length ? a.reduce((s, v) => s + v, 0) / a.length : null;

function populate() {
  $("f-region").innerHTML = REGIONS.map(r => `<option value="${r}">${REGION_LABEL[r]}</option>`).join("");
  $("f-year").innerHTML = YEARS.slice().reverse().map(y => `<option value="${y}">${y}${maxMonth(y) < 12 ? " (Jan to " + MONTHS[maxMonth(y) - 1] + ")" : ""}</option>`).join("");
  $("f-region").value = state.region; $("f-year").value = state.year;
  provinceOptions();
}
function provinceOptions() {
  const list = P.filter(p => state.region === "all" || p.region === state.region).map(p => p.name);
  if (!list.includes(state.province)) state.province = "all";
  $("f-province").innerHTML = `<option value="all">All provinces</option>` + list.map(n => `<option>${n}</option>`).join("");
  $("f-province").value = state.province;
}

function layout(extra = {}) {
  const ink2 = css("--ink-2");
  return Object.assign({
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: {family: "system-ui, -apple-system, Segoe UI, sans-serif", color: ink2, size: 12},
    margin: {l: 56, r: 16, t: 8, b: 40}, hovermode: "closest",
    hoverlabel: {bgcolor: css("--surface"), bordercolor: css("--axis"), font: {color: css("--ink")}},
    xaxis: {gridcolor: css("--grid"), linecolor: css("--axis"), zerolinecolor: css("--axis"), automargin: true},
    yaxis: {gridcolor: css("--grid"), linecolor: css("--axis"), zerolinecolor: css("--axis"), automargin: true},
    legend: {orientation: "h", y: 1.12, x: 0, font: {color: ink2}},
    bargap: 0.25,
  }, extra);
}
const CONFIG = {displaylogo: false, responsive: true, modeBarButtonsToRemove: ["lasso2d", "select2d"]};
const draw = (id, traces, extra) => Plotly.react(id, traces, layout(extra), CONFIG);

// Revenue and visitors of province i for year y, months 1..upTo.
function provinceYear(y, upTo) {
  const out = {};
  for (let i = 0; i < N; i++) {
    const m = M[R.t[i]];
    if (m.y !== y || m.m > upTo || !inRegion(i)) continue;
    const name = P[R.p[i]].name;
    const o = out[name] || (out[name] = {rev: 0, vis: 0, foreign: 0, total: 0, occ: []});
    o.rev += rev(i) || 0; o.vis += vis(i) || 0;
    o.foreign += R.fr[i] || 0; o.total += (R.tr[i] || 0) + (R.fr[i] || 0);
    if (R.occ[i] != null) o.occ.push(R.occ[i]);
  }
  return out;
}

function kpis() {
  const upTo = maxMonth(state.year);
  const cur = provinceYear(state.year, upTo), prev = provinceYear(state.year - 1, upTo);
  const pick = obj => Object.entries(obj).filter(([n]) => state.province === "all" || n === state.province).map(([, v]) => v);
  const c = pick(cur), p = pick(prev);
  const sum = (a, k) => a.reduce((s, v) => s + v[k], 0);
  const revenue = sum(c, "rev"), revenuePrev = sum(p, "rev");
  const growth = revenuePrev ? 100 * (revenue / revenuePrev - 1) : null;
  const occ = mean(c.flatMap(v => v.occ));
  const share = sum(c, "total") ? 100 * sum(c, "foreign") / sum(c, "total") : null;
  const scope = state.province === "all" ? REGION_LABEL[state.region] : state.province;
  const period = upTo < 12 ? `Jan to ${MONTHS[upTo - 1]} ${state.year}` : `${state.year}`;
  const tiles = [
    ["Revenue", `${fmt(revenue / 1000, 1)}<span class="unit">bn baht</span>`, `${scope}, ${period}`],
    ["Revenue growth", growth == null ? "n/a" : `${growth >= 0 ? "▲" : "▼"} ${fmt(Math.abs(growth), 1)}%`, `vs the same months of ${state.year - 1}`, growth == null ? "" : growth >= 0 ? "up" : "down"],
    ["Visitors", `${fmt(sum(c, "vis") / 1e6, 2)}<span class="unit">million</span>`, state.visitor === "all" ? "Thai and foreign" : state.visitor === "thai" ? "Thai visitors" : "Foreign visitors"],
    ["Hotel occupancy", `${fmt(occ, 1)}%`, "average of province months"],
    ["Foreign share of revenue", `${fmt(share, 1)}%`, "foreign revenue / total revenue"],
  ];
  $("kpis").innerHTML = tiles.map(([l, v, n, cls]) =>
    `<div class="card kpi"><div class="label">${l}</div><div class="value ${cls || ""}">${v}</div><div class="note">${n}</div></div>`).join("");
  return {cur, prev, upTo, period};
}

function provinceCharts({cur, prev, upTo, period}) {
  const rows = Object.entries(cur).map(([n, v]) => ({name: n, rev: v.rev, vis: v.vis, occ: mean(v.occ),
    growth: prev[n] && prev[n].rev ? 100 * (v.rev / prev[n].rev - 1) : null})).sort((a, b) => b.rev - a.rev);
  const top = rows.slice(0, 15).reverse();
  const sel = n => state.province === "all" || n === state.province;
  $("c1-sub").textContent = `Q1 · billion baht, ${period}, top ${Math.min(15, rows.length)} of ${rows.length} provinces`;
  draw("c1", [{type: "bar", orientation: "h", y: top.map(r => r.name), x: top.map(r => r.rev / 1000),
    marker: {color: top.map(r => sel(r.name) ? css("--s1") : css("--bar-muted")), line: {color: css("--surface"), width: 2}},
    text: top.map(r => fmt(r.rev / 1000, 1)), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "<b>%{y}</b><br>Revenue %{x:,.2f} bn baht<extra></extra>"}],
    {xaxis: {...layout().xaxis, title: {text: "billion baht"}}, margin: {l: 120, r: 40, t: 8, b: 40}});

  const g = rows.filter(r => r.growth != null).sort((a, b) => b.growth - a.growth).slice(0, 15).reverse();
  $("c2-sub").textContent = `Q1 · % change of ${period} over the same months of ${state.year - 1}, top ${g.length} by growth`;
  draw("c2", [{type: "bar", orientation: "h", y: g.map(r => r.name), x: g.map(r => r.growth),
    marker: {color: g.map(r => !sel(r.name) ? css("--bar-muted") : r.growth >= 0 ? css("--s1") : css("--down")), line: {color: css("--surface"), width: 2}},
    text: g.map(r => (r.growth >= 0 ? "+" : "") + fmt(r.growth, 1) + "%"), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "<b>%{y}</b><br>Growth %{x:+.1f}%<extra></extra>"}],
    {xaxis: {...layout().xaxis, title: {text: "% growth"}, ticksuffix: "%"}, margin: {l: 120, r: 48, t: 8, b: 40}});

  $("table").innerHTML = `<thead><tr><th>Province</th><th>Revenue (m baht)</th><th>Growth (%)</th><th>Visitors</th><th>Occupancy (%)</th></tr></thead><tbody>` +
    rows.map(r => `<tr><td>${r.name}</td><td>${fmt(r.rev, 0)}</td><td>${fmt(r.growth, 1)}</td><td>${fmt(r.vis, 0)}</td><td>${fmt(r.occ, 1)}</td></tr>`).join("") + `</tbody>`;
}

function trendChart() {
  const n = M.length, thai = new Array(n).fill(0), foreign = new Array(n).fill(0);
  for (let i = 0; i < N; i++) if (inScope(i)) { thai[R.t[i]] += R.tr[i] || 0; foreign[R.t[i]] += R.fr[i] || 0; }
  const x = M.map(m => `${m.y}-${String(m.m).padStart(2, "0")}-01`);
  const line = (name, y, color) => ({type: "scatter", mode: "lines", name, x, y, line: {color, width: 2},
    hovertemplate: `${name}: %{y:,.0f} m baht<extra></extra>`});
  const traces = [];
  if (state.visitor !== "foreign") traces.push(line("Thai visitors", thai, css("--s1")));
  if (state.visitor !== "thai") traces.push(line("Foreign visitors", foreign, css("--s2")));
  const covid = M.filter(m => m.covid === "during");
  const first = covid[0], last = covid[covid.length - 1];
  draw("c3", traces, {hovermode: "x unified", showlegend: traces.length > 1,
    xaxis: {...layout().xaxis, type: "date", hoverformat: "%b %Y"}, yaxis: {...layout().yaxis, title: {text: "million baht"}, rangemode: "tozero"},
    shapes: first ? [{type: "rect", xref: "x", yref: "paper", x0: `${first.y}-${String(first.m).padStart(2, "0")}-01`,
      x1: `${last.y}-${String(last.m).padStart(2, "0")}-28`, y0: 0, y1: 1, fillcolor: css("--shade"), line: {width: 0}, layer: "below"}] : []});
}

function heatmap() {
  const cells = {};
  for (let i = 0; i < N; i++) {
    if (!inScope(i) || R.occ[i] == null) continue;
    const m = M[R.t[i]], k = `${m.y}-${m.m}`;
    (cells[k] = cells[k] || []).push(R.occ[i]);
  }
  const z = YEARS.map(y => MONTHS.map((_, j) => { const c = cells[`${y}-${j + 1}`]; return c ? +mean(c).toFixed(1) : null; }));
  const seq = css("--seq").split(",").map(s => s.trim());
  draw("c4", [{type: "heatmap", x: MONTHS, y: YEARS.map(String), z, xgap: 2, ygap: 2, hoverongaps: false,
    colorscale: seq.map((c, k) => [k / (seq.length - 1), c]), colorbar: {title: {text: "%", side: "right"}, thickness: 12, outlinewidth: 0},
    hovertemplate: "%{x} %{y}<br>Occupancy %{z:.1f}%<extra></extra>"}],
    {xaxis: {...layout().xaxis, showgrid: false}, yaxis: {...layout().yaxis, showgrid: false, autorange: "reversed", type: "category"}});
}

function seasonChart() {
  const order = ["winter", "summer", "rainy"], acc = {winter: [], summer: [], rainy: []};
  for (let i = 0; i < N; i++) {
    const m = M[R.t[i]];
    if (inScope(i) && m.covid !== "during" && R.occ[i] != null && acc[m.season]) acc[m.season].push(R.occ[i]);
  }
  const y = order.map(s => mean(acc[s]));
  draw("c5", [{type: "bar", x: ["Winter (Nov to Feb)", "Summer (Mar to May)", "Rainy (Jun to Oct)"], y,
    marker: {color: css("--s1"), line: {color: css("--surface"), width: 2}},
    text: y.map(v => fmt(v, 1) + "%"), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "%{x}<br>Occupancy %{y:.1f}%<br>%{customdata:,} province months<extra></extra>", customdata: order.map(s => acc[s].length)}],
    {yaxis: {...layout().yaxis, title: {text: "occupancy %"}, rangemode: "tozero"}});
}

function holidayChart() {
  const monthly = {};
  for (let i = 0; i < N; i++) {
    const m = M[R.t[i]];
    if (!inScope(i) || m.covid !== "after" || m.y < 2023) continue;
    const k = `${R.p[i]}|${m.y}`;
    (monthly[k] = monthly[k] || []).push({v: vis(i) || 0, lw: Math.min(m.lw, 2)});
  }
  const groups = [[], [], []];
  Object.values(monthly).forEach(list => {
    const avg = mean(list.map(r => r.v));
    if (avg > 0) list.forEach(r => groups[r.lw].push(100 * r.v / avg));
  });
  const y = groups.map(mean);
  draw("c6", [{type: "bar", x: ["No long weekend", "1 long weekend", "2 or more"], y,
    marker: {color: css("--s1"), line: {color: css("--surface"), width: 2}},
    text: y.map(v => fmt(v, 1)), textposition: "outside", cliponaxis: false, textfont: {color: css("--ink-2")},
    hovertemplate: "%{x}<br>Visitor index %{y:.1f}<br>%{customdata:,} province months<extra></extra>", customdata: groups.map(g => g.length)}],
    {yaxis: {...layout().yaxis, title: {text: "index (100 = average)"}, rangemode: "tozero"},
     shapes: [{type: "line", xref: "paper", x0: 0, x1: 1, y0: 100, y1: 100, line: {color: css("--axis"), width: 1, dash: "dot"}}]});
}

function secondaryChart() {
  const sums = {}, months = {};
  for (let i = 0; i < N; i++) {
    if (!inRegion(i) || P[R.p[i]].bkk) continue;
    const y = M[R.t[i]].y, k = `${R.sec[i]}|${y}`;
    sums[k] = (sums[k] || 0) + (rev(i) || 0);
    months[y] = maxMonth(y);
  }
  const series = sec => {
    const base = sums[`${sec}|${YEARS[0]}`] / months[YEARS[0]];
    return YEARS.map(y => sums[`${sec}|${y}`] != null && base ? +(100 * sums[`${sec}|${y}`] / months[y] / base).toFixed(1) : null);
  };
  const x = YEARS.map(String);
  const line = (name, sec, color) => ({type: "scatter", mode: "lines+markers", name, x, y: series(sec),
    line: {color, width: 2}, marker: {size: 8, color, line: {color: css("--surface"), width: 2}},
    hovertemplate: `${name}: %{y:.1f}<extra></extra>`});
  draw("c7", [line("Secondary provinces", 1, css("--s2")), line("Main provinces", 0, css("--s1"))],
    {hovermode: "x unified", xaxis: {...layout().xaxis, type: "category"}, yaxis: {...layout().yaxis, title: {text: "index (2019 = 100)"}, rangemode: "tozero"},
     shapes: [{type: "rect", xref: "x", yref: "paper", x0: x.indexOf("2024") - 0.4, x1: x.indexOf("2024") + 0.4, y0: 0, y1: 1,
       fillcolor: css("--shade"), line: {width: 0}, layer: "below"}]});
}

function render() {
  const ctx = kpis();
  provinceCharts(ctx); trendChart(); heatmap(); seasonChart(); holidayChart(); secondaryChart();
}

$("f-region").addEventListener("change", e => { state.region = e.target.value; provinceOptions(); render(); });
$("f-province").addEventListener("change", e => { state.province = e.target.value; render(); });
$("f-visitor").addEventListener("change", e => { state.visitor = e.target.value; render(); });
$("f-year").addEventListener("change", e => { state.year = +e.target.value; render(); });
$("theme").addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme
    ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.dataset.theme = dark ? "light" : "dark";
  render();
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
populate();
render();
