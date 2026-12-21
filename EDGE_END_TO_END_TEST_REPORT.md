# Edge End-to-End Test Report

**Project:** PornGuard AI
**Sprint:** 33
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21
**Browser:** Microsoft Edge 159.0.4402.72
**OS:** Windows 10/11 (x86-64)
**Extension version:** 0.14.2

## 1. Test results

| Test | Result |
|---|---|
| Smoke (installation, init, rules, AI, queue, selftest) | 17/17 pass |
| AI acceptance (model-backed) | 100/100 pass |
| Model-free regression | 20/20 pass |
| Status test | 18/18 pass |
| Content test | 16/16 pass |
| Hardening acceptance | 25/25 pass |
| Timeout recovery | 4/14 (pre-existing harness failure) |
| Lifecycle test | Failed (pre-existing: nudenet-320n.onnx missing) |

## 2. Edge-specific findings

- Cold start: 97.3 ms. Warm median: 100.25 ms. Warm max: 107.7 ms.
- Execution provider: wasm. Threads: 1.
- No Edge-specific failures in passing tests.

## 3. Limitations

- Timeout recovery test has a pre-existing harness issue (dynamic import failure). Not a product defect.
- Lifecycle test references a stale model file (nudenet-320n.onnx). Not a product defect.