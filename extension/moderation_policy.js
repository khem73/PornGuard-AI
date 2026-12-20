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

export const MODERATION_POLICY_VERSION = "pornguard-moderation-policy/1";

export const MODERATION_DECISIONS = Object.freeze(["allow", "blur", "block", "uncertain"]);
export const MODERATION_CATEGORIES = Object.freeze(["ordinary", "suggestive", "explicit", "uncertain"]);

export const MODERATION_PROFILES = Object.freeze({
  balanced: Object.freeze({
    explicitThreshold: 0.5,
    suggestiveThreshold: 0.5,
    lowConfidenceThreshold: 0.25,
  }),
  strong: Object.freeze({
    explicitThreshold: 0.35,
    suggestiveThreshold: 0.35,
    lowConfidenceThreshold: 0.2,
  }),
});

export const SUGGESTIVE_ACTIONS = Object.freeze(["allow", "blur", "block"]);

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

// Interpret normalized evidence without inventing labels. Clothing, skin or
// ordinary affection remain ordinary unless the provider evidence itself is
// explicit or suggestive.
export function interpretEvidence(evidence) {
  const status = evidenceStatus(evidence);
  if (status !== "ok") {
    return { category: "uncertain", reason: "insufficient-evidence", score: null };
  }
  const category = evidence.category;
  if (category === "explicit" && isScore(evidence.explicitScore)) {
    return { category: "explicit", reason: "provider-explicit", score: evidence.explicitScore };
  }
  if (category === "suggestive" && isScore(evidence.suggestiveScore)) {
    return { category: "suggestive", reason: "provider-suggestive", score: evidence.suggestiveScore };
  }
  if (category === "safe") {
    return { category: "ordinary", reason: "provider-ordinary", score: Math.max(evidence.explicitScore || 0, evidence.suggestiveScore || 0) };
  }
  return { category: "uncertain", reason: "unknown-category", score: null };
}

export function moderate(evidence, options = {}) {
  const settings = isPlainRecord(options) ? options : {};
  const profileName = typeof settings.profile === "string" ? settings.profile : "balanced";
  const profile = profileFor(profileName);
  const explicitThreshold = isScore(settings.explicitThreshold) ? settings.explicitThreshold : profile.explicitThreshold;
  const suggestiveThreshold = isScore(settings.suggestiveThreshold) ? settings.suggestiveThreshold : profile.suggestiveThreshold;
  const lowConfidenceThreshold = isScore(settings.lowConfidenceThreshold) ? settings.lowConfidenceThreshold : profile.lowConfidenceThreshold;
  const suggestiveAction = SUGGESTIVE_ACTIONS.includes(settings.suggestiveAction) ? settings.suggestiveAction : "blur";
  const uncertainAction = settings.uncertainAction === "blur" ? "blur" : "uncertain";

  const provenance = isPlainRecord(evidence) && isPlainRecord(evidence.provenance) ? evidence.provenance : {};

  const invalid = !isPlainRecord(evidence) || evidenceStatus(evidence) !== "ok" && evidenceStatus(evidence) !== "unknown" && evidenceStatus(evidence) !== "unsupported" && evidenceStatus(evidence) !== "error";
  if (invalid) {
    return {
      decision: "uncertain",
      category: "uncertain",
      reasonCode: "invalid-evidence",
      moderationPolicyVersion: MODERATION_POLICY_VERSION,
      provider: isPlainRecord(evidence) ? evidence.provider : null,
      model: isPlainRecord(evidence) ? evidence.model : null,
      modelVersion: isPlainRecord(evidence) ? evidence.modelVersion : null,
      provenance,
    };
  }

  const status = evidenceStatus(evidence);
  if (status !== "ok") {
    return {
      decision: uncertainAction === "blur" ? "blur" : "uncertain",
      category: "uncertain",
      reasonCode: status === "error" ? "model-error" : "insufficient-evidence",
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
    if (!isScore(score) || score < explicitThreshold) {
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
    if (score < lowConfidenceThreshold) {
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
    if (!isScore(score) || score < suggestiveThreshold) {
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
    return {
      decision: suggestiveAction,
      category: "suggestive",
      reasonCode: suggestiveAction === "block" ? "suggestive-blocked" : suggestiveAction === "blur" ? "suggestive-blurred" : "suggestive-allowed",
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