# PornGuard AI V037.1 — Third-Party Rights Evidence

Branch: release/v037.1-final-submission-clearance
Baseline V037 HEAD: 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e
Frozen package: dist/pornguard-ai-0.14.1-public-beta.zip
Frozen package SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee

## 1. Evidence standard used

Each third-party resource is recorded with:
- authoritative source URL
- source revision, release or snapshot identifier
- acquisition date
- SHA-256 of the actual distributed snapshot or licence text
- licence and licence text location
- attribution and redistribution conditions
- whether the distributed content matches the documented source

No resource is marked cleared unless the evidence above exists in the repository
or in a command output captured for this report.

## 2. Component evidence

### 2.1 PornGuard AI source code

- Authoritative source: this repository, khem73/PornGuard-AI.
- Source revision: V037 HEAD 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e.
- Acquisition date: 2026-12-19 (local working tree).
- Distributed snapshot SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee (ZIP).
- Licence: AGPL-3.0.
- Licence text in package: LICENSE.
- Redistribution condition: keep source available under AGPL-3.0.
- Match to documented source: yes.
- Status: VERIFIED.

### 2.2 Public Suffix List

- Authoritative source: https://github.com/publicsuffix/list
- Source revision: commit d55ac0cfb7319178f9a0fa26a12a5d259a553226.
- Acquisition date: recorded in repository provenance (pinned snapshot).
- Distributed snapshot SHA-256: 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2.
- Licence: MPL-2.0.
- Licence text in package: extension/vendor/public_suffix_list/LICENSE and
  third_party_licenses/public_suffix_list-LICENSE.txt.
- Redistribution condition: keep the MPL-2.0 notice with the data.
- Match to documented source: yes (commit and hash both recorded).
- Status: VERIFIED.

### 2.3 StevenBlack/hosts, porn-only

- Authoritative source: https://github.com/StevenBlack/hosts, file
  alternates/porn-only/hosts. Raw URL used by tools/make_big_list.py:
  https://raw.githubusercontent.com/StevenBlack/hosts/master/alternates/porn-only/hosts
- Source revision: NOT PINNED in the package. The build script downloads from
  the `master` branch without a commit SHA.
- Acquisition date: not recorded. The merged result is recorded as updated
  2026-12-11 in extension/blocklist-meta.json.
- Distributed snapshot SHA-256: the merged result is extension/rules/adult.json,
  SHA-256 e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c.
  This hash covers the merged and deduplicated ruleset, not the upstream file alone.
- Licence: MIT for the StevenBlack project. The upstream file merges other free
  lists that may carry MIT, CC BY 3.0 or similar licences.
- Licence text in package: extension/third_party_licenses/StevenBlack-hosts-license.txt.
- Attribution condition: keep the project credit and upstream file header credits.
- Match to documented source: partial only.
  - Command check on 2026-12-19 downloaded the current upstream file:
    SHA-256 837229aecef3baa4f3f9ab3e30643bdda31440f887afe12187c4ebc342c60331,
    76,838 domains.
  - The domain set from the current upstream file exactly matches the domain set
    from commits 8f043bbc6051809afd4507ccf145aa1e04a56695 (2026-12-13) and
    cf322a4e027c4267fc9e1e1c88c0bb8d6bc45ef3 (2026-12-09).
  - All 76,838 upstream domains are present in extension/rules/adult.json except
    136 domains that are in the curated list and are removed by
    tools/make_big_list.py.
  - The upstream file SHA-256 differs from both commit file hashes because headers
    and ordering differ, even though the domain sets are identical.
  - The shipped adult.json cannot be matched to one exact upstream commit.
- Status: BLOCKED for submission clearance. Licence terms are clear, but the
  exact upstream revision is not pinned and cannot be proven from the package.

Required resolution:
1. Change tools/make_big_list.py to download from a pinned commit URL, for example
   https://raw.githubusercontent.com/StevenBlack/hosts/<commit>/alternates/porn-only/hosts.
2. Record the commit SHA, acquisition date, upstream file SHA-256 and merged
   adult.json SHA-256 in extension/blocklist-meta.json or a provenance file.
3. Rebuild, reproduce and rerun artifact validation if the distributed file
   changes.

### 2.4 oisd nsfw

- Authoritative source: https://nsfw.oisd.nl/domainswild, project https://oisd.nl.
  Licence reference: https://github.com/sjhgvr/oisd/blob/main/LICENSE.
- Source revision: NOT PINNED in the package. The build script downloads the
  current feed without a version or snapshot identifier.
- Acquisition date: not recorded. The merged result is recorded as updated
  2026-12-11 in extension/blocklist-meta.json.
- Distributed snapshot SHA-256: the merged result is extension/rules/adult.json,
  SHA-256 e06128bd6896b438090444d22ef15f658b6616629f2c32f372ceeb11692d733c.
  This hash covers the merged and deduplicated ruleset, not the upstream feed alone.
- Licence: GPL-3.0.
- Licence text in package: extension/third_party_licenses/oisd-LICENSE.txt.
- Licence text match check on 2026-12-19:
  - Upstream licence SHA-256: 3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986.
  - Shipped licence SHA-256: 3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986.
  - Result: exact match.
- Attribution and redistribution condition: GPL-3.0 content may join an
  AGPL-3.0 work; the result stays under AGPL-3.0; source remains public.
- Match to documented source: partial only.
  - Current upstream feed downloaded on 2026-12-19:
    - SHA-256: 0843f4dd4863cdf8dcdf600cf6b1d25ef5f2efc2317d2ec4deba8f938a63bee5.
    - Header version: 202612191508.
    - Entries: 454,276; parsed domains: 454,272.
  - Shipped adult.json contains 443,384 domains that also appear in the current
    oisd feed.
  - 57,861 shipped domains do not appear in the current oisd feed.
  - 10,888 current oisd domains do not appear in the shipped adult.json.
  - 1,914 shipped domains appear in neither current source; they may come from an
    older oisd snapshot or from parsing differences.
  - The shipped snapshot cannot be matched to one exact upstream version.
- Status: BLOCKED for submission clearance. The licence text matches, but the
  exact upstream snapshot is not pinned and cannot be proven.

Required resolution:
1. Record the oisd feed version, acquisition date, feed SHA-256 and merged
   adult.json SHA-256 when the list is regenerated.
2. Keep the GPL-3.0 licence text with the package.
3. If the feed changes, rebuild, reproduce and rerun artifact validation.

### 2.5 Curated block list

- Authoritative source: this project.
- Source revision: repository HEAD 4cec0dfa76bf4af6f4188e229d2c3e5cebc84c9e.
- Acquisition date: 2026-12-19 (local working tree).
- Distributed snapshot SHA-256: f30d62d85cebf6b8bd31a7bc1c70c1e1da473efa84abc70dfeef0f0cf439d914
  (extension/blocklist.txt).
- Licence: AGPL-3.0.
- Match to documented source: yes.
- Status: VERIFIED.

### 2.6 Icons

- Authoritative source: assets/logo.png, made for this project.
- Licence: AGPL-3.0.
- Match to documented source: yes.
- Status: VERIFIED.

### 2.7 Excluded components

- NudeNet 320n model: EXCLUDED from the package. Licence unresolved.
  No .onnx, .wasm, .mjs, .bin or model files are in the ZIP.
- ONNX Runtime Web: EXCLUDED from the package.
- No signed remote update infrastructure is included in the public package.
- Status: EXCLUDED AND VERIFIED ABSENT by tools/public_beta_artifact_test.py
  (39 PASS, 0 FAIL).

## 3. Readiness verdict

Third-party rights readiness: CONDITIONAL.

Reason:
- Licence texts are present and the Public Suffix List is fully pinned.
- StevenBlack and oisd licence terms are known and compatible with the
  AGPL-3.0 package.
- The exact upstream revisions for StevenBlack and oisd are not pinned and the
  shipped domain snapshot cannot be matched to one upstream version.
- These are documentation and provenance blockers, not licence conflicts.

Unresolved blockers:
- StevenBlack upstream commit pinning: contractor to implement; owner to approve
  any list refresh.
- oisd upstream snapshot pinning: contractor to implement; owner to approve any
  list refresh.