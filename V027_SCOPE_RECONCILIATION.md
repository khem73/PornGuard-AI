# V027 Scope Reconciliation Report

Date: 18 December 2026
Branch: `v027-real-provider-validation`
HEAD: `f7140d5730947ded42687a30826c70bf92c4636d`
Working tree: clean
Frozen v0.14.1 tag: `cfe914774cfd17101e5109cf197cbb86f7da92d6` (unchanged)

## 1. Repository verification

- Repository root: `guardian/`.
- Branch: `v027-real-provider-validation`.
- HEAD: `f7140d5` ("Add V027 final validation report").
- Previous commit: `4707321` ("V027: validate real NudeNet runtime, timeout recovery, and provider approval boundaries").
- Working tree: clean. No uncommitted changes.
- Recent commits follow V024 -> V025 -> V026 -> V027 (real provider validation).
- No branch named `v027-local-page-text-intelligence` exists. No tag named v027 exists.

## 2. Expected deliverables vs actual files

Expected deliverables for "Local Webpage Intelligence" (per the stated V027
objective inspired by the two uploaded IEEE papers):

| Expected file | Status |
| --- | --- |
| `V027_RESEARCH_PAPER_INTEGRATION_REVIEW.md` | MISSING |
| `V027_LOCAL_PAGE_TEXT_ARCHITECTURE.md` | MISSING |
| `V027_PAGE_TEXT_EVIDENCE_DESIGN.md` | MISSING |
| `V027_LOCAL_NLP_MODEL_RESEARCH.md` | MISSING |
| `V027_PAGE_TEXT_PRIVACY_AND_TEST_REPORT.md` | MISSING |
| `V027_PAGE_TEXT_CLASSIFICATION_LEARNING_GUIDE.md` | MISSING |
| `V027_PAGE_TEXT_PRODUCT_READINESS.md` | MISSING |
| `tools/page_text_research/` (research prototype) | MISSING |

Actual V027 files present:

- `V027_CURRENT_MODEL_RIGHTS_STATUS.md`
- `V027_FINAL_ENGINEERING_READINESS.md`
- `V027_FINAL_VALIDATION_REPORT.md`
- `V027_INFERENCE_TIMEOUT_AND_RECOVERY.md`
- `V027_NEXT_PHASE_ROADMAP.md`
- `V027_PROVIDER_APPROVAL_SEPARATION.md`
- `V027_PROVIDER_RELEASE_GATES.md`
- `V027_PROVIDER_TIMEOUT_PRIVACY_REVIEW.md`
- `V027_REAL_NUDENET_EDGE_BENCHMARK.md`
- `V027_REAL_NUDENET_EDGE_PIPELINE_REPORT.md`

Conclusion: none of the expected local-page-text deliverables exist. The V027
work that was actually performed is real NudeNet provider validation, not local
webpage intelligence.

Minor documentation inconsistency: `V027_FINAL_ENGINEERING_READINESS.md` refers
to `V027_VALIDATION_RESULTS.md`, which does not exist. The matching file is
`V027_FINAL_VALIDATION_REPORT.md`. This is a documentation reference issue only.

## 3. Implementation status (12 items)

Scope: local webpage-text intelligence (harmless text extraction, tokenization,
TF-IDF, local linear classifier, synthetic text tests, local-only processing,
no raw text in logs/storage, async/stale handling, temporary Edge integration,
research isolation, NLP feasibility). Each item is assessed against the actual
repository.

| # | Item | Status |
| --- | --- | --- |
| 1 | Harmless webpage-text extraction | NOT IMPLEMENTED |
| 2 | Bounded text processing | NOT IMPLEMENTED |
| 3 | Unicode normalization and tokenization | NOT IMPLEMENTED |
| 4 | TF-IDF feature generation | NOT IMPLEMENTED |
| 5 | Local linear-classifier research prototype | NOT IMPLEMENTED |
| 6 | Synthetic text fixture tests | NOT IMPLEMENTED |
| 7 | Local-only processing (page text) | NOT IMPLEMENTED |
| 8 | No raw text in logs, diagnostics or storage (page text) | NOT IMPLEMENTED |
| 9 | Asynchronous processing and stale-result handling (page text) | NOT IMPLEMENTED |
| 10 | Temporary Edge browser integration (page text) | NOT IMPLEMENTED |
| 11 | Research-only feature isolation from production (page text) | NOT IMPLEMENTED |
| 12 | Local NLP model feasibility research | NOT IMPLEMENTED |

Notes:

- No code, tests, fixtures, or documents reference "page text", "webpage
  intelligence", "tokenization", "TF-IDF", or a local NLP classifier.
- The repository does contain related, but separate, image-provider work from
  V026/V027: an offscreen runtime, a provider factory, normalized evidence,
  a bounded 10-second inference deadline, stalled-provider refusal, late-result
  dropping, and recovery logic. These serve image classification through
  NudeNet. They do not implement webpage-text intelligence.
- `extension/content.js` uses `textContent` only to set UI chip text. It does
  not extract webpage text for classification.
- `tools/model_research/` contains research on image models (NudeNet, Owen XS,
  NotSoSafety Nano/Small). It does not contain NLP or page-text research.

## 4. Research prototype verification

No research prototype exists. `tools/page_text_research/` is absent. Therefore:

- No prototype tests were run (none exist).
- No feature extraction or classification pipeline exists to inspect.
- No synthetic text fixtures exist.
- No network transmission claim can be made for a non-existent component.
- No classifier exists; there are no trained coefficients and no deterministic
  mock values. The question of "genuine trained coefficients vs. mock values"
  does not apply because no classifier exists.
- No production blocking can be triggered by a non-existent feature.

The existing image pipeline (NudeNet through the provider factory) is the only
runtime AI path. It is isolated from production thresholds and does not process
webpage text.

## 5. Branch discrepancy

The final branch is named `v027-real-provider-validation`, not
`v027-local-page-text-intelligence`. The executed V027 task was:

- Validate real NudeNet inference through the V026 provider factory in
  Microsoft Edge (real weights, real runtime, real offscreen page).
- Add a bounded 10-second inference deadline, stalled-provider refusal,
  late-result dropping, and provider retirement/recovery.
- Rename `APPROVED_PROVIDERS` to `RUNTIME_PROVIDER_ALLOWLIST` and separate
  technical runtime allowlisting from legal clearance.
- Update model-rights evidence and release gates.
- Run full validation (36/36 checks passed) and create the final validation
  report.

The "Local Webpage Intelligence" objective (inspired by the two uploaded IEEE
papers) was not executed in this branch. No commit, branch, or file in the
repository references it. The discrepancy is a scope mismatch between the
intended V027 goal and the work that was performed and committed.

Per the user's instruction, branch history is not changed. No rename, reset,
or rewrite was performed.

## 6. Reconciliation summary

Completed and verified (V027 real provider validation):

- Real NudeNet runtime validation in Edge: 30 passed, 0 failed.
- Edge timeout/recovery: 14 passed, 0 failed.
- Bun timeout/recovery: 42 passed, 0 failed.
- Bun privacy: 27 passed, 0 failed.
- Full validation runner: 36/36 passed, exit 0.
- Frozen v0.14.1 tag, model hash, and ZIP hash unchanged.
- Clean working tree at `f7140d5`.

Not implemented (local webpage intelligence):

- All 12 listed items.
- All 7 expected deliverable documents.
- `tools/page_text_research/` prototype directory.

Missing work (to be authorized separately before V028):

1. Research paper integration review document.
2. Local page-text architecture document.
3. Page-text evidence design document.
4. Local NLP model research document.
5. Page-text privacy and test report.
6. Page-text classification learning guide.
7. Page-text product readiness document.
8. A research-only prototype under `tools/page_text_research/` with harmless
   synthetic text fixtures, bounded processing, Unicode normalization,
   tokenization, TF-IDF features, a local linear classifier, local-only
   processing, no raw text in logs/storage, async processing with stale-result
   handling, and temporary Edge integration.
9. Research-only isolation from production (no production blocking, no
   threshold changes).

## Recommended next step

Do not begin V028 until the scope is reconciled. If local webpage intelligence
is still the goal, start a new branch (for example
`v027-local-page-text-intelligence` or `v028-local-page-text-intelligence`) and
execute that objective from scratch using only harmless synthetic text fixtures.
Keep it research-only, isolated from production, and do not download models,
datasets, or explicit material. Keep the existing `v027-real-provider-validation`
checkpoint intact.

## Constraints respected in this reconciliation

- No V028 work started.
- No models, datasets, or explicit material downloaded.
- No classifier integrated into production.
- No filtering or AI thresholds changed.
- No public ZIP built.
- Frozen v0.14.1 not modified.
- Existing clean checkpoint preserved (no reset, rewrite, or rename).