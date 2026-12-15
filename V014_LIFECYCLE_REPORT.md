# v0.14 Lifecycle and Recovery Report

Date: 15 December 2026
Browser: Microsoft Edge 159.0.4402.55, temporary profile.
Evidence: `tools/browser_lifecycle_report.json` (22 of 22 checks passed,
15 December 2026 10:03:34).

---

## 1. Method

`tools/browser_lifecycle_test.py` starts real Edge processes with a new temporary
profile. It loads a throw-away copy of `extension/` and a temporary helper
extension. The helper has the `management` permission only to disable and enable
the test copy. It is not part of the release package.

The test also uses a test-only copy with `declarativeNetRequestFeedback` and
`probe.html`. No normal Edge profile, real account or real website is used.
Every DNS name is mapped to 127.0.0.1. Media fixtures are synthetic.

## 2. Verified scenarios

| Scenario | Result | Status |
| --- | --- | --- |
| Fresh install loads redirect rules | 66 dynamic rules, mode `redirect`, no error | VERIFIED |
| Fresh install enables adult ruleset and safe search rule | Ruleset `adult` on; search page matches; control page clear | VERIFIED |
| Fresh install popup is operational | Green dot, "AI ready", 501,395 sites, 66 rules | VERIFIED |
| Closed offscreen page reports not ready and not unavailable | `ready: false`, `unavailable: null` | VERIFIED |
| Popup reopens the AI after the offscreen page closes | Green and "AI ready" again | VERIFIED |
| Browser restart restores rules and ruleset | 66 rules, mode `redirect`, adult ruleset on, safe search matches | VERIFIED |
| Browser restart keeps saved settings | Sensitivity `high` and custom message kept | VERIFIED |
| Browser restart keeps valid memory and drops corrupted memory | Valid record returned; corrupted record omitted | VERIFIED |
| Browser restart counts only the valid remembered record | `remembered: 1` | VERIFIED |
| Browser restart removes the corrupted record from disk | Only valid URL remains | VERIFIED |
| Popup recovers the AI after browser restart | Green and "AI ready", 1 flagged item | VERIFIED |
| Extension reload restores rules | Same 66 rules and adult ruleset | VERIFIED |
| Extension reload restores the AI | Green and "AI ready" | VERIFIED |
| Extension reload keeps valid memory | `remembered: 1` | VERIFIED |
| Helper can disable the extension | `management.setEnabled(false)` works | VERIFIED |
| Disabled extension has no active targets | No chrome-extension targets for the copy | VERIFIED |
| Re-enabled extension restores rules | 66 rules, adult ruleset, safe search | VERIFIED |
| Re-enabled extension restores the AI | Green and "AI ready" | VERIFIED |
| Missing model still blocks with site rules | Adult ruleset on; search matches; control clear | VERIFIED |
| Missing model popup is red and says site blocking still works | Red dot and correct text | VERIFIED |
| Restored model and reload make the popup operational | Green and "AI ready" | VERIFIED |
| Restored model classifies a synthetic picture | Safe verdict for a synthetic blue picture | VERIFIED |

## 3. Related checks

| Check | Result | Evidence |
| --- | --- | --- |
| Real rule-refusal fallback in Edge | 9 of 9 checks pass | `tools/browser_fallback_report.json` |
| Status states in popup and options | 18 of 18 checks pass | `tools/browser_status_report.json` |
| UI screenshots and keyboard checks | 24 of 24 checks pass | `tools/browser_ui_report.json` |
| Memory unit tests phases 1 to 5 | All pass | `tools/memory_test.mjs` |

## 4. Real rule-refusal fallback (direct Edge test)

The test sets a custom redirect URL to `http://[bad`. The options URL check and
the extension URL regex accept it, but Edge refuses it with:

`Rule with id 4 does not provide a valid URL for action.redirect.url key.`

Edge then confirms:

- the worker falls back to plain block rules;
- `ruleMode` becomes `block`, `ruleCount` stays 66;
- no refused redirect rule remains;
- a curated adult domain matches a plain `block` action;
- a real navigation to a blocked domain is stopped with `net::ERR_BLOCKED_BY_CLIENT`
  and does not show the block page;
- the popup shows amber partial protection: "The AI is ready. Sites are blocked,
  but the block page cannot show.";
- the options page shows the rule banner with the browser error;
- clearing the custom URL restores redirect mode with no error and a green popup.

This is a real browser refusal, not an injected storage state.

## 5. Not tested and limits

| Item | Status | Note |
| --- | --- | --- |
| Browser restart with real user profile and real browsing data | NOT TESTED | Temporary profile only |
| Timer lock and long sentence lock across restart | NOT TESTED | Not part of this lifecycle test |
| 12-hour alarm and remote blocklist across restart | NOT TESTED | `REMOTE_BLOCKLIST_URL` is empty |
| Chrome lifecycle | NOT TESTED | Edge only |
| Extension update from 0.14.0 to 0.14.1 through a store | NOT TESTED | No new ZIP was built |
| Real feed blur after restart | NOT TESTED | Synthetic picture classification only |
