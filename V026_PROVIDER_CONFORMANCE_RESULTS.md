# V026 Provider Conformance Results

Commands (from `guardian/`):

```
"${FREEBUFF_BUN:-bun}" tools/v026_provider_factory_test.mjs
"${FREEBUFF_BUN:-bun}" tools/v026_provider_conformance_test.mjs
"${FREEBUFF_BUN:-bun}" tools/v026_adapter_gate_test.mjs
"${FREEBUFF_BUN:-bun}" tools/v026_provider_lifecycle_test.mjs
"${FREEBUFF_BUN:-bun}" tools/v026_security_test.mjs
```

## Mandatory conformance summary

`tools/v026_provider_conformance_test.mjs` runs `runMandatoryConformance()`
against real shared modules (`evidence.js`, `policy.js`, `queue.js`,
`provider_factory.js`). All adapters are synthetic/test providers under
`tools/`; no weights are loaded.

| Adapter | Type | Policy verdicts allowed? | Checks passed | Failed | Requests |
| --- | --- | --- | --- | --- | --- |
| `nudenet-320n` synthetic | production-equivalent metadata + real `evidenceFromLabels`/policy | yes | 61 | 0 | 24 |
| `mock-conformance` | existing V025 conforming mock | yes | 60 | 0 | 24 |
| `owen-xs` synthetic | research only | no (evidence-only) | 50 | 0 | 19 |
| `notsosafety-vision-nano` synthetic | research only | no (evidence-only) | 50 | 0 | 19 |
| `synthetic-grid-v1` hypothetical | test only | yes | 60 | 0 | 24 |

Total: **281 passed, 0 failed, 110 requests**. The adapter acceptance gate
checks: **6/6 passed**.

Each suite covers:

- A metadata, initialization, repeated init, missing provider, init failure,
  invalid configuration/factory config, unsupported model version;
- B valid safe/explicit/suggestive results (policy-approved adapters) or valid
  evidence with no numeric policy verdict (research adapters), unknown,
  malformed, invalid numeric output, wrong dimensions, unsupported class,
  missing evidence, inference error;
- C dispose, reinitialize after dispose, timeout, delayed response, stale
  result, queue saturation (`busy`), error recovery, duplicate requests, shared
  queue reuse;
- D evidence/policy: valid normalized evidence, unsupported schema, unknown
  provider, model mismatch, unsupported model version, invalid score, invalid
  bounding box, invalid dimensions, unknown/unsupported/missing evidence
  rejected or never SAFE.

## Factory tests

`tools/v026_provider_factory_test.mjs`: **50 passed, 0 failed**.

- NudeNet remains default in `ai_config.js` (provider/model/modelFile/labelCount
  unchanged); sensitivity thresholds unchanged (`low [0.45,0.75]`,
  `medium [0.3,0.6]`, `high [0.18,0.45]`).
- `APPROVED_PROVIDERS` registry lists only `nudenet-320n`.
- Approved metadata: `id nudenet-320n`, `model nudenet-320n`,
  `modelVersion v0.14.1`, `evidenceSchema pornguard-evidence/1`, capabilities
  `input: image-bytes`, `output: detection`, `regions: true`.
- Descriptor validation rejects missing provider, bad id/model/version/schema/
  capabilities and missing lifecycle methods.
- Factory rejects model-free config, unregistered Owen/Nano/synthetic configs,
  null config, missing provider id, model mismatch, loader id mismatch, missing
  loader, invalid module, invalid descriptor, descriptor metadata mismatch and
  invalid loader schema.
- Dependency-injected loader creates/loads/reuses/disposes one provider cleanly.

## Adapter acceptance gate tests

`tools/v026_adapter_gate_test.mjs`: **9 passed, 0 failed**. Confirms:

- passing registered adapter accepted;
- adapter without conformance test fails (`missing conformance test`);
- registered provider without record fails;
- failed conformance fails;
- failed metadata check fails;
- research records do not fail the gate when not production-ready;
- `productionReady` without conformance test fails.

## Provider lifecycle tests

`tools/v026_provider_lifecycle_test.mjs` (real `offscreen.js`/`background.js`
through the V025 pipeline harness with a temporary test provider):
**37 passed, 0 failed**.

Verified: status metadata and approved flag; one provider instance loaded once
across repeated requests; `setProvider`/`initProvider`/provider fields in
messages ignored; disposal during pending work yields `stale-provider` (not
safe); provider disposed once on close; second close does not dispose again;
reinitialization after disposal; failed initialization reported and recovery;
malformed/invalid/missing evidence/provider errors never safe; queue
saturation; duplicate request correlation.

## Registration standard

See `V026_PROVIDER_REGISTRATION_STANDARD.md`. A provider without a conformance
test fails the adapter acceptance gate. Initialization success alone is not
production readiness.
