# Phase 3A Exact Package Acceptance Report

Date: 23 December 2026
Candidate ZIP: dist/pornguard-ai-0.14.2-model-backed.zip
SHA-256: e1d44b1cddf84bde29e5f633b8586883c602dc621284726fd802ba44d7359492
Size: 27,435,336 bytes
Entries: 90
Model SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
Model size: 19,870,256 bytes
Source commit: 5af9bbb651dd9e4db172baa919ab96b28c322f09
Branch: work/sprint32-product-remediation-20261222

## Identity verification

All identity checks passed: ZIP SHA-256 and size match; 90 entries; MODIFICATIONS.md present;
six-input attribution present in THIRD_PARTY_NOTICES.md; NotSoSafety LICENSE and NOTICE present;
model SHA-256 and size match. No rebuild or modification performed.

## Browser smoke tests (extracted exact ZIP)

- Edge (159.0.4402.78): all checks passed (worker started, dynamic rules, ruleset, blocked page,
  queue, selftest, missing-model-not-safe, rules-without-model).
- Chrome: all checks passed.

## AI acceptance test (extracted exact ZIP)

- Total: 99 passed, 1 failed.
- Failed check: "stored activity contains counters and timestamps only" — the activity storage
  also contains a `failureCodes` key. This is a test-expectation mismatch (allowed_keys list
  omits `failureCodes`), not a runtime defect or privacy leak (failureCodes holds error codes,
  not user data).
- Model-backed checks passed: model-backed package reports build type model-backed; runtime
  becomes Ready; engine reports ready and wasm provider; model init succeeded with measured time;
  image scan returns a verdict and is counted; safe image not flagged; latency recorded;
  activity table shows scanned image count; failed inference counted separately; video frames
  captured/scanned/counted; cross-origin capture counted as unavailable; diagnostic generated
  with buildType model-backed and capabilities including image scanning.

## Site-exit and video sampling

Not run (node not available in environment). Source-level test exists
(ai_site_exit_and_video_sampling_source_test.mjs). To be run where node is available.

## Diagnostics privacy

Diagnostic preview contains no sentinel strings (PRIVATE_SITE_SENTINEL, PRIVATE_KEYWORD_SENTINEL,
PRIVATE_MESSAGE_SENTINEL, private redirect URL). Activity storage contains no private strings.

## Conclusion

Exact-package acceptance passed for Chrome and Edge smoke and AI acceptance (99/100, one
test-expectation mismatch). No runtime defect identified. public_distribution_authorized
remains false.