# V029 Text Privacy and Lifecycle

## Verification

- Extracted text is transient and not persisted.
- Raw text is not included in pipeline output, evidence, or logs.
- `redactForLog` never returns raw text.
- No external request contains page text (no fetch in research module).
- User-entered information is excluded (inputs, textareas, contenteditable).
- Mutation observers are disconnectable via `stop()`.
- Pending processing can be cancelled via `cancel()`.

## Synthetic markers

Unit tests verify that privacy markers are detected and never appear in
redacted output. Browser test confirms excluded content does not appear in
extracted text. No private real-world pages were inspected.