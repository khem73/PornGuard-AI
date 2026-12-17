# PornGuard AI v0.17 — Owen XS Provider Adapter Design

Date: 17 December 2026
Status: **RESEARCH ONLY. No production code, threshold, manifest, model, or ZIP changed.**

## 1. Summary

The existing provider interface can support Owen XS without an architectural rewrite. Owen XS is a three-class image classifier (NSFL, NSFW, SFW). The shared policy layer already accepts a normalised result. The required work is a model-specific adapter and a new policy mapping. No production threshold is proposed here.

## 2. Output interpretation

- Output tensor: `[1, 3]` probabilities after Softmax (inside the graph).
- Labels in order: `NSFL`, `NSFW`, `SFW`.
- `NSFL` means extreme content. `NSFW` means adult content. `SFW` means safe.
- The adapter must verify the label order against the pinned model metadata before use.

## 3. Adapter responsibilities

1. Load the ONNX session (WASM, one thread, no WebGPU).
2. Validate input image decode and size.
3. Preprocess: resize to 224x224, RGB, 0..255, NCHW (as in the existing Owen path).
4. Run inference.
5. Validate output:
   - shape `[1, 3]` or `[batch, 3]`,
   - finite values,
   - values in [0, 1],
   - sum approximately 1.0 within tolerance.
6. Map to normalised result: `{ provider, scores: { nsfl, nsfw, sfw }, topLabel, confidence }`.
7. Do not apply any threshold in the adapter. Thresholds belong to policy.
8. Fail closed: invalid output returns an error, never `safe`.

## 4. Score validation and near-tie handling

- Reject outputs where any value is NaN or Infinity.
- Reject outputs where the sum is outside 0.99 to 1.01.
- If the top two scores differ by less than 0.05, mark the result as `uncertain`.
- `uncertain` is passed to policy; it is not converted to safe.
- If all scores are near equal (max < 0.4), mark `uncertain`.

## 5. Shared policy integration

- Existing policy expects a verdict and score. Owen XS gives three probabilities.
- Proposed mapping (design only, no threshold chosen):
  - `risk = nsfl + nsfw` (or a weighted form decided later).
  - `verdict` = block / blur / allow based on policy thresholds.
- The shared policy must not parse model output. The adapter owns that.
- Existing NudeNet boxes are not available from Owen XS. Whole-element blur remains the action.

## 6. UNKNOWN and ERROR states

- `ai-unavailable`: model not loaded or load failed.
- `fetch-failed`, `empty`, `too-large`: image fetch problems.
- `invalid-output`: adapter validation failed.
- `uncertain`: valid output but low confidence or near tie.
- All non-safe states fail closed for protected content.

## 7. Memory-record schema compatibility

- Records need `model_id`, `model_sha256`, `policy_version`, `schema_version`.
- Old NudeNet records must be ignored and rescanned, because the model and policy differ.
- Store only verdict, score, timestamp, model id, policy version. No image bytes.

## 8. Provider lifecycle and disposal

- Load session once per worker.
- Reuse session across requests.
- Provide a dispose function for worker shutdown.
- Clear memory cache on model change.
- Test 20 load/inference/dispose cycles in research.

## 9. Migration from NudeNet

- NudeNet records cannot be reused (different labels and thresholds).
- On model change, ignore old records and rescan.
- Keep the provider interface unchanged; add Owen as a new provider id.

## 10. Conclusion

The existing provider interface supports Owen XS without a rewrite. The main missing pieces are the adapter, score validation, policy mapping, and lifecycle tests. No production threshold is proposed.