# V027 Provider Registration and Release Gates

Status: active engineering checklist for any future model provider.
No new model is authorized for production integration by this document.

A provider must pass **all** technical gates (part A) **and** all licensing
gates (part B) independently. Passing every technical gate never marks a
licensing gate as passed. Passing a licensing gate never replaces a technical
test. Record both parts in the provider's release approval record with
evidence links, dates and exact artifact hashes.

## Part A - Technical gates (all required)

| # | Gate | Required evidence |
| --- | --- | --- |
| 1 | Exact pinned model revision | Repository/release revision, file name, byte size and SHA-256 of each artifact, checked into the approval record. No floating download URL. |
| 2 | Verified model input | Exact input names, types, shapes, colour order, normalisation and preprocessing from the model metadata; checked against the adapter code. |
| 3 | Verified model output | Exact output names, types, shapes, label order and meaning; unknown labels and malformed rows handled fail-closed. |
| 4 | Correct adapter | Adapter converts only model-specific output to normalized `pornguard-evidence/1`; shared policy is not changed for model-specific labels. |
| 5 | Valid normalized evidence | `validateEvidence()` passes for valid output; invalid, NaN, out-of-range, missing, unknown, unsupported and malformed cases fail closed and never become SAFE. |
| 6 | Full provider conformance | `runMandatoryConformance()` in `tools/v026_provider_conformance.mjs` passes with 0 failures; adapter acceptance gate passes for all registered providers. |
| 7 | Golden policy parity where applicable | Golden parity tests pass for the adapter/preprocessing; any intentional policy change is separately approved and documented. |
| 8 | Real browser execution | Real temporary Edge build (not a synthetic provider) executes the full message path: content/probe -> background -> offscreen -> factory -> provider -> ONNX Runtime/browser runtime -> evidence -> policy -> response. |
| 9 | Preprocessing parity | Browser preprocessing matches the reference implementation/tests for the model (resize, pad, crop, channel order, scale). |
| 10 | Measured latency | Cold load, first inference, warm median, P95 and max measured in real Edge with a repeatable method, at least 5 runs where practical. |
| 11 | Memory assessment | Total Edge process-tree memory and JS heap measured; incremental model memory claimed only if reliably measurable. |
| 12 | Provider disposal | Disposal releases resources once; double close does not dispose twice; reinitialization works; pending work from an old generation returns stale error, never a verdict. |
| 13 | Timeout and recovery | Bounded inference deadline, explicit timeout error, no SAFE on timeout, late result ignored, no stale cache write, stalled-provider refusal, queue bounds preserved, recovery rules documented and tested. |
| 14 | Cache compatibility | Cache records carry provider/model/modelVersion/schema; old or mismatched records are rejected and rescanned; no automatic score conversion between models. |
| 15 | Privacy review | No page URL, image bytes, image score or diagnostic leak in errors/status/timeouts; no new telemetry, external request, duplicate inference or stale cache write. |

Technical gate 8 is not satisfied by V026-style tests that replace
`model_nudenet.js` with a synthetic provider. Use
`tools/browser_real_nudenet_pipeline_test.py` as the reference for real
provider + real weights validation and `tools/browser_timeout_recovery_test.py`
as the reference for timeout/recovery in Edge.

## Part B - Licensing gates (all required, independent)

| # | Gate | Required evidence |
| --- | --- | --- |
| 1 | Source-code licence | Licence text, copyright holder, obligations and compatibility with project distribution. |
| 2 | Base-model licence | Upstream architecture/pretrained weights licence, notices, modification conditions (e.g. Apache-2.0 NOTICE, AGPL-3.0). |
| 3 | Weight licence | Explicit licence covering the exact fine-tuned weight artifact, not only package metadata or repository label. |
| 4 | ONNX export permission | Whether the licence covers the ONNX export and who produced it. |
| 5 | Training-data provenance | Named datasets/sources, collection basis and any documented restrictions or opt-outs. |
| 6 | Redistribution rights | Rights to copy code, weights and ONNX files in the intended distribution route. |
| 7 | Required notices | Exact licence texts, attribution, NOTICE files, source offer and where they must appear in the package/UI. |
| 8 | Intended distribution route | Store, package, advertising-supported distribution and network-use obligations reviewed (e.g. AGPL section 13 questions). |

### Notes that must not be collapsed

- A permissive repository/weight licence (MIT or Apache-2.0) does not by
  itself establish rights for all training data.
- A dataset's MIT/Apache label may cover packaging or annotations only, not the
  images or the artists' works.
- Source-attribution records (e.g. credits for openly licensed sources) do not
  establish rights for data used without a licence or under a fair-use claim.
- Package metadata (e.g. a PyPI MIT label) must not be assumed to cover a
  separately downloaded weight file.
- Fair-use or opt-out statements are not redistributable content licences.

## Approval record template

For each candidate record:

- Provider id, model id, modelVersion, evidence schema.
- Artifact revision, file sizes and SHA-256 values.
- Part A gates: pass/fail/not-run with test command, date, result counts and
  report link. Unrun tests are **not-run**, never pass.
- Part B gates: pass/fail/unresolved with primary-source links and document
  date. No legal conclusion is implied by engineering records.
- Final decision: allowed for production runtime? allowed for public
  distribution? Only "yes" when both parts are complete and accepted by the
  project owner; otherwise **BLOCKED**.

## Current status snapshot (V027)

| Candidate | Part A technical | Part B licensing | Overall |
| --- | --- | --- | --- |
| NudeNet 320n (existing) | Frozen production provider; V027 real Edge pipeline and timeout/recovery validated; conformance/golden parity passed | Unresolved (AGPL/MIT conflict, weight/export/training rights) | **BLOCKED for new public distribution**; remains existing provider only |
| Owen XS | Research adapter, synthetic conformance only; no real browser/weights run | Training-data rights unresolved | **BLOCKED** research only |
| NotSoSafety Nano | Research adapter, synthetic conformance only; no real browser/weights run in V027 | Fair-use/no-licence data reliance unresolved | **BLOCKED** research only |
| NotSoSafety Small | Not integrated; no artifact/conformance/browser/perf validation | Same unresolved data basis | **BLOCKED** not integrated |
