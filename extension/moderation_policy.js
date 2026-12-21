// Context-aware moderation policy for PornGuard AI.
//
// This module is provider-independent. It does not invent model labels. It
// converts normalized evidence into a moderation decision: allow, blur, block
// or uncertain. Every decision carries a reason code and provenance.
//
// Taxonomy:
// A = ordinary / allowed
// B = suggestive / soft
// C = explicit adult
// D = uncertain / insufficient evidence

import { EVIDENCE_STATUSES } from "./evidence.js";

export const MODERATION_POLICY_VERSION = "pornguard-moderation-policy/2";

export const MODERATION_DECISIONS = Object.freeze(["allow", "blur", "block", "uncertain"]);
export const MODERATION_CATEGORIES = Object.freeze(["ordinary", "suggestive", "explicit", "uncertain"]);

// Moderation profiles. Thresholds here are demonstration defaults only and are
// not validated production thresholds. Provider-specific thresholds must be
// supplied by the caller when available.
export const MODERATION_PROFILES = Object.freeze({
  balanced: Object.freeze({
    explicitThreshold: 0.5,
    suggestiveThreshold: 0.5,
    lowConfidenceThreshold: 0.25,
    defaultSuggestiveAction: "blur",
    defaultUncertainAction: "uncertain",
  }),
  strong: Object.freeze({
    explicitThreshold: 0.5,
    suggestiveThreshold: 0.5,
    lowConfidenceThreshold: 0.25,
    defaultSuggestiveAction: "block",
    defaultUncertainAction: "uncertain",
  }),
  more_protective: Object.freeze({
    explicitThreshold: 0.5,
    suggestiveThreshold: 0.5,
    lowConfidenceThreshold: 0.25,
    defaultSuggestiveAction: "block",
    defaultUncertainAction: "blur",
  }),
  custom: Object.freeze({
    explicitThreshold: 0.5,
    suggestiveThreshold: 0.5,
    lowConfidenceThreshold: 0.25,
    defaultSuggestiveAction: "blur",
    defaultUncertainAction: "uncertain",
  }),
});

export const SUGGESTIVE_ACTIONS = Object.freeze(["allow", "blur", "block"]);
export const UNCERTAIN_ACTIONS = Object.freeze(["uncertain", "blur"]);
export const MODERATION_PROFILES_NAMES = Object.freeze(["balanced", "strong", "more_protective", "custom"]);
export const CANONICAL_PROTECTION_PROFILES = Object.freeze(["balanced", "more_protective", "custom"]);
export const PROFILE_ALIASES = Object.freeze({ balanced: "balanced", strong: "more_protective", more_protective: "more_protective", custom: "custom" });
export function canonicalProtectionProfile(name) {
  if (typeof name !== "string") return null;
  return Object.hasOwn(PROFILE_ALIASES, name) ? PROFILE_ALIASES[name] : null;
}

export const MODERATION_SETTINGS_DEFAULTS = Object.freeze({
  moderationProfile: "balanced",
  moderationSuggestiveAction: "blur",
  moderationUncertainAction: "uncertain",
});

function isScore(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

function isPlainRecord(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function profileFor(name) {
  if (Object.hasOwn(MODERATION_PROFILES, name)) return MODERATION_PROFILES[name];
  return MODERATION_PROFILES.balanced;
}

function evidenceStatus(evidence) {
  if (!isPlainRecord(evidence)) return "invalid";
  if (typeof evidence.status !== "string") return "invalid";
  return evidence.status;
}

const KNOWN_STATUSES = new Set(["ok", "unknown", "unsupported", "error"]);

export function normalizeModerationSettings(input) {
  const source = isPlainRecord(input) ? input : {};
  let profile = typeof source.profile === "string" ? source.profile : source.moderationProfile;
  if (typeof profile !== "string") profile = "balanced";
  else if (!MODERATION_PROFILES_NAMES.includes(profile)) profile = "more_protective";
  const profileDefaults = profileFor(profile);

  let suggestiveAction = source.suggestiveAction !== undefined ? source.suggestiveAction : source.moderationSuggestiveAction;
  if (!SUGGESTIVE_ACTIONS.includes(suggestiveAction)) suggestiveAction = profileDefaults.defaultSuggestiveAction;

  let uncertainAction = source.uncertainAction !== undefined ? source.uncertainAction : source.moderationUncertainAction;
  if (!UNCERTAIN_ACTIONS.includes(uncertainAction)) uncertainAction = profileDefaults.defaultUncertainAction;

  // Thresholds: accept finite 0..1 overrides, else profile default.
  let explicitThreshold = source.explicitThreshold;
  if (!isScore(explicitThreshold)) explicitThreshold = profileDefaults.explicitThreshold;
  let suggestiveThreshold = source.suggestiveThreshold;
  if (!isScore(suggestiveThreshold)) suggestiveThreshold = profileDefaults.suggestiveThreshold;
  let lowConfidenceThreshold = source.lowConfidenceThreshold;
  if (!isScore(lowConfidenceThreshold)) lowConfidenceThreshold = profileDefaults.lowConfidenceThreshold;

  return {
    profile,
    moderationProfile: profile,
    suggestiveAction,
    moderationSuggestiveAction: suggestiveAction,
    uncertainAction,
    moderationUncertainAction: uncertainAction,
    explicitThreshold,
    suggestiveThreshold,
    lowConfidenceThreshold,
    forceUncertain: source.forceUncertain === true,
  };
}

export function validateModerationSettings(input) {
  if (!isPlainRecord(input)) return { ok: false, errors: ["invalid-settings"] };
  const errors = [];
  if (input.profile !== undefined && input.moderationProfile !== undefined) {
    // both allowed
  }
  const profile = input.profile !== undefined ? input.profile : input.moderationProfile;
  if (profile !== undefined && (typeof profile !== "string" || !MODERATION_PROFILES_NAMES.includes(profile))) errors.push("invalid-profile");
  const sa = input.suggestiveAction !== undefined ? input.suggestiveAction : input.moderationSuggestiveAction;
  if (sa !== undefined && !SUGGESTIVE_ACTIONS.includes(sa)) errors.push("invalid-suggestive-action");
  const ua = input.uncertainAction !== undefined ? input.uncertainAction : input.moderationUncertainAction;
  if (ua !== undefined && !UNCERTAIN_ACTIONS.includes(ua)) errors.push("invalid-uncertain-action");
  for (const key of ["explicitThreshold", "suggestiveThreshold", "lowConfidenceThreshold"]) {
    if (input[key] !== undefined && !isScore(input[key])) errors.push(`invalid-${key}`);
  }
  return { ok: errors.length === 0, errors };
}

// Interpret normalized evidence without inventing labels. Clothing, skin or
// ordinary affection remain ordinary unless the provider evidence itself is
// explicit or suggestive.
export function interpretEvidence(evidence) {
  const status = evidenceStatus(evidence);
  if (status !== "ok") {
    return { category: "uncertain", reason: "insufficient-evidence", score: null };
  }
  if (!isPlainRecord(evidence)) {
    return { category: "uncertain", reason: "insufficient-evidence", score: null };
  }
  const category = evidence.category;
  const eScore = isScore(evidence.explicitScore) ? evidence.explicitScore : null;
  const sScore = isScore(evidence.suggestiveScore) ? evidence.suggestiveScore : null;

  // Contradictory category/score combinations must not become ordinary allow.
  if (category === "safe") {
    if (eScore !== null && eScore >= 0.5) {
      return { category: "uncertain", reason: "contradictory-category-score", score: eScore };
    }
    if (sScore !== null && sScore >= 0.5) {
      return { category: "uncertain", reason: "contradictory-category-score", score: sScore };
    }
    const e = eScore !== null ? eScore : 0;
    const s = sScore !== null ? sScore : 0;
    return { category: "ordinary", reason: "provider-ordinary", score: Math.max(e, s) };
  }
  if (category === "explicit") {
    if (!isScore(evidence.explicitScore)) {
      return { category: "uncertain", reason: "missing-explicit-score", score: null };
    }
    // If suggestive score exceeds explicit score, evidence is contradictory.
    if (sScore !== null && sScore > eScore) {
      return { category: "uncertain", reason: "contradictory-category-score", score: eScore };
    }
    return { category: "explicit", reason: "provider-explicit", score: evidence.explicitScore };
  }
  if (category === "suggestive") {
    if (!isScore(evidence.suggestiveScore)) {
      return { category: "uncertain", reason: "missing-suggestive-score", score: null };
    }
    // If explicit score exceeds suggestive score, evidence is contradictory.
    if (eScore !== null && eScore > sScore) {
      return { category: "uncertain", reason: "contradictory-category-score", score: sScore };
    }
    return { category: "suggestive", reason: "provider-suggestive", score: evidence.suggestiveScore };
  }
  return { category: "uncertain", reason: "unknown-category", score: null };
}

function buildResult(base, decision, category, reasonCode, evidence, provenance) {
  return {
    decision,
    category,
    reasonCode,
    moderationPolicyVersion: MODERATION_POLICY_VERSION,
    provider: isPlainRecord(evidence) ? evidence.provider : null,
    model: isPlainRecord(evidence) ? evidence.model : null,
    modelVersion: isPlainRecord(evidence) ? evidence.modelVersion : null,
    provenance: isPlainRecord(provenance) ? provenance : {},
    ...base,
  };
}

export function moderate(evidence, options = {}) {
  const settings = normalizeModerationSettings(options);
  const provenance = isPlainRecord(evidence) && isPlainRecord(evidence.provenance) ? evidence.provenance : {};

  // Invalid evidence object.
  if (!isPlainRecord(evidence)) {
    return {
      decision: "uncertain",
      category: "uncertain",
      reasonCode: "invalid-evidence",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: null,
      model: null,
      modelVersion: null,
      provenance: {},
    };
  }

  const status = evidenceStatus(evidence);
  if (!KNOWN_STATUSES.has(status)) {
    return {
      decision: "uncertain",
      category: "uncertain",
      reasonCode: "invalid-evidence",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  if (status !== "ok") {
    const decision = settings.uncertainAction === "blur" ? "blur" : "uncertain";
    return {
      decision,
      category: "uncertain",
      reasonCode: status === "error" ? "model-error" : "insufficient-evidence",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  // ok status: validate scores present.
  if (!isScore(evidence.explicitScore) || !isScore(evidence.suggestiveScore)) {
    return {
      decision: "uncertain",
      category: "uncertain",
      reasonCode: "invalid-score",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  if (settings.forceUncertain === true) {
    return {
      decision: settings.uncertainAction === "blur" ? "blur" : "uncertain",
      category: "uncertain",
      reasonCode: "model-disagreement",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  const interpreted = interpretEvidence(evidence);

  if (interpreted.category === "ordinary") {
    return {
      decision: "allow",
      category: "ordinary",
      reasonCode: "ordinary-content",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  if (interpreted.category === "explicit") {
    const score = interpreted.score;
    if (!isScore(score) || score < settings.explicitThreshold || score < settings.lowConfidenceThreshold) {
      return {
        decision: "uncertain",
        category: "uncertain",
        reasonCode: "low-confidence-explicit",
        moderationPolicyVersion: MODERATION_POLICY_VERSION,
        provider: evidence.provider,
        model: evidence.model,
        modelVersion: evidence.modelVersion,
        provenance,
      };
    }
    return {
      decision: "block",
      category: "explicit",
      reasonCode: "explicit-content",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  if (interpreted.category === "suggestive") {
    const score = interpreted.score;
    if (!isScore(score) || score < settings.suggestiveThreshold) {
      return {
        decision: "allow",
        category: "ordinary",
        reasonCode: "below-suggestive-threshold",
        moderationPolicyVersion: MODERATION_POLICY_VERSION,
        provider: evidence.provider,
        model: evidence.model,
        modelVersion: evidence.modelVersion,
        provenance,
      };
    }
    const action = settings.suggestiveAction;
    return {
      decision: action,
      category: "suggestive",
      reasonCode: action === "block" ? "suggestive-blocked" : action === "blur" ? "suggestive-blurred" : "suggestive-allowed",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: evidence.provider,
      model: evidence.model,
      modelVersion: evidence.modelVersion,
      provenance,
    };
  }

  return {
    decision: "uncertain",
    category: "uncertain",
    reasonCode: "insufficient-evidence",
    moderationPolicyVersion: MODERATION_POLICY_VERSION,
    provider: evidence.provider,
    model: evidence.model,
    modelVersion: evidence.modelVersion,
    provenance,
  };
}
