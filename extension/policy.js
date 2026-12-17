// PornGuard AI policy: which labels count, the thresholds, and the verdict.
// Pure functions only: no browser API and no imports, so the same code runs
// under Bun in tools/policy_test.mjs and tools/parity_test.py.

// Sensitivity -> [explicit threshold, suggestive threshold].
export const SENSITIVITY = {
  low: [0.45, 0.75],
  medium: [0.3, 0.6],
  high: [0.18, 0.45],
};

const round4 = (value) => Math.round(value * 10000) / 10000;

function isPlainRecord(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

// Scores come from the model as numbers in the range 0..1. Anything else is
// invalid input, not a low score. A string, null, NaN or Infinity must not be
// changed to zero, because zero would look like a clean picture.
export function isScore(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

function thresholdsFor(sensitivity) {
  return Object.hasOwn(SENSITIVITY, sensitivity) ? SENSITIVITY[sensitivity] : SENSITIVITY.medium;
}

// One decision for both paths: a fresh scan and the remembered scores.
export function verdictFromScores(explicitScore, suggestiveScore, sensitivity = "medium") {
  if (!isScore(explicitScore) || !isScore(suggestiveScore)) {
    return { error: "invalid-score" };
  }
  const [explicitThreshold, suggestiveThreshold] = thresholdsFor(sensitivity);
  if (explicitScore >= explicitThreshold) {
    return { verdict: "explicit", score: round4(explicitScore) };
  }
  if (suggestiveScore >= suggestiveThreshold) {
    return { verdict: "suggestive", score: round4(suggestiveScore) };
  }
  return { verdict: "safe", score: round4(Math.max(explicitScore, suggestiveScore)) };
}

// A fresh model answer must have real scores that agree with its verdict.
// Otherwise the caller gets an error, which the page retries; it is never a
// safe picture.
export function validateFreshResult(result, sensitivity = "medium") {
  if (!result || typeof result !== "object") return { error: "ai-unavailable" };
  if (result.error) return result;
  const checked = verdictFromScores(result.explicit_score, result.suggestive_score, sensitivity);
  if (checked.error) return checked;
  if (result.verdict !== "explicit" && result.verdict !== "suggestive" && result.verdict !== "safe") {
    return { error: "invalid-verdict" };
  }
  if (checked.verdict !== result.verdict) return { error: "invalid-verdict" };
  return null;
}

// A remembered record must be a complete, valid record. An invalid record is
// rejected so the caller can ask for a fresh scan; it is never treated as zero
// or as a safe picture.
export function rememberedVerdict(entry, sensitivity = "medium") {
  if (!isPlainRecord(entry)) return { error: "invalid-record" };

  const explicit = entry.explicit_score;
  const suggestive = entry.suggestive_score;
  if (!isScore(explicit) || !isScore(suggestive)) return { error: "invalid-record" };
  if (entry.verdict !== "explicit" && entry.verdict !== "suggestive") {
    return { error: "invalid-record" };
  }

  const decision = verdictFromScores(explicit, suggestive, sensitivity);
  if (decision.error) return { error: "invalid-record" };

  return {
    verdict: decision.verdict,
    score: decision.score,
    explicit_score: explicit,
    suggestive_score: suggestive,
    sensitivity,
    reasons: [],
    memory: true,
  };
}
