# PornGuard AI V037.1 — StevenBlack Provenance Report

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Package: dist/pornguard-ai-0.14.1-public-beta.zip
Package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
Investigation date: 2026-12-19

## 1. Source and build use

- Authoritative source: https://github.com/StevenBlack/hosts, file `alternates/porn-only/hosts`.
- Raw URL used by `tools/make_big_list.py`:
  `https://raw.githubusercontent.com/StevenBlack/hosts/master/alternates/porn-only/hosts`
- The build script downloads from the mutable `master` branch. No commit SHA is pinned.
- The merged result is shipped as `extension/rules/adult.json` (501,245 domains) together with oisd.
- Upstream header credits are preserved in the downloaded file header.

## 2. Evidence gathered (2026-12-19)

Fresh downloads were made on 2026-12-19. Commands and results:

- `curl -sL -o sb_master.txt "https://raw.githubusercontent.com/StevenBlack/hosts/master/alternates/porn-only/hosts"`
  - SHA-256: `837229aecef3baa4f3f9ab3e30643bdda31440f887afe12187c4ebc342c60331`
  - Lines: 76,917
  - Parsed domains: 76,838
- `curl -sL -o sb_8f04.txt "https://raw.githubusercontent.com/StevenBlack/hosts/8f043bbc6051809afd4507ccf145aa1e04a56695/alternates/porn-only/hosts"`
  - SHA-256: `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7`
  - Parsed domains: 76,838
- `curl -sL -o sb_cf32.txt "https://raw.githubusercontent.com/StevenBlack/hosts/cf322a4e027c4267fc9e1e1c88c0bb8d6bc45ef3/alternates/porn-only/hosts"`
  - SHA-256: `2dfc59aa73701a8b8aa9edd03352bb0c0bc8852cc0ab036cf66ca6962c500460`
  - Parsed domains: 76,838

Domain-set comparison (parsed with the same host rule as `tools/make_big_list.py`):
- master == 8f043bbc... : identical (76,838 domains)
- master == cf322a4e... : identical (76,838 domains)
- 8f043bbc... == cf322a4e... : identical (76,838 domains)

Shipped `extension/rules/adult.json` comparison:
- `adult.json` SHA-256: `e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c`
- `adult.json` domains: 501,245
- `adult.json` ∩ StevenBlack current set: 76,702
- StevenBlack domains absent from `adult.json`: 136 (removed by `tools/make_big_list.py` because they are in the curated `blocklist.txt`)
- `adult.json` domains not in StevenBlack: 424,543 (from oisd and parsing differences)

## 3. What is reconstructable

- The domain set (76,838 domains) is identical across the current `master` feed and the two candidate historical commits (2026-12-09 and 2026-12-13).
- The 136 domains absent from `adult.json` are explained by the curated-list removal in `tools/make_big_list.py` (`domains -= known`).
- The licence text (MIT) is present in the package at `extension/third_party_licenses/StevenBlack-hosts-license.txt` (SHA-256 `8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5`).

## 4. What is not reconstructable

- The exact upstream file hash cannot be matched: the current file hash (`837229ae...`) differs from both commit file hashes (`87111b33...`, `2dfc59aa...`). The domain sets are identical, but headers (date, count, source credits) and possibly ordering differ.
- The acquisition date is not recorded anywhere in the repository. `extension/blocklist-meta.json` only records `"updated": "2026-12-11"`, which is the merged-output date, not the upstream acquisition date.
- No single upstream commit can be proven as the source of the shipped `adult.json`, because the merged output combines two sources and deduplicates.
- The merged output hash (`e06128bd...`) covers the combined, deduplicated ruleset, not the upstream file alone.

Conclusion: the exact shipped source snapshot for StevenBlack cannot be reconstructed from the package alone. The domain set is stable across the tested commits, but the file-level provenance is not proven.

## 5. Licence and attribution audit

- Project licence: MIT for StevenBlack/hosts.
- Licence text in package: `extension/third_party_licenses/StevenBlack-hosts-license.txt` (MIT, copyright Steven Black).
- The upstream hosts file header credits merged sources (hostsVN, and others) with their own licences (MIT, CC BY 3.0, and similar).
- Redistribution duty: keep the project credit and upstream file header credits. The merged file's header credits are preserved in the downloaded file; the shipped `adult.json` is a parsed, deduplicated domain list and does not retain those headers.
- Risk: the shipped `adult.json` no longer carries the upstream header credits. The licence text file covers the project-level MIT terms, but per-source credits (CC BY 3.0 attribution) are not preserved in the shipped data file.
- Status: LICENCE TERMS CLEAR; ATTRIBUTION PARTIALLY INCOMPLETE in the shipped data file. This needs qualified legal review if strict attribution is required.

## 6. Proposed resolution (requires owner approval before any data change)

Option A (recommended, no data change now): pin the upstream commit in the build script and record provenance, then rebuild only after owner approval.

1. Change `tools/make_big_list.py` `SOURCES` URL for StevenBlack to a pinned commit URL, for example:
   `https://raw.githubusercontent.com/StevenBlack/hosts/8f043bbc6051809afd4507ccf145aa1e04a56695/alternates/porn-only/hosts`
   (Choose the commit with owner approval; the domain set is identical across the tested commits.)
2. Record in `extension/blocklist-meta.json` (or a new provenance file):
   - upstream commit SHA
   - acquisition date
   - upstream file SHA-256
   - merged `adult.json` SHA-256
   - domain count
3. Rebuild, reproduce (byte-identical) and rerun artifact validation if the distributed file changes.
4. Restore upstream header credits in a provenance or notice file shipped with the package.

Option B: exclude StevenBlack from the merged list and rebuild from oisd only. This reduces the domain count by ~76,702 and changes package behaviour. Requires owner approval.

Option C: keep the current data and document the provenance gap. Does not resolve the blocker but avoids any data change. Not recommended for submission clearance.

## 7. Expected impact if Option A is approved

- Domain count change: none expected (same 76,838 domain set).
- Package SHA-256: unchanged if the domain set and build are identical; may change if headers or ordering differ.
- Tests: build check, artifact validator (39 PASS), negative cases (16 PASS), Node tests unaffected.
- Attribution: improved by recording commit and preserving credits.

## 8. Decisions required from the owner

1. Approve or reject pinning the StevenBlack commit (and which commit).
2. Approve or reject adding upstream header credits to the shipped notice.
3. Approve or reject a list refresh (any change to distributed data).
4. Confirm whether qualified legal review is needed for the CC BY 3.0 attribution question.

Status: BLOCKED on provenance (exact upstream revision not pinned). Licence terms are clear.