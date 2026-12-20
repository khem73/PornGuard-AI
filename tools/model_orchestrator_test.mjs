// Sprint 18 orchestrator test.
import { runCascade } from "../extension/ai_orchestrator.js";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

const primaryEvidence = { status: "ok", category: "explicit", explicitScore: 0.95, suggestiveScore: 0.1, provider: "p", model: "m1", modelVersion: "v1" };
const secondaryEvidence = { status: "ok", category: "explicit", explicitScore: 0.9, suggestiveScore: 0.1, provider: "s", model: "m2", modelVersion: "v1" };

let secondaryCalls = 0;
const r1 = await runCascade({
  image: "img",
  primary: async () => primaryEvidence,
  secondary: async () => { secondaryCalls += 1; return secondaryEvidence; },
  thresholds: { explicitThreshold: 0.5, ambiguityMargin: 0.1 },
});
check("primary invoked", r1.primary !== null);
// ambiguous? explicitScore 0.95 far from 0.5 -> not ambiguous, secondary not invoked
check("secondary not invoked when clear", secondaryCalls === 0 && r1.secondaryInvoked === false);

// Ambiguous primary -> secondary invoked
let calls = 0;
const r2 = await runCascade({
  image: "img",
  primary: async () => ({ status: "ok", category: "explicit", explicitScore: 0.52, suggestiveScore: 0.1, provider: "p", model: "m1", modelVersion: "v1" }),
  secondary: async () => { calls += 1; return secondaryEvidence; },
  thresholds: { explicitThreshold: 0.5, ambiguityMargin: 0.1 },
});
check("secondary invoked when ambiguous", calls === 1 && r2.secondaryInvoked === true);
check("fusion present", r2.fused !== null);

// Disagreement -> uncertain
const r3 = await runCascade({
  image: "img",
  primary: async () => ({ status: "ok", category: "explicit", explicitScore: 0.95, suggestiveScore: 0.1, provider: "p", model: "m1", modelVersion: "v1" }),
  secondary: async () => ({ status: "ok", category: "safe", explicitScore: 0.1, suggestiveScore: 0.1, provider: "s", model: "m2", modelVersion: "v1" }),
  thresholds: { explicitThreshold: 0.5, ambiguityMargin: 0.1 },
});
// secondary only invoked if ambiguous; primary clear so secondary not invoked -> no disagreement. Make primary ambiguous to invoke secondary:
const r4 = await runCascade({
  image: "img",
  primary: async () => ({ status: "ok", category: "explicit", explicitScore: 0.52, suggestiveScore: 0.1, provider: "p", model: "m1", modelVersion: "v1" }),
  secondary: async () => ({ status: "ok", category: "safe", explicitScore: 0.1, suggestiveScore: 0.1, provider: "s", model: "m2", modelVersion: "v1" }),
  thresholds: { explicitThreshold: 0.5, ambiguityMargin: 0.1 },
});
check("disagreement fused uncertain", r4.fused.category === "uncertain");

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
