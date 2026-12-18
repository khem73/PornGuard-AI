// V028 TF-IDF. Pure functions. Deterministic vocabulary ordering.
// Sparse vectors are objects mapping term-index -> weight.

export const DEFAULT_TFIDF_OPTIONS = {
  maxVocab: 200,
  minDocFrequency: 1,
  // idf smoothing: ln((1+N)/(1+df)) + 1
};

export function buildVocabulary(documents, options) {
  const opts = { ...DEFAULT_TFIDF_OPTIONS, ...(options || {}) };
  // documents: array of token arrays
  const df = Object.create(null);
  const numDocs = (documents || []).length;
  for (const doc of documents || []) {
    const seen = new Set(doc || []);
    for (const term of seen) {
      df[term] = (df[term] || 0) + 1;
    }
  }
  // Filter by min document frequency.
  const candidates = Object.keys(df).filter((t) => df[t] >= (opts.minDocFrequency || 1));
  // Sort by df desc, then term asc for determinism.
  candidates.sort((a, b) => {
    if (df[b] !== df[a]) return df[b] - df[a];
    return a < b ? -1 : a > b ? 1 : 0;
  });
  const vocabTerms = candidates.slice(0, opts.maxVocab);
  // Final deterministic ordering: alphabetical by term.
  vocabTerms.sort();
  const termToIndex = Object.create(null);
  vocabTerms.forEach((t, i) => {
    termToIndex[t] = i;
  });
  return { terms: vocabTerms, termToIndex, df, numDocs };
}

export function computeIdf(vocab, options) {
  const opts = { ...DEFAULT_TFIDF_OPTIONS, ...(options || {}) };
  const idf = {};
  const N = vocab.numDocs || 1;
  for (const term of vocab.terms) {
    const df = (vocab.df && vocab.df[term]) || 0;
    idf[term] = Math.log((1 + N) / (1 + df)) + 1;
  }
  return idf;
}

export function fitTfidf(documents, options) {
  const vocab = buildVocabulary(documents, options);
  const idf = computeIdf(vocab, options);
  return { vocab, idf, options: { ...DEFAULT_TFIDF_OPTIONS, ...(options || {}) } };
}

export function transformTfidf(tokens, model) {
  const { vocab, idf } = model;
  const termToIndex = vocab.termToIndex;
  const counts = Object.create(null);
  for (const t of tokens || []) {
    if (termToIndex[t] != null) counts[t] = (counts[t] || 0) + 1;
  }
  const total = (tokens || []).length || 1;
  const vector = {};
  for (const term of Object.keys(counts)) {
    const idx = termToIndex[term];
    const tf = counts[term] / total;
    vector[idx] = tf * (idf[term] || 0);
  }
  return vector;
}

export function vectorToArray(vector, size) {
  const arr = new Array(size).fill(0);
  for (const k of Object.keys(vector)) {
    arr[Number(k)] = vector[k];
  }
  return arr;
}

export function cosineSimilarity(a, b) {
  let dot = 0;
  let na = 0;
  let nb = 0;
  const keys = new Set([...Object.keys(a || {}), ...Object.keys(b || {})]);
  for (const k of keys) {
    const va = (a && a[k]) || 0;
    const vb = (b && b[k]) || 0;
    dot += va * vb;
    na += va * va;
    nb += vb * vb;
  }
  const denom = Math.sqrt(na) * Math.sqrt(nb);
  if (denom === 0) return 0;
  return dot / denom;
}