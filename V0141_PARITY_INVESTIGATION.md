# v0.14.1 Parity Investigation: `suggestive-tall.jpg` at Low Sensitivity

Date: 15 December 2026
Browser: Microsoft Edge 159.0.4402.55 on Windows 11.
Evidence: `tools/parity_investigate.py`, `tools/parity_investigate_report.json`.
Model: `extension/models/nudenet-320n.onnx`, SHA-256
`c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.

---

## 1. Short answer

**The discrepancy comes from image preprocessing.** The OpenCV desktop path and
the browser path resize the input in a different way. That changes the model's
label scores by a few thousandths. The score of this fixture then lands on the
`low` suggestive threshold: 0.7526 against 0.7490, with threshold 0.75.

It is **not** caused by:
- policy logic;
- NMS or postprocess logic;
- ONNX inference backend differences at the reported precision;
- score rounding or threshold values.

No model weight and no sensitivity threshold was changed.

### Correction to the numbers in the request

The request listed "JavaScript 0.7526 — suggestive; Python 0.7454 — safe".
The measured paths are slightly different:

| Path | Score | Verdict at low |
| --- | --- | --- |
| Python desktop path, OpenCV preprocess | 0.7526 | suggestive |
| JavaScript engine on the **same Python output tensor** | 0.7526 | suggestive |
| Python emulation of browser preprocess used by `parity_test.py` | 0.7454 | safe |
| **Real production browser path in Edge** | **0.7490** | **safe** |

The JavaScript scoring matches Python exactly when both get the same labels or
model output. The 0.7454 value is the Python test's cv2 emulation of browser
preprocessing, not JavaScript. The real Edge browser gives 0.7490.

## 2. Stage-by-stage results

| Stage | What was compared | Result | Status |
| --- | --- | --- | --- |
| Policy logic | Python `detector._score` against JS `policy.js scoreVerdict` on identical labels, for 10 images x 3 sensitivities | All verdicts and scores match. Score difference 0.0 | NOT THE CAUSE |
| Postprocess math | JS `engine.js` on the same raw Python model output against Python `_postprocess` + score, for 10 images x 3 sensitivities | All verdicts match. Max score difference 0.0 | NOT THE CAUSE |
| Preprocessing | Edge canvas tensor against OpenCV `_read_image` tensor | Max raw value difference 0.188235 (about 48/255). Mean difference 0.001512. 6.27% of entries differ by more than 1/255 | CAUSE |
| Preprocessing emulation | Edge canvas tensor against `parity_test.py` cv2 browser-preprocess tensor | Max difference 0.043137. Mean 0.00063. 0.58% of entries differ by more than 1/255 | CAUSE (secondary) |
| Inference backend | Python ONNX Runtime on the exact Edge canvas tensor against Edge ORT WASM output | Labels and rounded scores identical. Max class score difference 0.0 | NOT THE CAUSE |
| Numerical precision / rounding | Raw Python 0.7526 against Python rounded labels 0.7526; JS 0.7526 | Same | NOT THE CAUSE |

### Why preprocessing moves this image

OpenCV `nudenet._read_image` pads the picture to a square first, then
`cv2.dnn.blobFromImage` resizes the padded square to 320 x 320.

`extension/offscreen.js` resizes the picture to a long side of 320 first, then
draws it into the top-left of a black 320 x 320 canvas. The canvas uses plain
bilinear smoothing (`imageSmoothingQuality = "low"`), but it is still a different
resampler and a different operation order from OpenCV.

For `suggestive-tall.jpg`, the model label scores change like this:

| Label | Python OpenCV path | Edge production path | Difference |
| --- | --- | --- | --- |
| `FEMALE_BREAST_COVERED` | 0.7534 | 0.7514 | -0.0020 |
| `FEMALE_GENITALIA_COVERED` | 0.6272 | 0.6242 | -0.0030 |
| `BELLY_EXPOSED` | 0.4172 | 0.4272 | +0.0100 |

The suggestive score is `1.2 * min(breast_covered, genitalia_covered)`:

- OpenCV: `1.2 * 0.6272 = 0.7526` -> suggestive at low (threshold 0.75).
- Edge: `1.2 * 0.6242 = 0.7490` -> safe at low (0.0010 below the threshold).

The same score is `suggestive` at medium (threshold 0.60) and high (threshold 0.45)
in both paths.

## 3. Which implementation is the production browser behaviour?

**The real Edge path is the production browser behaviour:** `createImageBitmap` ->
OffscreenCanvas preprocessing in `extension/offscreen.js` -> ONNX Runtime Web
WASM -> `extension/engine.js` -> `extension/policy.js`.

In that path, `suggestive-tall.jpg` at low sensitivity is:
- suggestive score 0.7490;
- verdict `safe`;
- margin 0.0010 below the 0.75 threshold.

`parity_test.py`'s `browser_preprocess()` is a Python emulation. It gives 0.7454
safe, which is 0.0036 lower than the real Edge result because it uses cv2 resize
instead of the canvas resampler. It is useful as a conservative check, but it is
not the shipped browser result.

The Python desktop detector is a separate optional program. It uses OpenCV and
gives 0.7526 suggestive for this fixture.

## 4. Does the discrepancy affect other inputs?

The investigation tested all 10 parity fixtures at low, medium and high
sensitivity: **30 cases**.

| Measurement | Result |
| --- | --- |
| Verdict flips, Edge production against Python desktop | **1 of 30**: `suggestive-tall.jpg` at low only |
| Verdict flips, Python browser-emulation against Python desktop | **1 of 30**: same case |
| Largest score movement, Edge against Python | 0.0181 on `suggestive-small.jpg` at high; both give `suggestive` |
| Next closest case | `suggestive-wide.jpg` at low: Python 0.7546, Edge 0.7693; both give `suggestive`; margin 0.0193 |
| Other cases | Same verdict; most score differences are smaller |

So the issue is not specific to one image shape or one implementation bug. It is
a **threshold-boundary effect**: any input whose score is within about 0.02 of a
sensitivity threshold can flip between the OpenCV path and the browser path.
On this test set, only the one known case flips. This is a reason not to claim
that Edge and the Python desktop path give identical verdicts near thresholds.

We did not change preprocessing, weights or thresholds to force agreement. That
would change production behaviour or hide a real boundary case.

## 5. Reproduction

Run from the `guardian` folder:

    python tools/parity_investigate.py --out tools/parity_investigate_report.json

The tool uses the same harmless demo images and crops as `tools/parity_test.py`.
It does not contact an adult site. It opens a temporary copy of the extension in
Edge and reads the real browser result for each fixture.

## 6. Limits

- Only Edge 159.0.4402.55 on Windows 11 was measured. Chrome is NOT TESTED.
- Only the 10 parity fixtures were tested. That is not a labelled quality set.
  AI precision and recall remain NOT MEASURED.
- The parity test warning remains in `tools/parity_test.py` as a known border
  case. The test still passes with this documented warning on purpose.
