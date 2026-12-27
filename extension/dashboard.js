import { getSettings, saveSettings, isLocked, protectionState, CONFIRM_SENTENCE, lockMinutesLeft, applyProtectionProfile } from "./settings.js";
import { authorizeMutation, confirmationMatches } from "./commitment.js";
import { normalizeDomain } from "./domains.js";
import { validateCustomKeywordText, MAX_KEYWORD_LENGTH, MAX_KEYWORD_ENTRIES, KEYWORD_SCOPES } from "./keywords.js";
import { serializeSiteList, parseSiteListText } from "./site_export.js";
import { SHORTS_PLATFORMS, normalizeShortsPlatforms } from "./shorts_settings.js";
import {
  ACTIVITY_DEFINITIONS,
  ACTIVITY_UNIT_NOTE,
  averageLatencyMs,
  normalizeActivity,
  successfulScanRate,
} from "./activity.js";
import { describeAiStatus } from "./ai_status.js";
import { buildDiagnostic } from "./diagnostics.js";

const sections = document.querySelectorAll("nav button[data-section]");
const panels = document.querySelectorAll("main section");
const primaryNav = document.getElementById("primaryNav");
const mobileNavToggle = document.getElementById("mobileNavToggle");
const mobileNavClose = document.getElementById("mobileNavClose");
const navScrim = document.getElementById("navScrim");
const mobileNavMedia = window.matchMedia("(max-width: 860px)");

function isCompactNavigation() {
  return mobileNavMedia.matches;
}

function setNavigationOpen(open, restoreFocus = false) {
  const compact = isCompactNavigation();
  const shouldOpen = Boolean(open && compact);
  document.body.classList.toggle("nav-open", shouldOpen);
  if (mobileNavToggle) mobileNavToggle.setAttribute("aria-expanded", String(shouldOpen));
  if (primaryNav) {
    primaryNav.setAttribute("aria-hidden", String(compact && !shouldOpen));
    primaryNav.inert = Boolean(compact && !shouldOpen);
  }
  if (restoreFocus && mobileNavToggle && compact) mobileNavToggle.focus();
  if (shouldOpen && mobileNavClose) mobileNavClose.focus();
}

function showSection(name) {
  panels.forEach((panel) => {
    const active = panel.id === "section-" + name;
    panel.classList.toggle("hidden", !active);
    panel.setAttribute("aria-hidden", String(!active));
  });
  sections.forEach((button) => {
    const active = button.dataset.section === name;
    button.classList.toggle("active", active);
    if (active) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
}

if (mobileNavToggle) mobileNavToggle.addEventListener("click", () => {
  setNavigationOpen(!document.body.classList.contains("nav-open"));
});
if (mobileNavClose) mobileNavClose.addEventListener("click", () => setNavigationOpen(false, true));
if (navScrim) navScrim.addEventListener("click", () => setNavigationOpen(false, true));
document.addEventListener("keydown", (event) => {
  if (!document.body.classList.contains("nav-open")) return;
  if (event.key === "Escape") {
    event.preventDefault();
    setNavigationOpen(false, true);
    return;
  }
  if (event.key === "Tab" && primaryNav) {
    const focusable = Array.from(primaryNav.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'))
      .filter((element) => element.getClientRects().length > 0);
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }
});
mobileNavMedia.addEventListener("change", () => setNavigationOpen(false));
setNavigationOpen(false);

sections.forEach((button) => button.addEventListener("click", () => {
  showSection(button.dataset.section);
  if (button.dataset.section === "websites" && !window.__wbLoaded) { window.__wbLoaded = true; loadWebsites(); }
  if (button.dataset.section === "shorts") loadShorts();
  if (button.dataset.section === "overview") loadOverview();
  if (button.dataset.section === "ai") loadAi();
  if (button.dataset.section === "activity") loadActivity();
  if (button.dataset.section === "settings") loadSettingsSection();
  setNavigationOpen(false, true);
}));

const reviewPrivacyBtn = document.getElementById("reviewPrivacy");
if (reviewPrivacyBtn) reviewPrivacyBtn.addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("onboarding.html") });
});

const openOpts = document.getElementById("openOptions");
if (openOpts) openOpts.addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html") });
});
const goOpts1 = document.getElementById("goOptions1");
if (goOpts1) goOpts1.addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html") });
});
const goOpts2 = document.getElementById("goOptions2");
if (goOpts2) goOpts2.addEventListener("click", () => {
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

// ---------- Shared commitment authorization, refusal notice and sentence modal ----------

const accessNotice = document.getElementById("accessNotice");

function showRefusal(message, statusId = "") {
  const text = String(message || "This change was refused by the commitment policy.");
  if (accessNotice) {
    accessNotice.textContent = `Change refused: ${text}`;
    accessNotice.classList.remove("hidden");
  }
  if (statusId) {
    const status = document.getElementById(statusId);
    if (status) status.textContent = text;
  }
  showToast(`Refused: ${text}`);
}

function clearRefusal(statusId = "") {
  if (accessNotice) {
    accessNotice.textContent = "";
    accessNotice.classList.add("hidden");
  }
  if (statusId) {
    const status = document.getElementById(statusId);
    if (status && /locked|confirm|refused|not saved|cannot|must|characters|exists|limited/i.test(status.textContent || "")) {
      status.textContent = "";
    }
  }
}

let sentenceResolve = null;

function askSentence(reason = "") {
  const panel = document.getElementById("sentenceConfirm");
  const input = document.getElementById("sentenceInput");
  const text = document.getElementById("sentenceText");
  const reasonEl = document.getElementById("sentenceReason");
  if (!panel || !input) return Promise.resolve(false);
  if (reasonEl && reason) reasonEl.textContent = reason;
  if (text) text.textContent = CONFIRM_SENTENCE;
  input.value = "";
  panel.classList.remove("hidden");
  input.focus();
  return new Promise((resolve) => {
    sentenceResolve = resolve;
  });
}

function closeSentencePrompt(ok) {
  const panel = document.getElementById("sentenceConfirm");
  const input = document.getElementById("sentenceInput");
  if (panel) panel.classList.add("hidden");
  if (sentenceResolve) {
    const accepted = Boolean(ok) && confirmationMatches(input ? input.value : "");
    sentenceResolve(accepted);
    sentenceResolve = null;
  }
}

const sentenceCancel = document.getElementById("sentenceCancel");
if (sentenceCancel) sentenceCancel.addEventListener("click", () => closeSentencePrompt(false));
const sentenceOk = document.getElementById("sentenceOk");
if (sentenceOk) sentenceOk.addEventListener("click", () => {
  if (!confirmationMatches(document.getElementById("sentenceInput")?.value || "")) {
    showToast("The sentence does not match.");
    return;
  }
  closeSentencePrompt(true);
});
const sentenceInput = document.getElementById("sentenceInput");
if (sentenceInput) sentenceInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    if (!confirmationMatches(sentenceInput.value)) {
      showToast("The sentence does not match.");
      return;
    }
    closeSentencePrompt(true);
  }
  if (event.key === "Escape") closeSentencePrompt(false);
});

function entryHostname(e) {
  return (e && typeof e === "object") ? (e.hostname || "") : String(e || "");
}
function entryEnabled(e) {
  return e && typeof e === "object" ? e.enabled !== false : true;
}
function entrySub(e) {
  return e && typeof e === "object" ? e.includeSubdomains !== false : true;
}

async function persistSettings(patch, options = {}) {
  const statusId = options.statusId || "settingsStatus";
  let current = await getSettings();
  let decision = authorizeMutation(current, patch);
  if (!decision.allowed && decision.code === "long-sentence") {
    const accepted = await askSentence(decision.message);
    if (!accepted) {
      showRefusal("The confirmation sentence was not accepted. No change was saved.", statusId);
      return false;
    }
    current = await getSettings();
    decision = authorizeMutation(current, patch, { confirmationText: CONFIRM_SENTENCE });
  }
  if (!decision.allowed) {
    showRefusal(decision.message, statusId);
    return false;
  }
  try {
    await saveSettings(patch);
  } catch (err) {
    showRefusal(err && err.message ? err.message : "Settings could not be saved. No change was saved.", statusId);
    return false;
  }
  try { await chrome.runtime.sendMessage({ type: "refreshRules" }); } catch (e) {}
  clearRefusal(statusId);
  return true;
}

// ---------- Keywords (existing) ----------

let keywords = [];

async function loadKeywords() {
  const settings = await getSettings();
  keywords = Array.isArray(settings.customKeywords) ? settings.customKeywords : [];
  renderKeywords();
}

function setKeywordStatus(text) {
  const status = document.getElementById("kwStatus");
  if (status) status.textContent = text;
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
    toggle.setAttribute("aria-label", "Enable keyword rule: " + entry.text);
    toggle.addEventListener("change", async () => {
      const next = keywords.map((item, i) => (i === index ? { ...item, enabled: toggle.checked } : { ...item }));
      if (await persistKeywords(next)) showToast("Saved");
    });
    enabledTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.setAttribute("aria-label", "Edit keyword: " + entry.text);
    editBtn.addEventListener("click", async () => {
      const newText = prompt("Edit keyword", entry.text);
      if (newText === null) return;
      const checked = validateCustomKeywordText(newText, { existing: keywords, ignoreId: entry.id });
      if (!checked.ok) {
        setKeywordStatus(checked.error);
        showToast(checked.error);
        return;
      }
      // Editing an existing entry is allowed at the 200-entry cap.
      const next = keywords.map((item, i) => (i === index ? { ...item, text: checked.text } : { ...item }));
      if (await persistKeywords(next)) {
        setKeywordStatus(`Updated keyword. ${keywords.length} of ${MAX_KEYWORD_ENTRIES} entries used.`);
        showToast("Updated");
      }
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.setAttribute("aria-label", "Delete keyword: " + entry.text);
    delBtn.addEventListener("click", async () => {
      const next = keywords.filter((_, i) => i !== index);
      if (await persistKeywords(next)) {
        setKeywordStatus(`Deleted keyword. ${keywords.length} of ${MAX_KEYWORD_ENTRIES} entries used.`);
        showToast("Deleted");
      }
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

async function persistKeywords(nextList) {
  const ok = await persistSettings({ customKeywords: nextList }, { statusId: "kwStatus" });
  if (!ok) {
    await loadKeywords();
    return false;
  }
  keywords = nextList;
  renderKeywords();
  return true;
}

const kwAdd = document.getElementById("kwAdd");
if (kwAdd) kwAdd.addEventListener("click", async () => {
  const input = document.getElementById("kwText");
  const raw = input.value;
  const checked = validateCustomKeywordText(raw, { existing: keywords });
  if (!checked.ok) {
    setKeywordStatus(checked.error);
    showToast(checked.error);
    return;
  }
  if (keywords.length >= MAX_KEYWORD_ENTRIES) {
    const message = `Keyword list is limited to ${MAX_KEYWORD_ENTRIES} entries. Delete an entry before adding another.`;
    setKeywordStatus(message);
    showToast(message);
    return;
  }
  const mode = document.getElementById("kwMode").value;
  const scopes = Array.from(document.querySelectorAll(".kwScope:checked")).map((c) => c.value).filter((s) => KEYWORD_SCOPES.includes(s));
  if (!scopes.length) {
    setKeywordStatus("Select at least one scope.");
    showToast("Select at least one scope");
    return;
  }
  const entry = {
    id: makeId(),
    text: checked.text,
    enabled: true,
    scopes,
    matchMode: mode === "any_word" ? "any_word" : "exact_phrase",
  };
  const next = [...keywords, entry];
  if (await persistKeywords(next)) {
    input.value = "";
    setKeywordStatus(`Added keyword. ${keywords.length} of ${MAX_KEYWORD_ENTRIES} entries used. Maximum length ${MAX_KEYWORD_LENGTH} characters.`);
    showToast("Added");
  }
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
    toggle.setAttribute("aria-label", "Enable blocked site: " + entry.hostname);
    toggle.addEventListener("change", async () => {
      const idx = blockedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) blockedSites[idx].enabled = toggle.checked;
      const ok = await persistWebsites();
      renderWebsites();
      if (ok) showToast("Saved");
    });
    statusTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.setAttribute("aria-label", "Edit blocked site: " + entry.hostname);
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
      const ok = await persistWebsites();
      renderWebsites();
      if (ok) showToast("Updated");
    });
    const subBtn = document.createElement("button");
    subBtn.textContent = entry.includeSubdomains ? "Exact" : "Subdomains";
    subBtn.setAttribute("aria-label", (entry.includeSubdomains ? "Use exact host only for " : "Include subdomains for ") + entry.hostname);
    subBtn.addEventListener("click", async () => {
      const idx = blockedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) blockedSites[idx].includeSubdomains = !blockedSites[idx].includeSubdomains;
      const ok = await persistWebsites();
      renderWebsites();
      if (ok) showToast("Updated");
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.setAttribute("aria-label", "Delete blocked site: " + entry.hostname);
    delBtn.addEventListener("click", async () => {
      if (!confirm("Delete this blocked website?")) return;
      blockedSites = blockedSites.filter((e) => e.id !== entry.id);
      const ok = await persistWebsites();
      renderWebsites();
      if (ok) showToast("Deleted");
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
    toggle.setAttribute("aria-label", "Enable trusted exception: " + entry.hostname);
    toggle.addEventListener("change", async () => {
      const idx = trustedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) {
        if (toggle.checked) {
          const ok = confirm("Adding a website to Trusted Exceptions may bypass PornGuard website rules, keyword checks and supported image/video scanning for that website and its selected subdomains. Enable?");
          if (!ok) { toggle.checked = false; return; }
        }
        trustedSites[idx].enabled = toggle.checked;
      }
      const ok = await persistTrusted();
      renderTrusted();
      if (ok) showToast("Saved");
    });
    statusTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.setAttribute("aria-label", "Edit trusted exception: " + entry.hostname);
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
      const ok = await persistTrusted();
      renderTrusted();
      if (ok) showToast("Updated");
    });
    const subBtn = document.createElement("button");
    subBtn.textContent = entry.includeSubdomains ? "Exact" : "Subdomains";
    subBtn.setAttribute("aria-label", (entry.includeSubdomains ? "Use exact host only for " : "Include subdomains for ") + entry.hostname);
    subBtn.addEventListener("click", async () => {
      const idx = trustedSites.findIndex((e) => e.id === entry.id);
      if (idx >= 0) trustedSites[idx].includeSubdomains = !trustedSites[idx].includeSubdomains;
      const ok = await persistTrusted();
      renderTrusted();
      if (ok) showToast("Updated");
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.setAttribute("aria-label", "Delete trusted exception: " + entry.hostname);
    delBtn.addEventListener("click", async () => {
      if (!confirm("Delete this trusted exception?")) return;
      trustedSites = trustedSites.filter((e) => e.id !== entry.id);
      const ok = await persistTrusted();
      renderTrusted();
      if (ok) showToast("Deleted");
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
  const ok = await persistSettings({ customBlock: blockedSites }, { statusId: "wbStatus" });
  if (!ok) await loadWebsites();
  return ok;
}

async function persistTrusted() {
  const ok = await persistSettings({ allowList: trustedSites }, { statusId: "weStatus" });
  if (!ok) await loadWebsites();
  return ok;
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
  const ok = await persistWebsites();
  renderWebsites();
  if (ok) showToast("Added");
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
  const savedOk = await persistTrusted();
  renderTrusted();
  if (savedOk) showToast("Added");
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
  // Preserve exact-host vs subdomain scope and legacy plain-host compatibility.
  const blob = new Blob([serializeSiteList(blockedSites)], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "blocked-websites.txt";
  a.click();
  URL.revokeObjectURL(url);
});

const wbBulkPreview = document.getElementById("wbBulkPreview");
if (wbBulkPreview) wbBulkPreview.addEventListener("click", () => {
  const parsed = parseSiteListText(document.getElementById("wbBulk").value);
  let valid = 0, invalid = parsed.invalid.length, dup = parsed.duplicates.length;
  const seen = new Set(blockedSites.map((e) => e.hostname));
  const newEntries = [];
  for (const entry of parsed.entries) {
    if (seen.has(entry.hostname)) { dup++; continue; }
    seen.add(entry.hostname);
    newEntries.push({
      id: makeId(),
      hostname: entry.hostname,
      enabled: entry.enabled,
      includeSubdomains: entry.includeSubdomains,
      createdAt: Date.now(),
    });
    valid++;
  }
  bulkPending = newEntries;
  document.getElementById("wbBulkOut").textContent =
    `Valid new: ${valid}\nDuplicates: ${dup}\nInvalid: ${invalid}`;
  document.getElementById("wbBulkApply").disabled = newEntries.length === 0;
});

const wbBulkApply = document.getElementById("wbBulkApply");
if (wbBulkApply) wbBulkApply.addEventListener("click", async () => {
  if (!bulkPending || !bulkPending.length) return;
  if (blockedSites.length + bulkPending.length > 200) {
    showToast("Import exceeds 200-entry limit");
    return;
  }
  blockedSites.push(...bulkPending);
  bulkPending = null;
  document.getElementById("wbBulkApply").disabled = true;
  const ok = await persistWebsites();
  renderWebsites();
  if (ok) showToast("Imported");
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
    cb.setAttribute("aria-label", platform.label + " saved protection choice");
    cb.addEventListener("change", async () => {
      const current = await getSettings();
      const next = normalizeShortsPlatforms(current.shortsPlatforms);
      next[platform.id] = cb.checked;
      const ok = await persistSettings({ shortsPlatforms: next }, { statusId: "shortsStatus" });
      if (!ok) await loadShorts();
      else {
        shortsSettings = await getSettings();
        renderShorts();
        showToast("Saved");
      }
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
  const ok = await persistSettings({ shorts: shortsMaster.checked }, { statusId: "shortsStatus" });
  if (!ok) {
    await loadShorts();
    return;
  }
  shortsSettings = await getSettings();
  if (!shortsSettings.shortsPlatforms) shortsSettings.shortsPlatforms = normalizeShortsPlatforms(current.shortsPlatforms);
  renderShorts();
  showToast("Saved");
});

// ---------- Phase 2D: AI Protection, Activity, Settings, Overview ----------

const REASON_TEXT = {
  "protection-off": "Protection is off, so all protections are paused.",
  "privacy-disclosure-not-accepted": "Review and accept the privacy disclosure on the welcome page before enabling site blocking or starting the local AI model.",
  "model-not-bundled": "This model-free build does not include the AI model. Website and keyword filtering still work; pictures and videos are not checked.",
  "model-loading": "The local model is loading. This can take a few seconds.",
  "model-not-started": "The local model has not been started yet. Use Start / warm up local model.",
  "engine-unavailable": "The local AI engine could not be reached. Website and keyword filtering may still work.",
  "block-page-unavailable": "The AI is ready, but the browser refused the custom block page; sites are blocked without it.",
  "site-rules-limited": "The AI is ready, but some website rules could not be applied.",
  "model-ready": "The local AI model is ready.",
  "unsupported-provider": "The configured AI provider is not supported by this build.",
  "invalid-config": "The AI runtime configuration is invalid.",
};

function reasonText(code) {
  const c = String(code || "");
  if (!c) return "";
  if (REASON_TEXT[c]) return REASON_TEXT[c];
  return `Engine detail: ${c.slice(0, 120)}`;
}

function setTableRows(tbody, rows) {
  if (!tbody) return;
  tbody.innerHTML = "";
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    const th = document.createElement("th");
    th.textContent = row[0];
    const td = document.createElement("td");
    if (row[2] === "muted") td.className = "muted";
    td.textContent = row[1];
    tr.appendChild(th);
    tr.appendChild(td);
    tbody.appendChild(tr);
  });
}

async function readSnapshot() {
  const settings = await getSettings();
  let engine = null;
  try {
    engine = await chrome.runtime.sendMessage({ type: "engineStatus" });
  } catch (err) {
    engine = null;
  }
  let rule = { ruleMode: "off", ruleError: "" };
  try {
    const reply = await chrome.runtime.sendMessage({ type: "ruleStatus" });
    if (reply && typeof reply === "object") rule = reply;
  } catch (err) {
    try {
      rule = await chrome.storage.local.get({ ruleMode: "off", ruleError: "" });
    } catch (err2) {
      rule = { ruleMode: "off", ruleError: "" };
    }
  }
  let storedActivity = null;
  try {
    const stored = await chrome.storage.local.get("activity");
    storedActivity = normalizeActivity(stored.activity);
  } catch (err) {
    storedActivity = normalizeActivity(null);
  }
  const status = describeAiStatus({
    settings,
    engine,
    ruleMode: rule.ruleMode || "off",
    ruleError: rule.ruleError || "",
  });
  return { settings, engine, rule, status, activity: storedActivity };
}

// ---------- Overview ----------

async function loadOverview() {
  let snap = null;
  try {
    snap = await readSnapshot();
  } catch (err) {
    const el = document.getElementById("ovStatusText");
    if (el) el.textContent = "Could not read extension status.";
    return;
  }
  const { settings, engine, rule, status, activity: act } = snap;
  const reviewPrivacy = document.getElementById("reviewPrivacy");
  if (reviewPrivacy) reviewPrivacy.classList.toggle("hidden", !(engine && engine.privacyConsent === false));
  const prot = protectionState({
    enabled: settings.enabled,
    engine,
    ruleMode: rule.ruleMode,
    ruleError: rule.ruleError,
  });
  const hero = document.getElementById("overviewHero");
  const heroDot = document.getElementById("ovStatusDot");
  const headline = document.getElementById("ovStatusText");
  const runtime = document.getElementById("ovAiText");
  if (prot.state === "operational") headline.textContent = "Protection is active";
  else if (prot.state === "disabled") headline.textContent = "Protection is off";
  else if (["partial", "model_free", "ai_unavailable"].includes(prot.state)) headline.textContent = "Protection needs attention";
  else if (prot.state === "consent_required") headline.textContent = "Review the privacy disclosure";
  else headline.textContent = settings.enabled ? "Protection needs attention" : "Protection is off";
  runtime.textContent = (status.buildType === "model-backed" ? "Model-backed" : "Model-free") + " · " + status.runtimeLabel;
  hero.dataset.state = prot.state || "unknown";
  heroDot.classList.toggle("is-active", prot.state === "operational");
  heroDot.classList.toggle("is-warning", prot.state !== "operational" && settings.enabled);
  heroDot.classList.toggle("is-off", !settings.enabled);

  const blockedCount = (settings.customBlock || []).length;
  const trustedCount = (settings.allowList || []).length;
  const keywordCount = (settings.customKeywords || []).length;
  const itemsScanned = Number(act.imagesScanned || 0) + Number(act.videoFramesScanned || 0);
  const itemsFlagged = Number(act.imagesFlagged || 0) + Number(act.videoFramesFlagged || 0);
  document.getElementById("ovSitesCount").textContent = blockedCount.toLocaleString();
  document.getElementById("ovTrustedCount").textContent = trustedCount.toLocaleString();
  document.getElementById("ovKeywordsCount").textContent = keywordCount.toLocaleString();
  document.getElementById("ovScannedCount").textContent = itemsScanned.toLocaleString();
  document.getElementById("ovScannedFlagged").textContent = itemsFlagged.toLocaleString() + " flagged";

  const prefs = normalizeShortsPlatforms(settings.shortsPlatforms);
  const masterOn = settings.shorts === true;
  document.getElementById("ovShortsMasterText").textContent = masterOn
    ? "Master switch is on"
    : "Master switch is off · saved choices retained";
  const masterBadge = document.getElementById("ovShortsMasterState");
  masterBadge.textContent = masterOn ? "Active" : "Off";
  masterBadge.classList.toggle("is-on", masterOn);
  const platformIds = { youtube: "ovYoutubeState", instagram: "ovInstagramState", facebook: "ovFacebookState" };
  for (const platform of SHORTS_PLATFORMS) {
    const enabled = masterOn && prefs[platform.id] !== false;
    const saved = prefs[platform.id] !== false;
    const pill = document.getElementById(platformIds[platform.id]);
    if (!pill) continue;
    pill.classList.toggle("is-on", enabled);
    pill.classList.toggle("is-saved-off", !saved);
    pill.querySelector(".platform-state").textContent = enabled ? "On" : (masterOn ? "Off" : (saved ? "Saved" : "Off"));
  }
  const activityRows = [
    ["ovActivityImages", act.imagesScanned],
    ["ovActivityVideo", act.videoFramesScanned],
    ["ovActivityFailed", act.failedInference],
    ["ovActivitySkipped", act.notScanned],
  ];
  for (const [id, value] of activityRows) {
    document.getElementById(id).textContent = Number(value || 0).toLocaleString();
  }
  document.getElementById("ovActivityLive").classList.toggle("is-live", settings.enabled);
}

const ovRefresh = document.getElementById("ovRefresh");
if (ovRefresh) ovRefresh.addEventListener("click", () => loadOverview());
const ovShortsManage = document.getElementById("ovShortsManage");
if (ovShortsManage) ovShortsManage.addEventListener("click", () => { const target = document.querySelector("nav button[data-section=shorts]"); if (target) target.click(); });

// ---------- AI Protection ----------

let aiSnapshot = null;
let aiWarming = false;

function renderAi() {
  if (!aiSnapshot) return;
  const { engine, status } = aiSnapshot;
  const warmButton = document.getElementById("aiWarmUp");
  if (warmButton) warmButton.disabled = Boolean(engine && engine.privacyConsent === false);
  const buildEl = document.getElementById("aiBuildType");
  const stateEl = document.getElementById("aiRuntimeState");
  if (buildEl) buildEl.textContent = `Build type: ${status.buildType}`;
  if (stateEl) stateEl.textContent = `Runtime state: ${status.runtimeLabel}`;
  const reasonEl = document.getElementById("aiRuntimeReason");
  if (reasonEl) reasonEl.textContent = reasonText(status.reason);

  const capBody = document.getElementById("aiCapabilities");
  if (capBody) {
    capBody.innerHTML = "";
    Object.values(status.capabilities).forEach((cap) => {
      const tr = document.createElement("tr");
      const name = document.createElement("td");
      name.textContent = cap.label;
      const avail = document.createElement("td");
      avail.textContent = cap.available ? "Available" : "Unavailable";
      const note = document.createElement("td");
      note.className = "muted";
      note.textContent = cap.available ? "Connected to the live engine." : reasonText(cap.reason);
      tr.append(name, avail, note);
      capBody.appendChild(tr);
    });
  }

  const runtime = engine && engine.runtime && typeof engine.runtime === "object" ? engine.runtime : null;
  const init = runtime && runtime.initialization ? runtime.initialization : null;
  const runtimeRows = [
    ["Model initialization outcome", init ? String(init.outcome || "not-started") : status.modelFree ? "Not available (model-free build)" : "Not started"],
    ["Model initialization time", init && Number.isFinite(init.ms) ? `${init.ms} ms` : "No data"],
    ["ONNX execution provider", runtime ? String(runtime.executionProvider || "unknown") : status.modelFree ? "None (model-free build)" : "Not started"],
    ["Completed inferences", runtime ? String(Number(runtime.inferenceCompleted || 0)) : "No data"],
    ["Average inference latency", runtime && runtime.avgInferenceMs !== null && runtime.avgInferenceMs !== undefined ? `${runtime.avgInferenceMs} ms` : "No data yet"],
    ["Maximum inference latency", runtime && runtime.maxInferenceMs !== null && runtime.maxInferenceMs !== undefined ? `${runtime.maxInferenceMs} ms` : "No data yet"],
    ["Failed inferences (runtime)", runtime ? String(Number(runtime.inferenceFailed || 0)) : "No data"],
    ["Timeouts", runtime ? String(Number(runtime.timeouts || 0)) : "No data"],
    ["Queue failures (busy)", runtime ? String(Number(runtime.queueFailures || 0)) : "No data"],
    ["Queued requests (current)", engine && Number.isFinite(Number(engine.queue)) ? String(Number(engine.queue)) : "No data"],
    ["Average queue wait", runtime && runtime.queueWaitAvgMs !== null && runtime.queueWaitAvgMs !== undefined ? `${runtime.queueWaitAvgMs} ms` : "No data yet"],
    ["Maximum queue wait", runtime && runtime.queueWaitMaxMs !== null && runtime.queueWaitMaxMs !== undefined ? `${runtime.queueWaitMaxMs} ms` : "No data yet"],
  ];
  
  // Successful scan rate comes from persisted activity, not the short-lived runtime.
  const rate = successfulScanRate(aiSnapshot.activity);
  const average = averageLatencyMs(aiSnapshot.activity);
  runtimeRows.push(["Successful scan rate (activity)", rate === null ? "No data yet" : `${rate}% of completed attempts`]);
  runtimeRows.push(["Average scan latency (activity)", average === null ? "No data yet" : `${average} ms`]);
  setTableRows(document.getElementById("aiRuntimeTable"), runtimeRows);
}

async function loadAi(autoWarm = true) {
  let snap = null;
  try {
    snap = await readSnapshot();
  } catch (err) {
    const msg = document.getElementById("aiStatusMsg");
    if (msg) msg.textContent = "Could not read AI engine status.";
    return;
  }
  aiSnapshot = snap;
  renderAi();
  if (
    autoWarm &&
    !aiWarming &&
    snap.settings.enabled &&
    snap.status.buildType === "model-backed" &&
    snap.engine &&
    !snap.engine.unavailable &&
    !snap.engine.error &&
    snap.status.runtimeState === "initializing"
  ) {
    warmAi();
  }
}

async function warmAi() {
  if (aiSnapshot && aiSnapshot.engine && aiSnapshot.engine.privacyConsent === false) {
    const msg = document.getElementById("aiStatusMsg");
    if (msg) msg.textContent = reasonText("privacy-disclosure-not-accepted");
    return;
  }
  if (aiWarming) return;
  aiWarming = true;
  const msg = document.getElementById("aiStatusMsg");
  if (msg) msg.textContent = "Loading the local AI model...";
  let outcome = "";
  try {
    const reply = await chrome.runtime.sendMessage({ type: "warmUp" });
    if (reply && reply.ready) outcome = `Local model ready (${reply.ms} ms).`;
    else if (reply && reply.modelFree) outcome = "This model-free build does not bundle the AI model. Website and keyword filtering remain available.";
    else if (reply && reply.error) outcome = `Model could not start: ${reasonText(reply.reason || reply.error)}`;
    else outcome = "Model warm-up request completed.";
  } catch (err) {
    outcome = "Model warm-up request failed. Refresh status to try again.";
  }
  let tries = 0;
  while (tries < 20) {
    tries += 1;
    await new Promise((resolve) => setTimeout(resolve, 700));
    try {
      aiSnapshot = await readSnapshot();
      renderAi();
    } catch (err) {
      // keep waiting for a later poll
    }
    if (aiSnapshot && aiSnapshot.status.runtimeState !== "initializing") break;
  }
  aiWarming = false;
  if (msg) msg.textContent = "";
  await loadAi(false);
  if (msg) msg.textContent = outcome;
  // The outcome line replaces the transient reason text once warming ends.
  const reasonEl = document.getElementById("aiRuntimeReason");
  if (reasonEl && outcome) reasonEl.textContent = `${reasonText(aiSnapshot && aiSnapshot.status ? aiSnapshot.status.reason : "")} ${outcome}`.trim();
}

const aiWarmBtn = document.getElementById("aiWarmUp");
if (aiWarmBtn) aiWarmBtn.addEventListener("click", () => warmAi());
const aiRefresh = document.getElementById("aiRefresh");
if (aiRefresh) aiRefresh.addEventListener("click", () => loadAi(false));

// ---------- Activity & Diagnostics ----------

let activityState = null;

function renderActivity() {
  const act = normalizeActivity(activityState);
  const unitNote = document.getElementById("activityUnit");
  if (unitNote) unitNote.textContent = `${ACTIVITY_UNIT_NOTE} Unit: scan attempts.`;
  const tbody = document.getElementById("activityTable");
  if (!tbody) return;
  tbody.innerHTML = "";
  const rows = ACTIVITY_DEFINITIONS.map((def) => ({
    label: def.label,
    value: String(Number(act[def.key] || 0)),
    definition: def.definition,
  }));
  const average = averageLatencyMs(act);
  const rate = successfulScanRate(act);
  rows.push({
    label: "Average inference latency",
    value: average === null ? "No data" : `${average} ms`,
    definition: "Mean latency in milliseconds for attempts that returned a valid verdict. No latency is recorded for failed or skipped attempts.",
  });
  rows.push({
    label: "Successful scan rate",
    value: rate === null ? "No data" : `${rate}%`,
    definition: "Successful valid scans divided by (valid scans + failed inference attempts). This is not an accuracy measure.",
  });
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    const label = document.createElement("td");
    label.textContent = row.label;
    const value = document.createElement("td");
    value.textContent = row.value;
    const def = document.createElement("td");
    def.className = "muted";
    def.textContent = row.definition;
    tr.append(label, value, def);
    tbody.appendChild(tr);
  });
  const status = document.getElementById("activityStatus");
  if (status) status.textContent = `Counters since ${new Date(act.since).toLocaleString()}. Updated ${new Date(act.updatedAt).toLocaleString()}.`;
}

function renderPageWorkload(workload) {
  const el = document.getElementById("pageWorkloadText");
  if (!el) return;
  if (!workload || typeof workload !== "object" || !workload.images) {
    el.textContent = "No page workload data yet.";
    return;
  }
  const i = workload.images || {};
  const videos = Array.isArray(workload.videos) ? workload.videos : [];
  const framesSent = videos.reduce((sum, v) => sum + Number(v.framesSent || 0), 0);
  const framesDone = videos.reduce((sum, v) => sum + Number(v.framesCompleted || 0), 0);
  const videoBusy = videos.reduce((sum, v) => sum + Number(v.busy || 0), 0);
  const unusable = videos.reduce((sum, v) => sum + Number(v.unusableCaptures || 0), 0);
  el.textContent = `Discovered images: ${Number(i.discovered || 0)}. Eligible images: ${Number(i.eligible || 0)}. Scheduled: ${Number(i.scheduled || 0)}. Completed: ${Number(i.completed || 0)}. Deduplicated: ${Number(i.deduped || 0)}. Deferred (busy): ${Number(i.busy || 0)}. Retries: ${Number(i.retries || 0)}. Terminal failures: ${Number(i.terminalFailures || 0)}. Removed before dispatch: ${Number(i.removedBeforeDispatch || 0)}. Removed during processing: ${Number(i.removedDuringProcessing || 0)}. Pending: ${Number(i.pending || 0)}. In flight: ${Number(i.inFlight || 0)}. Videos tracked: ${videos.length}. Video frames sent: ${framesSent}. Video frames completed: ${framesDone}. Video busy responses: ${videoBusy}. Unusable video captures: ${unusable}.`;
}

async function loadActivity() {
  try {
    const stored = await chrome.storage.local.get(["activity", "pageWorkload"]);
    activityState = normalizeActivity(stored.activity);
    renderPageWorkload(stored.pageWorkload);
  } catch (err) {
    activityState = normalizeActivity(null);
    renderPageWorkload(null);
  }
  renderActivity();
}

const activityRefresh = document.getElementById("activityRefresh");
if (activityRefresh) activityRefresh.addEventListener("click", async () => {
  await loadActivity();
  showToast("Activity refreshed");
});
const activityReset = document.getElementById("activityReset");
if (activityReset) activityReset.addEventListener("click", async () => {
  try {
    const reply = await chrome.runtime.sendMessage({ type: "resetActivity" });
    if (reply && reply.ok) showToast("Activity reset");
    else showToast("Could not reset activity");
  } catch (err) {
    showToast("Could not reset activity");
  }
  await loadActivity();
  const status = document.getElementById("activityStatus");
  if (status) status.textContent = `Activity was reset. Counters since ${new Date(activityState.since).toLocaleString()}.`;
});

let lastDiagnosticJson = "";

async function generateDiagnostic() {
  const snap = await readSnapshot();
  const report = buildDiagnostic({
    settings: snap.settings,
    engine: snap.engine,
    aiAvailable: snap.status.capabilities.imageScanning.available,
    extensionVersion: chrome.runtime.getManifest().version,
    ruleMode: snap.rule.ruleMode || "off",
    ruleError: snap.rule.ruleError || "",
    activity: snap.activity,
  });
  lastDiagnosticJson = JSON.stringify(report, null, 2);
  const preview = document.getElementById("diagnosticPreview");
  if (preview) preview.textContent = lastDiagnosticJson;
  const status = document.getElementById("diagnosticStatus");
  if (status) status.textContent = "Diagnostic preview generated. It contains no private page data.";
  return report;
}

const diagnosticBuild = document.getElementById("diagnosticBuild");
if (diagnosticBuild) diagnosticBuild.addEventListener("click", async () => {
  try {
    await generateDiagnostic();
  } catch (err) {
    const status = document.getElementById("diagnosticStatus");
    if (status) status.textContent = "Could not generate diagnostic.";
  }
});
const diagnosticDownload = document.getElementById("diagnosticDownload");
if (diagnosticDownload) diagnosticDownload.addEventListener("click", async () => {
  try {
    if (!lastDiagnosticJson) await generateDiagnostic();
    const blob = new Blob([lastDiagnosticJson], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "pornguard-diagnostic.json";
    a.click();
    URL.revokeObjectURL(url);
    showToast("Diagnostic downloaded");
  } catch (err) {
    showToast("Could not download diagnostic");
  }
});

// ---------- General Settings ----------

let generalSettings = null;

function renderSettings() {
  if (!generalSettings) return;
  const s = generalSettings;
  const locked = isLocked(s);
  const notice = document.getElementById("settingsNotice");
  if (notice) {
    notice.textContent = locked
      ? `Settings are locked for ${lockMinutesLeft(s)} more minute(s). Protected changes are refused until the timer ends.`
      : (s.longSentence
        ? "Long Sentence is on. Changes that weaken protection ask for the confirmation sentence; new protection changes save immediately."
        : "Changes are saved immediately and apply to the live engine.");
  }
  const set = (id, value) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.checked = Boolean(value);
    // Keep controls usable while unlocked so a weakening change can ask for
    // the Long Sentence confirmation. Timer-lock state is rechecked on save.
    el.disabled = locked;
  };
  set("setEnabled", s.enabled !== false);
  set("setBlockAdult", s.blockAdult !== false);
  set("setSafeSearch", s.safeSearch !== false);
  set("setQuotes", s.quotes !== false);
  set("setReveal", s.revealSuggestive !== false);
  const sens = document.getElementById("setSensitivity");
  if (sens) {
    sens.value = s.sensitivity || "medium";
    sens.disabled = locked;
  }
  const mode = document.getElementById("setMode");
  if (mode) {
    mode.value = s.mode || "blur";
    mode.disabled = locked;
  }
  const profile = document.getElementById("setProtectionProfile");
  if (profile) {
    profile.value = s.moderationProfile || "balanced";
    profile.disabled = locked;
  }
}

async function loadSettingsSection() {
  generalSettings = await getSettings();
  renderSettings();
  const status = document.getElementById("settingsStatus");
  if (status) status.textContent = "";
}

let generalSaveChain = Promise.resolve();

function saveGeneral(patch) {
  // Serialize writes so two quick changes cannot overwrite each other.
  generalSaveChain = generalSaveChain.then(() => doSaveGeneral(patch)).catch(() => {});
  return generalSaveChain;
}

async function doSaveGeneral(patch) {
  const ok = await persistSettings(patch, { statusId: "settingsStatus" });
  generalSettings = await getSettings();
  renderSettings();
  if (!ok) return;
  const status = document.getElementById("settingsStatus");
  if (status) status.textContent = "Saved.";
  showToast("Saved");
}

function bindGeneralSwitch(id, key) {
  const el = document.getElementById(id);
  if (!el) return;
  el.addEventListener("change", () => {
    if (!generalSettings) {
      loadSettingsSection().then(() => saveGeneral({ [key]: el.checked }));
      return;
    }
    saveGeneral({ [key]: el.checked });
  });
}

bindGeneralSwitch("setEnabled", "enabled");
bindGeneralSwitch("setBlockAdult", "blockAdult");
bindGeneralSwitch("setSafeSearch", "safeSearch");
bindGeneralSwitch("setQuotes", "quotes");
bindGeneralSwitch("setReveal", "revealSuggestive");

const setSensitivity = document.getElementById("setSensitivity");
if (setSensitivity) setSensitivity.addEventListener("change", () => saveGeneral({ sensitivity: setSensitivity.value }));
const setMode = document.getElementById("setMode");
if (setMode) setMode.addEventListener("change", () => saveGeneral({ mode: setMode.value }));
const setProtectionProfile = document.getElementById("setProtectionProfile");
if (setProtectionProfile) setProtectionProfile.addEventListener("change", async () => {
  const current = await getSettings();
  const patch = applyProtectionProfile(setProtectionProfile.value, current);
  if (patch) await saveGeneral(patch);
});

// initial state
showSection("overview");
loadKeywords();
loadOverview();
// load websites lazily when the section is opened