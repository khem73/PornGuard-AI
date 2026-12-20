# Outreach Drafts — Licensing Clearance Strike

Audit date: 20 December 2026

Status: **DRAFTS ONLY. NO MESSAGE HAS BEEN SENT.** These drafts are prepared for
an authorised adult project representative to review, edit and send.

## Draft 1 — NotSoCompany (Hugging Face community discussion)

Recipient: NotSoCompany / cakedan, via the official Hugging Face repository
discussion or community channel for
`NotSoCompany/notsosafety-vision-nano`.

Do not use the artist opt-out address for general licensing questions.

Subject: Licensing and redistribution clarification for
`notsosafety-vision-nano` revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`

Message:

Hello,

I am developing PornGuard AI, a browser extension that performs AI image
classification locally on the user's device. We are evaluating
`NotSoCompany/notsosafety-vision-nano` for possible use in a future build.

We have pinned the following identity in our project:

- Repository: `https://huggingface.co/NotSoCompany/notsosafety-vision-nano`
- Revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
- Model-card version: `v0.10-preview`
- Training run: `s1-v5.1-nano`
- Artifact: `onnx/notsosafety-vision-nano.fp16.onnx`
- Artifact SHA-256: `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`
- Artifact size: 10,200,625 bytes
- Metadata file: `onnx/notsosafety-vision-nano.json`
- Metadata SHA-256: `737fba747f998547546dea94e04afecffd503bfafe9d2777a6447c181f5e2e0f`

Could you please clarify:

1. Does revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` correspond to
   `v0.10-preview` and training run `s1-v5.1-nano`?
2. Is the Apache-2.0 `LICENSE` file at that revision the licence for the model
   weights and the ONNX exports, including the fp16 artifact above?
3. Does Apache-2.0 permit us to redistribute that exact ONNX artifact inside a
   publicly distributed browser extension?
4. What are the required `NOTICE` and attribution contents for such a
   redistribution?
5. Do the base-model notices for `timm/convnext_femto.d1_in1k` and
   `notsosafety-vision-large` need to be reproduced verbatim?
6. Does `CREDITS.jsonl.gz` need to accompany redistributed weights, or is a
   documented reference and hash sufficient?
7. What rights or permissions support each training-data source listed in the
   model card, and do any of those sources restrict redistribution of a model
   trained on them?
8. Does the publisher grant commercial redistribution of this precise artifact,
   or only commercial use of the model?
9. Are there any restrictions affecting browser extensions, application
   packaging, model outputs, or threshold use?
10. Are there trademark restrictions on using `NotSoSafety` or `NotSoCompany`
    names beyond describing the origin of the model?
11. How should artist opt-out requests be handled by downstream redistributors?

We will not redistribute the model until these points are clarified. Thank you
for your work.

## Draft 2 — NudeNet rights holders (hold until 2027-01-03)

Recipient: notAI-tech, via the existing GitHub issue #198. Do not create a
duplicate issue or post repeatedly. The existing comment already asks the
relevant questions.

Hold condition: the project comment was posted on 2026-12-20. Wait until
2027-01-03 before sending a follow-up, unless the project owner directs
otherwise.

If no reply is received, use this concise follow-up in the same issue:

Hello again,

I am following up on the licensing questions posted above for PornGuard AI.

We are still evaluating the exact file:

- Release: `v3.4-weights`
- File: `320n.onnx`
- SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`

For clarity, the specific points we still need are:

1. Which licence applies to that exact SHA-256?
2. Does the PyPI MIT metadata apply to it, or is it stale?
3. May it be redistributed inside a free, advertising-supported AGPL-3.0
   browser extension?
4. What corresponding source, notices and attribution are required?
5. Does the NudeNet author hold the rights needed for the YOLOv8-derived
   fine-tune, or must Ultralytics also grant permission?
6. What training data was used for v3.4, and what are its rights and
   restrictions?

If NudeNet refers us to Ultralytics, the following questions should go to
Ultralytics:

1. Is the exact `320n.onnx` SHA-256 above covered by Ultralytics AGPL-3.0?
2. Is NudeNet's AGPL-3.0 grant sufficient, or must Ultralytics also grant
   redistribution rights?
3. What is the corresponding source for the fine-tuned weights?
4. Is a free, advertising-supported browser extension "commercial" under the
   Ultralytics terms?
5. What notices and attribution are required?
6. Are there Responsible Use Policy restrictions for a local sexual-content
   detector?

We have not redistributed the model and will not do so until these points are
clarified.

## Draft 3 — Desert Ant Labs

Recipient: `licensing@desertant.com`

Subject: Licensing inquiry for PornGuard AI browser extension

Message:

Hello,

I am evaluating Desert Ant Labs Moderator for a student-led browser extension
called PornGuard AI. The extension performs content moderation locally in the
browser. No account or integration has been created yet, and no SDK has been
downloaded or executed.

Before making any decision, I would like clarification on the following:

1. Does the SDK officially support Chrome and Edge Manifest V3 extensions?
2. Does it support inference within an offscreen document?
3. Does it support local browser execution without a server deployment?
4. What metadata is sent during licence checks?
5. How is the application API key protected in a public extension?
6. What happens without internet connectivity?
7. How are monthly licences counted for multiple browsers and installations?
8. Does the free tier cover a publicly distributed student-led extension?
9. Are there additional attribution or acceptable-use requirements?
10. Does any term conflict with a privacy-first design that avoids sending user
    content?

We are not accepting terms, creating an account, downloading the SDK or
integrating it until an authorised adult project representative has reviewed
your response.

Thank you.