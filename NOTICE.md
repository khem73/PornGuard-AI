# Third-party material in PornGuard AI

The extension is under the GNU AGPL-3.0 licence. See `LICENSE`.
This page lists the outside work that the package carries, and its licence.

## The AI model

**NotSoSafety vision nano** v0.10-preview.

- Publisher: NotSoCompany
- Repository: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19870256 bytes
- Licence: Apache-2.0
- Notices: extension/third_party_licenses/notsosafety/
- Attribution archive: CREDITS.jsonl.gz
- NudeNet is excluded from all distributable builds.

## The big block list

**`extension/rules/adult.json`** — 501,245 adult domains, merged from two free
lists and shipped as a static network ruleset.

**List 1: StevenBlack/hosts, porn-only file.**

- File: https://github.com/StevenBlack/hosts → `alternates/porn-only/hosts`
- Licence: **MIT** for the project. The file merges free lists, and each
  source keeps its own free licence (MIT, CC BY 3.0 and similar).
- Duty: keep this credit, and the credits in the upstream file header.

**List 2: oisd nsfw.**

- File: https://nsfw.oisd.nl/domainswild, project https://oisd.nl
- Licence: **GPL-3.0** (https://github.com/sjhgvr/oisd/blob/main/LICENSE)
- Duty: a GPL-3.0 work may join an AGPL-3.0 work, and the result stays under
  the AGPL-3.0. Our source is public, so this duty is met. No payment is due.

Both lists are free. Made by `tools/make_big_list.py`. Run it to refresh them.

## Public Suffix List

**`extension/psl_data.js`** — derived from the pinned Public Suffix List snapshot.

- Source repository: https://github.com/publicsuffix/list
- Pinned commit: `d55ac0cfb7319178f9a0fa26a12a5d259a553226`
- Snapshot SHA-256: `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2`
- Licence: **MPL-2.0**
- Duty: keep the MPL-2.0 notice with the data. The vendored snapshot and its
  licence text live in `vendor/public_suffix_list/`.

## The curated block list

**`extension/blocklist.txt`** — 150 adult domains, written for this project.

- Licence: same as the project (AGPL-3.0). The list is facts about the sites,
  so it is not creative work.

## Fonts and colours

The pages use the fonts that the browser already has. No font file ships. The
icons come from `assets/logo.png`, made for this project.

## Cost

Every item above is free. The only paid item in the project is the Chrome Web
Store fee of 5 USD, and we do not use it now: the first release is on the
Microsoft Edge store, which takes no fee.
