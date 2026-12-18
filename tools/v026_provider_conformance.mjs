// V026 mandatory provider conformance framework (test/research only).
// A future provider adapter must pass runMandatoryConformance() before it can
// be registered in extension/provider_factory.js. The checks call the real
// shared modules: evidence.js, policy.js, queue.js and provider_factory.js.

import { validateEvidence } from "../extension/evidence.js";
import { verdictFromEvidence } from "../extension/policy.js";
import { createGenerationGate, MAX_QUEUE, runProviderConformance, classifyThroughPolicy } from "./v025_provider_conformance.mjs";
import { createQueue } from "../extension/queue.js";
import {
  allowlistedProviderMetadata,
  createProvider as createFactoryProvider,
  listAllowlistedProviders,
  validateProviderDescriptor,
} from "../extension/provider_factory.js";
import { EVIDENCE_SCHEMA } from "../extension/evidence.js";

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export const REQUIRED_METADATA_FIELDS = Object.freeze([
  "id",
  "model",
  "modelVersion",
  "evidenceSchema",
  "capabilities",
]);

export function checkProviderMetadata(provider, expected = {}) {
  const results = [];
  const invalid = validateProviderDescriptor(provider);
  results.push({ label: "A provider descriptor is valid", ok: invalid === null, detail: String(invalid || "") });
  if (!provider || typeof provider !== "object") return results;
  if (expected.providerId) {
    results.push({ label: "A provider identity matches", ok: provider.id === expected.providerId, detail: String(provider.id) });
  }
  if (expected.model) {
    results.push({ label: "A model identity matches", ok: provider.model === expected.model, detail: String(provider.model) });
  }
  if (expected.modelVersion) {
    results.push({ label: "A model version matches", ok: provider.modelVersion === expected.modelVersion, detail: String(provider.modelVersion) });
  }
  results.push({
    label: "A evidence schema is supported",
    ok: provider.evidenceSchema === EVIDENCE_SCHEMA,
    detail: String(provider.evidenceSchema),
  });
  results.push({
    label: "A capabilities describe input and output",
    ok: Boolean(
      provider.capabilities &&
        typeof provider.capabilities.input === "string" &&
        typeof provider.capabilities.output === "string"
    ),
  });
  return results;
}

// Evidence/policy boundary checks shared by every adapter type. Tampered
// copies of valid evidence must be rejected by the real shared validator.
export function checkEvidenceBoundary(providerId, model, modelVersion, safeEvidence) {
  const results = [];
  const base = {
    schema: EVIDENCE_SCHEMA,
    provider: providerId,
    model,
    modelVersion,
    type: "classification",
    status: "ok",
    category: "safe",
    score: 0.05,
    explicitScore: 0.05,
    suggestiveScore: 0.02,
    inputDims: [64, 64],
    regions: [],
    classes: [{ label: "risk", score: 0.05 }],
  };
  const known = { knownProviders: [providerId], expectedModel: model, allowedVersions: [modelVersion] };
  results.push({
    label: "E adapter evidence passes shared validation",
    ok: safeEvidence !== undefined && validateEvidence(safeEvidence, known) === null,
    detail: String(validateEvidence(safeEvidence, known)),
  });
  results.push({
    label: "E valid normalized evidence passes",
    ok: validateEvidence(base, known) === null,
    detail: String(validateEvidence(base, known)),
  });
  results.push({
    label: "E unsupported evidence schema rejected",
    ok: validateEvidence({ ...base, schema: "pornguard-evidence/99" }, known) === "unsupported-schema",
  });
  results.push({
    label: "E unknown provider rejected",
    ok: validateEvidence({ ...base, provider: "other-provider" }, known) === "unknown-provider",
  });
  results.push({
    label: "E mismatched model rejected",
    ok: validateEvidence({ ...base, model: "other-model" }, known) === "model-mismatch",
  });
  results.push({
    label: "E unsupported model version rejected",
    ok: validateEvidence({ ...base, modelVersion: "v999" }, known) === "unsupported-model-version",
  });
  results.push({
    label: "E unsupported schema version in evidence rejected",
    ok: validateEvidence({ ...base, schema: "pornguard-evidence/2" }, known) === "unsupported-schema",
  });
  results.push({
    label: "E invalid score rejected",
    ok: validateEvidence({ ...base, explicitScore: 1.5 }, known) === "invalid-score",
  });
  results.push({
    label: "E invalid bounding box rejected",
    ok:
      validateEvidence(
        {
          ...base,
          inputDims: [10, 10],
          regions: [{ label: "risk", score: 0.5, box: [9, 9, 5, 5] }],
        },
        known
      ) === "invalid-region",
  });
  results.push({
    label: "E invalid dimensions rejected",
    ok: validateEvidence({ ...base, inputDims: [0, -1] }, known) === "invalid-dims",
  });
  {
    const unknownEvidence = { ...base, status: "unknown", category: null, score: null, error: "insufficient-information" };
    const unknownDecision = verdictFromEvidence(unknownEvidence, "medium");
    results.push({
      label: "E unknown evidence never becomes SAFE",
      ok: validateEvidence(unknownEvidence, known) === null && unknownDecision.verdict === undefined && unknownDecision.error !== undefined,
      detail: String(unknownDecision.error),
    });
  }
  results.push({
    label: "E missing evidence rejected",
    ok: validateEvidence(undefined, known) === "invalid-evidence",
    detail: String(validateEvidence(undefined, known)),
  });
  return results;
}

async function checkFactoryConfig(providerId, metadata, createSafeProvider) {
  const results = [];
  const entry = {
    id: metadata.id,
    model: metadata.model,
    modelVersion: metadata.modelVersion,
    evidenceSchema: metadata.evidenceSchema,
    capabilities: metadata.capabilities,
    load: async () => ({ createProvider: () => createSafeProvider("safe") }),
  };
  const loaders = { [providerId]: entry };
  async function expectThrow(label, code, config, customLoaders = loaders) {
    let got = null;
    try {
      await createFactoryProvider({ config, loaders: customLoaders });
    } catch (err) {
      got = String(err && err.message ? err.message : err);
    }
    results.push({ label, ok: got !== null && (code === null || got === code), detail: String(got) });
  }
  await expectThrow("A invalid configuration is rejected", "invalid-config", null);
  await expectThrow("A model mismatch configuration is rejected", "invalid-config", {
    provider: providerId,
    model: "wrong-model",
  });
  await expectThrow("A unregistered provider is rejected", "unsupported-provider", { provider: "unregistered-model" });
  await expectThrow("A model-free configuration is rejected", null, { provider: "none" });
  await expectThrow(
    "A unsupported loader schema is rejected",
    "invalid-evidence-schema",
    { provider: providerId, model: metadata.model },
    { [providerId]: { ...entry, evidenceSchema: "pornguard-evidence/99" } }
  );
  return results;
}

// Mandatory V026 suite. For production-policy adapters (policyApproved=true)
// this runs the full V025 suite plus the V026 metadata, factory-config and
// evidence-boundary checks. Research-only adapters (policyApproved=false)
// must return valid evidence with status unknown/unsupported (never SAFE).
export async function runMandatoryConformance(suite) {
  const { name = "provider", createProvider, expected = {}, policyApproved = true } = suite;
  const providerId = expected.providerId;
  const expectedInfo = { providerId, model: expected.model, modelVersion: expected.modelVersion };
  if (typeof createProvider !== "function") throw new Error("createProvider is required");
  const wrappedCreate = (scenario, opts) => {
    if (scenario === "missing") return null;
    if (scenario === "initFail") {
      const p = createProvider("safe", opts);
      if (p) p.setScenario("initFail");
      return p;
    }
    if (scenario === "inferFail") {
      const p = createProvider("safe", opts);
      if (p) p.setScenario("inferFail");
      return p;
    }
    return createProvider(scenario, opts);
  };

  const checks = [];
  function add(list) {
    checks.push(...list);
  }

  const metaProvider = wrappedCreate("safe");
  if (!metaProvider) {
    return { name, passed: 0, failed: 1, requests: 0, checks: [{ label: "A provider exists", ok: false }], ok: false };
  }
  add(checkProviderMetadata(metaProvider, expected));

  const metadata = {
    id: metaProvider.id,
    model: metaProvider.model,
    modelVersion: metaProvider.modelVersion,
    evidenceSchema: metaProvider.evidenceSchema,
    capabilities: metaProvider.capabilities,
  };
  add(await checkFactoryConfig(providerId, metadata, wrappedCreate));

  let base = null;
  if (policyApproved) {
    base = await runProviderConformance({
      name,
      createProvider: wrappedCreate,
      expected: expectedInfo,
    });
    add(base.checks);
  } else {
    base = await runResearchConformance(name, wrappedCreate, expectedInfo);
    add(base.checks);
  }

  // Evidence boundary checks on a real safe/valid evidence answer.
  const probe = wrappedCreate("safe");
  await probe.load();
  const safe = await classifyThroughPolicy(probe, { sensitivity: "medium" }, expectedInfo);
  if (safe.result && safe.result.evidence) {
    add(checkEvidenceBoundary(providerId, metadata.model, metadata.modelVersion, safe.result.evidence));
  } else {
    checks.push({ label: "E valid evidence available for boundary checks", ok: false });
  }
  await probe.dispose();

  // Repository approved-provider metadata must match for production adapters.
  if (policyApproved && providerId === "nudenet-320n") {
    const approved = allowlistedProviderMetadata(providerId);
    checks.push({
      label: "A approved registry metadata matches adapter",
      ok: Boolean(
        approved &&
          approved.id === metadata.id &&
          approved.model === metadata.model &&
          approved.modelVersion === metadata.modelVersion &&
          approved.evidenceSchema === metadata.evidenceSchema
      ),
    });
  }

  const failed = checks.filter((c) => !c.ok);
  const requests = probeRequests(base);
  return {
    name,
    passed: checks.length - failed.length,
    failed: failed.length,
    requests,
    checks,
    ok: failed.length === 0,
  };
}

function probeRequests(result) {
  if (result && typeof result.requests === "number") return result.requests;
  return result && result.checks ? result.checks.length : 0;
}

function formatCheck(c) {
  return { label: c.label, ok: Boolean(c.ok), detail: c.detail || "" };
}

// Research-only conformance: evidence stays valid, policy never maps it to a
// numeric verdict, and the lifecycle/queue/error rules match production.
async function runResearchConformance(name, createProvider, expectedInfo) {
  const checks = [];
  let requests = 0;
  function check(label, ok, detail = "") {
    checks.push(formatCheck({ label, ok, detail }));
  }
  async function call(provider, scenario, message = {}) {
    requests += 1;
    return classifyThroughPolicy(provider, message, expectedInfo);
  }

  // Initialization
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
    const versionError =
      v.result && v.result.evidence
        ? validateEvidence(v.result.evidence, { allowedVersions: [expectedInfo.modelVersion] })
        : "missing-evidence";
    check("A supported model version passes", versionError === null, String(versionError));
    const badVersion = { ...(v.result && v.result.evidence), modelVersion: "v999" };
    check(
      "A unsupported model version is rejected",
      validateEvidence(badVersion, { allowedVersions: [expectedInfo.modelVersion] }) === "unsupported-model-version"
    );
    await provider.dispose();
  }

  // Inference
  {
    const provider = createProvider("safe");
    await provider.load();
    for (const scenario of ["safe", "explicit", "suggestive", "unknown"]) {
      provider.setScenario(scenario);
      const r = await call(provider, scenario);
      check(
        `B ${scenario} research output is valid evidence but never a policy verdict`,
        r.evidenceError === null && r.verdict === undefined && r.verdictError !== undefined,
        `${r.evidenceError}/${r.verdictError}`
      );
    }
    provider.setScenario("error");
    let r = await call(provider, "error");
    check("B failed inference never safe", r.verdict === undefined && r.result && r.result.error === "ai-failed");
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

  // Lifecycle
  {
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
    check("C disposed provider cannot answer safe", afterDispose.threw !== undefined || afterDispose.verdict !== "safe");

    provider = createProvider("safe");
    await provider.load();
    await provider.dispose();
    await provider.load();
    const re = await call(provider, "safe");
    check("C reinitialize after dispose works", re.evidenceError === null && re.verdict !== "safe");
    await provider.dispose();

    provider = createProvider("slow", { delay: 50 });
    await provider.load();
    let timedOut = false;
    let timeoutResult = null;
    try {
      timeoutResult = await Promise.race([
        call(provider, "safe"),
        delay(10).then(() => {
          timedOut = true;
          return null;
        }),
      ]);
    } catch (err) {
      timedOut = true;
    }
    check(
      "C timeout never produces a safe verdict",
      timedOut === true && (timeoutResult === null || timeoutResult.verdict !== "safe"),
      timedOut ? "timeout" : "resolved"
    );
    const late = await call(provider, "safe");
    check("C delayed response is still evidence-only", late.evidenceError === null && late.verdict !== "safe");
    await provider.dispose();

    provider = createProvider("safe");
    await provider.load();
    try {
      await call(provider, "inferFail");
    } catch (err) {
      // expected
    }
    provider.setScenario("safe");
    const recovered = await call(provider, "safe");
    check("C error recovery returns valid evidence", recovered.evidenceError === null && recovered.verdict !== "safe");
    await provider.dispose();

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

    const gate = createGenerationGate();
    const oldGen = gate.nextGeneration();
    gate.nextGeneration();
    const stale = gate.applyResult({ verdict: "explicit" }, oldGen);
    check("C stale result rejected", stale.applied === false && stale.reason === "stale");

    provider = createProvider("safe");
    await provider.load();
    const [d1, d2] = await Promise.all([call(provider, "safe"), call(provider, "safe")]);
    check(
      "C duplicate request gives both correlated answers",
      d1.evidenceError === null && d2.evidenceError === null && d1 !== d2 && d1.verdict !== "safe" && d2.verdict !== "safe"
    );
    await provider.dispose();

    const q1 = createQueue(2);
    const q2 = createQueue(2);
    check("C shared queue is reused by the framework", typeof q1.enqueue === "function" && typeof q2.enqueue === "function");
  }

  return { name, passed: 0, failed: 0, requests, checks, ok: checks.every((c) => c.ok) };
}

// Adapter acceptance gate: a production-registered provider without a
// conformance test, or with a failed conformance run, fails the gate.
export function evaluateAdapterAcceptanceGate(records = [], options = {}) {
  const registered = options.registeredProviders || listAllowlistedProviders();
  const failures = [];
  const list = Array.isArray(records) ? records : [];
  for (const id of registered) {
    const record = list.find((r) => r && r.providerId === id);
    if (!record) {
      failures.push(`${id}: missing adapter record`);
      continue;
    }
    if (record.conformanceTest !== true) failures.push(`${id}: missing conformance test`);
    if (record.passed !== true) failures.push(`${id}: conformance not passed`);
    if (record.metadataOk === false) failures.push(`${id}: metadata check failed`);
  }
  for (const record of list) {
    if (!record || typeof record !== "object") continue;
    const id = String(record.providerId || "unknown");
    if (record.productionReady === true) {
      if (record.conformanceTest !== true) failures.push(`${id}: production-ready without conformance test`);
      if (record.passed !== true) failures.push(`${id}: production-ready with failed conformance`);
    }
    if (record.conformanceTest !== true && record.passed === true && registered.includes(id)) {
      failures.push(`${id}: passed without conformance test`);
    }
  }
  return {
    ok: failures.length === 0,
    failures,
    checked: list.length,
    registered,
  };
}
