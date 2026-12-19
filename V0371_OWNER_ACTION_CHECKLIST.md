# PornGuard AI V037.1 — Owner Action Checklist

Owner actions are required before any store submission. Contractor items are
listed separately.

## A. Owner decisions

- [ ] Approve or reject the revised store copy in V0371_STORE_CLAIM_AUDIT.md.
- [ ] Decide whether the product name "PornGuard AI" remains acceptable for a
      model-free public beta.
- [ ] Decide whether to add more neutral screenshots beyond the two provided.
- [ ] Approve submission of the Microsoft policy clarification draft, or edit it
      first.
- [ ] Approve the Partner Center support request submission from the owner
      account. The contractor must not submit it.
- [ ] Approve any future change to the frozen V037 package.
- [ ] Approve actual submission to Microsoft Partner Center.

## B. Owner-supplied data

- [ ] Support URL.
- [ ] Privacy policy URL.
- [ ] Publisher or developer name.
- [ ] Contact email.
- [ ] Website URL.

## C. Contractor tasks before submission

- [ ] Correct stale CI run links in V037 reports. Done in this branch:
      push run 50504375646, PR run 50504380102.
- [ ] Pin the StevenBlack upstream commit in tools/make_big_list.py.
- [ ] Record the StevenBlack acquisition date, upstream file SHA-256 and merged
      adult.json SHA-256.
- [ ] Pin the oisd upstream snapshot version and SHA-256.
- [ ] Rebuild and rerun artifact validation if the list changes.
- [ ] Run website acceptance in an approved clean environment without bypassing
      network security controls, or document the limitation.
- [ ] Apply owner-approved store copy changes.
- [ ] Keep PR #5 in draft until owner approval.

## D. Items that must not be done without owner approval

- Merging PR #5.
- Publishing to Microsoft Partner Center.
- Signing or releasing a build.
- Changing the distributed ZIP.
- Deleting branches, tags, historical packages or CI evidence.
- Claiming Microsoft policy approval.

## E. Blocker ownership

| Blocker | Owner | Contractor |
|---|---|---|
| Microsoft policy compatibility | Owner submits clarification; contractor drafts | Contractor documents |
| Website acceptance environment | Owner provides approved runner | Contractor runs or documents |
| Support URL, privacy URL, publisher details | Owner supplies | Contractor inserts |
| StevenBlack provenance pinning | Owner approves list refresh | Contractor implements |
| oisd provenance pinning | Owner approves list refresh | Contractor implements |
| Actual store submission | Owner approves and submits | Contractor prepares |