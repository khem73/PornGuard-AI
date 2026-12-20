// Model capability contract for PornGuard AI.
//
// Every model declares its identity, preprocessing, outputs, calibration,
// runtime, hardware, limitations and licence state. Two models are never
// assumed to produce equivalent probabilities.

export const MODEL_CAPABILITY_SCHEMA = "pornguard-model-capability/1";

export const CLASSIFICATION_TYPES = Object.freeze(["binary", "multiclass", "multilabel", "detection"]);
export const CALIBRATION_STATUSES = Object.freeze(["uncalibrated", "author-reported", "validated"]);
export const DISTRIBUTION_STATES = Object.freeze(["private-dev", "conditional", "blocked", "approved"]);

function isPlainRecord(v) {
  return Boolean(v) && typeof v === "object" && !Array.isArray(v);
}

function isNonEmptyString(v) {
  return typeof v === "string" && v.length > 0;
}

function isPositiveInt(v) {
  return Number.isInteger(v) && v > 0;
}

// Validate a capability declaration. Returns { ok, errors }.
export function validateModelCapability(cap) {
  const errors = [];
  if (!isPlainRecord(cap)) return { ok: false, errors: ["invalid-capability"] };
  if (cap.schema !== MODEL_CAPABILITY_SCHEMA) errors.push("invalid-schema");
  if (!isNonEmptyString(cap.modelId)) errors.push("missing-model-id");
  if (!isNonEmptyString(cap.revision)) errors.push("missing-revision");
  if (!isNonEmptyString(cap.architecture)) errors.push("missing-architecture");

  const input = cap.input;
  if (!isPlainRecord(input)) errors.push("missing-input");
  else {
    if (!Array.isArray(input.shape) || input.shape.length === 0) errors.push("invalid-input-shape");
    if (!isNonEmptyString(input.preprocessing)) errors.push("missing-preprocessing");
  }

  if (!Array.isArray(cap.outputLabels) || cap.outputLabels.length === 0) errors.push("missing-output-labels");
  if (!CLASSIFICATION_TYPES.includes(cap.classificationType)) errors.push("invalid-classification-type");
  if (!isPlainRecord(cap.capabilities)) errors.push("missing-capabilities");
  else {
    if (typeof cap.capabilities.image !== "boolean") errors.push("invalid-image-capability");
    if (typeof cap.capabilities.video !== "boolean") errors.push("invalid-video-capability");
    for (const key of ["detection", "sceneContext", "contextUnderstanding", "temporal"]) {
      if (Object.hasOwn(cap.capabilities, key) && typeof cap.capabilities[key] !== "boolean") {
        errors.push(`invalid-${key}-capability`);
      }
    }
  }
  if (cap.rawOutputLabels !== undefined && (!Array.isArray(cap.rawOutputLabels) || cap.rawOutputLabels.length === 0)) {
    errors.push("invalid-raw-output-labels");
  }
  if (!isPlainRecord(cap.scoreSemantics)) errors.push("missing-score-semantics");
  if (!CALIBRATION_STATUSES.includes(cap.calibrationStatus)) errors.push("invalid-calibration-status");
  if (!isPlainRecord(cap.runtime)) errors.push("missing-runtime");
  if (!isPositiveInt(cap.modelSizeBytes)) errors.push("invalid-model-size");
  if (!Array.isArray(cap.hardwareBackends) || cap.hardwareBackends.length === 0) errors.push("missing-hardware-backends");
  if (!Array.isArray(cap.knownLimitations)) errors.push("missing-known-limitations");
  if (!isPlainRecord(cap.licence)) errors.push("missing-licence");
  else if (!DISTRIBUTION_STATES.includes(cap.licence.distributionState)) errors.push("invalid-distribution-state");

  return { ok: errors.length === 0, errors };
}

// Never map a missing label to zero. Returns null when the label is absent.
export function scoreForLabel(capability, scores, label) {
  if (!isPlainRecord(scores)) return null;
  if (!Array.isArray(capability?.outputLabels) || !capability.outputLabels.includes(label)) return null;
  const value = scores[label];
  if (typeof value !== "number" || !Number.isFinite(value) || value < 0 || value > 1) return null;
  return value;
}

// Build a capability declaration with defaults for required fields.
// Candidate capability declarations (metadata only; no weights).
export const MODEL_CANDIDATES = Object.freeze({
  "notsosafety-nano": makeModelCapability({
    modelId: "notsosafety-nano",
    revision: "2b91a4a71e722fd2029d9a6d06f63022a8750fe5",
    architecture: "convnext-femto-256",
    input: { shape: [1, 3, 256, 256], preprocessing: "letterbox-256-bicubic-pad128-normalize" },
    outputLabels: ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"],
    rawOutputLabels: ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"],
    normalizedPolicyCategories: ["explicit", "suggestive", "safe", "uncertain"],
    classificationType: "multilabel",
    capabilities: { image: true, video: false, detection: false, sceneContext: false, contextUnderstanding: false, temporal: false },
    scoreSemantics: { type: "sigmoid-multilabel", calibrated: true },
    calibrationStatus: "author-reported",
    runtime: { backend: "onnx-web", onnxOpset: 18 },
    modelSizeBytes: 19870256,
    artifactSha256: "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675",
    hardwareBackends: ["wasm"],
    knownLimitations: ["no-region-output", "private-dev-only", "no-scene-context", "no-child-safety"],
    licence: { name: "Apache-2.0", commercialUse: "allowed", redistribution: "conditional", distributionState: "conditional" },
  }),
  "siglip2-imageshield-90m": makeModelCapability({
    modelId: "siglip2-imageshield-90m",
    revision: "unknown",
    architecture: "siglip2-90m",
    input: { shape: [1, 3, 224, 224], preprocessing: "unknown" },
    outputLabels: ["nsfw"],
    classificationType: "binary",
    capabilities: { image: true, video: false, detection: false, sceneContext: false, contextUnderstanding: false, temporal: false },
    scoreSemantics: { type: "probability", calibrated: false },
    calibrationStatus: "author-reported",
    runtime: { backend: "onnx-web", onnxOpset: null },
    modelSizeBytes: null,
    hardwareBackends: ["wasm"],
    knownLimitations: ["weights-not-downloaded", "licence-unverified", "size-unknown"],
    licence: { name: "unknown", commercialUse: "unknown", redistribution: "unknown", distributionState: "blocked" },
  }),
  "owen-image-safety-xs": makeModelCapability({
    modelId: "owen-image-safety-xs",
    revision: "research-xs",
    architecture: "owen-xs",
    input: { shape: [1, 3, 224, 224], preprocessing: "unknown" },
    outputLabels: ["safe", "nsfw"],
    classificationType: "binary",
    capabilities: { image: true, video: false, detection: false, sceneContext: false, contextUnderstanding: false, temporal: false },
    scoreSemantics: { type: "probability", calibrated: false },
    calibrationStatus: "uncalibrated",
    runtime: { backend: "onnx-web", onnxOpset: null },
    modelSizeBytes: null,
    hardwareBackends: ["wasm"],
    knownLimitations: ["dataset-provenance-unresolved", "size-unknown"],
    licence: { name: "unknown", commercialUse: "unknown", redistribution: "unknown", distributionState: "blocked" },
  }),
  "nudenet-320n": makeModelCapability({
    modelId: "nudenet-320n",
    revision: "v0.14.1",
    upstreamArtifactRevision: "v0.14.1",
    extensionAdapterVersion: "pornguard-nudenet-adapter/1",
    architecture: "nudenet-320n",
    input: { shape: [1, 3, 320, 320], preprocessing: "resize-320-pad-black" },
    outputLabels: [
      "FEMALE_GENITALIA_COVERED",
      "FACE_FEMALE",
      "BUTTOCKS_EXPOSED",
      "FEMALE_BREAST_EXPOSED",
      "FEMALE_GENITALIA_EXPOSED",
      "MALE_BREAST_EXPOSED",
      "ANUS_EXPOSED",
      "FEET_EXPOSED",
      "BELLY_COVERED",
      "FEET_COVERED",
      "ARMPITS_COVERED",
      "ARMPITS_EXPOSED",
      "FACE_MALE",
      "BELLY_EXPOSED",
      "MALE_GENITALIA_EXPOSED",
      "ANUS_COVERED",
      "FEMALE_BREAST_COVERED",
      "BUTTOCKS_COVERED",
    ],
    rawOutputLabels: [
      "FEMALE_GENITALIA_COVERED",
      "FACE_FEMALE",
      "BUTTOCKS_EXPOSED",
      "FEMALE_BREAST_EXPOSED",
      "FEMALE_GENITALIA_EXPOSED",
      "MALE_BREAST_EXPOSED",
      "ANUS_EXPOSED",
      "FEET_EXPOSED",
      "BELLY_COVERED",
      "FEET_COVERED",
      "ARMPITS_COVERED",
      "ARMPITS_EXPOSED",
      "FACE_MALE",
      "BELLY_EXPOSED",
      "MALE_GENITALIA_EXPOSED",
      "ANUS_COVERED",
      "FEMALE_BREAST_COVERED",
      "BUTTOCKS_COVERED",
    ],
    normalizedPolicyCategories: ["explicit", "suggestive", "safe", "uncertain"],
    adapterUsedLabels: [
      "FEMALE_GENITALIA_EXPOSED",
      "MALE_GENITALIA_EXPOSED",
      "ANUS_EXPOSED",
      "FEMALE_BREAST_EXPOSED",
      "BUTTOCKS_EXPOSED",
      "FEMALE_GENITALIA_COVERED",
      "FEMALE_BREAST_COVERED",
      "BUTTOCKS_COVERED",
      "BELLY_EXPOSED",
    ],
    classificationType: "detection",
    capabilities: { image: true, video: false, detection: true, sceneContext: false, contextUnderstanding: false, temporal: false },
    scoreSemantics: { type: "detection-confidence", calibrated: false },
    calibrationStatus: "uncalibrated",
    runtime: { backend: "onnx-web", onnxOpset: null },
    modelSizeBytes: 12150158,
    artifactSizeBytes: 12150158,
    artifactSha256: "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f",
    hardwareBackends: ["wasm"],
    knownLimitations: ["agpl-licence", "blocked-public", "no-scene-context", "image-only"],
    licence: { name: "AGPL-3.0", commercialUse: "restricted", redistribution: "conditional", distributionState: "blocked" },
  }),
});

export function makeModelCapability(partial = {}) {
  const src = isPlainRecord(partial) ? partial : {};
  const rawLabels = Array.isArray(src.rawOutputLabels)
    ? src.rawOutputLabels.slice()
    : (Array.isArray(src.outputLabels) ? src.outputLabels.slice() : []);
  return {
    schema: MODEL_CAPABILITY_SCHEMA,
    modelId: src.modelId || "unknown",
    revision: src.revision || "unknown",
    upstreamArtifactRevision: src.upstreamArtifactRevision || src.revision || "unknown",
    extensionAdapterVersion: src.extensionAdapterVersion || "unknown",
    architecture: src.architecture || "unknown",
    input: src.input || { shape: [1, 3, 224, 224], preprocessing: "unknown" },
    outputLabels: Array.isArray(src.outputLabels) ? src.outputLabels.slice() : rawLabels.slice(),
    rawOutputLabels: rawLabels,
    normalizedPolicyCategories: Array.isArray(src.normalizedPolicyCategories) ? src.normalizedPolicyCategories.slice() : ["explicit", "suggestive", "safe", "uncertain"],
    adapterUsedLabels: Array.isArray(src.adapterUsedLabels) ? src.adapterUsedLabels.slice() : [],
    classificationType: src.classificationType || "multiclass",
    capabilities: src.capabilities || { image: true, video: false, detection: false, sceneContext: false, contextUnderstanding: false, temporal: false },
    scoreSemantics: src.scoreSemantics || { type: "probability", calibrated: false },
    calibrationStatus: src.calibrationStatus || "uncalibrated",
    runtime: src.runtime || { backend: "wasm", onnxOpset: null },
    modelSizeBytes: src.modelSizeBytes || 1,
    artifactSizeBytes: src.artifactSizeBytes || src.modelSizeBytes || 1,
    artifactSha256: src.artifactSha256 || null,
    hardwareBackends: Array.isArray(src.hardwareBackends) ? src.hardwareBackends.slice() : ["wasm"],
    knownLimitations: Array.isArray(src.knownLimitations) ? src.knownLimitations.slice() : [],
    licence: src.licence || { name: "unknown", distributionState: "blocked" },
  };
}
