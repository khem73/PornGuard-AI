# Third-party notices for PornGuard AI

## Build contents

This build contains the full image-detection stack:

- `models/nudenet-320n.onnx` — the NudeNet 320n model (12,150,158 bytes, SHA-256
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`).
- `vendor/ort/` — ONNX Runtime Web (WASM build).
- `engine.js` — image preprocessing and inference glue.
- `model_nudenet.js` — NudeNet provider.
- `offscreen.js` and `offscreen.html` — offscreen inference host.

AI image detection and video analysis are available in this build.

## Project licence

PornGuard AI source code is licensed under the GNU AGPL-3.0. See the repository
`LICENSE` file. Keep the source available under AGPL-3.0 to recipients.

## NudeNet model — licence status: UNRESOLVED / BLOCKED

The bundled model file is byte-identical to the file published in the
`notAI-tech/NudeNet` repository release `v3.4-weights` (file `320n.onnx`).

Evidence gathered:

- The NudeNet repository licence file is AGPL-3.0.
- The wheel `dist-info/LICENSE` inside PyPI `nudenet 3.4.2` is AGPL-3.0.
- The ONNX model metadata says `author: Ultralytics`, `license: AGPL-3.0 License`.
- The NudeNet README states that 320n is based on Ultralytics YOLOv8n.
- Only the PyPI project metadata and `setup.py` say MIT. A maintainer comment
  in upstream issue #177 (dated 2026-01-07) states that YOLOv8 requires AGPL
  and that the PyPI MIT label came from the older RetinaNet model.
- Open clarification issues #198, #200 and #204 have no replies as of 2026-12-16.

Conclusion: the PyPI MIT metadata does not reliably cover this model file. The
repository and model metadata point to AGPL-3.0. The model may also be subject
to Ultralytics YOLOv8 terms.

Legal basis for the current handling:

- The extension source is published under AGPL-3.0, which is consistent with
  the repository and model metadata.
- The model's weight licence and training-data rights are not fully resolved.
- Written rights-holder clarification and qualified legal review are required
  before any public distribution of a package containing this model.

This build is provided to the owner for personal testing only. Do not publicly
redistribute it.

## ONNX Runtime Web

- Source: https://github.com/microsoft/onnxruntime
- Licence: MIT
- Included in this build as `vendor/ort/*`.

## Public Suffix List

The domain normalizer uses a pinned snapshot of the Public Suffix List:

- Source: https://github.com/publicsuffix/list
- Commit: d55ac0cfb7319178f9a0fa26a12a5d259a553226
- Snapshot SHA-256: 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2
- Licence: Mozilla Public License 2.0 (MPL-2.0)
- Included in this build as `psl_data.js`. The vendored snapshot and its
  MPL-2.0 licence text live in `vendor/public_suffix_list/` in the source
  repository.

The MPL-2.0 applies to the Public Suffix List data and to `psl_data.js`.

## Adult domain lists

`rules/adult.json` contains 501,245 adult domains merged from two free lists:

1. StevenBlack/hosts, porn-only file
   - Source: https://github.com/StevenBlack/hosts -> alternates/porn-only/hosts
   - Licence: MIT for the project; merged sources keep their own free licences
   - Duty: keep this credit and the credits in the upstream file header.

2. oisd nsfw
   - Source: https://nsfw.oisd.nl/domainswild, project https://oisd.nl
   - Licence: GPL-3.0 (https://github.com/sjhgvr/oisd/blob/main/LICENSE)
   - Duty: a GPL-3.0 work may join an AGPL-3.0 work; the result stays under
     AGPL-3.0. Source is public, so this duty is met. No payment is due.

`blocklist.txt` contains 150 domains written for this project and is licensed
under AGPL-3.0.