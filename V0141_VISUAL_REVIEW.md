# v0.14.1 Visual Review of Refreshed Screenshots

Date: 15 December 2026
Reviewer: coding agent, by direct inspection of the 16 PNG files.
Scope: `V014_UI_SCREENSHOTS/` only. No UI code was changed.

## 1. Result

All 16 screenshots were opened and inspected one by one.

- Blocking defects: **none found**.
- Cosmetic defects: **4 found**, all low severity. They are listed in section 3.
- Every screenshot shows the correct extension version `0.14.1`.

## 2. What was checked

| Area | Check | Result |
| --- | --- | --- |
| Version text | Options header shows `AI content blocker · version 0.14.1` in all 8 options captures | PASS |
| Status pill | Each state shows the correct colour dot and text | PASS |
| Status pill | Wording matches the state: off, ready, AI unavailable, rules unavailable, block page missing | PASS |
| Error banner | Dark banner shows only in the two rules-failure states and carries a **Try again** button | PASS |
| Banner hidden | No banner in the ready, disabled, AI-unavailable or partial captures | PASS |
| Popup states | 6 popup captures; toggle, dot, status line and both buttons all visible | PASS |
| Popup text | No clipping, no overlap, no cut words at 320 px width | PASS |
| Focus ring | `options_focus_switch` and `popup_focus_switch` show a clear keyboard outline on the toggle | PASS |
| Narrow width | `options_rules_unavailable_narrow` (768 px) stacks the cards in one column, no horizontal scroll | PASS |
| Block page | Desktop 1280x800 and mobile 390x844 both show the shield, title, reason line, feature row, quote, both buttons and the settings link | PASS |
| Contrast | Text is readable on both the light options page and the dark popup and block page | PASS, by eye only |

## 3. Cosmetic defects found

These are small. None of them blocks the release. None were fixed, because the
user asked for no unrelated UI changes.

1. **Tall empty space in one card.** The **Adult content detection** card is
   taller than its text, so it lines up with the **How strict it is** card in
   the same row. The gap looks empty at the card bottom.
2. **Long browser error text is tight.** In `options_partial` the browser error
   sentence runs close to the **Try again** button. It wraps and stays readable,
   but the right edge is tight.
3. **Wide label and control gap at 768 px.** In the narrow capture, the labels in
   the **How strict it is** card sit far from their drop-downs and toggles.
4. **Number format is not the same everywhere.** The popup shows `501395` with
   no thousands separator. The audit documents write `501,245` for the big list
   and `501,395` for the total. The number is correct; only the format differs.

## 4. Limits of this review

- The review is by eye on static images. It does not test hover, animation,
  screen reader output or high contrast mode. Those stay **NOT TESTED**.
- The captures are viewport shots, so the bottom of the options page is cut off
  in most images (`Commitment` heading only). That is a capture choice, not a
  UI defect. `options_operational_full.png` shows the whole page.
- Chrome was not checked. **Chrome stays NOT TESTED.**

## 5. Conclusion

The refreshed screenshots show no blocking visual defect. The 0.14.1 UI can
stay as it is.
