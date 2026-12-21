// Local context intelligence and conservative evidence fusion.
//
// This module never sends data off the device. It combines visual model
// evidence with a minimal, ephemeral page-context snapshot. Image model scores
// stay separate from context signals: context can only soften borderline
// suggestive cases under strict conditions, and can never downgrade strong
// explicit visual evidence.

import { moderate, MODERATION_POLICY_VERSION } from "./moderation_policy.js";

export const CONTEXT_FUSION_VERSION = "pornguard-context-fusion/1";

export const CONTEXT_QUALITIES = Object.freeze(["none", "low", "medium", "high"]);

function isPlainRecord(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function clampQuality(q) {
  return CONTEXT_QUALITIES.includes(q) ? q : "none";
}

export function normalizeContext(input) {
  const source = isPlainRecord(input) ? input : {};
  const available = source.available === true;
  const quality = available ? clampQuality(source.quality) : "none";
  const signals = isPlainRecord(source.signals) ? source.signals : {};
  const keywords = isPlainRecord(source.keywords) ? source.keywords : {};
  const adultKeywordCount = Number.isInteger(keywords.adult) && keywords.adult >= 0 ? keywords.adult : 0;
  const ordinaryKeywordCount = Number.isInteger(keywords.ordinary) && keywords.ordinary >= 0 ? keywords.ordinary : 0;
  const domainCategory = typeof source.domainCategory === "string" ? source.domainCategory : (typeof signals.domainCategory === "string" ? signals.domainCategory : "unknown");
  return {
    available,
    quality,
    source: typeof source.source === "string" ? source.source : "none",
    signals: {
      altText: typeof signals.altText === "string" ? signals.altText : null,
      ariaLabel: typeof signals.ariaLabel === "string" ? signals.ariaLabel : null,
      caption: typeof signals.caption === "string" ? signals.caption : null,
      heading: typeof signals.heading === "string" ? signals.heading : null,
      pageTitle: typeof signals.pageTitle === "string" ? signals.pageTitle : null,
      hostname: typeof signals.hostname === "string" ? signals.hostname : null,
      path: typeof signals.path === "string" ? signals.path : null,
    },
    keywords: { adult: adultKeywordCount, ordinary: ordinaryKeywordCount },
    domainCategory,
    // Ephemeral only: callers must not persist this.
    ephemeral: true,
  };
}

// Decide whether context is "ordinary" enough to soften a borderline case.
function contextIsOrdinary(ctx) {
  if (!ctx.available || ctx.quality === "none" || ctx.quality === "low") return false;
  if (ctx.keywords.adult > 0) return false;
  // Domain category alone cannot make an image ordinary, but an explicit adult
  // domain keeps the conservative (non-softening) path.
  if (ctx.domainCategory === "adult") return false;
  return true;
}

// Conservative fusion. Returns a moderation result shaped like moderate().
export function fuseModeration(evidence, context, settings) {
  const ctx = normalizeContext(context);
  const base = moderate(evidence, settings || {});

  // Preserve base result fields.
  const result = { ...base };
  result.fusionVersion = CONTEXT_FUSION_VERSION;
  result.contextAvailable = ctx.available;
  result.contextQuality = ctx.quality;
  result.contextContribution = "none";
  result.contextReasonCode = null;

  // Visual evidence is authoritative for safety. Non-ok or invalid evidence
  // never becomes safe through context.
  if (!base || base.category === "uncertain" && base.reasonCode === "invalid-evidence") {
    result.contextContribution = "not-applied";
    return result;
  }
  if (base.decision === "block") {
    // Strong explicit evidence is never downgraded by context.
    result.contextContribution = "explicit-not-downgraded";
    result.contextReasonCode = "explicit-evidence-prevails";
    return result;
  }

  // Only borderline suggestive cases may be softened.
  if (base.category === "suggestive" && base.decision !== "allow") {
    if (contextIsOrdinary(ctx)) {
      // Soften only when suggestive score is in the borderline band just above
      // the threshold. Strong suggestive stays moderated.
      const score = isPlainRecord(evidence) && typeof evidence.suggestiveScore === "number" ? evidence.suggestiveScore : (typeof base.score === "number" ? base.score : 0);
      const threshold = (settings && typeof settings.suggestiveThreshold === "number") ? settings.suggestiveThreshold : 0.5;
      if (score < threshold + 0.1) {
        result.decision = "allow";
        result.category = "ordinary";
        result.reasonCode = "suggestive-allowed-by-context";
        result.contextContribution = "softened-borderline";
        result.contextReasonCode = "ordinary-local-context";
        return result;
      }
    }
    result.contextContribution = ctx.available ? "context-not-softening" : "missing-context";
    if (!ctx.available) result.contextReasonCode = "missing-context-not-safe";
    return result;
  }

  // Ordinary visual result stays allowed; weak context signals cannot block.
  if (base.category === "ordinary") {
    result.contextContribution = "none";
    if (ctx.keywords.adult > 0) {
      result.contextReasonCode = "weak-context-ignored";
    }
    return result;
  }

  // Uncertain stays uncertain; missing context is not safe.
  if (base.category === "uncertain") {
    result.contextContribution = ctx.available ? "context-not-overriding" : "missing-context";
    if (!ctx.available) result.contextReasonCode = "missing-context-not-safe";
    return result;
  }

  return result;
}

export function fuseEvidence(visualEvidence, context, settings) {
  const mod = fuseModeration(visualEvidence, context, settings);
  return mod;
}
