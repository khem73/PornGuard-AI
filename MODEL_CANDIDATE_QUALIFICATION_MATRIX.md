# Model Candidate Qualification Matrix

Date: 20 December 2026

Branch: `feature/ai-v2-sprint8-qualification`

No weights downloaded, bundled or redistributed. Scores are not invented; evidence gaps are stated.

| Candidate | Type | Licence (weights) | Base licence | Training data | ONNX | Size | Browser WASM | Notes / gaps |
|---|---|---|---|---|---|---|---|---|
| NudeNet 320n (current production) | object detection (18 labels) | Unresolved (AGPL/PyPI conflict) | Ultralytics (AGPL-3.0) | Unresolved provenance | Yes (bundled) | ~? | Yes (measured) | Rights BLOCKED; baseline for detection |
| Owen XS (experimental) | whole-image classification (NSFL/NSFW/SFW) | MIT (declared) | Apache-2.0 (SwiftFormer) | Proprietary ~320k web-scraped; rights unresolved | Yes, preprocessing baked in | 13.1 MB | Likely (unmeasured) | Training-data rights unresolved; metadata NOT VERIFIED without artifact |
| NotSoSafety Nano | whole-image classification (4 targets) | Apache-2.0 (weights + ONNX + loader) | ConvNeXt-Femto notices | Dataset published (`notsosafety-vision-labels-images`), 493,051 images | Yes (fp16/fp32/int8) | 10.2 MB fp16 | Claimed browser-friendly | Teacher licence and dataset rights require review; strongest documented rights so far |
| Celarvel NSFW Filter 1.0 | whole-image classification (NSFW/borderline/safe) | Apache-2.0 | MobileNetV4 (Apache-2.0), DINOv2 teacher (Apache-2.0) | Mixed: Commons/Openverse/Open Images (attributed) + private set; LAION excluded; no minors | Yes (ONNX Runtime) | not stated | CPU/GPU/NPU | Dataset not redistributed but ATTRIBUTION.csv provided; training-data rights partly documented |
| Desert Ant Labs Moderator | image classification (NSFW) | Desert Ant Source-Available (commercial at scale) | not stated | Fully controlled provenance (licensed + synthetic) | Yes | not stated | Browser supported | Licence is not standard open; commercial scale requires paid licence; no purchase without approval |
| Marqo/KanariKanaru NSFW 384 | 2-class (sfw/nsfw) | Apache-2.0 | ViT-tiny | not stated in ONNX card; inherited from Marqo | ONNX export available | ~? | ONNX Runtime | Training-data provenance undocumented; 2-class only; no NSFL |
| AdamCodd ViT-base NSFW | 2-class (sfw/nsfw) | Apache-2.0 | ViT-B/16 | not stated | q8 ONNX | ~88 MB | WASM | Large; training data undocumented; 2-class only |
| OpenNSFW (Yahoo) | 2-class (nsfw) | BSD-2-Clause | ResNet-50 | not stated | ONNX conversion | ~? | CPU | Legacy; training data undocumented; 2-class only |

## Ranking (technical + legal readiness)

1. NotSoSafety Nano — best documented training-data rights and redistribution terms; Apache-2.0; browser-oriented; size acceptable. Evidence gaps: teacher licence, exact dataset rights, browser WASM benchmark.
2. Celarvel NSFW Filter 1.0 — Apache-2.0, attributed sources, excludes LAION/NudeNet data. Evidence gaps: full dataset rights audit, size/performance.
3. Owen XS — MIT weights, Apache base, but proprietary scraped training data unresolved. Keep experimental; no release.
4. Desert Ant Labs Moderator — strongest provenance but non-standard licence; commercial scale needs paid licence (blocked without approval).
5. NudeNet — rights blocked; production baseline only, not redistributable.
6. Marqo/KanariKanaru, AdamCodd, OpenNSFW — weaker provenance documentation; 2-class only; retained as reference.

## Required next steps

- Review teacher and dataset licences for NotSoSafety Nano and Celarvel.
- Run qualification harness on an owner-authorised artifact.
- No download or bundling until rights review completes.