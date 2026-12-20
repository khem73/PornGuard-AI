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
record("risk sums unsafe probabilities", riskFromProbabilities([0.2, 0.3, 0.5]) === 0.5, riskFromProbabilities([0.2, 0.3, 0.5]));
record("invalid probabilities return null", riskFromProbabilities([0.2, 1.2, 0.5]) === null, "bad");

const probs = [0.1, 0.1, 0.8];
const verdict = classifyProbabilities(probs, "medium");
record("classifier returns safe verdict", verdict.verdict === "safe", JSON.stringify(verdict));
record("classifier score is unsafe risk", verdict.explicit_score === 0.2, verdict.explicit_score);

const unsafe = classifyProbabilities([0.8, 0.1, 0.1], "medium");
record("classifier returns explicit verdict", unsafe.verdict === "explicit", JSON.stringify(unsafe));

const evidence = evidenceFromProbabilities([0.8, 0.1, 0.1], { sensitivity: "medium" });
record("evidence provider", evidence.provider === OWEN_PROVIDER, evidence.provider);
record("evidence model", evidence.model === OWEN_MODEL, evidence.model);
record("evidence version", evidence.modelVersion === OWEN_MODEL_VERSION, evidence.modelVersion);
record("evidence type", evidence.type === "classification", evidence.type);
record("evidence category", evidence.category === "explicit", evidence.category);
const invalid = validateEvidence(evidence, { knownProviders: [OWEN_PROVIDER] });
record("evidence validates", invalid === null, invalid || "ok");

const badEvidence = evidenceFromProbabilities([0.2, 1.2, 0.1], { sensitivity: "medium" });
record("bad probabilities become error", badEvidence.status === "error", badEvidence.status);

const tensor = toTensorFromRGBA(new Uint8Array([10, 20, 30, 255, 40, 50, 60, 255]), 1, 2);
record("tensor has 6 values", tensor.length === 6, tensor.length);
record("tensor second red channel", Math.abs(tensor[1] - 40 / 255) < 1e-6, tensor[1]);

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