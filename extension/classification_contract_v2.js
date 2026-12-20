// Experimental classification contract V2 (NOT production).
// Model-neutral compatibility layer. Production evidence.js and policy.js are
// untouched. This module preserves original model outputs and never invents
// explicit/suggestive/safe probabilities.

import { makeEvidence, EVIDENCE_SCHEMA } from "./evidence.js";

export const CONTRACT_VERSION = "classification-contract-v2-experimental";

export const OUTPUT_KINDS = Object.freeze(["detection", "classification", "multilabel"]);

function isValidApprovedMapping(am) {
  return (
    am !== null &&
    typeof am === "object" &&
    typeof am.version === "string" &&
    am.version.length > 0 &&
    typeof am.map === "function"
  );
}

function validateReturnedMapping(result) {
  if (!result || typeof result !== "object") return null;
  const { category, explicitScore, suggestiveScore, score } = result;
  if (typeof category !== "string" || category.length === 0) return null;
  if (typeof explicitScore !== "number" || !Number.isFinite(explicitScore)) return null;
  if (typeof suggestiveScore !== "number" || !Number.isFinite(suggestiveScore)) return null;
  if (typeof score !== "number" || !Number.isFinite(score)) return null;
  if (explicitScore < 0 || explicitScore > 1) return null;
  if (suggestiveScore < 0 || suggestiveScore > 1) return null;
  if (score < 0 || score > 1) return null;
  return { category, explicitScore, suggestiveScore, score };
}

function labelsMatch(actual, expected) {
  if (!Array.isArray(expected)) return true;
  if (!Array.isArray(actual) || actual.length !== expected.length) return false;
  for (let i = 0; i < expected.length; i += 1) if (actual[i] !== expected[i]) return false;
  return true;
}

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

  // Empty detection result is not automatically safe.
  if (raw.regions.length === 0 && options.emptyResultIsNegative !== true) {
    return makeEvidence({ ...base, status: "unknown", error: "empty-detection-result", classes: [] });
  }

  const am = isValidApprovedMapping(options.approvedMapping) ? options.approvedMapping : null;

  const regions = [];
  const classes = [];
  let unsupported = false;
  for (const r of raw.regions) {
    if (!r || typeof r.label !== "string" || r.label.length === 0) {
      return makeEvidence({ ...base, status: "error", error: "invalid-detection-output" });
    }
    if (typeof r.score !== "number" || !Number.isFinite(r.score) || r.score < 0 || r.score > 1) {
      return makeEvidence({ ...base, status: "error", error: "invalid-score" });
    }
    if (!Array.isArray(r.box) || r.box.length !== 4 || !r.box.every((v) => typeof v === "number" && Number.isFinite(v) && v >= 0)) {
      return makeEvidence({ ...base, status: "error", error: "invalid-box" });
    }
    regions.push({ label: r.label, score: r.score, box: r.box.slice() });
    if (!classes.some((c) => c.label === r.label)) classes.push({ label: r.label, score: r.score });
    if (options.knownLabels && !options.knownLabels.has(r.label)) unsupported = true;
  }

  if (unsupported) {
    return makeEvidence({ ...base, status: "unsupported", error: "unsupported-class", classes, regions });
  }

  // Without approved mapping, detection stays unknown.
  if (!am) {
    return makeEvidence({
      ...base,
      status: "unknown",
      error: "policy-not-approved",
      classes,
      regions,
      provenance: { ...base.provenance, probabilitiesPreserved: true },
    });
  }

  // Approved mapping must supply real mapped scores.
  let mapped;
  try { mapped = am.map(raw); } catch (e) { mapped = null; }
  const validated = validateReturnedMapping(mapped);
  if (!validated) {
    return makeEvidence({ ...base, status: "error", error: "invalid-approved-mapping-result", classes, regions });
  }

  // Empty negative with approved mapping: still requires explicit mapped values (already validated).
  if (raw.regions.length === 0 && options.emptyResultIsNegative === true) {
    return makeEvidence({
      ...base,
      status: "ok",
      category: validated.category,
      explicitScore: validated.explicitScore,
      suggestiveScore: validated.suggestiveScore,
      score: validated.score,
      classes,
      regions,
      provenance: { ...base.provenance, approvedMappingVersion: am.version, mappingValidated: true },
    });
  }

  return makeEvidence({
    ...base,
    status: "ok",
    category: validated.category,
    explicitScore: validated.explicitScore,
    suggestiveScore: validated.suggestiveScore,
    score: validated.score,
    classes,
    regions,
    provenance: { ...base.provenance, approvedMappingVersion: am.version, mappingValidated: true },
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

  // Class ordering must match pinned contract when provided.
  if (!labelsMatch(labels, options.expectedLabels)) {
    return makeEvidence({ ...base, status: "error", error: "class-order-mismatch", classes: labels.map((l, i) => ({ label: l, score: probs[i] })) });
  }

  const classes = labels.map((label, i) => ({ label, score: probs[i] }));

  const am = isValidApprovedMapping(options.approvedMapping) ? options.approvedMapping : null;
  if (!am) {
    return makeEvidence({
      ...base,
      status: "unknown",
      error: "policy-not-approved",
      classes,
      provenance: { ...base.provenance, classOrder: [...labels], probabilitiesPreserved: true },
    });
  }

  let mapped;
  try { mapped = am.map(raw); } catch (e) { mapped = null; }
  const validated = validateReturnedMapping(mapped);
  if (!validated) {
    return makeEvidence({ ...base, status: "error", error: "invalid-approved-mapping-result", classes });
  }

  return makeEvidence({
    ...base,
    status: "ok",
    category: validated.category,
    explicitScore: validated.explicitScore,
    suggestiveScore: validated.suggestiveScore,
    score: validated.score,
    classes,
    provenance: { ...base.provenance, classOrder: [...labels], approvedMappingVersion: am.version, mappingValidated: true },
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

  if (!labelsMatch(labels, options.expectedLabels)) {
    return makeEvidence({ ...base, status: "error", error: "class-order-mismatch", classes: labels.map((l, i) => ({ label: l, score: scores[i] })) });
  }

  const classes = labels.map((label, i) => ({ label, score: scores[i] }));

  const am = isValidApprovedMapping(options.approvedMapping) ? options.approvedMapping : null;
  if (!am) {
    return makeEvidence({
      ...base,
      status: "unknown",
      error: "policy-not-approved",
      classes,
      provenance: { ...base.provenance, labels: [...labels], probabilitiesPreserved: true },
    });
  }

  let mapped;
  try { mapped = am.map(raw); } catch (e) { mapped = null; }
  const validated = validateReturnedMapping(mapped);
  if (!validated) {
    return makeEvidence({ ...base, status: "error", error: "invalid-approved-mapping-result", classes });
  }

  return makeEvidence({
    ...base,
    status: "ok",
    category: validated.category,
    explicitScore: validated.explicitScore,
    suggestiveScore: validated.suggestiveScore,
    score: validated.score,
    classes,
    provenance: { ...base.provenance, labels: [...labels], approvedMappingVersion: am.version, mappingValidated: true },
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

export { EVIDENCE_SCHEMA, isValidApprovedMapping, validateReturnedMapping };