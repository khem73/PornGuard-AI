# V029 Text Performance Report

## Micro-benchmark (Bun, MockClassifier)

Command: `bun tools/page_text_research/bench.mjs`

- small (34 chars): 1000 iters, avg 0.013 ms
- medium (1700 chars): 100 iters, avg 0.089 ms
- large (17000 chars): 10 iters, avg 0.919 ms

## Browser extraction (Edge)

Command: `python tools/browser_page_text_test.py`

- Extraction of 147 chars / 5 nodes: 0.4 ms (single run).
- Dynamic DOM and repeated mutations are debounced at 250 ms.

## Notes

- Model load is not applicable for the centroid model (no separate load step).
- Memory usage was not reliably measured beyond Edge process baseline.
- Measurements are synthetic; they do not predict performance on all real
  websites.