# AI Compliant Integration Experiment

Date: 20 December 2026

Status: **EXPERIMENTAL / NOT MERGED / NOT RELEASED**

This work is on branch `feature/ai-compliant-integration-exploration`.
It is separate from the published V0.15.0 model-free beta and from the private
NudeNet owner preview. It is not approved for production or public release.

## Candidate

- Candidate: OwenElliott/image-safety-classifier-xs
- Type: whole-image classifier
- Licence declared by publisher: MIT for fine-tuned weights, Apache-2.0 for
  the SwiftFormer base model
- Rights status: **BLOCKED / UNRESOLVED**
- Main blocker: proprietary web-scraped training data with no documented
  rights for all images

No weights were downloaded, bundled, or redistributed in this experiment.

## What was implemented

- `extension/engine_owen_xs.js`
  - Pure score and evidence adapter for a three-class classifier.
  - RGB tensor helper for 224 x 224 input.
  - Softmax helper.
  - Normalized evidence output with `type: "classification"`.

- `extension/model_owen_xs.js`
  - Experimental ONNX Runtime provider using the same provider contract.
  - Image preprocessing and inference path.
  - Evidence validation before returning a result.

- `extension/ai_config_owen_xs.js`
  - Experimental configuration for the candidate.

- `extension/provider_factory_experimental.js`
  - Keeps the production NudeNet provider.
  - Adds the experimental Owen provider without changing the production factory.

- `tools/owen_xs_adapter_test.mjs`
  - 20 checks passed.

## What was not changed

- Production `provider_factory.js` is unchanged.
- Default `ai_config.js` still uses NudeNet in the private branch.
- The public model-free beta remains unchanged.
- No model weights were added.
- No thresholds were calibrated on real data.
- No merge was made.

## Legal gate before any use

1. Get written clarification for the training-data rights.
2. Confirm the exact weight file licence and SHA-256.
3. Confirm required MIT and Apache-2.0 notices.
4. Complete a privacy and store-policy review.
5. Complete a governed evaluation with precision, recall and false positives.

Until these steps pass, this candidate remains research only.

## Technical risks

- The classifier label order is not yet verified against real model metadata.
- Preprocessing may need changes after metadata inspection.
- A classifier is not a drop-in replacement for NudeNet's body-part detector.
- Whole-image blur is simpler, but suggestive-content handling changes.
- Performance in Edge WASM has not been measured for this exact adapter.

## Next steps

1. Inspect the real model metadata without integrating it.
2. Add a model-file verification script for SHA-256 and licence text.
3. Add a governed evaluation harness for harmless synthetic fixtures only.
4. Keep the model out of Git and out of every build until clearance.
5. Re-run all provider, policy, evidence and browser tests after any change.