# Reproducible Source Availability Report

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice. No archive uploaded or published.

## 1. Exact source commit

- Branch: fix/sprint29-final-ai-release-candidate.
- Source commit: 83e68a5a072027b8fbed14e5cfdc204c2cc712ff (Sprint 39 head; will advance with this sprint's commit).
- Evidence branch: same.

## 2. Source archive

- Status: NOT CREATED. No archive uploaded or published in this sprint.
- Planned contents: see AGPL_CORRESPONDING_SOURCE_PLAN.md Section 3.
- Archive hash: not applicable (not created).

## 3. Build scripts

| Script | Purpose | Verified |
|---|---|---|
| build.py | Extension build | Present |
| tools/make_big_list.py | Blocklist build (combined) | Present; reads only local snapshots |
| tools/build_blocklist_stevenblack_only.py | Blocklist build (alternative) | Present |
| tools/acquire_notsosafety_model.py | Model acquisition with hash/size verification | Present |
| tools/generate_sbom.py | SBOM generation | Present |

## 4. Dependency and model inventory

- Third-party inventory: tools/third_party_inventory.json (components, licences, SHAs).
- Model: notsosafety-nano v0.10-preview, SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675, 19,870,256 bytes.
- ONNX Runtime Web 1.31.1 (MIT), vendored in extension/vendor/ort/.
- Emscripten, musl, Public Suffix List (MPL-2.0).

## 5. Third-party notices

- extension/THIRD_PARTY_NOTICES.md (updated in this sprint).

## 6. SBOM

- tools/sbom_public.json (SHA-256 d454bb31253031fca1f0da96c2348304e7fe412aca7ffaba68aea8edd3038d39)
- tools/sbom_model_backed.json (SHA-256 d934d7abd5d5c9ed9d9d5593af86385c7ae2ef6905337dfeb4b19283c1b83eb7)
- tools/sbom_development.json (SHA-256 fd4180b68676f6017f32176099f5af0d3a8b5739676f0d5013eb335f664630fa)
- SBOMs generated on 2026-12-21; not regenerated this sprint (no change to dependencies).

## 7. Corresponding package hashes

- Model-free: 0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c (5,352,569 bytes)
- Model-backed: 23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7 (27,424,869 bytes)

## 8. Reproduction instructions

1. Check out the exact source commit.
2. Verify the source tree matches the archive (file-by-file diff) — not performed (no archive).
3. Run build scripts to regenerate the package.
4. Compare regenerated package hash to recorded hash.
5. Verify all third-party licence texts and notices are included.
6. Verify the SBOM matches actual package contents.
7. Have the plan reviewed by a qualified independent reviewer before any distribution.

## 9. Source correspondence verification

- The source tree at the release commit is the candidate corresponding source.
- Whether it corresponds exactly to the packaged release must be verified against the actual ZIP. ACTION REQUIRED.
- The reconstructed baseline commit (8e3b933) reconstructs a prior state from a release ZIP. NOT VERIFIED.

## 10. Restrictions applied

- No archive created or uploaded. VERIFIED.
- No source published. VERIFIED.
- No package published. VERIFIED.
- Legal flags unchanged. VERIFIED.

Legal flags unchanged. No distribution authorized.
EOF
echo done