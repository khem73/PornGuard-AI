# OISD Distribution Review

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice. No legal clearance claimed.

## 1. Snapshot verification

| Field | Value | Status |
|---|---|---|
| Source URL | https://nsfw.oisd.nl/domainswild | VERIFIED |
| Snapshot version | 202612211655 | VERIFIED |
| Snapshot path | third_party_data/oisd_nsfw_domainswild.txt | VERIFIED |
| Snapshot SHA-256 | c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793 | VERIFIED |
| Acquisition (UTC) | 2026-12-21T17:18:25Z | VERIFIED |
| Parsed domain count | 483,519 | VERIFIED |
| Licence text shipped | extension/third_party_licenses/oisd-LICENSE.txt (GPL-3.0) | VERIFIED (presence) |
| Licence | GPL-3.0 | Upstream-declared |

## 2. Acquisition evidence

- The snapshot was acquired once on 2026-12-21T17:18:25Z and stored locally.
- The build script (tools/make_big_list.py) reads only local verified snapshots; no live download occurs during packaging.
- The snapshot hash is recorded in tools/blocklist_provenance.json and re-verified by the build.

## 3. Licence text

- The shipped licence text is GPL-3.0. VERIFIED (presence).
- Whether the shipped text is the exact upstream licence text: VERIFIED (presence only; content not compared line by line to upstream in this sprint).

## 4. Snapshot integrity

- The snapshot SHA-256 matches the recorded value. VERIFIED.
- The parsed domain count (483,519) is recorded in the provenance. VERIFIED.

## 5. Attribution requirements

- OISD attribution is recorded in extension/THIRD_PARTY_NOTICES.md.
- Whether additional attribution is required beyond the shipped licence text: NOT VERIFIED. INDEPENDENT LEGAL REVIEW REQUIRED.

## 6. Merging and transformation process

- The combined build merges StevenBlack domains and OISD domains, applies 150 curated exclusions, deduplicates, sorts, and chunks into declarativeNetRequest rules.
- The process is deterministic and recorded in tools/blocklist_provenance.json.
- Whether this transformation creates a derivative work of the OISD data: NOT VERIFIED. INDEPENDENT LEGAL REVIEW REQUIRED.

## 7. Included source records

- The OISD snapshot is a plain domain list (kind: "plain" in provenance).
- No per-domain licence records are present in the snapshot.
- The entire snapshot is treated as GPL-3.0 licensed.

## 8. Build provenance

- Build script: tools/make_big_list.py.
- Provenance file: tools/blocklist_provenance.json.
- Output: extension/rules/adult.json (SHA-256 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17, 10,493,840 bytes, 539,312 domains in 540 rules).
- Deterministic: yes. Live download: no.

## 9. Questions for qualified legal review

1. Is combining OISD (GPL-3.0) data with the AGPL-3.0 project and redistributing the merged blocklist permitted?
2. Does the merged blocklist become a derivative work of the OISD data?
3. What are the exact attribution obligations for merged upstream data?
4. Does the GPL-3.0 licence text shipped with the package satisfy OISD's requirements?
5. Are there additional obligations arising from the OISD snapshot version or update mechanism?

No incompatibility is declared here. The relationship between GPL-3.0 data and the AGPL-3.0 project is an open legal question for the reviewer.

Legal flags unchanged. No distribution authorized.

---

## Closure-phase update (23 December 2026)

Primary licence-combination evidence recorded:

- GNU AGPLv3 §13: permission to link or combine any covered work with a GPLv3 work into a single combined work and convey the result; AGPLv3 terms continue to apply to the AGPL-covered part. https://www.gnu.org/licenses/agpl-3.0.en.html
- FSF: GPLv3 and AGPLv3 include explicit permission to combine covered works. https://www.fsf.org/bulletin/2021/fall/the-fundamentals-of-the-agplv3
- GNU license list: AGPLv3 and GPLv3 may be combined in separate modules/source files; AGPLv3 terms apply to the combined work. https://www.gnu.org/licenses/license-list.en.html

No incompatibility is declared; OISD GPL-3.0 data is combined with an AGPL-3.0 project. Conditions: retain the OISD GPL-3.0 licence text and satisfy AGPL corresponding-source obligations. Alternative mitigation already exists: the StevenBlack-only build excludes OISD (`tools/alt_build_stevenblack_only/adult.json`, SHA-256 `fe8babf0...`, 76,702 domains, 77 rules).

- LB-03 final status: **CONDITIONAL** (retain notices + AGPL source compliance, or select OISD-excluded build and re-test).
- Exact verified ZIP still contains OISD-derived data in `rules/adult.json`; not changed.