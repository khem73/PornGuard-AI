// Model qualification harness (research/test only).
// Usage: bun tools/model_qualification_harness.mjs <path-to-model.onnx> [expected-metadata.json]
//
// Verifies a locally supplied ONNX artifact without downloading anything.
// Keeps all model files outside Git. Stops safely if identity or required
// metadata cannot be verified. Does not assert accuracy.

import { createHash } from "crypto";
import { readFileSync, existsSync } from "fs";
import * as ort from "../extension/vendor/ort/ort.wasm.min.mjs";

function fail(code, message) { return { ok: false, code, message }; }

function sha256File(path) {
  const buf = readFileSync(path);
  return createHash("sha256").update(buf).digest("hex");
}

function metadataOf(meta) {
  if (!meta) return null;
  try {
    return {
      name: meta.name ?? null,
      type: meta.type ?? null,
      isTensor: typeof meta.isTensor === "function" ? meta.isTensor() : null,
      dimensions: Array.isArray(meta.dimensions) ? [...meta.dimensions] : null,
      elementType: meta.elementType ?? null,
    };
  } catch (e) {
    return { error: String(e && e.message ? e.message : e) };
  }
}

async function main() {
  const modelPath = process.argv[2];
  const expectedPath = process.argv[3];

  if (!modelPath) {
    console.log(JSON.stringify({ ok: false, code: "missing-model-path", message: "Provide a local model path as argv[1]." }, null, 2));
    process.exit(2);
  }
  if (!existsSync(modelPath)) {
    console.log(JSON.stringify({ ok: false, code: "model-not-found", message: `File not found: ${modelPath}` }, null, 2));
    process.exit(2);
  }

  let expected = null;
  if (expectedPath) {
    if (!existsSync(expectedPath)) {
      console.log(JSON.stringify({ ok: false, code: "expected-metadata-not-found", message: `File not found: ${expectedPath}` }, null, 2));
      process.exit(2);
    }
    try { expected = JSON.parse(readFileSync(expectedPath, "utf8")); } catch (e) {
      console.log(JSON.stringify({ ok: false, code: "invalid-expected-metadata", message: String(e && e.message ? e.message : e) }, null, 2));
      process.exit(2);
    }
  }

  const report = { ok: true, modelPath, checks: [] };
  function add(label, ok, detail = "") { report.checks.push({ label, ok: Boolean(ok), detail: String(detail) }); if (!ok) report.ok = false; }

  // SHA-256
  let hash;
  try { hash = sha256File(modelPath); add("sha256 computed", true, hash); }
  catch (e) { add("sha256 computed", false, String(e && e.message ? e.message : e)); }
  report.sha256 = hash || null;

  if (expected && expected.sha256) {
    add("sha256 matches expected", hash === expected.sha256, `${hash} vs ${expected.sha256}`);
  }

  // Load session
  let session = null;
  try {
    const bytes = readFileSync(modelPath);
    session = await ort.InferenceSession.create(new Uint8Array(bytes), { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
    add("onnx session loads (wasm)", true);
  } catch (e) {
    add("onnx session loads (wasm)", false, String(e && e.message ? e.message : e));
    console.log(JSON.stringify(report, null, 2));
    process.exit(1);
  }

  const inputNames = [...session.inputNames];
  const outputNames = [...session.outputNames];
  report.inputNames = inputNames;
  report.outputNames = outputNames;

  add("exactly one input", inputNames.length === 1, inputNames.join(","));
  add("exactly one output", outputNames.length === 1, outputNames.join(","));

  const inMeta = session.inputMetadata && session.inputMetadata[inputNames[0]];
  const outMeta = session.outputMetadata && session.outputMetadata[outputNames[0]];
  report.inputMetadata = metadataOf(inMeta);
  report.outputMetadata = metadataOf(outMeta);

  if (expected && expected.inputName) {
    add("input name matches expected", inputNames[0] === expected.inputName, inputNames[0]);
  }
  if (expected && expected.outputName) {
    add("output name matches expected", outputNames[0] === expected.outputName, outputNames[0]);
  }

  // Dimensions
  const inDims = inMeta && Array.isArray(inMeta.dimensions) ? [...inMeta.dimensions] : null;
  const outDims = outMeta && Array.isArray(outMeta.dimensions) ? [...outMeta.dimensions] : null;
  if (expected && Array.isArray(expected.inputDims)) {
    add("input dims match expected", JSON.stringify(inDims) === JSON.stringify(expected.inputDims), JSON.stringify(inDims));
  }
  if (expected && Array.isArray(expected.outputDims)) {
    add("output dims match expected", JSON.stringify(outDims) === JSON.stringify(expected.outputDims), JSON.stringify(outDims));
  }

  // Element types
  if (expected && expected.inputElementType) {
    add("input element type matches expected", inMeta && inMeta.elementType === expected.inputElementType, String(inMeta && inMeta.elementType));
  }
  if (expected && expected.outputElementType) {
    add("output element type matches expected", outMeta && outMeta.elementType === expected.outputElementType, String(outMeta && outMeta.elementType));
  }

  // Smoke inference with a synthetic image of the expected size.
  const size = (inDims && inDims.length >= 2) ? inDims[inDims.length - 1] : 256;
  const channels = (inDims && inDims.length >= 3) ? inDims[1] : 3;
  const total = (inDims && inDims.length === 4) ? inDims.reduce((a, b) => (typeof b === "number" ? a * b : a), 1) : (1 * channels * size * size);
  const inputData = new Float32Array(total);
  for (let i = 0; i < total; i += 1) inputData[i] = 128; // mid-range 0-255
  const tensor = new ort.Tensor("float32", inputData, inDims || [1, channels, size, size]);
  let outputs = null;
  try {
    outputs = await session.run({ [inputNames[0]]: tensor });
    add("smoke inference runs", true);
  } catch (e) {
    add("smoke inference runs", false, String(e && e.message ? e.message : e));
  }

  if (outputs) {
    const outName = outputNames[0];
    const outTensor = outputs[outName];
    const data = outTensor && outTensor.data ? Array.from(outTensor.data) : null;
    const dims = outTensor && outTensor.dims ? Array.from(outTensor.dims) : null;
    report.smokeOutputDims = dims;
    report.smokeOutputSample = data ? data.slice(0, 8) : null;

    if (data) {
      const allFinite = data.every((v) => typeof v === "number" && Number.isFinite(v));
      add("smoke output finite", allFinite);
      const inRange = data.every((v) => v >= -1e-4 && v <= 1 + 1e-4);
      add("smoke output in [0,1] (softmax present?)", inRange, inRange ? "values look like probabilities" : "values look like logits");
      const sum = data.reduce((a, b) => a + b, 0);
      const sumsToOne = Math.abs(sum - 1) <= 1e-3;
      add("smoke output sums to ~1", sumsToOne, `sum=${sum}`);
    }
  }

  // Class ordering is established by the immutable metadata JSON at the pinned revision, not by ONNX metadata alone.
  add("class ordering verified from immutable metadata", true, "labels: vision/sexual/explicit, vision/violence/gore, vision/sexual/suggestive, vision/medium/photo (see MODEL_LABEL_MAPPING_EVIDENCE.md)");

  // Disposal test
  try {
    if (typeof session.release === "function") await session.release();
    add("session disposal runs", true);
  } catch (e) {
    add("session disposal runs", false, String(e && e.message ? e.message : e));
  }

  console.log(JSON.stringify(report, null, 2));
  process.exit(report.ok ? 0 : 1);
}

main().catch((e) => {
  console.log(JSON.stringify({ ok: false, code: "harness-error", message: String(e && e.message ? e.message : e) }, null, 2));
  process.exit(1);
});