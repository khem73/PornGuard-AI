# NudeNet Exact Artifact License Audit

## Artifact identity

- File: extension/models/nudenet-320n.onnx
- SHA-256: c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
- Size: 12,150,158 bytes
- Source release: notAI-tech/NudeNet v3.4-weights, published 2024-06-30, target v3.
- PyPI package: nudenet 3.4.2, published 2024-07-03.

## Embedded ONNX metadata

- producer_name: pytorch
- producer_version: 2.3.1
- date: 2024-06-29T12:33:11.874221
- version: 8.2.46
- license: AGPL-3.0 License (https://ultralytics.com/license)
- task: detect
- imgsz: [320, 320]
- names: 18 classes

## NudeNet repository licence

- GNU AGPL-3.0 (https://github.com/notAI-tech/NudeNet/blob/v3/LICENSE).

## PyPI package metadata

- License: MIT (https://pypi.org/project/nudenet/3.4.2/).
- This conflicts with the repository and embedded metadata. The stricter AGPL is assumed.

## Ultralytics published licensing position

- Trained YOLO models are AGPL-3.0.
- Commercial use requires an Enterprise Licence (https://www.ultralytics.com/license).
- This is vendor evidence, not independent legal proof.

## Exact legal status of the distributed model artifact

- The artifact's embedded metadata and upstream repo license point to AGPL-3.0.
- The PyPI MIT metadata does not override the repo or embedded metadata.
- Ultralytics' position is important evidence but does not settle every question about this exact NudeNet artifact.
- The exact legal status remains unresolved pending maintainer clarification.

## Maintainer clarification status

- Submitted as a comment on Issue #198: https://github.com/notAI-tech/NudeNet/issues/198#issuecomment-7880311381
- Response: pending.

## Unresolved questions

- Whether the weights themselves are AGPL or MIT.
- Whether commercial/ad-supported distribution is permitted.
- Whether AGPL Section 13 applies to a locally running browser extension.
- Training-data rights and provenance.
- Required attribution and source obligations.

## Conclusion

AGPL-3.0 is the most directly attached licence, but it is not confirmed. Do not redistribute until clarification is received.
