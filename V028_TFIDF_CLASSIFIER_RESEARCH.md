# V028 TF-IDF and Classifier Research

## TF-IDF

`tools/page_text_research/tfidf.js` implements deterministic TF-IDF with
alphabetical vocabulary ordering, smoothed IDF, sparse vectors, and cosine
similarity. Vocabulary is bounded by maxVocab. Tokenization rules are
documented in `tokenize.js` and must stay consistent between training and
inference.

## Classifier

`tools/page_text_research/classifier.js` defines a classifier interface with
statuses: ok, unknown, unsupported-class, invalid-score, unavailable, error.
No invalid or missing output becomes SAFE.

Two implementations:

1. MockClassifier: deterministic, returns neutral/unknown. Used for pipeline
   contract tests.
2. ToyCentroidClassifier: nearest-centroid over synthetic neutral categories
   (education, programming, news, shopping, entertainment). Labelled
   "TOY RESEARCH MODEL - NOT SUITABLE FOR ADULT-CONTENT DETECTION".

## Important limitation

The toy classifier demonstrates feature extraction and classifier execution
only. It is not an adult-content detector. No fabricated adult-content labels
were used. A real detector requires a licensed, relevant, evaluated dataset.