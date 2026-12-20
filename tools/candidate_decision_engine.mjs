// Deterministic candidate qualification decision engine.
// Usage: import { decideCandidate } from "./candidate_decision_engine.mjs"

export const GATE_NAMES = [
  "model-identity",
  "artifact-integrity",
  "input-contract",
  "preprocessing-contract",
  "output-contract",
  "class-order-and-label-mapping",
  "published-evaluation-limitations-reviewed",
  "data-provenance-reviewed",
  "weight-and-base-licence-reviewed",
  "independent-rights-review",
  "real-inference-acceptance",
  "independent-accuracy-evaluation",
  "browser-performance",
  "security-and-privacy-acceptance",
];

export const CANDIDATE_STATES = ["RESEARCH_ONLY", "EXPERIMENTAL_ONLY", "QUALIFICATION_BLOCKED", "NOT_QUALIFIED", "PRODUCTION_ELIGIBLE"];

function gate(name, status, evidence, reason, mandatory = true) {
  return { gate: name, status, evidence: String(evidence), reason: String(reason), mandatory: Boolean(mandatory) };
}

function isFullSha(v) {
  return typeof v === "string" && /^[0-9a-f]{40}$/i.test(v);
}

export function decideCandidate(manifest) {
  if (!manifest || typeof manifest !== "object") {
    return { ok: false, error: "invalid-manifest", gates: [], candidateState: "NOT_QUALIFIED" };
  }
  const gates = [];

  // 1. Model identity
  const identityOk = isFullSha(manifest.pinnedRevision) && typeof manifest.sourceRepository === "string" && manifest.sourceRepository.length > 0;
  gates.push(gate("model-identity", identityOk ? "PASS" : "FAIL", manifest.pinnedRevision || "missing", identityOk ? "pinned revision verified" : "missing or unpinned revision"));

  // 2. Artifact integrity
  const art = manifest.artifact || {};
  const artifactOk = art.status === "VERIFIED" && typeof art.sha256 === "string" && /^[0-9a-f]{64}$/i.test(art.sha256);
  gates.push(gate("artifact-integrity", artifactOk ? "PASS" : "FAIL", art.sha256 || "missing", artifactOk ? "artifact hash verified" : "artifact hash not verified"));

  // 3. Input contract
  const inp = manifest.input || {};
  const inputOk = inp.status === "VERIFIED" && typeof inp.name === "string" && inp.name !== "UNVERIFIED" && Array.isArray(inp.shape) && inp.shape.length > 0 && !inp.shape.includes("UNVERIFIED");
  gates.push(gate("input-contract", inputOk ? "PASS" : "FAIL", inp.status || "missing", inputOk ? "input contract verified" : "input contract not verified"));

  // 4. Preprocessing contract
  const prepOk = inp.status === "VERIFIED" && typeof inp.normalization === "string" && inp.normalization !== "UNVERIFIED";
  gates.push(gate("preprocessing-contract", prepOk ? "PASS" : "FAIL", inp.normalization || "missing", prepOk ? "preprocessing documented" : "preprocessing not verified"));

  // 5. Output contract
  const outs = Array.isArray(manifest.outputs) ? manifest.outputs : [];
  const outputOk = outs.length > 0 && outs.every((o) => o && o.status === "VERIFIED" && typeof o.name === "string" && o.name !== "UNVERIFIED" && Array.isArray(o.shape) && o.shape.length > 0);
  gates.push(gate("output-contract", outputOk ? "PASS" : "FAIL", outs.map((o) => o && o.name).join(",") || "missing", outputOk ? "output contract verified" : "output contract not verified"));

  // 6. Class order and label mapping
  const classOrderOk = outs.length > 0 && outs.every((o) => o && o.classOrderStatus === "VERIFIED");
  gates.push(gate("class-order-and-label-mapping", classOrderOk ? "PASS" : "BLOCKED", outs.map((o) => o && o.classOrderStatus).join(","), classOrderOk ? "class order verified" : "class order not independently verified"));

  // 7. Published evaluation limitations reviewed
  const evalOk = manifest.evaluation && manifest.evaluation.status && String(manifest.evaluation.status).startsWith("VERIFIED") && Array.isArray(manifest.knownLimitations) && manifest.knownLimitations.length > 0;
  gates.push(gate("published-evaluation-limitations-reviewed", evalOk ? "PASS" : "FAIL", manifest.evaluation && manifest.evaluation.status, evalOk ? "published limitations reviewed" : "published evaluation not reviewed"));

  // 8. Data provenance reviewed
  const prov = manifest.trainingData || {};
  const provStatus = prov.status || "";
  const provOk = provStatus === "VERIFIED";
  const provBlocked = provStatus === "PARTIALLY_VERIFIED" || provStatus === "UNVERIFIED";
  gates.push(gate("data-provenance-reviewed", provOk ? "PASS" : (provBlocked ? "BLOCKED" : "FAIL"), provStatus, provOk ? "provenance verified" : "provenance not fully verified"));

  // 9. Weight and base licence reviewed
  const wLic = manifest.weightLicence || {};
  const bLic = manifest.baseModel || {};
  const licOk = wLic.status === "VERIFIED" && bLic.status === "VERIFIED" && (bLic.licence ? true : (typeof bLic.licence === "string"));
  // base model licence verified
  const licPass = wLic.status === "VERIFIED" && (bLic.status === "VERIFIED");
  gates.push(gate("weight-and-base-licence-reviewed", licPass ? "PASS" : "FAIL", `${wLic.value || "?"}/${bLic.licence || "?"}`, licPass ? "licences verified" : "licence not verified"));

  // 10. Independent rights review
  const rightsStatus = manifest.rightsReviewStatus || "BLOCKED";
  gates.push(gate("independent-rights-review", rightsStatus === "PASS" ? "PASS" : "BLOCKED", rightsStatus, "rights review not completed (blocked)"));

  // 11. Real inference acceptance
  const infStatus = manifest.independentInferenceStatus || "NOT_RUN";
  gates.push(gate("real-inference-acceptance", infStatus === "PASS" ? "PASS" : "NOT_RUN", infStatus, "no independent inference run"));

  // 12. Independent accuracy evaluation
  const accStatus = manifest.independentAccuracyStatus || "NOT_RUN";
  gates.push(gate("independent-accuracy-evaluation", accStatus === "PASS" ? "PASS" : "NOT_RUN", accStatus, "no independent accuracy evaluation"));

  // 13. Browser performance
  const perfStatus = manifest.browserPerformanceStatus || "NOT_RUN";
  // browser performance "NOT_RUN (...)" -> NOT_RUN
  const perfNorm = String(perfStatus).startsWith("NOT_RUN") ? "NOT_RUN" : perfStatus;
  gates.push(gate("browser-performance", perfNorm === "PASS" ? "PASS" : "NOT_RUN", perfStatus, "no browser performance measurement"));

  // 14. Security and privacy acceptance
  gates.push(gate("security-and-privacy-acceptance", "NOT_RUN", "not reviewed", "security/privacy review not run"));

  // Candidate state
  const mandatory = gates.filter((g) => g.mandatory);
  const hasFail = mandatory.some((g) => g.status === "FAIL");
  const hasBlocked = mandatory.some((g) => g.status === "BLOCKED");
  const hasNotRun = mandatory.some((g) => g.status === "NOT_RUN");
  let candidateState;
  if (hasFail) candidateState = "NOT_QUALIFIED";
  else if (mandatory.every((g) => g.status === "PASS")) candidateState = "PRODUCTION_ELIGIBLE";
  else if (hasBlocked) candidateState = "QUALIFICATION_BLOCKED";
  else candidateState = "EXPERIMENTAL_ONLY";

  return {
    candidateId: manifest.candidateId,
    candidateName: manifest.candidateName,
    candidateState,
    gates,
    summary: {
      total: gates.length,
      pass: gates.filter((g) => g.status === "PASS").length,
      fail: gates.filter((g) => g.status === "FAIL").length,
      blocked: gates.filter((g) => g.status === "BLOCKED").length,
      notRun: gates.filter((g) => g.status === "NOT_RUN").length,
    },
  };
}