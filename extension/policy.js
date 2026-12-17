// PornGuard AI policy: which labels count, the thresholds, and the verdict.
// Pure functions only: no browser API and no imports, so the same code runs
// under Bun in tools/policy_test.mjs and tools/parity_test.py.

export const EXPLICIT_CLASSES = new Set([
  "FEMALE_GENITALIA_EXPOSED",
  "MALE_GENITALIA_EXPOSED",
  "ANUS_EXPOSED",
  "FEMALE_BREAST_EXPOSED",
  "BUTTOCKS_EXPOSED",
]);

export const SUGGESTIVE_CLASSES = new Set([
  "FEMALE_GENITALIA_COVERED",
  "FEMALE_BREAST_COVERED",
  "BUTTOCKS_COVERED",
  "BELLY_EXPOSED",
]);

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

// Same rules as detector.Detector._score.
export function scoreVerdict(labels, sensitivity = "medium") {
  if (!Array.isArray(labels)) return { error: "invalid-labels" };

  const best = new Map();
  for (const item of labels) {
    if (!isPlainRecord(item) || typeof item.class !== "string" || item.class.length === 0) {
      return { error: "invalid-labels" };
    }
    if (!isScore(item.score)) return { error: "invalid-score" };
    if (!EXPLICIT_CLASSES.has(item.class) && !SUGGESTIVE_CLASSES.has(item.class)) continue;
    best.set(item.class, Math.max(best.get(item.class) || 0, item.score));
  }

  let explicitScore = 0;
  for (const name of EXPLICIT_CLASSES) {
    explicitScore = Math.max(explicitScore, best.get(name) || 0);
  }

  const coveredBreast = best.get("FEMALE_BREAST_COVERED") || 0;
  const coveredGenitalia = best.get("FEMALE_GENITALIA_COVERED") || 0;
  const belly = best.get("BELLY_EXPOSED") || 0;
  const suggested = Math.max(
    Math.min(coveredBreast, coveredGenitalia) * 1.2,
    coveredBreast * 0.85,
    belly * 0.9
  );
  const suggestiveScore = round4(Math.min(suggested, 1));

  const decision = verdictFromScores(explicitScore, suggestiveScore, sensitivity);
  if (decision.error) return decision;
  const { verdict, score } = decision;

  const reasons = [...best.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 4)
    .map(([name, value]) => `${name}=${value.toFixed(2)}`);

  return {
    verdict,
    score,
    explicit_score: round4(explicitScore),
    suggestive_score: suggestiveScore,
    sensitivity,
    reasons,
  };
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
