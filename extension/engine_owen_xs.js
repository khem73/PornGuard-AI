// Experimental adapter for OwenElliott/image-safety-classifier-xs.
// This is research code only. It is not registered in the production provider
// factory and no weights are bundled. The label order and preprocessing must be
// verified against the real model metadata before any runtime use.

import { verdictFromScores } from "./policy.js";
import { makeEvidence } from "./evidence.js";

export const OWEN_PROVIDER = "owen-image-safety-xs";
export const OWEN_MODEL = "owen-image-safety-xs";
export const OWEN_MODEL_VERSION = "research-xs";
export const INPUT = 224;

// Class order must be verified from the model metadata before runtime use.
export const LABELS = ["nsfl", "nsfw", "sfw"];

export function softmax(values) {
  if (!Array.isArray(values) || values.length === 0) return [];
  const max = Math.max(...values);
  const exps = values.map((value) => Math.exp(value - max));
  const sum = exps.reduce((total, value) => total + value, 0);
  if (!Number.isFinite(sum) || sum <= 0) return values.map(() => 0);
  return exps.map((value) => value / sum);
}

export function toTensorFromRGBA(rgba, width, height) {
  const size = width * height;
  const out = new Float32Array(3 * size);
  for (let i = 0, p = 0; i < size; i += 1, p += 4) {
    out[i] = rgba[p] / 255;
    out[size + i] = rgba[p + 1] / 255;
    out[2 * size + i] = rgba[p + 2] / 255;
  }
  return out;
}

function isProbability(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

export function riskFromProbabilities(probabilities) {
  if (!Array.isArray(probabilities) || probabilities.length !== LABELS.length) return null;
  if (!probabilities.every(isProbability)) return null;
  return probabilities[0] + probabilities[1];
}

export function classifyProbabilities(probabilities, sensitivity = "medium") {
  const risk = riskFromProbabilities(probabilities);
  if (risk === null) return { error: "invalid-probabilities" };

  const decision = verdictFromScores(risk, 0, sensitivity);
  if (decision.error) return decision;

  const reasons = LABELS.map((label, index) => `${label}=${probabilities[index].toFixed(4)}`);
  return {
    verdict: decision.verdict,
    score: decision.score,
    explicit_score: decision.score,
    suggestive_score: 0,
    sensitivity,
    risk: Math.round(risk * 10000) / 10000,
    reasons,
  };
}

export function evidenceFromProbabilities(probabilities, options = {}) {
  const sensitivity = options.sensitivity || "medium";
  const base = {
    provider: OWEN_PROVIDER,
    model: OWEN_MODEL,
    modelVersion: OWEN_MODEL_VERSION,
    type: "classification",
    inputDims: [INPUT, INPUT],
    provenance: { adapter: "extension/engine_owen_xs.js", scoring: "owen-classifier/1" },
  };

  const verdict = classifyProbabilities(probabilities, sensitivity);
  if (verdict.error) {
    return makeEvidence({ ...base, status: "error", error: verdict.error });
  }

  const classes = LABELS.map((label, index) => ({
    label,
    score: probabilities[index],
  }));

  const category = verdict.verdict === "explicit" ? "explicit" : "safe";
  return makeEvidence({
    ...base,
    status: "ok",
    category,
    score: verdict.score,
    explicitScore: verdict.explicit_score,
    suggestiveScore: verdict.suggestive_score,
    classes,
  });
}