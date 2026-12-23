# Blocklist Source and Licence Audit

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice. No legal clearance claimed.

## 1. Purpose

This audit records the blocklist sources, their pinned revisions, declared licences, snapshot hashes, build provenance, and unresolved questions. It covers both the combined build (StevenBlack + OISD) and the alternative StevenBlack-only build. It does not characterize GPL-3.0 as automatically incompatible with AGPL-3.0.

## 2. StevenBlack/hosts (porn-only variant)

| Field | Value | Status |
|---|---|---|
| Repository | StevenBlack/hosts | Publisher/upstream-declared |
| Revision (commit) | 8f043bbc6051809afd4507ccf145aa1e04a56695 | VERIFIED (Sprint 29 pin) |
| Variant | alternates/porn-only/hosts | VERIFIED |
| Declared licence | MIT | Upstream-declared |
| Snapshot path | third_party_data/stevenblack_hosts_porn-only.txt | VERIFIED |
| Snapshot SHA-256 | 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7 | VERIFIED |
| Acquisition (UTC) | 2026-12-21T17:18:25Z | VERIFIED |
| Parsed domain count | 76,838 | VERIFIED |
| Licence text shipped | extension/third_party_licenses/StevenBlack-hosts-license.txt (MIT) | VERIFIED (presence) |
| SBOM reference | pkg:github/stevenblack/hosts | VERIFIED |

Unresolved: whether the MIT licence covers all upstream contributions merged into StevenBlack/hosts (which aggregates multiple sources). The exact contributor terms of each upstream source are not individually verified.

## 3. OISD (nsfw)

| Field | Value | Status |
|---|---|---|
| Source URL | https://nsfw.oisd.nl/domainswild | VERIFIED |
| Snapshot version | 202612211655 | VERIFIED |
| Snapshot path | third_party_data/oisd_nsfw_domainswild.txt | VERIFIED |
| Snapshot SHA-256 | c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793 | VERIFIED |
| Acquisition (UTC) | 2026-12-21T17:18:25Z | VERIFIED |
| Parsed domain count | 483,519 | VERIFIED |
| Declared licence | GPL-3.0 | Upstream-declared |
| Licence text shipped | extension/third_party_licenses/oisd-LICENSE.txt (GPL-3.0) | VERIFIED (presence) |
| SBOM reference | pkg:url/nsfw.oisd.nl/domainswild | VERIFIED |

Unresolved: GPL-3.0 compatibility of combining OISD data with the AGPL-3.0 project; whether the merged blocklist is a derivative work; exact attribution obligations for merged upstream data.

## 4. Combined build (Configuration A)

| Metric | Value |
|---|---|
| Sources | 2 (StevenBlack + OISD) |
| Parsed domains (raw) | 76,838 + 483,519 |
| Final domain count | 539,312 |
| Rule count | 540 |
| Package size (rules file) | 10,493,840 bytes |
| Output | extension/rules/adult.json |
| Output SHA-256 | 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17 |
| Build script | tools/make_big_list.py (reads only local verified snapshots; no live download) |
| Provenance | tools/blocklist_provenance.json |
| GPL-3.0 component present | Yes (OISD) |
| Deterministic | Yes |
| Hash-verified build | Yes |

## 5. Alternative build (Configuration B, StevenBlack only)

| Metric | Value |
|---|---|
| Sources | 1 (StevenBlack only) |
| Parsed domains (raw) | 76,838 |
| Final domain count | 76,702 |
| Rule count | 77 |
| Package size (rules file) | 1,508,542 bytes |
| Output | tools/alt_build_stevenblack_only/adult.json |
| Output SHA-256 | fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0 |
| Build script | tools/build_blocklist_stevenblack_only.py (driver) using tools/make_big_list.py logic |
| Sources config | tools/blocklist_sources_stevenblack_only.json |
| Curated excluded count | 150 (same as combined build) |
| GPL-3.0 component present | No |
| Deterministic | Yes |
| Hash-verified build | Yes |

The alternative build excludes 462,610 domains contributed by OISD. This is a coverage reduction, not a legal clearance. It does not resolve the StevenBlack upstream contributor terms question.

## 6. Build and verification evidence

- Both builds use the same parsing, hashing, and fail-closed logic.
- Both builds succeeded with hash verification.
- No live download occurred during packaging.
- No change was made to the extension runtime or to the original merged artifact.
- Blocking regression tests for declarativeNetRequest rule format are unchanged in structure; the smaller rule set was not executed against a browser in this sprint. INDEPENDENT VERIFICATION OF REGRESSION BEHAVIOUR IS REQUIRED before any use.

## 7. Unresolved questions for the reviewer

1. Is combining OISD (GPL-3.0) data with the AGPL-3.0 project permitted?
2. Does the merged blocklist become a derivative work?
3. What are the exact attribution obligations for merged upstream data?
4. Are StevenBlack upstream contributor terms limited to MIT?

Legal flags unchanged. No distribution authorized.

---

## Closure-phase update (23 December 2026)

- StevenBlack source and version verified: commit `8f043bbc6051809afd4507ccf145aa1e04a56695`, `alternates/porn-only/hosts`, snapshot SHA-256 `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7`, 76,838 parsed domains.
- StevenBlack upstream `license.txt` SHA-256 `8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5` matches packaged MIT licence byte-for-byte.
- Six pinned upstream inputs verified from upstream readme/update.json: 4 MIT + 2 CC BY 4.0.
- Curated list separated: `extension/blocklist.txt` = 151 domains (canonical `blocklist.txt` SHA-256 `b373711998fc69ee0b397ca446aff8ad0ef167ea970d612650dcd791f8cea20a`; `hotmaals.art` line 170); imported lists merged into `rules/adult.json` = 539,312 domains after subtracting curated domains. Verified curated domains are not in `rules/adult.json`.
- OISD snapshot version `202612211655`; SHA-256 `c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793`; GPL-3.0 text present.
- OISD compatibility evidence: GNU AGPLv3 §13 and FSF explain GPLv3/AGPLv3 combination permission; retain notices and comply with AGPL source terms, or use the existing StevenBlack-only alternative build excluding OISD.
- Packaged `THIRD_PARTY_NOTICES.md` lacks the six-input StevenBlack attribution table; remediation required in a future build.
- LB-03: **CONDITIONAL**; LB-04: **CONDITIONAL**.