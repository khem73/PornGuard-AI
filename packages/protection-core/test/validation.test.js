import test from "node:test";
import assert from "node:assert/strict";
import {
  SCAN_RESULT_STATES, createDefaultPreferences, createUnavailableResult,
  normalizeHostRule, validatePreferences, validateScanRequest, validateScanResult,
} from "../src/index.js";

const baseResult = {
  requestId: "r1",
  source: "web-upload",
  localOnly: true,
  imageUploaded: false,
};
const completed = { ...baseResult, status: "uncertain", providerId: "fixture-provider", modelVersion: "fixture-1", score: 0.42 };

test("accepts a bounded local image request", () => {
  assert.equal(validateScanRequest({ requestId: "r1", source: "web-upload", mimeType: "image/png", bytes: new Uint8Array([1, 2]) }).valid, true);
});

test("rejects remote URL input and missing bytes", () => {
  assert.equal(validateScanRequest({ requestId: "r2", source: "web-upload", mimeType: "image/png", url: "https://example.invalid/image.png" }).valid, false);
});

test("rejects unsupported MIME types and images larger than 20 MiB", () => {
  const base = { requestId: "r3", source: "web-upload", bytes: new Uint8Array([1]) };
  assert.equal(validateScanRequest({ ...base, mimeType: "image/svg+xml" }).valid, false);
  assert.equal(validateScanRequest({ ...base, mimeType: "image/png", bytes: new Uint8Array(20 * 1024 * 1024 + 1) }).reason, "image-size-out-of-range");
});

test("publishes exactly the five canonical scanner states", () => {
  assert.deepEqual(SCAN_RESULT_STATES, ["safe", "flagged", "uncertain", "unavailable", "error"]);
});

test("accepts safe, flagged and uncertain only with model identity", () => {
  for (const status of ["safe", "flagged", "uncertain"]) {
    assert.equal(validateScanResult({ ...baseResult, status, providerId: "fixture-provider", modelVersion: "fixture-1" }).valid, true);
  }
  assert.equal(validateScanResult({ ...baseResult, status: "safe", providerId: "fixture-provider" }).reason, "model-version-required");
});

test("accepts unavailable and error without manufacturing a verdict", () => {
  for (const status of ["unavailable", "error"]) {
    const result = { ...baseResult, status, reasonCode: "MODEL_NOT_CONFIGURED" };
    assert.equal(validateScanResult(result).valid, true);
    assert.equal("verdict" in result, false);
  }
});

test("rejects failed inference disguised as safe and legacy nested verdicts", () => {
  assert.equal(validateScanResult({ ...baseResult, status: "error", reasonCode: "RUNTIME_FAILED", verdict: "safe" }).reason, "legacy-verdict-field");
  assert.equal(validateScanResult({ ...baseResult, status: "unavailable", reasonCode: "MODEL_MISSING", verdict: "safe" }).valid, false);
});

test("requires explicit local-only privacy properties", () => {
  assert.equal(validateScanResult({ ...completed, localOnly: false }).reason, "local-only-required");
  assert.equal(validateScanResult({ ...completed, imageUploaded: true }).reason, "image-upload-must-be-false");
});

test("rejects unsupported sources, malformed reason codes and out-of-range scores", () => {
  assert.equal(validateScanResult({ ...completed, source: "remote-api" }).reason, "unsupported-source");
  assert.equal(validateScanResult({ ...baseResult, status: "error", reasonCode: "runtime failed" }).reason, "invalid-reason-code");
  assert.equal(validateScanResult({ ...completed, score: 1.01 }).reason, "score-out-of-range");
});

test("normalizes website hosts and rejects credentials, paths, localhost and malformed hosts", () => {
  assert.equal(normalizeHostRule("HTTPS://Example.COM/"), "example.com");
  assert.equal(normalizeHostRule("example.com"), "example.com");
  assert.equal(normalizeHostRule("https://user:pass@example.com"), null);
  assert.equal(normalizeHostRule("example.com/path"), null);
  assert.equal(normalizeHostRule("bad..example"), null);
  assert.equal(normalizeHostRule("localhost"), null);
});

test("default preferences are local-only", () => {
  const preferences = createDefaultPreferences();
  assert.equal(preferences.localOnly, true);
  assert.deepEqual(validatePreferences(preferences), { valid: true, reason: null });
  assert.equal(validatePreferences({ ...preferences, localOnly: false }).reason, "local-only-required");
});

test("creates only a validated unavailable result", () => {
  assert.deepEqual(
    createUnavailableResult({ requestId: "r-unavailable", source: "android-picker", reasonCode: "MODEL_NOT_CONFIGURED" }),
    { requestId: "r-unavailable", source: "android-picker", status: "unavailable", reasonCode: "MODEL_NOT_CONFIGURED", localOnly: true, imageUploaded: false },
  );
  assert.throws(() => createUnavailableResult({ requestId: "r", source: "web-upload", reasonCode: "bad reason with spaces" }), TypeError);
});
