# Pinned upstream licence audit — single-source blocklist candidate

Date: 22 December 2026
Scope: only the exact upstream snapshot used by the model-free single-source review candidate.
Pinned upstream repository revision: `8f043bbc6051809afd4507ccf145aa1e04a56695`
Pinned upstream variant: `alternates/porn-only/hosts`
Pinned local snapshot SHA-256: `87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7`
Pinned local snapshot size: 1,961,698 bytes
Pinned alternative output SHA-256: `fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0`
Pinned alternative output size: 1,508,542 bytes
Build provenance: `tools/alt_build_stevenblack_only/blocklist_provenance.json`

Status: **SOURCE INVENTORY COMPLETED; RIGHTS AUTHORITY AND NOTICE SUFFICIENCY REQUIRE QUALIFIED REVIEW.** This file is an engineering evidence record, not legal advice or distribution authorization.

## 1. Exact variant scope

The pinned variant README describes the product as limited to the optional category extension set. The variant is not the default unified/base list. The source tree's unrelated `data/` inputs are not included in this exact variant. This corrects earlier reports that broadly discussed the aggregator's general base inputs as though they were part of this candidate.

The pinned variant contains six upstream input records under the optional category subtree. The six records' `update.json` metadata fields at the pinned revision declare:
- four inputs as MIT;
- two inputs as CC BY 4.0.

No GPL, CC BY-NC, or unlicensed declaration appears in those six pinned `update.json` records. This is a statement about the metadata declarations only; it does not prove that each upstream publisher had authority to license every individual entry.

## 2. Input-by-input metadata inventory

The source labels below are the labels carried by the pinned upstream metadata. No blocklist entries, site domains, or raw hosts-file lines are reproduced here.

| Evidence ID | Pinned metadata source label | Pinned input path | Declared licence in pinned metadata | Header / attribution observation | Status |
|---|---|---|---|---|---|
| SB-P01 | BigDargon's hostsVN-derived category list | `extensions/porn/bigdargon/hosts` | MIT | Pinned metadata describes this input as an extension derived from hostsVN. The input file has no matching licence/copyright header in the inspected comment lines. | Self-declared MIT; upstream lineage needs review. |
| SB-P02 | brijrajparmar27 category list | `extensions/porn/brijrajparmar27/hosts` | CC BY 4.0 | No matching licence/copyright header in the inspected comment lines; attribution is supplied through pinned metadata. | Self-declared CC BY 4.0; carry creator/source/link attribution. |
| SB-P03 | Clefspeare13 consolidated category list | `extensions/porn/clefspeare13/hosts` | MIT | Input header explicitly identifies MIT and points to its upstream licence file; it also points to the source project's contributor history. | Header evidence found; retain the MIT notice and source attribution. |
| SB-P04 | Sinfonietta category list A | `extensions/porn/sinfonietta-snuff/hosts` | MIT | No matching licence/copyright header in the inspected comment lines; attribution is supplied through pinned metadata. | Self-declared MIT; carry source attribution. |
| SB-P05 | Sinfonietta category list B | `extensions/porn/sinfonietta/hosts` | MIT | No matching licence/copyright header in the inspected comment lines; attribution is supplied through pinned metadata. | Self-declared MIT; carry source attribution. |
| SB-P06 | Tiuxo category list | `extensions/porn/tiuxo/hosts` | CC BY 4.0 | No matching licence/copyright header in the inspected comment lines; attribution is supplied through pinned metadata. | Self-declared CC BY 4.0; carry creator/source/link attribution. |

### Source-of-source note for SB-P01

The pinned metadata says SB-P01 derives from the hostsVN project and declares MIT. The same pinned upstream tree's separate hostsVN metadata also declares MIT, but that separate general-list input is not a seventh input in the `porn-only` variant. The precise lineage between the category file and the source project must be confirmed by the reviewer; the candidate does not treat a label in metadata as proof of a complete chain of title.

## 3. Licence obligations recorded for packaging

### MIT-declared inputs

The MIT licence permits reproduction, modification, distribution and commercial use, provided the relevant copyright and permission notices are retained in copies or substantial portions. The aggregator's root MIT licence is not treated as a blanket grant for all upstream data. Each upstream input is identified separately in the packaged notice.

### CC BY 4.0-declared inputs

The official CC BY 4.0 legal code requires attribution information supplied by the licensor to be retained, requires an indication of changes, and requires identification of the licence with its text or a URI/link. The licence also contains provisions for database rights. The candidate notice therefore identifies the two CC BY 4.0-declared inputs separately, links their upstream project pages and the canonical licence, and describes the modifications made by the candidate build.

Official licence text: https://creativecommons.org/licenses/by/4.0/legalcode.en

### Changes made by the PornGuard build

The local pipeline:
1. reads the pinned local snapshot; it does not make a live upstream download during packaging;
2. parses and normalizes hosts entries;
3. deduplicates entries;
4. removes 150 curator-excluded entries recorded in provenance;
5. compiles the remaining output into the extension's declarativeNetRequest rules format.

The generated output hash and input snapshot hash are recorded in `tools/alt_build_stevenblack_only/blocklist_provenance.json`. No raw domain entries are reproduced in this report.

## 4. Packaging actions

- Keep the aggregator's MIT licence text.
- Add all six metadata source attributions to the candidate's `THIRD_PARTY_NOTICES.md`.
- Include a canonical CC BY 4.0 licence link.
- State that the data was merged, normalized, deduplicated, curated and converted to declarativeNetRequest rules.
- Keep the pinned upstream commit, local snapshot SHA-256, generated output SHA-256 and build script names in package provenance.
- Do not describe the six source licences as independently verified rights grants; the metadata declarations are upstream evidence only.

## 5. What is closed and what is not

**Engineering/source inventory completed**
- Exact variant boundary identified.
- Six pinned input metadata records enumerated.
- Declared licences and available header evidence recorded.
- Source snapshot and generated output hashes recorded.
- Required MIT/CC BY notice actions identified.

**Still requires external review**
- Whether each upstream publisher owns or controls all contributed entries.
- Whether the two CC BY 4.0 declarations were applied by an authorized licensor to the exact database contents.
- Whether the MIT declarations and the one transitive hostsVN lineage cover all underlying material.
- Whether attribution notices in the exact packaged extension are legally sufficient in the relevant jurisdictions.
- Whether the database output is subject to any additional database rights or other rights outside copyright.

Conclusion: the old blanket uncertainty “unknown whether anything within the entire StevenBlack repository is MIT” is narrowed to a six-source, per-input evidence record. LB-04 is not legally closed until a qualified reviewer accepts the authority and sufficiency of the six licences and notices. The candidate's source notice is updated to carry the recorded attributions.

---

## Closure-phase verification (23 December 2026)

Re-fetched primary upstream evidence at commit `8f043bbc6051809afd4507ccf145aa1e04a56695`:

- `license.txt` SHA-256 `8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5`; byte-identical to packaged StevenBlack MIT licence file.
- `alternates/porn-only/readme.md` SHA-256 `fe06bf3cf2d04b6651c19db79fb108c0f4177ffebfa1022375b5cc019043d707`; lists the same six inputs and declared licences.
- Six pinned `update.json` records re-fetched and verified: SB-P01 MIT, SB-P02 CC BY 4.0, SB-P03 MIT, SB-P04 MIT, SB-P05 MIT, SB-P06 CC BY 4.0.

Exact model-backed ZIP finding: its `THIRD_PARTY_NOTICES.md` does not contain the six-input attribution table. The frozen ZIP must not be altered; a future build must add per-input attribution before distribution.

- LB-04 final status: **CONDITIONAL**.
- Curated domains separated from imported third-party lists: `blocklist.txt` = 151 curated domains; `rules/adult.json` = 539,312 imported domains (curated subtracted).
