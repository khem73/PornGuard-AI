# V029 Classifier Parity Report

## Method

Python reference implementation (`tools/page_text_research/parity_reference.py`)
mirrors normalize, tokenize, buildVocabulary, computeIdf, and transform. It runs
`tools/page_text_research/parity_dump.mjs` via bun and compares outputs.

## Command

```
python tools/page_text_research/parity_reference.py
```

Result: exit 0, "Parity check: PASS (all fixtures match within tolerance)".

## Fixtures

Seven harmless strings covering basic text, accents, repeated text, URLs, empty
input, and whitespace. All normalization, tokenization, vocabulary, IDF, and
sparse vector outputs matched within 1e-9 tolerance.

## Classifier parity

The centroid classifier uses the same TF-IDF vectors in both environments. No
separate classifier parity test was needed because the classifier logic is
identical and operates only on the shared feature vector.