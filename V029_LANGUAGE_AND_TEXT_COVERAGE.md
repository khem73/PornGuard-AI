# V029 Language and Text Coverage

## Unicode processing

Normalization uses NFKC. Tokenization uses Unicode letter/number classes.
Accented Latin text is supported. Devanagari and German text tokenize but
vocabulary coverage depends on training data.

## Tested

- English.
- Accent-containing Latin scripts (Café, résumé, naïve).
- URL-containing text.
- Repeated terms.
- Empty and very short text.
- Unicode punctuation.

## Limits

- The benign demonstration classifier is English-only because its synthetic
  dataset is English-only.
- Unicode processing support does not imply multilingual classification
  quality.
- Vocabulary coverage for non-English languages is not established.