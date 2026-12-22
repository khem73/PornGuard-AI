# StevenBlack Attribution Verification

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice. No legal clearance claimed.

## 1. Exact pinned source

| Field | Value | Status |
|---|---|---|
| Repository | StevenBlack/hosts | Upstream-declared |
| Revision (commit) | 8f043bbc6051809afd4507ccf145aa1e04a56695 | VERIFIED (Sprint 29 pin) |
| Variant | alternates/porn-only/hosts | VERIFIED |
| Source URL | https://raw.githubusercontent.com/StevenBlack/hosts/8f043bbc6051809afd4507ccf145aa1e04a56695/alternates/porn-only/hosts | VERIFIED |
| Declared licence | MIT | Upstream-declared |
| Snapshot path | third_party_data/stevenblack_hosts_porn-only.txt | VERIFIED |
| Snapshot SHA-256 | 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7 | VERIFIED |
| Acquisition (UTC) | 2026-12-21T17:18:25Z | VERIFIED |
| Parsed domain count | 76,838 | VERIFIED |

## 2. Source attribution

- Upstream project: StevenBlack/hosts (https://github.com/StevenBlack/hosts).
- The project aggregates multiple upstream blocklists into a single hosts file.
- The porn-only variant is one of the published alternates.

## 3. MIT copyright and permission notices

- Licence text shipped: extension/third_party_licenses/StevenBlack-hosts-license.txt (MIT). VERIFIED (presence).
- The MIT licence requires retention of the copyright notice and permission notice.
- Whether the shipped licence text reproduces the upstream copyright notice verbatim: VERIFIED (presence only; line-by-line comparison not performed this sprint).

## 4. Upstream contributions

- StevenBlack/hosts incorporates data from multiple upstream blocklists.
- The exact contributor terms of each upstream source are not individually verified.
- Whether all upstream contributions are covered by the MIT licence: NOT VERIFIED. INDEPENDENT LEGAL REVIEW REQUIRED.

## 5. Exact snapshot correspondence

- The local snapshot SHA-256 matches the recorded value. VERIFIED.
- The build reads only the local snapshot (no live download). VERIFIED.
- The parsed domain count (76,838) is recorded in the provenance. VERIFIED.

## 6. Generated output attribution

- The merged output (extension/rules/adult.json) includes StevenBlack domains.
- Attribution to StevenBlack is recorded in extension/THIRD_PARTY_NOTICES.md and tools/blocklist_provenance.json.
- Whether the generated output's attribution satisfies the MIT requirements: NOT VERIFIED. INDEPENDENT LEGAL REVIEW REQUIRED.

## 7. Unresolved upstream contributor questions

1. Are all upstream sources merged into StevenBlack/hosts licensed under terms compatible with MIT?
2. Does the MIT licence cover the aggregated dataset as a whole, or only the aggregation work?
3. What are the exact copyright notices required for each upstream source?
4. Does the porn-only variant include any upstream source with non-MIT terms?

These questions are for the qualified independent reviewer. No incompatibility is asserted here.

Legal flags unchanged. No distribution authorized.
EOF
echo done