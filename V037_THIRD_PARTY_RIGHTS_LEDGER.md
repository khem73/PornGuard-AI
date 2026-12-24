# PornGuard AI V037 — Third-Party Rights Ledger

Updated: 24 December 2026

Scope: current source tree and the model-free public package produced from this
branch. This ledger records package contents and evidence; it is not a legal
opinion or a grant of rights.

## 1. Project source and curated list

- Project source licence: AGPL-3.0; see `LICENSE`.
- The packaged curated domain list is maintained in this repository.
- No external aggregate domain feed is used by the public build.
- Contributor ownership remains a separate project-wide rights question and
  must not be inferred from Git commit authorship alone.

## 2. Public Suffix List

- Source: Public Suffix List.
- Pinned commit: `d55ac0cfb7319178f9a0fa26a12a5d259a553226`.
- Snapshot SHA-256: `8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2`.
- Licence: MPL-2.0.
- The public package retains the corresponding licence notice.
- Status: attribution and pinned snapshot evidence are recorded.

## 3. Previously used external aggregate domain feeds

- The generated static rules file has been deleted from the current branch.
- The associated third-party licence files have been deleted from the current
  branch; their presence did not prove that every aggregated upstream item
  could be redistributed.
- The feed generator and feed-specific tests have been removed.
- Public build staging deletes any residual generated rules file, writes
  zero-source metadata, and removes the static ruleset declaration from the
  package manifest.
- The public artifact test rejects the generated rules file, feed licence
  files, non-zero source metadata, or an enabled static ruleset.
- The curated project-maintained list remains in the package.
- Status: **EXCLUSION IMPLEMENTED; CI VALIDATION PENDING**. No redistribution
  permission is claimed for either removed feed.

## 4. Model and inference runtime

- NudeNet weights and ONNX Runtime assets are excluded from the model-free
  public package.
- Model-backed public redistribution remains blocked pending separate rights
  verification and approval.

## 5. Historical repository objects

The deleted feed file and related materials remain present in historical Git
objects and may still be reachable through older commits or other refs. This
change removes them from the current working branch and future package builds;
it does not rewrite repository history. Do not interpret this change as a
purge of historical Git objects or as permission to redistribute them.

## 6. Decision

For the current model-free package, the external aggregate feeds are being
removed rather than relicensed. Mark the package-level feed exclusion gate
PASS only after the new build and adversarial artifact tests pass in CI.
