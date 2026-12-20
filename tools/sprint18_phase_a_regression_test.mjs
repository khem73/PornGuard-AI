// Sprint 18 Phase A regression tests.
import { moderate, interpretEvidence } from "../extension/moderation_policy.js";
import { aggregateFrameDecisions } from "../extension/temporal_moderation.js";

let pass = 0; let fail = 0;
function check(name, ok, extra = "") {
  if (ok) { pass += 1; console.log(`  ok   ${name}`); }
  else { fail += 1; console.log(`  FAIL ${name}${extra ? " -> " + extra : ""}`); }
}

// 1. Contradictory category/score -> uncertain, not allow.
const c1 = interpretEvidence({ status: "ok", category: "safe", explicitScore: 0.9, suggestiveScore: 0.1 });
check("safe category with high explicit score is uncertain", c1.category === "uncertain");
const m1 = moderate({ status: "ok", category: "safe", explicitScore: 0.9, suggestiveScore: 0.1 });
check("contradictory safe evidence does not allow", m1.decision !== "allow" && m1.decision === "uncertain");

const c2 = interpretEvidence({ status: "ok", category: "explicit", explicitScore: 0.2, suggestiveScore: 0.8 });
check("explicit category with higher suggestive score is uncertain", c2.category === "uncertain");

const c3 = interpretEvidence({ status: "ok", category: "suggestive", explicitScore: 0.8, suggestiveScore: 0.2 });
check("suggestive category with higher explicit score is uncertain", c3.category === "uncertain");

// 2. Single frame cannot block.
const single = aggregateFrameDecisions([{ decision: "block", frameHash: "a" }]);
check("single block frame does not block", single.decision !== "block", single.decision);

const two = aggregateFrameDecisions([{ decision: "block", frameHash: "a" }, { decision: "block", frameHash: "b" }]);
check("two independent block frames block", two.decision === "block");

// 3. Missing/invalid evidence never safe.
const m2 = moderate({ status: "ok", category: "safe" });
check("missing scores not allow", m2.decision !== "allow");
const m3 = moderate({ status: "error", error: "x" });
check("error evidence not allow", m3.decision !== "allow");

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
