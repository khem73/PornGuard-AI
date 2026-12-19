# Model provenance and licensing record — NudeNet 320n

## 1. Identity

- Component: NudeNet 320n object detector (sexual-content detector).
- File: `models/nudenet-320n.onnx`
- Size: 12,150,158 bytes
- SHA-256: `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
- Runtime: ONNX Runtime Web 1.31.1 (WASM) via `offscreen.js` / `engine.js` / `model_nudenet.js`.
- Detection engine unchanged in this assignment: no weight, architecture or
  threshold change was made.

## 2. Source and version

- Upstream repository: https://github.com/notAI-tech/NudeNet
- Upstream release: `v3.4-weights`, file `320n.onnx`
- Upstream PyPI: `nudenet` 3.4.2
- Model metadata embedded in the ONNX file: `author: Ultralytics`, `license: AGPL-3.0 License`.
- Upstream README: 320n is based on Ultralytics YOLOv8n.

## 3. Licence evidence gathered

| Source | Stated licence | Reliability for this file |
|---|---|---|
| Repository `LICENSE` file | AGPL-3.0 | High (repository-level) |
| PyPI wheel `dist-info/LICENSE` (nudenet 3.4.2) | AGPL-3.0 | High (packaged with wheel) |
| ONNX model metadata (`license`) | AGPL-3.0 License | High (embedded in file) |
| Upstream README (320n based on YOLOv8n) | AGPL-3.0 (via YOLOv8) | High |
| PyPI project metadata / `setup.py` | MIT | Low — maintainer comment in upstream issue #177 (2026-01-07) states YOLOv8 requires AGPL and that the MIT label came from the older RetinaNet model |
| Clarification issues #198, #200, #204 | (no replies) | Unresolved as of 2026-12-16 |

## 4. Conclusion

The PyPI MIT metadata does not reliably cover this model file. The repository,
the packaged wheel licence and the model metadata all point to AGPL-3.0. The
model may also be subject to Ultralytics YOLOv8 terms (AGPL-3.0).

Therefore:

- The extension source is published under AGPL-3.0, which is consistent with
  the repository and model metadata.
- The model's weight licence and training-data rights are **not fully resolved**.
- Written rights-holder clarification and qualified legal review are required
  before any public distribution of a package containing this model.

## 5. Status

- **UNRESOLVED / BLOCKED / NOT CLEARED FOR PUBLIC REDISTRIBUTION.**
- This build is provided to the owner for personal testing only. Do not
  publicly redistribute it.
- No model weight, architecture or threshold was changed in this assignment.
- No licence text was invented or paraphrased; the licence texts shipped are
  the upstream originals.

## 6. Unresolved questions

1. Does the NudeNet maintainer grant redistribution rights for the 320n
   weights, and under which licence (AGPL-3.0 vs. MIT vs. other)?
2. Do Ultralytics YOLOv8 terms impose additional conditions on the derived
   weights?
3. What are the training-data rights and provenance for the images used to
   train 320n?
4. Is a written clarification available from the rights holder?
