# PornGuard AI V022 — NotSoSafety Nano Precision Review

Date: 17 December 2026
Status: RESEARCH ONLY. INT8 rejected pending defensible quantization. FP32/FP16 research candidates only. No integration.

## 1. Reproduced results

Source: V016_NOTSOSAFETY_NANO_EXPERIMENT.md and V016_NANOSAFETY_VALIDATION_ADDENDUM.md (120 harmless synthetic fixtures, seed 20261216).

Reproduced (verified in docs):
- FP32/FP16 max output difference: 0.001801.
- INT8/FP32 mean drift: 0.0239.
- INT8/FP32 max drift: 0.3304.
- INT8/FP32 P95 drift: 0.1072.
- INT8 decision changes: 6/120.
- FP32/FP16 decision changes: 0.
- FP32/FP16 publisher-rule triggers: 18/120.
- INT8 publisher-rule triggers: 16/120.

## 2. Reproducibility

- FP32 repeated-run stability: 0 flips across 3 runs on 120 fixtures. VERIFIED.
- FP16 is a faithful proxy for FP32 (max drift 0.0018).
- INT8 drift is input-dependent and caused by quantization, not preprocessing or mapping.
- The 0.3304 max drift occurs on sexual/explicit for one aspect_variants fixture (FP32 0.5410 -> INT8 0.8714).

## 3. Limitations of the 120-fixture evaluation

- Only harmless synthetic drawings; no explicit/governed dataset.
- Recall, precision, TP, FN, FNR NOT MEASURED.
- Single run per variant for latency; browser preprocessing parity estimated only.
- Tiling path (aspect > 2.5) not tested in browser.
- Wilson intervals describe this finite set only, not real-world FPR.

## 4. Conclusions

- Retain FP32 and FP16 as research candidates only.
- Keep INT8 rejected pending a defensible quantization solution.
- Do not tune thresholds against these fixtures.
- Do not remove difficult benign fixtures.
- Do not integrate any variant.
- Legal status remains UNRESOLVED.
