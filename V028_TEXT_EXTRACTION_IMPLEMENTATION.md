# V028 Text Extraction Implementation

## Implementation

`tools/page_text_research/extract.js` exports `extractVisibleText(root, options)`.

It collects text from h1-h4, p, li, article, main, section, and a (optional).
It filters hidden elements, aria-hidden, inert, inputs, textareas, selects,
forms, contenteditable, script, style, noscript, template, and sensitive
ancestors. It deduplicates identical strings and enforces maxChars, maxNodes,
and maxTimeMs.

## Bounded defaults

- maxChars: 8000
- maxNodes: 200
- maxTimeMs: 50
- No unbounded queue.

## Browser verification

`tools/browser_page_text_test.py` runs in real Microsoft Edge on a local
synthetic HTML fixture. Result: 14 passed, 0 failed. Verified hidden
exclusion, input exclusion, unicode preservation, and deduplication.