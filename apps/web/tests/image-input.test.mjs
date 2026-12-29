import test from "node:test";
import assert from "node:assert/strict";
import { MAX_IMAGE_BYTES, validateImageInput } from "../src/lib/image-input.ts";

test("accepts harmless supported image fixtures", () => {
  for (const type of ["image/jpeg", "image/png", "image/webp"]) {
    assert.deepEqual(validateImageInput({ type, size: 128 }), { valid: true });
  }
});

test("rejects unsupported types", () => {
  assert.deepEqual(validateImageInput({ type: "image/svg+xml", size: 128 }), {
    valid: false,
    reason: "unsupported_type",
  });
});

test("rejects empty and oversized files", () => {
  assert.deepEqual(validateImageInput({ type: "image/png", size: 0 }), {
    valid: false,
    reason: "empty_file",
  });
  assert.deepEqual(validateImageInput({ type: "image/png", size: MAX_IMAGE_BYTES + 1 }), {
    valid: false,
    reason: "too_large",
  });
});

test("accepts the exact configured size limit", () => {
  assert.deepEqual(validateImageInput({ type: "image/jpeg", size: MAX_IMAGE_BYTES }), { valid: true });
});
