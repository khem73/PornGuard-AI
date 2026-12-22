// PornGuard AI block page. The network rule sends the page here, and puts the
// blocked address in `?u=`, so the user sees which site it was.

import { getSettings } from "./settings.js";

const QUOTES = [
  "The habit you feed today is the life you live tomorrow.",
  "You do not need this page. You need the person you are becoming.",
  "One minute of control now is one hour of calm later.",
  "Strong is a choice you make again and again.",
  "Close the tab. Keep the goal.",
  "You are not missing anything. You are gaining time.",
  "The urge passes. The decision stays.",
  "Your future self is watching. Make them proud.",
];

const $ = (id) => document.getElementById(id);

function blockedAddress() {
  const params = new URLSearchParams(location.search);
  let value = params.get("u") || "";
  if (value) {
    try {
      value = decodeURIComponent(value);
    } catch (err) {
      // Keep the raw text.
    }
  }
  return value;
}

function hostOf(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch (err) {
    return "";
  }
}

async function init() {
  const params = new URLSearchParams(location.search);
  const reason = params.get("reason") || "";
  const address = blockedAddress();
  const host = hostOf(address);
  const aiCategory = reason === "ai-explicit"
    ? "explicit"
    : reason === "ai-suggestive"
      ? "suggestive"
      : "";

  if (aiCategory) {
    $("blockTitle").textContent = "AI Protection Triggered";
    $("blockDescription").textContent = "PornGuard AI detected content matching your protection settings and left the website.";
    $("host").textContent = aiCategory === "explicit"
      ? "Detected category: Explicit content."
      : "Detected category: Suggestive content.";
    $("back").textContent = "Close this tab";
  } else {
    $("host").textContent = host ? `${host} is on the block list.` : "This website matches your block list.";
  }

  let settings = null;
  try {
    settings = await getSettings();
  } catch (err) {
    settings = null;
  }
  if (!settings) return;

  if (settings.customMessage) {
    $("message").hidden = false;
    $("message").textContent = settings.customMessage;
  }
  if (settings.quotes) {
    const day = Math.floor(Date.now() / 86400000);
    $("quote").hidden = false;
    $("quote").textContent = QUOTES[day % QUOTES.length];
  }
}

function closeBlockedTab() {
  chrome.runtime.sendMessage({ type: "closeBlockTab" })
    .then((reply) => {
      if (!reply || reply.closed !== true) window.close();
    })
    .catch(() => window.close());
}

$("back").addEventListener("click", () => {
  const reason = new URLSearchParams(location.search).get("reason") || "";
  if (reason === "ai-explicit" || reason === "ai-suggestive") {
    closeBlockedTab();
  } else if (history.length > 1) {
    history.back();
  } else {
    window.close();
  }
});
$("close").addEventListener("click", () => {
  const reason = new URLSearchParams(location.search).get("reason") || "";
  if (reason === "ai-explicit" || reason === "ai-suggestive") closeBlockedTab();
  else window.close();
});

const settingsLink = $("settings");
if (settingsLink) {
  settingsLink.addEventListener("click", (event) => {
    event.preventDefault();
    chrome.runtime.openOptionsPage();
  });
}

init();
