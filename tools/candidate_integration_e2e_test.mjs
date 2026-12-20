import { readFileSync } from "fs";
import { validateEvidence } from "../extension/evidence.js";
import { verdictFromEvidence } from "../extension/policy.js";
import { decideCandidate } from "./candidate_decision_engine.mjs";
import { qualify, sha256Bytes } from "./model_qualification_harness_v2.mjs";
import { normalizeNotSoSafetyOutput, validateNotSoSafetyManifest, normalizeCelarvelOutput } from "../extension/candidate_adapter_experimental.js";
import { normalizeMultilabel } from "../extension/classification_contract_v2.js";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

const nsManifest = JSON.parse(readFileSync("manifests/notsosafety-nano-v5.1.json", "utf8"));
const celManifest = JSON.parse(readFileSync("manifests/celarvel-nsfw-filter-1.0.json", "utf8"));

// Decision engine
const nsDecision = decideCandidate(nsManifest);
check("e2e: NotSoSafety decision not production eligible", nsDecision.candidateState !== "PRODUCTION_ELIGIBLE");
check("e2e: NotSoSafety has blocked gates", nsDecision.summary.blocked > 0);
check("e2e: NotSoSafety has not-run gates", nsDecision.summary.notRun > 0);
check("e2e: NotSoSafety identity gate pass", nsDecision.gates.find((g) => g.gate === "model-identity").status === "PASS");
check("e2e: NotSoSafety artifact gate pass", nsDecision.gates.find((g) => g.gate === "artifact-integrity").status === "PASS");
check("e2e: NotSoSafety input gate pass", nsDecision.gates.find((g) => g.gate === "input-contract").status === "PASS");
check("e2e: NotSoSafety output gate pass", nsDecision.gates.find((g) => g.gate === "output-contract").status === "PASS");
check("e2e: NotSoSafety rights gate blocked", nsDecision.gates.find((g) => g.gate === "independent-rights-review").status === "BLOCKED");
check("e2e: NotSoSafety inference gate not run", nsDecision.gates.find((g) => g.gate === "real-inference-acceptance").status === "NOT_RUN");

const celDecision = decideCandidate(celManifest);
check("e2e: Celarvel not production eligible", celDecision.candidateState !== "PRODUCTION_ELIGIBLE");
check("e2e: Celarvel not qualified (fail)", celDecision.candidateState === "NOT_QUALIFIED");
check("e2e: Celarvel input gate fail", celDecision.gates.find((g) => g.gate === "input-contract").status === "FAIL");
check("e2e: Celarvel output gate fail", celDecision.gates.find((g) => g.gate === "output-contract").status === "FAIL");
check("e2e: Celarvel artifact gate fail", celDecision.gates.find((g) => g.gate === "artifact-integrity").status === "FAIL");

// Missing identity blocks qualification.
const tampered = JSON.parse(JSON.stringify(nsManifest));
tampered.pinnedRevision = "main";
const tamperedDecision = decideCandidate(tampered);
check("e2e: tampered identity -> not qualified", tamperedDecision.candidateState === "NOT_QUALIFIED");
check("e2e: tampered identity gate fail", tamperedDecision.gates.find((g) => g.gate === "model-identity").status === "FAIL");

// Harness with mocked session
const bytes = new Uint8Array([1, 2, 3]);
const hash = sha256Bytes(bytes);
const harnessManifest = {
  modelId: nsManifest.candidateId,
  publisher: nsManifest.publisher,
  sourceRepository: nsManifest.sourceRepository,
  revision: nsManifest.pinnedRevision,
  artifactPath: nsManifest.artifact.path,
  sha256: hash,
  weightLicence: nsManifest.weightLicence.value,
  baseModelLicence: nsManifest.baseModel.licence,
  trainingDataProvenance: "documented",
  input: {
    name: nsManifest.input.name,
    shape: nsManifest.input.shape,
    elementType: nsManifest.input.type,
    layout: nsManifest.input.layout,
    colorOrder: nsManifest.input.colorOrder,
    pixelRange: nsManifest.input.pixelRange,
    resize: nsManifest.input.resize,
    normalization: nsManifest.input.normalization,
  },
  outputs: nsManifest.outputs.map((o) => ({
    name: o.name,
    shape: o.shape,
    elementType: o.type,
    semantics: o.semantics,
    classOrder: o.classOrder,
  })),
  knownLimitations: nsManifest.knownLimitations,
  licenceCleared: false,
  datasetPermissionsVerified: false,
};
const createSession = async () => ({
  inputNames: [nsManifest.input.name],
  outputNames: [nsManifest.outputs[0].name],
  inputMetadata: { [nsManifest.input.name]: { dimensions: nsManifest.input.shape, type: nsManifest.input.type } },
  outputMetadata: { [nsManifest.outputs[0].name]: { dimensions: nsManifest.outputs[0].shape, type: nsManifest.outputs[0].type } },
  run: async () => ({ [nsManifest.outputs[0].name]: { data: [0.1, 0.2, 0.3, 0.4], dims: nsManifest.outputs[0].shape } }),
});
const report = await qualify(harnessManifest, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
check("e2e: harness not PASS (blocked)", report.status !== "PASS");
check("e2e: harness sha match", report.checks.some((c) => c.label.includes("sha256 matches") && c.status === "PASS"));

// Incorrect hash prevents loading.
const badManifest = JSON.parse(JSON.stringify(harnessManifest));
badManifest.sha256 = "0".repeat(64);
const badReport = await qualify(badManifest, bytes, null, { createSession, Tensor: function (t, d, s) { return { t, d, s }; } });
check("e2e: bad hash -> FAIL", badReport.status === "FAIL");

// Invalid tensor metadata rejected.
const badShapeManifest = JSON.parse(JSON.stringify(harnessManifest));
badShapeManifest.input.shape = [1, 3, 4, 4];
const badShapeReport = await qualify(badShapeManifest, bytes, null, {
  createSession: async () => ({
    inputNames: [nsManifest.input.name],
    outputNames: [nsManifest.outputs[0].name],
    inputMetadata: { [nsManifest.input.name]: { dimensions: [1, 3, 8, 8], type: nsManifest.input.type } },
    outputMetadata: { [nsManifest.outputs[0].name]: { dimensions: nsManifest.outputs[0].shape, type: nsManifest.outputs[0].type } },
    run: async () => ({ [nsManifest.outputs[0].name]: { data: [0.1, 0.2, 0.3, 0.4], dims: nsManifest.outputs[0].shape } }),
  }),
  Tensor: function (t, d, s) { return { t, d, s }; },
});
check("e2e: invalid tensor metadata -> FAIL", badShapeReport.status === "FAIL");

// Adapter validation
const v = validateNotSoSafetyManifest(nsManifest);
check("e2e: adapter manifest valid", v.ok === true);

// Adapter unknown when no approved mapping.
const evUnknown = normalizeNotSoSafetyOutput({ scores: [0.9, 0.1, 0.5, 0.2] }, { manifest: nsManifest });
check("e2e: adapter without mapping -> unknown", evUnknown.status === "unknown");
check("e2e: adapter unknown never safe", verdictFromEvidence(evUnknown).error !== undefined);
check("e2e: adapter preserves scores", evUnknown.classes.length === 4);

// Unknown labels remain unknown/error.
const evBadLabels = normalizeNotSoSafetyOutput({ scores: [0.9, 0.1, 0.5, 0.2], labels: ["a", "b", "c", "d"] }, { manifest: nsManifest });
check("e2e: adapter label mismatch -> error", evBadLabels.status === "error");

// Mapping failures never safe.
const badMapping = { version: "v1", map: () => ({ category: "safe" }) };
const evBadMap = normalizeNotSoSafetyOutput({ scores: [0.9, 0.1, 0.5, 0.2] }, { manifest: nsManifest, approvedMapping: badMapping });
check("e2e: adapter incomplete mapping -> error", evBadMap.status === "error");

// Approved mapping works.
const goodMapping = { version: "v1", map: () => ({ category: "safe", explicitScore: 0.9, suggestiveScore: 0.1, score: 0.9 }) };
const evGood = normalizeNotSoSafetyOutput({ scores: [0.9, 0.1, 0.5, 0.2] }, { manifest: nsManifest, approvedMapping: goodMapping });
check("e2e: adapter approved mapping -> ok", evGood.status === "ok");
check("e2e: adapter approved evidence validates", validateEvidence(evGood, { knownProviders: [evGood.provider] }) === null);

// Missing inference output -> error evidence.
const evMissing = normalizeMultilabel({ scores: undefined }, { provider: "exp", model: "m", modelVersion: "v" });
check("e2e: missing output -> error", evMissing.status === "error");

// Policy rejects unknown and error.
check("e2e: policy rejects unknown", verdictFromEvidence(evUnknown).error !== undefined);
check("e2e: policy rejects error", verdictFromEvidence(evMissing).error !== undefined);

// Celarvel adapter blocked.
const celEv = normalizeCelarvelOutput({ scores: [0.9, 0.1, 0.5] }, { manifest: celManifest });
check("e2e: celarvel adapter -> unknown (blocked)", celEv.status === "unknown");

// Production eligibility blocked.
check("e2e: no candidate production eligible", nsDecision.candidateState !== "PRODUCTION_ELIGIBLE" && celDecision.candidateState !== "PRODUCTION_ELIGIBLE");

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Candidate integration E2E: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);