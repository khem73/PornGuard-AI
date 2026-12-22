# Independent Reviewer Decision Matrix

Date: 22 December 2026
Sprint: 37
Status: For reviewer use. No decisions made here.

## How to use

Each finding is classified. The reviewer is asked to record a decision in the "Reviewer decision" column. Classifications:

- E = Evidence established
- P = Publisher declared
- O = Owner confirmation required
- R = Rights-holder confirmation required
- L = Independent legal review required
- U = Unresolved

## Matrix

| # | Finding | Classification | Reviewer decision (to be filled) |
|---|---|---|---|
| 1 | NotSoSafety model SHA-256 and size verified | E | |
| 2 | NotSoSafety licence is Apache-2.0 | P | |
| 3 | NotSoSafety free commercial use under Apache-2.0 | P | |
| 4 | NotSoSafety ONNX redistribution permitted | R (publisher) | |
| 5 | NotSoSafety advertising-supported distribution permitted | R (publisher) | |
| 6 | NotSoSafety training-data provenance | P (publisher) / U | |
| 7 | NotSoSafety CREDITS contents audited | U | |
| 8 | StevenBlack revision pinned | E | |
| 9 | StevenBlack licence MIT | P (upstream) | |
| 10 | StevenBlack upstream contributor terms beyond MIT | U | |
| 11 | OISD snapshot pinned | E | |
| 12 | OISD licence GPL-3.0 | P (upstream) | |
| 13 | OISD + AGPL compatibility | L | |
| 14 | Merged blocklist derivative work question | L | |
| 15 | AGPL-3.0 root licence present | E | |
| 16 | Modification notices present | U (missing) | |
| 17 | Corresponding source availability plan | U (missing) | |
| 18 | ONNX Runtime Web version and licence | P (upstream) / U (pin) | |
| 19 | Public Suffix List MPL-2.0 obligations | L | |
| 20 | 8 Freebuff-authored commits identity | U | |
| 21 | Freebuff account authorization | U | |
| 22 | Contractor/CLA/invoice records | U (missing) | |
| 23 | AI-marked commits (75) | E | |
| 24 | Per-file/per-block AI origin | U (not tracked) | |
| 25 | ChatGPT output ownership | P (terms) / L (local law) | |
| 26 | Codex third-party licence warning | P (terms) / L | |
| 27 | ChatGPT image terms commercial use | P (terms) / L | |
| 28 | Freebuff age requirement (18) vs minor owner | U / L | |
| 29 | India DPDP effective minimum age | L | |
| 30 | Freebuff/Codebuff legal entity continuity | U (registry) | |
| 31 | Repository connected to Freebuff Cloud | U | |
| 32 | Freebuff minimum-age compliance | U | |
| 33 | Asset provenance (icons/logos) | U | |
| 34 | Third-party code reproduction | U | |
| 35 | AI disclosure obligations (Sharing and Publication Policy) | L | |
| 36 | Vendored ONNX Runtime checksum pin | U (missing) | |
| 37 | Legal flags (training_data_cleared etc.) | E (recorded) | |
| 38 | Public distribution authorized | E (false) | |

## Reviewer decision options

For each item the reviewer may record: CLEARED / NOT CLEARED / CONDITIONAL / REQUIRES MORE EVIDENCE / N/A.

## Recommended review sequence

1. Verify evidence baseline (this package + ai_marked_commits.json).
2. Review model rights (MODEL_RIGHTS_FINAL_EVIDENCE_REPORT.md + publisher clarification responses).
3. Review blocklist licensing (BLOCKLIST_LICENSING_FINAL_REPORT.md + alternative build).
4. Review AGPL compliance (AGPL_DISTRIBUTION_COMPLIANCE_REPORT.md + source package).
5. Review contributor/contractor rights (CONTRIBUTOR_AND_CONTRACTOR_RIGHTS_REPORT.md + clarification responses).
6. Review AI tool terms (AI_TOOL_TERMS_FINAL_REPORT.md + account records).
7. Review privacy (PRIVACY_POLICY_DRAFT.md + DATA_HANDLING_DISCLOSURE.md + store declarations).
8. Review asset register (AI_GENERATED_ASSET_REGISTER.md).
9. Record decisions in this matrix.
10. Update legal flags only with documented authorization.

No legal approval is granted by this document. Public distribution remains NO-GO.