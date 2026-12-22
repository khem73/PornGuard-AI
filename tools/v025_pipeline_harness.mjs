// V025 message-pipeline harness (test only).
// Loads the REAL extension background.js and offscreen.js from a temporary
// test build. Only model_nudenet.js is replaced with a deterministic test
// provider that uses the real shared evidence.js and policy.js modules.
// chrome.* APIs and network are simulated.

import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const BASE = join(dirname(fileURLToPath(import.meta.url)), "..");
const EXT = join(BASE, "extension");

const COPY_FILES = [
  "background.js",
  "activity.js",
  "ai_status.js",
  "shorts_settings.js",
  "policy.js",
  "evidence.js",
  "settings.js",
  "rules.js",
  "domains.js",
  "psl_data.js",
  "keywords.js",
  "ai_config.js",
  "queue.js",
  "provider_factory.js",
  "message_validation.js",
  "model_capabilities.js",
  "context_fusion.js",
  "moderation_policy.js",
  "notsosafety_policy.js",
  "signed_update.js",
  "offscreen.js",
  "offscreen.html",
  "blocklist.txt",
  "categories.json",
  "blocklist-meta.json",
];

const TEST_PROVIDER_SOURCE = `
import { makeEvidence, EVIDENCE_SCHEMA } from "./evidence.js";
import { verdictFromScores } from "./policy.js";

const P = globalThis.__V025_PIPELINE__;
function sleep(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }

export function createProvider() {
  let session = null;
  let disposed = false;
  const providerId = "nudenet-320n";
  const model = "nudenet-320n";
  const modelVersion = "v0.14.1";

  async function load() {
    if (disposed) throw new Error("disposed");
    if (session) return session;
    if (P.initFail) throw new Error("init-failed");
    session = { id: providerId };
    P.log.push({ event: "load" });
    return session;
  }

  async function classify(message) {
    if (disposed) throw new Error("disposed");
    let bytes;
    if (message.bytes instanceof Uint8Array) bytes = message.bytes;
    else {
      const binary = atob(String(message.bytes64 || ""));
      bytes = new Uint8Array(binary.length);
      for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    }
    const code = bytes.length ? bytes[0] : 1;
    P.calls += 1;
    P.active += 1;
    P.maxActive = Math.max(P.maxActive, P.active);
    const start = performance.now();
    const finish = (value) => {
      P.active -= 1;
      P.log.push({ event: "classify", code, start, end: performance.now() });
      return value;
    };
    if (code === 9) await sleep(45);
    if (code === 10) await new Promise(() => {}); // never settles (V027)
    if (code === 11) await sleep(Number(P.lateMs || 400)); // late result (V027)
    if (code === 12) await sleep(Number(P.delayMs || 40)); // delayed result (V027)
    if (code === 6) { P.active -= 1; throw new Error("infer-failed"); }
    if (code === 4) return finish({ foo: "bar" });
    if (code === 7) return finish({ verdict: "safe", score: 0.05, explicit_score: 0.05, suggestive_score: 0.02 });
    const setup = {
      1: { verdict: "safe", explicit: 0.05, suggestive: 0.02, score: 0.05 },
      2: { verdict: "explicit", explicit: 0.9, suggestive: 0.1, score: 0.9 },
      3: { verdict: "suggestive", explicit: 0.1, suggestive: 0.7, score: 0.7 },
      5: { verdict: "explicit", explicit: NaN, suggestive: 0.1, score: 0.9 },
      8: { verdict: "safe", explicit: 0.9, suggestive: 0.1, score: 0.9 },
      9: { verdict: "safe", explicit: 0.05, suggestive: 0.02, score: 0.05 },
    };
    const s = setup[code] || setup[1];
    const sensitivity = message.sensitivity || "medium";
    const category = (code === 5 || code === 8) ? "safe" : s.verdict;
    const evidence = makeEvidence({
      provider: providerId,
      model,
      modelVersion,
      type: "detection",
      status: "ok",
      category,
      score: s.score,
      explicitScore: s.explicit,
      suggestiveScore: s.suggestive,
      regions: [],
      classes: [],
      inputDims: [64, 64],
      provenance: { adapter: "v025-test-provider" },
    });
    const decision = verdictFromScores(s.explicit, s.suggestive, sensitivity);
    return finish({
      verdict: s.verdict,
      score: decision.score === undefined ? null : decision.score,
      explicit_score: s.explicit,
      suggestive_score: s.suggestive,
      sensitivity,
      provider: providerId,
      model,
      modelVersion,
      evidence,
    });
  }

  async function dispose() {
    disposed = true;
    if (session) P.log.push({ event: "dispose" });
    session = null;
  }

  return {
    id: providerId,
    displayName: "V025 test provider",
    model,
    modelVersion,
    evidenceSchema: EVIDENCE_SCHEMA,
    capabilities: { input: "image-bytes", output: "detection", regions: true, wholeImage: false },
    load,
    classify,
    dispose,
    isReady: () => Boolean(session),
    isLoading: () => false,
  };
}
`;

const MARKERS = [
  ["/hang", 10],
  ["/late", 11],
  ["/delayed", 12],
  ["/noevidence", 7],
  ["/badverdict", 8],
  ["/badevidence", 5],
  ["/malformed", 4],
  ["/throw", 6],
  ["/slow", 9],
  ["/suggestive", 3],
  ["/explicit", 2],
];

function codeForUrl(url) {
  const text = String(url);
  for (const [marker, code] of MARKERS) {
    if (text.includes(marker)) return code;
  }
  return 1;
}

function bytesForUrl(url) {
  const code = codeForUrl(url);
  const bytes = new Uint8Array([code, 10, 20, 30]);
  return bytes;
}

function bytesFromDataUrl(dataUrl) {
  const text = String(dataUrl);
  const comma = text.indexOf(",");
  if (!text.startsWith("data:") || comma < 0) return new Uint8Array([4]);
  try {
    const binary = atob(text.slice(comma + 1));
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    return bytes;
  } catch (err) {
    return new Uint8Array([4]);
  }
}

export async function createPipelineHarness(options = {}) {
  const temp = mkdtempSync(join(tmpdir(), "pornguard-v025-pipeline-"));
  for (const name of COPY_FILES) {
    copyFileSync(join(EXT, name), join(temp, name));
  }
  writeFileSync(join(temp, "model_nudenet.js"), TEST_PROVIDER_SOURCE);
  if (options.timeoutMs) {
    // V027 timeout tests use a shorter deadline in the temporary copy so the
    // real offscreen.js timeout logic can be tested without 10 s per case.
    // Production offscreen.js keeps its fixed constant; the Edge timeout test
    // exercises the real production value.
    const offscreenPath = join(temp, "offscreen.js");
    const source = readFileSync(offscreenPath, "utf8");
    const marker = "const INFERENCE_TIMEOUT_MS = 10000;";
    if (!source.includes(marker)) throw new Error("offscreen timeout constant not found");
    writeFileSync(
      offscreenPath,
      source.replace(marker, `const INFERENCE_TIMEOUT_MS = ${Number(options.timeoutMs)};`)
    );
  }

  const data = {
    settings: {
      enabled: true,
      blockAdult: true,
      sensitivity: "medium",
      mode: "blur",
      revealSuggestive: true,
      shorts: true,
      allowList: [],
    },
    ...(options.storage || {}),
  };
  const state = {
    listeners: [],
    activeOwner: "background",
    offscreenTag: null,
    offscreenOpen: false,
    offscreenGen: 0,
    offscreenCreates: 0,
    fetchCount: 0,
  };
  const pipeline = {
    log: [],
    calls: 0,
    active: 0,
    maxActive: 0,
    initFail: Boolean(options.initFail),
    lateMs: 400,
    delayMs: 40,
  };
  globalThis.__V025_PIPELINE__ = pipeline;

  const realFetch = globalThis.fetch;
  globalThis.fetch = async (raw) => {
    const text = String(raw);
    if (text.includes("blocklist.txt")) {
      return { ok: true, async text() { return readFileSync(join(temp, "blocklist.txt"), "utf8"); } };
    }
    if (text.includes("categories.json")) {
      return { ok: true, async json() { return JSON.parse(readFileSync(join(temp, "categories.json"), "utf8")); } };
    }
    if (text.includes("blocklist-meta.json")) {
      return { ok: true, async json() { return JSON.parse(readFileSync(join(temp, "blocklist-meta.json"), "utf8")); } };
    }
    if (text.startsWith("data:")) {
      const bytes = bytesFromDataUrl(text);
      return { ok: true, async blob() { return new Blob([bytes], { type: "image/jpeg" }); } };
    }
    if (text.startsWith("http://") || text.startsWith("https://")) {
      state.fetchCount += 1;
      if (text.includes("/fetchfail")) return { ok: false, status: 404 };
      const bytes = bytesForUrl(text);
      return { ok: true, async blob() { return new Blob([bytes], { type: "image/jpeg" }); } };
    }
    return realFetch(raw);
  };

  function dispatch(msg) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error("message timeout " + (msg && msg.type))), 5000);
      const answer = (value) => {
        clearTimeout(timer);
        resolve(value);
      };
      let async = false;
      for (const entry of [...state.listeners]) {
        async = entry.fn(msg, { url: "chrome-extension://test" }, answer) === true || async;
      }
      if (!async) {
        clearTimeout(timer);
        resolve(undefined);
      }
    });
  }

  async function openOffscreen() {
    if (state.offscreenOpen) return;
    state.offscreenGen += 1;
    state.offscreenTag = "offscreen-" + state.offscreenGen;
    state.offscreenOpen = true;
    state.activeOwner = state.offscreenTag;
    try {
      // Bun caches ES modules by path, so a fresh file name gives a new
      // offscreen page instance (fresh module state) after a restart.
      const genFile = join(temp, `offscreen-gen${state.offscreenGen}.js`);
      writeFileSync(genFile, readFileSync(join(temp, "offscreen.js")));
      await import(pathToFileURL(genFile).href);
    } finally {
      state.activeOwner = "background";
    }
    state.offscreenCreates += 1;
  }

  function closeOffscreen() {
    state.offscreenOpen = false;
    const tag = state.offscreenTag;
    state.listeners = state.listeners.filter((entry) => entry.owner !== tag);
  }

  const windowObject = {
    addEventListener() {},
    close() {
      closeOffscreen();
    },
  };
  globalThis.window = windowObject;

  globalThis.chrome = {
    storage: {
      local: {
        async get(keys) {
          if (keys === null || keys === undefined) return { ...data };
          if (typeof keys === "string") return { [keys]: data[keys] };
          if (Array.isArray(keys)) return Object.fromEntries(keys.map((k) => [k, data[k]]));
          return { ...keys, ...data };
        },
        async set(values) {
          Object.assign(data, values);
        },
      },
      onChanged: { addListener() {} },
    },
    runtime: {
      onMessage: {
        addListener(fn) {
          state.listeners.push({ owner: state.activeOwner, fn });
        },
      },
      onInstalled: { addListener() {} },
      onStartup: { addListener() {} },
      getURL: (name) => pathToFileURL(join(temp, name)).href,
      async getContexts() {
        return state.offscreenOpen ? [{ contextType: "OFFSCREEN_DOCUMENT" }] : [];
      },
      async sendMessage(msg) {
        return dispatch(msg);
      },
    },
    offscreen: {
      async createDocument() {
        await openOffscreen();
      },
    },
    tabs: { async create() {} },
    declarativeNetRequest: {
      async getDynamicRules() {
        return [];
      },
      async updateDynamicRules() {},
      async updateEnabledRulesets() {},
      async isRegexSupported() {
        return { isSupported: true };
      },
    },
    alarms: {
      create() {},
      onAlarm: { addListener() {} },
    },
  };

  state.activeOwner = "background";
  await import(pathToFileURL(join(temp, "background.js")).href + "?run=" + Date.now());

  const harness = {
    temp,
    pipeline,
    storage: data,
    state,
    send: (msg) => dispatch(msg),
    classifyUrl: (url) => dispatch({ type: "classify", url }),
    classifyDataUrl: (dataUrl) => dispatch({ type: "classifyData", dataUrl }),
    async closeOffscreen() {
      // Ask the real offscreen page to close, through its real message handler.
      await dispatch({ target: "offscreen", type: "close" });
      // The handler disposes the provider, then window.close() runs in a
      // finally microtask. Wait for the page to be marked closed.
      for (let i = 0; i < 40 && state.offscreenOpen; i += 1) {
        await new Promise((resolve) => setTimeout(resolve, 5));
      }
    },
    cleanup() {
      globalThis.fetch = realFetch;
      rmSync(temp, { recursive: true, force: true });
    },
  };
  return harness;
}
