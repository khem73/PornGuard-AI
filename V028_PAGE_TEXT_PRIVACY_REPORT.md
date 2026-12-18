# V028 Page-Text Privacy Report

## Local-only processing

Page text is extracted and processed locally. No external NLP API, remote
backend, or external server transmission exists in the research module.

## No raw text persistence

The pipeline output contains no raw text field. `redactForLog` never returns
raw text. No storage or cache of raw text is implemented.

## Sensitive region exclusion

Extraction skips inputs, textareas, selects, forms, contenteditable elements,
script, style, noscript, hidden, aria-hidden, and inert content. Cross-origin
iframes are not extracted.

## Privacy sentinel tests

Bun unit tests verify marker detection and redaction. Browser test verifies
exclusion of hidden and input content. Synthetic local pages only; no private
real-world pages were tested.