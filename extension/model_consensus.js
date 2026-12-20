// Model consensus / decision fusion for PornGuard AI.
//
// This module fuses independent model predictions without inventing labels or
// averaging scores. Disagreement never becomes safe.

export const MODEL_CONSENSUS_VERSION = "pornguard-model-consensus/1";

const CATEGORIES = new Set(["explicit", "suggestive", "safe", "uncertain"]);

function isPlainRecord(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function isScore(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 1;
}

function normalizePrediction(pred) {
  if (!isPlainRecord(pred)) return null;
  const category = CATEGORIES.has(pred.category) ? pred.category : null;
  if (!category) return null;
  const explicitScore = isScore(pred.explicitScore) ? pred.explicitScore : null;
  const suggestiveScore = isScore(pred.suggestiveScore) ? pred.suggestiveScore : null;
  return {
    modelId: typeof pred.modelId === "string" ? pred.modelId : "unknown",
    capability: isPlainRecord(pred.capability) ? pred.capability : null,
    category,
    explicitScore,
    suggestiveScore,
    confidence: isScore(pred.confidence) ? pred.confidence : null,
    supported: pred.supported !== false,
  };
}

// Fuse a list of independent predictions.
// Returns { category, explicitScore, suggestiveScore, reasonCode, contributors,
//            disagreed, supported }.
export function fusePredictions(predictions, options = {}) {
  const list = Array.isArray(predictions) ? predictions : [];
  const normalized = list.map(normalizePrediction).filter(Boolean);

  const contributors = normalized.map((p) => p.modelId);

  if (normalized.length === 0) {
    return {
      version: MODEL_CONSENSUS_VERSION,
      category: "uncertain",
      explicitScore: null,
      suggestiveScore: null,
      reasonCode: "no-predictions",
      contributors: [],
      disagreed: false,
      supported: false,
    };
  }

  // Unsupported context must return uncertain.
  if (normalized.some((p) => p.supported === false)) {
    return {
      version: MODEL_CONSENSUS_VERSION,
      category: "uncertain",
      explicitScore: null,
      suggestiveScore: null,
      reasonCode: "unsupported-context",
      contributors,
      disagreed: false,
      supported: false,
    };
  }

  // Valid predictions exclude uncertain? Keep them; uncertainty propagates.
  const categories = normalized.map((p) => p.category);
  const uniqueCats = new Set(categories);

  // Uncertainty and failed predictions never become agreement, even when
  // another model returns a clear verdict.
  if (uniqueCats.has("uncertain")) {
    return {
      version: MODEL_CONSENSUS_VERSION,
      category: "uncertain",
      explicitScore: null,
      suggestiveScore: null,
      reasonCode: "uncertain-prediction",
      contributors,
      disagreed: false,
      supported: true,
    };
  }

  if (uniqueCats.size === 1) {
    const chosen = normalized.reduce((a, b) => {
      const sa = a.confidence !== null ? a.confidence : 0;
      const sb = b.confidence !== null ? b.confidence : 0;
      return sb > sa ? b : a;
    }, normalized[0]);
    return {
      version: MODEL_CONSENSUS_VERSION,
      category: chosen.category,
      explicitScore: chosen.explicitScore,
      suggestiveScore: chosen.suggestiveScore,
      reasonCode: "model-agreement",
      contributors,
      disagreed: false,
      supported: true,
    };
  }

  // Disagreement: never safe. Return uncertain.
  return {
    version: MODEL_CONSENSUS_VERSION,
    category: "uncertain",
    explicitScore: null,
    suggestiveScore: null,
    reasonCode: "model-disagreement",
    contributors,
    disagreed: true,
    supported: true,
  };
}

export function isAmbiguousPrediction(pred, thresholds = {}) {
  if (!isPlainRecord(pred)) return true;
  const et = isScore(thresholds.explicitThreshold) ? thresholds.explicitThreshold : 0.5;
  const st = isScore(thresholds.suggestiveThreshold) ? thresholds.suggestiveThreshold : 0.5;
  const margin = typeof thresholds.ambiguityMargin === "number" ? thresholds.ambiguityMargin : 0.1;
  if (pred.category === "uncertain") return true;
  const e = isScore(pred.explicitScore) ? pred.explicitScore : null;
  const s = isScore(pred.suggestiveScore) ? pred.suggestiveScore : null;
  if (e !== null && Math.abs(e - et) <= margin) return true;
  if (s !== null && Math.abs(s - st) <= margin) return true;
  return false;
}
