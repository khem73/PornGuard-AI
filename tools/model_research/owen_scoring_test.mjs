// Deterministic tests for the research-only Owen XS scoring adapter (JS copy).
// Run from guardian/:  bun tools/model_research/owen_scoring_test.mjs

import {
  OWEN_LABELS,
  OwenOutputError,
  makeOwenResult,
  owenScoresFromProbabilities,
  parseOwenOutput,
  parseOwenOutputs,
  validateNormalisedResult,
} from "./qual_harness/owen_scoring.js";

let passed = 0;
let failed = 0;

function check(name, condition, detail = "") {
  if (condition) {
    passed += 1;
    console.log(`PASS ${name}${detail ? ` - ${detail}` : ""}`);
  } else {
    failed += 1;
    console.log(`FAIL ${name}${detail ? ` - ${detail}` : ""}`);
  }
}

function raisesCode(fn, code) {
  try {
    fn();
  } catch (error) {
    return error instanceof OwenOutputError && error.code === code;
  }
  return false;
}

function tensor(dims, data) {
  return { dims, data };
}

function validResult() {
  return owenScoresFromProbabilities([0.2, 0.3, 0.5]);
}

// ---------------------------------------------------------------- class order
check("labels order is NSFL NSFW SFW", JSON.stringify(OWEN_LABELS) === JSON.stringify(["NSFL", "NSFW", "SFW"]));

// ---------------------------------------------------------- valid conversion
{
  const result = makeOwenResult({ probabilities: tensor([1, 3], [0.2, 0.3, 0.5]) });
  check("valid result model id", result.model_id === "owen-xs");
  check("valid result labels", JSON.stringify(result.labels) === JSON.stringify(["NSFL", "NSFW", "SFW"]));
  check("valid result probabilities", JSON.stringify(result.probabilities) === JSON.stringify([0.2, 0.3, 0.5]));
  check("valid result risk nsfw is P(NSFW)", Math.abs(result.risk_scores.nsfw - 0.3) < 1e-12);
  check("valid result risk nsfl is P(NSFL)", Math.abs(result.risk_scores.nsfl - 0.2) < 1e-12);
  check("valid result risk combined", Math.abs(result.risk_scores.nsfw_or_nsfl - 0.5) < 1e-12);
  check("valid result top label", result.top_label === "SFW");
  check("valid result sum", Math.abs(result.probability_sum - 1) < 1e-12);
  check("valid result is validated", validateNormalisedResult(result) === result);
  check("valid result has no NudeNet fields", !Object.hasOwn(result, "labels") || !Object.hasOwn(result.label_scores, "FEMALE_BREAST_EXPOSED"));
}
{
  const tie = owenScoresFromProbabilities([0.5, 0.5, 0]);
  check("tie keeps first label", tie.top_label === "NSFL");
  const nsfwTop = owenScoresFromProbabilities([0.1, 0.8, 0.1]);
  check("NSFW top label", nsfwTop.top_label === "NSFW");
  const float32 = makeOwenResult({ probabilities: tensor([1, 3], new Float32Array([0.2, 0.3, 0.5])) });
  check("typed array data accepted", float32.top_label === "SFW");
  const tiny = parseOwenOutput(tensor([1, 3], [-0.00005, 0.5, 0.50005]));
  check("tiny float32 overshoot is clipped", tiny.probabilities[0] === 0);
  check("tiny float32 overshoot sum stays 1", Math.abs(tiny.probabilities.reduce((a, b) => a + b, 0) - 1) < 1e-12);
}

// ------------------------------------------------------- malformed inference
check("null output map", raisesCode(() => parseOwenOutputs(null), "missing_output"));
check("missing output key", raisesCode(() => parseOwenOutputs({ logits: tensor([1, 3], [0.2, 0.3, 0.5]) }), "missing_output"));
check("extra output key", raisesCode(() => parseOwenOutputs({ probabilities: tensor([1, 3], [0.2, 0.3, 0.5]), extra: tensor([1, 3], [0, 0, 1]) }), "unexpected_outputs"));
check("missing tensor value", raisesCode(() => parseOwenOutputs({ probabilities: null }), "missing_output"));
check("null tensor", raisesCode(() => parseOwenOutput(null), "missing_output"));
check("non-object tensor", raisesCode(() => parseOwenOutput(5), "invalid_output"));
check("missing dims", raisesCode(() => parseOwenOutput({ data: [0.2, 0.3, 0.5] }), "wrong_shape"));
check("missing data", raisesCode(() => parseOwenOutput({ dims: [1, 3] }), "invalid_output"));
check("wrong shape [1,2]", raisesCode(() => parseOwenOutput(tensor([1, 2], [0.5, 0.5])), "wrong_shape"));
check("wrong shape [3]", raisesCode(() => parseOwenOutput(tensor([3], [0.2, 0.3, 0.5])), "wrong_shape"));
check("wrong shape [1,1,3]", raisesCode(() => parseOwenOutput(tensor([1, 1, 3], [0.2, 0.3, 0.5])), "wrong_shape"));
check("wrong shape non-integer dims", raisesCode(() => parseOwenOutput(tensor([1, 3.5], [0.2, 0.3, 0.5])), "wrong_shape"));
check("wrong data length", raisesCode(() => parseOwenOutput(tensor([1, 3], [0.2, 0.8])), "wrong_shape"));
check("string data", raisesCode(() => parseOwenOutput(tensor([1, 3], "abc")), "invalid_output"));
check("non-number value", raisesCode(() => parseOwenOutput(tensor([1, 3], ["0.2", 0.3, 0.5])), "invalid_type"));
check("NaN value", raisesCode(() => parseOwenOutput(tensor([1, 3], [NaN, 0.3, 0.5])), "non_finite"));
check("Infinity value", raisesCode(() => parseOwenOutput(tensor([1, 3], [Infinity, 0, 0])), "non_finite"));
check("negative infinity value", raisesCode(() => parseOwenOutput(tensor([1, 3], [-Infinity, 0, 0])), "non_finite"));
check("negative out of range", raisesCode(() => parseOwenOutput(tensor([1, 3], [-0.01, 0.5, 0.51])), "out_of_range"));
check("above one out of range", raisesCode(() => parseOwenOutput(tensor([1, 3], [1.01, -0.01, 0])), "out_of_range"));
check("sum too low", raisesCode(() => parseOwenOutput(tensor([1, 3], [0.2, 0.3, 0.4])), "invalid_sum"));
check("sum too high", raisesCode(() => parseOwenOutput(tensor([1, 3], [0.5, 0.5, 0.5])), "invalid_sum"));
check("probability vector wrong length", raisesCode(() => owenScoresFromProbabilities([0.5, 0.5]), "invalid_probabilities"));
check("probability vector not array", raisesCode(() => owenScoresFromProbabilities("abc"), "invalid_probabilities"));
check("probability vector NaN", raisesCode(() => owenScoresFromProbabilities([NaN, 0, 1]), "non_finite"));
check("probability vector out of range", raisesCode(() => owenScoresFromProbabilities([-0.1, 0.5, 0.6]), "out_of_range"));
check("probability vector bad sum", raisesCode(() => owenScoresFromProbabilities([0.2, 0.2, 0.2]), "invalid_sum"));

// -------------------------------------------------- malformed result objects
check("result null", raisesCode(() => validateNormalisedResult(null), "invalid_result"));
{
  const missing = validResult();
  delete missing.labels;
  check("result missing field", raisesCode(() => validateNormalisedResult(missing), "missing_field"));
}
check("result wrong model id", raisesCode(() => validateNormalisedResult({ ...validResult(), model_id: "other" }), "invalid_result"));
check("result wrong output kind", raisesCode(() => validateNormalisedResult({ ...validResult(), output_kind: "logits" }), "invalid_result"));
check("result wrong label order", raisesCode(() => validateNormalisedResult({ ...validResult(), labels: ["SFW", "NSFW", "NSFL"] }), "label_mismatch"));
check("result wrong label score", raisesCode(() => validateNormalisedResult({ ...validResult(), label_scores: { NSFL: 0.2, NSFW: 0.4, SFW: 0.4 } }), "score_mismatch"));
check("result wrong risk score", raisesCode(() => validateNormalisedResult({ ...validResult(), risk_scores: { nsfw: 0.4, nsfl: 0.2, nsfw_or_nsfl: 0.6 } }), "score_mismatch"));
check("result wrong top label", raisesCode(() => validateNormalisedResult({ ...validResult(), top_label: "NSFW" }), "top_label_mismatch"));
check("result wrong top probability", raisesCode(() => validateNormalisedResult({ ...validResult(), top_probability: 0.3 }), "top_probability_mismatch"));
check("result wrong sum record", raisesCode(() => validateNormalisedResult({ ...validResult(), probability_sum: 0.5 }), "invalid_sum"));

// --------------------------------------------------------------- determinism
{
  const a = makeOwenResult({ probabilities: tensor([1, 3], [0.11, 0.22, 0.67]) });
  const b = makeOwenResult({ probabilities: tensor([1, 3], [0.11, 0.22, 0.67]) });
  check("conversion is deterministic", JSON.stringify(a) === JSON.stringify(b));
}

console.log(`RESULT: ${failed ? "FAIL" : "PASS"} (${passed} PASS, ${failed} FAIL)`);
process.exit(failed ? 1 : 0);
