import { validateEvidence } from "../extension/evidence.js";
import {
  INPUT,
  LABELS,
  OWEN_MODEL,
  OWEN_MODEL_VERSION,
  OWEN_PROVIDER,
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
} from "../extension/provider_factory_experimental.js";

const checks = [];
function record(label, ok, detail = "") {
  checks.push({ label, ok: Boolean(ok), detail: String(detail) });
}

record("input size is 224", INPUT === 224, INPUT);
record("labels are three classes", LABELS.length === 3, LABELS.join(","));
record("labels pinned order NSFL/NSFW/SFW", JSON.stringify(LABELS) === JSON.stringify(["NSFL", "NSFW", "SFW"]), LABELS.join(","));

// No combined risk score is approved.
record("riskFromProbabilities does not combine classes", riskFromProbabilities([0.2, 0.3, 0.5]) === null, riskFromProbabilities([0.2, 0.3, 0.5]));
record("riskFromProbabilities rejects invalid probabilities", riskFromProbabilities([0.2, 1.2, 0.5]) === null, "bad");

// classifyProbabilities reports no approved policy mapping.
const verdict = classifyProbabilities([0.1, 0.1, 0.8], "medium");
record("classifier reports policy-not-approved", verdict && verdict.error === "policy-not-approved", JSON.stringify(verdict));

const evidence = evidenceFromProbabilities([0.8, 0.1, 0.1], { sensitivity: "medium" });
record("evidence provider", evidence.provider === OWEN_PROVIDER, evidence.provider);
record("evidence model", evidence.model === OWEN_MODEL, evidence.model);
record("evidence version", evidence.modelVersion === OWEN_MODEL_VERSION, evidence.modelVersion);
record("evidence type", evidence.type === "classification", evidence.type);
record("evidence status unknown", evidence.status === "unknown", evidence.status);
record("evidence error policy-not-approved", evidence.error === "policy-not-approved", evidence.error);
const invalid = validateEvidence(evidence, { knownProviders: [OWEN_PROVIDER] });
record("evidence validates", invalid === null, invalid || "ok");

// Classes preserve original probabilities independently.
record("classes length", evidence.classes.length === 3);
record("class NSFL preserved", Math.abs(evidence.classes[0].score - 0.8) < 1e-9);
record("class NSFW preserved", Math.abs(evidence.classes[1].score - 0.1) < 1e-9);
record("class SFW preserved", Math.abs(evidence.classes[2].score - 0.1) < 1e-9);

const badEvidence = evidenceFromProbabilities([0.2, 1.2, 0.1], { sensitivity: "medium" });
record("bad probabilities become error", badEvidence.status === "error", badEvidence.status);

// Raw 0-255 tensor, no division.
const tensor = toTensorFromRGBA(new Uint8Array([10, 20, 30, 255, 40, 50, 60, 255]), 1, 2);
record("tensor has 6 values", tensor.length === 6, tensor.length);
record("tensor first red channel raw", Math.abs(tensor[0] - 10) < 1e-6, tensor[0]);
record("tensor second red channel raw", Math.abs(tensor[1] - 40) < 1e-6, tensor[1]);
record("tensor blue channel raw", Math.abs(tensor[2 * 2 + 0] - 30) < 1e-6, tensor[2 * 2 + 0]);

// Buffer length validation.
let threw = false;
try { toTensorFromRGBA(new Uint8Array([1, 2, 3]), 1, 1); } catch (e) { threw = true; }
record("invalid buffer length throws", threw);
let threw2 = false;
try { toTensorFromRGBA(new Uint8Array([1, 2, 3, 4]), 0, 1); } catch (e) { threw2 = true; }
record("invalid dimensions throw", threw2);

const sm = softmax([1, 2, 3]);
record("softmax sums to one", Math.abs(sm.reduce((a, b) => a + b, 0) - 1) < 1e-9, sm.join(","));

record("experimental factory lists Owen", expList().includes(OWEN_PROVIDER), expList().join(","));
record("experimental factory recognizes Owen", expIs(OWEN_PROVIDER), "false");
const meta = expMeta(OWEN_PROVIDER);
record("experimental metadata model", meta && meta.model === OWEN_MODEL, meta && meta.model);

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Owen XS adapter: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);