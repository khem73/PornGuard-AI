# PHASE_RELEASE_13_THIRD_PARTY_LICENSE_AUDIT

## Package
`dist/pornguard-ai-0.14.2-model-backed.zip` (SHA-256 `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`)

## Components

1. NotSoSafety model
   - Source: NotSoCompany/notsosafety-vision-nano, revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`
   - License: Apache-2.0 (model artifact); training data not cleared.
   - Packaged files: `models/notsosafety-nano.onnx`, `third_party_licenses/notsosafety/LICENSE`, `NOTICE`, `CREDITS.jsonl.gz`
   - Status: CONDITIONALLY CLOSED (redistribution permission confirmed; training-data rights unresolved).

2. ONNX Runtime Web
   - Source: onnxruntime-web 1.31.1
   - License: MIT
   - Packaged files: `vendor/ort/*`, license and notices
   - Status: CLOSED WITH EVIDENCE

3. Public Suffix List
   - Source: publicsuffix/list commit `d55ac0cfb7319178f9a0fa26a12a5d259a553226`
   - License: MPL-2.0
   - Packaged files: `psl_data.js`, `vendor/public_suffix_list/LICENSE`
   - Status: CLOSED WITH EVIDENCE

4. StevenBlack hosts
   - Source: StevenBlack/hosts porn-only snapshot commit `8f043bbc6051809afd4507ccf145aa1e04a56695`
   - License: MIT
   - Packaged files: `rules/adult.json` (merged), `third_party_licenses/StevenBlack-hosts-license.txt`
   - Status: CONDITIONALLY CLOSED (attribution present; independent review pending).

5. OISD domainswild
   - Source: nsfw.oisd.nl snapshot `202612211655`
   - License: GPL-3.0
   - Packaged files: license file only; domain data merged into ruleset
   - Status: OPEN — QUALIFIED REVIEW REQUIRED (GPL-3.0 compatibility with AGPL distribution not established).

6. Emscripten / musl / ONNX
   - Licenses: MIT/BSD-style notices included
   - Status: CONDITIONALLY CLOSED (transitive identities not individually established).

7. Icons and store assets
   - Status: NOT INDEPENDENTLY AUDITED (no separate rights evidence found).

## Alternative distribution profile (if OISD remains unresolved)
- Exclude OISD-derived domains from `rules/adult.json`.
- Retain StevenBlack-derived and project-curated domains.
- Record impact: reduced blocklist coverage.
- Requires owner approval before changing candidate.

## Conclusion
- No licence issue is declared resolved without evidence.
- OISD compatibility remains unresolved and requires qualified review or owner-approved exclusion.