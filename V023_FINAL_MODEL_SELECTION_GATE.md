# PornGuard AI V023 — Final Model Selection Gate

Date: 17 December 2026
Status: DECISION GATE. No model integrated. No weights downloaded.

## 1. Candidate status

| Candidate | Technical | Browser compat | Evidence | Redistribution | Dataset provenance | Blockers |
|---|---|---|---|---|---|---|
| NudeNet 320n | Suitable (baseline) | Existing Edge path | Production parity | UNRESOLVED (AGPL vs MIT) | Not public | Licensing |
| Owen XS | Promising | PASS Edge 159 | Measured (memory, benchmark, stability) | NOT CLEARED (MIT file, training data unresolved) | Proprietary scraped | Licensing |
| NotSoSafety Nano FP32 | Promising | PASS Edge 159 | 100-scan stability, benign fixtures | NOT CLEARED (fair-use risk) | Documented but fair-use | Licensing, preview |
| NotSoSafety Nano FP16 | Promising | PASS Edge 159 | Faithful to FP32 | NOT CLEARED | Same as FP32 | Licensing |
| NotSoSafety Nano INT8 | Rejected (quantization drift) | PASS Edge 159 | Drift up to 0.33 | NOT CLEARED | Same | Quantization + licensing |
| NotSoSafety Small | Possible | Not tested by us | Publisher only | NOT CLEARED | Not fully documented | Size, WebGPU, licensing |

## 2. Decision

No candidate has sufficient evidence and legal clearance to justify a controlled integration experiment at this time. It is acceptable to conclude that none is ready. Status: BLOCKED (legal) for all. Technical readiness: PARTIALLY VERIFIED for Owen XS and Nano FP32/FP16.
