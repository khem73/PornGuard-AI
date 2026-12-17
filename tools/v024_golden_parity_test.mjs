import { scoreVerdict } from "../extension/engine.js";
import { verdictFromScores } from "../extension/policy.js";

let pass = 0, fail = 0;
function check(name, ok) { if (ok) { pass++; console.log("  ok   " + name); } else { fail++; console.log("  FAIL " + name); } }

// Known vector: one exposed breast at 0.9 -> explicit
{
  const r = scoreVerdict([{ class: "FEMALE_BREAST_EXPOSED", score: 0.9 }]);
  check("golden explicit breast", r.verdict === "explicit" && r.explicit_score === 0.9);
}
// Suggestive covered
{
  const r = scoreVerdict([{ class: "FEMALE_BREAST_COVERED", score: 0.8 }]);
  check("golden suggestive covered", r.verdict === "suggestive");
}
// Safe
{
  const r = scoreVerdict([{ class: "FACE_FEMALE", score: 0.99 }]);
  check("golden safe face", r.verdict === "safe");
}
// Empty -> safe
{
  const r = scoreVerdict([]);
  check("golden empty safe", r.verdict === "safe");
}
// Invalid labels
{
  const r = scoreVerdict([{ class: "FEMALE_BREAST_EXPOSED", score: NaN }]);
  check("golden nan rejected", r.error === "invalid-score");
}
// verdictFromScores parity
{
  const r = verdictFromScores(0.9, 0.1, "medium");
  check("golden verdictFromScores explicit", r.verdict === "explicit");
}

console.log(pass + " passed, " + fail + " failed");
process.exit(fail > 0 ? 1 : 0);
