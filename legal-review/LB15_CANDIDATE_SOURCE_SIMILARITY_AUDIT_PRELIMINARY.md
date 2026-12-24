# LB-15 Candidate Source Similarity Audit — Preliminary Result

Date: 2026-12-24
Candidate source commit: 312c15866d3cfe2f718c7a65b23bd2da45de7b87
Candidate package SHA-256: d8f3e70465f93d0b5d2cfcbf0465d904c52465371ec40d669d9baaeba3bef56e
Corresponding-source archive SHA-256: 78328bfa2bb488634179fb91ed004077a54cf5ec9920bee608dd8909f63c80a5

## Scope and reproducibility
Downloaded the GitHub Actions artifact for workflow run 51585997061 (artifact 17768960192), extracted the exact candidate ZIP and its nested corresponding-source ZIP, and independently recomputed both archive hashes. Both match the blocker register. The source archive contains 82 entries.

## Checks performed
- Enumerated source archive entries and inspected text-bearing source/config/documentation files.
- Counted 71 text files.
- Computed SHA-256 for every text file and checked for byte-identical duplicates within the candidate source archive: none found.
- Identified explicit third-party/vendor material and corresponding notices: Public Suffix List data, Emscripten/musl notices, ONNX Runtime vendored runtime files and notices, and NotSoSafety notices.
- Confirmed that these inventory checks are not a substitute for a cross-project similarity search.

## Result
**FAIL — LB-15 NOT CLEARED.**

No byte-identical duplicates were found within the candidate's own text files. However, no sufficiently comprehensive comparison against third-party source corpora, public repositories, package registries, or known code-origin sources was performed. No conclusion about originality, substantial similarity, copied expression, or copyright clearance can be drawn from this preliminary internal duplicate scan.

## Evidence still required to close
1. A reproducible source-level similarity review against relevant public repositories and upstream projects, with exact candidate commit and file-level findings.
2. Human review of flagged matches to distinguish common idioms, generated/vendor code, permissively licensed code, and potentially problematic copied expression.
3. A documented disposition and licence/permission evidence for every material match.
4. Qualified reviewer sign-off where legal interpretation is needed.

This report intentionally does not claim that the candidate is original or legally cleared.


---

## Addendum — exact candidate upstream comparisons (24 December 2026)

This addendum records additional checks against the exact 0.16.0 candidate source commit. It narrows the earlier preliminary result but does not replace a broad source-similarity scan.

### A. Public Suffix List — exact upstream snapshot match

- Candidate source: `vendor/public_suffix_list/public_suffix_list.dat`.
- Upstream: `https://github.com/publicsuffix/list/blob/d55ac0cfb7319178f9a0fa26a12a5d259a553226/public_suffix_list.dat`.
- The complete candidate snapshot was fetched from the candidate commit and compared byte-for-byte with the raw file at the exact upstream commit. Result: **exact text match** (351,125 characters in each copy).
- Candidate generator: `tools/update_psl_data.py`. It pins the same upstream commit and expected SHA-256 `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2`; it removes comments/blank lines, converts internationalized domain labels to ASCII IDNA form, deduplicates rules, and preserves wildcard/exception syntax.
- Generated output: `extension/psl_data.js`, which declares the same commit, snapshot hash, and MPL-2.0 licence and points to `vendor/public_suffix_list/LICENSE`.
- Disposition: **identified upstream-derived data; MPL-2.0 notice retained; transformation is documented in source.** This is not original project data and must continue to be attributed/licensed as PSL-derived output.

### B. ONNX Runtime Web — identified vendored runtime

- Candidate build pins ONNX Runtime Web `1.31.1` and downloads from `https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/`.
- The build script pins SHA-256 and byte-size pairs for the three shipped runtime files: `ort.wasm.min.mjs`, `ort-wasm-simd-threaded.mjs`, and `ort-wasm-simd-threaded.wasm`.
- The exact-candidate package test verifies those three artifact hashes/sizes. The candidate notice identifies the upstream Microsoft ONNX Runtime project, MIT licence, and retained upstream third-party notices. The corresponding-source archive includes the JavaScript runtime modules and notices but excludes the separately distributed WebAssembly binary; the source archive README records that exclusion.
- Disposition: **known third-party runtime; MIT notice and bundled notices retained; exact artifacts are hash-pinned.** The candidate build does not establish that every embedded transitive component is separately source-mapped; Emscripten/musl notices remain documented with exact embedded revisions not independently established.

### C. NotSoSafety model adapter — interface-derived implementation; no verbatim copy established

- Candidate source: `extension/model_notsosafety.js`.
- The adapter uses the documented NotSoSafety model contract: 256×256 RGB letterboxing on a neutral 128 background, normalization to the model's expected range, channel-first tensor layout, and the model's `pixels` input / `probs` output contract.
- The public model documentation describes the same preprocessing and ONNX input/output contract. The candidate adapter implements it using browser `OffscreenCanvas`, `ImageData`, and ONNX Runtime Web rather than importing the publisher's Python loader.
- The adapter includes project-specific model hash/size verification, evidence-schema validation, approved policy mapping, resource disposal, and error handling.
- Disposition: **functional interface correspondence identified; no verbatim source-code copy was established from the reviewed material.** The exact upstream Python loader at the pinned model revision was not available through the repository-fetch path during this pass, so a full line-by-line comparison is still required before making a definitive no-copy finding.

### D. Scope boundary and remaining work

- The exact corresponding-source archive construction was inspected. It copies the staged candidate extension and build/provenance scripts, excludes model weights and WASM binaries, and records the archive member hashes. The earlier exact-package verification reported 82 source-archive entries and a matching package/source mapping.
- No byte-identical duplicate was found among the candidate source archive's text files in the earlier scan.
- This pass did **not** run a comprehensive similarity engine against public Git repositories, package registries, or a broad code corpus. It did not inspect every historical repository revision or all AI-authored source commits.
- No copyright conclusion is made about the project's remaining JavaScript, HTML, CSS, or Python source. Git authorship and AI provenance records do not establish ownership.

### Updated partial result

**PASS — the identified Public Suffix List derivation was traced to an exact upstream snapshot and its MPL-2.0 notice; the ONNX Runtime Web artifacts are pinned and their notices are present; the model adapter's documented interface relationship is recorded.**

**LB-15 remains OPEN / NOT CLEARED** because a complete candidate-wide source-similarity scan, review of all material matches, and qualified disposition are still outstanding.
