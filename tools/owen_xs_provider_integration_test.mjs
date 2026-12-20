// Owen XS provider integration test (mocked inference only).
// Runs against the experimental adapter and factory. No weights are loaded and
// no real ONNX inference is performed.

import { validateEvidence, makeEvidence, EVIDENCE_SCHEMA } from "../extension/evidence.js";
import { verdictFromScores, verdictFromEvidence, validateFreshResult } from "../extension/policy.js";
import {
  INPUT,
  LABELS,
  OWEN_PROVIDER,
  OWEN_MODEL,
  OWEN_MODEL_VERSION,
  classifyProbabilities,
  evidenceFromProbabilities,
  riskFromProbabilities,
  softmax,
  toTensorFromRGBA,
} from "../extension/engine_owen_xs.js";
import {
  listAllowlistedProviders as expList,
  isAllowlistedProvider as expIs,
  allowlistedProviderMetadata as expMeta,
  createProvider as expCreate,
} from "../extension/provider_factory_experimental.js";
import {
  OWEN_SYNTHETIC_META,
  createOwenSyntheticProvider,
} from "./v026_adapters.mjs";

const checks = [];
function check(label, ok, detail = "") {
  checks.push({ label, ok: Boolean(ok), detail: String(detail) });
}

check("experimental factory lists Owen", expList().includes(OWEN_PROVIDER));
check("experimental factory recognizes Owen", expIs(OWEN_PROVIDER) === true);
const meta = expMeta(OWEN_PROVIDER);
check("experimental metadata id", meta && meta.id === OWEN_PROVIDER);
check("experimental metadata model", meta && meta.model === OWEN_MODEL);
check("experimental metadata version", meta && meta.modelVersion === OWEN_MODEL_VERSION);
check("experimental metadata schema", meta && meta.evidenceSchema === EVIDENCE_SCHEMA);
check("experimental capabilities classification", meta && meta.capabilities.output === "classification");
check("experimental capabilities regions false", meta && meta.capabilities.regions === false);
check("experimental capabilities wholeImage true", meta && meta.capabilities.wholeImage === true);

const prod = await import("../extension/provider_factory.js");
check("production allowlist excludes Owen", prod.isAllowlistedProvider(OWEN_PROVIDER) === false);
check("production list excludes Owen", !prod.listAllowlistedProviders().includes(OWEN_PROVIDER));

const rgba = new Uint8Array([10, 20, 30, 255, 40, 50, 60, 255]);
const tensor = toTensorFromRGBA(rgba, 1, 2);
check("tensor length", tensor.length === 6, tensor.length);
check("tensor raw red channel 0", Math.abs(tensor[0] - 10) < 1e-6);
check("tensor raw red channel 1", Math.abs(tensor[1] - 40) < 1e-6);
check("softmax sums to one", Math.abs(softmax([1, 2, 3]).reduce((a, b) => a + b, 0) - 1) < 1e-9);

const mockedProbabilities = [0.05, 0.85, 0.10];
const risk = riskFromProbabilities(mockedProbabilities);
check("risk is not combined", risk === null, risk);
const verdict = classifyProbabilities(mockedProbabilities, "medium");
check("verdict policy-not-approved", verdict.error === "policy-not-approved", JSON.stringify(verdict));

const evidence = evidenceFromProbabilities(mockedProbabilities, { sensitivity: "medium" });
check("evidence provider", evidence.provider === OWEN_PROVIDER);
check("evidence model", evidence.model === OWEN_MODEL);
check("evidence version", evidence.modelVersion === OWEN_MODEL_VERSION);
check("evidence type", evidence.type === "classification");
check("evidence status unknown", evidence.status === "unknown");
check("evidence validates", validateEvidence(evidence, { knownProviders: [OWEN_PROVIDER] }) === null);
const policyResult = verdictFromEvidence(evidence, "medium");
check("policy result unknown-evidence", policyResult.error === "unknown-evidence", policyResult.error || policyResult.verdict);
check("policy never safe", policyResult.verdict !== "safe");

check("classes length", evidence.classes.length === 3);
check("class NSFL preserved", Math.abs(evidence.classes[0].score - 0.05) < 1e-9);
check("class NSFW preserved", Math.abs(evidence.classes[1].score - 0.85) < 1e-9);
check("class SFW preserved", Math.abs(evidence.classes[2].score - 0.10) < 1e-9);

const nsflHeavy = classifyProbabilities([0.9, 0.05, 0.05], "medium");
check("NSFL-heavy not converted to explicit", nsflHeavy.error === "policy-not-approved", nsflHeavy.error || nsflHeavy.verdict);

check("risk null on wrong length", riskFromProbabilities([0.5, 0.5]) === null);
check("risk null on NaN", riskFromProbabilities([NaN, 0.5, 0.5]) === null);
check("risk null on Infinity", riskFromProbabilities([Infinity, 0.5, 0.5]) === null);
check("risk null on out-of-range", riskFromProbabilities([1.2, 0.5, 0.5]) === null);
check("risk null on negative", riskFromProbabilities([-0.1, 0.5, 0.5]) === null);
check("classify invalid returns error", classifyProbabilities([0.2, 1.2, 0.1], "medium").error === "invalid-probabilities");

const badDims = makeEvidence({ provider: OWEN_PROVIDER, model: OWEN_MODEL, modelVersion: OWEN_MODEL_VERSION, status: "ok", type: "classification", category: "safe", score: 0, explicitScore: 0, suggestiveScore: 0, inputDims: [0, -1] });
check("bad dims rejected", validateEvidence(badDims, { knownProviders: [OWEN_PROVIDER] }) !== null);
const badProb = makeEvidence({ provider: OWEN_PROVIDER, model: OWEN_MODEL, modelVersion: OWEN_MODEL_VERSION, status: "ok", type: "classification", category: "explicit", score: 0.9, explicitScore: NaN, suggestiveScore: 0.1 });
check("NaN score rejected", validateEvidence(badProb, { knownProviders: [OWEN_PROVIDER] }) !== null);
const missingClass = evidenceFromProbabilities([0.2, 0.3], { sensitivity: "medium" });
check("missing class becomes error evidence", missingClass.status === "error", missingClass.status);

const unsupported = makeEvidence({ provider: OWEN_PROVIDER, model: OWEN_MODEL, modelVersion: OWEN_MODEL_VERSION, status: "unsupported", type: "classification", error: "unsupported-classification", classes: [{ label: "NSFL", score: 0.9 }] });
check("unsupported evidence validates", validateEvidence(unsupported, { knownProviders: [OWEN_PROVIDER] }) === null);
const policyUnsupported = verdictFromEvidence(unsupported, "medium");
check("unsupported never becomes safe", policyUnsupported.error !== undefined, policyUnsupported.error || policyUnsupported.verdict);

const errEv = makeEvidence({ provider: OWEN_PROVIDER, model: OWEN_MODEL, modelVersion: OWEN_MODEL_VERSION, status: "error", type: "classification", error: "invalid-probabilities" });
check("error evidence rejected by policy", verdictFromEvidence(errEv, "medium").error !== undefined);

const evidence2 = evidenceFromProbabilities(mockedProbabilities, { sensitivity: "medium" });
const freshBad = { verdict: "safe", explicit_score: 0.9, suggestive_score: 0.1, evidence: evidence2 };
check("inconsistent fresh result rejected", validateFreshResult(freshBad, "medium") !== null);

// model-free config
const pNone = await (async () => { let err = null; try { await expCreate({ config: { provider: "none" } }); } catch (e) { err = e.message; } return err; })();
check("model-free config rejected by experimental factory", pNone === "model-not-bundled", pNone);

const pBad = await (async () => { let err = null; try { await expCreate({ config: { provider: "owen-image-safety-xs", model: "wrong" } }); } catch (e) { err = e.message; } return err; })();
check("bad model config rejected", typeof pBad === "string" && pBad.length > 0, pBad);

check("synthetic meta id", OWEN_SYNTHETIC_META.id === "owen-xs");

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Owen XS provider integration: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);