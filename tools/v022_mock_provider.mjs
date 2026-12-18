// V022 mock AI provider (research/test only). Not shipped in the extension.
import { isScore, verdictFromScores, validateFreshResult, rememberedVerdict } from "../extension/policy.js";
import { createQueue as createSharedQueue } from "../extension/queue.js";
import { makeEvidence } from "../extension/evidence.js";

export const MOCK_PROVIDER_ID = "mock-v022";
export const MAX_QUEUE = 8;

export const SCENARIOS = {
  safe: { verdict: "safe", explicit_score: 0.05, suggestive_score: 0.02 },
  explicit: { verdict: "explicit", explicit_score: 0.9, suggestive_score: 0.1 },
  suggestive: { verdict: "suggestive", explicit_score: 0.1, suggestive_score: 0.7 },
  malformed: { foo: "bar" },
  invalidScore: { verdict: "safe", explicit_score: 2.0, suggestive_score: 0.1 },
  wrongVerdict: { verdict: "safe", explicit_score: 0.9, suggestive_score: 0.1 },
  nanScore: { verdict: "safe", explicit_score: NaN, suggestive_score: 0.1 },
  unavailable: { error: "ai-unavailable", reason: "model-not-bundled", modelFree: true },
};

function delay(ms) { return new Promise((r) => setTimeout(r, ms)); }

export function createMockProvider(opts = {}) {
  let state = "uninitialized";
  let session = null;
  let loading = null;
  let scenario = opts.scenario || "safe";
  let initCount = 0;
  let disposeCount = 0;
  let classifyCount = 0;
  let lastError = null;

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      initCount += 1;
      if (scenario === "initFail") throw new Error("init-failed");
      await delay(opts.initDelay || 0);
      session = { id: MOCK_PROVIDER_ID, init: initCount };
      state = "ready";
      return session;
    })();
    try {
      return await loading;
    } catch (err) {
      state = "error";
      lastError = String(err && err.message ? err.message : err);
      throw err;
    } finally {
      loading = null;
    }
  }

  async function classify(message = {}) {
    if (state === "disposed") throw new Error("disposed");
    if (scenario === "inferFail") { classifyCount += 1; throw new Error("infer-failed"); }
    if (scenario === "timeout") { classifyCount += 1; await delay(opts.delay || 1000); }
    if (scenario === "delayed") { await delay(opts.delay || 20); }
    const active = await load();
    if (!active) throw new Error("no-session");
    classifyCount += 1;
    const base = SCENARIOS[scenario] || SCENARIOS.safe;
    const sensitivity = message && typeof message.sensitivity === "string" ? message.sensitivity : "medium";
    const result = { ...base, ms: 1.0, provider: MOCK_PROVIDER_ID };
    if (message && typeof message.sensitivity === "string") result.sensitivity = sensitivity;
    // Valid scenarios carry normalized evidence so they pass the production
    // evidence boundary. Malformed scenarios stay without evidence on purpose.
    if (scenario === "safe" || scenario === "explicit" || scenario === "suggestive") {
      result.evidence = makeEvidence({
        provider: MOCK_PROVIDER_ID,
        model: "mock-v022",
        modelVersion: "1",
        type: "classification",
        status: "ok",
        category: base.verdict,
        score: base.verdict === "explicit" ? base.explicit_score : base.verdict === "suggestive" ? base.suggestive_score : Math.max(base.explicit_score, base.suggestive_score),
        explicitScore: base.explicit_score,
        suggestiveScore: base.suggestive_score,
        classes: [],
        regions: [],
        inputDims: null,
      });
    }
    return result;
  }

  async function dispose() {
    session = null;
    state = "disposed";
    disposeCount += 1;
    if (typeof opts.onDispose === "function") opts.onDispose();
  }

  function isReady() { return state === "ready" && Boolean(session); }
  function isLoading() { return Boolean(loading); }
  function setScenario(name) { scenario = name; }
  function reset() { state = "uninitialized"; session = null; loading = null; lastError = null; }

  return {
    id: MOCK_PROVIDER_ID,
    displayName: "Mock V022",
    labelCount: 0,
    load,
    classify,
    dispose,
    isReady,
    isLoading,
    getState: () => state,
    getStats: () => ({ initCount, disposeCount, classifyCount, lastError }),
    setScenario,
    reset,
  };
}

export function createQueue(provider) {
  return createSharedQueue(MAX_QUEUE).enqueue;
}

export function createProtectionState() {
  let generation = 0;
  let current = null;
  return {
    nextGeneration() { generation += 1; return generation; },
    applyResult(result, gen) {
      if (gen !== generation) return { applied: false, reason: "stale" };
      current = result;
      return { applied: true };
    },
    getCurrent() { return current; },
    getGeneration() { return generation; },
  };
}

export { validateFreshResult, rememberedVerdict, verdictFromScores, isScore };
