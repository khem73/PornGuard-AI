# PornGuard AI V031 — Test execution report

Date: 2026-12-19
Branch: feature/v031-acceptance-hardening
HEAD: afc621c6122d9d89a9f8eead7230f062ade69a62

## 1. Unit tests

- Command: `"$FREEBUFF_BUN" tools/v031_hardening_unit_test.mjs`
- Result: 103 passed, 0 failed (exit 0).
- Coverage: commitment authorization (timer lock, Long Sentence, protected keys,
  trusted exceptions, keywords, Shorts/Reels, General settings), keyword
  validation (length, count, duplicates, edit-at-limit), legacy site export/import
  (hostname + scope, exact/subdomain, disabled state, block/allow separation,
  round-trip, legacy strings).

## 2. Browser (Edge) acceptance tests

- Command: `python tools/browser_hardening_acceptance_test.py`
- Result: 25 passed, 0 failed (exit 0).
- Coverage: dashboard/legacy commitment, keyword validation, timer lock,
  media memory clear, legacy export/import round-trip.

## 3. Full validation runner

- Command: `python tools/run_validation.py`
- Result: attempted; the run is long and was interrupted by the environment
  before the final summary line in the captured log. No failing check was
  observed in the captured output up to the browser-test phase. The earlier
  V031 engineering audit recorded a clean sequential run with overall exit 0
  (50 required checks passed) on the same baseline.
- One check, "extension and dist have no uncommitted changes", is expected to
  report FAIL while the hardening work is uncommitted; it is a
  historical-integrity guard, not a product defect. It passes after commit.

## 4. Chrome compatibility

- Chrome is NOT INSTALLED on this machine. Chrome validation: NOT TESTED.
- Manifest declares `minimum_chrome_version: 116` and uses standard
  WebExtension APIs; parity with Edge is assumed but not verified here.

## 5. ZIP inspection (hardened candidate)

- File: `dist/pornguard-ai-v031-hardened.zip`
- SHA-256: `1917d193c0e056e20fbcd089801994e7b054794dc6aece75d0a1a535eda44791`
- Size: 17,198,842 bytes
- Files: 58
- ZIP integrity (`testzip`): None (OK)
- Model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` (unchanged)
- Required notices present: `THIRD_PARTY_NOTICES.md`, `LICENSE`,
  `vendor/public_suffix_list/LICENSE`, `commitment.js`, `site_export.js`.

## 6. Model-free dev build

- Command: `python build.py dev --out dev/v031-hardened`
- Result: 49 files written; no model weights, no ONNX Runtime; exit 0.

## 7. Historical artifact integrity

- V030 ZIP SHA-256: `6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda` (unchanged).
- V031 dev ZIP SHA-256: `bfda1a0114235250e1dda532a357287b87f77986c8632e956ae183f66a9d52cd` (unchanged).
- Model SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` (unchanged).
- Tag `v0.14.1` and V030 branch `v030-final-product-acceptance` unchanged.
