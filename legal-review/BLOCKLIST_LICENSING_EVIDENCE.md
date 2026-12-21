# Blocklist Licensing Evidence — OISD and StevenBlack

## StevenBlack/hosts porn-only

- Source URL: `https://raw.githubusercontent.com/StevenBlack/hosts/8f043bbc6051809afd4507ccf145aa1e04a56695/alternates/porn-only/hosts`
- Exact upstream revision (commit): `8f043bbc6051809afd4507ccf145aa1e04a56695` (EVIDENCE FOUND, Sprint 29 pin).
- Licence: MIT (licence text shipped as `extension/third_party_licenses/StevenBlack-hosts-license.txt`).
- Snapshot path: `third_party_data/stevenblack_hosts_porn-only.txt`
- Snapshot SHA-256: `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7`
- Acquisition timestamp (UTC): `2026-12-21T17:18:25Z`
- Parsed domain count: 76,838
- Upstream attributions: preserved in `extension/THIRD_PARTY_NOTICES.md`.
- SBOM reference: `pkg:github/stevenblack/hosts` (component `component:stevenblack-hosts`).

Status: PENDING INDEPENDENT REVIEW (revision now pinned; earlier decision doc said not pinned — stale).

## OISD nsfw

- Source URL: `https://nsfw.oisd.nl/domainswild`
- Snapshot version: `202612211655`
- Snapshot path: `third_party_data/oisd_nsfw_domainswild.txt`
- Snapshot SHA-256: `c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793`
- Acquisition timestamp (UTC): `2026-12-21T17:18:25Z`
- Parsed domain count: 483,519
- Licence: GPL-3.0 (licence text shipped as `extension/third_party_licenses/oisd-LICENSE.txt`).
- SBOM reference: `pkg:url/nsfw.oisd.nl/domainswild` (component `component:oisd-nsfw`).

Status: BLOCKED (licence review pending; not excluded). Do not describe the GPL-3.0 status as a proven incompatibility; independent rights and distribution review remains pending.

## Merged output

- Build script: `tools/make_big_list.py` (reads only local verified snapshots; no live download).
- Output: `extension/rules/adult.json`
- Output SHA-256: `6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17`
- Output size: 10,493,840 bytes
- Final rule count: 539,312 domains in 540 rules.
- Provenance: `tools/blocklist_provenance.json`.
- Build provenance: `release-evidence/sprint29/pornguard-ai-0.14.2-model-backed-build-manifest.json`.

## Obligations and uncertainties requiring independent legal interpretation

1. GPL-3.0 compatibility of combining OISD data with the AGPL-3.0 project and redistributing the merged blocklist. (REQUIRES INDEPENDENT LEGAL REVIEW)
2. Whether retaining both sources in one merged artifact creates a derivative work. (REQUIRES INDEPENDENT LEGAL REVIEW)
3. Whether excluding OISD would require regenerating the blocklist and re-testing. (ACTION REQUIRED)
4. StevenBlack upstream contributor terms beyond MIT. (NOT VERIFIED)
5. Exact attribution obligations for merged/upstream data. (REQUIRES INDEPENDENT LEGAL REVIEW)

## Restrictions applied

- Neither source removed. (EVIDENCE FOUND)
- Blocklist data not modified. (EVIDENCE FOUND)
- No live download during packaging. (EVIDENCE FOUND)
