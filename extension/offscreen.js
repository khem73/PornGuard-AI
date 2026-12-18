// PornGuard AI offscreen document: the image-analysis runtime.
//
// A service worker is stopped after about 30 seconds and does not run
// WebAssembly well, so the model lives here, in a normal page. This file is
// provider-neutral: it loads the provider named in ai_config.js and shows an
// explicit unavailable state when no model is bundled. It never answers
// "safe" without a real model result.

import { AI_CONFIG, MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";
import { createQueue } from "./queue.js";
import { validateEvidence } from "./evidence.js";

const IDLE_CLOSE_MS = 5 * 60 * 1000;
const MAX_QUEUE = 8;

let provider = null;
let providerLoading = null;
let unavailable = MODEL_FREE ? MODEL_FREE_REASON : null;
let lastWork = Date.now();

const queue = createQueue(MAX_QUEUE);

// --------------------------------------------------------------- provider

async function getProvider() {
  if (MODEL_FREE || AI_CONFIG.provider === "none") {
    unavailable = MODEL_FREE_REASON;
    throw new Error(MODEL_FREE_REASON);
  }
  if (provider) return provider;
  if (!providerLoading) {
    providerLoading = (async () => {
      const module = await import("./model_nudenet.js");
      const created = module.createProvider();
      await created.load();
      provider = created;
      return created;
    })();
  }
  try {
    return await providerLoading;
  } catch (err) {
    unavailable = String(err && err.message ? err.message : err);
    throw err;
  } finally {
    providerLoading = null;
  }
}

async function disposeProvider() {
  const active = provider;
  provider = null;
  if (active && typeof active.dispose === "function") {
    try {
      await active.dispose();
    } catch (err) {
      // Closing the page is more important than a clean release.
    }
  }
}

// The provider answer must carry valid normalized evidence for this provider.
// A missing or invalid evidence object is an error, never a safe picture.
function checkProviderResult(result) {
  if (!result || typeof result !== "object" || Array.isArray(result)) {
    return { error: "ai-failed", reason: "malformed-result" };
  }
  if (result.error) return result;
  if (result.evidence === undefined) {
    return { error: "ai-failed", reason: "missing-evidence" };
  }
  const invalid = validateEvidence(result.evidence, { knownProviders: [AI_CONFIG.provider] });
  if (invalid) return { error: "ai-failed", reason: `invalid-evidence:${invalid}` };
  if (result.evidence.provider !== AI_CONFIG.provider) {
    return { error: "ai-failed", reason: "provider-mismatch" };
  }
  if (result.evidence.model !== AI_CONFIG.model) {
    return { error: "ai-failed", reason: "model-mismatch" };
  }
  return null;
}

// Direct helper used by the browser self-test page and by other extension
// pages. It uses the same provider and returns the same verdict shape.
export async function classifyImage(bytes, sensitivity = "medium", mime = "image/jpeg") {
  const active = await getProvider();
  const result = await active.classify({ bytes, sensitivity, mime });
  const invalid = checkProviderResult(result);
  if (invalid) throw new Error(invalid.reason || invalid.error);
  return result;
}

// --------------------------------------------------------------------- queue

function enqueue(task) {
  return queue.enqueue(task).finally(() => {
    lastWork = Date.now();
  });
}

// ------------------------------------------------------------------ messages

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || msg.target !== "offscreen") return false;
  // Only extension pages (the background worker and our own pages) may talk
  // to this page. A content script runs under the web page origin, so its
  // sender.url is http/https, never chrome-extension://.
  if (sender) {
    if (typeof sender.url === "string" && sender.url.length > 0) {
      if (!sender.url.startsWith("chrome-extension://")) return false;
    } else if (sender.tab) {
      return false;
    }
  }

  if (msg.type === "classifyBytes") {
    const hasBytes64 = typeof msg.bytes64 === "string" && msg.bytes64.length > 0 && msg.bytes64.length <= 20 * 1024 * 1024;
    const hasBytes = msg.bytes instanceof Uint8Array && msg.bytes.length > 0 && msg.bytes.length <= 12 * 1024 * 1024;
    if (!hasBytes64 && !hasBytes) {
      sendResponse({ error: "invalid-request" });
      return false;
    }
    if (MODEL_FREE || AI_CONFIG.provider === "none") {
      sendResponse({ error: "ai-unavailable", reason: MODEL_FREE_REASON, modelFree: true });
      return false;
    }
    if (unavailable) {
      sendResponse({ error: "ai-unavailable", reason: unavailable });
      return false;
    }
    enqueue(async () => {
      const active = await getProvider();
      const result = await active.classify({
        bytes64: msg.bytes64,
        bytes: msg.bytes,
        mime: typeof msg.mime === "string" ? msg.mime : "image/jpeg",
        sensitivity: typeof msg.sensitivity === "string" ? msg.sensitivity : "medium",
      });
      const invalid = checkProviderResult(result);
      return invalid || result;
    })
      .then(sendResponse)
      .catch((err) => {
        const reason = String(err && err.message ? err.message : err);
        const missing = /HTTP 404/.test(reason);
        sendResponse({
          error: missing ? "ai-unavailable" : "ai-failed",
          reason: missing ? MODEL_FREE_REASON : reason,
        });
      });
    return true;
  }

  if (msg.type === "warmUp") {
    if (MODEL_FREE || AI_CONFIG.provider === "none") {
      sendResponse({ error: "ai-unavailable", reason: MODEL_FREE_REASON, modelFree: true });
      return false;
    }
    const started = performance.now();
    enqueue(async () => {
      await getProvider();
      return { ready: true, ms: Math.round(performance.now() - started) };
    })
      .then(sendResponse)
      .catch((err) => sendResponse({ error: "ai-unavailable", reason: String(err) }));
    return true;
  }

  if (msg.type === "status") {
    sendResponse({
      ready: Boolean(provider && provider.isReady()),
      loading: Boolean(providerLoading),
      unavailable,
      modelFree: MODEL_FREE,
      provider: AI_CONFIG.provider,
      queue: queue.getLength(),
      labels: MODEL_FREE ? 0 : AI_CONFIG.labelCount,
      threads: 1,
    });
    return false;
  }

  if (msg.type === "close") {
    disposeProvider().finally(() => window.close());
    return false;
  }

  return false;
});

// Close this page after 5 quiet minutes so the model does not hold memory.
let idleTimer = null;
idleTimer = setInterval(() => {
  if (queue.getLength() === 0 && Date.now() - lastWork > IDLE_CLOSE_MS) {
    clearInterval(idleTimer);
    disposeProvider().finally(() => window.close());
  }
}, 30 * 1000);

window.addEventListener("pagehide", () => {
  disposeProvider();
});
