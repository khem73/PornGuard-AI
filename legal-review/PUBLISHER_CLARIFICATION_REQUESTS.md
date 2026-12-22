# Publisher Clarification Requests (Draft)

Status: DRAFT. Not sent. Requires owner/guardian authorization and qualified reviewer approval before sending.
Recipient: NotSoCompany (publisher of notsosafety-vision-nano)
Subject: Clarification of rights for PornGuard AI use of notsosafety-vision-nano v0.10-preview

## 1. Context

PornGuard AI is an open-source browser extension (AGPL-3.0) that runs a local image-classification model on the user's device. We are evaluating the use of your model notsosafety-vision-nano v0.10-preview (revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5, SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675) in a browser extension distributed to end users. The model is currently treated as an internal review candidate only; no public distribution has been authorized.

We are not asking you to grant new rights beyond what your published licence provides. We are asking for written clarification of the rights and conditions that apply to our intended use, so that our independent legal reviewer can assess them.

## 2. Questions

1. Does the exact v0.10-preview artifact at revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 permit redistribution in binary (ONNX) form to end users?
2. Does the licence permit commercial distribution?
3. Does the licence permit advertising-supported distribution?
4. What notices and attributions must be retained, and in what form (LICENSE, NOTICE, CREDITS)?
5. What is your stated training-data provenance, and what are its limits (datasets, licences, filtering)?
6. Are there any additional conditions or separate terms applying to the ONNX export that are not in the Apache-2.0 licence text?
7. Can you confirm that the immutable revision cannot be rewritten or replaced after publication?
8. Can you confirm that all upstream training-data licences (as recorded in CREDITS.jsonl.gz) permit redistribution of the trained model in a browser extension?
9. Are there any restrictions on the use of the model's output (classification scores) in a content-blocking product?
10. Do you provide any warranty or indemnity for the model, or is it provided "as is"?

## 3. Materials we have retained

- LICENSE (Apache-2.0 text), NOTICE, CREDITS.jsonl.gz shipped with the package.
- Model binary SHA-256 and size verified.
- Immutable revision recorded.

## 4. Constraints

- Budget: 0. No licence purchase is authorized by us at this time.
- We have not modified the model weights.
- We have not redistributed the model publicly.

## 5. Note

This request is a draft. It must not be sent without owner/guardian authorization and qualified reviewer approval. No claim of clearance is made. Public distribution remains NO-GO pending your response and independent review.