// Experimental candidate adapter (NOT production). Not registered in provider factory.
import { normalizeMultilabel, normalizeUnknown } from "./classification_contract_v2.js";

export const CANDIDATE_ADAPTER_VERSION = "experimental-candidate-adapter-v1";

// NotSoSafety Nano: verified contract (multilabel, 4 labels).
export const NOTSOSAFETY_LABELS = ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"];

export function validateNotSoSafetyManifest(manifest) {
  if (!manifest || manifest.candidateId !== "notsosafety-nano") return { ok: false, reason: "wrong-candidate" };
  if (manifest.pinnedRevision !== "6abd93485426533ea38318e8459ed80584123588") return { ok: false, reason: "revision-mismatch" };
  const art = manifest.artifact || {};
  if (art.sha256 !== "f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba") return { ok: false, reason: "artifact-hash-mismatch" };
  const inp = manifest.input || {};
  if (inp.name !== "pixels" || inp.type !== "float32") return { ok: false, reason: "input-contract-mismatch" };
  if (!Array.isArray(inp.shape) || inp.shape.join("x") !== "1x3x256x256") return { ok: false, reason: "input-shape-mismatch" };
  const outs = manifest.outputs || [];
  if (outs.length !== 1 || outs[0].name !== "probs" || outs[0].semantics !== "sigmoid-multilabel") return { ok: false, reason: "output-contract-mismatch" };
  return { ok: true };
}

export function normalizeNotSoSafetyOutput(raw, options = {}) {
  const v = validateNotSoSafetyManifest(options.manifest);
  if (!v.ok) {
    return normalizeUnknown({ ...options, type: "multilabel", error: `blocked:${v.reason}` });
  }
  // Preserve raw independent scores; never invent. Class order from manifest or default.
  const labels = (options.manifest && options.manifest.outputs && options.manifest.outputs[0].classOrder) || NOTSOSAFETY_LABELS;
  const rawWithLabels = Object.assign({}, raw, { labels: raw && Array.isArray(raw.labels) ? raw.labels : labels });
  return normalizeMultilabel(rawWithLabels, {
    provider: options.provider || "experimental-notsosafety",
    model: options.model || "notsosafety-nano",
    modelVersion: options.modelVersion || "v5.1",
    inputDims: options.inputDims || [256, 256],
    expectedLabels: labels,
    approvedMapping: options.approvedMapping || null,
  });
}

// Celarvel: metadata not verified -> blocked adapter.
export function normalizeCelarvelOutput(raw, options = {}) {
  return normalizeUnknown({
    provider: options.provider || "experimental-celarvel",
    model: options.model || "celarvel-nsfw-filter",
    modelVersion: options.modelVersion || "unknown",
    type: "classification",
    error: "metadata-not-verified",
  });
}

export function isCelarvelSupported() {
  return false;
}