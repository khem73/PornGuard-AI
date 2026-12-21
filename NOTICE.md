# Third-party material in PornGuard AI

PornGuard AI source code is licensed under GNU AGPL-3.0. See LICENSE.
This document summarizes the principal third-party materials recorded for the
current NotSoSafety model-backed review candidate. Always inspect the exact
package before distribution; source-tree inventory alone is not proof of the
contents of a ZIP.

## Selected AI model

NotSoSafety vision nano v0.10-preview, training run s1-v5.1-nano.

- Publisher: NotSoCompany
- Model card: https://huggingface.co/NotSoCompany/notsosafety-vision-nano
- Publisher-declared licence: Apache-2.0
- Publisher-declared commercial use: free for commercial use under Apache-2.0
- Immutable revision: 2b91a4a71e722fd2029d9a6d06f63022a8750fe5
- Artifact: onnx/notsosafety-vision-nano.fp32.onnx
- SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675
- Size: 19,870,256 bytes
- Licence and notices: extension/third_party_licenses/notsosafety/
- Attribution archive: CREDITS.jsonl.gz

The model card discloses training-data sources and the publisher's attribution
approach. PornGuard AI has not independently audited every upstream data right.
The selected model's publisher licence is not an independent clearance of
every source used in training or of every other component in this project.

Apache-2.0 requires the applicable licence and notices to be preserved with
redistribution. Verify the actual final ZIP and notices before distribution.

## ONNX Runtime Web

The model-backed candidate includes ONNX Runtime Web 1.31.1 and its WASM files.
The recorded licence is MIT. The extension inventory identifies its licence
and bundled third-party notices. Recheck the exact runtime files and hashes
against the generated package.

## Domain data and Public Suffix List

The extension records the upstream notices for its Public Suffix List snapshot
(MPL-2.0), StevenBlack/hosts data, and oisd domain data (GPL-3.0). The exact
upstream snapshots, component attributions and final packaged data still
require a package-level audit.

## Excluded model

NudeNet is not part of the selected provider or current candidate packages.
It is excluded; this project makes no redistribution-rights claim for it.

## Distribution status

The model-backed build is an internal review candidate only. Its package
contains MODEL_DISTRIBUTION_STATUS.json with
public_distribution_authorized set to false.

The source project remains AGPL-3.0. Contractor/contributor ownership,
corresponding-source obligations, complete third-party rights, training-data
provenance, privacy/security checks and browser qualification remain release
gates. This document is not a legal opinion or public-release authorization.
