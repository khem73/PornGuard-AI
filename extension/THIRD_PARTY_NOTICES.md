# Third-party notices for PornGuard AI

## Model-free development build

This build is a development copy. It contains no AI model, no model weights and
no ONNX Runtime files. AI image detection and video analysis are unavailable.

## Project licence

PornGuard AI source code is licensed under the GNU AGPL-3.0. See the repository
`LICENSE` file. Keep the source available under AGPL-3.0 to recipients.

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

## Not included in this build

- NudeNet model weights (`models/nudenet-320n.onnx`)
- ONNX Runtime Web (`vendor/ort/*`)
- `engine.js`
- `model_nudenet.js`
- `offscreen.js` and `offscreen.html`

The NudeNet image model is not bundled and is not cleared for redistribution.
Its licence status remains UNRESOLVED / BLOCKED / NOT CLEARED FOR PUBLIC
REDISTRIBUTION.
