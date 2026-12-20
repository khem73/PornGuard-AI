# NudeNet Exact Artifact License Audit

## Artifact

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
- names: 18 classes (FEMALE_GENITALIA_COVERED, FACE_FEMALE, ...)

## Findings

1. The embedded model metadata explicitly states AGPL-3.0 and links to Ultralytics.
2. The upstream repository LICENSE at v3 is GNU AGPL-3.0.
3. PyPI metadata says MIT, but this conflicts with the repo and embedded metadata. The stricter AGPL is assumed.
4. Ultralytics states trained YOLO models are AGPL-3.0 and commercial use requires an Enterprise License.
5. The model is based on Ultralytics YOLOv8n (README model table).

## Evidence URLs

- Repo license: https://github.com/notAI-tech/NudeNet/blob/v3/LICENSE
- Release: https://github.com/notAI-tech/NudeNet/releases/tag/v3.4-weights
- PyPI: https://pypi.org/project/nudenet/3.4.2/
- Ultralytics license: https://www.ultralytics.com/license
- Third-party compliance example: https://github.com/techma-technology/nudenet_svc/blob/main/COMPLIANCE.md

## Answer

AGPL-3.0 is the only licence directly attached to the exact artifact via embedded metadata and upstream repo license. The PyPI MIT metadata does not override it. Commercial/ad-supported redistribution under AGPL requires full compliance with AGPL obligations. The model's export from YOLOv8 introduces Ultralytics' AGPL derivative-work claim.
