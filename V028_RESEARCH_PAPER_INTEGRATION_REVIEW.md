# V028 Research Paper Integration Review

Date: 18 December 2026
Branch: `v028-local-page-text-intelligence`

## References

1. "Web Page Blocker using Machine Learning Classifier and Chrome Plugin" (2022).
   DOI: 10.1109/ICITDA55840.2022.9971159.

2. "Context-Aware AI Spoiler Blocker: A Real-Time Browser-Based Solution" (2025).
   DOI: 10.1109/IC366947.2025.11290578.

## Concise summaries

Paper 1 proposes a browser extension that extracts webpage text, converts it to
TF-IDF features, and classifies it with a linear machine-learning classifier
to block unwanted pages. Its relevant contribution for this project is the
text-processing pipeline: normalization, tokenization, TF-IDF, and a linear
classifier.

Paper 2 proposes a context-aware, real-time browser solution that processes
page content asynchronously and updates the user experience without blocking
rendering. Its relevant contribution is safe asynchronous processing,
debouncing, cancellation, and stale-result handling in a browser extension.

## What was integrated

- Paper 1 inspired the normalization, tokenization, TF-IDF, and classifier
  interface in `tools/page_text_research/`.
- Paper 2 inspired the asynchronous, bounded, cancellable processing design
  documented for the prototype.

## What was not integrated

- No real adult-content classifier was trained or deployed.
- No dataset from either paper was downloaded or used.
- No blocking behaviour was added.
- No production thresholds were changed.

## Rights and content note

Only bibliographic citations and concise summaries are included. No substantial
copyrighted passages or figures from either paper are reproduced. The uploaded
PDFs are not committed to Git.