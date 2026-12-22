# Publisher Clarification Email (Draft)

Date: 22 December 2026
Sprint: 38
Status: DRAFT. Not sent. Requires owner/guardian authorization and qualified reviewer approval before sending.
Recipient: NotSoCompany (publisher of notsosafety-vision-nano)
Channel: To be determined by owner (publisher contact email or issue tracker). Do not send without authorization.
Subject: Clarification of redistribution rights for PornGuard AI use of notsosafety-vision-nano v0.10-preview

## 1. Purpose of this draft

This is a professional email draft requesting written clarification of the rights and conditions that apply to a specific, pinned model artifact. It does not misrepresent the project's current legal status, does not claim the model is cleared, does not imply publisher endorsement, and does not ask the publisher to provide legal advice on unrelated project components. It is prepared for owner review only.

## 2. Email body (draft)

---

**To:** [Publisher contact address — to be confirmed by owner; do not invent]
**From:** [Project owner address — to be confirmed; do not invent]
**Subject:** Clarification of redistribution rights for PornGuard AI use of notsosafety-vision-nano v0.10-preview

Dear NotSoCompany team,

I am writing on behalf of PornGuard AI, a browser extension project that runs image classification locally on the user's device. We are evaluating your model notsosafety-vision-nano for possible use in a browser extension. We have not distributed the model publicly, have not modified its weights, and have not claimed any clearance. We are asking for written clarification so that our independent legal reviewer can assess the position. We are not asking you to grant rights beyond what your published licence provides, and we are not asking for legal advice on other parts of our project.

**Artifact we have pinned**

- Publisher: NotSoCompany
- Repository: NotSoCompany/notsosafety-vision-nano
- Release: v0.10-preview
- Training run: s1-v5.1-nano
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact path: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19,870,256 bytes
- Publisher-declared licence: Apache-2.0

We have retained your LICENSE, NOTICE, and CREDITS.jsonl.gz files alongside the binary, with their hashes recorded.

**Questions**

1. Does the exact v0.10-preview artifact at revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 permit redistribution in binary (ONNX) form to end users?
2. Does the licence permit commercial distribution?
3. Does the licence permit advertising-supported distribution?
4. What notices and attributions must be retained, and in what form (LICENSE, NOTICE, CREDITS)?
5. What is your stated training-data provenance, and what are its limits (datasets, licences, filtering, exclusions)?
6. Are there any additional conditions or separate terms applying to the ONNX export that are not in the Apache-2.0 licence text?
7. Can you confirm that the immutable revision cannot be rewritten or replaced after publication?
8. Can you confirm that all upstream training-data licences (as recorded in CREDITS.jsonl.gz) permit redistribution of the trained model in a browser extension?
9. Are there any restrictions on the use of the model's output (classification scores) in a content-blocking product?
10. Do you provide any warranty or indemnity for the model, or is it provided "as is"?

We would also be grateful if you could clarify the following points about the training data, which our reviewer has identified as gaps in the published record:

11. The manifest lists e621 and Danbooru as training sources, but neither appears in CREDITS.jsonl.gz. Were images from these sources used, and under what terms?
12. What is the provenance and licence of the synthetic images (248,517 of 514,070)?
13. The ISIC dataset record mentions CC-BY-NC as a possible per-image licence, but no image record in CREDITS carries that licence. Were any CC-BY-NC images used?
14. For the sources recorded only at dataset level (FairFace, WebSight, COCO, Met Open Access, ScreenSpot, ChartQAPro, BlenderLore, SCFD), are per-image licences recorded anywhere?

We are not asking you to provide legal advice on other parts of our project, and we are not asking you to endorse our product. We are asking for factual clarification of the rights and conditions that apply to your model, so that our reviewer can assess them.

We are happy to provide any further technical detail about how we have pinned and verified the artifact. We have not modified the model weights.

Thank you for your time.

[Signature block — project owner; to be completed by owner]

---

## 3. What this email does not do

- It does not state that the model is cleared. It states the opposite: the model is an internal review candidate only.
- It does not claim publisher endorsement. It asks for clarification only.
- It does not request legal advice on unrelated components (blocklists, AGPL, contributor rights, privacy). Those are handled separately.
- It does not accept terms on anyone's behalf.
- It does not offer payment or request services beyond written clarification.

## 4. Constraints and handling

- Budget: 0. No payment is offered or authorized.
- The model weights are not modified.
- The model has not been redistributed publicly.
- Original history and attribution are preserved.
- This email must not be sent without explicit owner/guardian authorization and qualified reviewer approval.
- A publisher response must be preserved verbatim with its source and date.

## 5. Relationship to prior drafts

This draft supersedes the publisher questions in legal-review/PUBLISHER_CLARIFICATION_REQUESTS.md and legal-review/MODEL_RIGHTS_FINAL_EVIDENCE_REPORT.md Section 8, consolidating them into a single professional email. The earlier drafts remain as evidence of the investigation. No new rights are asserted by this consolidation.

## 6. Note

No claim of clearance is made. Public distribution remains NO-GO pending the publisher's response and independent review.
