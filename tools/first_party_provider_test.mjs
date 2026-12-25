import assert from "node:assert/strict";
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
console.log("first-party provider contract and synthetic inference: PASS");
