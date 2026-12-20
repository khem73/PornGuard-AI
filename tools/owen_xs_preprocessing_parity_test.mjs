// Owen XS preprocessing parity test (deterministic, synthetic fixtures only).
import { toTensorFromRGBA, INPUT } from "../extension/engine_owen_xs.js";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

// Reference implementation following the pinned ONNX instructions:
// RGB, NCHW, float32, raw 0-255, no normalization, no softmax.
function referenceTensor(rgba, width, height) {
  const size = width * height;
  const out = new Float32Array(3 * size);
  for (let i = 0, p = 0; i < size; i += 1, p += 4) {
    out[i] = rgba[p];       // R
    out[size + i] = rgba[p + 1]; // G
    out[2 * size + i] = rgba[p + 2]; // B
  }
  return out;
}

// Pixel-level comparison with tolerance.
function close(a, b, tol = 1e-6) {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i += 1) if (Math.abs(a[i] - b[i]) > tol) return false;
  return true;
}

// 1. 224x224 dimensions.
check("input size 224", INPUT === 224);

// 2. RGB channel ordering + NCHW layout + raw 0-255.
const rgba = new Uint8Array([10, 20, 30, 255, 40, 50, 60, 128]);
const got = toTensorFromRGBA(rgba, 1, 2);
const ref = referenceTensor(rgba, 1, 2);
check("length matches", got.length === 6, got.length);
check("NCHW layout R plane", got[0] === 10 && got[1] === 40);
check("NCHW layout G plane", got[2] === 20 && got[3] === 50);
check("NCHW layout B plane", got[4] === 30 && got[5] === 60);
check("raw 0-255 range (no division)", got[0] === 10 && got[0] > 1);
check("parity with reference", close(got, ref));

// 3. float32 output.
check("float32 output", got instanceof Float32Array);

// 4. byte-length validation.
let threw = false;
try { toTensorFromRGBA(new Uint8Array([1, 2, 3]), 1, 1); } catch (e) { threw = true; }
check("invalid byte length throws", threw);

// 5. invalid dimensions.
let threw2 = false, threw3 = false, threw4 = false;
try { toTensorFromRGBA(new Uint8Array([0,0,0,0]), 0, 1); } catch (e) { threw2 = true; }
try { toTensorFromRGBA(new Uint8Array([0,0,0,0]), 1, 0); } catch (e) { threw3 = true; }
try { toTensorFromRGBA(new Uint8Array([0,0,0,0]), 1.5, 1); } catch (e) { threw4 = true; }
check("invalid width throws", threw2);
check("invalid height throws", threw3);
check("non-integer dimension throws", threw4);

// 6. transparent input handling: alpha ignored, RGB preserved.
const trans = new Uint8Array([200, 100, 50, 0]);
const t = toTensorFromRGBA(trans, 1, 1);
check("transparent RGB preserved", t[0] === 200 && t[1] === 100 && t[2] === 50);

// 7. consistency: canvas output vs reference for 2x2 fixture.
const rgba2 = new Uint8Array([
  1,2,3,255, 4,5,6,255,
  7,8,9,255, 10,11,12,255,
]);
const got2 = toTensorFromRGBA(rgba2, 2, 2);
const ref2 = referenceTensor(rgba2, 2, 2);
check("2x2 parity", close(got2, ref2));
check("2x2 R plane values", got2[0] === 1 && got2[1] === 4 && got2[2] === 7 && got2[3] === 10);

// 8. tolerance check (exact match).
check("exact pixel tolerance", close(got, ref, 0));

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Owen XS preprocessing parity: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);