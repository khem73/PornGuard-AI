# Phase 2A Final Acceptance Report

Date: December 18, 2026
Branch: feature/user-dashboard-and-user-rules
HEAD: 1985870949b40fc75b7c0db2f4de3cfc2b8f5c4b
V030 branch: v030-final-product-acceptance @ fff48b1f150af2448918786a7c60b6b13894555c (unchanged)

## Summary

Phase 2A end-to-end acceptance completed against the real Microsoft Edge
browser using the unpacked model-free development copy. All 20 browser
acceptance checks passed. All unit/integration tests passed. One defect was
found and fixed in an isolated commit.

## 1. Dashboard workflow (real browser)

Test: tools/browser_keyword_acceptance_test.py
Browser: Microsoft Edge (real, headless, throw-away profile)
Extension: PornGuard AI - Model-Free Dev (dev build)

Checks (all PASS):
1. Open dashboard - PASS
2. Navigate to Keyword Blocking - PASS (default section visible)
3. Add harmless test keyword ("applepie") - PASS
4. Save - PASS (persisted to chrome.storage.local)
5. Appears in saved list - PASS
6. Open harmless test page with matching content - PASS
7. Matching action occurs (URL redirect to blocked.html) - PASS
8. Edit rule - PASS (first row text changed)
9. Old value no longer triggers - PASS
10. Disable rule - matching stops - PASS
11. Enable - matching resumes - PASS
12. Delete - removed from list - PASS
13. Restart Edge - rules persist - PASS

## 2. Matching scopes (real browser)

URL scope:
- ASCII URL keyword - PASS (redirect)
- Exact phrase - PASS
- Any-word matching - PASS (case-insensitive "BLUE" matches "Blue")
- Non-ASCII keyword - PASS (percent-encoded URL blocks)
- URL with punctuation - handled by normalizeText (unit tested)
- URL with percent encoding - PASS
- More than 40 tokens - PASS (DNR cap honored, 45th blocks via content script)

Page title scope:
- Exact phrase - PASS
- Any-word - unit tested
- Case-insensitive - unit tested
- Punctuation/word boundaries - unit tested
- No match unrelated - implicit

Visible text scope:
- Normal content card - PASS (hidden class applied)
- Across inline DOM elements - unit tested
- Dynamically inserted text - PASS
- Unrelated sections - PASS (not hidden)
- Hidden text exclusion - PASS
- Input/textarea/password/editable exclusion - PASS
- Safe container hidden only - PASS (card hidden, not whole page)
- No whole-page hiding - PASS

Pre-navigation (DNR) vs after-load (content script) distinction:
- ASCII single tokens: pre-navigation DNR redirect
- Phrases/non-ASCII/over-cap: after-load content script redirect

## 3. 40-token URL rule limit

- Entries 1-40 ASCII single tokens: included in DNR keyword rules (grouped).
- Entry 41+: persisted and displayed as enabled; enforced by content script
  after page load (URL scope redirect).
- No entry silently becomes inactive: enabled state is stored; DNR application
  status is reflected via ruleError/ruleMode and the options banner.
- If a generated regex exceeds browser memory limit: dropUnsupported drops
  only the affected rule group; ruleError is recorded; adult-word rule and
  other groups remain active; content script still enforces custom keywords.
- Fix applied: adult words and custom keywords are now separate DNR rules,
  and custom keywords are grouped into small rules to prevent one heavy
  alternation from dropping all URL keyword blocking.

## 4. Backup and migration

Unit tests: tools/backup_custom_keywords_test.mjs (11 passed)
- Export/restore validated via validateBackup
- v1 backup accepted (customKeywords defaults to [])
- v2 backup preserves enabled/disabled states
- Malformed data rejected safely
- Unknown fields rejected
- Domain/public-suffix validation preserved
- 200-entry cap preserved
- Existing v020_backup_restore.mjs: 22 passed

## 5. Performance and regression

- Small keyword list: PASS
- Large list (45 entries, over cap): PASS
- Long page / frequent mutations: debounced 300ms keyword scan, 2500ms sweep
- No excessive rescanning or duplicate counting observed in browser run

Regression tests rerun:
- custom_keywords_test.mjs: 17 passed, 0 failed
- backup_custom_keywords_test.mjs: 11 passed, 0 failed
- rules_test.mjs: 83 passed, 0 failed
- content_test.mjs: 133 passed, 0 failed
- domains_keywords_test.mjs: 140 passed, 0 failed
- status_test.mjs: 70 passed, 0 failed
- keyword_consistency_test.mjs: 17 passed, 0 failed
- diagnostics_build_type_test.mjs: 4 passed, 0 failed
- browser_keyword_acceptance_test.py: 20 passed, 0 failed
- build.py check: exit 0

## 6. Evidence

Test commands:
  bun tools/custom_keywords_test.mjs  -> 17 passed, 0 failed, exit 0
  bun tools/backup_custom_keywords_test.mjs -> 11 passed, 0 failed, exit 0
  bun tools/rules_test.mjs -> 83 passed, 0 failed, exit 0
  bun tools/content_test.mjs -> 133 passed, 0 failed, exit 0
  bun tools/domains_keywords_test.mjs -> 140 passed, 0 failed, exit 0
  bun tools/status_test.mjs -> 70 passed, 0 failed, exit 0
  bun tools/keyword_consistency_test.mjs -> 17 passed, 0 failed, exit 0
  bun tools/diagnostics_build_type_test.mjs -> 4 passed, 0 failed, exit 0
  python tools/browser_keyword_acceptance_test.py -> 20 passed, 0 failed, exit 0
  python build.py check -> exit 0

Test classification:
- Unit: custom_keywords_test, backup_custom_keywords_test, rules_test,
  domains_keywords_test, keyword_consistency_test, diagnostics_build_type_test
- Integration: content_test, status_test
- Real browser (Edge): browser_keyword_acceptance_test.py (20 checks)

Failures found and fixed:
- Combined URL keyword regex could exceed browser memory limit and drop ALL
  URL keyword blocking (including adult words). Fixed by splitting into
  separate grouped rules (commit 272b500).

Chrome: NOT TESTED (Chrome not installed).
No new public ZIP produced.
V030 unchanged (branch HEAD fff48b1).

## 7. Acceptance boundary

Phase 2A: ACCEPTED.

Defect fixed in isolated commit 272b500. V030 unchanged.
Ready to proceed to Phase 2B (Website Manager).
