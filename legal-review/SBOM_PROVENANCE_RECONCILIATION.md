# SBOM and Provenance Reconciliation

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice.

## 1. SBOM status

The following SBOMs exist and are recorded in tools/final_release_manifest.json:

| SBOM | SHA-256 | Profile |
|---|---|---|
| tools/sbom_public.json | d454bb31253031fca1f0da96c2348304e7fe412aca7ffaba68aea8edd3038d39 | public |
| tools/sbom_model_backed.json | d934d7abd5d5c9ed9d9d5593af86385c7ae2ef6905337dfeb4b19283c1b83eb7 | model-backed |
| tools/sbom_development.json | fd4180b68676f6017f32176099f5af0d3a8b5739676f0d5013eb335f664630fa | development |

- SBOMs were generated on 2026-12-21.
- No dependency changes were made in Sprint 40.
- SBOMs are retained unchanged. No regeneration was performed because no dependency or component changed.
- SBOM regeneration is required before any future package build.

## 2. Provenance records status

| Record | Status |
|---|---|
| tools/blocklist_provenance.json (combined build) | Unchanged. Verified. |
| tools/alt_build_stevenblack_only/blocklist_provenance.json (alternative build) | Unchanged. Verified. |
| extension/model_provenance.json | Unchanged. Verified. |
| tools/third_party_inventory.json | Unchanged. Verified. |
| tools/final_release_manifest.json | Unchanged. Verified. |

## 3. Transitive runtime verification

- Transitive runtime component verification against the actual staged build: MISSING (P2).
- Vendored ONNX Runtime (1.31.1) is not version-pinned by checksum.
- Emscripten and musl bundled within ORT are not individually pinned.

## 4. Conclusion

No SBOM or provenance record was changed in Sprint 40 because no underlying component changed. The records remain as verified in Sprint 37. SBOM regeneration and transitive runtime verification are required before any distribution.

Legal flags unchanged. No distribution authorized.
EOF
echo done