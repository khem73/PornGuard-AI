// Test the worker memory without a browser: a fake chrome API, and separate
// processes for the same on-disk store. Phase 2 starts with an empty Map, which
// is what Chrome does when it stops and restarts the worker.
//
//   GUARDIAN_TEST_STORE=/tmp/store.json bun tools/memory_test.mjs --phase=1
//   GUARDIAN_TEST_STORE=/tmp/store.json bun tools/memory_test.mjs --phase=2
//   GUARDIAN_TEST_STORE=/tmp/store3.json bun tools/memory_test.mjs --phase=3
//   GUARDIAN_TEST_STORE=/tmp/store4.json bun tools/memory_test.mjs --phase=4
//   GUARDIAN_TEST_STORE=/tmp/store5.json bun tools/memory_test.mjs --phase=5
//
// Every check prints PASS or FAIL. The exit code is 1 when a check fails.

import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { makeEvidence, EVIDENCE_SCHEMA_VERSION } from "../extension/evidence.js";

const phaseArg = (process.argv.find((arg) => arg.startsWith("--phase=")) || "--phase=1").split("=")[1];
const phase = Number(phaseArg) || 1;
// Phase 3 pretends the browser refuses the block page link.
let rejectRedirects = phase === 3;
let appliedRules = [];
const storePath = process.env.GUARDIAN_TEST_STORE;
if (!storePath) {
  console.error("FAIL set GUARDIAN_TEST_STORE to a file path");
  process.exit(2);
}

const failures = [];
const checks = [];
function check(name, ok, detail = "") {
  checks.push({ name, ok, detail });
  if (!ok) failures.push(`${name}${detail ? ` (${detail})` : ""}`);
  console.log(`${ok ? "PASS" : "FAIL"} ${name}${detail ? ` - ${detail}` : ""}`);
}

// ------------------------------------------------------------------- storage

const data = existsSync(storePath) ? JSON.parse(readFileSync(storePath, "utf8")) : {};
const persist = () => writeFileSync(storePath, JSON.stringify(data, null, 2));

// ---------------------------------------------------------------- fake chrome

const listeners = [];
let engineAnswer = null;
let engineCalls = 0;

function fakeEngine(msg) {
  if (msg.type === "warmUp") return { ready: true, ms: 1 };
  if (msg.type === "status") {
    return { ready: true, loading: false, unavailable: null, queue: 0, labels: 18 };
  }
  if (msg.type === "classifyBytes") {
    engineCalls += 1;
    return engineAnswer;
  }
  return { error: "unknown-message" };
}

globalThis.chrome = {
  storage: {
    local: {
      async get(keys) {
        if (keys == null) return { ...data };
        if (typeof keys === "string") return { [keys]: data[keys] };
        if (Array.isArray(keys)) {
          const out = {};
          for (const key of keys) out[key] = data[key];
          return out;
        }
        return { ...keys, ...data };
      },
      async set(obj) {
        Object.assign(data, obj);
        persist();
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
    getURL: (name) => new URL(`extension/${name}`, `file://${process.cwd()}/`).href,
    async getContexts() {
      return [{ contextType: "OFFSCREEN_DOCUMENT" }];
    },
    async sendMessage(msg) {
      if (msg && msg.target === "offscreen") return fakeEngine(msg);
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error(`timeout ${msg && msg.type}`)), 15000);
        const answer = (value) => {
          clearTimeout(timer);
          resolve(value);
        };
        let async = false;
        for (const fn of listeners) async = fn(msg, { url: "chrome-extension://test/background.js" }, answer) === true || async;
        if (!async) {
          clearTimeout(timer);
          resolve(undefined);
        }
      });
    },
  },
  offscreen: {
    async createDocument() {},
  },
  declarativeNetRequest: {
    async getDynamicRules() {
      return appliedRules;
    },
    async updateDynamicRules({ addRules = [] } = {}) {
      const bad = addRules.some(
        (rule) => rule.action && rule.action.redirect && rule.action.redirect.regexSubstitution
      );
      if (rejectRedirects && bad) {
        throw new Error("Rule with id 1 specifies a redirect action with an invalid regexSubstitution.");
      }
      appliedRules = addRules;
    },
  },
  alarms: {
    create() {},
    onAlarm: { addListener() {} },
  },
};

// fetch: the blocklist comes from the packaged file, media from a fake answer.
const realFetch = globalThis.fetch;
globalThis.fetch = async (url) => {
  const text = String(url);
  if (text.includes("blocklist.txt")) {
    const body = readFileSync("extension/blocklist.txt", "utf8");
    return { ok: true, async text() { return body; } };
  }
  if (text.includes("categories.json")) {
    const body = readFileSync("extension/categories.json", "utf8");
    return { ok: true, async json() { return JSON.parse(body); } };
  }
  if (text.includes("example.test")) {
    return {
      ok: true,
      async blob() {
        return new Blob([new Uint8Array([1, 2, 3, 4])], { type: "image/jpeg" });
      },
    };
  }
  return realFetch(url);
};

// Phase 4: seed valid and corrupted records before the worker loads them.
const SEED_VALID = "https://example.test/seed-valid.jpg";
const SEED_BAD = {
  null_score: "https://example.test/bad-null.jpg",
  text_score: "https://example.test/bad-text.jpg",
  high_score: "https://example.test/bad-high.jpg",
  negative_score: "https://example.test/bad-negative.jpg",
  missing_score: "https://example.test/bad-missing.jpg",
  safe_verdict: "https://example.test/bad-safe-verdict.jpg",
  legacy_record: "https://example.test/legacy-record.jpg",
  wrong_provider: "https://example.test/wrong-provider.jpg",
  wrong_model: "https://example.test/wrong-model.jpg",
  wrong_schema: "https://example.test/wrong-schema.jpg",
  expired_record: "https://example.test/expired-record.jpg",
  null_record: "https://example.test/bad-null-record.jpg",
  number_record: "https://example.test/bad-number-record.jpg",
};
const NOW = Date.now();
if (phase === 4) {
  data.settings = { ...(data.settings || {}), enabled: true, blockAdult: true, sensitivity: "medium" };
  data.mediaMemory = {
    [SEED_VALID]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", modelVersion: "v0.10-preview", explicit_score: 0.91, suggestive_score: 0.12, photo_score: 0.9, verdict: "explicit", moderationProfile: "balanced", ts: NOW },
    [SEED_BAD.null_score]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: null, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.text_score]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: "0.91", suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.high_score]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: 1.5, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.negative_score]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: -0.2, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.missing_score]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.safe_verdict]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: 0.1, suggestive_score: 0.1, verdict: "safe", ts: NOW },
    [SEED_BAD.legacy_record]: { explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.wrong_provider]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "owen-xs", model: "owen-xs", explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.wrong_model]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "nano", explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.wrong_schema]: { schemaVersion: 999, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: NOW },
    [SEED_BAD.expired_record]: { schemaVersion: EVIDENCE_SCHEMA_VERSION, provider: "notsosafety-nano-experimental", model: "notsosafety-nano", explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: NOW - 31 * 24 * 60 * 60 * 1000 },
    [SEED_BAD.null_record]: null,
    [SEED_BAD.number_record]: 42,
  };
  persist();
}
if (phase === 5) {
  data.settings = { ...(data.settings || {}), enabled: true, blockAdult: true, sensitivity: "medium" };
  data.mediaMemory = ["not", "a", "record", "map"];
  persist();
}

await import("../extension/background.js");

const send = (msg) => chrome.runtime.sendMessage(msg);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function evidenceFor(verdict, explicit, suggestive, score) {
  return makeEvidence({
    provider: "notsosafety-nano-experimental",
    model: "notsosafety-nano",
    modelVersion: "v0.10-preview",
    type: "detection",
    status: "ok",
    category: verdict,
    score,
    explicitScore: explicit,
    suggestiveScore: suggestive,
    classes: [{ label: "vision/medium/photo", score: 0.9 }],
    regions: [],
  });
}

const EXPLICIT = {
  verdict: "explicit",
  score: 0.95,
  explicit_score: 0.95,
  suggestive_score: 0.12,
  provider: "notsosafety-nano-experimental",
  photo_score: 0.9,
  evidence: evidenceFor("explicit", 0.95, 0.12, 0.95),
  labels: [{ class: "FEMALE_BREAST_EXPOSED", score: 0.91, box: [1, 2, 3, 4] }],
};
const SUGGESTIVE = {
  verdict: "suggestive",
  score: 0.95,
  explicit_score: 0.1,
  suggestive_score: 0.95,
  provider: "notsosafety-nano-experimental",
  photo_score: 0.9,
  evidence: evidenceFor("suggestive", 0.1, 0.95, 0.95),
  labels: [{ class: "FEMALE_BREAST_COVERED", score: 0.8, box: [1, 2, 3, 4] }],
};
const SAFE = {
  verdict: "safe",
  score: 0.05,
  explicit_score: 0.05,
  suggestive_score: 0.02,
  provider: "notsosafety-nano-experimental",
  photo_score: 0.9,
  evidence: evidenceFor("safe", 0.05, 0.02, 0.05),
  labels: [],
};

const IMAGE = "https://example.test/a.jpg";
const NORMAL = "https://example.test/b.jpg";
const VIDEO = "https://example.test/v.mp4";

if (phase === 1) {
  engineAnswer = EXPLICIT;
  const first = await send({ type: "classify", url: IMAGE });
  check("a flagged picture is blocked", first && first.verdict === "explicit", JSON.stringify(first));
  check("the model runs once", engineCalls === 1, `calls=${engineCalls}`);

  engineAnswer = SUGGESTIVE;
  const second = await send({ type: "classify", url: "https://example.test/c.jpg" });
  check("soft content is blocked", second && second.verdict === "suggestive");

  engineAnswer = SAFE;
  const third = await send({ type: "classify", url: NORMAL });
  check("a safe picture is not blocked", third && third.verdict === "safe");

  // A flagged video keeps its URL, not its frames.
  await send({ type: "rememberMedia", url: VIDEO, result: { ...EXPLICIT } });

  // The save runs 1.5 s after the last change.
  await sleep(2200);
  const saved = Object.keys(data.mediaMemory || {});
  check("memory is written to disk", saved.includes(IMAGE) && saved.includes(VIDEO), saved.join(","));
  check("a safe picture is not remembered", !saved.includes(NORMAL));
  check("labels are not stored", JSON.stringify(data.mediaMemory[IMAGE]).indexOf("labels") === -1);

  engineAnswer = { error: "engine-should-not-run" };
  const again = await send({ type: "classify", url: IMAGE });
  check(
    "a second look uses memory, not the model",
    again && again.verdict === "explicit" && again.memory === true,
    JSON.stringify(again)
  );
}

if (phase === 2) {
  // New process: the Map is empty, the disk is not.
  engineAnswer = { error: "engine-must-not-run" };
  engineCalls = 0;

  const cached = await send({
    type: "cachedVerdicts",
    urls: [IMAGE, NORMAL, VIDEO],
    sensitivity: "medium",
  });
  const verdicts = (cached && cached.verdicts) || {};
  check("the picture is still known", verdicts[IMAGE] && verdicts[IMAGE].verdict === "explicit");
  check("the video is still known", verdicts[VIDEO] && verdicts[VIDEO].verdict === "explicit");
  check("the safe picture is still unknown", !verdicts[NORMAL]);

  const direct = await send({ type: "classify", url: IMAGE });
  check(
    "a reopened page gets a verdict with no scan",
    direct && direct.verdict === "explicit" && engineCalls === 0,
    JSON.stringify(direct)
  );

  // The stored scores are re-scored, so a change of sensitivity still works.
  const low = await send({ type: "cachedVerdicts", urls: [IMAGE], sensitivity: "low" });
  check("low sensitivity keeps a strong hit", low.verdicts[IMAGE].verdict === "explicit");

  const status = await send({ type: "engineStatus" });
  check("the popup sees the memory count", status && status.remembered >= 2, `remembered=${status && status.remembered}`);

  const forgotten = await send({ type: "forgetMemory" });
  await sleep(200);
  check("the user can clear the memory", forgotten && forgotten.ok === true);
  const after = await send({ type: "cachedVerdicts", urls: [IMAGE], sensitivity: "medium" });
  check("a cleared memory forgets the picture", !after || !after.verdicts[IMAGE]);
}

if (phase === 3) {
  // A browser that refuses the block page link must still block the site, and
  // the settings page must learn about it.
  const first = await send({ type: "refreshRules" });
  check("a refused redirect falls back to a plain block", first && first.ruleMode === "block", JSON.stringify(first));
  check("the browser error is kept", Boolean(first && first.ruleError), String(first && first.ruleError));
  check(
    "the plain rules block the page",
    appliedRules.some(
      (rule) => rule.action.type === "block" && rule.condition.resourceTypes.includes("main_frame")
    )
  );
  check("no broken block page rule is left", !appliedRules.some((rule) => rule.action.redirect && rule.action.redirect.regexSubstitution));
  const seen = await send({ type: "ruleStatus" });
  check("the settings page can read the mode", seen && seen.ruleMode === "block", JSON.stringify(seen));
  check("the settings page can read the error", Boolean(seen && seen.ruleError));

  rejectRedirects = false;
  const second = await send({ type: "refreshRules" });
  check("a good browser gets the block page again", second && second.ruleMode === "redirect", JSON.stringify(second));
  check("no error is left behind", second && second.ruleError === "", String(second && second.ruleError));
}

if (phase === 4) {
  engineAnswer = { error: "engine-should-not-run" };
  engineCalls = 0;

  const allBad = Object.values(SEED_BAD);
  const cached = await send({
    type: "cachedVerdicts",
    urls: [SEED_VALID, ...allBad],
    sensitivity: "medium",
  });
  const verdicts = (cached && cached.verdicts) || {};
  check("a valid record is still remembered", verdicts[SEED_VALID] && verdicts[SEED_VALID].verdict === "explicit");
  check(
    "corrupted records are omitted from cached verdicts",
    allBad.every((url) => !verdicts[url]),
    JSON.stringify(verdicts)
  );
  check(
    "corrupted records never become safe",
    allBad.every((url) => !verdicts[url] || verdicts[url].verdict !== "safe")
  );

  const status = await send({ type: "engineStatus" });
  check("corrupted records are not counted", status && status.remembered === 1, `remembered=${status && status.remembered}`);

  // The load drops the bad records and saves the clean map.
  await sleep(2200);
  const cleaned = Object.keys(data.mediaMemory || {});
  check(
    "corrupted records are removed from disk",
    cleaned.length === 1 && cleaned[0] === SEED_VALID,
    cleaned.join(",")
  );

  // A request for a corrupted record must do a fresh scan, not return safe.
  engineAnswer = EXPLICIT;
  engineCalls = 0;
  const fresh = await send({ type: "classify", url: SEED_BAD.null_score });
  check("a corrupted record triggers a fresh scan", engineCalls === 1, `calls=${engineCalls}`);
  check(
    "the fresh scan gives a real verdict, not free from memory",
    fresh && fresh.verdict === "explicit" && fresh.memory !== true,
    JSON.stringify(fresh)
  );

  engineAnswer = { error: "engine-should-not-run" };
  const second = await send({ type: "classify", url: SEED_BAD.null_score });
  check(
    "the fresh verdict is remembered",
    second && second.verdict === "explicit" && second.memory === true && engineCalls === 1,
    JSON.stringify(second)
  );

  // A malformed rememberMedia result must not be stored or zeroed.
  const badUrl = "https://example.test/bad-remember.jpg";
  const badRemember = await send({
    type: "rememberMedia",
    url: badUrl,
    result: { ...EXPLICIT, verdict: "explicit", explicit_score: NaN, suggestive_score: 0.2, evidence: evidenceFor("explicit", NaN, 0.2, 0.91) },
  });
  check("rememberMedia rejects invalid scores", badRemember && badRemember.ok === false, JSON.stringify(badRemember));
  const cachedBad = await send({ type: "cachedVerdicts", urls: [badUrl], sensitivity: "medium" });
  check("a rejected record is not stored", !cachedBad || !cachedBad.verdicts[badUrl]);

  const stringScore = await send({
    type: "rememberMedia",
    url: "https://example.test/bad-text-remember.jpg",
    result: { ...EXPLICIT, verdict: "explicit", explicit_score: "0.9", suggestive_score: 0.2, evidence: evidenceFor("explicit", "0.9", 0.2, 0.9) },
  });
  check("rememberMedia rejects string scores", stringScore && stringScore.ok === false, JSON.stringify(stringScore));

  const contradictory = await send({
    type: "rememberMedia",
    url: "https://example.test/bad-contradiction.jpg",
    result: { ...EXPLICIT, verdict: "explicit", explicit_score: 0.1, suggestive_score: 0.1, evidence: evidenceFor("safe", 0.1, 0.1, 0.1) },
  });
  check("rememberMedia rejects a verdict that does not match the scores", contradictory && contradictory.ok === false);

  await sleep(2200);
  const saved = Object.keys(data.mediaMemory || {});
  check(
    "only valid records remain on disk",
    saved.includes(SEED_VALID) &&
      saved.includes(SEED_BAD.null_score) &&
      !saved.includes(badUrl) &&
      !saved.includes("https://example.test/bad-text-remember.jpg") &&
      !saved.includes("https://example.test/bad-contradiction.jpg"),
    saved.join(",")
  );
}

if (phase === 5) {
  engineAnswer = { error: "engine-should-not-run" };
  const cached = await send({
    type: "cachedVerdicts",
    urls: [IMAGE, VIDEO],
    sensitivity: "medium",
  });
  check("a malformed memory store does not crash", cached && typeof cached.verdicts === "object");
  check("a malformed memory store gives no verdicts", Object.keys((cached && cached.verdicts) || {}).length === 0);
  const status = await send({ type: "engineStatus" });
  check("a malformed memory store counts no records", status && status.remembered === 0, `remembered=${status && status.remembered}`);
  await sleep(2200);
  check(
    "a malformed memory store is cleared",
    Object.keys(data.mediaMemory || {}).length === 0,
    JSON.stringify(data.mediaMemory)
  );
}

console.log();
if (failures.length) {
  console.log(`FAIL ${failures.length} of ${checks.length} checks`);
  for (const item of failures) console.log(`  - ${item}`);
  process.exit(1);
}
console.log(`OK: all ${checks.length} checks passed (phase ${phase})`);
