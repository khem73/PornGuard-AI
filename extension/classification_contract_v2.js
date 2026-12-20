// Experimental classification contract V2 (NOT production).
// Model-neutral compatibility layer. Production evidence.js and policy.js are
// untouched. This module preserves original model outputs and never invents
// explicit/suggestive/safe probabilities.

import { makeEvidence, EVIDENCE_SCHEMA } from "./evidence.js";

export const CONTRACT_VERSION = "classification-contract-v2-experimental";

export const OUTPUT_KINDS = Object.freeze(["detection", "classification", "multilabel"]);

// Detection: regions with labels, boxes, confidence. Preserves original labels.
export function normalizeDetection(raw, options = {}) {
  const provider = options.provider || "experimental-detection";
  const model = options.model || "experimental-detection";
  const modelVersion = options.modelVersion || "experimental";
  const base = {
    provider, model, modelVersion,
    type: "detection",
    inputDims: options.inputDims || null,
    provenance: { adapter: "classification_contract_v2", kind: "detection" },
  };
  if (!raw || !Array.isArray(raw.regions)) {
    return makeEvidence({ ...base, status: "error", error: "invalid-detection-output" });
  }
  const regions = [];
  const classes = [];
  let unsupported = false;
  for (const r of raw.regions) {
    if (!r || typeof r.label !== "string" || typeof r.score !== "number") {
      return makeEvidence({ ...base, status: "error", error: "invalid-detection-output" });
    }
    if (!Number.isFinite(r.score) || r.score < 0 || r.score > 1) {
      return makeEvidence({ ...base, status: "error", error: "invalid-score" });
    }
    if (Array.isArray(r.box) && r.box.length === 4) {
      for (const v of r.box) if (typeof v !== "number" || !Number.isFinite(v) || v < 0) {
        return makeEvidence({ ...base, status: "error", error: "invalid-box" });
      }
    }
    regions.push({ label: r.label, score: r.score, box: Array.isArray(r.box) ? r.box.slice() : [0, 0, 0, 0] });
    if (!classes.some((c) => c.label === r.label)) classes.push({ label: r.label, score: r.score });
    if (options.knownLabels && !options.knownLabels.has(r.label)) unsupported = true;
  }
  const status = unsupported ? "unsupported" : "ok";
  // Detection derives explicit/suggestive from region labels via caller; here keep raw scores only.
  return makeEvidence({
    ...base,
    status,
    ...(status === "unsupported" ? { category: null, error: "unsupported-class" } : {}),
    classes,
    regions,
    ...(status === "ok" ? { category: raw.category || "safe", explicitScore: raw.explicitScore ?? 0, suggestiveScore: raw.suggestiveScore ?? 0, score: raw.score ?? 0 } : {}),
  });
}

// Multiclass classification: preserve probabilities; no invented scores unless approved.
export function normalizeMulticlass(raw, options = {}) {
  const provider = options.provider || "experimental-classification";
  const model = options.model || "experimental-classification";
  const modelVersion = options.modelVersion || "experimental";
  const base = {
    provider, model, modelVersion,
    type: "classification",
    inputDims: options.inputDims || null,
    provenance: { adapter: "classification_contract_v2", kind: "classification" },
  };
  if (!raw || !Array.isArray(raw.probabilities)) {
    return makeEvidence({ ...base, status: "error", error: "invalid-output" });
  }
  const probs = raw.probabilities;
  if (probs.length === 0 || !probs.every((v) => typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 1)) {
    return makeEvidence({ ...base, status: "error", error: "invalid-probabilities" });
  }
  const labels = Array.isArray(raw.labels) && raw.labels.length === probs.length ? raw.labels : probs.map((_, i) => `class_${i}`);
  const classes = labels.map((label, i) => ({ label, score: probs[i] }));

  if (options.approvedMapping !== true) {
    // No approved policy mapping: preserve probabilities, status unknown.
    return makeEvidence({
      ...base,
      status: "unknown",
      error: "policy-not-approved",
      classes,
      provenance: { ...base.provenance, classOrder: [...labels], probabilitiesPreserved: true },
    });
  }
  // Approved mapping path: caller supplies explicit/suggestive scores derived legitimately.
  const explicitScore = typeof raw.explicitScore === "number" ? raw.explicitScore : 0;
  const suggestiveScore = typeof raw.suggestiveScore === "number" ? raw.suggestiveScore : 0;
  const category = raw.category || "safe";
  return makeEvidence({
    ...base,
    status: "ok",
    category,
    explicitScore,
    suggestiveScore,
    score: raw.score ?? Math.max(explicitScore, suggestiveScore),
    classes,
  });
}

// Multilabel classification: each label independent; preserve all scores.
export function normalizeMultilabel(raw, options = {}) {
  const provider = options.provider || "experimental-multilabel";
  const model = options.model || "experimental-multilabel";
  const modelVersion = options.modelVersion || "experimental";
  const base = {
    provider, model, modelVersion,
    type: "multilabel",
    inputDims: options.inputDims || null,
    provenance: { adapter: "classification_contract_v2", kind: "multilabel" },
  };
  if (!raw || !Array.isArray(raw.scores)) {
    return makeEvidence({ ...base, status: "error", error: "invalid-output" });
  }
  const scores = raw.scores;
  if (scores.length === 0 || !scores.every((v) => typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 1)) {
    return makeEvidence({ ...base, status: "error", error: "invalid-probabilities" });
  }
  const labels = Array.isArray(raw.labels) && raw.labels.length === scores.length ? raw.labels : scores.map((_, i) => `label_${i}`);
  const classes = labels.map((label, i) => ({ label, score: scores[i] }));

  if (options.approvedMapping !== true) {
    return makeEvidence({
      ...base,
      status: "unknown",
      error: "policy-not-approved",
      classes,
      provenance: { ...base.provenance, labels: [...labels], probabilitiesPreserved: true },
    });
  }
  return makeEvidence({
    ...base,
    status: "ok",
    category: raw.category || "safe",
    explicitScore: raw.explicitScore ?? 0,
    suggestiveScore: raw.suggestiveScore ?? 0,
    score: raw.score ?? 0,
    classes,
  });
}

// Inference failure: never safe.
export function normalizeFailure(options = {}) {
  const base = {
    provider: options.provider || "experimental",
    model: options.model || "experimental",
    modelVersion: options.modelVersion || "experimental",
    type: options.type || "classification",
    inputDims: options.inputDims || null,
    provenance: { adapter: "classification_contract_v2", kind: "failure" },
  };
  return makeEvidence({ ...base, status: "error", error: options.error || "inference-failed" });
}

// Unknown/uncertain: never safe.
export function normalizeUnknown(options = {}) {
  const base = {
    provider: options.provider || "experimental",
    model: options.model || "experimental",
    modelVersion: options.modelVersion || "experimental",
    type: options.type || "classification",
    inputDims: options.inputDims || null,
    provenance: { adapter: "classification_contract_v2", kind: "unknown" },
  };
  return makeEvidence({ ...base, status: "unknown", error: options.error || "insufficient-information" });
}

export { EVIDENCE_SCHEMA };