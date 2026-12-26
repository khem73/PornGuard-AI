import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { createProvider } from "../extension/model_first_party.js";
import { createProvider as createRuntimeProvider, isAllowlistedProvider, allowlistedProviderMetadata } from "../extension/provider_factory.js";

assert.equal(isAllowlistedProvider("pornguard-first-party-cnn"), true);
assert.deepEqual(allowlistedProviderMetadata("pornguard-first-party-cnn").capabilities, {
  input: "image-bytes", output: "classification", regions: false, wholeImage: true,
});
const factoryProvider = await createRuntimeProvider({
  config: { provider: "pornguard-first-party-cnn", model: "pornguard-first-party-cnn" },
});
assert.equal(factoryProvider.id, "pornguard-first-party-cnn");
assert.equal(factoryProvider.modelVersion, "research-0.1");
assert.equal(factoryProvider.isReady(), false);
await assert.rejects(factoryProvider.load(), /first-party-artifact-not-evaluated-or-pinned/);
await factoryProvider.dispose();

const unavailable = createProvider({ ort: {}, chrome: {}, fetch: async () => ({ ok: false }) });
assert.equal(unavailable.id, "pornguard-first-party-cnn");
assert.equal(unavailable.model, "pornguard-first-party-cnn");
assert.equal(unavailable.evidenceSchema, "pornguard-evidence/1");
assert.equal(unavailable.isReady(), false);
await assert.rejects(unavailable.load(), /first-party-artifact-not-evaluated-or-pinned/);
assert.equal(unavailable.isReady(), false);
await unavailable.dispose();
await assert.rejects(unavailable.load(), /provider-disposed/);

class FakeTensor {
  constructor(type, data, dims) { this.type = type; this.data = data; this.dims = dims; }
  dispose() {}
}
class FakeCanvas {
  constructor(width, height) {
    this.width = width; this.height = height;
    this.context = {
      drawImage() {},
      getImageData: () => ({ data: new Uint8ClampedArray(width * height * 4) }),
    };
  }
  getContext() { return this.context; }
}
const fakeSession = {
  inputNames: ["pixels"], outputNames: ["probabilities"],
  run: async () => ({ probabilities: { dims: [1, 2], data: new Float32Array([0.8, 0.2]) } }),
  release: async () => {},
};
const provider = createProvider({
  ort: { Tensor: FakeTensor },
  session: fakeSession,
  OffscreenCanvas: FakeCanvas,
  createImageBitmap: async () => ({ width: 32, height: 24, close() {} }),
});
const result = await provider.classify({ bytes: new Uint8Array([1, 2, 3]), mime: "image/png" });
assert.deepEqual(result.labels, ["allowed", "blocked"]);
assert.equal(result.scores.length, 2);
assert.ok(Math.abs(result.scores[0] - 0.8) < 1e-6);
assert.ok(Math.abs(result.scores[1] - 0.2) < 1e-6);
assert.equal(result.evidence.status, "unknown");
assert.equal(result.evidence.category, null);
assert.equal(result.evidence.error, "policy-not-approved");
assert.equal(result.evidence.classes.length, 2);
await provider.dispose();
await assert.rejects(provider.classify({ bytes: new Uint8Array([1]) }), /provider-disposed/);

// Invalid model outputs must never be converted into evidence or a verdict.
async function rejectsInvalidOutput(output) {
  const guarded = createProvider({
    ort: { Tensor: FakeTensor },
    session: {
      inputNames: ["pixels"], outputNames: ["probabilities"],
      run: async () => ({ probabilities: output }),
      release: async () => {},
    },
    OffscreenCanvas: FakeCanvas,
    createImageBitmap: async () => ({ width: 32, height: 24, close() {} }),
  });
  await assert.rejects(
    guarded.classify({ bytes: new Uint8Array([1]), mime: "image/png" }),
    /first-party-model-output-(shape-mismatch|invalid)/,
  );
  await guarded.dispose();
}
await rejectsInvalidOutput({ dims: [1, 3], data: new Float32Array([0.2, 0.3, 0.5]) });
await rejectsInvalidOutput({ dims: [1, 2], data: new Float32Array([0.8, Number.NaN]) });
await rejectsInvalidOutput({ dims: [1, 2], data: new Float32Array([0.8, 0.3]) });

// Oversized decoded images are rejected and their bitmap is always closed.
let oversizedBitmapClosed = false;
const oversized = createProvider({
  ort: { Tensor: FakeTensor },
  session: fakeSession,
  OffscreenCanvas: FakeCanvas,
  createImageBitmap: async () => ({
    width: 4097, height: 4096,
    close() { oversizedBitmapClosed = true; },
  }),
});
await assert.rejects(
  oversized.classify({ bytes: new Uint8Array([1]), mime: "image/png" }),
  /invalid-or-oversized-image/,
);
assert.equal(oversizedBitmapClosed, true);
await oversized.dispose();

async function rejectsInvalidBitmapDimensions(width, height) {
  const guarded = createProvider({
    ort: { Tensor: FakeTensor },
    session: fakeSession,
    OffscreenCanvas: FakeCanvas,
    createImageBitmap: async () => ({ width, height, close() {} }),
  });
  await assert.rejects(
    guarded.classify({ bytes: new Uint8Array([1]), mime: "image/png" }),
    /invalid-or-oversized-image/,
  );
  await guarded.dispose();
}
await rejectsInvalidBitmapDimensions(0, 24);
await rejectsInvalidBitmapDimensions(Number.NaN, 24);
await rejectsInvalidBitmapDimensions(32.5, 24);
await rejectsInvalidBitmapDimensions(Number.POSITIVE_INFINITY, 24);

// Disposal while ONNX session creation is pending must release the late session
// and reject load(), rather than resurrecting a disposed provider.
const modelBytes = new Uint8Array([4, 5, 6, 7]);
const modelHash = createHash("sha256").update(modelBytes).digest("hex");
let signalCreateStarted;
const createStarted = new Promise(resolve => { signalCreateStarted = resolve; });
let finishCreate;
const pendingCreate = new Promise(resolve => { finishCreate = resolve; });
let lateSessionReleased = false;
const racing = createProvider({
  artifactStatus: "evaluated",
  expectedSha256: modelHash,
  expectedSize: modelBytes.byteLength,
  chrome: { runtime: { getURL: value => value } },
  fetch: async () => ({ ok: true, arrayBuffer: async () => modelBytes.buffer }),
  ort: {
    env: { wasm: {} },
    Tensor: FakeTensor,
    InferenceSession: { create: () => { signalCreateStarted(); return pendingCreate; } },
  },
});
const racingLoad = racing.load();
await createStarted;
await racing.dispose();
finishCreate({
  inputNames: ["pixels"],
  outputNames: ["probabilities"],
  release: async () => { lateSessionReleased = true; },
});
await assert.rejects(racingLoad, /provider-disposed/);
assert.equal(lateSessionReleased, true);
assert.equal(racing.isReady(), false);

// Disposal during image decoding closes the late bitmap and prevents inference.
let signalDecodeStarted;
const decodeStarted = new Promise(resolve => { signalDecodeStarted = resolve; });
let finishDecode;
const pendingDecode = new Promise(resolve => { finishDecode = resolve; });
let lateBitmapClosed = false;
const decoding = createProvider({
  session: fakeSession,
  OffscreenCanvas: FakeCanvas,
  createImageBitmap: () => { signalDecodeStarted(); return pendingDecode; },
});
const decodingClassify = decoding.classify({ bytes: new Uint8Array([1]), mime: "image/png" });
await decodeStarted;
await decoding.dispose();
finishDecode({ width: 32, height: 24, close() { lateBitmapClosed = true; } });
await assert.rejects(decodingClassify, /provider-disposed/);
assert.equal(lateBitmapClosed, true);

// Disposal during ONNX inference rejects the late output and still disposes its tensor.
let signalRunStarted;
const runStarted = new Promise(resolve => { signalRunStarted = resolve; });
let finishRun;
const pendingRun = new Promise(resolve => { finishRun = resolve; });
let inferenceTensorDisposed = false;
class TrackingTensor extends FakeTensor {
  dispose() { inferenceTensorDisposed = true; }
}
const inferencing = createProvider({
  session: {
    inputNames: ["pixels"], outputNames: ["probabilities"],
    run: () => { signalRunStarted(); return pendingRun; },
    release: async () => {},
  },
  OffscreenCanvas: FakeCanvas,
  createImageBitmap: async () => ({ width: 32, height: 24, close() {} }),
  ort: { Tensor: TrackingTensor },
});
const inferenceClassify = inferencing.classify({ bytes: new Uint8Array([1]), mime: "image/png" });
await runStarted;
await inferencing.dispose();
finishRun({ probabilities: { dims: [1, 2], data: new Float32Array([0.8, 0.2]) } });
await assert.rejects(inferenceClassify, /provider-disposed/);
assert.equal(inferenceTensorDisposed, true);

console.log("first-party provider contract, invalid-output rejection, image bounds and disposal-race guards: PASS");
