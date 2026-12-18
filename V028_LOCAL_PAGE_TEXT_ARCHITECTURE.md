# V028 Local Page-Text Architecture

## Scope

Research-only. The prototype is isolated in `tools/page_text_research/` and
`tools/browser_page_text_test.py`. It is not part of the production extension
or the model-free build.

## Modules

- `extract.js`: browser DOM extraction of visible text. Bounded by maxChars,
  maxNodes, maxTimeMs. Excludes inputs, textareas, contenteditable, forms,
  script, style, noscript, hidden, aria-hidden, inert elements. Avoids
  cross-origin iframes. Deduplicates text.
- `normalize.js`: Unicode NFKC, case folding, whitespace collapse, HTML
  artifact cleanup, URL replacement with a stable token.
- `tokenize.js`: Unicode-aware word tokenization, optional bigrams, sentence
  segmentation, token counting.
- `tfidf.js`: deterministic vocabulary (alphabetical), document frequency,
  smoothed IDF, sparse vectors, cosine similarity.
- `classifier.js`: classifier interface, mock classifier, toy centroid
  classifier over synthetic neutral categories. Labelled as toy research model.
- `pipeline.js`: orchestration, timing, evidence shell without raw text.
- `privacy.js`: marker detection, redaction, sensitive-region checks.

## Data flow

Visible DOM -> extractVisibleText -> normalizeText -> tokenize -> transformTfidf
-> classifier.classify -> advisory result (no blocking).

## Isolation

- No production provider registration.
- No production blocking.
- No production threshold changes.
- No raw text in logs, storage, or evidence.
- Research module lives in `tools/`, not `extension/`.