# AI Model Rights and Provenance Gate

## Artifact

- NudeNet 320n ONNX: SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Upstream: NudeNet (github.com/notAI-tech/NudeNet), version tag v0.x (exact tag not pinned in repo; TBD).
- YOLO base: Ultralytics YOLOv8 (AGPL-3.0). Weight licence evidence: TBD.
- Training data provenance: unresolved (CSAM risk signal Oct 2025 not cleared).

## Separation

- Technical capability: model executes in browser via ONNX WASM; verified.
- Source-code licensing: project licence TBD; compatibility subject to legal review.
- Weight licensing: NudeNet weights; licence terms TBD.
- Training-data rights: unresolved; requires qualified evaluator.

## Decision matrix

| Route | Technical | Source licence | Weight licence | Training data | Status |
|---|---|---|---|---|---|
| Public redistribution | OK | TBD | TBD | Unresolved | Blocked |
| Private owner preview | OK | N/A (private) | N/A | N/A | Allowed |
| Model-free public beta | OK (no model) | OK | N/A | N/A | Available |

## Conclusion

No legal clearance claim. Owner approval required before any public redistribution or model change. Do not download alternative models.