# LB-13 Source-Informed Interface and Test Inventory

Date: 2026-12-25
Branch: `remediation/lb13-provenance-and-replacement-20261225`
Baseline: `b1affaec013a63a4e753342eaa5a94da95f6bce3`
Classification: SOURCE-INFORMED REVIEW MATERIAL — NOT A CLEAN-ROOM SPECIFICATION.
Audience: independent specification reviewer / project maintainer only.
Restriction: do not provide this document or the disputed source to the isolated replacement developer. A qualified reviewer must create and approve a separate behaviour-only specification.

## Why this document exists

The source-informed inventory records observable boundaries and existing test coverage so that the independent reviewer can decide what behaviour must be preserved and what can be retired. It is not proof of authorship, ownership, originality, or rights. It intentionally does not include source excerpts or algorithmic implementation instructions.

## Verified source files and baseline blob hashes

| Path | Blob SHA at baseline | Size |
|---|---|---:|
| extension/background.js | 76d0f78a9e22381541ac1fed48c65117a532abd1 | 46,597 chars |
| extension/content.js | 2873c707536961ad0ee06fefabc500676af1bbb0 | 54,889 chars |
| extension/moderation_policy.js | 15319820b5fa9a584e81d70ad00af12676987912 | 13,649 chars |
| extension/policy.js | 2002904449dbac008321bec71e7688c4c2aafec2 | 11,214 chars |
| extension/settings.js | c53ed553d5943c9431711d5a6f13b144f925ecd5 | 14,906 chars |
| extension/temporal_moderation.js | 2fc942e68a6a332a7148024ebad0f1ee54c0e1ad | 4,998 chars |
| extension/ai_orchestrator.js | 169d2d145833704a8e92e229bce4a8cb8ea234ae | 4,260 chars |
| extension/model_capabilities.js | 6dc4696c7b86aca247a61913fe4dacbc99b24b43 | 11,586 chars |
| extension/model_consensus.js | e7fa731051e84d4a2f1a765fc8c357f31ffff81e | 4,582 chars |
| extension/offscreen.js | 7f4f4cde392e3a386cbbf793f6d3bf254e4e21c8 | 23,469 chars |
| extension/manifest.json | aa40d9a424b8bd0331fc2c28678939b73fc7ecc1 | 1,556 chars |

The historical manifest also identifies `extension/content.css` and the tools/test/build files. This inventory does not narrow or supersede that broader historical scope.

## Module boundary inventory

### Browser worker and page integration

**`extension/background.js`**
- Manifest service-worker entry point.
- Owns extension message routing, classification requests, cached verdict lookup, engine status/warm-up, settings-driven rules, activity events, consent state, local-data deletion, and browser tab navigation for configured site-exit behaviour.
- Existing message types observed include: `aiSiteExit`, `closeBlockTab`, `classify`, `classifyData`, `activityEvent`, `resetActivity`, `rememberMedia`, `cachedVerdicts`, `engineStatus`, `warmUp`, `refreshBlocklist`, `signedUpdateStatus`, `applySignedUpdate`, `refreshRules`, `ruleStatus`, `clearLocalPrivacyData`, `forgetMemory`, `getPrivacyConsent`, and `resetPrivacyDisclosure`.
- Messages are validated before handling. Async handlers must return a response and keep the message channel open where required.
- Must preserve sender validation, origin-tab checks, allow-list checks, bounded inputs, and no-false-safe failure behaviour.

**`extension/content.js`**
- Manifest content script injected at document idle in all frames on matched web pages.
- Observes media elements, schedules image classification, caches/shared-deduplicates requests, applies visual moderation, and samples video frames where possible.
- Uses worker messages for classification, cached verdicts, activity events, and site-exit requests.
- Must not report unscanned or unavailable media as safe. Must stop or invalidate stale work when settings/site state changes.
- User-visible behaviours include status/unavailable notices, image treatment, video treatment, Shorts/Reels platform handling, and per-site allow-list behaviour.
- Content script is an IIFE with no public ES-module exports; its contract is browser DOM and runtime messaging.

**`extension/offscreen.js`**
- Offscreen document hosts the image-inference provider lifecycle and message endpoint.
- Public module export observed: `classifyImage(bytes, sensitivity, mime)`.
- Inference has a bounded deadline. Timeout, stale provider generation, unavailable provider, malformed/unsupported results, and late completions must remain explicit non-safe outcomes.
- Provider creation, disposal, queueing, lifecycle, and telemetry are internal implementation details and must not be copied into a clean-room spec unless independently justified by external behaviour.

### Moderation and policy contracts

**`extension/moderation_policy.js`**
- Exports policy version/constants, profile normalization, settings normalization/validation, evidence interpretation, and `moderate(evidence, options)`.
- Decision vocabulary: allow, blur, block, uncertain.
- Category vocabulary: ordinary, suggestive, explicit, uncertain.
- Invalid or insufficient evidence must not silently become a permissive decision.
- Reviewer must validate exact action semantics, reason codes, provenance fields, profile aliases, and default/custom settings against approved tests.

**`extension/policy.js`**
- Exports score validation, score-based verdict, evidence-based verdict, fresh-result validation, and remembered-result validation.
- Consumes validated evidence, moderation policy, and context-fusion behaviour.
- Cache compatibility depends on evidence freshness/expectation and moderation profile; invalid/stale entries must be rejected rather than treated as safe.

**`extension/settings.js`**
- Exports defaults, protected settings metadata, read/write/normalization, lock-state helpers, domain allow-list helpers, protection-state derivation, and protection-profile validation/application.
- Settings are persisted through browser local storage.
- Existing data migrations include legacy website-list values to structured entries.
- Save operations validate custom keyword and moderation settings and reject invalid patches.
- Compatibility requirement: upgrades must not silently discard user settings or weaken protection.

**`extension/temporal_moderation.js`**
- Exports duplicate-frame suppression, multi-frame decision aggregation, and a bounded frame queue.
- Empty/insufficient evidence, contradictory evidence, and uncertainty need explicit non-safe outcomes.
- Queue bounds and duplicate suppression are observable resource/behaviour constraints.

### AI orchestration and model contracts

**`extension/ai_orchestrator.js`**
- Exports `runCascade(input)`.
- Accepts primary and optional secondary classifier functions, thresholds, and optional secondary disposal callback.
- Returns a structured result with stage history, primary/secondary evidence, fused result, and captured error state.
- Secondary classification is conditional on ambiguity; provider failures must not be silently converted to safe.

**`extension/model_capabilities.js`**
- Exports model capability schema/constants, capability validation, label-score lookup, candidate metadata, and capability construction.
- A missing output label must remain missing (not be converted to score zero).
- Capability declarations include input/output contracts, classification type, calibration status, runtime, hardware, limitations, and distribution state.
- Candidate metadata includes models that are not approved for distribution. The existence of metadata is not a licence or distribution permission.

**`extension/model_consensus.js`**
- Exports prediction fusion and ambiguity evaluation.
- Invalid/unsupported/uncertain/disagreeing predictions must not produce a safe consensus.
- Category vocabulary observed: explicit, suggestive, safe, uncertain.
- Score values are accepted only when finite and within the expected normalized range.

## Manifest-level browser contract

The inspected manifest is Manifest V3, with a module service worker, options UI, popup, offscreen permission, local storage, declarative network rules, all-URL host permission and all-frame content script injection. The broad host permissions and injection scope require separate necessity and store-disclosure review; they are not endorsed by this inventory.

## Existing test assets located in the repository

Relevant test files present in the baseline tree include:
- `tools/model_capability_test.mjs`
- `tools/model_consensus_test.mjs`
- `tools/model_orchestrator_test.mjs`
- `tools/model_benchmark_test.py`
- `tools/model_free_bg_test.mjs`
- `tools/sprint15_moderation_integration_test.mjs`
- `tools/sprint16_reliability_test.mjs`
- `tools/sprint17_security_test.mjs`
- `tools/sprint18_phase_a_regression_test.mjs`
- `tools/policy_test.mjs`
- `tools/consent_integrity_test.mjs`
- `tools/consent_lifecycle_test.mjs`
- `tools/message_validation_test.mjs`
- `tools/settings_migration_test.mjs`
- `tools/manifest_security_test.mjs`
- `tools/classification_contract_v2_test.mjs`
- `tools/context_fusion_test.mjs`
- browser/exact-package acceptance assets under `tools/exact_zip_*`, `tools/package_zip_*`, and the PHASE3 / V03x acceptance reports.

The historical contributor commit set itself introduced or modified several of the listed tests. They are therefore provenance-affected assets, not automatically reusable clean-room acceptance tests. File presence is not evidence that tests currently pass. A reviewer must screen each test and fixture for copied implementation-derived expectations; the independent replacement should receive newly authored acceptance tests derived from the approved behaviour-only specification. Run any retained legacy tests only as supplemental regression checks after that screening.

## Required independent reviewer actions

1. Reconcile this inventory with the 49-path historical changed-file manifest and all later commits that touch those files.
2. Decide which public interfaces and behaviours are necessary for the product, and which historical behaviours should be retired.
3. Produce a fresh, minimal behaviour-only specification. Do not copy the prose above verbatim into the developer handoff without screening.
4. Define acceptance tests from externally observable requirements, not from internal function names or algorithm steps.
5. Screen test fixtures and test code for contributor-originated implementation expression before reuse.
6. Approve a clean-room developer handoff only after documenting the developer's non-access attestation and reviewer approval.

## Explicit non-claims

This is not a clean-room specification, independent originality report, copyright opinion, contributor assignment, licence, or release approval. The authoring assistant has seen the disputed source and is not eligible to claim isolated replacement authorship for this scope.
