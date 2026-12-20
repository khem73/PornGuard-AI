import { readFileSync } from "fs";
import { decideCandidate, GATE_NAMES, CANDIDATE_STATES } from "./candidate_decision_engine.mjs";

const checks = [];
function check(label, ok, detail = "") { checks.push({ label, ok: Boolean(ok), detail: String(detail) }); }

const nsManifest = JSON.parse(readFileSync("manifests/notsosafety-nano-v5.1.json", "utf8"));
const celManifest = JSON.parse(readFileSync("manifests/celarvel-nsfw-filter-1.0.json", "utf8"));

// Gate names count
check("dec: 14 gates", GATE_NAMES.length === 14);

// NotSoSafety
const ns = decideCandidate(nsManifest);
check("dec: ns candidate id", ns.candidateId === "notsosafety-nano");
check("dec: ns state not production", ns.candidateState !== "PRODUCTION_ELIGIBLE");
check("dec: ns state qualification_blocked", ns.candidateState === "QUALIFICATION_BLOCKED");
check("dec: ns total gates 14", ns.summary.total === 14);
check("dec: ns identity pass", ns.gates.find((g) => g.gate === "model-identity").status === "PASS");
check("dec: ns artifact pass", ns.gates.find((g) => g.gate === "artifact-integrity").status === "PASS");
check("dec: ns input pass", ns.gates.find((g) => g.gate === "input-contract").status === "PASS");
check("dec: ns preprocessing pass", ns.gates.find((g) => g.gate === "preprocessing-contract").status === "PASS");
check("dec: ns output pass", ns.gates.find((g) => g.gate === "output-contract").status === "PASS");
check("dec: ns class order blocked", ns.gates.find((g) => g.gate === "class-order-and-label-mapping").status === "BLOCKED");
check("dec: ns eval pass", ns.gates.find((g) => g.gate === "published-evaluation-limitations-reviewed").status === "PASS");
check("dec: ns provenance pass", ns.gates.find((g) => g.gate === "data-provenance-reviewed").status === "PASS");
check("dec: ns licence pass", ns.gates.find((g) => g.gate === "weight-and-base-licence-reviewed").status === "PASS");
check("dec: ns rights blocked", ns.gates.find((g) => g.gate === "independent-rights-review").status === "BLOCKED");
check("dec: ns inference not_run", ns.gates.find((g) => g.gate === "real-inference-acceptance").status === "NOT_RUN");
check("dec: ns accuracy not_run", ns.gates.find((g) => g.gate === "independent-accuracy-evaluation").status === "NOT_RUN");
check("dec: ns perf not_run", ns.gates.find((g) => g.gate === "browser-performance").status === "NOT_RUN");
check("dec: ns security not_run", ns.gates.find((g) => g.gate === "security-and-privacy-acceptance").status === "NOT_RUN");

// Celarvel
const cel = decideCandidate(celManifest);
check("dec: cel state not_qualified", cel.candidateState === "NOT_QUALIFIED");
check("dec: cel identity pass", cel.gates.find((g) => g.gate === "model-identity").status === "PASS");
check("dec: cel artifact fail", cel.gates.find((g) => g.gate === "artifact-integrity").status === "FAIL");
check("dec: cel input fail", cel.gates.find((g) => g.gate === "input-contract").status === "FAIL");
check("dec: cel output fail", cel.gates.find((g) => g.gate === "output-contract").status === "FAIL");
check("dec: cel provenance blocked", cel.gates.find((g) => g.gate === "data-provenance-reviewed").status === "BLOCKED");

// Missing metadata -> not qualified
const empty = decideCandidate({});
check("dec: empty manifest -> not qualified", empty.candidateState === "NOT_QUALIFIED");
check("dec: empty manifest not qualified", empty.candidateState === "NOT_QUALIFIED");

// Revision pinning: unpinned
const unpinned = JSON.parse(JSON.stringify(nsManifest));
unpinned.pinnedRevision = "main";
const unpinnedDec = decideCandidate(unpinned);
check("dec: unpinned revision -> identity fail", unpinnedDec.gates.find((g) => g.gate === "model-identity").status === "FAIL");

// Candidate state transitions: all pass -> production eligible
const allPass = JSON.parse(JSON.stringify(nsManifest));
allPass.pinnedRevision = nsManifest.pinnedRevision;
allPass.artifact.status = "VERIFIED";
allPass.input.status = "VERIFIED";
allPass.outputs[0].status = "VERIFIED";
allPass.outputs[0].classOrderStatus = "VERIFIED";
allPass.trainingData.status = "VERIFIED";
allPass.rightsReviewStatus = "PASS";
allPass.independentInferenceStatus = "PASS";
allPass.independentAccuracyStatus = "PASS";
allPass.browserPerformanceStatus = "PASS";
// security gate hard-coded NOT_RUN; cannot pass via manifest. So not production. Test blocked/notrun instead.
const allPassDec = decideCandidate(allPass);
check("dec: all-pass-ish not production (security not run)", allPassDec.candidateState !== "PRODUCTION_ELIGIBLE");

// Manifest revision pinning check
check("dec: ns revision is full sha", /^[0-9a-f]{40}$/i.test(nsManifest.pinnedRevision));

// Gate mandatory flag
check("dec: all gates mandatory", ns.gates.every((g) => g.mandatory === true));

// Statuses valid
const validStatuses = new Set(["PASS", "FAIL", "BLOCKED", "NOT_RUN"]);
check("dec: all gate statuses valid", ns.gates.every((g) => validStatuses.has(g.status)));

// Candidate states valid
check("dec: candidate state valid", CANDIDATE_STATES.includes(ns.candidateState));

// Adapter validation tested in e2e; here check manifest fields
check("dec: ns artifact sha length 64", nsManifest.artifact.sha256.length === 64);

const failed = checks.filter((c) => !c.ok);
for (const c of failed) console.log(`FAIL ${c.label}${c.detail ? ` (${c.detail})` : ""}`);
console.log(`Candidate decision engine: ${checks.length - failed.length} passed, ${failed.length} failed`);
process.exit(failed.length === 0 ? 0 : 1);