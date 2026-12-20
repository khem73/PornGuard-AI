// Multi-stage AI inference orchestrator for PornGuard AI.
//
// Stage 1: primary classifier.
// Stage 2: secondary classifier only when ambiguous.
// Stage 3: consensus fusion.
// Stage 4: caller applies moderation policy.

export const AI_ORCHESTRATOR_VERSION = "pornguard-ai-orchestrator/1";

import { fusePredictions, isAmbiguousPrediction } from "./model_consensus.js";

function isPlainRecord(v) {
  return Boolean(v) && typeof v === "object" && !Array.isArray(v);
}

async function withTimeout(promise, ms, label) {
  if (typeof ms !== "number" || ms <= 0) return promise;
  let timer;
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(`${label || "operation"}-timeout`)), ms);
  });
  try {
    return await Promise.race([promise, timeout]);
  } finally {
    clearTimeout(timer);
  }
}

function unwrapEvidence(value) {
  if (isPlainRecord(value) && isPlainRecord(value.evidence)) return value.evidence;
  return value;
}

function evidenceToPrediction(evidence, modelId) {
  evidence = unwrapEvidence(evidence);
  if (!isPlainRecord(evidence)) {
    return { modelId, category: "uncertain", explicitScore: null, suggestiveScore: null, confidence: null, supported: true };
  }
  const cat = evidence.category === "ordinary" ? "safe" : (evidence.category || "uncertain");
  return {
    modelId: modelId || evidence.model || "unknown",
    category: cat,
    explicitScore: typeof evidence.explicitScore === "number" ? evidence.explicitScore : null,
    suggestiveScore: typeof evidence.suggestiveScore === "number" ? evidence.suggestiveScore : null,
    confidence: null,
    supported: evidence.status !== "unsupported",
  };
}

// Run the cascade. Returns a result object; never throws for model errors
// (errors are captured in the result).
export async function runCascade(input) {
  const cfg = isPlainRecord(input) ? input : {};
  const image = cfg.image;
  const primary = typeof cfg.primary === "function" ? cfg.primary : null;
  const secondary = typeof cfg.secondary === "function" ? cfg.secondary : null;
  const thresholds = isPlainRecord(cfg.thresholds) ? cfg.thresholds : {};
  const primaryTimeoutMs = typeof cfg.primaryTimeoutMs === "number" ? cfg.primaryTimeoutMs : 5000;
  const secondaryTimeoutMs = typeof cfg.secondaryTimeoutMs === "number" ? cfg.secondaryTimeoutMs : 5000;

  const result = {
    version: AI_ORCHESTRATOR_VERSION,
    stages: [],
    primary: null,
    secondary: null,
    fused: null,
    secondaryInvoked: false,
    error: null,
  };

  if (!primary) {
    result.error = "missing-primary";
    return result;
  }

  // Stage 1
  let primaryEvidence;
  try {
    primaryEvidence = await withTimeout(primary(image), primaryTimeoutMs, "primary");
  } catch (err) {
    primaryEvidence = { status: "error", error: String(err && err.message ? err.message : err), category: null, explicitScore: null, suggestiveScore: null, provider: "primary", model: "primary" };
  }
  result.primary = primaryEvidence;
  result.stages.push("primary");

  const primaryPred = evidenceToPrediction(primaryEvidence, (primaryEvidence && primaryEvidence.model) || "primary");
  const ambiguous = isAmbiguousPrediction(primaryPred, thresholds);

  // Stage 2 (only if ambiguous)
  let secondaryEvidence = null;
  if (ambiguous && secondary) {
    result.secondaryInvoked = true;
    try {
      secondaryEvidence = await withTimeout(secondary(image), secondaryTimeoutMs, "secondary");
    } catch (err) {
      secondaryEvidence = { status: "error", error: String(err && err.message ? err.message : err), category: null, explicitScore: null, suggestiveScore: null, provider: "secondary", model: "secondary" };
    }
    result.secondary = secondaryEvidence;
    result.stages.push("secondary");
  }

  // Dispose secondary if provided.
  if (typeof cfg.disposeSecondary === "function") {
    try { cfg.disposeSecondary(); } catch (e) { /* ignore */ }
  }

  // Stage 3 fusion
  const preds = [primaryPred];
  if (secondaryEvidence) {
    preds.push(evidenceToPrediction(secondaryEvidence, (secondaryEvidence && secondaryEvidence.model) || "secondary"));
  }
  const fused = fusePredictions(preds, { thresholds });
  result.fused = fused;
  result.stages.push("fusion");

  return result;
}
