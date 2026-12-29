import {
  BLOCK_STYLES, DEFAULT_PREFERENCES, MAX_IMAGE_BYTES, SCAN_RESULT_STATES, SCAN_SOURCES,
  SCAN_VERDICTS, SENSITIVITY_LEVELS, SUPPORTED_IMAGE_TYPES,
} from "./constants.js";

const TOKEN_PATTERN = /^[a-z0-9][a-z0-9._:-]{0,79}$/i;
const isRecord = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
const isText = (value, max = 160) => typeof value === "string" && value.trim().length > 0 && value.length <= max;

/** Accept only bounded image bytes supplied by a platform adapter; never a remote URL. */
export function validateScanRequest(request) {
  if (!isRecord(request)) return { valid: false, reason: "request-not-object" };
  if (!isText(request.requestId, 128)) return { valid: false, reason: "invalid-request-id" };
  if (!SCAN_SOURCES.includes(request.source)) return { valid: false, reason: "unsupported-source" };
  if (!SUPPORTED_IMAGE_TYPES.includes(request.mimeType)) return { valid: false, reason: "unsupported-image-type" };
  if (!(request.bytes instanceof Uint8Array)) return { valid: false, reason: "image-bytes-required" };
  if (request.bytes.byteLength < 1 || request.bytes.byteLength > MAX_IMAGE_BYTES) {
    return { valid: false, reason: "image-size-out-of-range" };
  }
  return { valid: true, reason: null };
}

/**
 * Canonical cross-platform result:
 * safe/flagged/uncertain are completed outcomes; unavailable/error are not verdicts.
 * All platforms explicitly attest that image bytes stayed local.
 */
export function validateScanResult(result) {
  if (!isRecord(result)) return { valid: false, reason: "result-not-object" };
  if (Object.hasOwn(result, "verdict")) return { valid: false, reason: "legacy-verdict-field" };
  if (!isText(result.requestId, 128)) return { valid: false, reason: "invalid-request-id" };
  if (!SCAN_RESULT_STATES.includes(result.status)) return { valid: false, reason: "invalid-status" };
  if (!SCAN_SOURCES.includes(result.source)) return { valid: false, reason: "unsupported-source" };
  if (result.localOnly !== true) return { valid: false, reason: "local-only-required" };
  if (result.imageUploaded !== false) return { valid: false, reason: "image-upload-must-be-false" };

  const hasVerdict = SCAN_VERDICTS.includes(result.status);
  if (hasVerdict) {
    if (!isText(result.providerId, 100)) return { valid: false, reason: "provider-id-required" };
    if (!isText(result.modelVersion, 100)) return { valid: false, reason: "model-version-required" };
    if (Object.hasOwn(result, "reasonCode")) return { valid: false, reason: "completed-result-has-error-reason" };
  } else {
    if (!isText(result.reasonCode, 80) || !TOKEN_PATTERN.test(result.reasonCode)) {
      return { valid: false, reason: "invalid-reason-code" };
    }
    if (Object.hasOwn(result, "providerId") && !isText(result.providerId, 100)) {
      return { valid: false, reason: "invalid-provider-id" };
    }
    if (Object.hasOwn(result, "modelVersion") && !isText(result.modelVersion, 100)) {
      return { valid: false, reason: "invalid-model-version" };
    }
  }

  if (result.score !== undefined && (typeof result.score !== "number" || !Number.isFinite(result.score) || result.score < 0 || result.score > 1)) {
    return { valid: false, reason: "score-out-of-range" };
  }
  return { valid: true, reason: null };
}

/** Build a valid non-verdict result. Context must identify the originating request and platform. */
export function createUnavailableResult({ requestId, source, reasonCode }) {
  const result = { requestId, source, status: "unavailable", reasonCode, localOnly: true, imageUploaded: false };
  const check = validateScanResult(result);
  if (!check.valid) throw new TypeError("Invalid unavailable result: " + check.reason);
  return result;
}

/** Canonicalize an HTTP(S) root or bare host; discard no path because paths are rejected. */
export function normalizeHostRule(input) {
  if (!isText(input, 2048) || /\s/.test(input.trim())) return null;
  const value = input.trim();
  let parsed;
  try {
    parsed = new URL(/^[a-z][a-z0-9+.-]*:\/\//i.test(value) ? value : "https://" + value);
  } catch { return null; }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return null;
  if (parsed.username || parsed.password || parsed.pathname !== "/" || parsed.search || parsed.hash) return null;
  const hostname = parsed.hostname.toLowerCase().replace(/\.$/, "");
  if (!hostname || hostname === "localhost" || hostname.length > 253 || hostname.includes("..")) return null;
  const labels = hostname.split(".");
  if (labels.length < 2) return null;
  const valid = labels.every((label) => label.length >= 1 && label.length <= 63 && /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/.test(label));
  return valid ? hostname : null;
}

export function validatePreferences(value) {
  if (!isRecord(value)) return { valid: false, reason: "preferences-not-object" };
  if (typeof value.protectionEnabled !== "boolean") return { valid: false, reason: "invalid-protection-enabled" };
  if (!SENSITIVITY_LEVELS.includes(value.sensitivity)) return { valid: false, reason: "invalid-sensitivity" };
  if (!BLOCK_STYLES.includes(value.blockStyle)) return { valid: false, reason: "invalid-block-style" };
  if (typeof value.clickToReveal !== "boolean") return { valid: false, reason: "invalid-click-to-reveal" };
  if (value.localOnly !== true) return { valid: false, reason: "local-only-required" };
  return { valid: true, reason: null };
}

export function createDefaultPreferences() {
  return { ...DEFAULT_PREFERENCES };
}
