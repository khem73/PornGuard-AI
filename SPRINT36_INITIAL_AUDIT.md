# Sprint 36 Initial Audit

**Project:** PornGuard AI
**Sprint:** 36
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** 1ecc60c2677d831118a6242dd0c453873ff95405
**Report date:** 2026-12-21

## 1. Model identity

- Model: notsosafety-nano v0.10-preview.
- Revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5.
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
- Size: 19,870,256 bytes.
- Labels: 4.

## 2. Runtime integrity verification

Already implemented in extension/model_notsosafety.js:
- SHA-256 check before model initialization.
- Size check before model initialization.
- Input/output contract validation (pixels/probs, 1 input, 1 output).
- No duplicate logic needed.

## 3. Stale evidence identified

- browser_timeout_recovery_test.py: 4/14 pass (pre-existing harness issue).
- browser_lifecycle_test.py: references nudenet-320n.onnx (stale).
- browser_ai_acceptance_test.py: Edge-only harness; Chrome not tested.
- browser_smoke_chrome_report.json: may be stale.

## 4. Backlog items to address

- P1-1: Timeout recovery test harness.
- P1-2: Lifecycle test stale model reference.
- P1-3: Runtime model checksum (already implemented, verify with negative tests).
- P2-1: Vendored ONNX Runtime not version-pinned.
- P2-3: Chrome AI acceptance not run.