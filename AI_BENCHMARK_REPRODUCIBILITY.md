# AI Benchmark Reproducibility

**Project:** PornGuard AI
**Sprint:** 32
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Prerequisites

- OS: Windows 10/11 (x86-64) — tested environment.
- Browser: Google Chrome 159.0.8154.113 or Microsoft Edge 159.0.4402.72.
- Python 3.12 with websockets and pillow installed.
- Extension source at guardian-sprint27/extension (version 0.14.2).
- Model file: extension/models/notsosafety-nano.onnx (19,870,256 bytes, SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675).

## 2. Reproduce Chrome smoke test

```
cd guardian-sprint27
python tools/browser_smoke.py --browser chrome
```

Output: tools/browser_smoke_chrome_report.json (17 checks, selftest timings).

## 3. Reproduce Edge smoke test

```
cd guardian-sprint27
python tools/browser_smoke.py --browser edge
```

Output: tools/browser_smoke_edge_report.json (17 checks, selftest timings).

## 4. Reproduce AI acceptance test

```
cd guardian-sprint27
python tools/browser_ai_acceptance_test.py --headless
```

Output: tools/browser_ai_acceptance_report.json (100 checks, runtime metrics).

## 5. Reproduce model-free regression test

```
cd guardian-sprint27
python tools/browser_model_free_test.py
```

Output: console (20 checks).

## 6. Reproduce release manifest consistency

```
cd guardian-sprint27
python tools/release_manifest_consistency_test.py
```

Output: console (OK).

## 7. Reproduce licensing package test

```
cd guardian-sprint27
python tools/licensing_package_test.py
```

Output: console (22/22 pass).

## 8. Machine-readable results

- tools/sprint30_qualification_results.json (Sprint 30)
- tools/sprint31_remediation_results.json (Sprint 31)
- tools/sprint32_evaluation_results.json (Sprint 32, to be created)

## 9. What cannot be reproduced

- Accuracy metrics (no labelled evaluation set).
- Memory/CPU measurements (no profiler invoked).
- P95/P99 latency (insufficient samples).
- Cross-machine comparison (single machine only).