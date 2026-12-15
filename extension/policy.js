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

// One decision for both paths: a fresh scan and the remembered scores.
export function verdictFromScores(explicitScore, suggestiveScore, sensitivity = "medium") {
  const [explicitThreshold, suggestiveThreshold] =
    SENSITIVITY[sensitivity] || SENSITIVITY.medium;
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
  const best = new Map();
  for (const item of labels) {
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

  const { verdict, score } = verdictFromScores(explicitScore, suggestiveScore, sensitivity);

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
