// Model-specific scoring adapter for OwenElliott/image-safety-classifier-xs.
// Research code only, NOT production and NOT shipped.
// It validates the raw Owen XS output and turns it into a named result.
// It does not choose thresholds and does not use the NudeNet detector schema.
// No network access is used by this module.

export const OWEN_MODEL_ID = "owen-xs";
export const OWEN_MODEL_SHA256 = "8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689";
export const OWEN_OUTPUT_NAME = "probabilities";
export const OWEN_LABELS = Object.freeze(["NSFL", "NSFW", "SFW"]);
export const OWEN_OUTPUT_SHAPE = Object.freeze([1, 3]);
// Float32 softmax output can sit a hair outside 0..1. Anything larger is a fault.
export const OWEN_PROBABILITY_TOLERANCE = 1e-4;
export const OWEN_SUM_TOLERANCE = 1e-3;
export const REQUIRED_RESULT_FIELDS = Object.freeze([
  "model_id",
  "output_kind",
  "labels",
  "probabilities",
  "label_scores",
  "risk_scores",
  "top_label",
  "top_probability",
  "probability_sum",
]);

export class OwenOutputError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = "OwenOutputError";
    this.code = code;
    this.message = message;
  }
}

function fail(code, message) {
  throw new OwenOutputError(code, message);
}

function isPlainObject(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function validateProbabilityVector(probabilities) {
  if (!Array.isArray(probabilities)) {
    fail("invalid_probabilities", "probabilities must be a numeric array");
  }
  if (probabilities.length !== OWEN_LABELS.length) {
    fail("invalid_probabilities", `expected 3 probabilities, got ${probabilities.length}`);
  }
  const cleaned = [];
  for (const value of probabilities) {
    if (typeof value !== "number") fail("invalid_type", "probability value is not a number");
    if (!Number.isFinite(value)) fail("non_finite", "probability contains NaN or Infinity");
    if (value < 0 || value > 1) fail("out_of_range", `probability outside 0..1: ${value}`);
    cleaned.push(value);
  }
  const total = cleaned.reduce((a, b) => a + b, 0);
  if (Math.abs(total - 1) > OWEN_SUM_TOLERANCE) {
    fail("invalid_sum", `probabilities must sum to 1, got ${total}`);
  }
  return cleaned;
}

export function parseOwenOutput(tensor) {
  if (tensor === null || tensor === undefined) fail("missing_output", "output tensor is missing");
  if (typeof tensor !== "object") fail("invalid_output", "output tensor is malformed");
  if (tensor.dims === null || tensor.dims === undefined) fail("wrong_shape", "output dims are missing");
  if (tensor.data === null || tensor.data === undefined) fail("invalid_output", "output data is missing");
  let dims;
  try {
    dims = Array.from(tensor.dims);
  } catch (error) {
    fail("wrong_shape", "output dims are not a shape");
  }
  if (
    dims.length !== 2 ||
    !Number.isInteger(dims[0]) ||
    !Number.isInteger(dims[1]) ||
    dims[0] !== 1 ||
    dims[1] !== 3
  ) {
    fail("wrong_shape", `output shape must be [1, 3], got ${JSON.stringify(dims)}`);
  }
  const data = tensor.data;
  if (typeof data === "string" || typeof data.length !== "number") {
    fail("invalid_output", "output data is not a sequence");
  }
  if (data.length !== OWEN_LABELS.length) {
    fail("wrong_shape", `output must have 3 values, got ${data.length}`);
  }
  const raw = [];
  for (let i = 0; i < OWEN_LABELS.length; i += 1) {
    const value = data[i];
    if (typeof value !== "number") fail("invalid_type", "output value is not a number");
    if (!Number.isFinite(value)) fail("non_finite", "output contains NaN or Infinity");
    if (value < -OWEN_PROBABILITY_TOLERANCE || value > 1 + OWEN_PROBABILITY_TOLERANCE) {
      fail("out_of_range", `probability output out of range: ${value}`);
    }
    raw.push(value);
  }
  const total = raw.reduce((a, b) => a + b, 0);
  if (Math.abs(total - 1) > OWEN_SUM_TOLERANCE) {
    fail("invalid_sum", `probability output must sum to 1, got ${total}`);
  }
  const clipped = raw.map((value) => Math.min(1, Math.max(0, value)));
  const clippedTotal = clipped.reduce((a, b) => a + b, 0);
  if (!Number.isFinite(clippedTotal) || clippedTotal <= 0) {
    fail("invalid_sum", "probability output normaliser is invalid");
  }
  return { dims, probabilities: clipped.map((value) => value / clippedTotal) };
}

export function owenScoresFromProbabilities(probabilities) {
  const cleaned = validateProbabilityVector(probabilities);
  const scores = {};
  for (let i = 0; i < OWEN_LABELS.length; i += 1) scores[OWEN_LABELS[i]] = cleaned[i];
  let topIndex = 0;
  for (let i = 1; i < cleaned.length; i += 1) {
    if (cleaned[i] > cleaned[topIndex]) topIndex = i;
  }
  return {
    model_id: OWEN_MODEL_ID,
    output_kind: "probabilities",
    labels: [...OWEN_LABELS],
    probabilities: [...cleaned],
    label_scores: scores,
    risk_scores: {
      nsfw: cleaned[1],
      nsfl: cleaned[0],
      nsfw_or_nsfl: cleaned[1] + cleaned[0],
    },
    top_label: OWEN_LABELS[topIndex],
    top_probability: cleaned[topIndex],
    probability_sum: cleaned.reduce((a, b) => a + b, 0),
  };
}

export function parseOwenOutputs(outputMap) {
  if (!isPlainObject(outputMap)) fail("missing_output", "inference results are missing or not a map");
  const keys = Object.keys(outputMap);
  if (!Object.hasOwn(outputMap, OWEN_OUTPUT_NAME)) {
    fail("missing_output", `missing output named ${OWEN_OUTPUT_NAME}`);
  }
  if (keys.length !== 1) fail("unexpected_outputs", "model must return exactly one output");
  const tensor = outputMap[OWEN_OUTPUT_NAME];
  if (tensor === null || tensor === undefined) fail("missing_output", "output tensor is missing");
  const parsed = parseOwenOutput(tensor);
  return owenScoresFromProbabilities(parsed.probabilities);
}

export function validateNormalisedResult(result) {
  if (!isPlainObject(result)) fail("invalid_result", "normalised result must be an object");
  for (const field of REQUIRED_RESULT_FIELDS) {
    if (!Object.hasOwn(result, field)) fail("missing_field", `normalised result is missing ${field}`);
  }
  if (result.model_id !== OWEN_MODEL_ID) fail("invalid_result", "model_id does not match owen-xs");
  if (result.output_kind !== "probabilities") fail("invalid_result", "output_kind must be probabilities");
  if (
    !Array.isArray(result.labels) ||
    result.labels.length !== OWEN_LABELS.length ||
    result.labels.some((label, index) => label !== OWEN_LABELS[index])
  ) {
    fail("label_mismatch", "labels must be NSFL, NSFW, SFW in order");
  }
  const probabilities = validateProbabilityVector(result.probabilities);
  if (!isPlainObject(result.label_scores)) fail("score_mismatch", "label_scores must be an object");
  const scoreKeys = Object.keys(result.label_scores);
  if (scoreKeys.length !== OWEN_LABELS.length || scoreKeys.some((key) => !OWEN_LABELS.includes(key))) {
    fail("score_mismatch", "label_scores keys do not match the three labels");
  }
  for (let i = 0; i < OWEN_LABELS.length; i += 1) {
    const label = OWEN_LABELS[i];
    const value = result.label_scores[label];
    if (typeof value !== "number" || !Number.isFinite(value)) {
      fail("score_mismatch", `label score is invalid: ${label}`);
    }
    if (Math.abs(value - probabilities[i]) > 1e-9) {
      fail("score_mismatch", `label score does not match probability: ${label}`);
    }
  }
  const expectedRisk = {
    nsfw: probabilities[1],
    nsfl: probabilities[0],
    nsfw_or_nsfl: probabilities[1] + probabilities[0],
  };
  if (!isPlainObject(result.risk_scores)) fail("score_mismatch", "risk_scores must be an object");
  const riskKeys = Object.keys(result.risk_scores);
  const wantedRiskKeys = Object.keys(expectedRisk);
  if (riskKeys.length !== wantedRiskKeys.length || riskKeys.some((key) => !wantedRiskKeys.includes(key))) {
    fail("score_mismatch", "risk_scores keys do not match the model contract");
  }
  for (const key of wantedRiskKeys) {
    const value = result.risk_scores[key];
    if (typeof value !== "number" || !Number.isFinite(value)) {
      fail("score_mismatch", `risk score is invalid: ${key}`);
    }
    if (value < -OWEN_PROBABILITY_TOLERANCE || value > 1 + OWEN_PROBABILITY_TOLERANCE) {
      fail("out_of_range", `risk score outside 0..1: ${key}`);
    }
    if (Math.abs(value - expectedRisk[key]) > 1e-9) {
      fail("score_mismatch", `risk score does not match probabilities: ${key}`);
    }
  }
  let topIndex = 0;
  for (let i = 1; i < probabilities.length; i += 1) {
    if (probabilities[i] > probabilities[topIndex]) topIndex = i;
  }
  if (result.top_label !== OWEN_LABELS[topIndex]) {
    fail("top_label_mismatch", "top_label does not match probabilities");
  }
  if (typeof result.top_probability !== "number" || !Number.isFinite(result.top_probability)) {
    fail("top_probability_mismatch", "top_probability is not a finite number");
  }
  if (Math.abs(result.top_probability - probabilities[topIndex]) > 1e-9) {
    fail("top_probability_mismatch", "top_probability does not match probabilities");
  }
  if (typeof result.probability_sum !== "number" || !Number.isFinite(result.probability_sum)) {
    fail("invalid_sum", "probability_sum is not a finite number");
  }
  const total = probabilities.reduce((a, b) => a + b, 0);
  if (Math.abs(result.probability_sum - total) > 1e-6) {
    fail("invalid_sum", "probability_sum does not match probabilities");
  }
  return result;
}

export function makeOwenResult(outputMap) {
  return validateNormalisedResult(parseOwenOutputs(outputMap));
}
