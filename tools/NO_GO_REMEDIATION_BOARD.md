# PornGuard AI — Master NO-GO Remediation Board

Date: 22 December 2026
Working branch: `work/no-go-remediation-20261222`
Base release qualification: `review/path-a-recovery` at `d80edaf3b0c4c8c1bb6f8fe1994e6046e76fc624`
Status: Public distribution remains NO-GO.

This board is the single working ledger for every currently registered NO-GO item. A file, report, passing build or publisher marketing statement does not by itself close a rights or legal blocker.

## Current candidate profile

**Model-free + one pinned blocklist-source candidate** (Sprint 31.1 reconciliation)

- Candidate build, exact-ZIP scan, corresponding-source evidence and exact-ZIP browser acceptance passed in GitHub Actions run [51028042636](https://github.com/khem73/PornGuard-AI/actions/runs/51028042636) on source commit `1719656145f33688c84745223973da2f766d07c1`.
- ZIP: 54 files; 558,044 bytes.
- SHA-256: `074c2c8d07427b8d5d3960d487f580244580718d32ed5f8083eb72355665f73f` (CI artifact [17533267984](https://github.com/khem73/PornGuard-AI/actions/runs/51028042636)).
- Exact-commit source archive: 1,089 tracked files, 24,772,590 bytes; SHA-256 `3e2d3f4b9f15d543cd60d0c68b0dfcbacd621b223ecb91da4f1f1202bae47a89`.
- Package file map: 48 byte-identical source copies, 17 generated or transformed package files (historical, see prior sprint; CI manifest records 54 members).
- Package authorization flag: `public_distribution_authorized=false`.
- It excludes NotSoSafety weights/notices, ONNX Runtime assets, OISD data/notices, the experimental model-upload UI, the IndexedDB model-storage helper and demo files.
- Exact ZIP static scan (CI zip): 44 source files; 33 `chrome.storage.local` references; zero `chrome.storage.sync`; zero IndexedDB, XMLHttpRequest, WebSocket, sendBeacon and EventSource references; 3 fetch call sites; `<all_urls>` host permission remains.
- The 3 fetch call sites are packaged extension resource reads; live Chrome/Edge network capture is still outstanding.
- It still includes AGPL-3.0 project code, a Public Suffix List component and pinned StevenBlack/hosts aggregated domain data.
- The exact source archive and mapping are retained in CI artifact [17533267984](https://github.com/khem73/PornGuard-AI/actions/runs/51028042636). They are not yet published as a public corresponding-source offer.
- It is a **review candidate only**, not legally cleared.
- Exact-profile Chrome and Edge browser acceptance: PASSED 16/16 each against the exact CI ZIP SHA-256 above (tools/package_zip_browser_test_chrome_report.json, tools/package_zip_browser_test_report.json; Edge 159.0.4402.72, Chrome 159.0.8154.113; date 2026-12-22).
- It does not include AI image/video inference. It is a site/keyword-blocking build, not the full AI-enabled product.

### Historical (superseded) candidate hashes — do not reuse
- Source commit c78cc3e / CI run 51007954446: ZIP SHA-256 `7514e52af96a7432bf0295f00c89c069326c6884b6ee3c45512820662ea75161` (65 files, 589,374 bytes) — superseded.
- Source commit baccb42 local rebuild: ZIP SHA-256 `d15a04c51af7396738aa2993faff24032f9c2394c3b38ca166493a5d23004ef9` — superseded (local, not CI-verified).
- Source commit 9439588: recorded in older provenance; superseded.

## Blocker-by-blocker status

| ID | Obstacle | Current disposition | Work that can be done in engineering now | External / owner evidence still required |
|---|---|---|---|---|
| LB-01 | NotSoSafety exact model redistribution scope | Excluded from the current model-free candidate; open for model-backed profile | Preserve exact artifact hash, licence, NOTICE, model card version and package exclusion tests. Apache-2.0 allows object-form redistribution when the licensed work is covered and Section 4 conditions are fulfilled. | Qualified review that the publisher grant covers this exact ONNX export and bundled materials; publisher clarification where scope remains ambiguous. A separate signed permission is not automatically required if the valid Apache grant covers the artifact. |
| LB-02 | Training-data provenance | Excluded from current candidate; open for model-backed profile | Preserve the exact CREDITS archive/hash and prepare a record index without exposing sensitive training material. | Full attribution/rights audit by qualified reviewer; publisher evidence for gaps. Do not mark training data cleared until audit is complete. |
| LB-03 | OISD GPL-3.0 data and AGPL combination | Excluded from current candidate; open for combined profile | Keep OISD out of first candidate; tests verify data and OISD notice are absent. | Qualified review of whether the exact OISD snapshot/derived aggregate is covered by GPL-3.0 and what obligations follow when included with AGPL source. GPL-3.0 does not itself prohibit commercial redistribution. |
| LB-04 | StevenBlack aggregated-source rights and notices | SOURCE INVENTORY + ATTRIBUTION IN CANDIDATE; REVIEW OPEN | Pinned porn-only variant enumerated: six inputs, four metadata-declared MIT and two metadata-declared CC BY 4.0; candidate notice lists each, with hashes and pinned revision. | Qualified reviewer must confirm authority/coverage of each declaration and sufficiency of attributions. Metadata declaration is not independent proof of chain of title. |
| LB-05 | AGPL corresponding source | SOURCE ARCHIVE + FILE MAP GENERATED IN CI; REVIEW OPEN | Exact-commit Git source archive and package map generated in CI; 48 exact source-copy matches and 17 generated/transformed mappings; checksums retained. | Qualified reviewer must accept correspondence, generated-file coverage and legally sufficient public delivery/availability method. The archive is not yet publicly offered. |
| LB-06 | AGPL and third-party modification notices | CANDIDATE MODIFICATION NOTICE + SOURCE ATTRIBUTIONS ADDED; REVIEW OPEN | Candidate includes MODIFICATIONS.md and six-source blocklist attribution; CI checks required attributions and hashes. | Qualified reviewer must determine exact obligations under AGPL, MIT and CC BY 4.0; no blanket notice sufficiency claim. |
| LB-07 | AGPL project + Apache model combined-work review | Excluded from current candidate; open for model-backed profile | Preserve licence and component separation evidence. | Qualified reviewer analyses the exact model-backed package and whether components form a combined work. |
| LB-08 | Freebuff / Codebuff legal entity continuity | OPEN — ownership review | Preserve archived Terms versions and timeline already recorded. | Appropriate reviewer verifies legal entity continuity and applicable contracting entity. |
| LB-09 | Freebuff service age/account eligibility | OPEN — confidential eligibility review | No repository or build change can resolve this. Keep it out of public reports except as a controlled gate. | Appropriate adult/guardian and qualified reviewer must resolve eligibility using accurate information. Never misrepresent age or account ownership. |
| LB-10 | Freebuff output-ownership clause and local-law applicability | OPEN — legal review | Preserve the applicable Terms version and output clause evidence. | Qualified review of the exact clause, jurisdiction and rights that can be relied on. |
| LB-11 | Freebuff Cloud repository connection / contribution terms | OPEN — owner evidence | Keep the exact questions and dates in a private owner checklist. | Owner/account records reviewed privately by an appropriate adult and qualified reviewer; confirm connection history and any terms accepted. |
| LB-12 | Eight Freebuff-authored commits | OPEN — material source ownership gate | Keep all eight SHAs and affected files mapped. Preserve history. Prepare a rights-confirmation request. | Written statement/assignment from an authorized rights holder, or a genuine clean-room replacement by an independent developer who has not inspected the implementation/diffs. ChatGPT has inspected project evidence, so it cannot claim to be a clean-room implementer. |
| LB-13 | Contractor agreements, CLAs and invoices | OPEN — owner evidence | Maintain private inventory of missing records; do not upload sensitive documents to the public repository. | Appropriate adult/guardian and qualified reviewer examine any records privately. If none exist, record that accurately and assess affected work. |
| LB-14 | Per-file / per-block AI origin tracking | PARTIAL FILE-LEVEL / COMMIT-MARKER MAP; BLOCK-LEVEL OPEN | CI maps all 65 package files to exact source copies or generators and records commit-message AI markers for mapped source histories. | This is not line-level authorship. Add future provenance records and independently assess historical files with insufficient provenance. |
| LB-15 | Possible third-party code reproduction in AI output | OPEN — NO CODE-SIMILARITY REVIEW YET | Source-to-package mapping exists but does not detect copied code. | Independent code-origin/similarity and licence review still required; no infringement finding has been made. |
| LB-16 | Icons/logos and visual asset provenance | CANDIDATE EXTENSION ICONS REGENERATED; HISTORICAL/STORE ASSETS OPEN | Four extension icon sizes are generated from geometric shapes by an in-repo standard-library script and hash-recorded in the ZIP. | Owner/reviewer must accept the generated artwork; historical source-tree artwork and store listing graphics are separate and remain unreviewed. |
| LB-17 | AI-tool disclosure and publication obligations | OPEN — terms/platform review | Maintain the actual AI-use inventory and identify where disclosures appear in package/store copy. | Qualified review of applicable tool terms and current platform policy for the intended publication. |
| LB-18 | ONNX Runtime Web version/hash/size integrity | RESOLVED TECHNICALLY for build-time controls | build.py pins 1.31.1 and checks SHA-256 + size for all three assets; integrity JSON records values. Re-run per candidate. | Transitive Emscripten/musl identity/notice review remains a separate supply-chain task; this closure is not a blanket legal clearance. |
| LB-19 | Privacy policy, data retention and store declarations | EXACT-ZIP STATIC SCAN COMPLETE; RUNTIME/OWNER/REVIEW OPEN | Exact package: 55 source files; 36 chrome.storage.local, zero sync/IndexedDB/XHR/WebSocket/beacon; five fetch calls; <all_urls> remains. Candidate privacy draft reflects model-free scope. | Live Chrome/Edge network tests; true operator/contact; actual retention decisions; broad host permission review; final store declarations and independent privacy/security review. |
| LB-20 | Public distribution authorization | OPEN — final gate | Maintain immutable manifest with exact source SHA, package hash, inventory, test evidence and all blocker dispositions. | Explicit approval of exact package hash after rights, source, privacy/security and platform gates close. Monitoring and engineering cannot set this flag. |

## Additional technical gates (not all represented by the 20 legal blockers)

1. Exact single-source candidate Chrome/Edge browser acceptance: RUN and PASSED. Chrome: 16/16 (tools/package_zip_browser_test_chrome_report.json). Edge: 16/16 (tools/package_zip_browser_test_report.json). Exact ZIP SHA-256 074c2c8d07427b8d5d3960d487f580244580718d32ed5f8083eb72355665f73f. Date: 22 December 2026. Source commit: 1719656145f33688c84745223973da2f766d07c1 (build manifest verified against HEAD at build time; CI run 51028042636). Note: check count is 16 (not 17) because the dashboard surface is intentionally stripped from the model-free candidate; the "dashboard available" check applies only to model-backed profiles.
2. Current model-backed performance/memory/latency benchmark: NOT MEASURED.
3. Current model-backed video acceptance: NOT RE-RUN.
4. Detection accuracy: not independently established using a legitimate labelled evaluation dataset.
5. Current candidate provenance: CI generated and retained a build sidecar for source commit `1719656145f33688c84745223973da2f766d07c1`; its source commit, ZIP SHA-256 (074c2c8d07427b8d5d3960d487f580244580718d32ed5f8083eb72355665f73f), file count (54) and profile (public-stevenblack-only) were verified in workflow run 51028042636 (artifact 17533267984). The older Path A `tools/candidate_release_manifest.json` still records historical package metadata/sourceCommit `f1542bf...` and must not be reused as the manifest for this new single-source package. The CI artifact is the source of truth for the current candidate. Older package hashes (7514e52..., d15a04c5..., 9439588-era) are historical/superseded.
6. Historical reports: the V037 GO/NO-GO report and Sprint 43 technical/security/privacy/source reports are older than the later Path A closeout. Preserve them as historical evidence, but mark them superseded wherever they conflict with later dated evidence.

## Release decision

The single-source package is a passing **CI build candidate**, not a public release. The 15 candidate-specific gates remain registered, but several now have substantial engineering evidence prepared: LB-04 source inventory/attribution, LB-05 source archive/file map, LB-06 modification notice, LB-14 package-to-source/commit-marker map, LB-16 replacement extension icons and LB-19 exact-ZIP static privacy scan. Their qualified-review or owner-dependent portions remain open. LB-15 code-similarity review and LB-08 to LB-13 owner/rights evidence have not been completed. LB-01, LB-02, LB-03 and LB-07 are excluded from this profile, not globally cleared. One project blocker (LB-18) is technically resolved; four are excluded only from this profile; seven are P0 overall, four still apply to this candidate.

Legal flags remain unchanged:
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `public_distribution_authorized=false`
