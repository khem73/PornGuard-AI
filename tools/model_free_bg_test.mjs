// Test the background worker in model-free development mode.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/model_free_bg_test.mjs
//
// It copies the extension JavaScript to a temporary folder, replaces
// ai_config.js with provider "none", and checks that domain and keyword rules
// still load while AI requests return an explicit unavailable error, never a
// safe verdict. No model file is needed and no browser is started.

import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync, readdirSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const BASE = join(dirname(fileURLToPath(import.meta.url)), "..");
const EXT = join(BASE, "extension");

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

const temp = mkdtempSync(join(tmpdir(), "pornguard-nomodel-"));
try {
  for (const name of ["background.js", "activity.js", "ai_status.js", "shorts_settings.js", "policy.js", "evidence.js", "provider_factory.js", "settings.js", "rules.js", "domains.js", "psl_data.js", "keywords.js", "signed_update.js", "notsosafety_policy.js", "moderation_policy.js", "message_validation.js", "model_capabilities.js", "context_fusion.js"]) {
    copyFileSync(join(EXT, name), join(temp, name));
  }
  writeFileSync(
    join(temp, "ai_config.js"),
    `export const AI_CONFIG = { provider: "none", model: "none", modelFile: "", runtimeDir: "", labelCount: 0 };\n` +
      `export const MODEL_FREE = true;\n` +
      `export const MODEL_FREE_REASON = "model-not-bundled";\n`
  );

  let data = {};
  const listeners = [];
  let appliedRules = [];
  let enabledRulesets = [];
  let offscreenCreates = 0;
  let offscreenMessages = 0;
  let mediaFetches = 0;
  let remoteFetches = 0;
  let remotePayload = null;
  data.settings = {
    enabled: true,
    blockAdult: true,
    remoteBlocklistUrl: "https://updates.example/list.json",
  };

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
          listeners.push(fn);
        },
      },
      onInstalled: { addListener() {} },
      onStartup: { addListener() {} },
      getURL: (name) => `guardian/extension/${name}`,
      async getContexts() {
        return [];
      },
      async sendMessage(msg) {
        if (msg && msg.target === "offscreen") {
          offscreenMessages += 1;
          throw new Error("offscreen must not be called in model-free mode");
        }
        return await new Promise((resolve, reject) => {
          const timer = setTimeout(() => reject(new Error(`timeout ${msg && msg.type}`)), 5000);
          const answer = (value) => {
            clearTimeout(timer);
            resolve(value);
          };
          let async = false;
          for (const fn of listeners) async = fn(msg, { url: "chrome-extension://test" }, answer) === true || async;
          if (!async) {
            clearTimeout(timer);
            resolve(undefined);
          }
        });
      },
    },
    tabs: { async create() {} },
    offscreen: {
      async createDocument() {
        offscreenCreates += 1;
      },
    },
    declarativeNetRequest: {
      async getDynamicRules() {
        return appliedRules;
      },
      async updateDynamicRules({ addRules = [] } = {}) {
        appliedRules = addRules;
      },
      async updateEnabledRulesets({ enableRulesetIds = [], disableRulesetIds = [] } = {}) {
        enabledRulesets = enabledRulesets.filter((id) => !disableRulesetIds.includes(id));
        enabledRulesets.push(...enableRulesetIds);
      },
      async isRegexSupported() {
        return { isSupported: true };
      },
    },
    alarms: {
      create() {},
      onAlarm: { addListener() {} },
    },
  };

  globalThis.fetch = async (raw) => {
    const text = String(raw);
    if (text.includes("blocklist.txt")) {
      return { ok: true, async text() { return readFileSync(join(EXT, "blocklist.txt"), "utf8"); } };
    }
    if (text.includes("categories.json")) {
      return { ok: true, async json() { return JSON.parse(readFileSync(join(EXT, "categories.json"), "utf8")); } };
    }
    if (text.includes("blocklist-meta.json")) {
      return { ok: true, async json() { return JSON.parse(readFileSync(join(EXT, "blocklist-meta.json"), "utf8")); } };
    }
    if (text.startsWith("https://updates.example/")) {
      remoteFetches += 1;
      return {
        ok: true,
        async json() {
          return remotePayload;
        },
        async text() {
          return JSON.stringify(remotePayload);
        },
      };
    }
    if (text.startsWith("http")) {
      mediaFetches += 1;
      return {
        ok: true,
        async blob() {
          return new Blob([new Uint8Array([1, 2, 3, 4])], { type: "image/jpeg" });
        },
      };
    }
    throw new Error(`unexpected fetch ${text}`);
  };

  // Copy the whole extension tree into the temp folder and override only
  // ai_config.js. The production code uses ESM static imports, so the real
  // files must be present for the imports to resolve. This does not change
  // production logic; it is only how this test executes the real production
  // source in an isolated temp folder.
  for (const entry of readdirSync(EXT)) {
    const src = join(EXT, entry);
    if (!statSync(src).isFile()) continue;
    if (entry === "ai_config.js" || entry.endsWith(".onnx") || entry.endsWith(".wasm")) continue;
    copyFileSync(src, join(temp, entry));
  }
  writeFileSync(
    join(temp, "ai_config.js"),
    `export const AI_CONFIG = { provider: "none", model: "none", modelFile: "", runtimeDir: "", labelCount: 0 };\n` +
      `export const MODEL_FREE = true;\n` +
      `export const MODEL_FREE_REASON = "model-not-bundled";\n`
  );
  globalThis.chrome = globalThis.chrome || {};
  globalThis.chrome.runtime = globalThis.chrome.runtime || {};
  globalThis.chrome.declarativeNetRequest = globalThis.chrome.declarativeNetRequest || {};
  globalThis.chrome.offscreen = globalThis.chrome.offscreen || {};
  globalThis.chrome.tabs = globalThis.chrome.tabs || {};
  globalThis.chrome.alarms = globalThis.chrome.alarms || {};
  globalThis.chrome.storage = {
    local: {
      async get(keys) {
        if (keys === null || keys === undefined) return { ...data };
        if (typeof keys === "string") return { [keys]: data[keys] };
        if (Array.isArray(keys)) return Object.fromEntries(keys.map((k) => [k, data[k]]));
        return keys.reduce((acc, k) => { acc[k] = data[k]; return acc; }, {});
      },
      async set(values) {
        Object.assign(data, values);
      },
    },
    onChanged: { addListener: () => {} },
  };
  globalThis.chrome.runtime.onMessage = { addListener: (fn) => { listeners.push(fn); } };
  globalThis.chrome.runtime.onInstalled = { addListener: () => {} };
  globalThis.chrome.runtime.onStartup = { addListener: () => {} };
  globalThis.chrome.runtime.getURL = (name) => `guardian/extension/${name}`;
  globalThis.chrome.runtime.getContexts = async () => [];
  globalThis.chrome.runtime.sendMessage = async (msg) => {
    if (msg && msg.target === "offscreen") {
      offscreenMessages += 1;
      throw new Error("offscreen must not be called in model-free mode");
    }
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`timeout ${msg && msg.type}`)), 5000);
      const answer = (value) => {
        clearTimeout(timer);
        resolve(value);
      };
      let async = false;
      for (const fn of listeners) async = fn(msg, { url: "chrome-extension://test" }, answer) === true || async;
      if (!async) {
        clearTimeout(timer);
        resolve(undefined);
      }
    });
  };
  globalThis.chrome.tabs.create = () => Promise.resolve({});
  globalThis.chrome.offscreen.createDocument = () => { offscreenCreates += 1; };
  globalThis.chrome.declarativeNetRequest.getDynamicRules = () => appliedRules;
  globalThis.chrome.declarativeNetRequest.getSessionRules = () => [];
  globalThis.chrome.declarativeNetRequest.getEnabledRulesets = () => enabledRulesets;
  globalThis.chrome.declarativeNetRequest.updateEnabledRulesets = () => enabledRulesets;
  globalThis.chrome.declarativeNetRequest.getAvailableStaticRuleCount = () => null;
  globalThis.chrome.declarativeNetRequest.testMatchOutcome = ({ url, type }) => {
    const matched = appliedRules.filter((r) => {
      const c = r.condition || {};
      if (c.requestDomains && c.requestDomains.includes(new URL(url).hostname)) return true;
      if (c.regexFilter) {
        try { return new RegExp(c.regexFilter).test(url); }
        catch (e) { return false; }
      }
      return false;
    });
    return { matchedRules: matched, disabledRules: [] };
  };
  globalThis.chrome.declarativeNetRequest.updateDynamicRules = (opts = {}) => {
    appliedRules = [...appliedRules, ...(opts.addRules || [])];
  };
  globalThis.chrome.declarativeNetRequest.updateEnabledRulesets = (opts = {}) => {
    enabledRulesets = enabledRulesets.filter((id) => !(opts.disableRulesetIds || []).includes(id));
    enabledRulesets.push(...(opts.enableRulesetIds || []));
  };
  globalThis.chrome.declarativeNetRequest.isRegexSupported = () => ({ isSupported: true });
  globalThis.chrome.alarms.create = () => {};
  globalThis.chrome.alarms.onAlarm = { addListener: () => {} };
  globalThis.fetch = async (raw) => {
    const text = String(raw);
    if (text.includes("blocklist.txt")) {
      return { ok: true, async text() { return readFileSync(join(EXT, "blocklist.txt"), "utf8"); } };
    }
    if (text.includes("categories.json")) {
      return { ok: true, async json() { return JSON.parse(readFileSync(join(EXT, "categories.json"), "utf8")); } };
    }
    if (text.includes("blocklist-meta.json")) {
      return { ok: true, async json() { return JSON.parse(readFileSync(join(EXT, "blocklist-meta.json"), "utf8")); } };
    }
    if (text.startsWith("https://updates.example/")) {
      remoteFetches += 1;
      return {
        ok: true,
        async json() { return remotePayload; },
      };
    }
    throw new Error(`unexpected fetch ${text}`);
  };
  await import(pathToFileURL(join(temp, "background.js")).href);
  const send = (msg) => globalThis.chrome.runtime.sendMessage(msg);

  const status = await send({ type: "engineStatus" });
  check("engine status is model-free", status && status.modelFree === true, JSON.stringify(status));
  check("engine status says provider none", status && status.provider === "none");
  check("engine status is not ready", status && status.ready === false && status.loading === false);
  check("engine status names model-not-bundled", status && status.unavailable === "model-not-bundled");
  check("engine status does not create an offscreen page", offscreenCreates === 0, String(offscreenCreates));

  const warm = await send({ type: "warmUp" });
  check("warmUp returns ai-unavailable", warm && warm.error === "ai-unavailable" && warm.modelFree === true, JSON.stringify(warm));
  check("warmUp does not create an offscreen page", offscreenCreates === 0);

  const classified = await send({ type: "classify", url: "https://example.test/a.jpg" });
  check("classify returns an error, not a verdict", classified && classified.error === "ai-unavailable", JSON.stringify(classified));
  check("classify has no safe verdict", classified && classified.verdict === undefined);
  check("classify says the mode is model-free", classified && classified.modelFree === true && classified.reason === "model-not-bundled");
  check("classify does not download the picture", mediaFetches === 0, String(mediaFetches));
  check("classify does not call the offscreen page", offscreenCreates === 0 && offscreenMessages === 0);

  const dataResult = await send({ type: "classifyData", dataUrl: "data:image/jpeg;base64,AAAA" });
  check("classifyData also returns unavailable", dataResult && dataResult.error === "ai-unavailable" && dataResult.verdict === undefined, JSON.stringify(dataResult));
  check("classifyData does not call the offscreen page", offscreenCreates === 0 && offscreenMessages === 0);

  const rules = await send({ type: "refreshRules" });
  check("rules still load without a model", rules && rules.ruleMode === "redirect" && rules.count > 0, JSON.stringify(rules));
  check("no rule error is recorded", rules && rules.ruleError === "", String(rules && rules.ruleError));
  check("domain list is counted", data.domainCounts && data.domainCounts.packaged === 151 && data.domainCounts.remote === 0, JSON.stringify(data.domainCounts));
  const keywordRule = appliedRules.find((rule) => rule.priority === 90);
  check("the URL keyword rule is applied", Boolean(keywordRule) && keywordRule.action.type === "redirect");
  const keywordRe = new RegExp(keywordRule.condition.regexFilter);
  check("the keyword rule blocks a porn path", keywordRe.test("https://www.reddit.com/r/porn/"));
  check("the keyword rule keeps pornfree open", !keywordRe.test("https://www.reddit.com/r/pornfree/"));
  const adultPage = appliedRules.find((rule) => rule.priority === 100 && rule.condition.resourceTypes.includes("main_frame"));
  check("an adult domain rule is applied", Boolean(adultPage) && Boolean(adultPage.condition.regexFilter));
  check("the adult rule matches a curated domain", new RegExp(adultPage.condition.regexFilter).test("https://pornhub.com/"));
  check("safe search rules are still applied", appliedRules.some((rule) => rule.priority === 260));
  check("the big ruleset is still enabled", enabledRulesets.includes("adult"), enabledRulesets.join());

  const cached = await send({ type: "cachedVerdicts", urls: ["https://example.test/a.jpg"], sensitivity: "medium" });
  check("model-free errors are not remembered as verdicts", cached && Object.keys(cached.verdicts || {}).length === 0, JSON.stringify(cached));
  check("the worker marks the extension mode as model-free", data.aiMode === "none", String(data.aiMode));

  console.log("model-free background: remote domain updates disabled");
  {
    const beforeFetches = remoteFetches;
    data.remoteBlocklist = ["stale.example"];
    data.remoteStatus = { ok: true, reason: "ok", at: 1, count: 1 };
    const reply = await send({ type: "refreshBlocklist" });
    check("refreshBlocklist makes no fetch", remoteFetches === beforeFetches, String(remoteFetches));
    check("refreshBlocklist does not fetch", remoteFetches === beforeFetches, String(remoteFetches));
    check("refreshBlocklist reports disabled", reply && reply.ruleMode === "redirect", JSON.stringify(reply));
    check("stale remote list is cleared", Array.isArray(data.remoteBlocklist) && data.remoteBlocklist.length === 0, String(data.remoteBlocklist && data.remoteBlocklist.length));
    check("stale successful status is replaced", data.remoteStatus && data.remoteStatus.ok === false && data.remoteStatus.reason === "disabled-pending-authentication", JSON.stringify(data.remoteStatus));
    check("stored URL does not activate remote domains", data.domainCounts && data.domainCounts.remote === 0, JSON.stringify(data.domainCounts));
    check("a stored remote URL is ignored", data.remoteBlocklist && data.remoteBlocklist.length === 0);
  }
} finally {
  rmSync(temp, { recursive: true, force: true });
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
