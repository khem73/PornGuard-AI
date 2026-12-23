# PHASE_RELEASE_11_LEGAL_EVIDENCE_AUDIT

## Scope
Consolidated inventory of legal and distribution obligations for the model-backed extension package.

Package: `dist/pornguard-ai-0.14.2-model-backed.zip`
ZIP SHA-256: `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`

## Audit results

1. NotSoSafety model redistribution permission
   - Status: CONDITIONALLY CLOSED
   - Evidence: `MODEL_RIGHTS_EVIDENCE.md`, `NOTSOSAFETY_MODEL_RIGHTS_EVIDENCE.md`, publisher discussion permission.
   - Limitation: publisher permission does not clear underlying training-image rights.

2. Model LICENSE and NOTICE inclusion
   - Status: CLOSED WITH EVIDENCE
   - Evidence: official LICENSE, NOTICE, and CREDITS included and byte-identical in the ZIP.

3. StevenBlack attribution and source authority
   - Status: CONDITIONALLY CLOSED
   - Evidence: pinned revision `8f043bbc6051809afd4507ccf145aa1e04a56695`, license file included.
   - Limitation: independent licence review still pending.

4. OISD GPL-3.0 compatibility
   - Status: OPEN — QUALIFIED REVIEW REQUIRED
   - Evidence: OISD provenance report and GPL-3.0 license file.
   - Limitation: compatibility with AGPL-3.0 distribution not independently confirmed.

5. AGPL corresponding-source obligations
   - Status: CONDITIONALLY CLOSED
   - Evidence: `AGPL_SOURCE_AVAILABILITY_CHECKLIST.md`, corresponding source archive referenced in `extension/MODIFICATIONS.md`.

6. Modification notices
   - Status: CLOSED WITH EVIDENCE
   - Evidence: `extension/MODIFICATIONS.md` documents generated and transformed files.

7. Freebuff/Codebuff contributor ownership
   - Status: OPEN — OWNER INPUT REQUIRED
   - Evidence: `legal-review/ai_marked_commits.json` (75 AI-marked commits), contributor ownership register.
   - Limitation: no contributor agreements or per-line provenance.

8. AI-assisted code provenance
   - Status: OPEN — QUALIFIED REVIEW REQUIRED
   - Evidence: `legal-review/AI_GENERATED_CODE_PROVENANCE_REGISTER.json`.
   - Limitation: marker presence does not establish authorship or copyright.

9. Contractor agreements and ownership
   - Status: OPEN — OWNER INPUT REQUIRED
   - Evidence: `CONTRIBUTOR_OWNERSHIP_AUDIT.md`, `CONTRIBUTOR_OWNERSHIP_REGISTER.md`.
   - Limitation: no signed contractor agreements on file.

10. Privacy policy and store disclosures
    - Status: CONDITIONALLY CLOSED
    - Evidence: privacy policy draft and permission minimization analysis exist.
    - Limitation: no store listing submitted or approved.

11. Third-party libraries and bundled assets
    - Status: CONDITIONALLY CLOSED
    - Evidence: `extension/THIRD_PARTY_NOTICES.md`, SBOM, license files in ZIP.
    - Limitation: transitive notice gaps documented in SBOM.

12. Public distribution authorization
    - Status: OPEN — OWNER INPUT REQUIRED
    - Evidence: `public_distribution_authorized=false` in distribution status.
    - Limitation: no authorization granted.

## Classification summary
- CLOSED WITH EVIDENCE: 2
- CONDITIONALLY CLOSED: 5
- OPEN — OWNER INPUT REQUIRED: 3
- OPEN — THIRD-PARTY EVIDENCE REQUIRED: 0
- OPEN — QUALIFIED REVIEW REQUIRED: 2

## Strict flags (unchanged)
- public_distribution_authorized=false
- training_data_cleared=false
- ai_accuracy_established=false

## Note
This audit does not invent agreements, permissions, approvals, or ownership evidence. Public distribution remains not authorized.