# PornGuard AI V024 — Normalized Evidence Schema

Date: 17 December 2026
Status: SCHEMA. Model-neutral.

## 1. Purpose

Adapters convert model-specific output into this normalized evidence before shared policy. Shared policy never sees native labels or raw tensors.

## 2. Schema

```
{
  provider: string,        // provider id
  model: string|null,      // model id
  version: string|null,    // model version
  status: "ok"|"unknown"|"unsupported"|"error",
  category: string|null,   // normalized category (explicit/suggestive/safe/unknown)
  score: number|null,      // 0..1 normalized score or null
  type: string|null,       // "detection" | "classification" | "multilabel"
  regions: [               // optional bounding boxes (detectors)
    { class, score, box: [x,y,w,h] }
  ],
  inputDims: [w,h]|null,
  metadata: object,
  error: string|null
}
```

## 3. Validation rules

- provider required non-empty string.
- status must be in the allowed set.
- If status "ok": category required; score must be finite number in [0,1].
- If status "error": error message required.
- Unknown/unsupported classes become status "unknown"/"unsupported", never "ok"/safe.
- Scores are not forced into a common probability across different models.

## 4. Model types

- Object detection: regions populated; score is max explicit/suggestive.
- Single-label classification: category from top label; score is top probability.
- Multilabel classification: category from thresholded labels; score is max relevant.

## 5. Implementation

extension/evidence.js provides validateEvidence and makeEvidence. Tests: tools/v024_evidence_test.mjs (6 passed).
