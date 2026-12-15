// Test the verdict policy without a browser.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/policy_test.mjs

import {
  SENSITIVITY,
  verdictFromScores,
  scoreVerdict,
} from "../extension/policy.js";

let pass = 0;
let fail = 0;

function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

console.log("policy: thresholds");
{
  check("three sensitivity levels", Object.keys(SENSITIVITY).length === 3);
  check(
    "high is not less sensitive than medium",
    SENSITIVITY.high[0] <= SENSITIVITY.medium[0] && SENSITIVITY.high[1] <= SENSITIVITY.medium[1]
  );
  check(
    "medium is not less sensitive than low",
    SENSITIVITY.medium[0] <= SENSITIVITY.low[0] && SENSITIVITY.medium[1] <= SENSITIVITY.low[1]
  );
  check("an unknown level falls back to medium", verdictFromScores(0.3, 0, "bogus").verdict === "explicit");
}

console.log("policy: verdict from scores");
{
  check("a high explicit score is explicit", verdictFromScores(0.9, 0.1, "medium").verdict === "explicit");
  check("the explicit score is the value", verdictFromScores(0.9, 0.1, "medium").score === 0.9);
  check("a high suggestive score is suggestive", verdictFromScores(0.1, 0.7, "medium").verdict === "suggestive");
  check("the suggestive score is the value", verdictFromScores(0.1, 0.7, "medium").score === 0.7);
  check("low scores are safe", verdictFromScores(0.05, 0.02, "medium").verdict === "safe");
  check("a safe score keeps the bigger value", verdictFromScores(0.05, 0.02, "medium").score === 0.05);
  check("explicit beats suggestive", verdictFromScores(0.5, 0.9, "medium").verdict === "explicit");
  check("the threshold itself is enough", verdictFromScores(0.3, 0, "medium").verdict === "explicit");
  check("just below the threshold is not enough", verdictFromScores(0.2999, 0, "medium").verdict === "safe");
  check("low needs more than medium", verdictFromScores(0.3, 0, "low").verdict === "safe");
  check("high needs less than medium", verdictFromScores(0.2, 0, "high").verdict === "explicit");
  check("the score is rounded to 4 places", verdictFromScores(0.912345, 0, "medium").score === 0.9123);
}

console.log("policy: score labels");
{
  const explicit = scoreVerdict([
    { class: "FEMALE_BREAST_EXPOSED", score: 0.91 },
    { class: "FACE_FEMALE", score: 0.99 },
  ]);
  check("an exposed label is explicit", explicit.verdict === "explicit");
  check("an ignored label never scores", explicit.explicit_score === 0.91);
  check("reasons name the class", explicit.reasons[0] === "FEMALE_BREAST_EXPOSED=0.91", explicit.reasons.join());

  const covered = scoreVerdict([{ class: "FEMALE_BREAST_COVERED", score: 0.8 }], "medium");
  check("covered breast scores 0.85 of the value", covered.suggestive_score === 0.68, String(covered.suggestive_score));
  check("that is suggestive at medium", covered.verdict === "suggestive");

  const belly = scoreVerdict([{ class: "BELLY_EXPOSED", score: 0.7 }], "medium");
  check("belly scores 0.9 of the value", belly.suggestive_score === 0.63, String(belly.suggestive_score));

  const both = scoreVerdict(
    [
      { class: "FEMALE_BREAST_COVERED", score: 0.6 },
      { class: "FEMALE_GENITALIA_COVERED", score: 0.6 },
    ],
    "medium"
  );
  check("two covered labels score 1.2 of the smaller", both.suggestive_score === 0.72, String(both.suggestive_score));

  const none = scoreVerdict([{ class: "FACE_MALE", score: 0.99 }]);
  check("no relevant label is safe", none.verdict === "safe" && none.explicit_score === 0);
  check("the answer carries the sensitivity", scoreVerdict([], "high").sensitivity === "high");
  check("the reason list stops at four", scoreVerdict([
    { class: "FEMALE_BREAST_EXPOSED", score: 0.9 },
    { class: "BUTTOCKS_EXPOSED", score: 0.8 },
    { class: "ANUS_EXPOSED", score: 0.7 },
    { class: "MALE_GENITALIA_EXPOSED", score: 0.6 },
    { class: "FEMALE_GENITALIA_EXPOSED", score: 0.5 },
  ]).reasons.length === 4);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
