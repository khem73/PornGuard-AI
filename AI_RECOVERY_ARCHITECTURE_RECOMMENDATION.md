# AI Recovery — Architecture Recommendation

Date: 2026-12-19

## Three paths compared

### A. Resolve and retain NudeNet
- Legal confidence: LOW (AGPL, no permission, CSAM data findings).
- Technical compatibility: HIGH (already integrated, parity tests, browser proof).
- Detection capability: HIGH (bounding boxes, 18 classes).
- Performance: Moderate (WASM, ~100-200ms).
- Size: ~? MB model + runtime.
- Maintenance: Low (upstream mostly inactive).
- Risk: HIGH (licence, data provenance).

### B. Replace with legally/technically suitable alternative
- Legal confidence: MEDIUM-HIGH (permissive candidates exist, but training data rights unresolved for all).
- Technical compatibility: MEDIUM (classification not detection; requires UI changes to blur whole element).
- Detection capability: MEDIUM (whole-image verdict, no regions).
- Performance: Better (smaller models, 3-22 MB).
- Size: 3-22 MB.
- Maintenance: MEDIUM (active upstreams).
- Risk: MEDIUM (no browser benchmarks, training data rights unverified, quality unmeasured).

### C. Develop/fine-tune own model
- Legal confidence: HIGH (if using licensed data).
- Technical compatibility: MEDIUM (requires training infra).
- Detection capability: depends on training.
- Performance: depends.
- Size: controllable.
- Maintenance: HIGH (ongoing training, evaluation).
- Risk: HIGH (cost, data, expertise).

## Recommendation

- **Primary path: B** (replace NudeNet with a permissive, browser-feasible classifier), with the understanding that training-data rights must be verified and no candidate is approved yet.
- **Fallback: A** (retain NudeNet) only if written permission and dataset assurance are obtained.
- **C** is a long-term option requiring resources and licensed data.

## Conditions for implementation

1. Owner approval of the chosen model.
2. Written licence confirmation (or AGPL acceptance) for the chosen model.
3. Training-data provenance verification.
4. Browser benchmark on target hardware.
5. No model download/redistribution until approval.