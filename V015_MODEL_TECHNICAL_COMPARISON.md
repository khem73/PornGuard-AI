# v0.15 Model Technical Comparison

Date: 16 December 2026
Status: **RESEARCH / VERIFIED METADATA AND EDGE CONTRACTS; NO PRODUCTION
CHANGE.** Candidate weights were run only in the isolated research probe in
Microsoft Edge 159.0.4402.55. Precision, recall, TP, FN and FNR are
**NOT MEASURED**. Vendor accuracy claims are **NOT VERIFIED** by us.

Reports referenced: `tools/model_research/metadata_report.json`,
`tools/model_research/edge_feasibility_report.json`,
`tools/model_research/catalog.json`.

---

## 1. Models compared

| Property | NudeNet 320n (frozen baseline) | OwenElliott XS | Marqo 384 (KanariKanaru ONNX export) |
| --- | --- | --- | --- |
| Model type | Object detector | Image classifier | Image classifier |
| File / SHA-256 | `nudenet-320n.onnx` / `c15d8273…0f0f` | `image-safety-classifier-xs.onnx` / `8c28c49d…b689` | `model.onnx` / `e9350e57…24d2` |
| Size | 12,150,158 bytes | 13,137,569 bytes | 22,450,633 bytes |
| ONNX opset | 17 | 18 | 17 |
| Architecture | Ultralytics YOLOv8n-based | SwiftFormer XS (`timm/swiftformer_xs.dist_in1k` base) | ViT-tiny (`vit_tiny_patch16_384`) |
| Label set | 18 NudeNet body-part labels (see `engine.js`) | NSFL, NSFW, SFW | nsfw, safe |
| Weight licence status | **UNRESOLVED** | MIT weights; training-data rights unresolved → **LICENSING REVIEW REQUIRED** | Apache-2.0 declared; source LICENSE file absent, export chain and training-data rights unresolved → **LICENSING REVIEW REQUIRED** |

Vendor claims (not our measurements): OwenElliott card lists 97.76% accuracy
for XS on the author's dataset; Marqo card lists 98.56% on its own 20,000-image
test set. These datasets are not released and the numbers are not independently
verified.

---

## 2. Input tensor contracts (real inspection)

| Field | NudeNet 320n | OwenElliott XS | Marqo 384 |
| --- | --- | --- | --- |
| Input name | `images` | `image` | `input` |
| Input type | `tensor(float)` | `tensor(float)` | `tensor(float)` |
| Declared shape | `[batch, 3, height, width]` (dynamic) | `[batch_size, 3, 224, 224]` (dynamic batch) | `[1, 3, 384, 384]` (fixed) |
| Shape used in production / probe | `[1, 3, 320, 320]` | `[1, 3, 224, 224]` | `[1, 3, 384, 384]` |
| Layout | NCHW | NCHW | NCHW |
| Colour order | BGR in production (`toTensorFromRGBA` writes B, G, R) | RGB | RGB |
| Value range | 0..1 (pixel / 255) | 0..255 (pixels); normalisation inside graph | -1..1: `(pixel/255 - 0.5) / 0.5` |
| Resize / placement | Resize short-to-fit then pad top-left on black 320×320 (production) | Direct resize to 224×224; bilinear intent | Direct resize to 384×384; Catmull-Rom / bicubic intent |
| Runtime path measured | Production `offscreen.js` path (archived M4 baseline) | Research probe (canvas + ORT WASM) | Research probe (canvas + ORT WASM) |

### Why these fields matter

- **Name and shape** must match exactly. ONNX Runtime rejects wrong shapes;
  the research probe and Python tests also validate them before running.
- **Colour order** changes the model's input. NudeNet's production pipeline
  specifically feeds BGR to match the original Python detector. OwenElliott
  and Marqo cards expect RGB. Feeding RGB to NudeNet, or BGR to the
  candidates, would be a silent accuracy bug.
- **Value range** differs: NudeNet divides by 255 and expects 0..1.
  OwenElliott's ONNX graph includes normalisation, so we pass 0..255.
  Marqo's graph does not include normalisation, so we apply `(x - 0.5) / 0.5`
  outside the graph. Wrong range is a silent bug, not a load error.
- **Resize rule** differs. NudeNet's production path pads to a square;
  the two classifier cards use direct resize. Marqo's ONNX export README
  warns that direct resize differs from the original timm center-crop
  pipeline (`crop_pct=1.0`) and can give different predictions on non-square
  images. Our measured Marqo numbers therefore use the export's documented
  direct-resize path, not the original Marqo Python pipeline.

---

## 3. Output contracts and class meaning

| Field | NudeNet 320n | OwenElliott XS | Marqo 384 |
| --- | --- | --- | --- |
| Output name | `output0` | `probabilities` | `logits` |
| Declared shape | symbolic `[batch, 22, anchors]` | `[batch_size, 3]` | `[1, 2]` |
| Shape from real probe | `[1, 22, 2100]` at 320×320 | `[1, 3]` | `[1, 2]` |
| Meaning of rows | 4 box values (cx, cy, w, h) + 18 class confidence scores per anchor | 3 class probabilities | 2 class logits |
| Post-processing | `engine.js`: keep score ≥ 0.2, NMS (score > 0.25, IoU > 0.45), map anchors to pixels | None needed; output already probabilities (softmax inside graph) | Softmax applied outside the graph by the adapter |
| Sum of output values | Not applicable (box values + scores) | 1.0 (measured 1.0 on both probes and all Edge runs) | Raw logits do not sum to 1 (zero input gave `[0.7946, 2.1231]`); after softmax sums to 1.0 |
| Class meanings | 18 labels in `engine.js` order (e.g. `FEMALE_GENITALIA_EXPOSED`, `BUTTOCKS_EXPOSED`, etc.) | NSFL = gore; NSFW = pornographic/highly suggestive; SFW = everything else | index 0 = nsfw, index 1 = safe |
| Where class order comes from | `engine.js` `LABELS` (matches original NudeNet) | Repository `config.json` `label_names` and README (`["NSFL","NSFW","SFW"]`). ONNX custom metadata is empty. | Source `config.json` `label_names` and export `manifest.json` (`["NSFW","SFW"]` / README lower-case `nsfw`, `safe`). ONNX custom metadata is empty. |

### Do not infer meaning from tensor dimensions

A `[1, 3]` output only tells us there are three numbers. It does **not** prove
which index is NSFL, NSFW or SFW, or whether the values are probabilities or
raw scores. We verified:

- **OwenElliott:** output sums to 1 on zero and seeded inputs, so the graph
  produces probabilities. The class order comes from the repository config and
  model card. ONNX metadata does not repeat the names.
- **Marqo:** output values sum to about 1.29 on a random input and about 2.92
  on a zero input, so the output is **logits**, not probabilities. The adapter
  applies softmax. Class order comes from config and export manifest.
- **NudeNet:** a zero input produced shape `[1, 22, 2100]`; `4 + 18 = 22` and
  `40² + 20² + 10² = 2100` match the YOLO detector layout. Boxes and scores are
  separated by `engine.js`, and the class order is the frozen detector's 18
  labels.

**Limitation:** for the candidates, class-name mapping relies on the
publisher's config and card, not on independent tests with known positives.
Before any product use, the mapping must be confirmed with a governed test
set and product review. No explicit material was used or requested here.

---

## 4. Edge browser compatibility (actual tests)

Test conditions: Microsoft Edge 159.0.4402.55 on Windows (win32, Intel64
Family 6 Model 154 Stepping 3), headless, one thread in ONNX Runtime Web 1.31.1
WASM, no WebGPU, all DNS mapped to `127.0.0.1`, background networking
disabled. Research probe extension only.

| Item | NudeNet 320n | OwenElliott XS | Marqo 384 |
| --- | --- | --- | --- |
| Load in Edge ONNX Runtime Web WASM | Existing production path (already verified in earlier M1–M4) | **PASS** (3/3 benchmark runs) | **PASS** (3/3 benchmark runs) |
| Unsupported operator / load errors | None in existing baseline | None encountered | None encountered |
| Input/output observed in Edge | Production path `[1,22,2100]` | `[1,3]`, probabilities sum 1.0 | `[1,2]`, softmax sum 1.0 |
| Opset | 17 | 18 (ORT Web 1.31.1 loaded it) | 17 |
| WebGPU | NOT TESTED / not needed | NOT TESTED / not needed | NOT TESTED / not needed |
| Chrome | NOT TESTED | NOT TESTED | NOT TESTED |
| Other Edge versions | NOT TESTED | NOT TESTED | NOT TESTED |
| Model load time median | Included in archived cold start | 378.1 ms | 406.7 ms |
| Cold start median | 2156.3 ms (archived M4 baseline) | 543.3 ms | 922.7 ms |
| Warm median | 279.1 ms (archived M4 baseline) | 80.25 ms | 452.85 ms |

We did not enumerate the full operator list inside each graph; compatibility
is shown by real load and inference in Edge WASM, not only by opset numbers.
No WebGPU claim is made. No paid API or cloud inference is used.

---

## 5. Architecture difference in our product

| Question | Finding |
| --- | --- |
| How does classifier output differ from NudeNet? | NudeNet gives many detections with body-part labels, confidence scores and boxes. Classifiers give one whole-image label distribution and no boxes. |
| Can `engine.js` support it as-is? | No. `engine.js` decodes detector rows, filters by score 0.2 and runs NMS. A classifier needs a new adapter and output normalisation. |
| Does `policy.js` need a different score interpretation? | Yes. Current policy maps NudeNet explicit/suggestive labels to scores and uses low/medium/high detector thresholds. Classifier probabilities need a new, separately approved mapping. |
| Do `background.js` memory records change? | Yes. Current records hold `explicit_score`, `suggestive_score`, `verdict`, `ts`. A migration needs model/policy versioning so old records are rejected and rescanned, never misread as safe. |
| Must blur change from region-level to whole-image? | **No region-level blur exists today.** `content.js` applies CSS blur/hide to the whole `<img>` or `<video>` element, and `background.js` deletes `labels` before replying. Classifier output fits the existing whole-element response. |
| Do sensitivity settings stay conceptually consistent? | Names can stay low/medium/high, but threshold values must be recalibrated for a classifier probability. NudeNet thresholds must not be copied. Whether a separate “suggestive” band remains is a product decision. |
| What new regression tests are needed? | Classifier contract/input/output validation, policy boundary tests, memory version tests, preprocessing parity, Edge smoke/stability, Track A rerun, packaging/notices. See `V015_MODEL_MIGRATION_PROPOSAL.md`. |

No production code was changed. The proposal is in
`V015_MODEL_MIGRATION_PROPOSAL.md`.

---

## 6. What this comparison proves and does not prove

**Verified (in this environment):**

- exact candidate files, hashes, sizes and opsets;
- input/output names, shapes and real output behaviour in ONNX Runtime CPU and
  Edge WASM;
- tensor preprocessing copies are deterministic in Python and validated;
- both candidates load and run in Edge 159 WASM and return valid
  probabilities after the documented adapter;
- whole-element blur in production matches a classifier response better than
  the old “detector boxes” assumption suggested.

**Partially verified / not verified:**

- class-name mapping relies on publisher config/cards, not a governed labelled
  test set;
- Marqo ONNX conversion chain is third-party and was not reproduced by us;
- preprocessing filters in Edge canvas are not identical to the original
  training libraries (bilinear/bicubic approximations);
- vendor accuracy is not verified; precision, recall, TP, FN and FNR are
  **NOT MEASURED**;
- real social-feed blur and real video playback remain **NOT TESTED**;
- Chrome and other Edge versions remain **NOT TESTED**.
