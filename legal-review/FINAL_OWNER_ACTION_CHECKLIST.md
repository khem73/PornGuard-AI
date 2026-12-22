# Final Owner Action Checklist

Date: 22 December 2026
Sprint: 41
Status: Owner actions required. No distribution authorized.

## 1. Identity and contact (placeholders)

- [ ] Supply operator legal name and registered address.
- [ ] Supply privacy contact email and privacy request mechanism.
- [ ] Supply support contact for store listings.
- [ ] Confirm whether a legal entity exists or whether the project operates as an individual.

## 2. Rights-holder confirmations

- [ ] Send publisher clarification email (legal-review/PUBLISHER_CLARIFICATION_EMAIL.md) to NotSoCompany after authorization.
- [ ] Send Freebuff clarification email (legal-review/FREEBUFF_CLARIFICATION_EMAIL.md) after authorization.
- [ ] Obtain publisher confirmation of redistribution rights for NotSoSafety nano.
- [ ] Obtain publisher confirmation of training-data provenance and CREDITS completeness.
- [ ] Obtain Freebuff, Inc. confirmation of the eight dev@freebuff.com commits and output ownership.

## 3. Private records (owner-held)

- [ ] Provide contractor, CLA and invoice records if any exist.
- [ ] Provide asset creation records for icons and logos.
- [ ] Provide Freebuff account connection evidence if applicable.
- [ ] Provide Delaware registry verification or equivalent (budget 0).

## 4. Privacy and retention

- [ ] Define data retention periods and automatic expiry.
- [ ] Publish privacy policy with real contact details.
- [ ] Review and approve privacy policy draft.

## 5. Technical

- [ ] Pin vendored ONNX Runtime version and checksums (P2).
- [ ] Verify transitive runtime components.
- [ ] Re-run timeout recovery harness and lifecycle memory tests (P1).
- [ ] Verify source correspondence against actual ZIP hashes.

## 6. Distribution

- [ ] Do not submit to Chrome Web Store or Edge Add-ons until all blockers close.
- [ ] Do not publish privacy policy until approved.
- [ ] Retain written reviewer decision before any distribution.
- [ ] Keep legal flags unchanged until a documented authorized process changes them.

## 7. Legal flags (must remain)

- training_data_cleared = false
- training_data_review_status = not_independently_audited
- public_distribution_authorized = false
EOF
echo done