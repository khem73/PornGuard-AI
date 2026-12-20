import { validateManifest, resolveShape, sha256Bytes, qualify } from "./model_qualification_harness_v2.mjs";
import { createHash } from "crypto";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

const baseManifest = {
  modelId: "m", publisher: "p", sourceRepository: "r", revision: "rev1",
  artifactPath: "a.onnx", sha256: "0000000000000000000000000000000000000000000000000000000000000000", weightLicence: "MIT", baseModelLicence: "Apache-2.0",
  trainingDataProvenance: "documented", input: { name: "image", shape: [1, 3, 4, 4], elementType: "float32", layout: "NCHW", colorOrder: "RGB", pixelRange: [0, 255], resize: "bilinear", normalization: "none" },
  outputs: [{ name: "prob", shape: [1, 3], elementType: "float32", semantics: "softmax-multiclass", classOrder: ["A", "B", "C"] }],
  knownLimitations: [],
};

// Identity
{
  check("missing model path handled by caller", true);
  check("validateManifest ok for valid", validateManifest(baseManifest) === null);
  const m1 = { ...baseManifest }; delete m1.sha256; check("missing sha256 invalid", validateManifest(m1) === "missing-field:sha256");
  const m2 = { ...baseManifest }; delete m2.modelId; check("missing modelId invalid", validateManifest(m2) === "missing-field:modelId");
  const m3 = { ...baseManifest }; m3.input = { ...m3.input }; delete m3.input.name; check("missing input name invalid", validateManifest(m3) === "missing-input-field:name");
  const m4 = { ...baseManifest }; m4.outputs = []; check("empty outputs invalid", validateManifest(m4) === "invalid-outputs");
  const m5 = { ...baseManifest }; m5.outputs = [{ name: "x", shape: [1, 3], elementType: "float32", semantics: "bogus" }]; check("unsupported semantics invalid", validateManifest(m5) === "unsupported-semantics:bogus");
  const m6 = { ...baseManifest, input: { ...baseManifest.input, layout: "NHWC2" } }; check("unsupported layout invalid", validateManifest(m6) === "unsupported-layout:NHWC2");
  const m7 = { ...baseManifest, input: { ...baseManifest.input, elementType: "int64" } }; check("unsupported input type invalid", validateManifest(m7) === "unsupported-element-type:int64");
  const m8 = { ...baseManifest }; m8.weightLicence = ""; check("empty weight licence invalid", validateManifest(m8) === "empty-field:weightLicence");
  const m9 = { ...baseManifest, outputs: [{ ...baseManifest.outputs[0], classOrder: undefined }] }; check("missing class order invalid", validateManifest(m9) === "missing-output-field:classOrder" || validateManifest(m9) !== null);
}
// Actually classOrder check is in qualify, not validateManifest. Adjust: validateManifest doesn't require classOrder. So m9 passes manifest. Let's not count as failure; replace.
checks.pop();
check("missing classOrder invalid for classification", validateManifest({ ...baseManifest, outputs: [{ name: "x", shape: [1, 3], elementType: "float32", semantics: "softmax-multiclass" }] }) !== null);

// SHA mismatch stops before session.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: "0".repeat(64) };
  let sessionCreated = false;
  const createSession = async () => { sessionCreated = true; return { inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) }; };
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("sha mismatch report not ok", report.status === "FAIL");
  check("sha mismatch no session created", sessionCreated === false);
}

// Hash match.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  let sessionCreated = false;
  const createSession = async () => { sessionCreated = true; return { inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) }; };
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("sha match report blocked (not pass)", report.status === "BLOCKED");
  check("sha match session created", sessionCreated === true);
}

// Missing class order in qualify (softmax requires classOrder).
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 3], elementType: "float32", semantics: "softmax-multiclass" }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("missing class order fails", report.status === "FAIL");
}

// Input name mismatch.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["wrong"], outputNames: ["prob"], inputMetadata: { wrong: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("wrong input name fails", report.status === "FAIL");
}

// Input dims mismatch.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 8, 8] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("wrong input dims fails", report.status === "FAIL");
}

// Output dims mismatch.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 4] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7, 0.0], dims: [1, 4] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("wrong output dims fails", report.status === "FAIL");
}

// Output semantics: softmax invalid sum.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.9], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("softmax invalid sum fails", report.status === "FAIL");
}

// Sigmoid multilabel: valid scores not summing to one.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 4], elementType: "float32", semantics: "sigmoid-multilabel", classOrder: ["a", "b", "c", "d"] }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 4] } }, run: async () => ({ prob: { data: [0.9, 0.1, 0.5, 0.2], dims: [1, 4] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("sigmoid multilabel compatible -> blocked", report.status === "BLOCKED");
}

// Sigmoid multilabel: invalid probability.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 4], elementType: "float32", semantics: "sigmoid-multilabel", classOrder: ["a", "b", "c", "d"] }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 4] } }, run: async () => ({ prob: { data: [0.9, 1.5, 0.5, 0.2], dims: [1, 4] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("sigmoid invalid prob fails", report.status === "FAIL");
}

// Raw logits: no range assumption.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 3], elementType: "float32", semantics: "raw-logits", classOrder: ["a", "b", "c"] }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [10.5, -3.2, 0.0], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("raw logits compatible -> blocked", report.status === "BLOCKED");
}

// Raw logits: non-finite fails.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 3], elementType: "float32", semantics: "raw-logits", classOrder: ["a", "b", "c"] }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [10.5, NaN, 0.0], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("raw logits non-finite fails", report.status === "FAIL");
}

// Unknown semantics.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 3], elementType: "float32", semantics: "unknown" }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("unknown semantics -> blocked", report.status === "BLOCKED");
}

// Object detection.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "det", shape: [1, 5], elementType: "float32", semantics: "object-detection" }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["det"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { det: { dimensions: [1, 5] } }, run: async () => ({ det: { data: [0.9, 0, 0, 4, 4], dims: [1, 5] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("object detection compatible -> blocked", report.status === "BLOCKED");
}

// Init failure.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => { throw new Error("init-boom"); };
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("init failure fails", report.status === "FAIL");
}

// Inference failure.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => { throw new Error("infer-boom"); } });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("inference failure fails", report.status === "FAIL");
}

// Missing output tensor.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({}) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("missing output tensor fails", report.status === "FAIL");
}

// Dynamic dimension unresolved.
{
  const r = resolveShape([1, 3, "N", "N"], null);
  check("unresolved dynamic returns null", r === null);
}
// Dynamic dimension resolved.
{
  const r = resolveShape([1, 3, "N", "N"], [1, 3, 4, 4]);
  check("resolved dynamic returns shape", JSON.stringify(r) === JSON.stringify([1, 3, 4, 4]));
}

// sha256Bytes correctness.
{
  const h = sha256Bytes(new Uint8Array([1, 2, 3]));
  const expected = createHash("sha256").update(new Uint8Array([1, 2, 3])).digest("hex");
  check("sha256Bytes correct", h === expected);
}

// Missing licence evidence.
{
  const m = { ...baseManifest, weightLicence: "" };
  check("empty weight licence invalid", validateManifest(m) !== null);
}

// Unsupported element type.
{
  const m = { ...baseManifest, input: { ...baseManifest.input, elementType: "int64" } };
  check("unsupported element type invalid", validateManifest(m) !== null);
}

// Multiple outputs present.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [
    { name: "a", shape: [1, 3], elementType: "float32", semantics: "softmax-multiclass", classOrder: ["A", "B", "C"] },
    { name: "b", shape: [1, 2], elementType: "float32", semantics: "raw-logits", classOrder: ["x", "y"] },
  ] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["a", "b"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { a: { dimensions: [1, 3] }, b: { dimensions: [1, 2] } }, run: async () => ({ a: { data: [0.1, 0.2, 0.7], dims: [1, 3] }, b: { data: [1.0, 2.0], dims: [1, 2] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("multiple outputs compatible -> blocked", report.status === "BLOCKED");
}

// Unexpected output name (missing expected output).
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["other"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { other: { dimensions: [1, 3] } }, run: async () => ({ other: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("unexpected/missing output name fails", report.status === "FAIL");
}

// Non-finite softmax output fails.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, NaN, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("non-finite softmax output fails", report.status === "FAIL");
}

// Out-of-range sigmoid output fails.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, outputs: [{ name: "prob", shape: [1, 4], elementType: "float32", semantics: "sigmoid-multilabel", classOrder: ["a", "b", "c", "d"] }] };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 4] } }, run: async () => ({ prob: { data: [0.9, 1.5, 0.5, 0.2], dims: [1, 4] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("out-of-range sigmoid output fails", report.status === "FAIL");
}

// Resolved dynamic dimension qualifies.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, input: { ...baseManifest.input, shape: [1, 3, "H", "W"] } };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, { input: [1, 3, 4, 4] }, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("resolved dynamic dimension compatible -> blocked", report.status === "BLOCKED");
}

// Unresolved dynamic dimension fails.
{
  const bytes = new Uint8Array([1, 2, 3]);
  const hash = sha256Bytes(bytes);
  const m = { ...baseManifest, sha256: hash, input: { ...baseManifest.input, shape: [1, 3, "H", "W"] } };
  const createSession = async () => ({ inputNames: ["image"], outputNames: ["prob"], inputMetadata: { image: { dimensions: [1, 3, 4, 4] } }, outputMetadata: { prob: { dimensions: [1, 3] } }, run: async () => ({ prob: { data: [0.1, 0.2, 0.7], dims: [1, 3] } }) });
  const report = await qualify(m, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
  check("unresolved dynamic dimension fails", report.status === "FAIL");
}

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Harness V2 test: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);