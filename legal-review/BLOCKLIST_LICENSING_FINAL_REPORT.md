# Blocklist Licensing Final Report

Date: 22 December 2026
Sprint: 37
Status: PENDING INDEPENDENT LEGAL REVIEW. No public distribution authorized.

## 1. StevenBlack/hosts (porn-only variant)

### 1.1 Pinned upstream revision

- Source URL: https://raw.githubusercontent.com/StevenBlack/hosts/8f043bbc6051809afd4507ccf145aa1e04a56695/alternates/porn-only/hosts
- Exact upstream revision (commit): 8f043bbc6051809afd4507ccf145aa1e04a56695 — VERIFIED (Sprint 29 pin).
- Licence: MIT (licence text shipped as extension/third_party_licenses/StevenBlack-hosts-license.txt).
- Snapshot path: third_party_data/stevenblack_hosts_porn-only.txt
- Snapshot SHA-256: 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7 — VERIFIED.
- Acquisition timestamp (UTC): 2026-12-21T17:18:25Z — VERIFIED.
- Parsed domain count: 76,838 — VERIFIED.
- Upstream attributions: preserved in extension/THIRD_PARTY_NOTICES.md.
- SBOM reference: pkg:github/stevenblack/hosts (component component:stevenblack-hosts).

### 1.2 Licence verification

- The shipped licence text is the standard MIT licence. VERIFIED (presence).
- Whether the MIT licence covers all upstream contributions merged into StevenBlack/hosts (which aggregates multiple sources) is NOT VERIFIED. StevenBlack/hosts incorporates data from multiple upstream blocklists; the exact contributor terms of each upstream source are not individually verified.
- Attribution obligations under MIT (copyright notice retention) are met in the shipped licence file. VERIFIED (presence).

### 1.3 Status

PENDING INDEPENDENT REVIEW. Revision is now pinned (earlier Sprint 28 doc said not pinned — stale; corrected in Sprint 37). The licence is publisher/upstream-declared MIT; independent review is still required before treating as cleared.

## 2. OISD (nsfw)

### 2.1 Exact snapshot

- Source URL: https://nsfw.oisd.nl/domainswild
- Snapshot version: 202612211655
- Snapshot path: third_party_data/oisd_nsfw_domainswild.txt
- Snapshot SHA-256: c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793 — VERIFIED.
- Acquisition timestamp (UTC): 2026-12-21T17:18:25Z — VERIFIED.
- Parsed domain count: 483,519 — VERIFIED.
- Licence: GPL-3.0 (licence text shipped as extension/third_party_licenses/oisd-LICENSE.txt).
- SBOM reference: pkg:url/nsfw.oisd.nl/domainswild (component component:oisd-nsfw).

### 2.2 Licence verification

- The shipped licence text is GPL-3.0. VERIFIED (presence).
- GPL-3.0 compatibility of combining OISD data with the AGPL-3.0 project and redistributing the merged blocklist is NOT VERIFIED. INDEPENDENT LEGAL REVIEW REQUIRED.
- Whether the merged blocklist is a derivative work of the OISD data is NOT VERIFIED. INDEPENDENT LEGAL REVIEW REQUIRED.
- The relationship between GPL-3.0 data and the AGPL-3.0 project is an open legal question. No incompatibility is declared here; independent rights and distribution review remains pending.

### 2.3 Status

BLOCKED (licence review pending; not excluded). The OISD snapshot is retained in the build. It has not been removed.

## 3. Merged output (current build)

- Build script: tools/make_big_list.py (reads only local verified snapshots; no live download).
- Output: extension/rules/adult.json
- Output SHA-256: 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17
- Output size: 10,493,840 bytes
- Final rule count: 539,312 domains in 540 rules.
- Provenance: tools/blocklist_provenance.json.
- Build provenance: release-evidence/sprint29/pornguard-ai-0.14.2-model-backed-build-manifest.json.

## 4. Alternative build (StevenBlack only, OISD excluded)

Prepared as an engineering mitigation, not a legal conclusion. The original evidence and merged build are not deleted or rewritten. The alternative build uses the same pinned StevenBlack snapshot and the project-owned curated entries (extension/blocklist.txt). Outputs are written to a separate directory so the original is not overwritten.

- Script: tools/build_blocklist_stevenblack_only.py (driver) using tools/make_big_list.py logic.
- Sources config: tools/blocklist_sources_stevenblack_only.json.
- Output: tools/alt_build_stevenblack_only/adult.json
- Output SHA-256: fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0
- Output size: 1,508,542 bytes
- Rule count: 76,702 domains in 77 rules.
- Curated excluded count: 150 (same as merged build).
- Build reproducibility: deterministic (same input hashes, same sorting, same chunking). VERIFIED (build succeeded with fail-closed hash checks).

### 4.1 Comparison

| Metric | Merged (StevenBlack + OISD) | Alternative (StevenBlack only) |
|---|---|---|
| Sources | 2 | 1 |
| Parsed domains (raw) | 76,838 + 483,519 | 76,838 |
| Final domain count | 539,312 | 76,702 |
| Rule count | 540 | 77 |
| Package size (rules file) | 10,493,840 bytes | 1,508,542 bytes |
| GPL-3.0 component present | Yes (OISD) | No |
| Hash-verified build | Yes | Yes |
| Deterministic | Yes | Yes |

### 4.2 Blocking regression tests

The alternative build reuses the same parsing, hashing, and fail-closed logic. The build succeeded with hash verification. No change was made to the extension runtime or to the original merged artifact. Blocking regression tests for the extension (declarativeNetRequest rule format) are unchanged in structure; the smaller rule set reduces load but was not executed against a browser in this sprint. INDEPENDENT VERIFICATION OF REGRESSION BEHAVIOUR IS REQUIRED before any use.

### 4.3 Notes

- The alternative build excludes 462,610 domains that were contributed by OISD (483,519 parsed minus overlap). This is a coverage reduction, not a legal clearance.
- The alternative build does not resolve the StevenBlack upstream contributor terms question.
- Neither configuration is published. Both remain internal.

## 5. Obligations and uncertainties (for independent reviewer)

1. GPL-3.0 compatibility of combining OISD data with the AGPL-3.0 project. INDEPENDENT LEGAL REVIEW REQUIRED.
2. Whether the merged blocklist is a derivative work. INDEPENDENT LEGAL REVIEW REQUIRED.
3. Exact attribution obligations for merged upstream data. INDEPENDENT LEGAL REVIEW REQUIRED.
4. StevenBlack upstream contributor terms beyond MIT. NOT VERIFIED.
5. Whether excluding OISD requires regenerating and re-testing. ACTION REQUIRED (done for the alternative build; browser regression still required).

## 6. Restrictions applied

- Neither source removed from the original build. VERIFIED.
- Blocklist data not modified. VERIFIED.
- No live download during packaging. VERIFIED.
- Original evidence and Git history preserved. VERIFIED.

Legal flags unchanged.