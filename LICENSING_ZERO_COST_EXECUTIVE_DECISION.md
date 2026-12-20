# Licensing Zero-Cost Executive Decision

## Current state

PornGuard AI uses NudeNet 320n ONNX (SHA-256 c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f). The model metadata declares AGPL-3.0. The repo license is AGPL-3.0. PyPI metadata says MIT, but the stricter AGPL applies. Training-data provenance is undisclosed and there is an adverse CSAM finding adjacent to the NudeNet dataset.

## Decision

D. Blocked: no sufficiently supported public model-distribution path yet.

## Why

- The exact artifact's metadata says AGPL-3.0.
- The maintainer has not clarified whether the weights themselves are MIT or AGPL.
- Ultralytics states trained YOLO weights are AGPL derivative works.
- No training-data provenance or consent evidence exists.
- There is a known adverse CSAM finding related to the NudeNet dataset.

## Zero-cost options to pursue

1. Ask the NudeNet maintainer for written clarification.
2. Evaluate bring-your-own-model architecture.
3. Consider alternative models only after license and provenance review.

No paid licensing or model replacement is authorised by this mission.
