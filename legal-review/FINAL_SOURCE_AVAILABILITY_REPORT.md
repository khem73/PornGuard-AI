# Final Source Availability Report

Date: 22 December 2026
Sprint: 43
Status: Plan only. No archive created or published.

## 1. Source identity

- Branch: fix/sprint29-final-ai-release-candidate.
- Source commit: a682979e129b46d3e23e82990b23d3ebc9418b8d (Sprint 42).
- Evidence branch: same.

## 2. Corresponding source

- Status: NOT CREATED. No archive uploaded or published.
- Plan: AGPL_CORRESPONDING_SOURCE_PLAN.md.
- Reproduction instructions: REPRODUCIBLE_SOURCE_AVAILABILITY_REPORT.md.

## 3. Build scripts

- build.py, tools/make_big_list.py, tools/build_blocklist_stevenblack_only.py, tools/acquire_notsosafety_model.py, tools/generate_sbom.py: present.

## 4. Dependency and model inventory

- tools/third_party_inventory.json: present.
- Model: notsosafety-nano v0.10-preview, SHA-256 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675.
- ONNX Runtime Web 1.31.1 (MIT), vendored, not checksum-pinned.

## 5. SBOM

- tools/sbom_public.json, sbom_model_backed.json, sbom_development.json: present, unchanged.

## 6. Corresponding package hashes

- Model-free: 0a667fa0549f5d1009a06e7be35d376133818473e7db0646a5c5e494e1ee347c.
- Model-backed: 23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7.

## 7. Status

- Source availability: NOT VERIFIED against actual package.
- No archive published.
- No distribution authorized.
EOF
echo done