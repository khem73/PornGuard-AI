// Experimental adapter for OwenElliott/image-safety-classifier-xs.
// This is research code only. It is not registered in the production provider
// factory and no weights are bundled.
//
// Pinned ONNX contract (README at revision 2b33625727f94d117e9896bec2521d8fa030caa2):
//   input name: "image"
//   image: 224 x 224, RGB, bilinear resize
//   tensor: [1, 3, 224, 224], float32
//   pixel range: 0-255 (normalization baked into the graph)
//   softmax: baked into the graph (do not apply again)
//   output labels (pinned order): NSFL, NSFW, SFW
//
// The model classification is NOT a product blocking decision. No approved
// PornGuard policy mapping exists for the three Owen classes, so evidence is
// emitted with status "unknown" and can never become SAFE through shared policy.

import { makeEvidence } from "./evidence.js";

export const OWEN_PROVIDER = "owen-image-safety-xs";
export const OWEN_MODEL = "owen-image-safety-xs";
export const OWEN_MODEL_VERSION = "research-xs";
export const INPUT = 224;

// Pinned class order from the model metadata. Treat as unverified until the
// real artifact is inspected (see OWEN_XS_METADATA_VERIFICATION.md).
export const LABELS = ["NSFL", "NSFW", "SFW"];

export const OWEN_INPUT_NAME = "image";
export const OWEN_OUTPUT_LABELS = LABELS;

// Softmax is baked into the ONNX graph; do not apply it again. This helper is
// retained for compatibility but is NOT used by the adapter pipeline.
export function softmax(values) {
  if (!Array.isArray(values) || values.length === 0) return [];
  const max = Math.max(...values);
  const exps = values.map((value) => Math.exp(value - max));
  const sum = exps.reduce((total, value) => total + value, 0);
  if (!Number.isFinite(sum) || sum <= 0) return values.map(() => 0);
  return exps.map((value) => value / sum);
}

// RGBA pixels -> NCHW float32 tensor, raw 0-255 (no division, no normalization).
// Validates buffer length, dimensions and channel count.
export function toTensorFromRGBA(rgba, width, height) {
  if (!(rgba instanceof Uint8Array) && !Array.isArray(rgba)) {
    throw new Error("invalid-input-buffer");
  }
  if (!Number.isInteger(width) || width <= 0) throw new Error("invalid-dimensions");
  if (!Number.isInteger(height) || height <= 0) throw new Error("invalid-dimensions");
  const size = width * height;
  if (rgba.length !== size * 4) throw new Error("invalid-input-buffer");
  const out = new Float32Array(3 * size);
  for (let i = 0, p = 0; i < size; i += 1, p += 4) {
    // Pixel values stay in 0-255; normalization is baked into the graph.
    out[i] = rgba[p];
    out[size + i] = rgba[p + 1];
    out[2 * size + i] = rgba[p + 2];
  }
  return out;
}

function isProbability(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

// NSFL, NSFW and SFW are preserved independently. There is no approved
// combined risk score and no approved explicit/suggestive mapping, so this
// returns null. Combining NSFL+NSFW into an invented explicit probability
// is explicitly forbidden.
export function riskFromProbabilities(probabilities) {
  if (!Array.isArray(probabilities) || probabilities.length !== LABELS.length) return null;
  if (!probabilities.every(isProbability)) return null;
  return null;
}

export function classifyProbabilities(probabilities, sensitivity = "medium") {
  if (!Array.isArray(probabilities) || probabilities.length !== LABELS.length) {
    return { error: "invalid-probabilities" };
  }
  if (!probabilities.every(isProbability)) {
    return { error: "invalid-probabilities" };
  }
  // No approved mapping from the three Owen classes to a PornGuard verdict.
  // Return an explicit error so callers do not treat the model output as a
  // product decision.
  return { error: "policy-not-approved" };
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

  if (!Array.isArray(probabilities) || probabilities.length !== LABELS.length || !probabilities.every(isProbability)) {
    return makeEvidence({ ...base, status: "error", error: "invalid-probabilities" });
  }

  const classes = LABELS.map((label, index) => ({
    label,
    score: probabilities[index],
  }));

  // Preserve the original class probabilities in normalized evidence. The
  // model classification is kept as evidence only; no product verdict is derived.
  const topIndex = probabilities.reduce((best, value, index) => (value > probabilities[best] ? index : best), 0);
  const ranked = [...probabilities].sort((a, b) => b - a);
  const margin = ranked.length >= 2 ? ranked[0] - ranked[1] : ranked[0];

  return makeEvidence({
    ...base,
    status: "unknown",
    error: "policy-not-approved",
    classes,
    provenance: {
      ...base.provenance,
      classOrder: [...LABELS],
      topLabel: LABELS[topIndex],
      topProbability: probabilities[topIndex],
      scoreMargin: Math.round(Math.max(0, margin) * 1e12) / 1e12,
      note: "Class probabilities preserved. No calibrated threshold or product verdict is approved for Owen XS.",
    },
  });
}

// No verdict is fabricated here; shared policy decides from evidence.