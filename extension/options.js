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
  applyProtectionProfile,
} from "./settings.js";
import { normalizeDomain, isPublicSuffix } from "./domains.js";
import { BACKUP_SCHEMA_VERSION, approvedKeys, validateBackup } from "./backup.js";
import { authorizeMutation, confirmationMatches } from "./commitment.js";
import { serializeSiteList, parseSiteListText } from "./site_export.js";
import { buildDiagnostic as buildDiagnosticReport } from "./diagnostics.js";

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
    sentenceResolve(Boolean(ok) && confirmationMatches($("sentenceInput").value));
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

// Shared commitment policy for every protected legacy write. Returns true
// only when the timer lock and, for protection-weakening changes, the Long
// Sentence confirmation allow the write.
async function authorizePatch(patch) {
  let current = await getSettings();
  settings = current;
  let decision = authorizeMutation(current, patch);
  if (!decision.allowed && decision.code === "long-sentence") {
    const ok = await askSentence();
    if (!ok) {
      toast("Change refused: the confirmation sentence was not accepted. No change was saved.");
      return false;
    }
    current = await getSettings();
    settings = current;
    decision = authorizeMutation(current, patch, { confirmationText: CONFIRM_SENTENCE });
  }
  if (!decision.allowed) {
    toast(decision.message);
    return false;
  }
  return true;
}

function bindSwitch(id, key, isProtected = true) {
  const input = $(id);
  input.addEventListener("change", async () => {
    const wanted = input.checked;
    const patch = { [key]: wanted };
    if (isProtected && !(await authorizePatch(patch))) {
      const latest = await getSettings();
      settings = latest;
      input.checked = Boolean(latest[key]);
      render();
      return;
    }
    try {
      settings = await saveSettings(patch);
    } catch (err) {
      toast(err.message || "Settings could not be saved.");
      input.checked = Boolean((await getSettings())[key]);
      return;
    }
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
  $("fAiSiteExit").value = settings.aiSiteExitMode || "off";
  $("fSensitivity").value = settings.sensitivity;
  $("fMode").value = settings.mode;
  ["protectionProfile", "fProtectionProfile", "fProfile"].forEach((id) => {
    const sel = $(id);
    if (sel) sel.value = settings.moderationProfile || "balanced";
  });

  $("fEnabled").disabled = locked;
  $("fAdult").disabled = locked;
  $("fShorts").disabled = locked;
  $("fSafeSearch").disabled = locked;
  $("fSentence").disabled = locked;
  $("fSensitivity").disabled = locked || !aiAvailable;
  $("fMode").disabled = locked || !aiAvailable;
  $("fReveal").disabled = locked || !aiAvailable;
  $("fAiSiteExit").disabled = locked || !aiAvailable;
  document.querySelectorAll("[data-category]").forEach((box) => {
    box.checked = Boolean(settings.categories[box.dataset.category]);
    box.disabled = locked;
  });

  // Timer banner
  const banner = $("lockBanner");
  banner.hidden = !locked;
  if (locked) {
    $("lockText").textContent = `Protected settings are locked for ${lockMinutesLeft(settings)} more minute(s). Protected changes are refused until the timer ends.`;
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
  syncCustomSelects();
}

function entryHostname(value) {
  if (value && typeof value === "object" && !Array.isArray(value)) return value.hostname || value.domain || value.host || "";
  return String(value || "");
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

  for (const item of items) {
    const domain = entryHostname(item);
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
      const next = (settings[key] || []).filter((d) => entryHostname(d) !== domain);
      if (!(await authorizePatch({ [key]: next }))) return;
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
bindSwitch("fQuotes", "quotes", true);
bindSwitch("fSentence", "longSentence", false);
bindSwitch("fReveal", "revealSuggestive", true);

$("fAiSiteExit").addEventListener("change", async (event) => {
  const patch = { aiSiteExitMode: event.target.value };
  if (!(await authorizePatch(patch))) {
    settings = await getSettings();
    event.target.value = settings.aiSiteExitMode || "off";
    return;
  }
  try {
    settings = await saveSettings(patch);
  } catch (err) {
    settings = await getSettings();
    event.target.value = settings.aiSiteExitMode || "off";
    toast(String(err && err.message ? err.message : "Could not save site-exit setting."));
    return;
  }
  toast("AI site-exit setting saved.");
});

$("fSensitivity").addEventListener("change", async (event) => {
  const patch = { sensitivity: event.target.value };
  if (!(await authorizePatch(patch))) {
    settings = await getSettings();
    event.target.value = settings.sensitivity || "medium";
    return;
  }
  settings = await saveSettings(patch);
});

$("fMode").addEventListener("change", async (event) => {
  const patch = { mode: event.target.value };
  if (!(await authorizePatch(patch))) {
    settings = await getSettings();
    event.target.value = settings.mode || "blur";
    return;
  }
  settings = await saveSettings(patch);
});

["protectionProfile", "fProtectionProfile", "fProfile"].forEach((id) => {
  const sel = $(id);
  if (!sel) return;
  sel.addEventListener("change", async (event) => {
    const profile = event.target.value;
    const current = await getSettings();
    const patch = applyProtectionProfile(profile, current);
    if (!patch) {
      toast("Invalid protection profile.");
      settings = await getSettings();
      ["protectionProfile", "fProtectionProfile", "fProfile"].forEach((x) => {
        const s2 = $(x);
        if (s2) s2.value = settings.moderationProfile || "balanced";
      });
      return;
    }
    if (!(await authorizePatch(patch))) {
      settings = await getSettings();
      ["protectionProfile", "fProtectionProfile", "fProfile"].forEach((x) => {
        const s2 = $(x);
        if (s2) s2.value = settings.moderationProfile || "balanced";
      });
      return;
    }
    try {
      settings = await saveSettings(patch);
    } catch (err) {
      toast(err.message || "Settings could not be saved.");
      settings = await getSettings();
      return;
    }
    ["protectionProfile", "fProtectionProfile", "fProfile"].forEach((x) => {
      const s2 = $(x);
      if (s2) s2.value = settings.moderationProfile || "balanced";
    });
    render();
    toast("Protection profile saved.");
  });
});

document.querySelectorAll("[data-category]").forEach((input) => {
  input.addEventListener("change", async () => {
    const name = input.dataset.category;
    const on = input.checked;
    const patch = { categories: { ...settings.categories, [name]: on } };
    if (!(await authorizePatch(patch))) {
      settings = await getSettings();
      input.checked = Boolean(settings.categories && settings.categories[name]);
      render();
      return;
    }
    settings = await saveSettings(patch);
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
  if ((settings[key] || []).some((d) => entryHostname(d) === domain)) {
    toast("That site is already in the list.");
    return;
  }
  if ((settings[key] || []).length >= 200) {
    toast("This list has reached the 200-entry limit.");
    return;
  }
  if (listTab === "allow" && isPublicSuffix(domain)) {
    toast("Public suffixes cannot be allowlisted.");
    return;
  }
  const entry = {
    id: (crypto.randomUUID ? crypto.randomUUID() : `web-${Date.now()}-${Math.random().toString(36).slice(2)}`),
    hostname: domain,
    enabled: true,
    includeSubdomains: true,
    createdAt: Date.now(),
  };
  const patch = { [key]: [...(settings[key] || []), entry] };
  if (!(await authorizePatch(patch))) return;
  settings = await saveSettings(patch);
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
  $("fAiSiteExit").disabled = lockedNow || !aiAvailable;
  syncCustomSelects();
  if (status.state === "operational") {
    $("stateText").textContent = "Protection active";
    $("adultDesc").textContent = "Supported images and video frames are checked locally. Website filtering uses your own blocked-site and keyword rules; no bundled adult-domain list is included.";
  } else if (status.state === "model_free") {
    $("stateText").textContent = "Protection active · some checks unavailable in this build";
    $("adultDesc").textContent =
      "Image checks are unavailable in this build. Your custom website and keyword rules still work; pictures and videos are not checked.";
  } else if (status.state === "ai_unavailable") {
    $("stateText").textContent = "Protection active · some checks unavailable";
    $("adultDesc").textContent =
      "Image checks cannot run in this browser session. Website and keyword rules still work.";
  } else if (status.state === "partial") {
    $("stateText").textContent = "Protection partially available";
    $("adultDesc").textContent = "Protection is partial. Some site rules or image checks are limited.";
  } else if (status.state === "disabled") {
    $("stateText").textContent = "Protection off";
    $("adultDesc").textContent = "Protection is off. Site rules and image checks are paused.";
  } else {
    $("stateText").textContent = "Checking protection status…";
    $("adultDesc").textContent = "Supported images and video frames are checked locally when available.";
  }
  return status.done;
}


// ------------------------------------------------------------ rule status

// The worker writes `ruleMode` and `ruleError` when it sets the network rules.
// A refused rule must not stay silent: the page then shows nothing works.
async function showRules() {
  let state = {
    ruleMode: "off",
    ruleError: "",
    adultRulesetStatus: { requested: false, enabled: false, error: "" },
  };
  try {
    state = await chrome.storage.local.get({
      ruleMode: "off",
      ruleError: "",
      adultRulesetStatus: { requested: false, enabled: false, error: "" },
    });
  } catch (err) {
    state = {
      ruleMode: "off",
      ruleError: "could-not-read-rule-status",
      adultRulesetStatus: { requested: false, enabled: false, error: "could-not-read-rule-status" },
    };
  }
  const banner = $("ruleBanner");
  const text = $("ruleText");
  if (state.ruleMode === "failed") {
    banner.hidden = false;
    text.textContent = `PornGuard AI could not set its site rules, so no website is blocked. Browser error: ${state.ruleError || "unknown"}`;
    return;
  }
  if (state.adultRulesetStatus && state.adultRulesetStatus.requested &&
      (!state.adultRulesetStatus.enabled || state.adultRulesetStatus.error)) {
    banner.hidden = false;
    text.textContent = `The large adult-domain ruleset is not fully active. Curated website rules and AI media checks may still work, but domain-list coverage is reduced. Browser details: ${state.adultRulesetStatus.error || "ruleset not enabled"}`;
    return;
  }
  if (state.ruleMode === "block" && state.ruleError) {
    banner.hidden = false;
    text.textContent = `The browser refused the block page link. Websites are blocked without the block page. Browser error: ${state.ruleError}`;
    return;
  }
  if (state.ruleError) {
    banner.hidden = false;
    text.textContent = `Some website-protection rules did not load. Other protection layers may still work. Browser details: ${state.ruleError}`;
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
  if (changes.ruleMode || changes.ruleError || changes.adultRulesetStatus) showRules();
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

  const openDashboard = document.getElementById("openDashboard");
  if (openDashboard) {
    openDashboard.addEventListener("click", () => {
      chrome.tabs.create({ url: chrome.runtime.getURL("dashboard.html") });
    });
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

// --------------------------------------------------------- custom dropdowns
const customSelects = new Map();

function closeCustomSelect(select, returnFocus = false) {
  const entry = customSelects.get(select);
  if (!entry) return;
  entry.wrapper.classList.remove("open");
  entry.menu.hidden = true;
  entry.trigger.setAttribute("aria-expanded", "false");
  if (returnFocus) entry.trigger.focus();
}

function syncCustomSelects() {
  for (const [select, entry] of customSelects) {
    const selected = select.options[select.selectedIndex];
    entry.value.textContent = selected ? selected.textContent.trim() : "Choose an option";
    entry.trigger.disabled = Boolean(select.disabled);
    entry.trigger.setAttribute("aria-disabled", String(Boolean(select.disabled)));
    entry.options.forEach((optionNode) => {
      const selectedNow = optionNode.dataset.value === select.value;
      optionNode.setAttribute("aria-selected", String(selectedNow));
    });
    if (select.disabled) closeCustomSelect(select);
  }
}

function enhanceSettingsSelects() {
  const selects = Array.from(document.querySelectorAll("select")).filter((select) => !select.closest("[hidden]"));
  for (const select of selects) {
    if (customSelects.has(select)) continue;
    if (!select.id) select.id = "settingsSelect" + String(customSelects.size + 1);
    const wrapper = document.createElement("div");
    wrapper.className = "custom-select";
    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.id = select.id + "CustomTrigger";
    trigger.className = "custom-select-trigger";
    trigger.setAttribute("role", "combobox");
    trigger.setAttribute("aria-haspopup", "listbox");
    trigger.setAttribute("aria-expanded", "false");
    trigger.setAttribute("aria-controls", select.id + "CustomMenu");
    const value = document.createElement("span");
    value.className = "custom-select-value";
    const chevron = document.createElement("span");
    chevron.className = "custom-select-chevron";
    chevron.setAttribute("aria-hidden", "true");
    chevron.innerHTML = '<svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg>';
    trigger.append(value, chevron);

    const label = Array.from(document.querySelectorAll("label[for]")).find((node) => node.htmlFor === select.id);
    if (label) {
      if (!label.id) label.id = select.id + "Label";
      label.htmlFor = trigger.id;
      trigger.setAttribute("aria-labelledby", label.id);
    } else {
      trigger.setAttribute("aria-label", select.getAttribute("aria-label") || select.id);
    }

    const menu = document.createElement("div");
    menu.className = "custom-select-menu";
    menu.id = select.id + "CustomMenu";
    menu.setAttribute("role", "listbox");
    menu.setAttribute("aria-label", label ? label.textContent.trim() : (select.getAttribute("aria-label") || select.id));
    menu.hidden = true;
    const optionNodes = [];
    Array.from(select.options).forEach((option) => {
      const item = document.createElement("div");
      item.className = "custom-select-option";
      item.setAttribute("role", "option");
      item.tabIndex = -1;
      item.dataset.value = option.value;
      const textNode = document.createElement("span");
      textNode.textContent = option.textContent.trim();
      const check = document.createElement("span");
      check.className = "custom-select-check";
      check.setAttribute("aria-hidden", "true");
      check.textContent = "✓";
      item.append(textNode, check);
      item.addEventListener("click", () => {
        if (select.disabled || option.disabled) return;
        select.value = option.value;
        select.dispatchEvent(new Event("change", { bubbles: true }));
        syncCustomSelects();
        closeCustomSelect(select, true);
      });
      item.addEventListener("keydown", (event) => {
        const index = optionNodes.indexOf(item);
        if (event.key === "ArrowDown" || event.key === "ArrowUp") {
          event.preventDefault();
          const delta = event.key === "ArrowDown" ? 1 : -1;
          optionNodes[(index + delta + optionNodes.length) % optionNodes.length]?.focus();
        } else if (event.key === "Home" || event.key === "End") {
          event.preventDefault();
          optionNodes[event.key === "Home" ? 0 : optionNodes.length - 1]?.focus();
        } else if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          item.click();
        } else if (event.key === "Escape") {
          event.preventDefault();
          closeCustomSelect(select, true);
        }
      });
      optionNodes.push(item);
      menu.appendChild(item);
    });

    select.classList.add("custom-select-source");
    select.tabIndex = -1;
    select.setAttribute("aria-hidden", "true");
    const parent = select.parentNode;
    parent.insertBefore(wrapper, select);
    wrapper.append(select, trigger, menu);
    const entry = { wrapper, trigger, menu, value, options: optionNodes };
    customSelects.set(select, entry);
    select.addEventListener("change", syncCustomSelects);

    const open = (focusSelected = true) => {
      for (const [other] of customSelects) if (other !== select) closeCustomSelect(other);
      if (select.disabled) return;
      wrapper.classList.add("open");
      menu.hidden = false;
      trigger.setAttribute("aria-expanded", "true");
      const selectedIndex = Math.max(0, optionNodes.findIndex((node) => node.dataset.value === select.value));
      (focusSelected ? optionNodes[selectedIndex] : optionNodes[0])?.focus();
    };
    trigger.addEventListener("click", () => {
      if (menu.hidden) open(true);
      else closeCustomSelect(select);
    });
    trigger.addEventListener("keydown", (event) => {
      if (event.key === "ArrowDown" || event.key === "ArrowUp" || event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        if (menu.hidden) open(event.key !== "ArrowDown" || true);
        else optionNodes[0]?.focus();
      } else if (event.key === "Escape" && !menu.hidden) {
        event.preventDefault();
        closeCustomSelect(select);
      }
    });
    wrapper.addEventListener("focusout", () => {
      window.setTimeout(() => {
        if (!wrapper.contains(document.activeElement)) closeCustomSelect(select);
      }, 0);
    });
  }
  syncCustomSelects();
}

document.addEventListener("pointerdown", (event) => {
  for (const [select, entry] of customSelects) {
    if (!entry.wrapper.contains(event.target)) closeCustomSelect(select);
  }
});

// ------------------------------------------------------- settings navigation
(function bindSettingsNavigation() {
  const sidebar = $("settingsSidebar");
  const toggle = $("settingsMenuToggle");
  const scrim = $("settingsScrim");
  const links = Array.from(document.querySelectorAll(".section-nav a[href^='#']"));
  const compact = () => window.matchMedia("(max-width: 860px)").matches;
  const setOpen = (open) => {
    document.body.classList.toggle("settings-nav-open", open);
    if (toggle) toggle.setAttribute("aria-expanded", String(open));
    if (sidebar) sidebar.setAttribute("aria-hidden", String(compact() && !open));
    if (open) sidebar?.querySelector("a[href]")?.focus();
    else if (toggle && compact()) toggle.focus();
  };
  toggle?.addEventListener("click", () => setOpen(true));
  scrim?.addEventListener("click", () => setOpen(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && document.body.classList.contains("settings-nav-open")) setOpen(false);
  });
  window.addEventListener("resize", () => {
    if (!compact()) {
      document.body.classList.remove("settings-nav-open");
      toggle?.setAttribute("aria-expanded", "false");
      sidebar?.removeAttribute("aria-hidden");
    } else if (!document.body.classList.contains("settings-nav-open")) {
      sidebar?.setAttribute("aria-hidden", "true");
    }
  });
  const activate = (targetId) => {
    for (const link of links) {
      const active = link.getAttribute("href") === "#" + targetId;
      if (active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  };
  links.forEach((link) => link.addEventListener("click", () => {
    activate(link.getAttribute("href").slice(1));
    if (compact()) setOpen(false);
  }));
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      const visible = entries.filter((entry) => entry.isIntersecting)
        .sort((a, b) => b.intersectionRatio - a.intersectionRatio);
      if (visible[0]) activate(visible[0].target.id);
    }, { rootMargin: "-16% 0px -68% 0px", threshold: [0, 0.15, 0.4, 0.7] });
    for (const link of links) {
      const target = document.getElementById(link.getAttribute("href").slice(1));
      if (target) observer.observe(target);
    }
  }
  activate(links[0]?.getAttribute("href").slice(1) || "contentProtection");
  if (compact()) sidebar?.setAttribute("aria-hidden", "true");

  const dashboardButton = $("settingsDashboardNav");
  dashboardButton?.addEventListener("click", () => {
    chrome.tabs.create({ url: chrome.runtime.getURL("dashboard.html") });
  });
})();

// ------------------------------------------------------------------- init

enhanceSettingsSelects();

async function init() {
  settings = await getSettings();
  $("version").textContent = chrome.runtime.getManifest().version;
  render();
  showRules();
  showIncognito();
  // Read availability for dependent controls; do not initialize the model from Settings.
  showEngine();
}

init();

// ---------------------------------------------------------------- bulk import/export

let bulkPending = null;

function parseBulk(text, isAllow) {
  const key = isAllow ? "allowList" : "customBlock";
  const current = settings?.[key] || [];
  const existing = new Set(current.map((d) => cleanDomain(entryHostname(d))).filter(Boolean));
  const parsed = parseSiteListText(text, { isAllow });
  const valid = [];
  const already = [];
  for (const entry of parsed.entries) {
    if (existing.has(entry.hostname)) already.push(entry);
    else valid.push(entry);
  }
  const rawLines = String(text || "").split(/\r?\n/);
  let publicSuffixRejects = 0;
  for (const line of parsed.invalid) {
    const host = cleanDomain(line.replace(/^[!=]+\s*/, ""));
    if (isPublicSuffix(host)) publicSuffixRejects += 1;
  }
  return {
    total: rawLines.length,
    valid,
    invalid: parsed.invalid,
    duplicates: parsed.duplicates,
    already,
    publicSuffixRejects,
  };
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
  const existingByHost = new Map(current.map((d) => [cleanDomain(entryHostname(d)), d]));
  const toEntry = (parsed) => ({
    id: (crypto.randomUUID ? crypto.randomUUID() : `web-${Date.now()}-${Math.random().toString(36).slice(2)}`),
    hostname: parsed.hostname,
    enabled: parsed.enabled !== false,
    includeSubdomains: parsed.includeSubdomains !== false,
    createdAt: Date.now(),
  });
  const validEntries = bulkPending.valid.map(toEntry);
  const incoming = mode === "replace"
    ? [
        ...validEntries,
        ...bulkPending.already.map((parsed) => existingByHost.get(parsed.hostname) || toEntry(parsed)),
      ]
    : [...current, ...validEntries];
  const seen = new Set();
  const next = incoming.filter((entry) => {
    const host = cleanDomain(entryHostname(entry));
    if (!host || seen.has(host)) return false;
    seen.add(host);
    return true;
  });
  // Conservative cap: 200 entries.
  if (next.length > 200) {
    toast("Import exceeds the 200-entry limit.");
    return;
  }
  const patch = { [key]: next };
  if (!(await authorizePatch(patch))) return;
  settings = await saveSettings(patch);
  const res = await chrome.runtime.sendMessage({ type: "refreshRules" }).catch((e) => ({ error: String(e) }));
  render();
  showEngine?.();
  if (res && res.error) toast(`Imported ${bulkPending.valid.length} new entries, but rule update failed: ${res.error}`);
  else toast(`Imported ${bulkPending.valid.length} new entries.`);
  bulkPending = null;
  $("bulkApply").disabled = true;
});

$("bulkExport").addEventListener("click", () => {
  const isAllow = listTab === "allow";
  const key = isAllow ? "allowList" : "customBlock";
  const entries = settings?.[key] || [];
  const blob = new Blob([serializeSiteList(entries)], { type: "text/plain" });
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
  let stored = {};
  try {
    stored = await chrome.storage.local.get({ activity: null, ruleMode: "", ruleError: "" });
  } catch (e) {
    stored = {};
  }
  return buildDiagnosticReport({
    settings: s,
    engine,
    aiAvailable,
    extensionVersion: chrome.runtime.getManifest().version,
    ruleMode: stored.ruleMode || "",
    ruleError: stored.ruleError || "",
    activity: stored.activity || null,
  });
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

let backupPending = null;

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
  if (!(await authorizePatch(backupPending))) {
    $("backupOut").textContent = "Restore refused by the commitment policy. Existing settings were kept.";
    backupPending = null;
    $("backupApply").disabled = true;
    return;
  }
  let applied = false;
  try {
    settings = await saveSettings(backupPending);
    applied = true;
    const res = await chrome.runtime.sendMessage({ type: "refreshRules" }).catch((e) => ({ error: String(e) }));
    if (res && res.error) throw new Error(res.error);
    render();
    toast("Settings restored.");
  } catch (e) {
    try { await saveSettings(previous); } catch (_) {}
    await chrome.runtime.sendMessage({ type: "refreshRules" }).catch(() => {});
    settings = previous;
    render();
    toast(applied ? "Restore failed. Previous settings restored." : "Restore failed. Previous settings kept.");
  }
  backupPending = null;
  $("backupApply").disabled = true;
});

// Standalone model diagnostics were removed from Settings.
// Runtime state still drives the protection summary and the advanced diagnostic export.
