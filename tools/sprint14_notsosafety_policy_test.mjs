// Sprint 14 regression: NotSoSafety photo score must not silently become zero.
// Run: "$FREEBUFF_BUN" tools/sprint14_notsosafety_policy_test.mjs

import {
  notsosafetyVerdict,
  notsosafetyExplicitThreshold,
  notsosafetyIsPhoto,
  createApprovedMapping,
} from "../extension/notsosafety_policy.js";

let pass = 0;
let fail = 0;

function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

console.log("sprint14: missing photo score is invalid, not zero");
{
  const r = notsosafetyVerdict(0.9, 0.1, undefined, "medium");
  check("undefined photo score is rejected", r && r.error === "invalid-score", JSON.stringify(r));
  const r2 = notsosafetyVerdict(0.9, 0.1, null, "medium");
  check("null photo score is rejected", r2 && r2.error === "invalid-score", JSON.stringify(r2));
  const r3 = notsosafetyVerdict(0.9, 0.1, NaN, "medium");
  check("NaN photo score is rejected", r3 && r3.error === "invalid-score", JSON.stringify(r3));
  const r4 = notsosafetyVerdict(0.9, 0.1, "0.5", "medium");
  check("string photo score is rejected", r4 && r4.error === "invalid-score", JSON.stringify(r4));
}

console.log("sprint14: valid photo score still works");
{
  const r = notsosafetyVerdict(0.9, 0.1, 0.8, "medium");
  check("valid photo score gives explicit", r.verdict === "explicit", JSON.stringify(r));
  check("valid photo score keeps photo score", r.photoScore === 0.8, JSON.stringify(r));
}

console.log("sprint14: approved mapping rejects missing photo score");
{
  const am = createApprovedMapping("medium");
  let threw = false;
  try { am.map({ scores: [0.9, 0.1, 0.8, undefined], labels: ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"] }); }
  catch (e) { threw = true; }
  check("approved mapping rejects missing photo score", threw);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);