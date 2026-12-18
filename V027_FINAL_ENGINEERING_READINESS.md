# V027 Final Engineering Readiness

Date: 18 December 2026
Branch: `v027-real-provider-validation`

## Answers

### 1. Does the model-free product still operate correctly?

Yes. `build.py dev` still creates a model-free copy with `provider: "none"`,
no models/vendor/offscreen runtime, and the existing model-free unit and Edge
tests pass in the full validation run (`V027_VALIDATION_RESULTS.md`). The only
shared change is the provider allowlist helper rename imported by
`background.js`; `provider_factory.js` remains lazy and has no model load or
network access at import time.

### 2. Does actual NudeNet inference work through the new provider factory?

Yes, verified in real Edge with the unchanged production provider and bundled
weights. `tools/browser_real_nudenet_pipeline_test.py`: **30 passed, 0 failed**;
warmUp ready, status metadata correct, 100/100 inference requests returned
valid verdicts, model load/disposal/reinit worked, extension reload recovered,
and failed initialization (missing model in a separate broken copy) returned
an error and never SAFE. See `V027_REAL_NUDENET_EDGE_PIPELINE_REPORT.md`.

### 3. Is the normalized evidence pipeline genuinely exercised with a real model?

Yes. In the real Edge test, 100/100 results carried valid normalized evidence
(schema `pornguard-evidence/1`, provider/model `nudenet-320n`, modelVersion
`v0.14.1`, status `ok`, consistent scores/category) and 100/100 matched the
shared policy boundary. Repeated runs were stable. All synthetic fixtures
classified `safe` with zero scores; this proves runtime execution and evidence
integrity, not detection accuracy, recall or precision.

### 4. Does timeout/recovery behave correctly?

Yes within the documented limits. `tools/v027_timeout_recovery_test.mjs`:
**42 passed, 0 failed**. `tools/browser_timeout_recovery_test.py` in real Edge:
**14 passed, 0 failed** (hung request timed out at 10,389 ms; stalled refusal
10.6 ms; late result ignored, no cache entry, fresh provider loaded next).
Privacy review: **27 passed, 0 failed**.

Limitation: the deadline does not cancel an ONNX Runtime Web WASM operation.
If a call blocks the event loop synchronously, the timer cannot fire until the
loop yields. No hard cancellation is claimed. For async hangs/slow promises the
deadline is effective.

### 5. Can another provider be registered without changing shared policy?

The architecture supports it: add an adapter that outputs normalized
`pornguard-evidence/1`, register one static entry in
`RUNTIME_PROVIDER_ALLOWLIST`, and pass all technical and rights gates. The
synthetic hypothetical adapter and research adapters show evidence-only
conformance through the factory dependency-injection seam without changing
`policy.js`. However, no alternative provider is registered in production now,
and no new provider is authorized until it passes both gates.

### 6. Which production limitations remain?

- NudeNet redistribution rights are unresolved; no public release is authorized.
- The timeout cannot cancel a blocking WASM run; a never-settling provider
  stays refused until the call settles or the offscreen page is closed.
- The runtime is still single-threaded WASM (1 thread) for CSP compatibility.
- Total Edge memory includes browser baseline; incremental model memory is not
  reliably measurable and is not claimed.
- Performance is host-load dependent; the saved 5-run set is consistent within
  its conditions, but absolute latency varies with host activity.
- The real-model Edge test used harmless synthetic fixtures only; no detection
  quality evaluation was performed (and none should be claimed).

### 7. Are any alternative model rights sufficiently established?

No. Owen XS, NotSoSafety Nano and NotSoSafety Small all remain **BLOCKED** for
public redistribution. Their licences for some components are declared, but
training-data rights, no-licence/fair-use reliance, export scope or provenance
remain unresolved. See `V027_CURRENT_MODEL_RIGHTS_STATUS.md`.

### 8. Is a controlled real-model integration experiment now justified?

NudeNet is already the existing production provider and its real runtime path
is now verified through the V027 factory architecture. No new alternative
model experiment is justified by the current evidence: the blocking issue for
alternatives is rights, not runtime feasibility. A new model should not be
integrated while its rights gate is blocked.

### 9. What remains blocked before public distribution?

- Written rights/licence resolution for NudeNet weights, ONNX export,
  training-data provenance and advertising-supported distribution route.
- Required notices/licence texts/source offer inside any future package (the
  frozen v0.14.1 ZIP currently lacks them; it was not modified).
- Qualified legal review of AGPL/Ultralytics questions.
- Any future provider replacement must pass the V027 release gates; no
  alternative has cleared rights.
- Public ZIP build, store submission and remote push remain unauthorized.

## Baseline preservation

- Frozen annotated tag `v0.14.1` unchanged
  (`cfe914774cfd17101e5109cf197cbb86f7da92d6`).
- Frozen model SHA-256 unchanged (`c15d8273…0f0f`).
- Frozen ZIP SHA-256 unchanged (`e259b0e5…cd0d`).
- No new model downloaded, no weights changed, thresholds unchanged, NudeNet
  preprocessing/score mapping unchanged, frozen v0.14.1 untouched.
