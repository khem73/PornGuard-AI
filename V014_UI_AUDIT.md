# v0.14 UI Audit and Visual Verification

Date: 15 December 2026
Browser: Microsoft Edge 159.0.4402.55 on Windows 11, temporary profile.
Evidence: `V014_UI_SCREENSHOTS/` (16 PNG files), `tools/browser_ui_report.json`,
`tools/browser_status_report.json`, `tools/browser_fallback_report.json`.

---

## 1. What was inspected

All screenshots show harmless test fixtures. No real account, feed or adult site
was used.

| Screenshot | State | How the state was made |
| --- | --- | --- |
| `popup_operational.png` | Enabled, AI ready, rules active | Real temporary profile with model |
| `popup_disabled.png` | Protection off | Real setting change in the test copy |
| `popup_ai_unavailable.png` | AI cannot run, site blocking still works | Real copy with the model file removed |
| `popup_rules_unavailable.png` | Site blocking off, AI still works | Synthetic storage state for the screenshot only |
| `popup_partial.png` | AI ready, sites blocked, no block page | Real Edge rule refusal with custom URL `http://[bad` |
| `popup_focus_switch.png` | Keyboard focus on the protection switch | Real Tab key in Edge |
| `options_operational.png`, `options_operational_full.png` | Enabled, AI ready, no rule banner | Real temporary profile with model |
| `options_disabled.png` | Protection off | Real setting change in the test copy |
| `options_ai_unavailable.png` | AI cannot run, site blocking still works | Real copy with the model file removed |
| `options_rules_unavailable.png` | Site blocking off, AI still works | Synthetic storage state for the screenshot only |
| `options_rules_unavailable_narrow.png` | Same state at 760 px width | Synthetic storage state for the screenshot only |
| `options_partial.png` | AI ready, sites blocked, no block page | Real Edge rule refusal with custom URL `http://[bad` |
| `options_focus_switch.png` | Keyboard focus on the first switch | Real Tab key in Edge |
| `blocked_desktop.png` | Block page at 1280 x 900 | `blocked.html?u=https%3A%2F%2Fexample.test%2F`, default settings |
| `blocked_mobile.png` | Block page at 390 x 844 | Same harmless test address |

## 2. Defects found by visual inspection and fixed

The DOM text tests in commit 5 passed, but the screenshots showed real UI defects.
All three were fixed in commit 6.

| # | Defect | Evidence | Fix | Status |
| --- | --- | --- | --- | --- |
| 1 | Options page showed the "Protection is locked." banner and an empty rule banner with **Try again** in normal use and disabled state | First screenshot run: banners visible while `hidden` was true | Add `.banner[hidden] { display: none; }` | VERIFIED fixed, `options hidden banners are not visible` |
| 2 | Switches had no visible keyboard focus ring and no accessible name | Tab focused an `opacity: 0` checkbox; name was empty | Add `:focus-visible` outline on the visible switch; add `aria-label` to popup, options, category and disabled premium switches | VERIFIED fixed, focus outline `solid 2px rgb(37, 99, 235)` and names present |
| 3 | **Try again** wrapped to two lines in the long partial-protection banner | `options_partial.png` first run | Add `flex: none; white-space: nowrap` to `.banner button` | VERIFIED fixed, button is one line in the final screenshot |

## 3. Final visual result

| Check | Result | Status |
| --- | --- | --- |
| Popup enabled text wraps cleanly inside the 300 px panel | 2 lines, no overflow, green dot | VERIFIED |
| Popup disabled, AI unavailable, rules unavailable and partial text | Correct dot and text, no overflow | VERIFIED |
| Options status pill and long rule banner | Wraps inside the banner, no horizontal overflow at 1280 px or 760 px | VERIFIED |
| Options hidden lock and rule banners | Not visible in operational and disabled states | VERIFIED |
| Status colours | Green for operational, grey for off, red for failed AI or failed rules, amber for partial | VERIFIED |
| Options full page layout | Cards, categories, lists and extended features show without overlap or horizontal scroll | VERIFIED |
| Block page desktop and mobile | Harmless host text, quote, both buttons and settings link show without overflow | VERIFIED |
| Keyboard tab order popup | Switch, Open settings, Clear media memory | VERIFIED |
| Keyboard tab order options | First switch, Sensitivity, Block style, reveal switch, Shorts switch, Adult switch | VERIFIED |
| Keyboard focus ring on switches | Visible 2 px blue outline on the switch track | VERIFIED |
| Accessible names on switches | Popup "Protection"; options names match the card labels | VERIFIED |
| UI capture automated checks | 24 of 24 pass | VERIFIED |

## 4. Not verified and limits

| Item | Status | Note |
| --- | --- | --- |
| Google Chrome UI | NOT TESTED | Edge only |
| Screen reader use | NOT TESTED | Accessible names and focus were checked in the browser DOM, not with NVDA or Narrator |
| High contrast mode, 200% display scaling, long translations | NOT TESTED | Only normal scaling and English text |
| Modal keyboard trap and Escape behaviour on options | NOT TESTED | Modal is not opened in the screenshot set |
| Real social feed blur | NOT TESTED | Synthetic pictures and fake DOM only |
| Rules-unavailable screenshot state | PARTIALLY VERIFIED | Storage state was injected in a test copy. The real refusal fallback is verified separately in `browser_fallback_report.json` (9 of 9) |
| Popup dark/light theme | PARTIALLY VERIFIED | Popup uses `color-scheme: light dark`; the captured Edge rendering is dark. Options page uses fixed light colours |

The custom URL `http://[bad` appears in the partial screenshots because that is the
harmless test value used to make Edge refuse the redirect rules. It is not a
shipped default.
