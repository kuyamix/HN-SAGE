"use strict";

const LOCAL_API = ""; 
let loadedStories = [];
let currentMode = "keyword"; 
let currentSourceFilter = ""; 
const FEED_LABELS = { topstories: "Top", newstories: "New", beststories: "Best", askstories: "Ask", showstories: "Show" };
const currentFeed = { name: "topstories" };
const visited = new Set(JSON.parse(localStorage.getItem("hn_visited") || "[]"));

const listContainer = document.getElementById("list");
const updatedEl     = document.getElementById("updated");
const statusEl      = document.getElementById("backend-status");
const searchInput   = document.getElementById("search");
const searchContainer = document.getElementById("search-container");
const feedButtons   = document.querySelectorAll(".toolbar button[data-feed]");
const sourceFilterButtons = document.querySelectorAll("#source-filters button");
const reloadBtn     = document.getElementById("reload");
const digestBtn     = document.getElementById("digest");
const btnKeyword    = document.getElementById("mode-keyword");
const btnSemantic   = document.getElementById("mode-semantic");
const btnAsk        = document.getElementById("mode-ask");
const btnAnalytics  = document.getElementById("mode-analytics");
const shortcutsEl   = document.getElementById("shortcuts");

// ---------- Helpers ----------
function el(tag, attrs = {}, text = "") {
  const e = document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => {
    if (v !== undefined && v !== null) e.setAttribute(k, v);
  });
  if (text) e.textContent = text;
  return e;
}

function getDomain(url) {
  try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return ""; }
}

function timeAgo(unixSeconds) {
  if (!unixSeconds) return "";
  const diff = Math.floor(Date.now() / 1000) - unixSeconds;
  if (diff < 60) return "just now";
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return new Date(unixSeconds * 1000).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

function plural(n, word) { return `${n} ${word}${n === 1 ? "" : "s"}`; }

function markVisited(id) {
  if (!id) return;
  visited.add(id);
  localStorage.setItem("hn_visited", JSON.stringify([...visited]));
}

// ---------- URL persistence ----------
function syncURL() {
  const params = new URLSearchParams(location.search);
  params.set("feed", currentFeed.name);
  params.set("mode", currentMode);
  if (currentSourceFilter) params.set("source", currentSourceFilter);
  else params.delete("source");
  history.replaceState(null, "", "?" + params.toString());
}

function readURL() {
  const params = new URLSearchParams(location.search);
  const feed = params.get("feed");
  const mode = params.get("mode");
  const source = params.get("source");
  if (feed && FEED_LABELS[feed]) currentFeed.name = feed;
  if (mode && ["keyword", "semantic", "ask", "analytics"].includes(mode)) currentMode = mode;
  if (source) currentSourceFilter = source;
}

// ---------- Backend health ----------
async function checkBackend() {
  try {
    const res = await fetch(`${LOCAL_API}/health`);
    if (!res.ok) throw new Error();
    const h = await res.json();
    statusEl.textContent = `Backend ok · ${h.story_rows} stories · ${h.llm_model}`;
    statusEl.style.color = "var(--muted)";
  } catch (err) {
    statusEl.textContent = "Backend offline — check console";
    statusEl.style.color = "var(--error-text)";
  }
}

// ---------- Rendering ----------
function renderSkeleton() {
  listContainer.innerHTML = "";
  for (let i = 0; i < 5; i++) {
    const row = el("div", { class: "story" });
    const title = el("div", { class: "skeleton", style: `width: ${50 + Math.random() * 40}%` });
    const meta = el("div", { class: "skeleton", style: "width: 35%; margin-top: 10px;" });
    row.appendChild(title); row.appendChild(meta);
    listContainer.appendChild(row);
  }
}

function renderLoading(msg) {
  listContainer.innerHTML = "";
  const wrap = el("div", { class: "loading-state" });
  wrap.appendChild(el("div", { class: "spinner" }));
  wrap.appendChild(el("span", {}, msg));
  listContainer.appendChild(wrap);
}

function renderError(message) {
  listContainer.innerHTML = "";
  const box = el("div", { class: "error" });
  box.appendChild(el("p", { style: "margin:0;font-weight:600" }, "Error"));
  box.appendChild(el("p", { style: "margin:6px 0 0;font-size:0.9rem" }, message));
  listContainer.appendChild(box);
}

function renderStory(story, rank) {
  const wrap = el("article", { class: "story" });
  if (visited.has(story.id)) wrap.classList.add("visited");

  const titleRow = el("div", { class: "title-row" });
  if (rank) titleRow.appendChild(el("span", { class: "rank" }, `${rank}.`));

  if (story.similarity !== undefined) {
    titleRow.appendChild(el("span", { class: "sim-badge" }, story.similarity.toFixed(2)));
  }

  if (story.source) {
    const sourceNames = { hn: "📰 HN", lobsters: "🦞 Lobsters" };
    const badge = el("span", { class: `source-badge ${story.source}` }, sourceNames[story.source] || story.source);
    titleRow.appendChild(badge);
  }

  const url = story.url || `https://news.ycombinator.com/item?id=${story.id}`;
  const titleLink = el("a", { class: "title", href: url, target: "_blank" }, story.title);
  titleLink.addEventListener("click", () => markVisited(story.id));
  titleRow.appendChild(titleLink);

  if (story.url) {
    const domain = getDomain(story.url);
    if (domain) titleRow.appendChild(el("span", { class: "domain" }, `(${domain})`));
  }
  wrap.appendChild(titleRow);

  const meta = el("div", { class: "meta" });
  if (story.score !== undefined) meta.appendChild(el("span", { class: "score" }, plural(story.score || 0, "point")));
  meta.appendChild(el("span", {}, `by ${story.by || "unknown"}`));
  if (story.descendants) meta.appendChild(el("span", {}, plural(story.descendants, "comment")));
  if (story.time) meta.appendChild(el("span", {}, timeAgo(story.time)));
  wrap.appendChild(meta);

  if (story.text) {
    const snip = el("div", { class: "snippet" });
    snip.appendChild(el("span", { class: "label" }, "Self-text: "));
    snip.appendChild(document.createTextNode(story.text.slice(0, 200) + (story.text.length > 200 ? "…" : "")));
    wrap.appendChild(snip);
  }

  if (story.comments && story.comments.length > 0) {
    const c = story.comments[0];
    const snip = el("div", { class: "snippet" });
    snip.appendChild(el("span", { class: "label" }, `💬 ${c.by || 'anon'}: `));
    snip.appendChild(document.createTextNode(c.text.slice(0, 200) + (c.text.length > 200 ? "…" : "")));
    wrap.appendChild(snip);
  }

  return wrap;
}

function renderStories(stories, opts = {}) {
  const filtered = currentSourceFilter 
    ? stories.filter(s => (s.source || "hn") === currentSourceFilter)
    : stories;

  listContainer.innerHTML = "";
  
  if (!filtered.length && !opts.silentEmpty) {
    listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, "No stories match the current source filter."));
    return;
  }
  
  const frag = document.createDocumentFragment();
  filtered.forEach((story, i) => frag.appendChild(renderStory(story, i + 1)));
  listContainer.appendChild(frag);
  updatedEl.textContent = `Updated ${new Date().toLocaleTimeString()} · ${FEED_LABELS[currentFeed.name] || currentFeed.name}`;
}

async function runAskStreaming(query) {
  renderLoading("Thinking locally…");
  const answerBox = el("div", { class: "ai-answer" });
  const answerBody = el("div", { style: "white-space: pre-wrap;" });
  const cursor = el("span", { class: "cursor" });
  answerBody.appendChild(cursor);
  answerBox.appendChild(el("strong", {}, "🤖 AI Answer"));
  answerBox.appendChild(answerBody);

  listContainer.innerHTML = "";
  listContainer.appendChild(answerBox);

  let sources = [];
  try {
    const res = await fetch(`${LOCAL_API}/ask/stream?q=${encodeURIComponent(query)}`);
    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let fullText = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop();
      for (const line of lines) {
        if (!line.trim()) continue;
        const evt = JSON.parse(line);
        if (evt.type === "sources") sources = evt.data;
        else if (evt.type === "token") {
          fullText += evt.data;
          cursor.remove();
          answerBody.textContent = fullText;
          answerBody.appendChild(cursor);
        } else if (evt.type === "error") throw new Error(evt.data);
      }
    }
    cursor.remove();
    answerBody.textContent = fullText || "(empty response)";
  } catch (err) {
    cursor.remove();
    answerBody.textContent = `Error: ${err.message}`;
    answerBody.style.color = "var(--error-text)";
  }

  if (sources.length) {
    listContainer.appendChild(el("h3", { style: "font-size:0.95rem;margin:16px 0 8px;color:var(--muted)" }, `Sources (${sources.length}):`));
    sources.forEach((s, i) => listContainer.appendChild(renderStory(s, i + 1)));
  }
  updatedEl.textContent = `AI generated at ${new Date().toLocaleTimeString()}`;
}

function applyFilter() {
  const q = searchInput.value.toLowerCase().trim();
  const filtered = q ? loadedStories.filter(s => (s.title || "").toLowerCase().includes(q) || (s.by || "").toLowerCase().includes(q)) : loadedStories;
  if (!filtered.length) {
    listContainer.innerHTML = "";
    listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, `No stories match "${searchInput.value}".`));
    return;
  }
  renderStories(filtered, { silentEmpty: true });
}

async function runSemantic(q) {
  renderLoading("Searching by meaning…");
  try {
    const res = await fetch(`${LOCAL_API}/search?q=${encodeURIComponent(q)}&k=10`);
    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    const hits = await res.json();
    if (!hits.length) {
      listContainer.innerHTML = "";
      listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, "No matches in the local index."));
      return;
    }
    renderStories(hits);
    updatedEl.textContent = `Semantic search · ${hits.length} results`;
  } catch (err) { renderError(err.message); }
}

// ---------- Analytics Mode ----------
let analyticsLimit = 15;
let analyticsSource = "";

async function loadAnalytics() {
  renderLoading("Loading Analytics...");
  
  try {
    const url = new URL(`${window.location.origin}/analytics`);
    url.searchParams.append("limit", analyticsLimit);
    if (analyticsSource) url.searchParams.append("source", analyticsSource);

    const res = await fetch(url.toString());
    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    const data = await res.json();
    
    listContainer.innerHTML = `
      <div style="padding: 20px;">
        <h2 style="margin-bottom: 20px;">📊 Data Warehouse Insights</h2>
        
        <!-- Charts -->
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 30px;">
          <div style="background: var(--card-bg); padding: 15px; border-radius: 8px; border: 1px solid var(--border);">
            <h3 style="font-size: 1rem; margin-bottom: 15px;">Stories by Source</h3>
            <canvas id="sourceChart"></canvas>
          </div>
          <div style="background: var(--card-bg); padding: 15px; border-radius: 8px; border: 1px solid var(--border);">
            <h3 style="font-size: 1rem; margin-bottom: 15px;">Top Authors by Score</h3>
            <canvas id="authorChart"></canvas>
          </div>
        </div>

        <!-- Data Explorer -->
        <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 15px;">
          <h3>🗄️ Data Explorer (Star Schema)</h3>
          
          <!-- Controls -->
          <div style="display: flex; gap: 10px;">
            <select id="analytics-source-filter" style="padding: 6px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg); color: var(--text);">
              <option value="" ${analyticsSource === "" ? "selected" : ""}>All Sources</option>
              <option value="hn" ${analyticsSource === "hn" ? "selected" : ""}>Hacker News</option>
              <option value="lobsters" ${analyticsSource === "lobsters" ? "selected" : ""}>Lobsters</option>
            </select>
            
            <select id="analytics-limit" style="padding: 6px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg); color: var(--text);">
              <option value="10" ${analyticsLimit === 10 ? "selected" : ""}>Show 10</option>
              <option value="15" ${analyticsLimit === 15 ? "selected" : ""}>Show 15</option>
              <option value="30" ${analyticsLimit === 30 ? "selected" : ""}>Show 30</option>
              <option value="50" ${analyticsLimit === 50 ? "selected" : ""}>Show 50</option>
            </select>
          </div>
        </div>

        <div style="overflow-x: auto; background: var(--card-bg); border-radius: 8px; border: 1px solid var(--border);">
          <table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.85rem;">
            <thead>
              <tr style="background: var(--bg); border-bottom: 1px solid var(--border);">
                <th style="padding: 12px;">Date</th>
                <th style="padding: 12px;">Source</th>
                <th style="padding: 12px;">Title</th>
                <th style="padding: 12px;">Author</th>
                <th style="padding: 12px; text-align: right;">Score</th>
                <th style="padding: 12px; text-align: right;">Comments</th>
              </tr>
            </thead>
            <tbody>
              ${data.recent_facts.length === 0 ? '<tr><td colspan="6" style="text-align:center; padding: 20px;">No data found.</td></tr>' : ''}
              ${data.recent_facts.map(f => `
                <tr style="border-bottom: 1px solid var(--border);">
                  <td style="padding: 10px; color: var(--muted);">${f.year}-${String(f.month).padStart(2, '0')}-${String(f.day).padStart(2, '0')}</td>
                  <td style="padding: 10px;">
                    <span class="source-badge ${f.source_name}">${f.source_name.toUpperCase()}</span>
                  </td>
                  <td style="padding: 10px; font-weight: 500;">${f.title}</td>
                  <td style="padding: 10px; color: var(--muted);">${f.username}</td>
                  <td style="padding: 10px; text-align: right; font-weight: bold; color: var(--accent);">${f.score}</td>
                  <td style="padding: 10px; text-align: right; color: var(--muted);">${f.num_comments}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;

    // Wire up the controls to reload the table without reloading the charts
    document.getElementById("analytics-source-filter").addEventListener("change", (e) => {
      analyticsSource = e.target.value;
      loadAnalytics();
    });
    
    document.getElementById("analytics-limit").addEventListener("change", (e) => {
      analyticsLimit = parseInt(e.target.value);
      loadAnalytics();
    });

    // Render Charts (only if they don't exist yet to prevent memory leaks)
    if (!window.sourceChartInstance) {
      window.sourceChartInstance = new Chart(document.getElementById('sourceChart'), {
        type: 'doughnut',
        data: {
          labels: data.sources.map(s => s.source_name.toUpperCase()),
          datasets: [{ data: data.sources.map(s => s.count), backgroundColor: ['#ff6600', '#d33636'] }]
        }
      });
      
      window.authorChartInstance = new Chart(document.getElementById('authorChart'), {
        type: 'bar',
        data: {
          labels: data.top_authors.map(a => a.username),
          datasets: [{ label: 'Total Score', data: data.top_authors.map(a => a.total_score), backgroundColor: '#3b82f6' }]
        },
        options: { indexAxis: 'y' }
      });
    }

  } catch (err) {
    renderError(err.message);
  }
}

function setMode(mode) {
  currentMode = mode;
  syncURL();
  
  btnKeyword.setAttribute("aria-pressed", mode === "keyword" ? "true" : "false");
  btnSemantic.setAttribute("aria-pressed", mode === "semantic" ? "true" : "false");
  btnAsk.setAttribute("aria-pressed", mode === "ask" ? "true" : "false");
  btnAnalytics.setAttribute("aria-pressed", mode === "analytics" ? "true" : "false");

  if (mode === "analytics") {
    searchContainer.style.display = "none";
    loadAnalytics();
  } else {
    searchContainer.style.display = "flex";
    if (mode === "keyword") {
      searchInput.placeholder = "Filter loaded stories by title or author…";
      renderStories(loadedStories, { silentEmpty: true });
    } else if (mode === "semantic") {
      searchInput.placeholder = "Search by meaning…";
      listContainer.innerHTML = "";
      listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, "Type a query and press Enter to search."));
    } else {
      searchInput.placeholder = "Ask a question…";
      listContainer.innerHTML = "";
      listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, "Type a question and press Enter."));
    }
    searchInput.focus();
  }
}

async function loadStories(feed) {
  if (currentMode === "analytics") setMode("keyword");
  currentFeed.name = feed;
  syncURL();
  feedButtons.forEach(b => b.setAttribute("aria-pressed", b.dataset.feed === feed ? "true" : "false"));
  renderSkeleton();

  try {
    const res = await fetch(`${LOCAL_API}/stories?limit=50`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    
    let stories = await res.json();
    
    if (feed === "beststories") {
      stories.sort((a, b) => (b.score || 0) - (a.score || 0));
    } else if (feed === "askstories") {
      stories = stories.filter(s => s.title.toLowerCase().startsWith("ask hn") || s.title.toLowerCase().startsWith("ask lobsters"));
    } else if (feed === "showstories") {
      stories = stories.filter(s => s.title.toLowerCase().startsWith("show hn") || s.title.toLowerCase().startsWith("show lobsters"));
    }

    loadedStories = stories;
    setMode(currentMode);
  } catch (err) {
    renderError(err.message);
  }
}

function runDigest() {
  setMode("ask");
  searchInput.value = "Summarize the most important themes in these stories in 3 short bullet points.";
  runAskStreaming(searchInput.value);
}

feedButtons.forEach(btn => btn.addEventListener("click", () => loadStories(btn.dataset.feed)));
  
sourceFilterButtons.forEach(btn => {
  btn.addEventListener("click", () => {
    currentSourceFilter = btn.dataset.source;
    sourceFilterButtons.forEach(b => b.setAttribute("aria-pressed", b.dataset.source === currentSourceFilter ? "true" : "false"));
    syncURL();
    if (currentMode === "semantic" && searchInput.value.trim()) runSemantic(searchInput.value.trim());
    else if (currentMode === "keyword") applyFilter();
  });
});

reloadBtn.addEventListener("click", () => loadStories(currentFeed.name));
digestBtn.addEventListener("click", runDigest);
btnKeyword.addEventListener("click", () => setMode("keyword"));
btnSemantic.addEventListener("click", () => setMode("semantic"));
btnAsk.addEventListener("click", () => setMode("ask"));
btnAnalytics.addEventListener("click", () => setMode("analytics"));

let debounce;
searchInput.addEventListener("input", () => {
  clearTimeout(debounce);
  debounce = setTimeout(() => { if (currentMode === "keyword") applyFilter(); }, 200);
});

searchInput.addEventListener("keydown", (e) => {
  if (e.key !== "Enter" || !searchInput.value.trim()) return;
  const q = searchInput.value.trim();
  if (currentMode === "semantic") runSemantic(q);
  else if (currentMode === "ask") runAskStreaming(q);
});

function toggleShortcuts(force) {
  const open = force !== undefined ? force : !shortcutsEl.classList.contains("open");
  shortcutsEl.classList.toggle("open", open);
}
shortcutsEl.addEventListener("click", (e) => { if (e.target === shortcutsEl) toggleShortcuts(false); });

document.addEventListener("keydown", e => {
  const tag = document.activeElement?.tagName;
  const inField = tag === "INPUT" || tag === "TEXTAREA" || document.activeElement?.isContentEditable;
  if (e.key === "Escape") {
    if (shortcutsEl.classList.contains("open")) { toggleShortcuts(false); return; }
    if (document.activeElement === searchInput) {
      searchInput.value = "";
      if (currentMode === "keyword") applyFilter();
    }
    return;
  }
  if (e.key === "?" && !inField) { e.preventDefault(); toggleShortcuts(); return; }
  if (inField) return;

  if (e.key === "r" && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); loadStories(currentFeed.name); }
  else if (e.key === "/") { e.preventDefault(); searchInput.focus(); }
  else if (e.key === "m") { const order = ["keyword", "semantic", "ask", "analytics"]; setMode(order[(order.indexOf(currentMode) + 1) % order.length]); }
  else if (e.key === "d") { runDigest(); }
  else if (["1","2","3","4","5"].includes(e.key)) { const feeds = ["topstories","newstories","beststories","askstories","showstories"]; loadStories(feeds[parseInt(e.key, 10) - 1]); }
});

// Init
readURL();
renderSkeleton();
checkBackend();
sourceFilterButtons.forEach(b => b.setAttribute("aria-pressed", b.dataset.source === currentSourceFilter ? "true" : "false"));
btnKeyword.setAttribute("aria-pressed", currentMode === "keyword" ? "true" : "false");
btnSemantic.setAttribute("aria-pressed", currentMode === "semantic" ? "true" : "false");
btnAsk.setAttribute("aria-pressed", currentMode === "ask" ? "true" : "false");
btnAnalytics.setAttribute("aria-pressed", currentMode === "analytics" ? "true" : "false");
if (currentMode === "analytics") setMode("analytics");
else loadStories(currentFeed.name);