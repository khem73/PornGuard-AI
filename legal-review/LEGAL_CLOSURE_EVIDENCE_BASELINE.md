# Legal Closure Evidence Baseline

Date: 22 December 2026
Sprint: 37
Branch: fix/sprint29-final-ai-release-candidate
Starting SHA (actual HEAD used): 13df8f4167fcba010b968114efe3e70ea9270834 (Sprint 36 head; prompt-stated 1ecc60c is its parent, Sprint 35)
Status: Evidence preparation only. Not legal advice. Not legal clearance. Not distribution authorization.

## 1. Purpose and scope

This document establishes the legal evidence baseline for PornGuard AI. It records which documents exist, which hashes and SHAs were verified, which findings are stale or contradictory, and which evidence is missing. It does not rewrite historical evidence to make the project appear cleared. Public distribution remains NO-GO.

## 2. Legal-review directory inventory

All nine files referenced by the Sprint 37 brief exist in `legal-review/`:

| File | Exists | Size (bytes) | Notes |
|---|---|---|---|
| PROJECT_LEGAL_SUMMARY.md | Yes | 2558 | Summary index; flags all items pending review. |
| MODEL_RIGHTS_EVIDENCE.md | Yes | 3279 | NotSoSafety model rights; publisher-declared Apache-2.0. |
| BLOCKLIST_LICENSING_EVIDENCE.md | Yes | 2911 | StevenBlack + OISD snapshots, hashes verified. |
| AGPL_COMPLIANCE_REVIEW.md | Yes | 2558 | AGPL-3.0 compliance; gaps listed. |
| CONTRIBUTOR_OWNERSHIP_REGISTER.md | Yes | 3380 | 229 commits; 8 Freebuff-authored. |
| AI_TOOL_TERMS_AND_CODE_PROVENANCE.md | Yes | 48422 | Freebuff/Codebuff/ChatGPT terms investigation. |
| LEGAL_QUESTIONS_FOR_REVIEWER.md | Yes | 3909 | 27 questions for reviewer. |
| MISSING_EVIDENCE_CHECKLIST.md | Yes | 2697 | Missing/unknown items. |
| ai_marked_commits.json | Yes | 29858 | 75 unique AI-marked commits. |

Every referenced document exists. No missing referenced files.

## 3. SHA and artifact hash verification

All hashes below were re-computed on 22 December 2026 and match the recorded values.

### 3.1 Model artifact

- File: `extension/models/notsosafety-nano.onnx` and `dist/staging/model-backed/extension/models/notsosafety-nano.onnx`
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 — VERIFIED (both copies identical).
- Size: 19,870,256 bytes — VERIFIED.
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 (publisher-declared; not independently verified as immutable).

### 3.2 Model licence materials

- `extension/third_party_licenses/notsosafety/LICENSE`: SHA-256 ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d, 11,284 bytes — VERIFIED.
- `extension/third_party_licenses/notsosafety/NOTICE`: SHA-256 16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307, 602 bytes — VERIFIED.
- `extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz`: SHA-256 0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec, 2,558,118 bytes — VERIFIED.

### 3.3 Blocklist snapshots

- `third_party_data/stevenblack_hosts_porn-only.txt`: SHA-256 87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7 — VERIFIED.
- `third_party_data/oisd_nsfw_domainswild.txt`: SHA-256 c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793 — VERIFIED.
- `extension/rules/adult.json`: SHA-256 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17, 10,493,840 bytes, 539,312 domains in 540 rules — VERIFIED.

### 3.4 Git SHAs

- All eight `Freebuff <dev@freebuff.com>` commits exist in the repository and were verified by `git cat-file -t` and `git log`:
  - 0ff40e1bcee32fc7e8ffed25f67322f6a4a0ba23 (2026-12-20, Sprint 15)
  - 73a0ef6cb66d180e7895eba29dc5aa19eede3d1d (2026-12-20, SHA update)
  - 76764360d6692665f5b742b5e3a20ef249a61036 (2026-12-20, Sprint 19)
  - ad6225a976bc53a4212e66ed57885b3eb0505a87 (2026-12-20, Sprint 16)
  - c13a3e740cf89a66f7d5743b3e524c29a3bf93d7 (2026-12-20, Sprint 18)
  - c3f337b622309ff516c0bf6e67e90d2adcd398d7 (2026-12-20, Sprint 17)
  - c46f0eff2f4e723eaeb3609e2b57a7fc055cbe85 (2026-12-20, SHA update)
  - fd1956bf553bc37dce17b557af4f2e467f7e0583 (2026-12-20, SHA update)
- Author and committer for all eight: `Freebuff <dev@freebuff.com>`.
- Sprint 35 commit 1ecc60c2677d831118a6242dd0c453873ff95405 — VERIFIED (exists).
- Sprint 36 commit 13df8f4167fcba010b968114efe3e70ea9270834 — VERIFIED (exists, current HEAD).

### 3.5 ONNX Runtime Web

- Version 1.31.1 recorded in `extension/THIRD_PARTY_NOTICES.md` and embedded in `ort.wasm.min.mjs` (`var rn="1.31.1"`). The vendored files are not version-pinned by checksum in the repository; the version string is the only pin. (NOT VERIFIED at checksum level — see Section 5.)

## 4. Historical terms matched to usage dates

- GitHub commit markers are dated 2026-12-15 through 2026-12-21. These establish commit dates, not necessarily first-use dates.
- Freebuff Terms applicable during the attributed commit period: last updated 2026-10-13, effective 2026-11-12 (archived). The current version (last updated 2026-11-25, effective 2026-12-26) had not yet taken effect.
- ChatGPT Terms applicable: individual Terms of Use effective 2026-01-01 (previous 2024-12-11); Usage Policies effective 2026-11-20.
- Whether the output-ownership clause existed in earlier Freebuff versions (2026-07-22, 2026-09-02) is NOT VERIFIED.
- Whether the output-ownership clause existed in the Codebuff-era Terms (2024-10-09) is NOT VERIFIED.

## 5. Contradictory and stale findings corrected

| Item | Stale finding | Corrected finding |
|---|---|---|
| OISD/StevenBlack pin status | `OISD_STEVENBLACK_DECISION.md` (Sprint 28) said revisions "not individually pinned". | Sprint 29 pinned both: StevenBlack commit 8f043bbc..., OISD snapshot version 202612211655. Hashes verified in Section 3.3. |
| StevenBlack status | Same doc: "PENDING (revision not pinned)". | Revision now pinned; status remains PENDING INDEPENDENT REVIEW (rights, not pin). |
| Total commits | `CONTRIBUTOR_OWNERSHIP_REGISTER.md` said latest commit 44ab97c (2026-12-21). | Current HEAD is 13df8f4 (2026-12-22). The 44ab97c reference is stale by one sprint; the register was last regenerated before Sprint 36. |
| AI-marked commits | Register said "75 unique AI-marked commits" and "8 Freebuff dev commits". | Re-verified against `legal-review/ai_marked_commits.json`: 75 unique AI-marked commits + 8 Freebuff dev commits = 83 commits with AI or Freebuff-dev attribution out of 229+ total. Consistent. |
| Legal entity continuity | `AI_TOOL_TERMS_AND_CODE_PROVENANCE.md` Section 1.2: strongly supported but NOT VERIFIED at registry level that Freebuff, Inc. is the same Delaware entity as Codebuff, Inc. / Manicode Inc. | Unchanged: still NOT VERIFIED. Delaware registry check not performed (budget 0). |
| Vendored ONNX Runtime | `AGPL_COMPLIANCE_REVIEW.md` listed ONNX Runtime Web 1.31.1 MIT. | Version string present in binary; no checksum pin or provenance file in repository. Status: NOT VERIFIED (P2). |

## 6. Publisher declarations distinguished from independent conclusions

The following are PUBLISHER-DECLARED, not independently verified:

- NotSoSafety model licence: Apache-2.0 (publisher-declared).
- NotSoSafety free commercial use under Apache-2.0 (publisher-declared).
- Training dataset attributions in CREDITS.jsonl.gz (publisher-declared; CC BY / CC BY-SA / CC0).
- ONNX Runtime Web 1.31.1 MIT (upstream project-declared).
- StevenBlack/hosts MIT (upstream-declared).
- OISD GPL-3.0 (upstream-declared).
- Public Suffix List MPL-2.0 (upstream-declared).

None of the above constitutes an independent legal opinion. Independent review is required before any of these can be treated as clearance.

## 7. Missing evidence (explicitly identified)

See `legal-review/MISSING_EVIDENCE_CHECKLIST.md` for the full list. Summary of the highest-priority missing items:

- Independent legal opinion on model licence (NOT VERIFIED).
- Training-data rights audit (NOT VERIFIED).
- Publisher clarification responses (NOT SENT; owner authorization required).
- OISD GPL-3.0 compatibility (NOT VERIFIED).
- StevenBlack upstream contributor terms beyond MIT (NOT VERIFIED).
- Contractor agreements, invoices, CLAs (MISSING).
- Freebuff account records: plan, dates, repository connection, contribution terms acceptance (MISSING).
- ChatGPT account records: plan, dates, training opt-out, image generation history (MISSING).
- Code provenance per block: Freebuff vs ChatGPT vs human (MISSING).
- Freebuff minimum-age compliance (UNVERIFIED; owner described as minor).
- Asset creation records for icons and logos (MISSING).
- Parent/guardian ownership confirmation (MISSING).
- Modification notices for AGPL (MISSING).
- Corresponding source availability plan (MISSING).
- Transitive runtime component verification against staged build (MISSING).
- Vendored ONNX Runtime version pin and checksums (MISSING).

## 8. Legal flags (unchanged)

- `training_data_cleared`: false
- `training_data_review_status`: not_independently_audited
- `public_distribution_authorized`: false

No flag was changed by this sprint.

## 9. Baseline conclusion

The evidence baseline is established: all referenced documents exist, all recorded hashes and SHAs were re-verified, stale findings (OISD/StevenBlack pin status, commit count, entity continuity) are corrected or explicitly marked NOT VERIFIED, publisher declarations are distinguished from independent conclusions, and missing evidence is explicitly identified. Public distribution remains NO-GO.