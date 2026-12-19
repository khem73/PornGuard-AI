# PornGuard AI V031 — Shorts/Reels Platform Support Matrix

Date: 19 December 2026

| Platform | Status | What works | Partial / unverified | Unsupported |
|---|---|---|---|---|
| YouTube Shorts | PARTIAL | Synthetic DOM: shelf, card, nav, dynamic card, ordinary cards preserved, /shorts/ route player hidden + notice, cleanup | Live service DOM, account/region variations, lazy/virtualized feeds, A/B markup | Live compatibility not verified |
| Instagram Reels | PARTIAL | Synthetic: Reel card, nav, dynamic card, ordinary post/video/nav preserved, marker, /reels/ route player hidden + notice | Live service DOM, account/region variations | Live compatibility not verified |
| Facebook Reels | PARTIAL | Synthetic: Reel card, nav, dynamic card, ordinary post/video/nav preserved, marker, /reel/ route player hidden + notice | Live service DOM, account/region variations | Live compatibility not verified |
| Regular YouTube videos | SUPPORTED (synthetic) | Ordinary cards preserved; no false hiding | Live service not verified | n/a |
| Reddit media | NOT IN SCOPE | n/a | n/a | Not a supported surface |
| Other social media | NOT IN SCOPE | n/a | n/a | Not a supported surface |

## Notes

- Statuses are PARTIAL until live observations are recorded. Synthetic Edge
  fixtures (56/0) prove selector/route logic under test-controlled markup only.
- Master switch keeps saved platform choices when off.
- No login bypass or credential sharing was used.
- Live verification checklist is in V031_FINAL_ENGINEERING_AUDIT section 8.
EOF
echo done