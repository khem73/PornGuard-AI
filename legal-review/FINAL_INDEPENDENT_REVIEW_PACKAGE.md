# Final Independent Review Package

Date: 22 December 2026
Sprint: 41
Status: Review package index. Not a clearance.

## 1. Model rights

- Exact model revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 (notsosafety-nano v0.10-preview).
- Artifact hash: SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675, 19,870,256 bytes.
- Publisher licence declaration: Apache-2.0 (publisher-declared).
- Licence materials: extension/third_party_licenses/notsosafety/{LICENSE,NOTICE,CREDITS.jsonl.gz}.
- Publisher correspondence: legal-review/PUBLISHER_CLARIFICATION_EMAIL.md (draft, not sent).
- Training-data provenance limitations: e621/Danbooru absent from CREDITS; 514,070 declared sources vs 62,376 credits records; ~10,715 CC BY-SA; NotSoSafety credit missing from CREDITS. See TRAINING_DATA_PROVENANCE_RECONCILIATION.md.

## 2. Contributor ownership

- Full contributor register: legal-review/CONTRIBUTOR_OWNERSHIP_REGISTER.md.
- Commit audit: 241 commits; 233 khem73, 8 Freebuff, 75 AI-marked, 1 reconstructed baseline. No merges/PRs/CLAs.
- Eight Freebuff developer-authored commits: 0ff40e1b, 73a0ef6c, 76764360, ad6225a9, c13a3e74, c3f337b6, c46f0eff, fd1956bf (all 2026-12-20, Freebuff <dev@freebuff.com>).
- AI-assisted commit provenance: legal-review/AI_GENERATED_CODE_PROVENANCE_REGISTER.json (75 commits).
- Historical terms: AI_TOOL_TERMS_FINAL_REPORT.md.
- Available contractor records: none found (owner-held records requested).
- Remaining ownership questions: LB-12, LB-13, LB-14, LB-15, LB-16.

## 3. Third-party data

- StevenBlack evidence: STEVENBLACK_ATTRIBUTION_VERIFICATION.md (commit 8f043bbc, MIT, snapshot SHA 87111b33...).
- OISD evidence: OISD_DISTRIBUTION_REVIEW.md (snapshot 202612211655, GPL-3.0, snapshot SHA c2feab31...).
- Combined blocklist provenance: tools/blocklist_provenance.json (539,312 domains, 540 rules, SHA 6d8a1e24...).
- OISD-excluded alternative: tools/alt_build_stevenblack_only/blocklist_provenance.json (76,702 domains, 77 rules, SHA fe8babf0...).
- Attribution obligations requiring review: LB-03, LB-04.

## 4. AGPL compliance

- Root project licence: AGPL-3.0 (LICENSE, extension/LICENSE).
- Modification notices: missing (LB-06).
- Source availability plan: AGPL_CORRESPONDING_SOURCE_PLAN.md; REPRODUCIBLE_SOURCE_AVAILABILITY_REPORT.md.
- Corresponding package hashes: model-free 0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c; model-backed 23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7.
- Third-party licence inventory: THIRD_PARTY_COMPONENT_COMPLIANCE_MATRIX.md; tools/third_party_inventory.json.
- Model-backed vs model-free distinctions: PACKAGE_PROFILE_LICENCE_INVENTORY.json.

## 5. Privacy

- Data-flow inventory: DATA_FLOW_AND_RETENTION_REPORT.md.
- Privacy-policy draft: FINAL_PRIVACY_POLICY_DRAFT.md.
- Network-egress report: DATA_FLOW_AND_RETENTION_REPORT.md Section 2.5.
- Browser permission justification: CHROME_WEB_STORE_DISCLOSURE_DRAFT.md Section 2; EDGE_ADDONS_DISCLOSURE_DRAFT.md Section 2.
- Store disclosure drafts: CHROME_WEB_STORE_DISCLOSURE_DRAFT.md; EDGE_ADDONS_DISCLOSURE_DRAFT.md.

## 6. Reviewer decision matrix

- legal-review/FINAL_LEGAL_REVIEW_DECISION_MATRIX.json (20 rows).

## 7. Distribution gate

- legal-review/FINAL_DISTRIBUTION_GATE.md (11 conditions, 0 met).

## 8. Legal flags (unchanged)

- training_data_cleared = false
- training_data_review_status = not_independently_audited
- public_distribution_authorized = false
EOF
echo done