// Versioned experimental policy mapping for NotSoSafety vision Nano.
// This stays separate from the shared generic policy in policy.js.

export const NOTSOSAFETY_PROVIDER_ID = "notsosafety-nano-experimental";
export const NOTSOSAFETY_POLICY_MAPPING_VERSION = "notsosafety-nano-experimental-policy-v1";
export const NOTSOSAFETY_SUGGESTIVE_THRESHOLD = 0.9313977360725403;
export const NOTSOSAFETY_VIOLENCE_THRESHOLD = 0.8652719855308533;
export const NOTSOSAFETY_PHOTO_CUT = 0.5;

export const NOTSOSAFETY_PROFILES = Object.freeze({
  gate: Object.freeze({
    photo: 0.09884938597679138,
    drawn: 0.8891733884811401,
  }),
  block: Object.freeze({
    photo: 0.42550554871559143,
    drawn: 0.9389947652816772,
  }),
  strict: Object.freeze({
    photo: 0.9139915108680725,
    drawn: 0.9747573137283325,
  }),
});

export const NOTSOSAFETY_SENSITIVITY_TO_PROFILE = Object.freeze({
  low: "strict",
  medium: "block",
  high: "gate",
});

function isScore(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

function round4(value) {
  return Math.round(value * 10000) / 10000;
}

export function notsosafetyIsPhoto(photoScore) {
  return isScore(photoScore) && photoScore >= NOTSOSAFETY_PHOTO_CUT;
}

export function notsosafetyExplicitThreshold(profile, photoScore) {
  const p = NOTSOSAFETY_PROFILES[profile] || NOTSOSAFETY_PROFILES.block;
  return notsosafetyIsPhoto(photoScore) ? p.photo : p.drawn;
}

export function notsosafetyVerdict(explicitScore, suggestiveScore, photoScore, sensitivity = "medium") {
  // A missing or invalid photo score is invalid input. It must never be
  // silently converted to zero, because zero changes the photo/drawn threshold
  // branch and can hide a missing evidence field.
  if (!isScore(explicitScore) || !isScore(suggestiveScore) || !isScore(photoScore)) {
    return { error: "invalid-score" };
  }
  const photo = photoScore;
  const profile = NOTSOSAFETY_SENSITIVITY_TO_PROFILE[sensitivity] || "block";
  const threshold = notsosafetyExplicitThreshold(profile, photo);
  let verdict = "safe";
  if (explicitScore >= threshold) verdict = "explicit";
  else if (suggestiveScore >= NOTSOSAFETY_SUGGESTIVE_THRESHOLD) verdict = "suggestive";
  const violence = false;
  return {
    verdict,
    score: round4(Math.max(explicitScore, suggestiveScore)),
    explicit_score: round4(explicitScore),
    suggestive_score: round4(suggestiveScore),
    sensitivity,
    profile,
    photoScore: round4(photo),
    isPhoto: notsosafetyIsPhoto(photo),
    threshold: round4(threshold),
    violenceFlagged: violence,
  };
}

export function createApprovedMapping(sensitivity = "medium") {
  const profile = NOTSOSAFETY_SENSITIVITY_TO_PROFILE[sensitivity] || "block";
  return {
    version: NOTSOSAFETY_POLICY_MAPPING_VERSION,
    profile,
    sensitivity,
    map(raw) {
      if (!raw || !Array.isArray(raw.scores) || !Array.isArray(raw.labels)) {
        throw new Error("invalid-raw");
      }
      const scores = raw.scores;
      const labels = raw.labels;
      if (scores.length !== labels.length) throw new Error("label-score-mismatch");
      const idx = (name) => labels.indexOf(name);
      const explicitIndex = idx("vision/sexual/explicit");
      const suggestiveIndex = idx("vision/sexual/suggestive");
      const photoIndex = idx("vision/medium/photo");
      if (explicitIndex < 0 || suggestiveIndex < 0 || photoIndex < 0) throw new Error("missing-label");
      const explicitScore = scores[explicitIndex];
      const suggestiveScore = scores[suggestiveIndex];
      const photoScore = scores[photoIndex];
      if (!isScore(explicitScore) || !isScore(suggestiveScore) || !isScore(photoScore)) throw new Error("invalid-score");
      const threshold = notsosafetyExplicitThreshold(profile, photoScore);
      let category = "safe";
      if (explicitScore >= threshold) category = "explicit";
      else if (suggestiveScore >= NOTSOSAFETY_SUGGESTIVE_THRESHOLD) category = "suggestive";
      return {
        category,
        explicitScore,
        suggestiveScore,
        score: Math.max(explicitScore, suggestiveScore),
        profile,
        photoScore,
        threshold,
      };
    },
  };
}

export function notsosafetyPhotoScoreFromEvidence(evidence) {
  if (!evidence || !Array.isArray(evidence.classes)) return null;
  const item = evidence.classes.find((c) => c && c.label === "vision/medium/photo");
  return item && isScore(item.score) ? item.score : null;
}