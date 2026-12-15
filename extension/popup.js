// PornGuard AI popup: a small panel. All settings live in the options page.

import { getSettings, saveSettings, isLocked, lockMinutesLeft } from "./settings.js";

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
  const status = await ask({ type: "engineStatus" });
  const { blocklistSize, ruleCount } = await chrome.storage.local.get([
    "blocklistSize",
    "ruleCount",
  ]);

  if (!status) {
    setStatus("bad", "PornGuard AI is not running. Reload the extension.");
    return true;
  }
  if (status.unavailable) {
    setStatus("bad", "This browser cannot run the AI. Site blocking still works.");
    return true;
  }
  if (status.ready) {
    const sites = blocklistSize ? `${blocklistSize} sites on the list. ` : "";
    const rules = ruleCount ? `${ruleCount} rules active. ` : "";
    setStatus("ok", `AI ready. ${sites}${rules}${status.remembered || 0} flagged items remembered.`);
    return true;
  }
  setStatus("", "AI starting. The first check takes a few seconds.");
  return false;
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
  const settings = await getSettings();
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
    await saveSettings({ enabled: on });
  });

  $("settings").addEventListener("click", () => {
    chrome.runtime.openOptionsPage();
    window.close();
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
