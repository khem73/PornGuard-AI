# PornGuard AI V025 — Provider Integration Learning Guide

Date: 18 December 2026

This guide explains the model-independent architecture with real project
examples. It explains unfamiliar words as it goes.

## 1. How NudeNet differs from Owen XS

**NudeNet** is an **object detector**. You give it a picture; it gives back
a list of boxes with a class name and a score, for example
`{class:"FEMALE_BREAST_EXPOSED", score:0.9, box:[x,y,w,h]}`. A box is a
rectangle around a body part. The picture is 320 x 320 input, 18 class
names, and the output tensor has many rows. `engine.js` removes overlapping
boxes (NMS), keeps one best class per row, and then `scoreVerdict` turns
the 18 NudeNet class names into an `explicit` score and a `suggestive`
score using fixed rules (for example covered breast `* 0.85`).

**Owen XS** is a **whole-image classifier**. You give it a picture; it
gives back three probabilities that add up to 1:
`[NSFL, NSFW, SFW]`. There are no boxes and no NudeNet class names. Its
scores cannot use the NudeNet scoring rules; 0.8 for NSFW and 0.8 for
`FEMALE_BREAST_COVERED` mean different things.

**NotSoSafety Nano** is a **multilabel classifier**. It gives four
separate probabilities that do not need to add up to 1:
`sexual/explicit`, `violence/gore`, `sexual/suggestive`, `medium/photo`.
Two labels can both be high at the same time.

Because the outputs are different shapes and meanings, each model needs
its own **adapter**.

## 2. Why adapters are necessary

An adapter is a small translation layer for one model. It does model-only
work:

- load the model and preprocess the image;
- run inference;
- validate the raw output;
- translate model-specific labels/rules into the shared evidence shape;
- free memory on dispose.

For NudeNet the adapter lives in `engine.js` (`evidenceFromLabels`) and
`model_nudenet.js`. It knows NudeNet class names and boxes. Shared
`policy.js` does not.

Without adapters, every model's class names and maths would leak into the
content script, background worker and policy. That is what V024/V025
removed.

## 3. What normalized evidence means

Normalized evidence is one common object shape that every adapter must
produce. "Normalized" means the rest of the program sees the same fields
whatever model was used:

```
{
  schema: "pornguard-evidence/1",
  provider: "nudenet-320n",
  model: "nudenet-320n",
  modelVersion: "v0.14.1",
  status: "ok",
  type: "detection",
  category: "explicit",
  explicitScore: 0.9,
  suggestiveScore: 0.1,
  score: 0.9,
  classes: [{label:"FEMALE_BREAST_EXPOSED", score:0.9}],
  regions: [{label:"FEMALE_BREAST_EXPOSED", score:0.9, box:[...]}],
  inputDims: [640, 480],
  provenance: {adapter:"extension/engine.js"},
  error: null
}
```

Key ideas:

- `type` says what kind of model output it is: `detection` (boxes),
  `classification` (one label), `multilabel` (several labels).
- `explicitScore` and `suggestiveScore` are the only score inputs shared
  policy uses. Each adapter decides how its own model maps to them.
- `status` can be `ok`, `unknown`, `unsupported` or `error`. Only `ok`
  carries a verdict. The other three never become SAFE.
- `classes` and `regions` preserve the model's own class names and boxes
  for diagnostics. Shared policy does not read NudeNet labels from them.

## 4. How the evidence schema works

`extension/evidence.js` has no imports, so it runs in the extension and in
Bun tests. `makeEvidence(partial)` builds an object with defaults.
`validateEvidence(e, options)` checks it and returns `null` (valid) or a
short error code.

It rejects:

- wrong schema string (`unsupported-schema`);
- bad provider id format or a provider not in the caller's allowed list;
- `NaN`, `Infinity`, negative or above-one scores;
- a region box with wrong length, negative values, or outside input dims;
- bad input dimensions;
- unknown category/status/type;
- a category on non-`ok` evidence;
- error evidence without an error message;
- too many regions/classes or an oversized/circular object.

## 5. How shared policy makes decisions

`extension/policy.js` holds the thresholds (low/medium/high) and
`verdictFromScores`. It now also has `verdictFromEvidence(evidence,
sensitivity)`:

1. validate the evidence;
2. if status is `unknown`, `unsupported` or `error`, return an error;
3. call `verdictFromScores(evidence.explicitScore,
   evidence.suggestiveScore, sensitivity)`;
4. require the computed verdict to equal `evidence.category` (otherwise
   `inconsistent-evidence`);
5. return `{verdict, score, explicit_score, suggestive_score, provider,
   model, ...}`.

`policy.js` contains no class names and no model code. A new detector or
classifier only needs to produce valid evidence.

## 6. How the shared queue works

`extension/queue.js` exports `createQueue(maxQueue = 8)`. It keeps a
counter and a promise chain:

- `enqueue(task)` returns `{error:"busy"}` immediately when the counter
  reaches the limit;
- otherwise it adds the task to the end of the chain, so tasks run one at
  a time (serial);
- a counter tracks how many tasks are waiting/running;
- when a task finishes (success or failure) the counter goes down.

Both `offscreen.js` and the test tools use this same module. Serial
execution keeps one WASM model from running two inferences at once.

## 7. How content, background and offscreen communicate

- **content.js** runs on the web page. It finds images/videos and sends
  `{type:"classify", url}` or `{type:"classifyData", dataUrl: frame}` to
  the extension. It checks the answer with `validVerdict` (only
  `explicit`, `suggestive`, `safe` are real verdicts; an error is retried
  a limited number of times and never treated as clean).
- **background.js** is the service worker. It checks settings, fetches the
  image bytes (or decodes the video frame data URL), creates the offscreen
  page if needed, sends `{target:"offscreen", type:"classifyBytes",
  bytes64, mime, sensitivity}`, validates the returned evidence with
  `validateProviderResult`, stores flagged URLs in versioned memory, and
  returns the verdict to content.
- **offscreen.js** is a hidden page that can run WebAssembly well. It
  loads the provider named by `ai_config.js`, puts requests in the shared
  queue, validates the result with `checkProviderResult`, and replies.

Messages use `sendResponse`, and returning `true` from the listener keeps
the response channel open for an async answer.

## 8. How the mock provider tests the same architecture

`tools/v025_provider_conformance.mjs` has a mock adapter that produces
evidence through the real `makeEvidence` and shared policy. The
conformance suite runs initialization, inference, lifecycle and policy
checks against the real `evidence.js`, `policy.js` and `queue.js`.

`tools/v025_pipeline_harness.mjs` goes further: it copies the real
extension files to a temp folder, replaces only `model_nudenet.js` with a
test provider, and runs the real `background.js` and `offscreen.js`
messaging path. That proves queue, disposal, restart, evidence validation
and policy work together. The test provider exists only in the temp
folder; it is never in a real build.

## 9. How errors and unknown results are handled

- A model throw / fetch failure / busy queue / missing evidence becomes an
  error object, not a verdict.
- `status:"unknown"` (for example an unapproved model mapping) is
  `unknown-evidence`.
- `status:"unsupported"` (unknown class) is `unsupported-evidence`.
- A forged or mismatched verdict is rejected (`invalid-verdict` or
  `inconsistent-evidence`).
- In content.js a failed check is retried at most twice, then stops; the
  picture is never marked clean and never counted as scanned.
- Old cache records from another model/schema are deleted and the image is
  rescanned, not reinterpreted.

## 10. What a future real model must implement

1. Its own adapter file with preprocessing and inference.
2. A mapping from its raw output to normalized evidence, with its own
   class identities and its own explicit/suggestive mapping (thresholds
   stay in `policy.js`, sensitivity unchanged unless separately approved).
3. `provider`, `model`, `modelVersion`, `type`, `classes`/`regions`,
   `inputDims`, `provenance` in the evidence.
4. Error/unknown/unsupported states for invalid output. Never safe on
   failure.
5. A provider object with `load`, `classify`, `dispose`, `isReady`,
   `isLoading`, and production selection in `ai_config.js` / offscreen
   import only after legal clearance.
6. Passing `runProviderConformance()` and the golden parity tests for the
   existing NudeNet path must still pass.
