# Third-party material in PornGuard AI

The extension is under the GNU AGPL-3.0 licence. See `LICENSE`.
This page lists the outside work that the package carries, and its licence.

## The AI model

**NudeNet** — a detector for sexual content.

- Home page: https://github.com/notAI-tech/NudeNet
- Licence: **AGPL-3.0**
- Duty: the AGPL-3.0 licence of the extension meets this licence. That is why
  the extension is AGPL-3.0 and not a closed licence.
- In the package as `models/nudenet.onnx`, run by ONNX Runtime Web
  (MIT licence, https://github.com/microsoft/onnxruntime).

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
