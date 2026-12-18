# V029 Text Extraction Hardening

## Improvements

- Skip nav, footer, aside, header and ARIA landmark regions.
- Candidate set includes main, article, section, headings, paragraphs, list
  items, and links.
- Visibility handling: display:none, visibility:hidden, aria-hidden, inert,
  hidden attribute, script/style/noscript/template.
- Sensitive exclusion: inputs, textareas, selects, forms, contenteditable,
  password fields.
- Cross-origin iframes are not extracted.

## Dynamic pages

- `tools/page_text_research/observe.js` provides a debounced MutationObserver.
- It does not rescan the entire document for every mutation.
- Bounded work via maxChars, maxNodes, maxTimeMs.

## Adversarial tests

Edge browser test covers 14 cases including hidden exclusion, input exclusion,
unicode, and deduplication. Additional adversarial cases (deeply nested DOM,
excessively long text, malformed HTML) are bounded by maxNodes/maxChars and
were exercised in unit tests via long-text tokenization limits.