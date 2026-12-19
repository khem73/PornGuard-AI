# AI Recovery — NudeNet Rights Audit

Date: 2026-12-19
Nature: Source review, not legal advice.

## 1. Four separate rights questions

1. **Original project code licence**: AGPL-3.0 (changed from MIT in commit b5e7fa8, 2023-11-06).
2. **Model weight licence**: No separate weights licence or model card exists for 320n. The author stated in GitHub issue #177 that "since yolov8 is used, it has to be AGPL." PyPI still declares MIT (stale). Ultralytics YOLOv8 is AGPL-3.0 by default; proprietary use requires an Enterprise licence.
3. **Base architecture and dependency licences**: Ultralytics YOLOv8 (AGPL-3.0), ONNX Runtime (MIT), onnxruntime-web (MIT).
4. **Training-data provenance and rights**: Not documented for v3.4 320n. Historical v2 used ~160k auto-labelled images from Reddit/PornHub/GantMan's dataset. The Canadian Centre for Child Protection reported in October 2025 that the NudeNet dataset contained nearly 680 known or suspected CSAM/harmful images.

## 2. Exact source and revision

- Repository: `notAI-tech/NudeNet`, branch `v3`.
- Weights release: `v3.4-weights` (no release notes, no model card).
- Author: Bedapudi Praneeth (bedapudi6788).

## 3. Redistribution in a browser extension

- No express grant or denial found for redistributing 320n in a browser extension.
- AGPL-3.0 permits redistribution with compliance (licence, notices, source availability).
- A closed-source/proprietary extension is not clearly permitted without AGPL compliance or additional permission.
- Author has not replied to commercial-licence requests (issues #197, #198, #204, #206 remain open).

## 4. Training data

- v3 README does not document the 320n training dataset.
- Issue #200 (dataset provenance) has no maintainer response.
- Historical data collection: Reddit NSFW subreddits, PornHub thumbnails, GantMan's dataset, Facebook profile images.
- CSAM findings (Oct 2025) make redistribution and use of weights trained on that data a serious risk.

## 5. Clarification request draft

A draft letter should be sent to the NudeNet author requesting:
- Written clarification of the licence applicable to 320n.onnx weights.
- Whether redistribution in a browser extension is permitted and under what terms.
- Whether a commercial/proprietary licence is available and its cost.
- Dataset lineage and consent documentation for v3.4 320n.
- Whether the model was trained on data affected by the CSAM findings.

## 6. Verdict

- **NO-GO** for redistributing NudeNet 320n in a public browser extension today.
- Condition: written permission or AGPL-compatible release, plus dataset provenance assurance.