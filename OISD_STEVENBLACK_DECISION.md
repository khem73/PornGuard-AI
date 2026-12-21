# OISD and StevenBlack decision — Sprint 28

## StevenBlack hosts porn-only

- Licence: MIT (StevenBlack-hosts-license.txt shipped).
- Upstream attributions: preserved in THIRD_PARTY_NOTICES.md.
- Exact upstream revision: not individually pinned (merged list).
- Route selected: Route 1 (keep source) — subject to upstream attribution preservation.
- Status: PENDING INDEPENDENT REVIEW (revision not pinned).

## oisd nsfw

- Licence: GPL-3.0 (oisd-LICENSE.txt shipped).
- Exact upstream snapshot: not pinned.
- Route selected: neither route executed. Exclusion (Route 2) is the safer
  candidate to avoid GPL-3.0 contamination, but requires regenerating the merged
  blocklist without oisd input, which is not possible from the current merged
  artifact alone.
- Status: BLOCKED (GPL-3.0 compatibility and exact snapshot unresolved).

## Consequence
- No package may be declared publicly releasable until oisd status resolves.
- blocklist-meta.json records both sources; rebuild required if oisd excluded.
EOF
echo done