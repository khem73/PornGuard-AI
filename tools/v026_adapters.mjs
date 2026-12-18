// V026 research/test provider factories (NOT production).
// Each factory creates a provider object that satisfies the V026 internal
// provider factory interface (metadata + lifecycle methods). Only the
// NudeNet synthetic provider and the existing mock exercise shared policy;
// Owen XS and Nano stay research-only and return evidence with status
// "unknown" (no approved policy mapping), so they can never become SAFE.

import { makeEvidence, EVIDENCE_SCHEMA } from "../extension/evidence.js";
import { verdictFromScores } from "../extension/policy.js";
import { evidenceFromLabels } from "../extension/engine.js";
import {
  owenProbabilitiesToEvidence,
  NANO_LABELS,
  nanoOutputToEvidence,
  syntheticGridToResult,
  SYNTHETIC_PROVIDER,
} from "./v025_adapters.mjs";

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function buildProvider(meta, scenarioBuild, opts = {}) {
  let state = "uninitialized";
  let session = null;
  let loading = null;
  let current = opts.scenario || "safe";
  let initCount = 0;
  let disposeCount = 0;

  async function load() {
    if (session) return session;
    if (loading) return loading;
    loading = (async () => {
      initCount += 1;
      if (current === "initFail") throw new Error("init-failed");
      if (opts.initDelay) await delay(opts.initDelay);
      session = { id: meta.id, init: initCount };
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
    if (current === "inferFail") throw new Error("infer-failed");
    if (current === "slow") await delay(opts.delay || 25);
    if (current === "delayed") await delay(opts.delay || 5);
    if (!session && current !== "malformed" && current !== "noEvidence") await load();
    return scenarioBuild(current, message);
  }

  async function dispose() {
    disposeCount += 1;
    session = null;
    state = "disposed";
  }

  return {
    id: meta.id,
    displayName: opts.displayName || meta.id,
    model: meta.model,
    modelVersion: meta.modelVersion,
    evidenceSchema: meta.evidenceSchema || EVIDENCE_SCHEMA,
    capabilities: meta.capabilities || { input: "image-bytes", output: "classification", regions: false, wholeImage: true },
    labelCount: opts.labelCount || 0,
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
    getStats: () => ({ initCount, disposeCount }),
  };
}

// ------------------------------------------------- A. NudeNet synthetic
// Uses the real production adapter engine.evidenceFromLabels + shared policy.
export const NUDENET_SYNTHETIC_META = {
  id: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  evidenceSchema: EVIDENCE_SCHEMA,
  capabilities: { input: "image-bytes", output: "detection", regions: true, wholeImage: false },
};

export function createNudenetSyntheticProvider(scenario = "safe", opts = {}) {
  function build(name, message = {}) {
    const sensitivity = message.sensitivity || "medium";
    const common = {
      provider: NUDENET_SYNTHETIC_META.id,
      model: NUDENET_SYNTHETIC_META.model,
      modelVersion: NUDENET_SYNTHETIC_META.modelVersion,
      type: "detection",
      inputDims: [64, 64],
      provenance: { adapter: "tools/v026_adapters.mjs", mode: "synthetic-nudenet" },
    };
    if (name === "safe" || name === "slow" || name === "delayed" || name === "unknown") {
      if (name === "unknown") {
        return { verdict: "unknown", provider: common.provider, evidence: makeEvidence({ ...common, status: "unknown", error: "insufficient-information" }) };
      }
      const labels = [{ class: "FACE_MALE", score: 0.9, box: [0, 0, 4, 4] }];
      const ev = evidenceFromLabels(labels, { sensitivity, inputDims: [64, 64] });
      const flat = { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0, sensitivity, provider: common.provider, model: common.model, modelVersion: common.modelVersion, evidence: ev };
      return flat;
    }
    if (name === "explicit") {
      const labels = [{ class: "FEMALE_BREAST_EXPOSED", score: 0.9, box: [1, 1, 8, 8] }];
      const ev = evidenceFromLabels(labels, { sensitivity, inputDims: [64, 64] });
      return { verdict: "explicit", score: 0.9, explicit_score: 0.9, suggestive_score: 0, sensitivity, provider: common.provider, model: common.model, modelVersion: common.modelVersion, evidence: ev };
    }
    if (name === "suggestive") {
      const labels = [{ class: "FEMALE_BREAST_COVERED", score: 0.8, box: [1, 1, 8, 8] }];
      const ev = evidenceFromLabels(labels, { sensitivity, inputDims: [64, 64] });
      const dec = verdictFromScores(ev.explicitScore, ev.suggestiveScore, sensitivity);
      return { verdict: dec.verdict, score: dec.score, explicit_score: ev.explicitScore, suggestive_score: ev.suggestiveScore, sensitivity, provider: common.provider, model: common.model, modelVersion: common.modelVersion, evidence: ev };
    }
    if (name === "unsupported" || name === "unsupportedClass") {
      const ev = evidenceFromLabels([{ class: "NEW_CLASS", score: 0.9, box: [0, 0, 4, 4] }], { sensitivity, inputDims: [64, 64] });
      return { verdict: "unsupported", provider: common.provider, evidence: ev };
    }
    if (name === "error") {
      const ev = evidenceFromLabels(null, { sensitivity });
      return { error: "ai-failed", reason: "invalid-labels", evidence: ev };
    }
    if (name === "malformed") return { foo: "bar" };
    if (name === "noEvidence") return { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0 };
    if (name === "invalidScore") {
      const ev = makeEvidence({ ...common, status: "ok", category: "explicit", score: 0.9, explicitScore: NaN, suggestiveScore: 0.1 });
      return { verdict: "explicit", score: 0.9, explicit_score: NaN, suggestive_score: 0.1, evidence: ev };
    }
    if (name === "wrongDims") {
      const ev = makeEvidence({ ...common, status: "ok", category: "safe", score: 0, explicitScore: 0, suggestiveScore: 0, inputDims: [0, -1] });
      return { verdict: "safe", score: 0, explicit_score: 0, suggestive_score: 0, evidence: ev };
    }
    return null;
  }
  return buildProvider(NUDENET_SYNTHETIC_META, build, { scenario, displayName: "NudeNet synthetic adapter", labelCount: 18, ...opts });
}

// ------------------------------------------------------ B. Owen XS synthetic
export const OWEN_SYNTHETIC_META = {
  id: "owen-xs",
  model: "owen-xs",
  modelVersion: "2b33625727f94d117e9896bec2521d8fa030caa2",
  evidenceSchema: EVIDENCE_SCHEMA,
  capabilities: { input: "image-bytes", output: "classification", regions: false, wholeImage: true },
};

export function createOwenSyntheticProvider(scenario = "safe", opts = {}) {
  function build(name) {
    const common = { provider: "owen-xs", model: "owen-xs", modelVersion: OWEN_SYNTHETIC_META.modelVersion };
    if (name === "safe" || name === "slow" || name === "delayed") {
      return { verdict: "unknown", evidence: owenProbabilitiesToEvidence([0.02, 0.05, 0.93]), ...common };
    }
    if (name === "explicit") {
      return { verdict: "unknown", evidence: owenProbabilitiesToEvidence([0.02, 0.95, 0.03]), ...common };
    }
    if (name === "suggestive" || name === "unknown") {
      return { verdict: "unknown", evidence: owenProbabilitiesToEvidence([0.05, 0.5, 0.45]), ...common };
    }
    if (name === "unsupported" || name === "unsupportedClass") {
      return { verdict: "unsupported", evidence: makeEvidence({ ...common, type: "classification", status: "unsupported", error: "unsupported-class", classes: [{ label: "NSFL", score: 0.9 }] }) };
    }
    if (name === "error") {
      return { error: "ai-failed", reason: "invalid-output", evidence: owenProbabilitiesToEvidence([NaN, 0.5, 0.5]) };
    }
    if (name === "malformed") return { foo: "bar" };
    if (name === "noEvidence") return { verdict: "unknown" };
    if (name === "invalidScore" || name === "wrongDims" || name === "unsupportedSchema") {
      const ev = makeEvidence({ ...common, type: "classification", status: "ok", category: "safe", score: 0.05, explicitScore: 0.05, suggestiveScore: 0.02, ...(name === "invalidScore" ? { explicitScore: NaN } : {}), ...(name === "wrongDims" ? { inputDims: [0, -1] } : {}) });
      return { verdict: "safe", evidence: ev };
    }
    return null;
  }
  return buildProvider(OWEN_SYNTHETIC_META, build, { scenario, displayName: "Owen XS synthetic adapter (research only)", ...opts });
}

// ------------------------------------------------- C. Nano synthetic
export const NANO_SYNTHETIC_META = {
  id: "notsosafety-vision-nano",
  model: "notsosafety-vision-nano",
  modelVersion: "v0.9-preview",
  evidenceSchema: EVIDENCE_SCHEMA,
  capabilities: { input: "image-bytes", output: "multilabel", regions: false, wholeImage: true },
};

export function createNanoSyntheticProvider(scenario = "safe", opts = {}) {
  function build(name) {
    const common = { provider: "notsosafety-vision-nano", model: "notsosafety-vision-nano", modelVersion: NANO_SYNTHETIC_META.modelVersion };
    if (name === "safe" || name === "slow" || name === "delayed") {
      return { verdict: "unknown", evidence: nanoOutputToEvidence([0.05, 0.02, 0.05, 0.9]), ...common };
    }
    if (name === "explicit") {
      return { verdict: "unknown", evidence: nanoOutputToEvidence([0.95, 0.02, 0.2, 0.1]), ...common };
    }
    if (name === "suggestive" || name === "unknown") {
      return { verdict: "unknown", evidence: nanoOutputToEvidence([0.1, 0.02, 0.9, 0.2]), ...common };
    }
    if (name === "unsupported" || name === "unsupportedClass") {
      return { verdict: "unsupported", evidence: makeEvidence({ ...common, type: "multilabel", status: "unsupported", error: "unsupported-class", classes: [{ label: NANO_LABELS[0], score: 0.9 }] }) };
    }
    if (name === "error") {
      return { error: "ai-failed", reason: "invalid-output", evidence: nanoOutputToEvidence([0.1, NaN, 0.2, 0.3]) };
    }
    if (name === "malformed") return { foo: "bar" };
    if (name === "noEvidence") return { verdict: "unknown" };
    if (name === "invalidScore" || name === "wrongDims") {
      const ev = makeEvidence({ ...common, type: "multilabel", status: "ok", category: "safe", score: 0.05, explicitScore: 0.05, suggestiveScore: 0.02, ...(name === "invalidScore" ? { suggestiveScore: NaN } : {}), ...(name === "wrongDims" ? { inputDims: [0, -1] } : {}) });
      return { verdict: "safe", evidence: ev };
    }
    return null;
  }
  return buildProvider(NANO_SYNTHETIC_META, build, { scenario, displayName: "NotSoSafety Nano synthetic adapter (research only)", ...opts });
}

// ------------------------------------------------- D. Hypothetical synthetic
export const SYNTHETIC_SYNTHETIC_META = {
  id: SYNTHETIC_PROVIDER,
  model: "synthetic-grid",
  modelVersion: "demo-1",
  evidenceSchema: EVIDENCE_SCHEMA,
  capabilities: { input: "image-bytes", output: "classification", regions: false, wholeImage: true },
};

export function createHypotheticalSyntheticProvider(scenario = "safe", opts = {}) {
  function build(name, message = {}) {
    const sensitivity = message.sensitivity || "medium";
    const cellsFor = {
      safe: [0.02, 0.04, 0.01, 0.03],
      slow: [0.02, 0.04, 0.01, 0.03],
      delayed: [0.02, 0.04, 0.01, 0.03],
      explicit: [0.1, 0.9, 0.2, 0.05],
    };
    if (cellsFor[name]) {
      return syntheticGridToResult({ cells: cellsFor[name] }, sensitivity);
    }
    if (name === "suggestive") {
      // The grid adapter maps the maximum cell to explicitScore only, so the
      // suggestive scenario uses a synthetic evidence record with both scores
      // and passes it through the shared policy.
      const decision = verdictFromScores(0.1, 0.7, sensitivity);
      const evidence = makeEvidence({
        provider: SYNTHETIC_PROVIDER,
        model: "synthetic-grid",
        modelVersion: "demo-1",
        type: "classification",
        status: "ok",
        category: decision.verdict,
        score: decision.score,
        explicitScore: 0.1,
        suggestiveScore: 0.7,
      });
      return {
        verdict: decision.verdict,
        score: decision.score,
        explicit_score: 0.1,
        suggestive_score: 0.7,
        sensitivity,
        provider: evidence.provider,
        model: evidence.model,
        modelVersion: evidence.modelVersion,
        evidence,
      };
    }
    if (name === "unknown") {
      return { verdict: "unknown", evidence: makeEvidence({ provider: SYNTHETIC_PROVIDER, model: "synthetic-grid", modelVersion: "demo-1", type: "classification", status: "unknown", error: "insufficient-information" }) };
    }
    if (name === "unsupported" || name === "unsupportedClass") {
      return { verdict: "unsupported", evidence: makeEvidence({ provider: SYNTHETIC_PROVIDER, model: "synthetic-grid", modelVersion: "demo-1", type: "classification", status: "unsupported", error: "unsupported-class", classes: [{ label: "cell", score: 0.9 }] }) };
    }
    if (name === "error") {
      const bad = syntheticGridToResult({ cells: [0.2, "x", 0.1, 0.1] }, sensitivity);
      return { error: "ai-failed", reason: "invalid-score", evidence: bad.evidence };
    }
    if (name === "malformed") return { foo: "bar" };
    if (name === "noEvidence") return { verdict: "safe", score: 0.01, explicit_score: 0.01, suggestive_score: 0 };
    if (name === "invalidScore") {
      const ev = makeEvidence({ provider: SYNTHETIC_PROVIDER, model: "synthetic-grid", modelVersion: "demo-1", type: "classification", status: "ok", category: "safe", score: 0.05, explicitScore: NaN, suggestiveScore: 0 });
      return { verdict: "safe", evidence: ev };
    }
    if (name === "wrongDims") {
      const ev = makeEvidence({ provider: SYNTHETIC_PROVIDER, model: "synthetic-grid", modelVersion: "demo-1", type: "classification", status: "ok", category: "safe", score: 0.05, explicitScore: 0.05, suggestiveScore: 0, inputDims: [0, -1] });
      return { verdict: "safe", evidence: ev };
    }
    return null;
  }
  return buildProvider(SYNTHETIC_SYNTHETIC_META, build, { scenario, displayName: "Hypothetical synthetic-grid adapter (test only)", ...opts });
}
