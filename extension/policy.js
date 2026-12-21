// PornGuard AI shared policy: thresholds and the verdict.
// Pure functions only: no browser API, no model-specific labels. The only
// import is the model-neutral evidence schema.
//
// Sensitivity -> [explicit threshold, suggestive threshold].
import { validateEvidence } from "./evidence.js";
import { moderate, MODERATION_POLICY_VERSION as MPV, MODERATION_PROFILES_NAMES } from "./moderation_policy.js";
import { fuseModeration, CONTEXT_FUSION_VERSION } from "./context_fusion.js";
import {
  NOTSOSAFETY_PROVIDER_ID,
  notsosafetyVerdict,
  notsosafetyPhotoScoreFromEvidence,
} from "./notsosafety_policy.js";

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

// Normalized evidence -> shared verdict. Unknown, unsupported and error
// evidence stay errors and never become a safe picture. The context-aware
// moderation policy is the authoritative decision layer for the experimental
// AI pipeline; its decision is mapped to the legacy verdict vocabulary:
// allow -> safe, blur -> suggestive, block -> explicit, uncertain -> uncertain.
export function verdictFromEvidence(evidence, sensitivity = "medium", moderationOptions = {}) {
  const invalid = validateEvidence(evidence);
  if (invalid) return { error: "invalid-evidence", reason: invalid };
  if (evidence.status === "error") {
    return { error: evidence.error || "evidence-error" };
  }
  if (evidence.status === "unknown") return { error: "unknown-evidence" };
  if (evidence.status === "unsupported") return { error: "unsupported-evidence" };

  // Provider-specific thresholds for NotSoSafety (kept separate from generic).
  const opts = { ...(moderationOptions || {}) };
  if (evidence.provider === NOTSOSAFETY_PROVIDER_ID) {
    const photoScore = notsosafetyPhotoScoreFromEvidence(evidence);
    const legacy = notsosafetyVerdict(evidence.explicitScore, evidence.suggestiveScore, photoScore, sensitivity);
    if (legacy.error) return { error: "invalid-evidence" };
    if (legacy.verdict !== evidence.category) return { error: "inconsistent-evidence" };
    if (!Object.hasOwn(opts, "explicitThreshold") && typeof evidence.provenance?.explicitThreshold === "number") {
      opts.explicitThreshold = evidence.provenance.explicitThreshold;
    }
    if (!Object.hasOwn(opts, "suggestiveThreshold")) {
      opts.suggestiveThreshold = 0.9313977360725403;
    }
  } else {
    // Non-NotSoSafety providers use sensitivity thresholds as the evidence base.
    const [et, st] = (typeof SENSITIVITY?.[sensitivity] !== "undefined") ? SENSITIVITY[sensitivity] : SENSITIVITY.medium;
    if (!Object.hasOwn(opts, "explicitThreshold")) opts.explicitThreshold = et;
    if (!Object.hasOwn(opts, "suggestiveThreshold")) opts.suggestiveThreshold = st;
  }

  if (!Object.hasOwn(opts, "profile")) {
    const requestedProfile = moderationOptions.moderationProfile || "balanced";
    opts.profile = MODERATION_PROFILES_NAMES.includes(requestedProfile)
      ? requestedProfile
      : "more_protective";
  }
  if (!Object.hasOwn(opts, "suggestiveAction")) opts.suggestiveAction = moderationOptions.moderationSuggestiveAction || moderationOptions.suggestiveAction || undefined;
  if (!Object.hasOwn(opts, "uncertainAction")) opts.uncertainAction = moderationOptions.moderationUncertainAction || moderationOptions.uncertainAction || undefined;
  if (!Object.hasOwn(opts, "forceUncertain")) opts.forceUncertain = moderationOptions.forceUncertain === true || moderationOptions.moderationForceUncertain === true;

  const context = (moderationOptions && moderationOptions.context) ? moderationOptions.context : (opts && opts.context);
  const mod = fuseModeration(evidence, context, opts);

  // Map moderation decision to legacy verdict.
  const decisionToVerdict = { allow: "safe", blur: "suggestive", block: "explicit", uncertain: "uncertain" };
  const verdict = decisionToVerdict[mod.decision] || "uncertain";

  // Consistency: explicit evidence must not be downgraded to safe by policy.
  if (evidence.category === "explicit" && verdict === "safe") {
    return { error: "inconsistent-evidence" };
  }

  return {
    verdict,
    score: isScore(evidence.explicitScore) ? round4(Math.max(evidence.explicitScore, evidence.suggestiveScore)) : 0,
    explicit_score: evidence.explicitScore,
    suggestive_score: evidence.suggestiveScore,
    sensitivity,
    reasons: [mod.reasonCode],
    provider: evidence.provider,
    model: evidence.model,
    modelVersion: evidence.modelVersion,
    evidenceSchema: evidence.schema,
    moderationDecision: mod.decision,
    moderationReasonCode: mod.reasonCode,
    moderationPolicyVersion: mod.moderationPolicyVersion,
    moderationCategory: mod.category,
    contextAvailable: mod.contextAvailable,
    contextQuality: mod.contextQuality,
    contextContribution: mod.contextContribution,
    contextReasonCode: mod.contextReasonCode,
    contextFusionVersion: CONTEXT_FUSION_VERSION,
  };
}

// A fresh model answer must have real scores that agree with its verdict.
// Otherwise the caller gets an error, which the page retries; it is never a
// safe picture. When evidence is present it must also pass the evidence
// schema and agree with the answer.
export function validateFreshResult(result, sensitivity = "medium") {
  if (!result || typeof result !== "object" || Array.isArray(result)) {
    return { error: "ai-unavailable" };
  }
  if (result.error) return result;
  if (result.evidence !== undefined) {
    const fromEvidence = verdictFromEvidence(result.evidence, sensitivity);
    if (fromEvidence.error) return fromEvidence;
    if (!isScore(result.explicit_score) || !isScore(result.suggestive_score)) {
      return { error: "invalid-score" };
    }
    if (result.verdict !== "explicit" && result.verdict !== "suggestive" && result.verdict !== "safe") {
      return { error: "invalid-verdict" };
    }
    if (fromEvidence.verdict !== result.verdict) return { error: "invalid-verdict" };
    return null;
  }
  let checked;
  if (result && result.evidence && result.evidence.provider === NOTSOSAFETY_PROVIDER_ID) {
    const photoScore = typeof result.photo_score === "number"
      ? result.photo_score
      : notsosafetyPhotoScoreFromEvidence(result.evidence);
    checked = notsosafetyVerdict(result.explicit_score, result.suggestive_score, photoScore, sensitivity);
  } else {
    checked = verdictFromScores(result.explicit_score, result.suggestive_score, sensitivity);
  }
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
//
// expected (optional): { schemaVersion, provider, model, modelVersion, maxAgeMs }
// When given, a record must match the current model and schema. An old record
// from another provider is rejected and rescanned; it is never reinterpreted.
export function rememberedVerdict(entry, sensitivity = "medium", expected = null, moderationOptions = {}) {
  if (!isPlainRecord(entry)) return { error: "invalid-record" };

  if (expected !== null && expected !== undefined) {
    if (!isPlainRecord(expected)) return { error: "invalid-record" };
    if (expected.schemaVersion !== undefined && entry.schemaVersion !== expected.schemaVersion) {
      return { error: "invalid-record" };
    }
    if (expected.provider !== undefined && entry.provider !== expected.provider) {
      return { error: "invalid-record" };
    }
    if (expected.model !== undefined && entry.model !== expected.model) {
      return { error: "invalid-record" };
    }
    if (expected.modelVersion !== undefined && entry.modelVersion !== expected.modelVersion) {
      return { error: "invalid-record" };
    }
    if (expected.maxAgeMs !== undefined) {
      const ts = entry.ts;
      if (typeof ts !== "number" || !Number.isFinite(ts) || ts <= 0) return { error: "invalid-record" };
      const age = Date.now() - ts;
      if (age > expected.maxAgeMs) return { error: "invalid-record" };
      if (age < -60000) return { error: "invalid-record" };
    }
  }

  const requestedProfile =
    moderationOptions && (moderationOptions.moderationProfile || moderationOptions.profile);
  if (requestedProfile && entry.moderationProfile !== requestedProfile) {
    return { error: "invalid-record" };
  }

  const explicit = entry.explicit_score;
  const suggestive = entry.suggestive_score;
  if (!isScore(explicit) || !isScore(suggestive)) return { error: "invalid-record" };
  if (entry.verdict !== "explicit" && entry.verdict !== "suggestive") {
    return { error: "invalid-record" };
  }

  let decision;
  if (entry.provider === NOTSOSAFETY_PROVIDER_ID) {
    const photoScore = typeof entry.photo_score === "number" ? entry.photo_score : null;
    decision = notsosafetyVerdict(explicit, suggestive, photoScore, sensitivity);
  } else {
    decision = verdictFromScores(explicit, suggestive, sensitivity);
  }
  if (decision.error) return { error: "invalid-record" };
  // A stored verdict must still equal the decision for the current
  // thresholds. A mismatch means the record is stale for this policy, so
  // reject it and rescan instead of silently changing the outcome.
  if (decision.verdict !== entry.verdict) return { error: "invalid-record" };

  return {
    verdict: decision.verdict,
    score: decision.score,
    explicit_score: explicit,
    suggestive_score: suggestive,
    sensitivity,
    reasons: [],
    memory: true,
    provider: entry.provider,
    model: entry.model,
    modelVersion: entry.modelVersion,
    evidenceSchema: entry.schemaVersion,
  };
}
