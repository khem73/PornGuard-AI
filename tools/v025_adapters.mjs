// V025 multi-model adapters (RESEARCH / TEST ONLY).
// These adapters are not imported by the extension and are not in any build.
// They demonstrate that different model output shapes can produce normalized
// evidence without touching content.js, shared policy or background.js.

import { makeEvidence } from "../extension/evidence.js";
import { verdictFromScores } from "../extension/policy.js";
import { evidenceFromLabels } from "../extension/engine.js";
import {
  OWEN_LABELS,
  OWEN_MODEL_ID,
  OWEN_MODEL_SHA256,
  OwenOutputError,
  owenScoresFromProbabilities,
} from "./model_research/qual_harness/owen_scoring.js";

export { OWEN_LABELS };

// ---------------------------------------------------------------- A. NudeNet
// Production detector adapter: labels + boxes -> detection evidence.
export function nudenetToEvidence(labels, options = {}) {
  return evidenceFromLabels(labels, options);
}

// ------------------------------------------------------------- B. Owen XS
export const OWEN_REVISION = "2b33625727f94d117e9896bec2521d8fa030caa2";
export const OWEN_NEAR_TIE_MARGIN = 0.10;
export const OWEN_EXACT_TIE_EPSILON = 1e-12;

function owenErrorEvidence(code) {
  return makeEvidence({
    provider: "owen-xs",
    model: OWEN_MODEL_ID,
    modelVersion: OWEN_REVISION,
    type: "classification",
    status: "error",
    error: code || "invalid-output",
    provenance: { adapter: "tools/v025_adapters.mjs", modelSha256: OWEN_MODEL_SHA256 },
  });
}

// Whole-image three-class classifier -> classification evidence.
// The three class probabilities are preserved with their pinned order
// (NSFL, NSFW, SFW). No threshold is approved for Owen, so status is
// "unknown": the evidence can never become SAFE through shared policy.
export function owenProbabilitiesToEvidence(probabilities) {
  let scored;
  try {
    scored = owenScoresFromProbabilities(probabilities);
  } catch (err) {
    if (err instanceof OwenOutputError) return owenErrorEvidence(err.code);
    return owenErrorEvidence("invalid-output");
  }
  const p = scored.probabilities;
  const ranked = OWEN_LABELS.map((label, index) => ({ label, score: p[index] })).sort(
    (a, b) => b.score - a.score || OWEN_LABELS.indexOf(a.label) - OWEN_LABELS.indexOf(b.label)
  );
  const margin = Math.round(Math.max(0, ranked[0].score - ranked[1].score) * 1e12) / 1e12;
  const exactTie = margin <= OWEN_EXACT_TIE_EPSILON;
  const nearTie = margin <= OWEN_NEAR_TIE_MARGIN + OWEN_EXACT_TIE_EPSILON;
  return makeEvidence({
    provider: "owen-xs",
    model: OWEN_MODEL_ID,
    modelVersion: OWEN_REVISION,
    type: "classification",
    status: "unknown", // evidence only: policy mapping is NOT approved
    error: "policy-not-approved",
    classes: OWEN_LABELS.map((label, index) => ({ label, score: p[index] })),
    regions: [],
    inputDims: [224, 224],
    provenance: {
      adapter: "tools/v025_adapters.mjs",
      modelSha256: OWEN_MODEL_SHA256,
      classOrder: [...OWEN_LABELS],
      topLabel: scored.top_label,
      topProbability: scored.top_probability,
      scoreMargin: margin,
      nearTie,
      exactTie,
      note: "Class probabilities preserved. No calibrated threshold or product verdict is approved for Owen XS.",
    },
  });
}

// ------------------------------------------------------ C. NotSoSafety Nano
export const NANO_LABELS = Object.freeze([
  "sexual/explicit",
  "violence/gore",
  "sexual/suggestive",
  "medium/photo",
]);
export const NANO_MODEL_ID = "notsosafety-vision-nano";
export const NANO_MODEL_VERSION = "v0.9-preview";
// Publisher thresholds at 1% FPR. Reference only, NOT approved, NOT applied.
export const NANO_PUBLISHER_THRESHOLDS = Object.freeze({
  "sexual/explicit": 0.9493,
  "violence/gore": 0.7323,
  "sexual/suggestive": 0.9407,
  "medium/photo": 0.3350,
});

function nanoErrorEvidence(code) {
  return makeEvidence({
    provider: NANO_MODEL_ID,
    model: NANO_MODEL_ID,
    modelVersion: NANO_MODEL_VERSION,
    type: "multilabel",
    status: "error",
    error: code || "invalid-output",
    provenance: { adapter: "tools/v025_adapters.mjs", labels: [...NANO_LABELS] },
  });
}

// [batch, 4] calibrated sigmoid probabilities -> multilabel evidence.
// Every label score is preserved with its own identity. The vector is NOT
// collapsed into one verdict: no multi-label policy is approved, so status
// is "unknown" and shared policy refuses it rather than calling it SAFE.
export function nanoOutputToEvidence(probabilities) {
  if (!Array.isArray(probabilities) && !(probabilities instanceof Float32Array)) {
    return nanoErrorEvidence("invalid-output");
  }
  if (probabilities.length !== NANO_LABELS.length) return nanoErrorEvidence("wrong-shape");
  const values = [];
  for (let i = 0; i < NANO_LABELS.length; i += 1) {
    const value = probabilities[i];
    if (typeof value !== "number" || !Number.isFinite(value)) return nanoErrorEvidence("non-finite");
    if (value < 0 || value > 1) return nanoErrorEvidence("out-of-range");
    values.push(value);
  }
  return makeEvidence({
    provider: NANO_MODEL_ID,
    model: NANO_MODEL_ID,
    modelVersion: NANO_MODEL_VERSION,
    type: "multilabel",
    status: "unknown", // no approved multi-label product policy
    error: "policy-not-approved",
    classes: NANO_LABELS.map((label, index) => ({ label, score: values[index] })),
    regions: [],
    inputDims: [256, 256],
    provenance: {
      adapter: "tools/v025_adapters.mjs",
      labels: [...NANO_LABELS],
      publisherThresholdsState: "NOT_APPROVED_NOT_APPLIED",
      publisherThresholdReference: { ...NANO_PUBLISHER_THRESHOLDS },
      note: "Each label keeps its identity. Publisher thresholds are reference only and were not applied.",
    },
  });
}

// ------------------------------------------------ D. Hypothetical future model
// Invented provider "synthetic-grid-v1". Output shape:
//   { cells: [topLeft, topRight, bottomLeft, bottomRight] }
// Four numbers in 0..1. The adapter's own mapping takes the maximum cell as
// the model risk score and passes it as explicitScore to shared policy.
// It is deliberately not registered in extension/ai_config.js.
export const SYNTHETIC_PROVIDER = "synthetic-grid-v1";

export function syntheticGridToEvidence(output, sensitivity = "medium") {
  const base = {
    provider: SYNTHETIC_PROVIDER,
    model: "synthetic-grid",
    modelVersion: "demo-1",
    type: "classification",
    inputDims: [64, 64],
    provenance: { adapter: "tools/v025_adapters.mjs", outputShape: "cells[4]" },
  };
  const cells = output && Array.isArray(output.cells) ? output.cells : null;
  if (!cells || cells.length !== 4) {
    return makeEvidence({ ...base, status: "error", error: "wrong-shape" });
  }
  let risk = 0;
  for (const cell of cells) {
    if (typeof cell !== "number" || !Number.isFinite(cell) || cell < 0 || cell > 1) {
      return makeEvidence({ ...base, status: "error", error: "invalid-score" });
    }
    if (cell > risk) risk = cell;
  }
  const decision = verdictFromScores(risk, 0, sensitivity);
  if (decision.error) return makeEvidence({ ...base, status: "error", error: decision.error });
  return makeEvidence({
    ...base,
    status: "ok",
    category: decision.verdict,
    score: decision.score,
    explicitScore: risk,
    suggestiveScore: 0,
    classes: [{ label: "synthetic-risk", score: risk }],
    regions: [],
  });
}

// Build the flat page result that background.js expects from evidence.
export function syntheticGridToResult(output, sensitivity = "medium") {
  const evidence = syntheticGridToEvidence(output, sensitivity);
  if (evidence.status !== "ok") {
    return { error: "synthetic-failed", evidence };
  }
  const decision = verdictFromScores(evidence.explicitScore, evidence.suggestiveScore, sensitivity);
  return {
    verdict: decision.verdict,
    score: decision.score,
    explicit_score: evidence.explicitScore,
    suggestive_score: evidence.suggestiveScore,
    sensitivity,
    provider: evidence.provider,
    model: evidence.model,
    modelVersion: evidence.modelVersion,
    evidence,
  };
}
