# PornGuard AI v0.15 release readiness matrix

Date: 17 December 2026

| Area | Status | Evidence | Blocker |
|---|---|---|---|
| Repository protection | VERIFIED | Branch `v015-model-independent`, HEAD `2153d5ca4cd0e775db2221a2fa7b8dc91a74279e`, clean tree, frozen model and ZIP hashes unchanged, annotated tag `v0.14.1` unchanged | None |
| Domain blocklist matching | VERIFIED | `domains_keywords_test.mjs`: 140 passed; Edge browser tests passed | None |
| Allowlist precedence | VERIFIED | Domain tests and Edge content tests | None |
| Public Suffix List integration | VERIFIED | Snapshot SHA-256 matches, MPL-2.0 notice present, 10,602 rules, wildcard and exception tests | Snapshot can become stale |
| www handling | VERIFIED | Domain tests, Edge DNR suffix tests, content tests | None |
| Unknown suffix fallback | PARTIALLY VERIFIED | Standard implicit `*` rule is implemented and documented; broadening risk documented | Missing private suffixes in the pinned snapshot can grant too broad a scope |
| Keyword JavaScript matching | VERIFIED | `domains_keywords_test.mjs`: 140 passed | None |
| DNR keyword matching | VERIFIED | `keyword_consistency_test.mjs`: 17 passed; Edge model-free test confirms case-insensitive and no percent decoding | DNR matching is ASCII-only and does not percent-decode |
| Model-free UI | VERIFIED | `model_free_bg_test.mjs`: 33 passed; Edge model-free test: 20 passed | None |
| Model-free build exclusions | VERIFIED | `model_free_build_test.py`: 60 PASS; `build_required_files_test.py`: 57 PASS | None |
| Build integrity | VERIFIED | `build.py check`: OK | None |
| Image/video unavailable handling | VERIFIED | `content_test.mjs`: 133 passed; Edge content test: 16 passed | No AI analysis in model-free build |
| Disable during in-flight result | VERIFIED | Edge content test | None |
| Allowlist changes | VERIFIED | Edge content test | None |
| AI mode changes | VERIFIED | Edge content test | None |
| Remote updates disabled | VERIFIED | Code and Edge status test | Signed update mechanism not implemented |
| Privacy: no analytics | VERIFIED | Code search found no analytics or telemetry | None |
| Privacy: local processing | VERIFIED | Image bytes are processed locally in the full build | Full build fetches the image from its original host |
| Network requests | PARTIALLY VERIFIED | Full build fetches an image from its original host with credentials; all other fetches are local package files | Documented in handover; no PornGuard server endpoint |
| Permissions | VERIFIED | Manifest contains only `storage`, `declarativeNetRequest`, `alarms`, `offscreen`; model-free build removes `offscreen` | Partner Center justifications still need to be written |
| Licence notices | VERIFIED | `THIRD_PARTY_NOTICES.md`, `NOTICE.md`, vendor licence, PSL metadata | NudeNet rights unresolved |
| NudeNet redistribution | BLOCKED | Documented as unresolved | Rights holder clarification or a different model is required |
| Owen XS integration | NOT TESTED | Owen tests pass as research tests only | Not integrated |
| Edge store eligibility | UNRESOLVED | Policy review document created | Microsoft interpretation and final listing review required |
| Model-free internal demo | VERIFIED | `build.py dev` output checked; Edge model-free test passed | Internal demo only |
| Public release package | NOT TESTED | No release ZIP was built in this session | Release steps still required |
| Real-world accuracy | NOT MEASURED | No measurement was made | A separate evaluation is required |
| Cross-browser support | NOT TESTED | Edge only | Chrome and Firefox not tested |
