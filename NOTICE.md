# Third-party material in PornGuard AI

**Scope note:** This is a repository-level inventory that includes historical model-backed material. The v0.15.0 Model-Free Public Beta package does not include NudeNet weights, ONNX Runtime or AI inference files. For the exact contents and notices shipped in that beta, use the generated package manifest and extension/THIRD_PARTY_NOTICES.md. The historical NudeNet section below records the older v0.14.1 package and unresolved rights; it is not a claim that NudeNet is bundled in v0.15.0.

The extension is under the GNU AGPL-3.0 licence. See `LICENSE`.
This page lists the outside work that the package carries, and its licence.

## The AI model

**NudeNet** — a detector for sexual content.

- Home page: https://github.com/notAI-tech/NudeNet
- Licence: **AGPL-3.0**
- Duty: the AGPL-3.0 licence of the extension meets this licence. That is why
  the extension is AGPL-3.0 and not a closed licence.
- In the frozen v0.14.1 package as `models/nudenet-320n.onnx`, run by ONNX Runtime Web
  (MIT licence, https://github.com/microsoft/onnxruntime).
- The NudeNet weight licence and training-data rights are UNRESOLVED /
  BLOCKED / NOT CLEARED FOR PUBLIC REDISTRIBUTION. The repository, wheel and
  model metadata do not agree, and no rights-holder clarification has been
  received.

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
