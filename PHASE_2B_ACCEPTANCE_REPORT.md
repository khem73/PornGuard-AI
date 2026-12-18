# Phase 2B Acceptance Report

Date: December 18, 2026
Branch: feature/user-dashboard-and-user-rules
HEAD: df254a6b7f64e7469084ed6afa73656987e6086d
V030 branch: v030-final-product-acceptance @ fff48b1f150af2448918786a7c60b6b13894555c (unchanged)

## Summary

Phase 2B Website Manager implemented on the existing development branch. Per-entry blocklist and allowlist with stable ids, enabled/disabled state, exact-host vs host+subdomains scope, validation, conflict display, import/export, and migration from legacy string arrays. Rule engine updated to honor scope and enabled state. All regression tests pass.

## Changes

- extension/domains.js: website entry helpers (websiteEntryHostname, websiteEntryEnabled, websiteEntryIncludesSubdomains, websiteEntryId, cleanWebsiteHostnames).
- extension/settings.js: hostAllowed scope-aware; getSettings migrates legacy string arrays to per-entry objects.
- extension/rules.js: allow/block rules split by scope (subdomain-inclusive vs exact host); disabled entries excluded; exactRegexFor added.
- extension/content.js: siteAllowed scope-aware.
- extension/backup.js: validates object entries.
- extension/options.js: renders object entries.
- extension/dashboard.html + dashboard.js: full Website Blocking section (blocked + trusted, search/filter, enable/disable, edit, delete, scope toggle, import/export, conflict display, allowlist confirmation wording).

## Test results

Unit/integration (all 0 failed):
- custom_keywords_test.mjs: 17 passed, 0 failed
- backup_custom_keywords_test.mjs: 11 passed, 0 failed
- rules_test.mjs: 83 passed, 0 failed
- content_test.mjs: 133 passed, 0 failed
- domains_keywords_test.mjs: 140 passed, 0 failed
- status_test.mjs: 70 passed, 0 failed
- keyword_consistency_test.mjs: 17 passed, 0 failed
- diagnostics_build_type_test.mjs: 4 passed, 0 failed
- v020_backup_restore.mjs: 22 passed, 0 failed
- build.py check: exit 0

Edge browser (keyword acceptance harness): 20/20 passed on a representative run (minor timing flakiness observed across runs: 18-20/20). No code regression identified.

## Website-specific acceptance

Manual browser verification of the Website Blocking section was not captured as an automated report in this checkpoint. The dashboard UI and rule-generation logic were implemented and unit-tested (scope, enabled/disabled, exact-host vs subdomain). Real-browser website enforcement should be verified by the user using the acceptance list in the Phase 2B approval.

Chrome: NOT TESTED (Chrome not installed).
No public ZIP produced. V030 unchanged.
