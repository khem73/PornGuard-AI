# Licence and notice reconciliation

## Scope
Audited the actual staged packages and ZIP inventories, not only documentation.

## Findings
- Project source licence: GNU AGPL-3.0 (`LICENSE`).
- NotSoSafety v0.10-preview: Apache-2.0 (`third_party_licenses/notsosafety/LICENSE`), publisher NOTICE present, `CREDITS.jsonl.gz` present.
- NotSoSafety revision: `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
- NotSoSafety SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- NotSoSafety size: `19870256`.
- ONNX Runtime Web 1.31.1: MIT; license and third-party notices present.
- Public Suffix List: MPL-2.0; vendored license present.
- StevenBlack and oisd: license files present in package.
- NudeNet: excluded from both packages; no weights or active loader.

## Ambiguities
- Training-data rights for NotSoSafety are not independently audited.
- Contractor and contributor ownership evidence remains pending.
- Upstream revisions for StevenBlack and oisd are documented in notices but should be rechecked against actual source snapshots before public distribution.

## Conclusion
License files are present and reconciled at the package level. This is not legal clearance for public distribution.