// PornGuard AI popup: a small panel. All settings live in the options page.

import { getSettings, saveSettings, isLocked, lockMinutesLeft, protectionState } from "./settings.js";

const $ = (id) => document.getElementById(id);

async function ask(message) {
  try {
    return await chrome.runtime.sendMessage(message);
  } catch (err) {
    return null;
  }
}

function setStatus(kind, text) {
  $("dot").className = `dot ${kind || ""}`.trim();
  $("statusText").textContent = text;
}

async function showEngine() {
  const settings = await getSettings();
  const engine = await ask({ type: "engineStatus" });
  const {
    blocklistSize,
    ruleCount,
    ruleMode = "off",
    ruleError = "",
  } = await chrome.storage.local.get([
    "blocklistSize",
    "ruleCount",
    "ruleMode",
    "ruleError",
  ]);
  const status = protectionState({
    enabled: settings.enabled,
    engine,
    ruleMode,
    ruleError,
  });

  if (status.state === "operational") {
    const sites = blocklistSize ? `${blocklistSize} sites on the list. ` : "";
    const rules = ruleCount ? `${ruleCount} rules active. ` : "";
    $("subtitle").textContent = "AI content blocker";
    setStatus(status.tone, `AI ready. ${sites}${rules}${engine.remembered || 0} flagged items remembered.`);
    return status.done;
  }
  if (status.state === "model_free") $("subtitle").textContent = "Site blocker · AI images off (dev build)";
  else if (status.state === "ai_unavailable") $("subtitle").textContent = "Site blocker · AI off";
  else if (status.state === "disabled") $("subtitle").textContent = "Protection off";
  else if (status.state === "partial") $("subtitle").textContent = "Partial protection";
  else if (status.state === "rules_unavailable") $("subtitle").textContent = "Site blocking off";
  else if (status.state === "starting") $("subtitle").textContent = "AI content blocker";
  else $("subtitle").textContent = "AI content blocker";
  setStatus(status.tone, status.text);
  return status.done;
}

async function showStats() {
  const { stats } = await chrome.storage.local.get("stats");
  if (!stats || !stats.scanned) {
    $("stats").textContent = "No scans yet.";
    return;
  }
  $("stats").textContent = `${stats.scanned} items checked, ${stats.blocked} blocked.`;
}

// Start the model now, so the first page is not slow.
async function warmEngine() {
  const ready = await showEngine();
  if (ready) return;
  await ask({ type: "warmUp" });
  let tries = 0;
  const timer = setInterval(async () => {
    tries += 1;
    const done = await showEngine();
    if (done || tries > 20) clearInterval(timer);
  }, 700);
}

async function init() {
  let settings = await getSettings();
  $("enabled").checked = settings.enabled;
  if (isLocked(settings)) {
    $("enabled").disabled = true;
    $("enabled").title = `Locked for ${lockMinutesLeft(settings)} more minutes.`;
  }

  $("enabled").addEventListener("change", async (event) => {
    const on = event.target.checked;
    if (!on) {
      if (isLocked(settings)) {
        event.target.checked = true;
        return;
      }
      if (settings.longSentence) {
        event.target.checked = true;
        setStatus("", "Turn protection off in the settings page. It asks for a sentence.");
        return;
      }
    }
    settings = await saveSettings({ enabled: on });
    if (on) await warmEngine();
    else await showEngine();
  });

  $("dashboard").addEventListener("click", () => {
    chrome.tabs.create({ url: chrome.runtime.getURL("dashboard.html") });
    window.close();
  });

  $("settings").addEventListener("click", () => {
    chrome.runtime.openOptionsPage();
    window.close();
  });

  $("clearLocalData").addEventListener("click", async () => {
    const button = $("clearLocalData");
    if (!window.confirm(
      "This deletes all PornGuard AI local settings, custom rules, activity and media memory, removes dynamic blocking rules, turns protection off, and revokes privacy consent. Continue?"
    )) return;
    button.disabled = true;
    button.textContent = "Clearing local data...";
    const result = await ask({ type: "clearLocalPrivacyData" });
    if (result && result.ok === true) {
      button.textContent = "Local data cleared; consent revoked";
      await showEngine();
      await showStats();
    } else {
      button.textContent = "Clear failed — try again";
    }
    button.disabled = false;
  });

  $("forget").addEventListener("click", async () => {
    await ask({ type: "forgetMemory" });
    $("forget").textContent = "Memory cleared";
    await showEngine();
    setTimeout(() => {
      $("forget").textContent = "Clear media memory";
    }, 1800);
  });

  await warmEngine();
  await showStats();
}

init();
