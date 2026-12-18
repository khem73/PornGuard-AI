import { normalizeText } from "./normalize.js";
import { tokenize } from "./tokenize.js";
import { fitTfidf, transformTfidf } from "./tfidf.js";
import { MockClassifier } from "./classifier.js";
import { runPageTextPipeline } from "./pipeline.js";

const small = "Hello world. This is a test page.";
const medium = small.repeat(50);
const large = small.repeat(500);

const docs = [tokenize(normalizeText(small)), tokenize(normalizeText(medium)), tokenize(normalizeText(large))];
const model = fitTfidf(docs, { maxVocab: 200, minDocFrequency: 1 });
const clf = new MockClassifier();

async function bench(label, text, iters) {
  const t0 = performance.now();
  for (let i = 0; i < iters; i++) {
    await runPageTextPipeline(text, { classifier: clf, tfidfModel: model });
  }
  const total = performance.now() - t0;
  console.log(`${label}: iters=${iters} totalMs=${total.toFixed(2)} avgMs=${(total/iters).toFixed(3)}`);
}

await bench("small", small, 1000);
await bench("medium", medium, 100);
await bench("large", large, 10);