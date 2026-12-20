# AGPL-3.0 Compliance Obligations (If Applicable)

## Separate evidence

1. Embedded ONNX metadata: `license = AGPL-3.0 License (https://ultralytics.com/license)`. This is direct evidence from the artifact itself.
2. NudeNet repository licence: GNU AGPL-3.0 (https://github.com/notAI-tech/NudeNet/blob/v3/LICENSE).
3. PyPI package metadata: MIT (https://pypi.org/project/nudenet/3.4.2/). This conflicts with the repo and embedded metadata.
4. Ultralytics published licensing position: trained YOLO models are AGPL-3.0; commercial use requires an Enterprise Licence (https://www.ultralytics.com/license). This is vendor evidence, not independent legal proof.

## If AGPL is confirmed applicable

- Keep the AGPL-3.0 license text with the distributed model.
- Provide corresponding source code for the combined work.
- State changes made to the upstream work.
- Preserve copyright and license notices.
- Do not add further restrictions.

## Section 13 (remote network interaction)

AGPL Section 13 requires offering source to users who interact with the software over a network. A locally running browser extension may not trigger this provision automatically. Whether it applies depends on how the software is used and distributed. This is an unresolved legal question, not a settled fact.

## For a browser extension

- The extension runs locally in the user's browser.
- Distribution of the packaged extension with weights still requires source availability and notices.
- Whether network interaction obligations apply is unresolved.

## Unresolved questions

- The maintainer has not confirmed whether the weights are AGPL.
- Ultralytics' position is evidence, not a final legal determination.
- Training-data rights are unresolved.
- The maintainer clarification is pending (Issue #198).

## Conclusion

AGPL compliance obligations can be documented, but the licence is not confirmed. Do not assume it is cleared.
