"use strict";

const LOCAL_API = "";
let loadedStories = [];
let currentMode = "keyword";
let currentSourceFilter = "";
let isLiveMode = false;
const FEED_LABELS = { topstories: "Top", newstories: "New", beststories: "Best", askstories: "Ask", showstories: "Show" };
const currentFeed = { name: "topstories" };
const visited = new Set(JSON.parse(localStorage.getItem("hn_visited") || "[]"));

const listContainer = document.getElementById("list");
const updatedEl     = document.getElementById("updated");
const statusEl      = document.getElementById("backend-status");
const searchInput   = document.getElementById("search");
const searchContainer = document.getElementById("search-container");
const summarizeContainer = document.getElementById("summarize-container");
const summarizeUrlInput = document.getElementById("summarize-url");
const feedButtons   = document.querySelectorAll(".toolbar button[data-feed]");
const sourceFilterButtons = document.querySelectorAll("#source-filters button");
const reloadBtn     = document.getElementById("reload");
const digestBtn     = document.getElementById("digest");
const btnKeyword    = document.getElementById("mode-keyword");
const btnSemantic   = document.getElementById("mode-semantic");
const btnAsk        = document.getElementById("mode-ask");
const btnAnalytics  = document.getElementById("mode-analytics");
const shortcutsEl   = document.getElementById("shortcuts");
const toggleLiveBtn = document.getElementById("toggle-live");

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
    const title = el("div", { style: `width: ${50 + Math.random() * 40}%; height: 20px; background: var(--border); border-radius: 4px; margin-bottom: 10px;` });
    const meta = el("div", { style: "width: 35%; height: 14px; background: var(--border); border-radius: 4px;" });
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
    const sourceNames = { hn: "Hacker News", lobsters: "Lobsters" };
    const badge = el("span", { class: `source-badge ${story.source}` }, sourceNames[story.source] || story.source);
    titleRow.appendChild(badge);
  }

  const url = story.url || `https://news.ycombinator.com/item?id=${story.id.split(':')[1]}`;
  const titleLink = el("a", { class: "title", href: url, target: "_blank" }, story.title);
  titleLink.addEventListener("click", () => markVisited(story.id));
  titleRow.appendChild(titleLink);

  if (story.url) {
    const domain = getDomain(story.url);
    if (domain) titleRow.appendChild(el("span", { class: "domain" }, `(${domain})`));
  }
  wrap.appendChild(titleRow);

  const meta = el("div", { class: "meta" });
  if (story.score !== undefined) meta.appendChild(el("span", { class: "score" }, plural(story.score || 0, "points")));
  meta.appendChild(el("span", {}, `by ${story.by || "unknown"}`));
  if (story.descendants) meta.appendChild(el("span", {}, plural(story.descendants, "comments")));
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
    snip.appendChild(el("span", { class: "label" }, `Top comment by ${c.by || 'anon'}: `));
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

  if (isLiveMode) {
    updatedEl.textContent = "Live Feed Active";
    updatedEl.style.color = "var(--accent)";
  } else {
    updatedEl.textContent = `Updated ${new Date().toLocaleTimeString()} · ${FEED_LABELS[currentFeed.name] || currentFeed.name}`;
    updatedEl.style.color = "";
  }
}

async function runAskStreaming(query) {
  renderLoading("Thinking…");
  const answerBox = el("div", { class: "ai-answer" });
  const answerBody = el("div", { style: "white-space: pre-wrap;" });
  const cursor = el("span", { class: "cursor" });
  answerBody.appendChild(cursor);
  answerBox.appendChild(el("strong", {}, "AI Assistant"));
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
    listContainer.appendChild(el("h3", { style: "font-size:0.95rem;margin:24px 0 12px;color:var(--muted);text-transform:uppercase;letter-spacing:0.5px;" }, `Sources`));
    sources.forEach((s, i) => listContainer.appendChild(renderStory(s, i + 1)));
  }
  updatedEl.textContent = `Generated at ${new Date().toLocaleTimeString()}`;
  updatedEl.style.color = "";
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
    updatedEl.style.color = "";
  } catch (err) { renderError(err.message); }
}

// ---------- Analytics Mode ----------
let analyticsLimit = 15;
let analyticsSource = "";
let sourceChartInstance = null;
let authorChartInstance = null;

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
      <div style="padding: 24px;">
        <h2 style="margin-bottom: 24px; font-size: 1.1rem; letter-spacing: -0.02em;">Data Warehouse Insights</h2>

        <div class="dashboard-grid">
          <div class="chart-card">
            <h3>Stories by Source</h3>
            <canvas id="sourceChart"></canvas>
          </div>
          <div class="chart-card">
            <h3>Top Authors by Score</h3>
            <canvas id="authorChart"></canvas>
          </div>
        </div>

        <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 16px;">
          <h3 style="font-size: 0.9rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; margin: 0;">Data Explorer</h3>

          <div style="display: flex; gap: 8px;">
            <select id="analytics-source-filter" class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem;">
              <option value="" ${analyticsSource === "" ? "selected" : ""}>All Sources</option>
              <option value="hn" ${analyticsSource === "hn" ? "selected" : ""}>Hacker News</option>
              <option value="lobsters" ${analyticsSource === "lobsters" ? "selected" : ""}>Lobsters</option>
            </select>

            <select id="analytics-limit" class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem;">
              <option value="10" ${analyticsLimit === 10 ? "selected" : ""}>Show 10</option>
              <option value="15" ${analyticsLimit === 15 ? "selected" : ""}>Show 15</option>
              <option value="30" ${analyticsLimit === 30 ? "selected" : ""}>Show 30</option>
              <option value="50" ${analyticsLimit === 50 ? "selected" : ""}>Show 50</option>
            </select>
          </div>
        </div>

        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Source</th>
                <th>Title</th>
                <th>Author</th>
                <th style="text-align: right;">Score</th>
                <th style="text-align: right;">Comments</th>
              </tr>
            </thead>
            <tbody>
              ${data.recent_facts.length === 0 ? '<tr><td colspan="6" style="text-align:center; padding: 24px; color: var(--muted);">No data found.</td></tr>' : ''}
              ${data.recent_facts.map(f => `
                <tr>
                  <td style="color: var(--muted);">${f.year}-${String(f.month).padStart(2, '0')}-${String(f.day).padStart(2, '0')}</td>
                  <td><span class="source-badge ${f.source_name}">${f.source_name === 'hn' ? 'HN' : 'Lobsters'}</span></td>
                  <td style="font-weight: 500;">${f.title}</td>
                  <td style="color: var(--muted);">${f.username}</td>
                  <td style="text-align: right; font-weight: 600; color: var(--accent);">${f.score}</td>
                  <td style="text-align: right; color: var(--muted);">${f.num_comments}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;

    document.getElementById("analytics-source-filter").addEventListener("change", (e) => {
      analyticsSource = e.target.value;
      loadAnalytics();
    });
    document.getElementById("analytics-limit").addEventListener("change", (e) => {
      analyticsLimit = parseInt(e.target.value);
      loadAnalytics();
    });

    if (sourceChartInstance) sourceChartInstance.destroy();
    if (authorChartInstance) authorChartInstance.destroy();

    Chart.defaults.color = getComputedStyle(document.body).getPropertyValue('--muted').trim();
    Chart.defaults.font.family = "'Inter', sans-serif";

    sourceChartInstance = new Chart(document.getElementById('sourceChart'), {
      type: 'doughnut',
      data: {
        labels: data.sources.map(s => s.source_name === 'hn' ? 'Hacker News' : 'Lobsters'),
        datasets: [{
          data: data.sources.map(s => s.count),
          backgroundColor: ['#ff6600', '#d33636'],
          borderWidth: 0
        }]
      },
      options: { cutout: '70%', plugins: { legend: { position: 'bottom' } } }
    });

    authorChartInstance = new Chart(document.getElementById('authorChart'), {
      type: 'bar',
      data: {
        labels: data.top_authors.map(a => a.username),
        datasets: [{ label: 'Total Score', data: data.top_authors.map(a => a.total_score), backgroundColor: '#3b82f6', borderRadius: 4 }]
      },
      options: { indexAxis: 'y', plugins: { legend: { display: false } } }
    });

  } catch (err) { renderError(err.message); }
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
    summarizeContainer.style.display = "none";
    loadAnalytics();
  } else if (mode === "ask") {
    searchContainer.style.display = "flex";
    summarizeContainer.style.display = "flex";
    searchInput.placeholder = "Ask a question about the ingested stories…";
    listContainer.innerHTML = "";
    listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, "Ask a question above, or paste an article URL to summarize it."));
    searchInput.focus();
  } else {
    searchContainer.style.display = "flex";
    summarizeContainer.style.display = "none";

    if (mode === "keyword") {
      searchInput.placeholder = "Filter loaded stories by title or author…";
      if (loadedStories.length > 0) {
        renderStories(loadedStories, { silentEmpty: true });
      }
    } else if (mode === "semantic") {
      searchInput.placeholder = "Search by meaning…";
      listContainer.innerHTML = "";
      listContainer.appendChild(el("div", { style: "padding:40px;text-align:center;color:var(--muted)" }, "Type a query and press Enter to search."));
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
    const endpoint = isLiveMode
      ? `${LOCAL_API}/live`
      : `${LOCAL_API}/stories?limit=50`;

    const res = await fetch(endpoint);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    let stories = await res.json();

    if (!isLiveMode) {
      if (feed === "beststories") {
        stories.sort((a, b) => (b.score || 0) - (a.score || 0));
      } else if (feed === "askstories") {
        stories = stories.filter(s => s.title.toLowerCase().startsWith("ask hn") || s.title.toLowerCase().startsWith("ask lobsters"));
      } else if (feed === "showstories") {
        stories = stories.filter(s => s.title.toLowerCase().startsWith("show hn") || s.title.toLowerCase().startsWith("show lobsters"));
      }
    }

    loadedStories = stories;
    renderStories(loadedStories);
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

toggleLiveBtn.addEventListener("click", () => {
  isLiveMode = !isLiveMode;
  toggleLiveBtn.setAttribute("aria-pressed", isLiveMode ? "true" : "false");
  loadStories("topstories");
});

reloadBtn.addEventListener("click", () => loadStories(currentFeed.name));
digestBtn.addEventListener("click", runDigest);
btnKeyword.addEventListener("click", () => setMode("keyword"));
btnSemantic.addEventListener("click", () => setMode("semantic"));
btnAsk.addEventListener("click", () => setMode("ask"));
btnAnalytics.addEventListener("click", () => setMode("analytics"));

// ---------- Summarize URL ----------
async function runSummarize(url) {
  if (!url) return;

  // Show the spinner immediately — fetching + parsing can take a few seconds
  renderLoading("Fetching and parsing document…");

  try {
    const res = await fetch(`${LOCAL_API}/summarize?url=${encodeURIComponent(url)}`);

    if (!res.ok) {
      // Surface the backend's error message (e.g. "Failed to parse PDF")
      let detail = `Server returned ${res.status}`;
      try {
        const errJson = await res.json();
        if (errJson.detail) detail = errJson.detail;
      } catch { /* response wasn't JSON */ }
      throw new Error(detail);
    }

    const answerBox = el("div", { class: "ai-answer" });
    const answerBody = el("div", { style: "white-space: pre-wrap;" });
    const cursor = el("span", { class: "cursor" });
    answerBody.appendChild(cursor);
    answerBox.appendChild(el("strong", {}, `Summary of: ${url}`));
    answerBox.appendChild(answerBody);

    listContainer.innerHTML = "";
    listContainer.appendChild(answerBox);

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
        if (evt.type === "token") {
          fullText += evt.data;
          cursor.remove();
          answerBody.textContent = fullText;
          answerBody.appendChild(cursor);
        } else if (evt.type === "error") {
          throw new Error(evt.data);
        }
      }
    }
    cursor.remove();
    answerBody.textContent = fullText || "(empty response)";
    updatedEl.textContent = `Summarized at ${new Date().toLocaleTimeString()}`;
    updatedEl.style.color = "";
  } catch (err) {
    renderError(err.message);
  }
}

document.getElementById("btn-summarize").addEventListener("click", () => {
  runSummarize(summarizeUrlInput.value.trim());
});

// Allow pressing Enter in the URL field
summarizeUrlInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    runSummarize(summarizeUrlInput.value.trim());
  }
});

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

// ---------- Init ----------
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
