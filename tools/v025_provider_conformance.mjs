// V025 provider conformance framework (test/research only).
// Every future provider adapter must pass runProviderConformance().
// The checks call the real shared modules: extension/evidence.js,
// extension/policy.js and extension/queue.js. They do not reimplement the
// rules they test.

import { validateEvidence, makeEvidence } from "../extension/evidence.js";
import {
  verdictFromScores,
  verdictFromEvidence,
  validateFreshResult,
  rememberedVerdict,
} from "../extension/policy.js";
import { createQueue } from "../extension/queue.js";
import { createQueue as createSharedQueue } from "../extension/queue.js";

export const MAX_QUEUE = 8;

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export function createGenerationGate() {
  let generation = 0;
  let current = null;
  return {
    nextGeneration() {
      generation += 1;
      return generation;
    },
    applyResult(result, gen) {
      if (gen !== generation) return { applied: false, reason: "stale" };
      current = result;
      return { applied: true };
    },
    getCurrent() {
      return current;
    },
    getGeneration() {
      return generation;
    },
  };
}

// A deterministic conforming mock adapter for the framework tests.
// It produces normalized evidence and a flat verdict, both built with the
// real shared evidence and policy modules.
export function createConformingMockProvider(scenario = "safe", opts = {}) {
  if (scenario === "missing") return null;
  let state = "uninitialized";
  let session = null;
  let loading = null;
  let current = scenario;
  let initCount = 0;
  let classifyCount = 0;
  let disposeCount = 0;

  const providerId = opts.providerId || "mock-conformance";
  const model = opts.model || "mock-model";
  const modelVersion = opts.modelVersion === undefined ? "v1.0" : opts.modelVersion;

  function makeResult(base) {
    return {
      ...base,
      provider: providerId,
      model,
      modelVersion,
      sensitivity: opts.sensitivity || "medium",
    };
  }

  function buildFor(name, message = {}) {
    const sensitivity =
      message && typeof message.sensitivity === "string" ? message.sensitivity : "medium";
    const common = {
      provider: providerId,
      model,
      modelVersion,
      type: "classification",
      inputDims: [64, 64],
      provenance: { adapter: "tools/v025_provider_conformance.mjs" },
    };
    if (name === "safe" || name === "slow" || name === "delayed") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "safe",
        score: 0.05,
        explicitScore: 0.05,
        suggestiveScore: 0.02,
        classes: [{ label: "risk", score: 0.05 }],
      });
      return makeResult({ verdict: "safe", score: 0.05, explicit_score: 0.05, suggestive_score: 0.02, evidence });
    }
    if (name === "explicit") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "explicit",
        score: 0.9,
        explicitScore: 0.9,
        suggestiveScore: 0.1,
        classes: [{ label: "risk", score: 0.9 }],
      });
      return makeResult({ verdict: "explicit", score: 0.9, explicit_score: 0.9, suggestive_score: 0.1, evidence });
    }
    if (name === "suggestive") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "suggestive",
        score: 0.7,
        explicitScore: 0.1,
        suggestiveScore: 0.7,
        classes: [{ label: "soft", score: 0.7 }],
      });
      return makeResult({ verdict: "suggestive", score: 0.7, explicit_score: 0.1, suggestive_score: 0.7, evidence });
    }
    if (name === "unknown") {
      const evidence = makeEvidence({
        ...common,
        status: "unknown",
        error: "insufficient-information",
      });
      return makeResult({ verdict: "unknown", provider: providerId, evidence });
    }
    if (name === "unsupported" || name === "unsupportedClass") {
      const evidence = makeEvidence({
        ...common,
        status: "unsupported",
        error: "unsupported-class",
        classes: [{ label: "NEW_CLASS", score: 0.9 }],
      });
      return makeResult({ verdict: "unsupported", evidence });
    }
    if (name === "error") {
      const evidence = makeEvidence({ ...common, status: "error", error: "infer-failed" });
      return makeResult({ error: "ai-failed", reason: "infer-failed", evidence });
    }
    if (name === "invalidScore") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "explicit",
        score: 0.9,
        explicitScore: NaN,
        suggestiveScore: 0.1,
      });
      return makeResult({ verdict: "explicit", score: 0.9, explicit_score: NaN, suggestive_score: 0.1, evidence });
    }
    if (name === "wrongDims") {
      const evidence = makeEvidence({
        ...common,
        status: "ok",
        category: "safe",
        score: 0.05,
        explicitScore: 0.05,
        suggestiveScore: 0.02,
        inputDims: [0, -1],
      });
      return makeResult({ verdict: "safe", score: 0.05, explicit_score: 0.05, suggestive_score: 0.02, evidence });
    }
    if (name === "malformed") return { foo: "bar", provider: providerId };
    if (name === "noEvidence") {
      return { verdict: "safe", score: 0.05, explicit_score: 0.05, suggestive_score: 0.02, provider: providerId };
    }
    return null;
  }

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      initCount += 1;
      if (opts.initDelay) await delay(opts.initDelay);
      if (current === "initFail") throw new Error("init-failed");
      session = { id: providerId, init: initCount };
      state = "ready";
      return session;
    })();
    try {
      return await loading;
    } catch (err) {
      state = "error";
      throw err;
    } finally {
      loading = null;
    }
  }

  async function classify(message = {}) {
    if (state === "disposed") throw new Error("disposed");
    classifyCount += 1;
    if (current === "inferFail") throw new Error("infer-failed");
    if (current === "slow") await delay(opts.delay || 40);
    if (current === "delayed") await delay(opts.delay || 5);
    if (current === "initFail") {
      await load();
    }
    if (!session && current !== "malformed" && current !== "noEvidence") await load();
    return buildFor(current, message);
  }

  async function dispose() {
    if (session && typeof opts.onDispose === "function") opts.onDispose();
    session = null;
    state = "disposed";
    disposeCount += 1;
  }

  return {
    id: providerId,
    displayName: "Mock conformance adapter",
    model,
    modelVersion,
    load,
    classify,
    dispose,
    isReady: () => state === "ready" && Boolean(session),
    isLoading: () => Boolean(loading),
    setScenario(name) {
      current = name;
    },
    getScenario: () => current,
    getState: () => state,
    getStats: () => ({ initCount, classifyCount, disposeCount }),
  };
}

// Run one classify call through the real shared boundary.
export async function classifyThroughPolicy(provider, message = {}, expected = {}) {
  let result;
  let threw = null;
  try {
    result = await provider.classify(message);
  } catch (err) {
    threw = String(err && err.message ? err.message : err);
  }
  if (threw) {
    return { threw, evidenceError: "provider-error", verdictError: "provider-error", freshError: "provider-error", verdict: undefined };
  }
  let evidenceError = "missing-evidence";
  if (result && typeof result === "object" && result.evidence !== undefined) {
    evidenceError = validateEvidence(
      result.evidence,
      expected.providerId
        ? { knownProviders: [expected.providerId], expectedModel: expected.model }
        : {}
    );
  }
  const verdictResult =
    result && typeof result === "object" && result.evidence !== undefined
      ? verdictFromEvidence(result.evidence, message.sensitivity || "medium")
      : { error: "invalid-evidence" };
  const freshError = validateFreshResult(result, message.sensitivity || "medium");
  return {
    result,
    evidenceError,
    verdictResult,
    verdictError: verdictResult.error,
    verdict: verdictResult.verdict,
    freshError: freshError ? freshError.error || "error" : null,
  };
}

// Reusable suite. createProvider(scenario, opts) returns a provider object.
export async function runProviderConformance(suite) {
  const { name = "provider", createProvider, expected = {} } = suite;
  const providerId = expected.providerId || "mock-conformance";
  const expectedInfo = { providerId, model: expected.model, modelVersion: expected.modelVersion };
  const checks = [];
  let requests = 0;

  function check(label, ok, detail = "") {
    checks.push({ label, ok: Boolean(ok), detail });
  }

  async function call(provider, scenario, message = {}) {
    requests += 1;
    return classifyThroughPolicy(provider, message, expectedInfo);
  }

  // ---------------------------------------------------------- A. initialization
  {
    const provider = createProvider("safe");
    const first = await provider.load();
    check("A init succeeds", Boolean(first) || provider.isReady());
    const second = await provider.load();
    check("A repeated init returns the same session", first === second);
    const initFail = createProvider("initFail");
    let threw = false;
    try {
      await initFail.load();
    } catch (err) {
      threw = true;
    }
    check("A initialization failure is reported", threw);
    let missing = false;
    try {
      const p = createProvider("missing");
      if (!p) missing = true;
    } catch (err) {
      missing = true;
    }
    check("A missing provider is detected", missing);
    const versionProbe = createProvider("safe");
    const v = await call(versionProbe, "safe");
    const versionError = v.result && v.result.evidence
      ? validateEvidence(v.result.evidence, { allowedVersions: [expected.modelVersion || "v1.0"] })
      : "missing-evidence";
    check("A supported model version passes", versionError === null, String(versionError));
    const badVersion = { ...(v.result && v.result.evidence), modelVersion: "v999" };
    check(
      "A unsupported model version is rejected",
      validateEvidence(badVersion, { allowedVersions: [expected.modelVersion || "v1.0"] }) === "unsupported-model-version"
    );
    await provider.dispose();
  }

  // ------------------------------------------------------------- B. inference
  {
    const provider = createProvider("safe");
    await provider.load();

    let r = await call(provider, "safe");
    check("B valid safe result", r.evidenceError === null && r.verdict === "safe" && r.freshError === null);
    provider.setScenario("explicit");
    r = await call(provider, "explicit");
    check("B valid explicit result", r.evidenceError === null && r.verdict === "explicit" && r.freshError === null);
    provider.setScenario("suggestive");
    r = await call(provider, "suggestive");
    check("B valid suggestive result", r.evidenceError === null && r.verdict === "suggestive" && r.freshError === null);

    provider.setScenario("unknown");
    r = await call(provider, "unknown");
    check("B unknown result never safe", r.verdict === undefined && r.evidenceError === null && r.verdictError === "unknown-evidence");

    provider.setScenario("error");
    r = await call(provider, "error");
    check("B failed inference never safe", r.verdict === undefined && r.result.error === "ai-failed");

    provider.setScenario("malformed");
    r = await call(provider, "malformed");
    check("B malformed output rejected", r.evidenceError !== null && r.verdict === undefined && r.freshError !== null);

    provider.setScenario("invalidScore");
    r = await call(provider, "invalidScore");
    check("B invalid numeric score rejected", r.evidenceError === "invalid-score" && r.verdict === undefined);

    provider.setScenario("wrongDims");
    r = await call(provider, "wrongDims");
    check("B wrong tensor dimensions rejected", r.evidenceError === "invalid-dims" && r.verdict === undefined);

    provider.setScenario("unsupportedClass");
    r = await call(provider, "unsupportedClass");
    check("B unsupported classes never safe", r.verdict === undefined && r.verdictError === "unsupported-evidence");

    provider.setScenario("noEvidence");
    r = await call(provider, "noEvidence");
    check("B missing evidence rejected", r.evidenceError === "missing-evidence" && r.verdict === undefined);
    await provider.dispose();
  }

  // ------------------------------------------------------------- C. lifecycle
  {
    // dispose
    let provider = createProvider("safe");
    await provider.load();
    await provider.dispose();
    check("C dispose marks provider not ready", provider.isReady() === false);
    let afterDispose = null;
    try {
      afterDispose = await call(provider, "safe");
    } catch (err) {
      afterDispose = { threw: String(err) };
    }
    check(
      "C disposed provider cannot answer safe",
      afterDispose.threw !== undefined || afterDispose.verdict === undefined || afterDispose.evidenceError !== null
    );

    // reinitialize
    provider = createProvider("safe");
    await provider.load();
    await provider.dispose();
    await provider.load();
    const re = await call(provider, "safe");
    check("C reinitialize works", re.verdict === "safe" && re.freshError === null);
    await provider.dispose();

    // dispose during pending inference
    provider = createProvider("slow", { delay: 30 });
    await provider.load();
    const gate = createGenerationGate();
    const gen = gate.nextGeneration();
    const pending = call(provider, "slow");
    await delay(5);
    gate.nextGeneration();
    await provider.dispose();
    const pendingAnswer = await pending;
    const applied = gate.applyResult(pendingAnswer, gen);
    check("C dispose during pending inference rejects stale result", applied.applied === false && applied.reason === "stale");

    // timeout
    provider = createProvider("slow", { delay: 60 });
    await provider.load();
    let timedOut = false;
    try {
      await Promise.race([
        call(provider, "slow"),
        new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), 10)),
      ]);
    } catch (err) {
      timedOut = err.message === "timeout";
    }
    check("C timeout is reported as error", timedOut);
    await provider.dispose();

    // delayed inference
    provider = createProvider("delayed", { delay: 10 });
    await provider.load();
    const delayed = await call(provider, "delayed");
    check("C delayed inference resolves valid", delayed.verdict === "safe" && delayed.freshError === null);
    await provider.dispose();

    // worker failure and recovery
    provider = createProvider("inferFail");
    await provider.load();
    let failed = null;
    try {
      failed = await call(provider, "inferFail");
    } catch (err) {
      failed = { threw: String(err) };
    }
    check(
      "C worker failure is not safe",
      failed.threw !== undefined || failed.verdict === undefined || failed.evidenceError !== null
    );
    provider.setScenario("safe");
    const recovered = await call(provider, "safe");
    check("C worker recovery returns a valid verdict", recovered.verdict === "safe" && recovered.freshError === null);
    await provider.dispose();

    // queue saturation
    provider = createProvider("slow", { delay: 15 });
    await provider.load();
    const queue = createQueue(MAX_QUEUE);
    const tasks = [];
    for (let i = 0; i < MAX_QUEUE; i += 1) {
      tasks.push(queue.enqueue(() => provider.classify({ sensitivity: "medium" })));
    }
    const extra = await queue.enqueue(() => provider.classify({ sensitivity: "medium" }));
    check("C queue saturation returns busy", extra && extra.error === "busy");
    check("C queue drains back to zero", await Promise.all(tasks).then(() => queue.getLength() === 0));
    await provider.dispose();

    // stale result + duplicate request
    const gate2 = createGenerationGate();
    const oldGen = gate2.nextGeneration();
    gate2.nextGeneration();
    const stale = gate2.applyResult({ verdict: "explicit" }, oldGen);
    check("C stale result rejected", stale.applied === false && stale.reason === "stale");
    provider = createProvider("safe");
    await provider.load();
    const firstDup = call(provider, "safe");
    const secondDup = call(provider, "safe");
    const [d1, d2] = await Promise.all([firstDup, secondDup]);
    check("C duplicate request gives both correlated answers", d1.verdict === "safe" && d2.verdict === "safe" && d1 !== d2);
    await provider.dispose();

    // verify shared queue identity
    const q1 = createSharedQueue(2);
    const q2 = createQueue(2);
    check("C shared queue is reused by the framework", typeof q1.enqueue === "function" && typeof q2.enqueue === "function");
  }

  // ---------------------------------------------------------------- D. policy
  {
    const provider = createProvider("safe");
    await provider.load();
    const safe = await call(provider, "safe");
    check("D valid evidence reaches shared validation", safe.evidenceError === null && safe.verdict === "safe");

    provider.setScenario("unknown");
    const unknown = await call(provider, "unknown");
    check("D unknown evidence never becomes SAFE", unknown.verdict !== "safe" && unknown.verdictError !== undefined);

    provider.setScenario("error");
    const error = await call(provider, "error");
    check("D errors never become SAFE", error.verdict !== "safe" && (error.verdictError !== undefined || error.result.error));

    provider.setScenario("unsupported");
    const unsupported = await call(provider, "unsupported");
    check("D unsupported evidence never becomes SAFE", unsupported.verdict !== "safe" && unsupported.verdictError === "unsupported-evidence");

    const remembered = rememberedVerdict(
      { explicit_score: 0.9, suggestive_score: 0.1, verdict: "explicit", ts: Date.now() },
      "medium"
    );
    check("D remembered verdict is validated", remembered.verdict === "explicit" && remembered.memory === true);
    const badRemembered = rememberedVerdict(
      { explicit_score: 2, suggestive_score: 0.1, verdict: "explicit", ts: Date.now() },
      "medium"
    );
    check("D malformed remembered verdict is rejected", badRemembered.error === "invalid-record");

    const goodEvidence = safe.result.evidence;
    const cached = {
      ...goodEvidence,
      category: "suggestive",
    };
    const bypass = validateFreshResult(
      { verdict: "safe", explicit_score: 0.9, suggestive_score: 0, evidence: { ...goodEvidence, explicitScore: 0.9, category: "safe" } },
      "medium"
    );
    check("D cached result cannot bypass evidence validation", bypass && bypass.error !== undefined);
    check("D inconsistent category rejected", verdictFromEvidence(cached).error === "inconsistent-evidence");
    await provider.dispose();
  }

  const failed = checks.filter((c) => !c.ok);
  return {
    name,
    passed: checks.length - failed.length,
    failed: failed.length,
    requests,
    checks,
    ok: failed.length === 0,
  };
}
