# V028 Edge Prototype Test Results

Tool: `tools/browser_page_text_test.py`
Result: 14 passed, 0 failed (real Microsoft Edge, temporary profile, local
synthetic HTML only).

Checks:
- Extraction returns text (147 chars, 5 nodes).
- Heading present.
- Paragraph present.
- Unicode present (Cafe with accents).
- Hidden excluded (display:none).
- Hidden excluded (visibility:hidden).
- Aria-hidden excluded.
- Input value excluded.
- Textarea excluded.
- Contenteditable excluded.
- Script excluded.
- Style excluded.
- Noscript excluded.
- Duplicate collapsed (1 occurrence).