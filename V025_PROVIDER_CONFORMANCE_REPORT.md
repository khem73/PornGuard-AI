# PornGuard AI V025 — Provider Conformance Report

Date: 18 December 2026
Status: FRAMEWORK IMPLEMENTED. No real model integrated.

## 1. Deliverables

- `tools/v025_provider_conformance.mjs` — reusable conformance framework
  and deterministic mock adapter.
- `tools/v025_provider_conformance_test.mjs` — framework runner plus the
  200-request workload.

The framework imports the real `extension/evidence.js`,
`extension/policy.js` and `extension/queue.js`. It does not reimplement
their rules. A future adapter provides a factory
`createProvider(scenario, options)` and must pass the same checks.

## 2. Checks covered

### A. Initialization
- successful initialization; repeated initialization returns the same session;
- initialization failure is reported;
- missing provider (factory returns null) is detected;
- supported model version passes; unsupported model version is rejected by
  `validateEvidence(..., {allowedVersions})`.

### B. Inference
- valid safe / explicit / suggestive results;
- unknown result (`status: "unknown"`) never safe;
- failed inference returns an error;
- malformed output (no evidence) rejected;
- invalid numeric score (NaN) rejected as `invalid-score`;
- wrong tensor dimensions (`inputDims: [0,-1]`) rejected as `invalid-dims`;
- unsupported classes never safe (`unsupported-evidence`);
- missing evidence rejected (`missing-evidence`).

### C. Lifecycle
- dispose marks provider not ready and blocks safe answers;
- reinitialize works;
- dispose during pending inference rejects the stale answer through a
  generation gate;
- timeout is reported as an error;
- delayed inference resolves valid;
- worker failure is not safe; worker recovery returns a valid verdict;
- queue saturation (shared queue, max 8) returns `{error:"busy"}`; queue
  drains to length 0;
- stale result rejected by generation gate;
- duplicate concurrent requests both get correlated answers.

### D. Policy
- valid evidence reaches shared validation and `verdictFromEvidence`;
- unknown evidence never SAFE;
- error evidence never SAFE;
- unsupported evidence never SAFE;
- remembered verdicts are validated;
- malformed remembered verdicts are rejected;
- cached results cannot bypass validation; inconsistent category is rejected.

## 3. Actual results

Command: `"$FREEBUFF_BUN" tools/v025_provider_conformance_test.mjs`
Exit code: **0**
Result: **43 passed, 0 failed**

- Conformance suite: 38 checks passed, 0 failed, 24 classify calls.
- 200-request deterministic workload: 200 requests total
  - 60 sequential valid (safe/explicit/suggestive, 20 each);
  - 16 concurrent valid through the real shared queue (2 batches of 8);
  - 120 invalid scenarios (unknown, error, malformed, invalidScore,
    wrongDims, unsupportedClass), all rejected and never safe;
  - 4 concurrent provider failures, all rejected and never safe.
  - Verdicts observed: safe 20, explicit 20, suggestive 20 (sequential) +
    valid concurrent batches.

All 200 requests succeeded or failed closed exactly as expected; no invalid
request became safe.
