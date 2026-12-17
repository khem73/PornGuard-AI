# PornGuard AI v0.17 — Validation Runbook

Date: 17 December 2026
Status: **RESEARCH ONLY. No production functionality changed.**

## 1. Prerequisites

- Bun installed (`bun` or `$FREEBUFF_BUN`).
- Python 3 with `pytest` if used.
- Microsoft Edge installed for browser smoke tests.
- No model weights required for the model-free validation path.

## 2. Ordered validation sequence

1. Bun tests:
   ```
   bun test
   ```
2. Python research tests:
   ```
   cd guardian
   python tools/model_research/tests.py
   ```
3. Nano harmless-fixture analysis (requires weights in `C:/Temp/pg-notsosafety-research`):
   ```
   cd guardian
   python tools/model_research/analyze_nano.py
   ```
4. Browser smoke test (model-free):
   ```
   cd guardian
   python tools/browser_smoke.py
   ```
5. Edge lifecycle/fallback/model-free/content tests from `tools/browser_smoke.py` and related scripts if present.

## 3. Notes

- Detect missing tools by checking command availability before running.
- Preserve individual exit codes. A combined runner should return non-zero if any required check fails.
- Do not run network-dependent update tests against real servers.
- Do not commit generated browser profiles or test artifacts.
- Model weights stay outside the repository.

## 4. Internal demo

The model-free build is suitable for internal demonstration. It returns `ai-unavailable` and performs no image fetch. No adult site visit is required for validation.