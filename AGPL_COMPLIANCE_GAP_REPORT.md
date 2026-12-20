# AGPL Compliance Gap Report — PornGuard AI

Audit date: 20 December 2026

Branch: `feature/licensing-clearance-strike`

Starting SHA: `78021db9391a9b6186b968f19d2f49793ad784c6`

Status: **PARTIAL COMPLIANCE RECORD. PUBLIC MODEL-CONTAINING RELEASE BLOCKED.**

This report is an engineering evidence record, not legal advice.

## 1. Summary

PornGuard AI is published under AGPL-3.0 and the repository is public. The
extension ships the project licence and third-party notices. That is a positive
foundation.

The package is not ready for a compliant public model-containing release. The
main gaps are:

1. NudeNet weight licence and redistribution grant are unresolved.
2. NudeNet and Ultralytics corresponding source is not identified.
3. Training-data provenance is not documented.
4. The exact build commit is not published as a stable tag.
5. No project-specific copyright line was found.
6. Contractor and ownership records are not documented.
7. Production build hash enforcement is incomplete.

## 2. Project licence and ownership

| Item | Status |
|---|---|
| Root `LICENSE` | AGPL-3.0 text present |
| Extension copy of licence | AGPL-3.0 text present |
| Public repository licence | AGPL-3.0 reported by GitHub API |
| Project copyright line | NOT DOCUMENTED |
| `NOTICE.md` | Present |
| Contractor agreement | NOT DOCUMENTED |
| Contributor licence agreement | NOT DOCUMENTED |
| Git authorship | One author identity found; Git history is not legal ownership |
| DCO / Signed-off-by | NOT DOCUMENTED |

## 3. AGPL obligations and current coverage

| Obligation | Current position | Status |
|---|---|---|
| Provide AGPL-3.0 text with copies | Present in repository and package | MET |
| Keep copyright and attribution notices | Third-party notices present; project copyright line missing | PARTIAL |
| Publish corresponding source for project code | Repository is public; exact build commit is not | PARTIAL |
| State modifications and dates | Not documented for model or all components | NOT DOCUMENTED |
| Source for third-party components | ORT is MIT with notice; PSL, StevenBlack and oisd revisions partly pinned | PARTIAL |
| Corresponding source for NudeNet / Ultralytics weights | Training code, configuration, data and export source not identified | NOT DOCUMENTED |
| Section 13 network source offer | No public server is part of this build; future ads or services need review | UNCONFIRMED |
| In-package or UI source offer | Licence files present; no visible About or source link found | PARTIAL |

## 4. Component and notice coverage

Positive findings:

- ONNX Runtime Web 1.31.1 is MIT and its licence text is shipped.
- Emscripten and musl licence texts are shipped.
- Public Suffix List is MPL-2.0 and its licence text is shipped.
- StevenBlack and oisd notices are shipped.
- Curated block list and icons are project work under AGPL-3.0.

Gaps:

- NudeNet weight licence remains unresolved.
- StevenBlack upstream credits need verification.
- oisd exact upstream revision is not pinned.
- No visible UI link to source or licence.

## 5. Required additions before a public model-containing release

1. A stable source tag or commit and source archive for the exact ZIP.
2. `LICENSE` with a clear PornGuard AI copyright holder and year.
3. `THIRD_PARTY_NOTICES.md` with the final NudeNet and Ultralytics grant.
4. The NudeNet model licence text or written permission.
5. Corresponding source identified by legal review, or a written statement of
   what is unavailable and why.
6. Notice package for ONNX Runtime Web, Emscripten, musl, Public Suffix List,
   StevenBlack and oisd.
7. A build manifest with exact source, model, runtime and output hashes.
8. A visible source-offer and licence link in the extension UI.
9. A written contribution and ownership record.
10. A legal review record for AGPL and advertising-supported use.

## 6. Conclusion

The project has a credible AGPL-3.0 foundation. The current package contains
its licence and third-party notices. That is not enough to clear a public
model-containing release. The decisive blockers remain the NudeNet weight grant,
the Ultralytics relationship, training-data provenance and missing exact source
publication for the distributed build.<|end|><|start|>write_file to=assistant<|channel|>analysis<|message|>{"file":"guardian\\AGPL_COMPLIANCE_GAP_REPORT.md","message":"Created file successfully."}<|end|><|start|>advisor (report_project_profile)>analysis <|constrain|>xml<|message|><rfl:parameter name="app_kinds">
["Web app"]