# Windows AI integration — pinned local engineering preview

## What is integrated

- ONNX Runtime for .NET, CPU execution provider.
- An exact NotSoSafety Nano v0.10-preview artifact allowlist:
  - file length: 19,870,256 bytes
  - SHA-256: \`286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675\`
  - input: float RGB NCHW, \`[1, 3, 256, 256]\`
  - output: four bounded probability values; the Windows UI displays only the two sexual-content moderation scores and the photo signal.
- 256x256 aspect-preserving letterbox preprocessing with RGB 128 padding and [-1, 1] normalization.
- File-size, SHA-256, ONNX input/output shape, finite-value and score-range validation.
- User-selected model import to local app data. No model download, cloud inference, image upload, model bundle or automatic webpage blocking.
- Manual single-image inference from the Windows Image check page.

## Import contract

The user supplies the previously reviewed v0.10-preview model file. The app copies it only after exact byte-length and SHA-256 validation. A different revision or ONNX export is rejected. The expected file name used internally is \`notsosafety-vision-nano-v0.10-preview.onnx\`.

This contract is tied to the earlier project evidence for the exact artifact and publisher correspondence. It is not a blanket approval for later model versions, alternate precision exports, model conversion, or public redistribution.

## Rights and distribution separation

The model's weight/export licence and the training-data rights are separate questions. The project history records a publisher statement permitting redistribution of the exact preview artifact, but the training-data provenance review remains open. Publicly documented data sources include sources used by the publisher on a fair-use basis. The exact ONNX weights therefore remain excluded from source-control releases and MSIX packages. No Store-ready AI claim is made.

A permissive weight licence or publisher permission for an exact artifact does not by itself prove rights for every training example, annotation, or upstream component. No legal conclusion is made here.

## Not yet implemented or validated

- The exact ONNX file has not yet been supplied to this build pipeline or loaded in a live Windows inference smoke test.
- No owner-supplied image fixture has been used for end-to-end inference validation.
- Video frame analysis, browser-tab scanning, browser extension inference, Windows-wide traffic enforcement, automatic blur/hide, persistent media verdicts and background scanning are not connected to this Windows app.
- No model-level accuracy, recall, precision, benign-image false-positive rate or latency claim is made for this build.
- The model is not a substitute for child-safety safeguards or specialist review.

## Required next validation

1. Import the exact artifact in the Windows app.
2. Confirm the displayed digest in the app matches this ledger.
3. Run only synthetic, non-explicit QA fixtures and verify output shape/range and repeatability.
4. Measure CPU latency and working-set memory on the target PC.
5. Test import cancellation, corrupted model rejection, local reset and repeat import.
6. Keep model artifact out of all public artifacts until the separate rights review is resolved.
