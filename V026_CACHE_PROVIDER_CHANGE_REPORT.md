# V026 Cache and Provider Change Safety Report

Tool: `tools/v026_cache_provider_change_test.mjs`
Result: **37 passed, 0 failed**.

## Verified behaviours

### Cross-provider records

- NudeNet record accepted under NudeNet expectation; rejected under
  hypothetical `synthetic-grid-v1` expectation.
- NudeNet record rejected under Owen XS expectation.
- Owen XS research record accepted only under Owen identity; rejected under
  NudeNet.
- Nano research record accepted only under Nano identity; rejected under
  NudeNet and under hypothetical provider.
- Hypothetical record accepted only under its identity; rejected under NudeNet.
- Record whose stored verdict disagrees with current thresholds rejected
  (`invalid-record`).

All rejections return `error: "invalid-record"` with no verdict; background.js
deletes the record and rescans.

### Version, schema, expiry, corruption

Rejected as `invalid-record`: unknown model version, missing model version,
missing provider identity, missing model identity, mismatched model identity,
unsupported evidence schema version (`schemaVersion: 2`), expired record
(>30 days), implausibly future timestamp, bad timestamp, null/string records,
non-numeric scores, NaN score, stored `verdict: "safe"`.

Evidence validation rejects: unsupported schema (`pornguard-evidence/2`),
wrong provider, wrong model, wrong model version, corrupt score.

### Real background memory path

Using the V025 pipeline harness with the real `background.js`:

- Seeded old Owen XS explicit record for a URL: background rejects it, removes
  it and performs a fresh scan (response `safe`, provider called).
- Seeded matching NudeNet record: reused (`memory: true`, no provider call).
- Seeded NudeNet record with old model version `v0.13.0`: rejected and
  rescanned (provider called, response `safe`).

## No automatic score migration

There is no code that converts one model's scores into another model's scores.
A score is meaningful only together with provider, model, model version and
evidence schema. When provider identity changes, old records fail
`rememberedVerdict()` and are rescanned.

## Intended future model migration procedure

1. Complete the provider registration standard, technical approval and rights
   approval gate (`V026_MODEL_INTEGRATION_APPROVAL_GATE.md`).
2. Register the new provider with a new `id`, `model`, `modelVersion` and
   supported `evidenceSchema`; update `ai_config.js` only in an authorized
   production integration change.
3. `memoryExpectation()` automatically derives the configured provider, model,
   model version and schema version. Old records from a different identity are
   rejected and rescanned; no score reinterpretation occurs.
4. If the memory record shape changes, increment `schemaVersion` in
   `EVIDENCE_SCHEMA_VERSION`/record logic so old records fail closed.
5. Do not write conversion tables or threshold remapping. Optionally provide
   an explicit user-visible cache clear (`forgetMemory`) if desired; it is not
   automatic score migration.
6. Verify with mandatory conformance, golden parity, cache provider-change
   tests, Edge provider pipeline test and full validation. Do not build or
   publish a release ZIP in V026.
