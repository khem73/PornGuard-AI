# Third-party license audit — PornGuard AI (Sprint 28)

## Components

| Component | Version/Revision | Licence | Evidence | Concern |
|---|---|---|---|---|
| NotSoSafety vision nano | v0.10-preview / 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 | Apache-2.0 (publisher-declared) | extension/third_party_licenses/notsosafety/LICENSE, NOTICE, CREDITS.jsonl.gz | Training data not audited |
| ONNX Runtime Web | 1.31.1 | MIT | onnxruntime-LICENSE.txt, onnxruntime-ThirdPartyNotices.txt | None identified |
| Emscripten | bundled in ORT WASM; exact version not pinned | MIT / NCSA-style | emscripten-LICENSE.txt, ORT third-party notices | Exact identity not established |
| musl | bundled in ORT WASM; exact version not pinned | MIT | musl-COPYRIGHT.txt, ORT third-party notices | Exact identity not established |
| Public Suffix List | d55ac0cfb7319178f9a0fa26a12a5d259a553226 | MPL-2.0 | vendor/public_suffix_list/LICENSE | Compiled into psl_data.js |
| StevenBlack hosts porn-only | merged; upstream revision not individually pinned | MIT and upstream licences | StevenBlack-hosts-license.txt | Verify upstream headers |
| oisd nsfw | merged; snapshot not individually pinned | GPL-3.0 (documented) | oisd-LICENSE.txt | GPL-3.0 compatibility pending |
| Project source | 0.14.1 | AGPL-3.0 | LICENSE | Separate from model licence |

## Excluded
- NudeNet: excluded from distributable packages. No weights or active loader included.

## Notes
- Licence files present are not legal clearance.
- See SBOM files for machine-readable inventories.
- oisd GPL-3.0 handling follows its actual conditions; status BLOCKED pending review.
- Emscripten and musl exact upstream identities recorded as unknown, not cleared.
