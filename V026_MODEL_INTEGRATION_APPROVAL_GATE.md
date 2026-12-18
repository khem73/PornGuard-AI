# V026 Model Integration Approval Gate

Two independent gates are required for production integration:
**A. Technical approval** and **B. Rights and distribution approval**.

No legal clearance is claimed. No rights holders were contacted. No licences
were purchased. No new model weights were downloaded in V026.

## Candidate status table

| Candidate | A. Technical approval | B. Rights and distribution approval | Overall V026 status |
| --- | --- | --- | --- |
| NudeNet 320n (existing production) | Existing production provider. Conformance: synthetic NudeNet 61/61, factory/lifecycle/golden parity passed. Edge provider pipeline passed with deterministic test provider; existing Edge smoke/lifecycle tests pass for frozen model. Preprocessing unchanged; thresholds unchanged. | Source-code licence (AGPL/MIT) unresolved for redistribution; model-weight licence/distribution rights unresolved; dataset provenance unresolved; attribution/redistribution review incomplete. | **BLOCKED for rights gate.** Remains existing production provider at frozen v0.14.1 checkpoint; no change authorized. |
| Owen XS | Research-only. Synthetic conformance 50/50 (evidence-only). Real browser compatibility, preprocessing, performance, memory, accuracy evaluation not performed with weights; no real integration test. | Training-data provenance unresolved; model-weight licence and ONNX export/redistribution rights unresolved. | **BLOCKED.** Research only. |
| NotSoSafety Nano FP32 | Research-only. Synthetic conformance 50/50 (evidence-only). No weights integrated; real browser/preprocessing/performance/memory/accuracy not validated. | Fair-use training data basis noted in research; model-weight licence, ONNX export rights, redistribution rights, attribution obligations unresolved. | **BLOCKED.** Research only. |
| NotSoSafety Nano FP16 | Not validated. Same synthetic adapter evidence-only; no FP16 artifact validation, preprocessing or performance measurement. | Same unresolved rights as Nano; FP16 distribution/export rights unresolved. | **BLOCKED.** Research only. |
| NotSoSafety Nano INT8 | Excluded pending quantization investigation; not validated. | Same unresolved rights; quantized derivative redistribution rights unresolved. | **BLOCKED.** Excluded. |
| NotSoSafety Small | Not downloaded or integrated; no artifact review, conformance, browser, performance or accuracy evaluation. | Licence, weight rights, provenance and redistribution not documented. | **BLOCKED.** Not evaluated. |
| Hypothetical `synthetic-grid-v1` | Synthetic test-only adapter; conformance 60/60. | Not a real model; no rights review applicable; test use only. | **Test only, not registered.** |

## A. Technical approval requirements (for future integration)

- Provider conformance passed (`runMandatoryConformance`).
- Browser compatibility tested in a real temporary Edge build through the
  message pipeline.
- Preprocessing validated for the model's real inputs.
- Performance measured.
- Memory measured.
- Accuracy evaluation performed on appropriate fixtures.
- Error, timeout, unknown, unsupported and malformed behaviour verified as
  never SAFE.

## B. Rights and distribution approval requirements

- Source-code licence documented.
- Model-weight licence documented.
- ONNX export rights documented.
- Dataset provenance investigated.
- Redistribution rights established for intended use.
- Attribution obligations documented.
- Intended distribution route reviewed (extension package, store, etc.).

## V026 technical readiness summary

- No new real model is technically ready for production integration.
- NudeNet is the only registered provider; V026 verifies its factory
  compatibility, golden parity and messaging path without changing default
  behaviour. Its rights gate is not passed/documented in V026.
- **No candidate has passed its rights gate.**
