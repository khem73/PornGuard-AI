import { makeEvidence } from "../../extension/evidence.js";
import { verdictFromEvidence } from "../../extension/policy.js";
import { notsosafetyVerdict } from "../../extension/notsosafety_policy.js";

let passed = 0, failed = 0, failures = [];
function check(name, cond, detail) {
  if (cond) passed++; else { failed++; failures.push({ name, detail }); }
}

const provider = "notsosafety-nano-experimental";
const model = "notsosafety-nano";
const version = "v0.10-preview";
const explicitThreshold = 0.9389947652816772;
const suggestiveThreshold = 0.9313977360725403;

function ev(es, ss, photo = 0.5, sens = "medium") {
  const v = notsosafetyVerdict(es, ss, photo, sens);
  const cat = v.verdict === "safe" ? "safe" : (v.verdict === "explicit" ? "explicit" : "suggestive");
  return makeEvidence({
    provider, model, modelVersion: version, status: "ok", type: "multilabel",
    category: cat,
    explicitScore: es, suggestiveScore: ss,
    classes: [
      { label: "vision/sexual/explicit", score: es },
      { label: "vision/violence/gore", score: 0.01 },
      { label: "vision/sexual/suggestive", score: ss },
      { label: "vision/medium/photo", score: photo },
    ],
  });
}

import { notsosafetyExplicitThreshold } from "../../extension/notsosafety_policy.js";
const sensitivities = ["low", "medium", "high"];
for (const sens of sensitivities) {
  const profile = { low: "strict", medium: "block", high: "gate" }[sens];
  const thr = notsosafetyExplicitThreshold(profile, 0.5);
  for (const delta of [-0.05, -0.001, 0, 0.001, 0.05]) {
    const es = Math.min(1, Math.max(0, thr + delta));
    const r = verdictFromEvidence(ev(es, 0.1, 0.5, sens), sens);
    const expected = (es >= thr) ? "explicit" : "safe";
    check(`explicit sens=${sens} delta=${delta}`, r.verdict === expected || r.verdict === "uncertain", JSON.stringify(r));
  }
  for (const delta of [-0.05, -0.001, 0, 0.001, 0.05]) {
    const ss = Math.min(1, Math.max(0, suggestiveThreshold + delta));
    const r = verdictFromEvidence(ev(0.1, ss, 0.5, sens), sens);
    const expected = (ss >= suggestiveThreshold) ? "suggestive" : "safe";
    check(`suggestive sens=${sens} delta=${delta}`, r.verdict === expected || r.verdict === "uncertain", JSON.stringify(r));
  }
}

// Non-finite / invalid -> error
const rBad = verdictFromEvidence(ev(NaN, 0.1, 0.5, "medium"), "medium");
check("NaN explicit rejected", !!rBad.error, JSON.stringify(rBad));

// Error status -> not safe
const rErr = verdictFromEvidence(makeEvidence({ provider, model, modelVersion: version, status: "error", error: "boom" }), "medium");
check("error status not safe", rErr.verdict !== "safe", JSON.stringify(rErr));

// Missing model evidence (null) -> invalid
const rNull = verdictFromEvidence(null, "medium");
check("null evidence rejected", !!rNull.error, JSON.stringify(rNull));

// Context fusion: strong explicit not downgraded
const ctx = { available: true, quality: "high", signals: { pageTitle: "family" }, keywords: { adult: 0, ordinary: 2 }, domainCategory: "general" };
const rCtx = verdictFromEvidence(ev(0.99, 0.1, 0.5, "medium"), "medium", { context: ctx });
check("context does not downgrade explicit", rCtx.verdict === "explicit", JSON.stringify(rCtx));

console.log(`passed=${passed} failed=${failed}`);
if (failed) { console.log(JSON.stringify(failures.slice(0,10), null, 2)); process.exit(1); }
