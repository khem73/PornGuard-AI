// PornGuard AI settings page.
//
// Every card writes one key in chrome.storage.local. The worker listens, so a
// change applies to open tabs at once.

import {
  getSettings,
  saveSettings,
  isLocked,
  lockMinutesLeft,
  cleanDomain,
  CONFIRM_SENTENCE,
  protectionState,
} from "./settings.js";
import { normalizeDomain, isPublicSuffix } from "./domains.js";

const $ = (id) => document.getElementById(id);

const LIST_NAMES = { block: "customBlock", allow: "allowList" };
let listTab = "block";
let settings = null;
let aiAvailable = true;

// ------------------------------------------------------------------- toast

let toastTimer = null;
function toast(text) {
  const box = $("toast");
  box.textContent = text;
  box.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => box.classList.remove("show"), 3200);
}

// ------------------------------------------------------- confirm sentence

let sentenceResolve = null;

function askSentence() {
  $("sentenceText").textContent = CONFIRM_SENTENCE;
  $("sentenceInput").value = "";
  $("modal").hidden = false;
  $("sentenceInput").focus();
  return new Promise((resolve) => {
    sentenceResolve = resolve;
  });
}

function closeModal(ok) {
  $("modal").hidden = true;
  if (sentenceResolve) {
    sentenceResolve(Boolean(ok) && $("sentenceInput").value.trim() === CONFIRM_SENTENCE);
    sentenceResolve = null;
  }
}

$("modalCancel").addEventListener("click", () => closeModal(false));
$("modalOk").addEventListener("click", () => {
  if ($("sentenceInput").value.trim() !== CONFIRM_SENTENCE) {
    toast("The sentence does not match.");
    return;
  }
  closeModal(true);
});
$("sentenceInput").addEventListener("keydown", (event) => {
  if (event.key === "Enter") closeModal(true);
  if (event.key === "Escape") closeModal(false);
});

// ------------------------------------------------------------------- guard

// Returns true when the change may go through.
async function allowChange(isOff) {
  if (!isOff) return true;
  if (isLocked(settings)) {
    toast(`Locked for ${lockMinutesLeft(settings)} more minute(s). You cannot turn this off now.`);
    return false;
  }
  if (settings.longSentence) {
    const ok = await askSentence();
    if (!ok) toast("Protection stays on.");
    return ok;
  }
  return true;
}

function bindSwitch(id, key, isProtected = true) {
  const input = $(id);
  input.addEventListener("change", async () => {
    const wanted = input.checked;
    if (isProtected && !wanted) {
      const ok = await allowChange(true);
      if (!ok) {
        input.checked = true;
        return;
      }
    }
    settings = await saveSettings({ [key]: wanted });
    render();
    showEngine();
  });
}

// ------------------------------------------------------------------ render

function render() {
  const locked = isLocked(settings);

  $("fEnabled").checked = settings.enabled;
  $("fAdult").checked = settings.blockAdult;
  $("fShorts").checked = settings.shorts;
  $("fSafeSearch").checked = settings.safeSearch;
  $("fQuotes").checked = settings.quotes;
  $("fSentence").checked = settings.longSentence;
  $("fReveal").checked = settings.revealSuggestive;
  $("fSensitivity").value = settings.sensitivity;
  $("fMode").value = settings.mode;

  $("fEnabled").disabled = locked;
  $("fAdult").disabled = locked;
  $("fShorts").disabled = locked;
  $("fSafeSearch").disabled = locked;
  $("fSentence").disabled = locked;
  $("fSensitivity").disabled = locked || !aiAvailable;
  $("fMode").disabled = locked || !aiAvailable;
  $("fReveal").disabled = locked || !aiAvailable;
  document.querySelectorAll("[data-category]").forEach((box) => {
    box.checked = Boolean(settings.categories[box.dataset.category]);
    box.disabled = locked;
  });

  // Timer banner
  const banner = $("lockBanner");
  banner.hidden = !locked;
  if (locked) {
    $("lockText").textContent = `Protected features are locked for ${lockMinutesLeft(settings)} more minute(s). Other settings can still change.`;
    $("timerBadge").hidden = false;
    $("timerBadge").textContent = `${lockMinutesLeft(settings)} min left`;
    $("timerState").hidden = false;
    $("timerState").textContent = `The lock ends at ${new Date(settings.lockUntil).toLocaleTimeString()}.`;
    $("timerButtons").querySelectorAll("button").forEach((button) => (button.disabled = true));
  } else {
    $("timerBadge").hidden = true;
    $("timerState").hidden = true;
    $("timerButtons").querySelectorAll("button").forEach((button) => (button.disabled = false));
  }

  // Custom link and message
  $("redirectState").hidden = !settings.redirectUrl;
  $("redirectState").textContent = settings.redirectUrl
    ? `Blocked pages go to ${settings.redirectUrl}`
    : "";
  $("redirectInput").value = settings.redirectUrl || "";
  $("messageState").hidden = !settings.customMessage;
  $("messageState").textContent = settings.customMessage
    ? `Block page says: "${settings.customMessage}"`
    : "";
  $("messageInput").value = settings.customMessage || "";

  renderList();
}

function renderList() {
  const key = LIST_NAMES[listTab];
  const box = $("listBox");
  box.textContent = "";
  const items = settings[key] || [];

  $("tabBlock").classList.toggle("active", listTab === "block");
  $("tabAllow").classList.toggle("active", listTab === "allow");
  $("listInput").placeholder = listTab === "block" ? "youtube.com" : "safe-site.com";
  $("listAdd").textContent = listTab === "block" ? "Block More +" : "Allow More +";

  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "list-empty";
    empty.textContent = listTab === "block"
      ? "No extra sites. Add one below."
      : "No allowed sites. Add one below.";
    box.appendChild(empty);
    return;
  }

  for (const domain of items) {
    const row = document.createElement("div");
    row.className = "list-row";
    const name = document.createElement("span");
    name.className = "name";
    name.textContent = domain;
    const trash = document.createElement("button");
    trash.className = "trash";
    trash.type = "button";
    trash.title = "Remove";
    trash.textContent = "🗑";
    trash.addEventListener("click", async () => {
      const next = (settings[key] || []).filter((d) => d !== domain);
      settings = await saveSettings({ [key]: next });
      render();
    });
    row.append(name, trash);
    box.appendChild(row);
  }
}

// ------------------------------------------------------------------ events

bindSwitch("fEnabled", "enabled");
bindSwitch("fAdult", "blockAdult");
bindSwitch("fShorts", "shorts");
bindSwitch("fSafeSearch", "safeSearch");
bindSwitch("fQuotes", "quotes", false);
bindSwitch("fSentence", "longSentence", false);
bindSwitch("fReveal", "revealSuggestive", false);

$("fSensitivity").addEventListener("change", async (event) => {
  settings = await saveSettings({ sensitivity: event.target.value });
});

$("fMode").addEventListener("change", async (event) => {
  settings = await saveSettings({ mode: event.target.value });
});

document.querySelectorAll("[data-category]").forEach((input) => {
  input.addEventListener("change", async () => {
    const name = input.dataset.category;
    const on = input.checked;
    if (!on) {
      const ok = await allowChange(true);
      if (!ok) {
        input.checked = true;
        return;
      }
    }
    settings = await saveSettings({ categories: { ...settings.categories, [name]: on } });
    render();
    showEngine();
  });
});

// Timer
$("timerButtons").querySelectorAll("button").forEach((button) => {
  button.addEventListener("click", async () => {
    const minutes = Number(button.dataset.minutes) || 0;
    if (!minutes) return;
    settings = await saveSettings({ lockUntil: Date.now() + minutes * 60000 });
    toast(`Locked for ${minutes} minute(s).`);
    render();
    applyNetworkSoon();
  });
});

// Custom link
$("redirectAdd").addEventListener("click", () => $("redirectPanel").classList.toggle("open"));
$("redirectSave").addEventListener("click", async () => {
  const value = $("redirectInput").value.trim();
  if (value && !/^https?:\/\/[^\s]+$/i.test(value)) {
    toast("Use a full link that starts with http:// or https://.");
    return;
  }
  settings = await saveSettings({ redirectUrl: value });
  $("redirectPanel").classList.remove("open");
  toast(value ? "Blocked pages use your link." : "Blocked pages use the PornGuard AI page.");
  render();
  applyNetworkSoon();
});

// Custom message
$("messageAdd").addEventListener("click", () => $("messagePanel").classList.toggle("open"));
$("messageSave").addEventListener("click", async () => {
  settings = await saveSettings({ customMessage: $("messageInput").value.trim() });
  $("messagePanel").classList.remove("open");
  toast(settings.customMessage ? "Your block message is saved." : "The default message is back.");
  render();
});

// Lists
$("tabBlock").addEventListener("click", () => {
  listTab = "block";
  render();
});
$("tabAllow").addEventListener("click", () => {
  listTab = "allow";
  render();
});
$("listAdd").addEventListener("click", addToList);
$("listInput").addEventListener("keydown", (event) => {
  if (event.key === "Enter") addToList();
});

async function addToList() {
  const domain = cleanDomain($("listInput").value);
  if (!domain) {
    toast("Type a website, for example youtube.com.");
    return;
  }
  const key = LIST_NAMES[listTab];
  if ((settings[key] || []).includes(domain)) {
    toast("That site is already in the list.");
    return;
  }
  settings = await saveSettings({ [key]: [...(settings[key] || []), domain] });
  $("listInput").value = "";
  toast(listTab === "block" ? `${domain} is blocked.` : `${domain} is allowed.`);
  render();
  applyNetworkSoon();
}

// Ask the worker to rebuild the rules now, not at the next alarm.
function applyNetworkSoon() {
  chrome.runtime.sendMessage({ type: "refreshRules" }).catch(() => {});
}

// ---------------------------------------------------------------- engine

async function showEngine() {
  const current = await getSettings();
  let engine = null;
  try {
    engine = await chrome.runtime.sendMessage({ type: "engineStatus" });
  } catch (err) {
    engine = null;
  }
  let rule = { ruleMode: "off", ruleError: "" };
  try {
    rule = await chrome.storage.local.get({ ruleMode: "off", ruleError: "" });
  } catch (err) {
    rule = { ruleMode: "off", ruleError: "" };
  }
  const status = protectionState({
    enabled: current.enabled,
    engine,
    ruleMode: rule.ruleMode,
    ruleError: rule.ruleError,
  });
  const modelFree = Boolean(engine && (engine.modelFree === true || engine.provider === "none"));
  const unavailable = Boolean(engine && engine.unavailable);
  aiAvailable = !modelFree && !unavailable;
  $("dot").className = `dot ${status.tone}`.trim();
  const lockedNow = settings ? isLocked(settings) : false;
  $("fSensitivity").disabled = lockedNow || !aiAvailable;
  $("fMode").disabled = lockedNow || !aiAvailable;
  $("fReveal").disabled = lockedNow || !aiAvailable;
  if (status.state === "operational") {
    $("stateText").textContent = `AI ready · ${engine.remembered || 0} flagged items remembered`;
    $("adultDesc").textContent = "Blur nudity and soft porn in pictures and videos. The AI runs on this device.";
  } else {
    $("stateText").textContent = status.text;
    if (status.state === "model_free") {
      $("adultDesc").textContent =
        "AI image detection is unavailable in this build. Site and keyword filtering still work; pictures and videos are not checked.";
    } else if (status.state === "ai_unavailable") {
      $("adultDesc").textContent =
        "The AI cannot run here. Site blocking still works; pictures and videos are not checked.";
    } else if (status.state === "partial") {
      $("adultDesc").textContent = "Protection is partial. Some site rules or image checks are limited.";
    } else if (status.state === "disabled") {
      $("adultDesc").textContent = "Protection is off. No sites are blocked and pictures are not checked.";
    } else {
      $("adultDesc").textContent = "Blur nudity and soft porn in pictures and videos. The AI runs on this device.";
    }
  }
  return status.done;
}

async function warmEngine() {
  const ready = await showEngine();
  if (ready) return;
  try {
    await chrome.runtime.sendMessage({ type: "warmUp" });
  } catch (err) {
    return;
  }
  let tries = 0;
  const timer = setInterval(async () => {
    tries += 1;
    const done = await showEngine();
    if (done || tries > 20) clearInterval(timer);
  }, 800);
}

// ------------------------------------------------------------ rule status

// The worker writes `ruleMode` and `ruleError` when it sets the network rules.
// A refused rule must not stay silent: the page then shows nothing works.
async function showRules() {
  let state = { ruleMode: "off", ruleError: "" };
  try {
    state = await chrome.storage.local.get({ ruleMode: "off", ruleError: "" });
  } catch (err) {
    state = { ruleMode: "off", ruleError: "" };
  }
  const banner = $("ruleBanner");
  const text = $("ruleText");
  if (state.ruleMode === "failed") {
    banner.hidden = false;
    text.textContent = `PornGuard AI could not set its site rules, so no website is blocked. Browser error: ${state.ruleError || "unknown"}`;
    return;
  }
  if (state.ruleMode === "block" && state.ruleError) {
    banner.hidden = false;
    text.textContent = `The browser refused the block page link. Websites are blocked with no block page. Browser error: ${state.ruleError}`;
    return;
  }
  banner.hidden = true;
  text.textContent = "";
}

$("ruleRetry").addEventListener("click", async () => {
  toast("Setting the site rules again…");
  try {
    const reply = await chrome.runtime.sendMessage({ type: "refreshRules" });
    if (reply && reply.error) toast(`The rules did not load: ${reply.error}`);
  } catch (err) {
    toast("PornGuard AI is not running. Reload the extension.");
  }
  showRules();
});

chrome.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.ruleMode || changes.ruleError) showRules();
  if (changes.settings) showEngine();
});

// ------------------------------------------------------------- incognito

async function showIncognito() {
  let allowed = false;
  try {
    allowed = await chrome.extension.isAllowedIncognitoAccess();
  } catch (err) {
    allowed = false;
  }
  $("incognitoBadge").textContent = allowed ? "On" : "Off";
  $("incognitoText").textContent = allowed
    ? "PornGuard AI also works in private windows."
    : "Not allowed yet. Open the browser settings and turn on 'Allow in Incognito'.";
}

$("incognitoButton").addEventListener("click", () => {
  chrome.tabs.create({ url: `chrome://extensions/?id=${chrome.runtime.id}` });
});

// The timer countdown. Every second is enough for a minute counter.
setInterval(() => {
  if (!settings) return;
  const locked = isLocked(settings);
  if (!locked && !$("lockBanner").hidden) render();
  else if (locked) render();
}, 15000);

// ------------------------------------------------------------------- init

async function init() {
  settings = await getSettings();
  $("version").textContent = chrome.runtime.getManifest().version;
  render();
  showRules();
  showIncognito();
  warmEngine();
}

init();

// ---------------------------------------------------------------- bulk import/export

let bulkPending = null;

function parseBulk(text, isAllow) {
  const lines = String(text || "").split(/\r?\n/);
  const total = lines.length;
  const valid = [];
  const seen = new Set();
  const invalid = [];
  const duplicates = [];
  const existing = new Set(settings?.[isAllow ? "allowList" : "customBlock"] || []);
  const already = [];
  let suffixRejects = 0;
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const host = normalizeDomain(line);
    if (!host || isPublicSuffix(host)) {
      if (host === "" && isPublicSuffix(line)) suffixRejects += 0;
      if (isPublicSuffix(line)) suffixRejects += 1;
      invalid.push(line);
      continue;
    }
    if (seen.has(host)) { duplicates.push(host); continue; }
    seen.add(host);
    if (existing.has(host)) already.push(host);
    else valid.push(host);
  }
  // Count public-suffix rejections separately among invalid.
  let ps = 0;
  for (const v of invalid) { if (isPublicSuffix(v)) ps += 1; }
  return { total, valid, invalid, duplicates, already, publicSuffixRejects: ps };
}

function renderBulkPreview(info) {
  const out = $("bulkPreviewOut");
  out.textContent =
    `Total lines: ${info.total}\n` +
    `Valid new entries: ${info.valid.length}\n` +
    `Duplicates in input: ${info.duplicates.length}\n` +
    `Already present: ${info.already.length}\n` +
    `Invalid entries: ${info.invalid.length}\n` +
    `Public-suffix rejections: ${info.publicSuffixRejects}\n` +
    (info.invalid.length ? `Invalid: ${info.invalid.slice(0, 10).join(", ")}${info.invalid.length > 10 ? "..." : ""}` : "");
}

$("bulkPreview").addEventListener("click", () => {
  const isAllow = listTab === "allow";
  const info = parseBulk($("bulkInput").value, isAllow);
  bulkPending = info;
  renderBulkPreview(info);
  $("bulkApply").disabled = info.valid.length === 0 && info.already.length === 0;
});

$("bulkApply").addEventListener("click", async () => {
  if (!bulkPending) return;
  const isAllow = listTab === "allow";
  const key = isAllow ? "allowList" : "customBlock";
  const mode = $("bulkMode").value;
  const current = settings?.[key] || [];
  const incoming = [...bulkPending.valid, ...bulkPending.already];
  const next = mode === "replace" ? Array.from(new Set(incoming)) : Array.from(new Set([...current, ...incoming]));
  // Conservative cap: 200 entries.
  if (next.length > 200) {
    toast("Import exceeds the 200-entry limit.");
    return;
  }
  settings = await saveSettings({ [key]: next });
  await chrome.runtime.sendMessage({ type: "refreshRules" }).catch(() => {});
  render();
  showEngine?.();
  toast(`Imported ${bulkPending.valid.length} new entries.`);
  bulkPending = null;
  $("bulkApply").disabled = true;
});

$("bulkExport").addEventListener("click", () => {
  const isAllow = listTab === "allow";
  const key = isAllow ? "allowList" : "customBlock";
  const entries = settings?.[key] || [];
  const blob = new Blob([entries.join("\n") + (entries.length ? "\n" : "")], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${key}.txt`;
  a.click();
  URL.revokeObjectURL(url);
});

// ---------------------------------------------------------------- diagnostics

let diagPending = null;

async function buildDiagnostic() {
  const s = await getSettings();
  let engine = {};
  try { engine = await chrome.runtime.sendMessage({ type: "engineStatus" }) || {}; } catch (e) { engine = { error: "unavailable" }; }
  return {
    generatedAt: new Date().toISOString(),
    extensionVersion: chrome.runtime.getManifest().version,
    buildType: "model-free",
    protectionEnabled: Boolean(s.enabled),
    blockAdult: Boolean(s.blockAdult),
    ruleEngineAvailable: Boolean(engine && !engine.error),
    activeRuleCount: Number(engine.ruleCount || 0),
    customBlockedCount: (s.customBlock || []).length,
    allowlistedCount: (s.allowList || []).length,
    aiAvailable: Boolean(aiAvailable),
    featureAvailability: {
      domainBlocking: true,
      keywordBlocking: true,
      aiImageDetection: Boolean(aiAvailable),
    },
    errorCategories: engine.error ? [engine.error] : [],
  };
}

$("diagPreview").addEventListener("click", async () => {
  diagPending = await buildDiagnostic();
  $("diagOut").textContent = JSON.stringify(diagPending, null, 2);
  $("diagDownload").disabled = false;
});

$("diagDownload").addEventListener("click", () => {
  if (!diagPending) return;
  const blob = new Blob([JSON.stringify(diagPending, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "pornguard-diagnostics.json";
  a.click();
  URL.revokeObjectURL(url);
});

// ---------------------------------------------------------------- settings backup/restore

import { DEFAULTS } from "./settings.js";

const BACKUP_SCHEMA_VERSION = 1;
let backupPending = null;

function approvedKeys() { return Object.keys(DEFAULTS); }

function validateBackup(obj) {
  const errors = [];
  if (!obj || typeof obj !== "object" || Array.isArray(obj)) {
    return { ok: false, errors: ["Backup must be a JSON object."], settings: null };
  }
  if (obj.schemaVersion !== BACKUP_SCHEMA_VERSION) {
    errors.push(`Unsupported schema version: ${obj.schemaVersion}`);
  }
  if (!obj.settings || typeof obj.settings !== "object" || Array.isArray(obj.settings)) {
    errors.push("Missing or invalid settings object.");
    return { ok: false, errors, settings: null };
  }
  const incoming = obj.settings;
  const unknown = Object.keys(incoming).filter((k) => !approvedKeys().includes(k));
  if (unknown.length) errors.push(`Unknown fields: ${unknown.join(", ")}`);

  const next = {};
  for (const key of approvedKeys()) {
    if (incoming[key] === undefined) { next[key] = DEFAULTS[key]; continue; }
    const val = incoming[key];
    const def = DEFAULTS[key];
    if (Array.isArray(def)) {
      if (!Array.isArray(val)) { errors.push(`${key} must be an array.`); continue; }
      const cleaned = [];
      for (const item of val) {
        const host = cleanDomain(item);
        if (!host) { errors.push(`Invalid domain in ${key}: ${item}`); continue; }
        if (key === "allowList" && isPublicSuffix(host)) { errors.push(`Public suffix not allowed in allowList: ${host}`); continue; }
        if (!cleaned.includes(host)) cleaned.push(host);
      }
      next[key] = cleaned;
    } else if (def && typeof def === "object" && !Array.isArray(def)) {
      if (!val || typeof val !== "object" || Array.isArray(val)) { errors.push(`${key} must be an object.`); continue; }
      next[key] = { ...def, ...val };
    } else if (typeof def === "boolean") {
      if (typeof val !== "boolean") { errors.push(`${key} must be boolean.`); continue; }
      next[key] = val;
    } else if (typeof def === "number") {
      if (typeof val !== "number" || !Number.isFinite(val)) { errors.push(`${key} must be a number.`); continue; }
      next[key] = val;
    } else {
      if (typeof val !== "string") { errors.push(`${key} must be a string.`); continue; }
      next[key] = val;
    }
  }
  if (errors.length) return { ok: false, errors, settings: null };
  return { ok: true, errors: [], settings: next };
}

$("backupExport").addEventListener("click", async () => {
  const s = await getSettings();
  const approved = {};
  for (const key of approvedKeys()) approved[key] = s[key];
  const backup = {
    schemaVersion: BACKUP_SCHEMA_VERSION,
    exportedAt: new Date().toISOString(),
    extensionVersion: chrome.runtime.getManifest().version,
    settings: approved,
  };
  const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "pornguard-settings-backup.json";
  a.click();
  URL.revokeObjectURL(url);
});

$("backupPreview").addEventListener("click", async () => {
  const file = $("backupFile").files?.[0];
  if (!file) { toast("Choose a backup file first."); return; }
  if (file.size > 1024 * 1024) { toast("Backup file is too large."); return; }
  const text = await file.text();
  let parsed;
  try { parsed = JSON.parse(text); } catch (e) { parsed = null; }
  const res = validateBackup(parsed);
  backupPending = res.ok ? res.settings : null;
  $("backupOut").textContent = res.ok
    ? `Valid backup.\nWill replace ${Object.keys(res.settings).length} settings.\nCustom blocked: ${res.settings.customBlock.length}\nAllowlisted: ${res.settings.allowList.length}`
    : `Invalid backup:\n${res.errors.join("\n")}`;
  $("backupApply").disabled = !res.ok;
});

$("backupApply").addEventListener("click", async () => {
  if (!backupPending) return;
  const previous = await getSettings();
  try {
    settings = await saveSettings(backupPending);
    await chrome.runtime.sendMessage({ type: "refreshRules" }).catch(() => {});
    render();
    toast("Settings restored.");
  } catch (e) {
    await saveSettings(previous);
    await chrome.runtime.sendMessage({ type: "refreshRules" }).catch(() => {});
    toast("Restore failed. Previous settings restored.");
  }
  backupPending = null;
  $("backupApply").disabled = true;
});
