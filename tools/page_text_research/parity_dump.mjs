import { normalizeText } from "./normalize.js";
import { tokenize } from "./tokenize.js";
import { fitTfidf, transformTfidf } from "./tfidf.js";

const fixtures = [
  "Hello, world! 123",
  "Café résumé naïve.",
  "The cat sat on the mat.",
  "Repeated text. Repeated text.",
  "https://example.com/path?q=1",
  "",
  "a   b\nc\td",
];

const docs = fixtures.map((t) => tokenize(normalizeText(t)));
const model = fitTfidf(docs, { maxVocab: 50, minDocFrequency: 1 });

const out = {
  fixtures: fixtures.map((t, i) => ({
    input: t,
    normalized: normalizeText(t),
    tokens: tokenize(normalizeText(t)),
    vector: transformTfidf(tokenize(normalizeText(t)), model),
  })),
  vocab: model.vocab.terms,
  idf: model.idf,
};

console.log(JSON.stringify(out));