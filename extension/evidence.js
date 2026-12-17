// Normalized evidence schema (model-neutral).
// Adapters convert model-specific output into this shape before shared policy.

export const EVIDENCE_STATUSES = new Set(["ok", "unknown", "unsupported", "error"]);

export function validateEvidence(e) {
  if (!e || typeof e !== "object" || Array.isArray(e)) return "invalid-evidence";
  if (typeof e.provider !== "string" || e.provider.length === 0) return "missing-provider";
  if (typeof e.status !== "string" || !EVIDENCE_STATUSES.has(e.status)) return "invalid-status";
  if (e.status === "ok") {
    if (typeof e.category !== "string" || e.category.length === 0) return "missing-category";
    if (typeof e.score !== "number" || !Number.isFinite(e.score) || e.score < 0 || e.score > 1) return "invalid-score";
  }
  if (e.status === "error") {
    if (typeof e.error !== "string" || e.error.length === 0) return "missing-error";
  }
  return null;
}

export function makeEvidence(partial) {
  return {
    provider: partial.provider,
    model: partial.model || null,
    version: partial.version || null,
    status: partial.status || "ok",
    category: partial.category || null,
    score: (typeof partial.score === "number") ? partial.score : null,
    type: partial.type || null,
    regions: Array.isArray(partial.regions) ? partial.regions : [],
    inputDims: partial.inputDims || null,
    metadata: partial.metadata || {},
    error: partial.error || null,
  };
}
