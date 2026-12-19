// Test the verdict policy without a browser.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/policy_test.mjs

import {
  SENSITIVITY,
  isScore,
  verdictFromScores,
  rememberedVerdict,
} from "../extension/policy.js";
import { scoreVerdict } from "../extension/engine.js";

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

function isError(result, code) {
  return Boolean(result) && result.error === code && result.verdict === undefined;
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
  check("a prototype name falls back to medium", verdictFromScores(0.3, 0, "__proto__").verdict === "explicit");
}

console.log("policy: thresholds at the boundary");
{
  check("low explicit at the threshold", verdictFromScores(0.45, 0, "low").verdict === "explicit");
  check("low explicit just below is safe", verdictFromScores(0.4499, 0, "low").verdict === "safe");
  check("low suggestive at the threshold", verdictFromScores(0, 0.75, "low").verdict === "suggestive");
  check("low suggestive just below is safe", verdictFromScores(0, 0.7499, "low").verdict === "safe");
  check("medium explicit at the threshold", verdictFromScores(0.3, 0, "medium").verdict === "explicit");
  check("medium explicit just below is safe", verdictFromScores(0.2999, 0, "medium").verdict === "safe");
  check("medium suggestive at the threshold", verdictFromScores(0, 0.6, "medium").verdict === "suggestive");
  check("medium suggestive just below is safe", verdictFromScores(0, 0.5999, "medium").verdict === "safe");
  check("high explicit at the threshold", verdictFromScores(0.18, 0, "high").verdict === "explicit");
  check("high explicit just below is safe", verdictFromScores(0.1799, 0, "high").verdict === "safe");
  check("high suggestive at the threshold", verdictFromScores(0, 0.45, "high").verdict === "suggestive");
  check("high suggestive just below is safe", verdictFromScores(0, 0.4499, "high").verdict === "safe");
  check("zero is a valid safe score", verdictFromScores(0, 0, "medium").verdict === "safe");
  check("one is a valid explicit score", verdictFromScores(1, 0, "medium").verdict === "explicit");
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

console.log("policy: score validation");
{
  check("zero is a valid score", isScore(0));
  check("one is a valid score", isScore(1));
  check("a middle value is a valid score", isScore(0.5));

  const invalidScores = [
    ["NaN", NaN],
    ["Infinity", Infinity],
    ["-Infinity", -Infinity],
    ["a negative number", -0.0001],
    ["a value above one", 1.0001],
    ["a string", "0.5"],
    ["null", null],
    ["undefined", undefined],
    ["a boolean", true],
    ["an object", {}],
    ["an array", []],
  ];
  for (const [name, value] of invalidScores) {
    check(`${name} is not a valid score`, !isScore(value));
    check(
      `explicit ${name} is rejected`,
      isError(verdictFromScores(value, 0, "medium"), "invalid-score"),
      JSON.stringify(verdictFromScores(value, 0, "medium"))
    );
    check(
      `suggestive ${name} is rejected`,
      isError(verdictFromScores(0, value, "medium"), "invalid-score"),
      JSON.stringify(verdictFromScores(0, value, "medium"))
    );
  }
  check(
    "a missing explicit score is rejected",
    isError(verdictFromScores(undefined, 0, "medium"), "invalid-score")
  );
  check(
    "a missing suggestive score is rejected",
    isError(verdictFromScores(0, undefined, "medium"), "invalid-score")
  );
  check(
    "invalid scores never give safe",
    isError(verdictFromScores(NaN, NaN, "medium"), "invalid-score") &&
      isError(verdictFromScores(Infinity, Infinity, "medium"), "invalid-score") &&
      isError(verdictFromScores(-1, 0, "medium"), "invalid-score") &&
      isError(verdictFromScores(2, 0, "medium"), "invalid-score")
  );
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

  check("an empty label list is valid and safe", scoreVerdict([]).verdict === "safe");
  check("a zero score is valid and safe", scoreVerdict([{ class: "FEMALE_BREAST_EXPOSED", score: 0 }]).verdict === "safe");
  check("a score of one is explicit", scoreVerdict([{ class: "FEMALE_BREAST_EXPOSED", score: 1 }]).verdict === "explicit");
}

console.log("policy: malformed labels");
{
  for (const [name, value] of [
    ["null labels", null],
    ["undefined labels", undefined],
    ["an object", {}],
    ["a string", "labels"],
    ["a number", 5],
  ]) {
    check(`${name} are rejected`, isError(scoreVerdict(value), "invalid-labels"), JSON.stringify(scoreVerdict(value)));
  }

  for (const [name, item] of [
    ["a null item", null],
    ["a string item", "FEMALE_BREAST_EXPOSED"],
    ["an array item", []],
    ["an item without class", { score: 0.9 }],
    ["an item with numeric class", { class: 5, score: 0.9 }],
    ["an item with empty class", { class: "", score: 0.9 }],
  ]) {
    const result = scoreVerdict([item]);
    check(`${name} is rejected`, isError(result, "invalid-labels"), JSON.stringify(result));
  }

  for (const [name, score] of [
    ["missing", undefined],
    ["NaN", NaN],
    ["Infinity", Infinity],
    ["negative", -0.01],
    ["above one", 1.01],
    ["a string", "0.9"],
    ["null", null],
  ]) {
    const result = scoreVerdict([{ class: "FEMALE_BREAST_EXPOSED", score }]);
    check(`a label with score ${name} is rejected`, isError(result, "invalid-score"), JSON.stringify(result));
  }

  const ignoredBad = scoreVerdict([{ class: "FACE_FEMALE", score: NaN }]);
  check("an ignored label with a bad score is rejected", isError(ignoredBad, "invalid-score"), JSON.stringify(ignoredBad));

  const mixed = scoreVerdict([
    { class: "FEMALE_BREAST_EXPOSED", score: 0.9 },
    { class: "BUTTOCKS_EXPOSED", score: Infinity },
  ]);
  check("one bad label rejects the whole answer", isError(mixed, "invalid-score"), JSON.stringify(mixed));
}

console.log("policy: remembered records");
{
  const valid = rememberedVerdict(
    { explicit_score: 0.91, suggestive_score: 0.12, verdict: "explicit", ts: 1 },
    "medium"
  );
  check("a valid record gives its verdict", valid.verdict === "explicit" && valid.memory === true);
  check("a valid record keeps its scores", valid.explicit_score === 0.91 && valid.suggestive_score === 0.12);
  check("a valid record gives no reasons", Array.isArray(valid.reasons) && valid.reasons.length === 0);

  const soft = rememberedVerdict(
    { explicit_score: 0.1, suggestive_score: 0.78, verdict: "suggestive", ts: 1 },
    "medium"
  );
  check("a valid soft record is suggestive", soft.verdict === "suggestive" && soft.memory === true);

  const zero = rememberedVerdict(
    { explicit_score: 1, suggestive_score: 0, verdict: "explicit", ts: 1 },
    "medium"
  );
  check("a record score of one is valid", zero.verdict === "explicit");

  const low = rememberedVerdict(
    { explicit_score: 0.4, suggestive_score: 0.1, verdict: "explicit", ts: 1 },
    "low"
  );
  check("a stored explicit verdict below the low threshold is rejected for rescan", low.error === "invalid-record" && low.verdict === undefined);

  const invalidRecords = [
    ["null", null],
    ["undefined", undefined],
    ["an array", []],
    ["a string", "record"],
    ["a number", 5],
    ["an empty object", {}],
    ["a missing explicit score", { suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a missing suggestive score", { explicit_score: 0.9, verdict: "explicit", ts: 1 }],
    ["a NaN explicit score", { explicit_score: NaN, suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a NaN suggestive score", { explicit_score: 0.9, suggestive_score: NaN, verdict: "explicit", ts: 1 }],
    ["an Infinity score", { explicit_score: Infinity, suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a negative score", { explicit_score: -0.1, suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a score above one", { explicit_score: 1.1, suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a string score", { explicit_score: "0.9", suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a null score", { explicit_score: null, suggestive_score: 0.1, verdict: "explicit", ts: 1 }],
    ["a missing verdict", { explicit_score: 0.9, suggestive_score: 0.1, ts: 1 }],
    ["a safe stored verdict", { explicit_score: 0.9, suggestive_score: 0.1, verdict: "safe", ts: 1 }],
    ["an unknown stored verdict", { explicit_score: 0.9, suggestive_score: 0.1, verdict: "bogus", ts: 1 }],
  ];
  for (const [name, entry] of invalidRecords) {
    const result = rememberedVerdict(entry, "medium");
    check(`${name} record is rejected`, isError(result, "invalid-record"), JSON.stringify(result));
  }
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
