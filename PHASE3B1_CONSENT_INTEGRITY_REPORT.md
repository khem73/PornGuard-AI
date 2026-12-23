# Phase 3B.1 Consent Integrity Report

Date: 23 December 2026
Branch: work/sprint32-product-remediation-20261222
Starting HEAD: 0e8656e4dcfe417dd2fd759e109f46b899a01699
New candidate SHA-256: 2391921341ba25f1c5ee5a56125754697446711a74dc15df0e1cc0b78f18fb16

## Fixes applied

1. Implicit-consent bypass eliminated:
   - normalizeOnboardingState no longer grandfathers legacy installs as accepted.
   - A missing or wrong-version disclosure record is not accepted.
   - completeOnboarding preserves existing privacyDisclosure and never grants consent.
   - saveOnboardingState merges existing consent when input omits it.
   - resetPrivacyDisclosure revokes consent and disables settings.

2. Content script gated before page processing:
   - privacyConsent flag loaded from onboarding storage.
   - sweep(), scheduleSweep(), enforceUrlKeywords() no-op without consent.
   - start() only scans when consent granted.
   - Storage change listener resumes scanning on consent grant and stops on revoke.

3. Skipped results corrected:
   - validVerdict() rejects result.skipped === true.
   - Skipped results do not enter cache, media memory, or scan counts.

4. Packaged domain rules disabled by default:
   - manifest.json declarative_net_request adult ruleset enabled: false.
   - applyRules enables only when consent and settings allow.

5. Onboarding copy corrected:
   - Removed "Welcome. You are protected.", "PornGuard AI is on.", "Nothing leaves your computer."
   - Replaced with protection-off, explicit acceptance, original-host fetch, local inference, host metadata, retention/deletion.

## Regression tests
- tools/onboarding_test.mjs: 6 passed.
- tools/consent_integrity_test.mjs: 7 passed.
- build check: OK.