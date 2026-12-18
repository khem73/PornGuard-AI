// V028 classifier interface. Research-only.
// No real adult-content classifier. Mock + toy centroid only.

export const CLASSIFIER_STATUS = {
  OK: "ok",
  UNKNOWN: "unknown",
  UNSUPPORTED: "unsupported-class",
  INVALID_SCORE: "invalid-score",
  UNAVAILABLE: "unavailable",
  ERROR: "error",
};

export const TOY_LABEL = "TOY RESEARCH MODEL - NOT SUITABLE FOR ADULT-CONTENT DETECTION";

// Categories for the toy research model. Neutral categories only.
export const TOY_CATEGORIES = ["education", "programming", "news", "shopping", "entertainment"];

// Synthetic toy training examples (neutral, harmless). Used only to
// demonstrate feature extraction and classifier execution.
export const TOY_TRAINING_EXAMPLES = [
  { category: "education", text: "learn study school university course lecture textbook exam student" },
  { category: "education", text: "mathematics science history geography biology chemistry physics" },
  { category: "programming", text: "code function variable javascript python api debug compile" },
  { category: "programming", text: "repository git commit pull request merge branch deploy" },
  { category: "news", text: "breaking news report today politics economy markets weather" },
  { category: "news", text: "journalist article headline interview opinion editorial" },
  { category: "shopping", text: "buy price cart checkout product order shipping discount" },
  { category: "shopping", text: "store sale coupon review brand warranty return" },
  { category: "entertainment", text: "movie music game show celebrity streaming trailer" },
  { category: "entertainment", text: "funny video meme comedy concert festival ticket" },
];

export function validateClassifierResult(result) {
  // Returns { valid: boolean, reason?: string }
  if (!result || typeof result !== "object") return { valid: false, reason: "not-object" };
  if (typeof result.status !== "string") return { valid: false, reason: "missing-status" };
  if (result.status === CLASSIFIER_STATUS.OK) {
    if (typeof result.class !== "string" || !result.class) return { valid: false, reason: "missing-class" };
    if (typeof result.score !== "number" || !Number.isFinite(result.score)) {
      return { valid: false, reason: "invalid-score" };
    }
    if (result.score < 0 || result.score > 1) return { valid: false, reason: "score-out-of-range" };
  }
  return { valid: true };
}

// Mock classifier: deterministic, clearly not a real model.
export class MockClassifier {
  constructor(options) {
    this.id = "mock-classifier";
    this.version = "0.0.1";
    this.featureSchemaVersion = "page-text-features/1";
    this.mode = "mock";
  }
  async classify(vector, metadata) {
    // Deterministic: returns unknown for empty, else a fixed advisory class.
    const keys = Object.keys(vector || {});
    if (keys.length === 0) {
      return {
        status: CLASSIFIER_STATUS.UNKNOWN,
        class: null,
        score: 0,
        modelId: this.id,
        modelVersion: this.version,
        featureSchemaVersion: this.featureSchemaVersion,
        advisory: true,
        toyLabel: TOY_LABEL,
      };
    }
    return {
      status: CLASSIFIER_STATUS.OK,
      class: "neutral",
      score: 0.5,
      modelId: this.id,
      modelVersion: this.version,
      featureSchemaVersion: this.featureSchemaVersion,
      advisory: true,
      toyLabel: TOY_LABEL,
    };
  }
}

// Toy centroid classifier: nearest centroid over synthetic neutral categories.
export class ToyCentroidClassifier {
  constructor(tfidfModel, options) {
    this.id = "toy-centroid-classifier";
    this.version = "0.0.1";
    this.featureSchemaVersion = "page-text-features/1";
    this.mode = "toy";
    this.tfidfModel = tfidfModel;
    this.centroids = null;
    this._trained = false;
  }

  train(examples, normalizeFn, tokenizeFn, tfidfTransform) {
    const byCat = Object.create(null);
    for (const ex of examples || []) {
      const vec = tfidfTransform(tokenizeFn(normalizeFn(ex.text)));
      if (!byCat[ex.category]) byCat[ex.category] = [];
      byCat[ex.category].push(vec);
    }
    this.centroids = Object.create(null);
    for (const cat of Object.keys(byCat)) {
      const vecs = byCat[cat];
      const centroid = {};
      const counts = Object.create(null);
      let n = vecs.length;
      for (const v of vecs) {
        for (const k of Object.keys(v)) {
          centroid[k] = (centroid[k] || 0) + v[k];
        }
      }
      for (const k of Object.keys(centroid)) {
        centroid[k] = centroid[k] / n;
      }
      this.centroids[cat] = centroid;
    }
    this._trained = true;
  }

  async classify(vector) {
    if (!this._trained || !this.centroids) {
      return {
        status: CLASSIFIER_STATUS.UNAVAILABLE,
        class: null,
        score: 0,
        modelId: this.id,
        modelVersion: this.version,
        featureSchemaVersion: this.featureSchemaVersion,
        advisory: true,
        toyLabel: TOY_LABEL,
      };
    }
    const keys = Object.keys(vector || {});
    if (keys.length === 0) {
      return {
        status: CLASSIFIER_STATUS.UNKNOWN,
        class: null,
        score: 0,
        modelId: this.id,
        modelVersion: this.version,
        featureSchemaVersion: this.featureSchemaVersion,
        advisory: true,
        toyLabel: TOY_LABEL,
      };
    }
    let bestCat = null;
    let bestScore = -Infinity;
    for (const cat of Object.keys(this.centroids)) {
      const c = this.centroids[cat];
      // cosine similarity
      let dot = 0;
      let na = 0;
      let nb = 0;
      const allKeys = new Set([...Object.keys(vector), ...Object.keys(c)]);
      for (const k of allKeys) {
        const va = vector[k] || 0;
        const vb = c[k] || 0;
        dot += va * vb;
        na += va * va;
        nb += vb * vb;
      }
      const denom = Math.sqrt(na) * Math.sqrt(nb);
      const sim = denom === 0 ? 0 : dot / denom;
      if (sim > bestScore) {
        bestScore = sim;
        bestCat = cat;
      }
    }
    if (bestCat == null) {
      return {
        status: CLASSIFIER_STATUS.UNKNOWN,
        class: null,
        score: 0,
        modelId: this.id,
        modelVersion: this.version,
        featureSchemaVersion: this.featureSchemaVersion,
        advisory: true,
        toyLabel: TOY_LABEL,
      };
    }
    return {
      status: CLASSIFIER_STATUS.OK,
      class: bestCat,
      score: Math.max(0, Math.min(1, bestScore)),
      modelId: this.id,
      modelVersion: this.version,
      featureSchemaVersion: this.featureSchemaVersion,
      advisory: true,
      toyLabel: TOY_LABEL,
    };
  }
}

export function createMockClassifier() {
  return new MockClassifier();
}
// --- Model export / import (research-only) ---

export function exportToyModel(tfidfModel, classifier) {
  return {
    schema: "page-text-model/1",
    modality: "webpage-text",
    research: true,
    advisory: true,
    toyLabel: TOY_LABEL,
    featureSchemaVersion: "page-text-features/1",
    modelId: classifier.id,
    modelVersion: classifier.version,
    categories: Object.keys(classifier.centroids || {}),
    vocabulary: tfidfModel.vocab.terms,
    termToIndex: tfidfModel.vocab.termToIndex,
    idf: tfidfModel.idf,
    centroids: classifier.centroids || {},
    provenance: {
      dataset: "synthetic in-repo neutral examples (no external dataset)",
      licence: "in-repo synthetic data, no third-party rights",
      trainedIn: "tools/page_text_research",
    },
  };
}

export function importToyModel(obj) {
  if (!obj || obj.schema !== "page-text-model/1") return null;
  const clf = new ToyCentroidClassifier({ vocab: { terms: obj.vocabulary, termToIndex: obj.termToIndex }, idf: obj.idf });
  clf.centroids = obj.centroids;
  clf._trained = true;
  clf.id = obj.modelId;
  clf.version = obj.modelVersion;
  return { tfidfModel: { vocab: { terms: obj.vocabulary, termToIndex: obj.termToIndex }, idf: obj.idf }, classifier: clf };
}
