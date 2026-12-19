# Phase 2B Real-Edge Acceptance Report

Date: December 19, 2026
Branch: `feature/user-dashboard-and-user-rules`
Code HEAD tested: `6c310af` (fix + harness commits; this report follows in the next commit)
Baseline at start of work: `f888ee945e79b3efc5027869b9a15117125ef723` (matched the reported Phase 2B HEAD, working tree clean)
V030 branch: `v030-final-product-acceptance` @ `fff48b1f150af2448918786a7c60b6b13894555c` (unchanged)

Browser: Microsoft Edge 159.0.4402.55 (`Edg/159.0.4402.55`), headless new, throw-away profile.
Extension under test: `python build.py dev` model-free development copy (`PornGuard AI - Model-Free Dev`, version 0.14.1). The throw-away copy adds the test-only `declarativeNetRequestFeedback` permission (for `testMatchOutcome`) and one test-only hook to force a rule-update failure. No production file has either.
Network: every host is an RFC 2606 `.test` name mapped to 127.0.0.1 by Edge `--host-resolver-rules`. A local HTTP server returns harmless fixture pages. No external request is made. Test entries are deleted at the end and the temporary profile is removed.

## 1. Branch baseline

- Startup checks confirmed branch `feature/user-dashboard-and-user-rules`, HEAD `f888ee9`, no tracked working-tree changes, V030 at `fff48b1`.
- Commits added during this work:
  - `8ce6d70` Fix Website Manager defects found in real-Edge acceptance
  - `6c310af` Stabilize keyword Edge harness and add Website Manager Edge acceptance harness
  - report commit (this file)

## 2. Website Manager real-Edge acceptance results

Automated harness: `tools/browser_website_acceptance_test.py`.
Report: `tools/browser_website_acceptance_report.json` (141 checks, 0 failed).
Repeat runs: 3 consecutive full runs, each 141 passed / 0 failed. Repeat reports are in `evidence/phase2b/stability/web_run_*.json` and `web_final.json`.

Each scenario records separate evidence for:

- **saved** - entry in `chrome.storage` after the dashboard action;
- **applied** - dynamic DNR rule present in `chrome.declarativeNetRequest.getDynamicRules()`;
- **request** - a real navigation in Edge lands on `blocked.html` or loads the local fixture;

A host is never called protected just because it appears in the table.

### Dashboard functionality

| Item | Result | Evidence |
|---|---|---|
| Add website | PASS | row in table, storage object `{id, hostname, enabled, includeSubdomains, createdAt}`, rule applied |
| Edit website | PASS | storage updated, old rule removed, new rule added, old host loads, new host blocked |
| Delete website | PASS | storage and rule removed, navigation loads |
| Search and filter | PASS | search text, Active/Disabled status filter, scope filter all filter rows correctly |
| Enable and disable entries | PASS | disabled entry storage flag false, rule removed, navigation loads; enable restores rule and block |
| Add trusted exception | PASS | bypass confirmation wording shown, entry saved, allow rule priority 300 applied, navigation allowed |
| Edit trusted exception | PASS | after defect fix: storage updated, old allow rule removed, new allow rule added |
| Delete trusted exception | PASS | storage and allow rule removed, host loads as a normal site |
| Scope button changes exact to subdomains | PASS | storage scope changed, subdomain block rule applied, child host blocked |

### Domain enforcement

| Item | Result | Evidence |
|---|---|---|
| Exact-host matching | PASS | exact rule has no subdomain prefix; root blocked, `sub.` host loads and has no DNR match |
| Host plus subdomain matching | PASS | root and `www.` subdomain blocked; rule uses subdomain regex |
| Root domain versus subdomain | PASS | both directions tested (root only, root + subdomains, subdomain under allowed parent) |
| Unrelated similarly named domain | PASS | `notenforce-sub.test` loads; `enforce-sub.test.evil.test` has no site rule match |
| Uppercase and trailing-dot normalization | PASS | `Enforce-Sub.Test.` stored as `enforce-sub.test`; `WWW.Upper-Test.TEST.` stored as `upper-test.test`; uppercase URL blocked |
| Invalid domain rejection | PASS | `not a domain`, `http://`, `-bad.test`, `bad..test` show `Invalid domain` and change no settings |
| Public-suffix rejection | PASS | `co.uk`, `com`, `github.io` rejected for blocked sites; `co.uk` rejected for trusted sites with no bypass prompt |

### Allowlist behaviour

| Item | Result | Evidence |
|---|---|---|
| Same hostname in blocklist and allowlist | PASS | both entries kept; both rules exist; allow priority 300 wins; host loads; conflict displayed |
| Parent-domain allowlist with narrower blocked subdomain | PASS | block rule exists; allow wins; host loads; dashboard shows `Conflict: ... Allowlist has precedence` |
| Parent-domain blocklist with narrower trusted subdomain | PASS | parent and other subdomain blocked; trusted subdomain and its own subdomain load; no false conflict warning |
| Disable allowlist entry and verify block resumes | PASS | allow rule removed; effective match is block rule priority 200; navigation blocked; re-enable asks bypass confirmation and restores allow |
| Dashboard explains bypass and scanning | PASS | static warning text in Website Blocking section matches required wording; confirmation dialog contains the same wording on add, enable and edit-conflict paths |

### Persistence and imports

| Item | Result | Evidence |
|---|---|---|
| Browser restart | PASS | blocked and trusted objects identical before/after restart; rules re-applied; block and exception enforced; dashboard lists entries |
| Settings migration | PASS | legacy string arrays become objects with id/enabled/includeSubdomains/createdAt; duplicate strings collapse; rules applied; navigation works; survives another restart |
| Backup export and restore | PASS | settings page export downloads schema v2 JSON with object entries including scope; restore through settings page restores lists, re-applies rule, removed host blocked again |
| Malformed import | PASS | bad JSON and bad schema backups show `Invalid backup`, Apply disabled, existing settings unchanged |
| Duplicate entries | PASS | bulk preview counts duplicate and normalizes case/trailing dot; single add shows `Already in list`; legacy duplicate collapses |
| Import failure preserves settings | PASS | malformed backups leave settings byte-equal; 200-entry cap refuses bulk import and single add with message and keeps existing 200 entries |

### Rule application, failure handling and cleanup

| Item | Result | Evidence |
|---|---|---|
| Invalid DNR update rejected | PASS | `updateDynamicRules` with invalid regex throws; previous dynamic rules exactly equal before/after; navigation still blocked |
| Failed rule update recorded, old rules kept | PASS | forced failure made `ruleMode=failed` with `ruleError` containing the error; previous working dynamic rules and block still active |
| Recovery after failure | PASS | after clearing the failure, refresh returns `ruleMode=redirect`, no error, new rule applied |
| Cleanup | PASS | test entries removed, test rules gone, storage lists empty |

## 3. Exact commands and outputs

From `guardian/`:

```
python tools/browser_website_acceptance_test.py --out tools/browser_website_acceptance_report.json
...
TOTAL: 141 passed, 0 failed
report: tools\browser_website_acceptance_report.json
```

Repeat runs:

```
web_run_1 exit=0 TOTAL: 141 passed, 0 failed
web_run_2 exit=0 TOTAL: 141 passed, 0 failed
```

```
python tools/browser_keyword_acceptance_test.py --out tools/browser_keyword_acceptance_report.json
...
TOTAL: 22 passed, 0 failed
report: tools\browser_keyword_acceptance_report.json
```

Unit and integration regression suite (Bun):

```
custom_keywords_test         exit=0  17 passed, 0 failed
backup_custom_keywords_test  exit=0  11 passed, 0 failed
rules_test                   exit=0  83 passed, 0 failed
content_test                 exit=0  133 passed, 0 failed
domains_keywords_test        exit=0  149 passed, 0 failed
status_test                  exit=0  70 passed, 0 failed
keyword_consistency_test     exit=0  17 passed, 0 failed
diagnostics_build_type_test  exit=0  4 passed, 0 failed
v020_backup_restore          exit=0  22 passed, 0 failed
python build.py check        exit=0  OK: the package looks ready to zip
```

`domains_keywords_test` increased from 140 to 149 checks because 9 new checks cover `classifyHost` object entries, exact/subdomain scope and disabled entries.

## 4. PASS / FAIL / NOT TESTED per acceptance area

| Acceptance area | Result |
|---|---|
| Dashboard: add/edit/delete/search/filter/enable/disable/trusted add/edit/delete | PASS |
| Domain enforcement: exact, subdomain, root vs sub, lookalike, normalization, invalid, public suffix | PASS |
| Allowlist: same host, parent allow + narrower block, parent block + narrower allow, disable resumes block, bypass explanation | PASS |
| Persistence: browser restart, migration, backup export/restore, malformed import, duplicates, failed import preserves settings | PASS |
| Saved vs applied vs request evidence for each enforcement case | PASS |
| Rule update errors recorded; failed update preserves working rules | PASS |
| Phase 2A keyword harness stable repeat runs | PASS |
| Compatibility: manifest minimum, DNR limits, existing protections | PASS |
| Chrome real-browser testing | NOT TESTED (Chrome is not installed on this machine) |
| Image/video AI scanning | NOT TESTED in this harness (model-free dev build; unchanged code, existing `content_test` 133 passed) |

## 5. Screenshots and evidence

- `evidence/phase2b/dashboard-websites.png` - Website Blocking section with blocked entries.
- `evidence/phase2b/dashboard-conflicts.png` - Trusted Exceptions section with bypass wording, Conflict notice and both lists.
- `evidence/phase2b/dashboard-before-restart.png` - dashboard before browser restart.
- `evidence/phase2b/dashboard-after-restart.png` - dashboard after browser restart.
- `evidence/phase2b/stability/` - JSON reports for repeat keyword and website runs.
- `tools/browser_website_acceptance_report.json` - full check list and baseline evidence from the website harness.
- `tools/browser_keyword_acceptance_report.json` - full check list from the keyword harness.

## 6. Rule-application and enforcement results

- Baseline dynamic rules: 66 rules, IDs 1-66, priorities 90/100/260, `ruleMode=redirect`, no `ruleError`; static ruleset `adult` enabled (502 rules); Edge reports 329,498 available static rules.
- Existing protections intact: `pornhub.com` still matches the packaged adult list; `example.org` still has no match; `/nude-pics` still matches the adult URL keyword rule; custom keyword content scanning still hides a matching card on a normal page.
- For each website entry the harness waited for the exact dynamic rule (priority, action, subdomain vs exact regex) before navigating, then verified the real request result.
- Allowed requests: allow rule priority 300 won over block rule priority 200, and real navigation loaded the fixture page.
- Failed rule update: direct invalid DNR update was rejected with rules unchanged; forced `applyRules` failure recorded `ruleMode=failed` and `ruleError`, kept previous working rules, and recovered on refresh.

## 7. Phase 2A regression stability

Previous harness used fixed sleeps (`asyncio.sleep(1.5 - 2.0)`) after dashboard actions and before checks. These raced:

- the settings write and the debounced (`RULES_DEBOUNCE_MS = 400`) dynamic rule rebuild;
- the content-script keyword scan (debounce and mutation scan after page load);
- the content-script URL redirect after load for non-ASCII keywords.

That produced occasional 18-20/20 results with no code defect.

Changes: every step now waits for observable state - dashboard row text, stored settings, the exact dynamic rule present/absent, or the page/DOM state (`blocked.html`, hidden class, overlay). No assertion was weakened. The harness now also checks that the URL keyword rule is applied before navigation, and that editing replaces the old rule. It has 22 checks (2 added rule-state checks).

Result: 5 consecutive full runs on the final code, each **22 passed, 0 failed** (repeat reports: `evidence/phase2b/stability/kw_*.json`).

## 8. Defects found and isolated corrective commits

Commit `8ce6d70` (with `tools/domains_keywords_test.mjs` additions):

1. **Trusted exception Edit threw and saved nothing.** The conflict check I added read `trustedSites[idx]` before `const idx` was declared. The prompt opened, returned the new host, then the handler threw. Fixed by computing the index before the conflict check. Found by probe after real-Edge edit failed.
2. **Conflict display missed allowlist coverage and did not refresh.** It only compared identical hostnames and was only recomputed when the trusted table rendered. Now an enabled trusted entry that covers a blocked host (same host or parent with subdomains) is shown as a conflict, the status refreshes with both tables, and add/edit confirmations use the same rule. Both entries are still kept; allowlist precedence is unchanged.
3. **`classifyHost` ignored object entries and scope.** It called `hostInList` on raw items, so per-entry objects normalised to an empty string. Now uses `websiteEntryMatches` with enabled state and exact/subdomain scope; 9 new unit checks added.
4. **Migration called `saveSettings` from inside `getSettings`.** This started a second migration of the same stored strings before the first write finished. Now the migrated settings are written directly to storage once.

Commit `6c310af`: stabilized Phase 2A Edge harness and added the Phase 2B website Edge harness and evidence.

## 9. Compatibility and technical checks

- Manifest `minimum_chrome_version` is `116`; extension version `0.14.1`.
- DNR limits: `buildRules` uses `limit = 5000`; the baseline uses 66 dynamic rules, and website entries plus custom keyword chunks stay far below 5,000 (the guaranteed dynamic quota for Chrome 116). The code does not rely on the higher dynamic quota available in later Chrome versions. The only static ruleset is `adult` (502 rules), which is within Chrome 116 static limits.
- Rule IDs: the sequential ID allocator is unchanged from Phase 2A. For existing legacy settings the allow rules produce the same rules and IDs as before. Adding website entries adds rules and can renumber the rules that come after them, because every apply rebuilds the list deterministically. Existing website, keyword, adult list, category, and content-scan protections remain present.
- No AI model, threshold, detection logic or allowlist precedence policy was changed. The V030 branch and frozen model are unchanged.

## 10. Updated known limitations

- Chrome is NOT TESTED (not installed). Only Microsoft Edge 159 was exercised.
- The Edge harness adds a test-only permission and failure hook to its throw-away copy only. The production manifest and code have no test hook.
- Image/video AI scanning is not exercised in these Edge website tests because the dev copy is model-free. Keyword content-scan bypass by a trusted exception was verified; AI scanning uses the same `siteAllowed()` path and existing `content_test` (133 checks) passes.
- Dynamic rule IDs are assigned sequentially per apply (pre-existing design); IDs of later rules can change when website entries are added or removed.
- Conflict display now flags any blocked host covered by an enabled trusted exception. A parent blocklist with a narrower trusted subdomain is intentional and is not flagged as a conflict.
- Public-suffix validation uses the bundled PSL snapshot; test domains are reserved `.test` names.
- No public ZIP was made. NudeNet licensing remains unresolved and out of scope.

## 11. V030 confirmation

`v030-final-product-acceptance` remains at `fff48b1f150af2448918786a7c60b6b13894555c`. No Phase 2C work, new features, remote services or AI changes were made.
