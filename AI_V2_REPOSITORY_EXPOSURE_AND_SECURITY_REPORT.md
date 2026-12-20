# AI V2 Repository Exposure and Security Report

Date: 20 December 2026
Status: **AUDIT NOTE — NO HISTORY REWRITTEN — NO RELEASES DELETED**

## Historical model exposure

Previous repository audit identified NudeNet model weights in older public Git commits, tags and downloadable artifacts. This audit records the position; no remediation was performed.

| Location | Status | Action taken |
|---|---|---|
| Historical commits containing model weights | Possibly accessible | None (no rewrite without owner approval) |
| Public branches | To be audited | None |
| Tags | To be audited | None |
| Previous ZIP releases | To be audited | None |
| Public download locations | To be audited | None |
| Third-party notices | Present in current ZIP | Verified present |

Remediation options (require owner approval + legal review before any action): preserve with rights review, request removal via GitHub, or document. No force-push, no history rewrite, no tag/release deletion was performed.

## Security recheck

| Area | Status |
|---|---|
| Permissions and least privilege | Extension uses declared permissions; review ongoing |
| Local data handling | Counts only stored; no page text or image bytes stored |
| Content-script boundaries | Allowlist skips scanning on allowlisted hosts |
| Runtime isolation | Offscreen document runs model; content script does not |
| Build integrity | Model hash checked by private builder; not enforced by build.py (gap) |
| Model hash verification | Checked in private build; gap noted |
| Extension update mechanisms | Signed update present; review in V034 reports |

## Note

This report is an audit record. No destructive action was taken. Any remediation requires explicit owner approval and legal review.