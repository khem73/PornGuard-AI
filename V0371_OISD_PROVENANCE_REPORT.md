# PornGuard AI V037.1 — OISD Provenance Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Investigation date: 2026-12-19

## 1. Source and build use

- Authoritative source: https://nsfw.oisd.nl/domainswild (project https://oisd.nl).
- Licence reference: https://github.com/sjhgvr/oisd/blob/main/LICENSE.
- The build script (`tools/make_big_list.py`) downloads the current feed with no version or snapshot identifier.
- The merged result is shipped as `extension/rules/adult.json` (501,245 domains) together with StevenBlack.

## 2. Evidence gathered (2026-12-19)

Fresh download on 2026-12-19:
- `curl -sL -o oisd_current.txt "https://nsfw.oisd.nl/domainswild"`
  - SHA-256: `0843f4dd4863cdf8dcdf600cf6b1d25ef5f2efc2317d2ec4deba8f938a63bee5`
  - Header version: `202612191508`
  - Header entries: 454,276
  - Parsed lines (excluding headers): 454,276
  - Licence text SHA-256 (upstream): `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986`
  - Shipped licence SHA-256 (`extension/third_party_licenses/oisd-LICENSE.txt`): `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986`
  - Licence text: exact match.

Shipped `extension/rules/adult.json` comparison:
- `adult.json` domains: 501,245
- `adult.json` ∩ current oisd feed: 443,384
- Shipped domains absent from current oisd feed: 57,861
- Current oisd domains absent from shipped `adult.json`: 10,892
- Shipped domains in neither current source: 1,914

## 3. Authoritative dated feed

- The oisd feed publishes a version header (`# Version: 202612191508`) on each response. This is a dated snapshot identifier.
- However, there is no immutable release URL or archived snapshot referenced by the project. The feed is mutable: a new version replaces the old one at the same URL.
- No dated feed URL or archive that reproduces the shipped content has been found. The current feed (version 202612191508) does not match the shipped `adult.json` (57,861 shipped domains are absent from the current feed).
- Conclusion: the shipped content cannot be matched to one exact upstream version. The current feed is not the historical source of the shipped file.

## 4. What is reconstructable

- The licence text (GPL-3.0) matches exactly between upstream and the shipped file.
- The current feed's version, entry count and hash are recorded above.
- The overlap between shipped data and the current feed is quantified (443,384 of 501,245).

## 5. What is not reconstructable

- The exact upstream feed version used to build the shipped `adult.json` is not recorded.
- The acquisition date is not recorded. `extension/blocklist-meta.json` only records `"updated": "2026-12-11"`, the merged-output date.
- The 57,861 shipped domains absent from the current feed may come from an older oisd snapshot or from parsing differences; this cannot be determined.
- The 1,914 domains present in neither current source are unexplained.

Conclusion: the exact shipped source snapshot for oisd cannot be reconstructed. The current feed is not claimed as the historical source.

## 6. GPL-3.0 attribution and distribution obligations

- Licence: GPL-3.0 for oisd.
- Licence text in package: `extension/third_party_licenses/oisd-LICENSE.txt` (exact match with upstream).
- Attribution duty: GPL-3.0 requires that the licence text and copyright notice be preserved; derivative works must be licensed under GPL-3.0 (or compatible).
- Compatibility: a GPL-3.0 work may join an AGPL-3.0 work. The combined work remains under AGPL-3.0. The source is public, so the GPL-3.0 source-availability duty is met. No payment is due.
- The oisd feed is merged and deduplicated into `adult.json`, which modifies the upstream content. The licence text is shipped separately, satisfying the preservation duty.
- Risk: the shipped `adult.json` does not carry per-domain source attribution. This is acceptable under GPL-3.0 for a merged, deduplicated derivative, provided the licence text and source availability are preserved. Qualified legal review is recommended if a stricter reading is applied.

## 7. Proposed resolution (requires owner approval before any data change)

Option A (recommended): pin the oisd feed version and record provenance on the next approved refresh.

1. On the next approved rebuild, record in `extension/blocklist-meta.json` (or a provenance file):
   - oisd feed version (from the `# Version:` header)
   - acquisition date
   - feed SHA-256
   - merged `adult.json` SHA-256
   - domain count
2. Store a copy of the acquired feed snapshot in the repository or in a documented archive location, so the exact source can be reproduced later.
3. Keep the GPL-3.0 licence text with the package.
4. Rebuild, reproduce and rerun artifact validation if the distributed file changes.

Option B: exclude oisd from the merged list and rebuild from StevenBlack only. This reduces the domain count by ~422,629 domains that are only in oisd. Requires owner approval.

Option C: keep the current data and document the provenance gap. Does not resolve the blocker. Not recommended for submission clearance.

## 8. Expected impact if Option A is approved

- Domain count change: none on this report alone; a future refresh may change the count.
- Package SHA-256: unchanged if no data change.
- Tests: unaffected.
- Attribution: improved by version pinning and snapshot archiving.

## 9. Decisions required from the owner

1. Approve or reject pinning the oisd feed version on the next refresh.
2. Approve or reject archiving the acquired feed snapshot in the repository.
3. Approve or reject a list refresh (any change to distributed data).
4. Confirm whether qualified legal review is needed for the GPL-3.0 attribution reading.

Status: BLOCKED on provenance (exact upstream snapshot not pinned). Licence text matches. GPL-3.0 terms are compatible with AGPL-3.0.