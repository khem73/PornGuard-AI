# PornGuard AI — Master NO-GO Remediation Board

Date: 22 December 2026
Working branch: `work/no-go-remediation-20261222`
Base release qualification: `review/path-a-recovery` at `d80edaf3b0c4c8c1bb6f8fe1994e6046e76fc624`
Status: Public distribution remains NO-GO.

This board is the single working ledger for every currently registered NO-GO item. A file, report, passing build or publisher marketing statement does not by itself close a rights or legal blocker.

## Current candidate profile

**Model-free + one pinned blocklist-source candidate**

- CI build and exact-ZIP scan passed in GitHub Actions run [51004645617](https://github.com/khem73/PornGuard-AI/actions/runs/51004645617) on source commit `9439588a10f1c9e0113b988ce7c99f13501b34c2`.
- ZIP: 63 files; 625,589 bytes.
- SHA-256: `f90bf39cec58fa16e88cc0a2dd81d1c71f914b005d336fb79c3c1c680b0b8a58`.
- Package authorization flag: `public_distribution_authorized=false`.
- It excludes NotSoSafety weights/notices, ONNX Runtime assets, OISD data/notices, the experimental model-upload UI, the IndexedDB model-storage helper and demo files.
- Exact ZIP static scan: 54 source files; 36 `chrome.storage.local` references; zero `chrome.storage.sync`; zero IndexedDB, XMLHttpRequest, WebSocket, sendBeacon and EventSource references; five fetch call sites; `<all_urls>` host permission remains.
- The five fetch call sites still require runtime classification. Source review indicates the image/data-URL fetch paths return early in the model-free branch, while three resource fetches use local extension URLs; live browser network capture is still outstanding.
- It still includes AGPL-3.0 project code, a Public Suffix List component and pinned StevenBlack/hosts aggregated domain data.
- It is a **review candidate only**, not legally cleared. Exact-profile Chrome/Edge browser acceptance has not yet been performed.
- It does not include AI image/video inference. It is a site/keyword-blocking build, not the full AI-enabled product.

## Blocker-by-blocker status

| ID | Obstacle | Current disposition | Work that can be done in engineering now | External / owner evidence still required |
|---|---|---|---|---|
| LB-01 | NotSoSafety exact model redistribution scope | Excluded from the current model-free candidate; open for model-backed profile | Preserve exact artifact hash, licence, NOTICE, model card version and package exclusion tests. Apache-2.0 allows object-form redistribution when the licensed work is covered and Section 4 conditions are fulfilled. | Qualified review that the publisher grant covers this exact ONNX export and bundled materials; publisher clarification where scope remains ambiguous. A separate signed permission is not automatically required if the valid Apache grant covers the artifact. |
| LB-02 | Training-data provenance | Excluded from current candidate; open for model-backed profile | Preserve the exact CREDITS archive/hash and prepare a record index without exposing sensitive training material. | Full attribution/rights audit by qualified reviewer; publisher evidence for gaps. Do not mark training data cleared until audit is complete. |
| LB-03 | OISD GPL-3.0 data and AGPL combination | Excluded from current candidate; open for combined profile | Keep OISD out of first candidate; tests verify data and OISD notice are absent. | Qualified review of whether the exact OISD snapshot/derived aggregate is covered by GPL-3.0 and what obligations follow when included with AGPL source. GPL-3.0 does not itself prohibit commercial redistribution. |
| LB-04 | StevenBlack aggregated-source rights and notices | OPEN — blocks current candidate | Inventory pinned revision, exact source inputs, generated output hash, attribution and notices; compare source provenance with package provenance. | Qualified review of each included source's terms and notice sufficiency. Root MIT licence alone is not proof that every aggregated input is MIT. |
| LB-05 | AGPL corresponding source | OPEN — blocks current candidate | Prepare exact source-to-ZIP inventory, reproducible build instructions and a corresponding-source archive for the candidate. | Qualified reviewer determines which corresponding source and delivery mechanism satisfy the exact distribution method. No source archive has yet been published. |
| LB-06 | AGPL and third-party modification notices | OPEN — blocks current candidate | Identify exact modified third-party-derived files/data and record changes and dates. Add notices only where the relevant licence requires them. | Qualified reviewer confirms the correct scope/placement. AGPLv3 Section 5(a) and Apache-2.0 Section 4(b) contain separate notice requirements; do not apply a blanket statement to every file. |
| LB-07 | AGPL project + Apache model combined-work review | Excluded from current candidate; open for model-backed profile | Preserve licence and component separation evidence. | Qualified reviewer analyses the exact model-backed package and whether components form a combined work. |
| LB-08 | Freebuff / Codebuff legal entity continuity | OPEN — ownership review | Preserve archived Terms versions and timeline already recorded. | Appropriate reviewer verifies legal entity continuity and applicable contracting entity. |
| LB-09 | Freebuff service age/account eligibility | OPEN — confidential eligibility review | No repository or build change can resolve this. Keep it out of public reports except as a controlled gate. | Appropriate adult/guardian and qualified reviewer must resolve eligibility using accurate information. Never misrepresent age or account ownership. |
| LB-10 | Freebuff output-ownership clause and local-law applicability | OPEN — legal review | Preserve the applicable Terms version and output clause evidence. | Qualified review of the exact clause, jurisdiction and rights that can be relied on. |
| LB-11 | Freebuff Cloud repository connection / contribution terms | OPEN — owner evidence | Keep the exact questions and dates in a private owner checklist. | Owner/account records reviewed privately by an appropriate adult and qualified reviewer; confirm connection history and any terms accepted. |
| LB-12 | Eight Freebuff-authored commits | OPEN — material source ownership gate | Keep all eight SHAs and affected files mapped. Preserve history. Prepare a rights-confirmation request. | Written statement/assignment from an authorized rights holder, or a genuine clean-room replacement by an independent developer who has not inspected the implementation/diffs. ChatGPT has inspected project evidence, so it cannot claim to be a clean-room implementer. |
| LB-13 | Contractor agreements, CLAs and invoices | OPEN — owner evidence | Maintain private inventory of missing records; do not upload sensitive documents to the public repository. | Appropriate adult/guardian and qualified reviewer examine any records privately. If none exist, record that accurately and assess affected work. |
| LB-14 | Per-file / per-block AI origin tracking | OPEN — provenance | Add a forward-looking provenance record for every new source file/change: human author, tool, date, source references, review status and licence notes. Preserve the historical commit-level evidence. | Historical line-level origins may be unrecoverable; reviewer must decide whether the available history is sufficient or source needs replacement. |
| LB-15 | Possible third-party code reproduction in AI output | OPEN — code-origin review | Run source/header/dependency scans on exact candidate source; record reviewed paths and specific matches/unknowns. Do not claim originality from an absence of search matches. | Independent review of flagged/uncertain code and applicable tool terms. |
| LB-16 | Icons/logos and visual asset provenance | OPEN — asset review | Preserve asset hashes; inventory which assets are actually in the candidate ZIP. Prepare replacements only with documented creation rights and owner approval. | Original creation records or qualified review; replace assets whose origin/rights cannot be established. Do not infer that hash registration proves ownership. |
| LB-17 | AI-tool disclosure and publication obligations | OPEN — terms/platform review | Maintain the actual AI-use inventory and identify where disclosures appear in package/store copy. | Qualified review of applicable tool terms and current platform policy for the intended publication. |
| LB-18 | ONNX Runtime Web version/hash/size integrity | RESOLVED TECHNICALLY for build-time controls | build.py pins 1.31.1 and checks SHA-256 + size for all three assets; integrity JSON records values. Re-run per candidate. | Transitive Emscripten/musl identity/notice review remains a separate supply-chain task; this closure is not a blanket legal clearance. |
| LB-19 | Privacy policy, data retention and store declarations | OPEN — blocks candidate | Full source/package scan for storage APIs, IndexedDB, network APIs and permissions; reconcile policy to exact profile; prepare data-flow and retention schedule. | Real operator/contact and retention decisions from the responsible operator; independent privacy/security review; final Chrome/Edge disclosures and permission-scope assessment. |
| LB-20 | Public distribution authorization | OPEN — final gate | Maintain immutable manifest with exact source SHA, package hash, inventory, test evidence and all blocker dispositions. | Explicit approval of exact package hash after rights, source, privacy/security and platform gates close. Monitoring and engineering cannot set this flag. |

## Additional technical gates (not all represented by the 20 legal blockers)

1. Exact single-source candidate Chrome/Edge browser acceptance: NOT RUN yet.
2. Current model-backed performance/memory/latency benchmark: NOT MEASURED.
3. Current model-backed video acceptance: NOT RE-RUN.
4. Detection accuracy: not independently established using a legitimate labelled evaluation dataset.
5. Current candidate provenance: CI generated and retained a build sidecar for source commit `9439588a10f1c9e0113b988ce7c99f13501b34c2`; its source commit, ZIP SHA-256, file count and profile were verified in workflow run 51004413477. The older Path A `tools/candidate_release_manifest.json` still records historical package metadata/sourceCommit `f1542bf...` and must not be reused as the manifest for this new single-source package. The CI artifact is the source of truth for the current candidate.
6. Historical reports: the V037 GO/NO-GO report and Sprint 43 technical/security/privacy/source reports are older than the later Path A closeout. Preserve them as historical evidence, but mark them superseded wherever they conflict with later dated evidence.

## Release decision

The single-source package is a passing **CI build candidate**, not a public release. The remaining candidate-specific gates are 15 registered items: LB-04, LB-05, LB-06, LB-08 through LB-17, LB-19 and LB-20, plus exact Chrome/Edge browser acceptance, runtime network observation and independent privacy/security review. LB-01, LB-02, LB-03 and LB-07 are excluded from this profile, not globally cleared. Of the 20 project-wide blockers, one (LB-18) is technically resolved, four are excluded only from this profile, and 15 remain open against this candidate. Seven project-wide entries are P0; four P0 entries still apply to this candidate.

Legal flags remain unchanged:
- `training_data_cleared=false`
- `training_data_review_status=not_independently_audited`
- `public_distribution_authorized=false`
