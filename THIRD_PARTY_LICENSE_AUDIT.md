# Third-party license audit

## Components
| Component | Version/Revision | Licence | Evidence | Concern |
|---|---|---|---|---|
| NotSoSafety vision nano | v0.10-preview / 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 | Apache-2.0 | LICENSE, NOTICE, CREDITS.jsonl.gz | Training data not audited |
| ONNX Runtime Web | 1.31.1 | MIT | onnxruntime-LICENSE.txt, ThirdPartyNotices.txt | None identified |
| Emscripten/musl | bundled in ORT WASM | MIT/NCSA-style | ORT third-party notices | Verify exact versions |
| Public Suffix List | d55ac0cfb7319178f9a0fa26a12a5d259a553226 | MPL-2.0 | vendor/public_suffix_list/LICENSE | Compiled into psl_data.js |
| StevenBlack hosts porn-only | merged | MIT and upstream licences | StevenBlack-hosts-license.txt | Verify upstream headers |
| oisd nsfw | merged | GPL-3.0 (documented) | oisd-LICENSE.txt | Verify exact snapshot |
| Project source | 0.14.1 | AGPL-3.0 | LICENSE | Separate from model licence |

## Excluded
- NudeNet: excluded from distributable packages. No weights or active loader included.

## Notes
- Licence files are present, but their presence is not legal clearance.
- See SBOM files for machine-readable inventories.