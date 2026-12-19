# PornGuard AI V037 — Third-Party Rights Ledger

Scope: components actually present in the model-free public beta ZIP
(`pornguard-ai-0.14.1-public-beta.zip`). NudeNet and ONNX Runtime are not
present and are listed only as excluded.

## Components

### 1. PornGuard AI source code
- Upstream source: this repository (khem73/PornGuard-AI)
- Version/commit: V036.1 HEAD 73924847f0f81373a3c4941302e8a1949f559571
- Packaged files: all .js, .html, .css, .json except third-party data
- Copyright holder: repository owner
- Licence: AGPL-3.0
- Attribution: LICENSE in package
- Redistribution: allowed under AGPL-3.0 terms
- Licence text in package: yes (LICENSE)
- Status: VERIFIED

### 2. Public Suffix List (compiled into psl_data.js)
- Upstream source: https://github.com/publicsuffix/list
- Version/commit: d55ac0cfb7319178f9a0fa26a12a5d259a553226
- Packaged files: psl_data.js; third_party_licenses/public_suffix_list-LICENSE.txt
- Snapshot SHA-256: 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2
- Copyright holder: Mozilla Foundation contributors
- Licence: MPL-2.0
- Attribution: licence text shipped
- Redistribution: allowed; MPL-2.0 applies to the data and to psl_data.js
- Licence text in package: yes
- Status: VERIFIED

### 3. StevenBlack/hosts porn-only (merged into rules/adult.json)
- Upstream source: https://github.com/StevenBlack/hosts (alternates/porn-only)
- Version/commit: merged snapshot (exact upstream commit not pinned in package)
- Packaged files: rules/adult.json; third_party_licenses/StevenBlack-hosts-license.txt
- Copyright holder: Steven Black and contributors
- Licence: MIT plus upstream source licences
- Attribution: licence text shipped; upstream headers preserved where present
- Redistribution: allowed under MIT; individual merged sources may carry their
  own licences (MIT, CC BY 3.0 and similar)
- Licence text in package: yes
- Status: VERIFIED WITH CONDITIONS
- Condition: exact upstream commit for the merged snapshot is not recorded in
  the package. Confirm the upstream file headers are intact in rules/adult.json.
  If a merged source requires attribution not present, add it before submission.

### 4. oisd nsfw (merged into rules/adult.json)
- Upstream source: https://nsfw.oisd.nl/domainswild (project https://oisd.nl)
- Version/commit: merged snapshot (exact upstream commit not pinned)
- Packaged files: rules/adult.json; third_party_licenses/oisd-LICENSE.txt
- Copyright holder: oisd project
- Licence: GPL-3.0
- Attribution: licence text shipped
- Redistribution: GPL-3.0 content may join the AGPL-3.0 package; result stays
  under AGPL-3.0; source is public
- Licence text in package: yes
- Status: VERIFIED WITH CONDITIONS
- Condition: confirm the shipped oisd licence text matches the exact upstream
  commit used to generate the list.

### 5. Curated block list
- Upstream source: this project
- Packaged files: blocklist.txt
- Licence: AGPL-3.0
- Status: VERIFIED

### 6. Icons
- Upstream source: assets/logo.png, made for this project
- Packaged files: icons/icon16.png, icon32.png, icon48.png, icon128.png
- Licence: AGPL-3.0
- Status: VERIFIED

### 7. NudeNet 320n model
- Upstream source: https://github.com/notAI-tech/NudeNet
- Status: EXCLUDED from this package (not shipped). Licence UNRESOLVED/BLOCKED.
  See V015_NUDENET_LICENSING_ADDENDUM.md and V035_PACKAGE_CONTENT_AUDIT.md.

### 8. ONNX Runtime Web
- Status: EXCLUDED from this package (not shipped).

## Package-level checks

- No .onnx, .wasm, .mjs, .bin or model files in the ZIP.
- No vendor/ or models/ directories in the ZIP.
- Licence files present: LICENSE, THIRD_PARTY_NOTICES.md, and the three
  third_party_licenses/* files.
- Exact ZIP member count: 47 (see build manifest).

## Conclusion

Third-party rights: CLEAR for redistribution of the model-free package, subject
to the two conditions above (StevenBlack upstream commit pinning and oisd
licence text match). These conditions do not block the model-free package but
should be closed before submission. Mark as VERIFIED WITH CONDITIONS.
