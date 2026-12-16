# v0.15 Model Learning Guide (Beginner Edition)

Date: 16 December 2026
Status: **LEARNING GUIDE — research only. No production behaviour changed.**

This guide explains the words and ideas used in the alternative model
investigation. It is written for a beginner coder. Everything here was checked
on this computer with Microsoft Edge 159.0.4402.55.

---

## 1. What is an ONNX model?

Think of an ONNX model as a **recipe file** for a maths function. The file
holds:

- a set of operations (multiply, add, normalise, softmax, etc.),
- numbers called **weights** learned during training,
- the input and output names and shapes.

ONNX is an open format. A model trained in PyTorch can be exported to ONNX and
then run by ONNX Runtime in Python, or by **ONNX Runtime Web** inside a browser.

Important: the `.onnx` file is data, not a program you compile. The runtime
reads it and runs the operations.

Our frozen NudeNet file is 12,150,158 bytes. The two candidates are:

| Model | File size | What it is |
| --- | ---: | --- |
| NudeNet 320n | 12,150,158 bytes | object detector |
| OwenElliott XS | 13,137,569 bytes | image classifier |
| Marqo 384 ONNX | 22,450,633 bytes | image classifier |

The hash printed by `sha256sum` proves the file is exactly the one we tested.

---

## 2. What is a tensor?

A **tensor** is an array of numbers with a shape. A picture is a 3-D tensor:

- height (rows),
- width (columns),
- 3 colour channels.

When we give a picture to a model, we add a batch dimension, so the shape is
`[batch, channels, height, width]`, written NCHW.

Example for OwenElliott XS:

```text
one picture  ->  [1, 3, 224, 224] float32
                 batch 1, red/green/blue, 224 rows, 224 columns
```

Every model expects its own shape:

| Model | Input shape | Channel order | Value range |
| --- | --- | --- | --- |
| NudeNet 320n | `[1, 3, 320, 320]` | B, G, R | 0..1 (pixel / 255) |
| OwenElliott XS | `[1, 3, 224, 224]` | R, G, B | 0..255 |
| Marqo 384 | `[1, 3, 384, 384]` | R, G, B | -1..1 |

If the shape, order or range is wrong, the answer is wrong — or the model
fails. That is why the harness checks them and refuses bad values.

---

## 3. What is preprocessing?

Preprocessing turns a file (JPEG, PNG, WebP) into the exact tensor the model
expects. The steps are:

```text
download/read bytes
   -> decode image (createImageBitmap)
   -> resize to the model size (canvas drawImage)
   -> read pixels (getImageData)
   -> reorder channels (RGB or BGR)
   -> scale values (for example /255 or (x-0.5)/0.5)
   -> NCHW float32 tensor
```

In PornGuard AI the browser canvas is the reference, because that is what the
production extension uses. A Python copy of the same steps exists only for
tests. The earlier M3 test showed that a Python/OpenCV copy can differ from the
Edge canvas on fine noise, so measured Edge results must come from Edge.

Small code example (research copy, not production):

```python
import numpy as np
from PIL import Image

image = Image.open("picture.jpg").convert("RGB")
image = image.resize((224, 224), Image.Resampling.BILINEAR)
pixels = np.asarray(image, dtype=np.float32)              # 0..255
tensor = pixels.transpose(2, 0, 1)[None, ...]             # [1,3,224,224]
```

The browser probe does the same work with `OffscreenCanvas` and
`ctx.getImageData`.

---

## 4. What is inference?

**Inference** means running the model on one input to get an output. No
learning happens; the weights stay fixed.

```python
outputs = session.run({"image": tensor})
```

For a classifier the output is a short list of numbers, one per class. For
example OwenElliott could answer:

```text
NSFL = 0.03    NSFW = 0.05    SFW = 0.92
```

Those three numbers sum to 1. They are **probabilities**.

Marqo's ONNX file returns **logits** instead:

```text
nsfw = 0.85    safe = 0.44
```

Logits are raw scores. They can be negative or above 1. To turn them into
probabilities we apply **softmax**:

```python
import numpy as np

def softmax(values):
    values = np.asarray(values, dtype=np.float64)
    shifted = values - values.max()
    exp = np.exp(shifted)
    return exp / exp.sum()

print(softmax([0.85, 0.44]))   # about [0.60, 0.40]
```

`softmax([0, 0])` gives `[0.5, 0.5]`. A big logit difference gives a
probability close to 1. The softmax is inside OwenElliott's ONNX graph and
outside Marqo's graph. Our harness checks each output shape and sum.

A **threshold** decides when a probability means "blur". Example only:
"blur if P(NSFW) >= 0.5". PornGuard AI has no approved classifier threshold
yet. The thresholds in the research report are shown for information only.

---

## 5. Classifier vs object detector

This is the biggest architectural difference.

```text
OBJECT DETECTOR (NudeNet 320n)
+----------------------------+
|   picture                  |
|      [box 1: BREAST 0.81]  |
|      [box 2: FACE   0.94]  |
+----------------------------+
Output: many rows. Each row has box coordinates + class scores.

IMAGE CLASSIFIER (OwenElliott XS, Marqo 384)
+----------------------------+
|   whole picture            |
+----------------------------+
Output: one short list of class probabilities, no boxes.
```

A detector says **where** something is. A classifier says **what the whole
picture is likely to be**. A classifier cannot tell us a body-part box.

In PornGuard AI today:

- `engine.js` decodes detector rows (`[1, 22, 2100]`), keeps boxes above 0.2,
  runs non-maximum suppression, and returns labelled boxes.
- `policy.js` turns labels into an `explicit` score, a `suggestive` score and a
  verdict (`explicit`, `suggestive`, `safe`) using the low/medium/high
  thresholds.
- `background.js` stores only the scores and verdict in media memory, deletes
  `labels`, and returns the verdict to the page.
- `content.js` blurs **the whole `<img>` or `<video>` element** with a CSS
  filter. It does not draw region-level boxes.

So a classifier would NOT force a change from region blur to whole-image blur:
the current product already blurs whole media elements. The change is in the
**scoring and policy** layer, not the blur element itself.

---

## 6. How Microsoft Edge runs the model

PornGuard AI runs the model inside an **offscreen document** — a small hidden
extension page. The background worker cannot keep WebAssembly alive reliably,
so it asks the offscreen page to classify images.

```text
web page
  -> content.js finds <img>/<video>
  -> background.js fetches the image bytes locally
  -> offscreen.js: canvas resize -> tensor -> ONNX Runtime Web (WASM)
  -> engine.js/policy.js decide verdict
  -> background.js remembers verdict
  -> content.js applies CSS blur or hide
```

Key points:

- **ONNX Runtime Web** is the library that reads the ONNX recipe.
- It runs the maths in **WebAssembly (WASM)** inside the browser tab/page.
- Production uses **one thread**. Threads need cross-origin isolation headers
  that most image hosts do not send.
- No image leaves the computer. The research probe runs Edge with every DNS
  name mapped to `127.0.0.1` and background networking disabled.
- **Cold start** = first load: fetch model file + create ONNX session + decode
  + resize + inference.
- **Warm scan** = model already loaded: decode + resize + inference.

Measured example (this machine, Edge 159, research probe):
OwenElliott XS cold about 0.5 seconds and warm about 0.08 seconds; Marqo 384
cold about 0.9 seconds and warm about 0.45 seconds. See the performance report
for the full table and limits.

---

## 7. Why the current engine needs changes for a classifier

Do not force a classifier into the detector schema. Clean separation is
better:

```text
MODEL-SPECIFIC ADAPTER          (one per model)
  decode + resize + normalise + run + softmax if needed
            |
            v
NORMALISED MODEL OUTPUT         (shared shape)
  { label_scores: {...}, risk_scores: {...}, model_id, input_size }
            |
            v
SHARED DECISION POLICY          (no model maths here)
  thresholds per sensitivity -> verdict: explicit / suggestive / safe
            |
            v
BROWSER PROTECTION RESPONSE     (unchanged idea)
  blur / hide whole <img> or <video>; remember verdict; popup status
```

What would change in a future approved migration:

1. **`offscreen.js`** — load the chosen model and call its adapter.
2. **`engine.js`** — replace detector `postprocess()` and NMS with classifier
   output normalisation. Keep it pure for tests.
3. **`policy.js`** — new score mapping. NudeNet has explicit and suggestive
   labels. OwenElliott has NSFL/NSFW/SFW; Marqo has nsfw/safe. We must decide
   whether NSFL (gore) is in scope, and how "suggestive" can be represented, if
   at all.
4. **`background.js`** — memory records currently hold `explicit_score` and
   `suggestive_score`. A classifier record would hold probability scores and a
   model/policy version so old records are not misread after a change.
5. **`content.js` / `content.css`** — likely no structural change, because
   blur is already whole-element. Reveal-for-suggestive still depends on the
   policy verdict.
6. **Tests and evaluation** — parity tests, policy tests, memory tests, and a
   fresh evaluation with the existing harmless synthetic fixtures and a future
   governed dataset. Precision and recall stay **NOT MEASURED** until such a
   dataset exists.

None of this is approved or implemented now. The current production files are
untouched.

---

## 8. How we compare models responsibly

We do:

- pin the exact file revision, byte size and SHA-256;
- record the licence and provenance evidence at that revision;
- run the same computer, same Edge version, same synthetic picture generator;
- repeat benchmarks (3 runs) and report median and maximum;
- measure memory, CPU approximately, stability over 100 scans;
- use only harmless synthetic drawings for false-positive checks;
- keep vendor accuracy claims separate from our measurements;
- report failures and limits plainly.

We do not:

- treat a model card accuracy number as our own result;
- claim precision, recall, TP, FN or FNR from a harmless-only dataset — they
  stay **NOT MEASURED**;
- tune thresholds or delete hard fixtures to make a report look better;
- call permissive weight licences “legal clearance” while training-data
  provenance is unknown;
- download or package a replacement model without approval.

What a test proves: the contract, the edge load, the timing, the stability and
the benign false-positive count on that fixture set. What it does not prove:
real-world recall, real-page behaviour, legal clearance or store approval.

---

## 9. Small glossary

| Word | Simple meaning |
| --- | --- |
| ONNX | Open file format for a trained maths model. |
| Tensor | Multi-dimensional array of numbers. |
| NCHW | Batch, channels, height, width layout. |
| Preprocessing | Turning an image file into the exact tensor the model expects. |
| Inference | Running the model once on one input. |
| Probability | A score between 0 and 1; class probabilities sum to 1. |
| Logit | Raw model score before softmax. |
| Softmax | Formula that turns logits into probabilities. |
| Classifier | Model that gives whole-image class scores, no boxes. |
| Object detector | Model that gives class scores plus bounding boxes. |
| WASM | WebAssembly; fast compiled code that runs inside the browser. |
| Cold start | First model load and first inference. |
| Warm scan | Inference when the model is already loaded. |
| FPR | False-positive rate: harmless items wrongly flagged as a share of all harmless items. |
| Precision / recall | Positive-class quality measures. **NOT MEASURED** here because the test set has no positives. |
| `LICENSING REVIEW REQUIRED` | Not cleared for distribution; a qualified person must review it. |
