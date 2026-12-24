# PornGuard AI V037 — Third-Party Rights Ledger

Updated: 24 December 2026

Scope: current release branch and model-free public package. This ledger records
package contents and verification evidence; it is not a legal opinion or a
grant of rights.

## 1. Project source and curated list

- Project source licence: AGPL-3.0; see `LICENSE`.
- The packaged curated domain list is maintained in this repository.
- No external aggregate domain feed is used by the current public build.
- Contributor ownership remains a separate project-wide rights question and
  must not be inferred from Git commit authorship alone.

## 2. Public Suffix List

- Source: Public Suffix List.
- Pinned commit: `d55ac0cfb7319178f9a0fa26a12a5d259a553226`.
- Snapshot SHA-256: `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2`.
- Licence: MPL-2.0.
- The public package retains the corresponding licence notice.
- Status: pinned snapshot and attribution notice included and verified by CI.

## 3. Previously used external aggregate domain feeds

- The generated static rules file and feed-specific licence files were deleted
  from the current release branch.
- The feed generator and feed-specific tests were removed.
- The static ruleset declaration was removed from the extension manifest.
- Public and development build staging now emits zero-source metadata and
  rejects any reintroduced generated feed file, feed licence file, non-zero
  feed metadata, or static ruleset activation.
- The extension background worker no longer attempts to enable the removed
  static ruleset or read its metadata.
- The project-maintained curated list remains active.
- No redistribution permission is claimed for either removed feed.

**Status: PASS — EXCLUDED FROM THE CURRENT PUBLIC PACKAGE.**

Verification:
- Merged release commit: `b51a982b864525aedb6d73ff326b85d8e5f301a2`.
- GitHub Actions run: `51573866463` — completed successfully.
- Public artifact: `pornguard-ai-0.14.1-public-beta.zip`.
- ZIP SHA-256: `9e5c74bee4601c3ef50f07e47d5b15db47ea5cf92e01c5d9577f36ad5e3dfa8e`.
- ZIP inspection: 43 PASS, 0 FAIL; no generated third-party feed rules,
  feed licence files, source records, or static ruleset declaration.
- Adversarial archive cases: 16 PASS, 0 FAIL.
- Edge website acceptance: 141 PASS, 0 FAIL.

This PASS is achieved by exclusion, not by relicensing. It applies to the
current model-free public package and future builds from this release branch.

## 4. Model and inference runtime

- NudeNet weights and ONNX Runtime assets are excluded from the model-free
  public package.
- Model-backed public redistribution remains blocked pending separate rights
  verification and approval.

## 5. Historical repository objects

The deleted feed file and related materials remain present in historical Git
objects and may still be reachable through older commits or other refs. The
current release tree and package exclude them; repository history was not
rewritten. This is not a purge of historical Git objects or permission to
redistribute historical copies.

## 6. Decision

The package-level rights blocker for the external aggregate domain feeds is
**CLOSED by exclusion**. The separate model-backed AI and contributor
ownership questions remain open.
