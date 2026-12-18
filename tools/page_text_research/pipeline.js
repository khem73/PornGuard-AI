// V028 pipeline. Advisory only. Never blocks. Never returns raw text.

import { normalizeText } from "./normalize.js";
import { tokenize } from "./tokenize.js";
import { transformTfidf } from "./tfidf.js";
import { validateClassifierResult, CLASSIFIER_STATUS } from "./classifier.js";

export const PIPELINE_STATUS = {
  OK: "ok",
  EMPTY: "empty",
  UNKNOWN: "unknown",
  ERROR: "error",
  UNSUPPORTED: "unsupported",
};

export async function runPageTextPipeline(inputText, options) {
  const opts = options || {};
  const normalizeFn = opts.normalizeFn || normalizeText;
  const tokenizeFn = opts.tokenizeFn || tokenize;
  const tfidfModel = opts.tfidfModel || null;
  const classifier = opts.classifier || null;
  const tfidfTransform = opts.tfidfTransform || ((toks) => (tfidfModel ? transformTfidf(toks, tfidfModel) : {}));

  const started = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
  const timings = {};

  try {
    const t0 = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    const normalized = normalizeFn(inputText, opts.normalizeOptions);
    timings.normalizeMs = ((typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now()) - t0;

    if (!normalized || normalized.trim().length === 0) {
      return {
        status: PIPELINE_STATUS.EMPTY,
        advisoryCategory: null,
        score: 0,
        evidence: makeEvidenceShell(opts, "empty"),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }

    const t1 = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    const tokens = tokenizeFn(normalized, opts.tokenizeOptions);
    timings.tokenizeMs = ((typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now()) - t1;

    if (!tokens || tokens.length === 0) {
      return {
        status: PIPELINE_STATUS.EMPTY,
        advisoryCategory: null,
        score: 0,
        evidence: makeEvidenceShell(opts, "empty"),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }

    const t2 = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    const vector = tfidfTransform(tokens);
    timings.tfidfMs = ((typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now()) - t2;

    if (!classifier) {
      return {
        status: PIPELINE_STATUS.ERROR,
        advisoryCategory: null,
        score: 0,
        error: "classifier-unavailable",
        evidence: makeEvidenceShell(opts, "error"),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }

    const t3 = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    const rawResult = await classifier.classify(vector, { tokenCount: tokens.length });
    timings.classifyMs = ((typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now()) - t3;

    const validation = validateClassifierResult(rawResult);
    if (!validation.valid) {
      return {
        status: PIPELINE_STATUS.ERROR,
        advisoryCategory: null,
        score: 0,
        error: validation.reason || "invalid-result",
        evidence: makeEvidenceShell(opts, "error"),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }

    if (rawResult.status === CLASSIFIER_STATUS.UNKNOWN) {
      return {
        status: PIPELINE_STATUS.UNKNOWN,
        advisoryCategory: null,
        score: rawResult.score || 0,
        evidence: makeEvidenceShell(opts, "unknown", rawResult),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }
    if (rawResult.status === CLASSIFIER_STATUS.UNSUPPORTED || rawResult.status === CLASSIFIER_STATUS.INVALID_SCORE) {
      return {
        status: PIPELINE_STATUS.UNSUPPORTED,
        advisoryCategory: null,
        score: 0,
        error: rawResult.status,
        evidence: makeEvidenceShell(opts, "error", rawResult),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }
    if (rawResult.status === CLASSIFIER_STATUS.UNAVAILABLE || rawResult.status === CLASSIFIER_STATUS.ERROR) {
      return {
        status: PIPELINE_STATUS.ERROR,
        advisoryCategory: null,
        score: 0,
        error: rawResult.status,
        evidence: makeEvidenceShell(opts, "error", rawResult),
        timings: { ...timings, totalMs: elapsed(started) },
      };
    }

    return {
      status: PIPELINE_STATUS.OK,
      advisoryCategory: rawResult.class,
      score: rawResult.score,
      evidence: makeEvidenceShell(opts, "ok", rawResult),
      timings: { ...timings, totalMs: elapsed(started) },
      tokenCount: tokens.length,
    };
  } catch (e) {
    return {
      status: PIPELINE_STATUS.ERROR,
      advisoryCategory: null,
      score: 0,
      error: (e && e.message) ? e.message : String(e),
      evidence: makeEvidenceShell(opts, "error"),
      timings: { ...timings, totalMs: elapsed(started) },
    };
  }
}

function elapsed(started) {
  const now = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
  return now - started;
}

function makeEvidenceShell(opts, status, rawResult) {
  // No raw text, no full URL. Advisory only.
  const r = rawResult || {};
  return {
    modality: "webpage-text",
    research: true,
    advisory: true,
    status: status,
    classifierId: r.modelId || (opts.classifier && opts.classifier.id) || null,
    classifierVersion: r.modelVersion || (opts.classifier && opts.classifier.version) || null,
    featureSchemaVersion: r.featureSchemaVersion || "page-text-features/1",
    advisoryCategory: r.class || null,
    score: typeof r.score === "number" ? r.score : 0,
    blocking: false,
  };
}