# v0.15 Next-Phase Decision Matrix: Three Model Paths

Date: 17 December 2026
Status: **FINAL FOR PROJECT-OWNER REVIEW. NO FINAL MODEL SELECTED. NO
PRODUCTION CHANGE.**
This is engineering research, not legal advice. No additional model was
downloaded. No external request was sent. No licence was purchased. No
production file, threshold, manifest or ZIP changed.

Owen XS remains **LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC
REDISTRIBUTION**. NudeNet 320n remains **UNRESOLVED / BLOCKED / PROFESSIONAL
REVIEW**. Frozen v0.14.1 and all historical ZIPs stay unchanged.

---

## 1. What problem is being investigated

PornGuard AI needs a final model-selection decision. No current option is
cleared for a new public advertising-supported package. Three paths are
accepted for further evaluation:

- **Path A:** retain NudeNet 320n if its rights can be resolved.
- **Path B:** adopt Owen XS if its rights and technical suitability are
  established.
- **Path C:** investigate another permissively licensed alternative if
  necessary.

Path C is a path, not a chosen candidate. No model is selected in this
document.

## 2. How to read the matrix

- The legal criteria are pass/fail gates. Technical strength cannot override a
  failed legal gate.
- Measured numbers come from the same-script Edge benchmark or the accepted
  memory profile, unless marked otherwise.
- **NOT MEASURED** means no value exists. It is not zero and not a pass.
- **UNRESOLVED**, **BLOCKED** and **NOT CLEARED** mean the evidence needed for
  a responsible decision is incomplete.

## 3. Decision matrix

| Criterion | A. Retain NudeNet 320n (detector) | B. Adopt Owen XS (classifier) | C. Another permissive alternative |
| --- | --- | --- | --- |
| **Redistribution rights** | **BLOCKED / UNRESOLVED.** Repository, wheel licence files and ONNX metadata give AGPL-3.0. PyPI metadata says MIT. Ultralytics YOLOv8n derivative and ad-supported distribution terms are unresolved. | **NOT CLEARED.** MIT weights (`Copyright (c) 2026 Owen Elliott`) and Apache-2.0 SwiftFormer/timm base are verified. ONNX export coverage is PARTIALLY VERIFIED. Complete notices are not assembled. Status: `LICENSING REVIEW REQUIRED`. | **NOT REVIEWED.** No candidate chosen. Each candidate needs a check of the exact weight file licence, base licence and export or conversion licence. Declared permissive labels alone are not clearance. |
| **Training-data provenance** | **UNRESOLVED.** Training data is not public. No source list or consent record. Issue #200 is unanswered. Needs written rights-holder answer and qualified legal review. | **UNRESOLVED.** About 320,000 web-scraped images, proprietary and not released. No image-source list, consent record or dataset licence. Questions RH-3 to RH-6 and legal review LR-2 to LR-4 are pending. | **NOT REVIEWED.** Many public candidates use proprietary or scraped data. Provenance must be checked candidate by candidate before any download. |
| **Edge performance** | **Measured baseline (same script).** Cold load 378.2 ms; first inference 181.7 ms; warm median 120.6 ms; p95 144.8 ms; max 160.2 ms; 0 errors. Already in the production path. | **Measured research (same script).** Cold load 395.5 ms; first inference 136.1 ms; warm median 93.7 ms; p95 108.0 ms; max 108.9 ms; 0 errors. Load is about 4.6% slower; warm median is about 22% faster. Probe only, not a production speed claim. | **NOT MEASURED** for any new candidate. Earlier Marqo 384 failed the warm performance reference and had high harmless-fixture false positives. It stays rejected as a near-term choice. |
| **Memory requirements** | **Measured baseline (same script).** Peak process-tree 1063.1 MB. Incremental model working set 103.3 MB; private bytes 106.4 MB. Whole-browser total includes browser overhead. | **Measured research.** Peak process-tree 985.2 MB. Incremental model working set 108.4 MB (1.049× baseline); private bytes 108.1 MB. Profile: model-load delta +110.3 MB working set and +110.7 MB private; JS heap about 2.6–2.8 MB over 200 scans. The earlier 947.8 MB was whole Edge peak, not model size. Short run only. | **NOT MEASURED.** Some candidates have larger files (for example 22–345 MB) and may need conversion. No memory claim without a test. |
| **Model output structure** | **Object detector.** Raw `[1, 22, 2100]` becomes boxes and 18 labels through NMS. Policy uses `explicit_score` and `suggestive_score`. Frozen input is 320×320, top-left pad, BGR convention. | **Whole-image classifier.** One output `probabilities`, shape `[1, 3]`, Softmax, order NSFL/NSFW/SFW. No boxes. Adapter validates and returns risk scores. Evidence mapping is `EVIDENCE_ONLY` with verdict `UNKNOWN`. Input is 224×224, RGB, 0..255, NCHW. | **Candidate-dependent.** Most listed alternatives are classifiers with 2–4 classes. Some need conversion or a new input contract. None is tested here. Any choice needs its own validated adapter. |
| **Browser compatibility** | **Verified in production path (Edge).** ONNX Runtime Web 1.31.1 WASM, one thread, existing frozen package. Chrome and WebGPU are NOT TESTED here. | **Verified in research (Edge 159).** ONNX opset 18 runs with the same vendored ONNX Runtime Web 1.31.1. 168 harmless fixtures stable over 3 runs; 100 repeated scans with 0 errors. No new runtime dependency. Preprocessing path must be pinned and tested. Chrome, WebGPU and video are NOT TESTED. | **NOT TESTED.** ONNX availability varies. Some candidates have no ONNX file and need conversion. Opset compatibility and memory fit need testing. No browser claim. |
| **Expected implementation effort** | **Lowest technical effort if rights clear.** Already integrated. No adapter, policy or threshold migration. Work is legal review, future package notices and regression/release checks. The v0.14.1 ZIP lacks licence/notice files inside the package (finding only). Frozen package unchanged. | **High.** Needs product decisions (NSFL/gore, suggestive band, wording), governed evaluation and new calibrated thresholds (NudeNet numbers cannot be copied), production adapter/policy changes, versioned memory schema, notice package and Edge tests. Research prototypes exist; production code does not. Model file +0.99 MB. | **High / unknown.** Needs metadata and legal screening first, then (with approval) download, contract test, adapter, policy and calibration, memory schema and tests. Screening may reject candidates, so effort can grow. |
| **Long-term maintenance** | **Existing baseline; legal risk stays.** Maintenance is unchanged if rights clear. Future updates face the same AGPL/Ultralytics question. No new public package while blocked. | **Moderate, with a clearer notice chain if cleared.** MIT weights and Apache-2.0 base simplify notices. Risks: web-scraped data, under-represented NSFL, preprocessing ambiguity, new policy/calibration and memory versions. Model family has xs/s/m/l. Keep policy and record versions. | **Unknown.** Depends on the chosen model. Smaller models may have less documentation and support. Each candidate repeats licence and provenance review and may add conversion tooling. No maintenance claim now. |

## 4. Recommendations

1. **Do not select a model now.** Keep v0.14.1 frozen and do not ship a new
   public package until an option passes the legal gate.
2. **Send nothing yet.** Get parent/guardian approval and qualified legal
   reviewer input on `V015_LICENSING_REQUEST_REVIEW_PACKET.md` first.
3. **Run licensing evidence in parallel for NudeNet and Owen XS after
   approval.** NudeNet has the lowest technical effort if its rights clear.
   Owen XS is the strongest measured technical candidate, but its training-data
   rights and product/calibration gates are open.
4. **Keep another permissive alternative as a fallback, not a preference.**
   If both current paths stay blocked, screen alternatives metadata first. Get
   legal review before any download. If no option clears, keep frozen v0.14.1
   and make no new public package.
5. **Keep product and legal gates separate.** Do not copy NudeNet thresholds.
   Do not claim accuracy or gore coverage before governed evaluation.
   Precision, recall, TP, FN and FNR are NOT MEASURED. Real feeds, video,
   Chrome, WebGPU and long sessions are NOT TESTED.

## 5. Outstanding licensing questions

All requests are **NOT SENT**. No response has been received. Silence is not
permission.

- **Owen XS rights holder (RH-1 to RH-9):** exact list is in
  `V015_OWEN_LICENSE_RESOLUTION.md` section 11 and in
  `V015_LICENSING_REQUEST_REVIEW_PACKET.md` section 6.3. Topics: ONNX licence
  coverage, authority to license, training-data sources and permissions,
  minors and private data, third-party labels, notices, hidden restrictions
  and takedown.
- **Owen XS legal review (LR-1 to LR-8):** distribution in a free
  ad-supported AGPL extension, training-data liability, evidence needed to
  close provenance, privacy/minors/copyright duties, advertising, ONNX grant,
  notice package and due-diligence record.
- **NudeNet / Ultralytics (Requests A and B):** exact weight licence
  (AGPL-3.0 vs PyPI MIT), licensor and relationship, ad-supported AGPL
  conditions, corresponding source for the weights, training-data provenance,
  notices, paid licence question (no purchase) and store/ad rules.
- **Path C:** not started. No candidate is chosen. Exact artefact licence and
  provenance questions wait until a candidate is shortlisted with approval.

## 6. Technical risks

- **Training-data risk:** both current models use data with unpublished
  provenance. Web-scraped images may include real people, minors, private data
  or copyrighted works. Qualified legal review is required.
- **Notice gap risk:** the frozen v0.14.1 ZIP has no `LICENSE` or `NOTICE.md`
  inside its 30 files. Do not modify the frozen ZIP. Add complete notices only
  in a future approved package. Owen notices are not assembled.
- **Model-type risk:** changing from a detector to a classifier changes score
  meaning, policy and memory records. A soft suggestive band is unsupported by
  Owen. NSFL remains separate. No classifier threshold is approved.
- **Accuracy risk:** precision, recall, TP, FN and FNR are NOT MEASURED.
  Harmless synthetic fixtures show stability and false positives only. Vendor
  accuracy numbers are NOT VERIFIED.
- **Preprocessing risk:** Owen training config keeps bicubic and centre-crop
  0.95 settings, while the pinned ONNX usage uses direct 224×224 resize with
  bilinear intent. A future integration must pin and test one exact path.
- **Performance risk:** measurements use a research probe page, one machine,
  one Edge version, one-thread WASM and no WebGPU. Production offscreen
  messaging, real feeds, video, Chrome, WebGPU and long sessions are NOT
  TESTED. No product performance acceptance rule is approved.
- **Maintenance risk:** classification policy, calibration and memory records
  need versioning. Old NudeNet records must be ignored and rescanned, never
  reused as Owen probabilities. Alternative models may add conversion chains
  and less mature tooling.
- **Scope and wording risk:** NSFL is under-represented in Owen training. If
  gore is ignored, a gore-only image could pass. Do not claim gore filtering,
  "all NSFW" coverage or better accuracy before proof.

## 7. What remains uncertain

- Whether NudeNet rights, the Ultralytics relationship and ad-supported terms
  can be resolved.
- Whether Owen XS training-data rights can be resolved and with what evidence.
- Whether a qualified legal reviewer clears or blocks either path.
- Whether another permissive candidate has acceptable rights, provenance,
  performance and size. None is tested.
- Product decisions on NSFL/gore, the suggestive band and user wording.
- Real-world accuracy and calibration for every path. All are NOT MEASURED.
- Whether any new public package can be distributed if all paths stay blocked.

## 8. What changed in this phase

- Added this three-path decision matrix.
- Added `V015_LICENSING_REQUEST_REVIEW_PACKET.md` with parent/guardian and
  legal-reviewer forms and the three draft requests.
- Added practical decision-matrix examples to
  `V015_OWEN_LEARNING_GUIDE.md`.
- Added document checks in `tools/model_research/owen_tests.py` and listed the
  new records in `tools/model_research/README.md`.
- No production file, model, threshold, manifest or ZIP changed. No download,
  external request, purchase or agreement.

## 9. Checks

Run from `guardian/`:

```bash
python tools/model_research/owen_tests.py
python tools/model_research/tests.py
bun tools/model_research/owen_scoring_test.mjs
python build.py check
```
