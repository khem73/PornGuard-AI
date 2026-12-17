// PornGuard AI offscreen document: the image-analysis runtime.
//
// A service worker is stopped after about 30 seconds and does not run
// WebAssembly well, so the model lives here, in a normal page. This file is
// provider-neutral: it loads the provider named in ai_config.js and shows an
// explicit unavailable state when no model is bundled. It never answers
// "safe" without a real model result.

import { AI_CONFIG, MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";

const IDLE_CLOSE_MS = 5 * 60 * 1000;
const MAX_QUEUE = 8;

let provider = null;
let providerLoading = null;
let unavailable = MODEL_FREE ? MODEL_FREE_REASON : null;
let queueLength = 0;
let lastWork = Date.now();

const chain = { tail: Promise.resolve() };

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

// Direct helper used by the browser self-test page and by other extension
// pages. It uses the same provider and returns the same verdict shape.
export async function classifyImage(bytes, sensitivity = "medium", mime = "image/jpeg") {
  const active = await getProvider();
  return active.classify({ bytes, sensitivity, mime });
}

// --------------------------------------------------------------------- queue

function enqueue(task) {
  if (queueLength >= MAX_QUEUE) return Promise.resolve({ error: "busy" });
  queueLength += 1;
  const run = chain.tail.then(task, task);
  chain.tail = run.then(
    () => undefined,
    () => undefined
  );
  return run.finally(() => {
    queueLength -= 1;
    lastWork = Date.now();
  });
}

// ------------------------------------------------------------------ messages

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || msg.target !== "offscreen") return false;

  if (msg.type === "classifyBytes") {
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
      return active.classify({
        bytes64: msg.bytes64,
        bytes: msg.bytes,
        mime: msg.mime,
        sensitivity: msg.sensitivity,
      });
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
      queue: queueLength,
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
  if (queueLength === 0 && Date.now() - lastWork > IDLE_CLOSE_MS) {
    clearInterval(idleTimer);
    disposeProvider().finally(() => window.close());
  }
}, 30 * 1000);

window.addEventListener("pagehide", () => {
  disposeProvider();
});
