import { getSettings, saveSettings } from "./settings.js";
import { normalizeDomain } from "./domains.js";
import { SHORTS_PLATFORMS, normalizeShortsPlatforms } from "./shorts_settings.js";

const sections = document.querySelectorAll("nav button[data-section]");
const panels = document.querySelectorAll("main section");

function showSection(name) {
  panels.forEach((p) => {
    p.classList.toggle("hidden", p.id !== `section-${name}`);
  });
  sections.forEach((b) => b.classList.toggle("active", b.dataset.section === name));
}

sections.forEach((b) => b.addEventListener("click", () => {
  showSection(b.dataset.section);
  if (b.dataset.section === "websites" && !window.__wbLoaded) { window.__wbLoaded = true; loadWebsites(); }
  if (b.dataset.section === "shorts") loadShorts();
}));

const openOpts = document.getElementById("openOptions");
if (openOpts) openOpts.addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html") });
});
const goOpts1 = document.getElementById("goOptions1");
if (goOpts1) goOpts1.addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html") });
});

const toast = document.getElementById("toast");
function showToast(text) {
  if (!toast) return;
  toast.textContent = text;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 1800);
}

function makeId() {
  return (crypto.randomUUID ? crypto.randomUUID() : `web-${Date.now()}-${Math.random().toString(36).slice(2)}`);
}

function entryHostname(e) {
  return (e && typeof e === "object") ? (e.hostname || "") : String(e || "");
}
function entryEnabled(e) {
  return e && typeof e === "object" ? e.enabled !== false : true;
}
function entrySub(e) {
  return e && typeof e === "object" ? e.includeSubdomains !== false : true;
}

async function persistSettings(patch) {
  await saveSettings(patch);
  try { await chrome.runtime.sendMessage({ type: "refreshRules" }); } catch (e) {}
}

// ---------- Keywords (existing) ----------

let keywords = [];

async function loadKeywords() {
  const settings = await getSettings();
  keywords = Array.isArray(settings.customKeywords) ? settings.customKeywords : [];
  renderKeywords();
}

function renderKeywords() {
  const tbody = document.getElementById("kwTable");
  if (!tbody) return;
  tbody.innerHTML = "";
  if (!keywords.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.textContent = "No custom keywords yet.";
    td.className = "muted";
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }
  keywords.forEach((entry, index) => {
    const tr = document.createElement("tr");
    const textTd = document.createElement("td");
    textTd.textContent = entry.text;
    const modeTd = document.createElement("td");
    modeTd.textContent = entry.matchMode;
    const scopesTd = document.createElement("td");
    scopesTd.textContent = (entry.scopes || []).join(", ");
    const enabledTd = document.createElement("td");
    const toggle = document.createElement("input");
    toggle.type = "checkbox";
    toggle.checked = entry.enabled !== false;
    toggle.addEventListener("change", async () => {
      keywords[index].enabled = toggle.checked;
      await persistKeywords();
      showToast("Saved");
    });
    enabledTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", async () => {
      const newText = prompt("Edit keyword", entry.text);
      if (newText === null) return;
      const trimmed = newText.trim();
      if (!trimmed) { showToast("Empty keyword"); return; }
      keywords[index].text = trimmed;
      await persistKeywords();
      renderKeywords();
      showToast("Updated");
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", async () => {
      keywords.splice(index, 1);
      await persistKeywords();
      renderKeywords();
      showToast("Deleted");
    });
    actionsTd.appendChild(editBtn);
    actionsTd.appendChild(delBtn);
    tr.appendChild(textTd);
    tr.appendChild(modeTd);
    tr.appendChild(scopesTd);
    tr.appendChild(enabledTd);
    tr.appendChild(actionsTd);
    tbody.appendChild(tr);
  });
}

async function persistKeywords() {
  await persistSettings({ customKeywords: keywords });
}

const kwAdd = document.getElementById("kwAdd");
if (kwAdd) kwAdd.addEventListener("click", async () => {
  const text = document.getElementById("kwText").value.trim();
  if (!text) { showToast("Enter a keyword"); return; }
  const mode = document.getElementById("kwMode").value;
  const scopes = Array.from(document.querySelectorAll(".kwScope:checked")).map((c) => c.value);
  if (!scopes.length) { showToast("Select at least one scope"); return; }
  const entry = {
    id: makeId(),
    text,
    enabled: true,
    scopes,
    matchMode: mode,
  };
  keywords.push(entry);
  document.getElementById("kwText").value = "";
  await persistKeywords();
  renderKeywords();
  showToast("Added");
});

// ---------- Websites ----------

let blockedSites = [];
let trustedSites = [];
let bulkPending = null;

function hostCoveredByTrusted(host, trusted) {
  const h = String(host || "");
  return (trusted || []).some((t) => {
    if (!t || t.enabled === false) return false;
    if (t.hostname === h) return true;
    return t.includeSubdomains !== false && h.endsWith(`.${t.hostname}`);
  });
}

function blockedHostsCoveredBy(host, includeSubdomains, blocked) {
  return (blocked || []).filter((b) => {
    if (!b || b.hostname === host) return true;
    return includeSubdomains && b.hostname.endsWith(`.${host}`);
  });
}

function updateTrustStatus() {
  const statusEl = document.getElementById("weStatus");
  if (!statusEl) return;
  const covered = blockedSites.filter((b) => b.enabled !== false && hostCoveredByTrusted(b.hostname, trustedSites));
  statusEl.textContent = covered.length
    ? `Conflict: ${covered.length} blocked website(s) are overridden by Trusted Exceptions (${covered.slice(0, 3).map((b) => b.hostname).join(", ")}${covered.length > 3 ? ", ..." : ""}). Allowlist has precedence; the block rule does not apply there.`
    : "";
}

async function loadWebsites() {
  const settings = await getSettings();
  blockedSites = Array.isArray(settings.customBlock) ? settings.customBlock.map(normalizeEntry).filter(Boolean) : [];
  trustedSites = Array.isArray(settings.allowList) ? settings.allowList.map(normalizeEntry).filter(Boolean) : [];
  renderWebsites();
  renderTrusted();
}

function normalizeEntry(item) {
  if (item && typeof item === "object" && !Array.isArray(item)) {
    const host = normalizeDomain(item.hostname || item.domain || item.host || "");
    if (!host) return null;
    return {
      id: item.id || makeId(),
      hostname: host,
      enabled: item.enabled !== false,
      includeSubdomains: item.includeSubdomains !== false,
      createdAt: Number(item.createdAt) || Date.now(),
    };
  }
  const host = normalizeDomain(item);
  if (!host) return null;
  return { id: makeId(), hostname: host, enabled: true, includeSubdomains: true, createdAt: Date.now() };
}

function filterList(list, search, statusFilter, scopeFilter) {
  const q = (search || "").toLowerCase();
  return list.filter((e) => {
    if (q && !e.hostname.toLowerCase().includes(q)) return false;
    if (statusFilter === "enabled" && !e.enabled) return false;
    if (statusFilter === "disabled" && e.enabled) return false;
    if (scopeFilter === "sub" && !e.includeSubdomains) return false;
    if (scopeFilter === "exact" && e.includeSubdomains) return false;
    return true;
  });
}

function renderWebsites() {
  const tbody = document.getElementById("wbTable");
  if (!tbody) return;
  tbody.innerHTML = "";
  const search = document.getElementById("wbSearch")?.value || "";
  const statusFilter = document.getElementById("wbFilter")?.value || "all";
  const scopeFilter = document.getElementById("wbScopeFilter")?.value || "all";
  const list = filterList(blockedSites, search, statusFilter, scopeFilter);
  if (!list.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 4;
    td.textContent = "No blocked websites yet.";
    td.className = "muted";
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }
  list.forEach((entry) => {
    const tr = document.createElement("tr");
    const hostTd = document.createElement("td");
    hostTd.textContent = entry.hostname;
    const scopeTd = document.createElement("td");
    scopeTd.textContent = entry.includeSubdomains ? "Host + subdomains" : "Exact host only";
    const statusTd = document.createElement("td");
    const toggle = document.createElement("input");
    toggle.type = "checkbox";
    toggle.checked = entry.enabled;
    toggle.addEventListener("change", async () => {
      const idx = blockedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) blockedSites[idx].enabled = toggle.checked;
      await persistWebsites();
      renderWebsites();
      showToast("Saved");
    });
    statusTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", async () => {
      const newHost = prompt("Edit hostname", entry.hostname);
      if (newHost === null) return;
      const host = normalizeDomain(newHost);
      if (!host) { showToast("Invalid domain"); return; }
      // conflict check
      if (hostCoveredByTrusted(host, trustedSites)) {
        const ok = confirm(`This host is covered by Trusted Exceptions. Allowlist has precedence and the block rule will not apply there. Save anyway?`);
        if (!ok) return;
      }
      const idx = blockedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) blockedSites[idx].hostname = host;
      await persistWebsites();
      renderWebsites();
      showToast("Updated");
    });
    const subBtn = document.createElement("button");
    subBtn.textContent = entry.includeSubdomains ? "Exact" : "Subdomains";
    subBtn.addEventListener("click", async () => {
      const idx = blockedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) blockedSites[idx].includeSubdomains = !blockedSites[idx].includeSubdomains;
      await persistWebsites();
      renderWebsites();
      showToast("Updated");
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", async () => {
      if (!confirm("Delete this blocked website?")) return;
      blockedSites = blockedSites.filter((e) => e.id !== entry.id);
      await persistWebsites();
      renderWebsites();
      showToast("Deleted");
    });
    actionsTd.appendChild(editBtn);
    actionsTd.appendChild(subBtn);
    actionsTd.appendChild(delBtn);
    tr.appendChild(hostTd);
    tr.appendChild(scopeTd);
    tr.appendChild(statusTd);
    tr.appendChild(actionsTd);
    tbody.appendChild(tr);
  });
  updateTrustStatus();
}

function renderTrusted() {
  const tbody = document.getElementById("weTable");
  if (!tbody) return;
  tbody.innerHTML = "";
  const search = document.getElementById("wbSearch")?.value || "";
  const statusFilter = document.getElementById("wbFilter")?.value || "all";
  const scopeFilter = document.getElementById("wbScopeFilter")?.value || "all";
  const list = filterList(trustedSites, search, statusFilter, scopeFilter);
  if (!list.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 4;
    td.textContent = "No trusted exceptions yet.";
    td.className = "muted";
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }
  list.forEach((entry) => {
    const tr = document.createElement("tr");
    const hostTd = document.createElement("td");
    hostTd.textContent = entry.hostname;
    const scopeTd = document.createElement("td");
    scopeTd.textContent = entry.includeSubdomains ? "Host + subdomains" : "Exact host only";
    const statusTd = document.createElement("td");
    const toggle = document.createElement("input");
    toggle.type = "checkbox";
    toggle.checked = entry.enabled;
    toggle.addEventListener("change", async () => {
      const idx = trustedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) {
        if (toggle.checked) {
          const ok = confirm("Adding a website to Trusted Exceptions may bypass PornGuard website rules, keyword checks and supported image/video scanning for that website and its selected subdomains. Enable?");
          if (!ok) { toggle.checked = false; return; }
        }
        trustedSites[idx].enabled = toggle.checked;
      }
      await persistTrusted();
      renderTrusted();
      showToast("Saved");
    });
    statusTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", async () => {
      const newHost = prompt("Edit hostname", entry.hostname);
      if (newHost === null) return;
      const host = normalizeDomain(newHost);
      if (!host) { showToast("Invalid domain"); return; }
      const idx = trustedSites.findIndex((e) => e.id === entry.id);
      const keepsSubdomains = idx >= 0 ? trustedSites[idx].includeSubdomains !== false : entry.includeSubdomains !== false;
      if (blockedHostsCoveredBy(host, keepsSubdomains, blockedSites).length) {
        const ok = confirm("This host or its subdomains are in Blocked Websites. Allowlist has precedence and the block rule is overridden. Save anyway?");
        if (!ok) return;
      }
      if (idx >= 0) trustedSites[idx].hostname = host;
      await persistTrusted();
      renderTrusted();
      showToast("Updated");
    });
    const subBtn = document.createElement("button");
    subBtn.textContent = entry.includeSubdomains ? "Exact" : "Subdomains";
    subBtn.addEventListener("click", async () => {
      const idx = trustedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) trustedSites[idx].includeSubdomains = !trustedSites[idx].includeSubdomains;
      await persistTrusted();
      renderTrusted();
      showToast("Updated");
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", async () => {
      if (!confirm("Delete this trusted exception?")) return;
      trustedSites = trustedSites.filter((e) => e.id !== entry.id);
      await persistTrusted();
      renderTrusted();
      showToast("Deleted");
    });
    actionsTd.appendChild(editBtn);
    actionsTd.appendChild(subBtn);
    actionsTd.appendChild(delBtn);
    tr.appendChild(hostTd);
    tr.appendChild(scopeTd);
    tr.appendChild(statusTd);
    tr.appendChild(actionsTd);
    tbody.appendChild(tr);
  });
  updateTrustStatus();
}

async function persistWebsites() {
  await persistSettings({ customBlock: blockedSites });
}

async function persistTrusted() {
  await persistSettings({ allowList: trustedSites });
}

const wbAdd = document.getElementById("wbAdd");
if (wbAdd) wbAdd.addEventListener("click", async () => {
  const host = normalizeDomain(document.getElementById("wbHost").value);
  if (!host) { showToast("Invalid domain"); return; }
  if (blockedSites.some((e) => e.hostname === host)) { showToast("Already in list"); return; }
  if (blockedSites.length >= 200) { showToast("200-entry limit reached"); return; }
  if (hostCoveredByTrusted(host, trustedSites)) {
    const ok = confirm("This host is covered by Trusted Exceptions. Allowlist has precedence and the block rule will not apply there. Add anyway?");
    if (!ok) return;
  }
  blockedSites.push({
    id: makeId(),
    hostname: host,
    enabled: true,
    includeSubdomains: document.getElementById("wbSub").checked,
    createdAt: Date.now(),
  });
  document.getElementById("wbHost").value = "";
  await persistWebsites();
  renderWebsites();
  showToast("Added");
});

const weAdd = document.getElementById("weAdd");
if (weAdd) weAdd.addEventListener("click", async () => {
  const host = normalizeDomain(document.getElementById("weHost").value);
  if (!host) { showToast("Invalid domain"); return; }
  if (trustedSites.some((e) => e.hostname === host)) { showToast("Already in list"); return; }
  if (trustedSites.length >= 200) { showToast("200-entry limit reached"); return; }
  const includeSub = document.getElementById("weSub").checked;
  if (blockedHostsCoveredBy(host, includeSub, blockedSites).length) {
    const ok = confirm("This host or its subdomains are in Blocked Websites. Allowlist has precedence and the block rule is overridden. Add anyway?");
    if (!ok) return;
  }
  const ok = confirm("Adding a website to Trusted Exceptions may bypass PornGuard website rules, keyword checks and supported image/video scanning for that website and its selected subdomains. Continue?");
  if (!ok) return;
  trustedSites.push({
    id: makeId(),
    hostname: host,
    enabled: true,
    includeSubdomains: includeSub,
    createdAt: Date.now(),
  });
  document.getElementById("weHost").value = "";
  await persistTrusted();
  renderTrusted();
  showToast("Added");
});

// search/filter listeners
["wbSearch", "wbFilter", "wbScopeFilter"].forEach((id) => {
  const el = document.getElementById(id);
  if (el) el.addEventListener("input", () => { renderWebsites(); renderTrusted(); });
  if (el) el.addEventListener("change", () => { renderWebsites(); renderTrusted(); });
});

// bulk import/export for blocked list (reuse simple domain import)
const wbImportBtn = document.getElementById("wbImportBtn");
if (wbImportBtn) wbImportBtn.addEventListener("click", () => {
  document.getElementById("wbImportFile").click();
});
const wbImportFile = document.getElementById("wbImportFile");
if (wbImportFile) wbImportFile.addEventListener("change", async () => {
  const file = wbImportFile.files?.[0];
  if (!file) return;
  const text = await file.text();
  document.getElementById("wbBulk").value = text;
});

const wbExportBtn = document.getElementById("wbExportBtn");
if (wbExportBtn) wbExportBtn.addEventListener("click", () => {
  const entries = blockedSites.map((e) => e.hostname);
  const blob = new Blob([entries.join("\n") + (entries.length ? "\n" : "")], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "blocked-websites.txt";
  a.click();
  URL.revokeObjectURL(url);
});

const wbBulkPreview = document.getElementById("wbBulkPreview");
if (wbBulkPreview) wbBulkPreview.addEventListener("click", () => {
  const lines = document.getElementById("wbBulk").value.split(/\r?\n/);
  let valid = 0, invalid = 0, dup = 0;
  const seen = new Set(blockedSites.map((e) => e.hostname));
  const newHosts = [];
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const host = normalizeDomain(line);
    if (!host) { invalid++; continue; }
    if (seen.has(host)) { dup++; continue; }
    seen.add(host);
    newHosts.push(host);
    valid++;
  }
  bulkPending = newHosts;
  document.getElementById("wbBulkOut").textContent =
    `Valid new: ${valid}\nDuplicates: ${dup}\nInvalid: ${invalid}`;
  document.getElementById("wbBulkApply").disabled = newHosts.length === 0;
});

const wbBulkApply = document.getElementById("wbBulkApply");
if (wbBulkApply) wbBulkApply.addEventListener("click", async () => {
  if (!bulkPending || !bulkPending.length) return;
  if (blockedSites.length + bulkPending.length > 200) {
    showToast("Import exceeds 200-entry limit");
    return;
  }
  for (const host of bulkPending) {
    blockedSites.push({ id: makeId(), hostname: host, enabled: true, includeSubdomains: true, createdAt: Date.now() });
  }
  bulkPending = null;
  document.getElementById("wbBulkApply").disabled = true;
  await persistWebsites();
  renderWebsites();
  showToast("Imported");
});

// ---------- Shorts & Reels ----------

let shortsSettings = null;

async function loadShorts() {
  shortsSettings = await getSettings();
  renderShorts();
}

function renderShorts() {
  const tbody = document.getElementById("shortsTable");
  if (!tbody || !shortsSettings) return;
  const master = shortsSettings.shorts !== false;
  const prefs = normalizeShortsPlatforms(shortsSettings.shortsPlatforms);
  document.getElementById("shortsMaster").checked = master;
  tbody.innerHTML = "";
  for (const platform of SHORTS_PLATFORMS) {
    const tr = document.createElement("tr");
    const name = document.createElement("td");
    name.textContent = platform.label;
    const hosts = document.createElement("td");
    hosts.textContent = platform.hostText;
    const activeTd = document.createElement("td");
    activeTd.textContent = master ? (prefs[platform.id] ? "Active" : "Off") : "Off (master switch off)";
    const prefTd = document.createElement("td");
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.className = "shortsPlatform";
    cb.dataset.platform = platform.id;
    cb.checked = prefs[platform.id] !== false;
    cb.addEventListener("change", async () => {
      const current = await getSettings();
      const next = normalizeShortsPlatforms(current.shortsPlatforms);
      next[platform.id] = cb.checked;
      shortsSettings = await saveSettings({ shortsPlatforms: next });
      renderShorts();
      showToast("Saved");
    });
    prefTd.appendChild(cb);
    const verify = document.createElement("td");
    verify.className = "muted";
    verify.textContent = `${platform.verification.toUpperCase()}: ${platform.verificationText}`;
    tr.appendChild(name);
    tr.appendChild(hosts);
    tr.appendChild(activeTd);
    tr.appendChild(prefTd);
    tr.appendChild(verify);
    tbody.appendChild(tr);
  }
  const activeList = SHORTS_PLATFORMS.filter((p) => master && prefs[p.id] !== false).map((p) => p.label);
  document.getElementById("shortsStatus").textContent = master
    ? `Master switch is on. Active platforms: ${activeList.length ? activeList.join(", ") : "none"}.`
    : `Master switch is off: all platform protections are off. Saved choices: ${SHORTS_PLATFORMS.map((p) => `${p.label} ${prefs[p.id] ? "on" : "off"}`).join(", ")}.`;
}

const shortsMaster = document.getElementById("shortsMaster");
if (shortsMaster) shortsMaster.addEventListener("change", async () => {
  const current = await getSettings();
  // Turning the master off keeps shortsPlatforms unchanged.
  shortsSettings = await saveSettings({ shorts: shortsMaster.checked });
  if (!shortsSettings.shortsPlatforms) shortsSettings.shortsPlatforms = normalizeShortsPlatforms(current.shortsPlatforms);
  renderShorts();
  showToast("Saved");
});

loadKeywords();
// load websites lazily when the section is opened