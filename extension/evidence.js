// Normalized evidence schema (model-neutral).
// Adapters convert model-specific output into this shape before shared policy.
// No imports and no browser API, so the same file runs in the extension and in
// the Bun/Python test tools.

export const EVIDENCE_SCHEMA = "pornguard-evidence/1";
export const EVIDENCE_SCHEMA_VERSION = 1;
export const EVIDENCE_STATUSES = new Set(["ok", "unknown", "unsupported", "error"]);
export const EVIDENCE_TYPES = new Set(["detection", "classification", "multilabel"]);
export const EVIDENCE_CATEGORIES = new Set(["explicit", "suggestive", "safe"]);

export const MAX_EVIDENCE_REGIONS = 256;
export const MAX_EVIDENCE_CLASSES = 256;
export const MAX_EVIDENCE_JSON_CHARS = 65536;

const PROVIDER_ID = /^[a-z0-9][a-z0-9._-]{0,63}$/;

export function isProbability(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

function isPlainObject(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function validOptionalString(value, max = 128) {
  return (
    value === null ||
    value === undefined ||
    (typeof value === "string" && value.length > 0 && value.length <= max)
  );
}

function validDims(dims) {
  if (dims === null || dims === undefined) return true;
  if (!Array.isArray(dims) || dims.length !== 2) return false;
  for (const side of dims) {
    if (!Number.isInteger(side) || side <= 0 || side > 16384) return false;
  }
  return true;
}

function validBox(box, dims) {
  if (!Array.isArray(box) || box.length !== 4) return false;
  for (const value of box) {
    if (typeof value !== "number" || !Number.isFinite(value) || value < 0) return false;
  }
  if (dims) {
    // One pixel of slack for Math.trunc rounding at the image edge.
    if (box[0] + box[2] > dims[0] + 1 || box[1] + box[3] > dims[1] + 1) return false;
  }
  return true;
}

function validRegions(regions, dims) {
  if (regions === null || regions === undefined) return true;
  if (!Array.isArray(regions)) return false;
  if (regions.length > MAX_EVIDENCE_REGIONS) return false;
  for (const region of regions) {
    if (!isPlainObject(region)) return false;
    if (typeof region.label !== "string" || region.label.length === 0 || region.label.length > 128) {
      return false;
    }
    if (!isProbability(region.score)) return false;
    if (!validBox(region.box, dims)) return false;
  }
  return true;
}

function validClasses(classes) {
  if (classes === null || classes === undefined) return true;
  if (!Array.isArray(classes)) return false;
  if (classes.length > MAX_EVIDENCE_CLASSES) return false;
  for (const item of classes) {
    if (!isPlainObject(item)) return false;
    if (typeof item.label !== "string" || item.label.length === 0 || item.label.length > 128) {
      return false;
    }
    if (!isProbability(item.score)) return false;
  }
  return true;
}

function tooLarge(evidence) {
  try {
    return JSON.stringify(evidence).length > MAX_EVIDENCE_JSON_CHARS;
  } catch (err) {
    // Circular or otherwise un-serializable evidence is invalid.
    return true;
  }
}

// Returns null for valid evidence, or a short error code string.
// options.knownProviders: array of provider ids allowed by the caller.
// options.expectedModel / options.allowedVersions: optional model checks.
export function validateEvidence(e, options = {}) {
  if (!isPlainObject(e)) return "invalid-evidence";
  if (e.schema !== EVIDENCE_SCHEMA) return "unsupported-schema";
  if (typeof e.provider !== "string" || !PROVIDER_ID.test(e.provider)) return "unknown-provider";
  if (Array.isArray(options.knownProviders) && !options.knownProviders.includes(e.provider)) {
    return "unknown-provider";
  }
  if (!validOptionalString(e.model)) return "invalid-model";
  if (!validOptionalString(e.modelVersion)) return "invalid-model-version";
  if (options.expectedModel !== undefined && e.model !== options.expectedModel) {
    return "model-mismatch";
  }
  if (Array.isArray(options.allowedVersions) && !options.allowedVersions.includes(e.modelVersion)) {
    return "unsupported-model-version";
  }
  if (typeof e.status !== "string" || !EVIDENCE_STATUSES.has(e.status)) return "invalid-status";

  if (e.status === "ok") {
    if (typeof e.category !== "string" || !EVIDENCE_CATEGORIES.has(e.category)) return "unknown-category";
    if (typeof e.type !== "string" || !EVIDENCE_TYPES.has(e.type)) return "invalid-type";
    if (!isProbability(e.explicitScore)) return "invalid-score";
    if (!isProbability(e.suggestiveScore)) return "invalid-score";
    if (e.score !== null && e.score !== undefined && !isProbability(e.score)) return "invalid-score";
  } else {
    // Unknown, unsupported and error evidence must not carry a verdict.
    if (e.category !== null && e.category !== undefined) return "verdict-without-ok-status";
  }

  if (e.status === "error") {
    if (typeof e.error !== "string" || e.error.length === 0 || e.error.length > 256) {
      return "missing-error";
    }
  } else if (e.error !== null && e.error !== undefined) {
    if (typeof e.error !== "string" || e.error.length > 256) return "invalid-error";
  }

  const dims = e.inputDims === undefined ? null : e.inputDims;
  if (!validDims(dims)) return "invalid-dims";
  if (!validRegions(e.regions, dims)) return "invalid-region";
  if (!validClasses(e.classes)) return "invalid-classes";
  if (e.provenance !== null && e.provenance !== undefined && !isPlainObject(e.provenance)) {
    return "invalid-provenance";
  }
  if (tooLarge(e)) return "evidence-too-large";
  return null;
}

export function makeEvidence(partial = {}) {
  const source = isPlainObject(partial) ? partial : {};
  const status = source.status || "ok";
  const category = source.category === undefined ? null : source.category;
  const score = typeof source.score === "number" ? source.score : source.score === undefined ? null : source.score;

  let explicitScore = source.explicitScore;
  let suggestiveScore = source.suggestiveScore;
  if (
    status === "ok" &&
    typeof category === "string" &&
    EVIDENCE_CATEGORIES.has(category) &&
    explicitScore === undefined &&
    suggestiveScore === undefined &&
    typeof source.score === "number"
  ) {
    // Short form used by simple tests: category + score.
    explicitScore = category === "explicit" ? source.score : 0;
    suggestiveScore = category === "suggestive" ? source.score : 0;
  }

  return {
    schema: EVIDENCE_SCHEMA,
    provider: source.provider,
    model: source.model === undefined ? null : source.model,
    modelVersion: source.modelVersion !== undefined ? source.modelVersion : source.version === undefined ? null : source.version,
    status,
    type: source.type === undefined ? null : source.type,
    category,
    explicitScore: explicitScore === undefined ? null : explicitScore,
    suggestiveScore: suggestiveScore === undefined ? null : suggestiveScore,
    score,
    classes: source.classes === undefined ? [] : source.classes,
    regions: source.regions === undefined ? [] : source.regions,
    inputDims: source.inputDims === undefined ? null : source.inputDims,
    provenance: source.provenance === undefined ? {} : source.provenance,
    error: source.error === undefined ? null : source.error,
  };
}
