import assert from "node:assert/strict";
import { createProvider } from "../extension/model_first_party.js";

const provider = createProvider({ ort: {}, chrome: {}, fetch: async () => ({ ok: false }) });
assert.equal(provider.id, "pornguard-first-party-cnn");
assert.equal(provider.model, "pornguard-first-party-cnn");
assert.equal(provider.evidenceSchema, "pornguard-evidence/1");
assert.equal(provider.isReady(), false);
await assert.rejects(provider.load(), /first-party-artifact-not-evaluated-or-pinned/);
assert.equal(provider.isReady(), false);
await provider.dispose();
await assert.rejects(provider.load(), /provider-disposed/);
console.log("first-party provider contract: PASS");
