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
