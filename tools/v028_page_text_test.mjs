import { normalizeText } from "./page_text_research/normalize.js";
import { tokenize, splitSentences, countTokens } from "./page_text_research/tokenize.js";
import { buildVocabulary, fitTfidf, transformTfidf, cosineSimilarity } from "./page_text_research/tfidf.js";
import { MockClassifier, ToyCentroidClassifier, TOY_TRAINING_EXAMPLES, TOY_CATEGORIES, validateClassifierResult, CLASSIFIER_STATUS } from "./page_text_research/classifier.js";
import { runPageTextPipeline, PIPELINE_STATUS } from "./page_text_research/pipeline.js";
import { containsAnyMarker, redactForLog } from "./page_text_research/privacy.js";

let passed = 0;
let failed = 0;
const failures = [];

function check(name, cond, detail) {
  if (cond) { passed++; }
  else { failed++; failures.push({ name, detail }); }
}

// Normalization
check("normalize empty", normalizeText("") === "", normalizeText(""));
check("normalize whitespace", normalizeText("a   b\nc") === "a b c", normalizeText("a   b\nc"));
check("normalize unicode NFKC", normalizeText("ＡＢＣ") === "abc", normalizeText("ＡＢＣ"));
check("normalize lowercases", normalizeText("Hello WORLD") === "hello world", normalizeText("Hello WORLD"));
check("normalize urls", normalizeText("see https://example.com/x now") === "see urltoken now", normalizeText("see https://example.com/x now"));
check("normalize html artifacts", normalizeText("<b>hi</b>&amp;bye") === "hi &bye", normalizeText("<b>hi</b>&amp;bye"));

// Tokenization
check("tokenize basic", JSON.stringify(tokenize("Hello, world! 123")) === JSON.stringify(["Hello","world","123"]), JSON.stringify(tokenize("Hello, world! 123")));
check("tokenize empty", JSON.stringify(tokenize("")) === JSON.stringify([]), JSON.stringify(tokenize("")));
check("tokenize min length", JSON.stringify(tokenize("a bb ccc", { minTokenLength: 2 })) === JSON.stringify(["bb","ccc"]), JSON.stringify(tokenize("a bb ccc", { minTokenLength: 2 })));
check("tokenize bigrams", tokenize("a b c", { bigrams: true, minTokenLength: 1 }).includes("a_b"), "bigram missing");
check("countTokens", JSON.stringify(countTokens(["a","b","a"])) === JSON.stringify({ a: 2, b: 1 }), JSON.stringify(countTokens(["a","b","a"])));
check("splitSentences", splitSentences("One. Two! Three?").length === 3, splitSentences("One. Two! Three?").length);

// Unicode/accents/non-english
check("tokenize accents", tokenize(normalizeText("Café résumé")).length >= 2, tokenize(normalizeText("Café résumé")).length);
check("tokenize non-english", tokenize("こんにちは world").includes("world"), tokenize("こんにちは world"));

// TF-IDF
const docs = [
  tokenize(normalizeText("the cat sat on the mat")),
  tokenize(normalizeText("the dog sat on the log")),
  tokenize(normalizeText("cats and dogs")),
];
const model = fitTfidf(docs, { maxVocab: 50, minDocFrequency: 1 });
check("vocab non-empty", model.vocab.terms.length > 0, model.vocab.terms.length);
check("vocab deterministic", JSON.stringify(model.vocab.terms) === JSON.stringify([...model.vocab.terms].sort()), "not sorted");
check("idf finite", Object.values(model.idf).every((v) => Number.isFinite(v)), "non-finite idf");
const v1 = transformTfidf(tokenize(normalizeText("the cat")), model);
check("transform sparse object", typeof v1 === "object" && !Array.isArray(v1), typeof v1);
check("transform bounded", Object.keys(v1).length <= model.vocab.terms.length, Object.keys(v1).length);
check("cosine self ~1", Object.keys(v1).length === 0 || Math.abs(cosineSimilarity(v1, v1) - 1) < 1e-9, cosineSimilarity(v1, v1));
check("cosine empty 0", cosineSimilarity({}, {}) === 0, cosineSimilarity({}, {}));

// Empty/repeated/long
const emptyVec = transformTfidf(tokenize(normalizeText("")), model);
check("empty transform empty", Object.keys(emptyVec).length === 0, Object.keys(emptyVec).length);
const longText = "word ".repeat(5000);
check("long text tokens bounded", tokenize(longText, { maxTokens: 100 }).length === 100, tokenize(longText, { maxTokens: 100 }).length);

// Classifier
const mc = new MockClassifier();
const r1 = await mc.classify({});
check("mock empty -> unknown", r1.status === CLASSIFIER_STATUS.UNKNOWN, r1.status);
const r2 = await mc.classify({ 0: 1 });
check("mock nonempty -> ok", r2.status === CLASSIFIER_STATUS.OK, r2.status);
check("validate ok", validateClassifierResult(r2).valid === true, validateClassifierResult(r2).reason);
check("validate invalid score", validateClassifierResult({ status: "ok", class: "x", score: 2 }).valid === false, "expected invalid");
check("validate missing class", validateClassifierResult({ status: "ok", score: 0.5 }).valid === false, "expected invalid");

// Toy centroid
const toyDocs = TOY_TRAINING_EXAMPLES.map((e) => tokenize(normalizeText(e.text), { minTokenLength: 2 }));
const toyModel = fitTfidf(toyDocs, { maxVocab: 200, minDocFrequency: 1 });
const toy = new ToyCentroidClassifier(toyModel);
toy.train(TOY_TRAINING_EXAMPLES, normalizeText, (t) => tokenize(t, { minTokenLength: 2 }), (toks) => transformTfidf(toks, toyModel));
const toyRes = await toy.classify(transformTfidf(tokenize(normalizeText("learn study school")), toyModel));
check("toy trained -> ok", toyRes.status === CLASSIFIER_STATUS.OK, toyRes.status);
check("toy has class", TOY_CATEGORIES.includes(toyRes.class), toyRes.class);
check("toy score in range", toyRes.score >= 0 && toyRes.score <= 1, toyRes.score);
const untrained = new ToyCentroidClassifier(toyModel);
const unRes = await untrained.classify({ 0: 1 });
// untrained has no centroids -> unavailable (centroids null)
const untrained2 = new ToyCentroidClassifier(toyModel);
// force untrained by not calling train
const unRes2 = await untrained2.classify({ 0: 1 });
check("untrained -> unavailable", unRes2.status === CLASSIFIER_STATUS.UNAVAILABLE, unRes2.status);
const emptyRes = await toy.classify({});
check("toy empty -> unknown", emptyRes.status === CLASSIFIER_STATUS.UNKNOWN, emptyRes.status);

// Pipeline
const p1 = await runPageTextPipeline("learn study school university course", { classifier: mc, tfidfModel: model });
check("pipeline runs", p1.status === PIPELINE_STATUS.OK || p1.status === PIPELINE_STATUS.EMPTY || p1.status === PIPELINE_STATUS.ERROR || p1.status === PIPELINE_STATUS.UNKNOWN, p1.status);
const pEmpty = await runPageTextPipeline("", { classifier: mc, tfidfModel: model });
check("pipeline empty", pEmpty.status === PIPELINE_STATUS.EMPTY, pEmpty.status);
const pNoClf = await runPageTextPipeline("hello world test", { tfidfModel: model });
check("pipeline no classifier -> error", pNoClf.status === PIPELINE_STATUS.ERROR, pNoClf.status);
const ev = JSON.stringify(p1.evidence || {});
check("evidence no raw text field", !ev.includes("rawText") && !ev.includes("pageText"), ev);

// Privacy
check("marker detection", containsAnyMarker("hello PRIVACY_MARKER_ALPHA world") === true, "not detected");
check("marker no false positive", containsAnyMarker("hello world") === false, "false positive");
check("redact string", redactForLog("secret").includes("redacted"), redactForLog("secret"));
check("redact not raw", !redactForLog("secret").includes("secret"), redactForLog("secret"));

console.log(`V028 page text tests: ${passed} passed, ${failed} failed`);
if (failed > 0) {
  console.log(JSON.stringify(failures, null, 2));
  process.exit(1);
}