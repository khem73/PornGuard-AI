import test from "node:test";
import assert from "node:assert/strict";
import { createDefaultPreferences, createUnavailableResult, normalizeHostRule, validatePreferences, validateScanRequest, validateScanResult } from "../src/index.js";

const completed = { status: "completed", verdict: "uncertain", providerId: "fixture-provider", modelVersion: "fixture-1", score: 0.42 };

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

test("accepts completed results only when verdict and model identity exist", () => {
  assert.deepEqual(validateScanResult(completed), { valid: true, reason: null });
});

test("rejects safe verdicts on unavailable or failed scans", () => {
  assert.equal(validateScanResult({ status: "error", reasonCode: "runtime-failed", verdict: "safe" }).valid, false);
  assert.equal(validateScanResult({ status: "unavailable", reasonCode: "model-missing" }).valid, true);
});

test("rejects out-of-range scores and missing model version", () => {
  assert.equal(validateScanResult({ ...completed, score: 1.01 }).reason, "score-out-of-range");
  assert.equal(validateScanResult({ status: "completed", verdict: "safe", providerId: "p" }).reason, "model-version-required");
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
  assert.deepEqual(createUnavailableResult("model-not-configured"), { status: "unavailable", reasonCode: "model-not-configured" });
  assert.throws(() => createUnavailableResult("bad reason with spaces"), TypeError);
});
