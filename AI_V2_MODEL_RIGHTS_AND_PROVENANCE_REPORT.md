# AI V2 Model Rights and Provenance Report

Date: 20 December 2026
Status: **BLOCKED — NO PUBLIC MODEL-CONTAINING DISTRIBUTION**

## NudeNet 320n

| Item | Status |
|---|---|
| Exact model identity (SHA-256 c15d8273...) | CONFIRMED |
| Repository licence (AGPL-3.0) | CONFIRMED |
| v3.4-weights release licence (empty body) | CONFIRMED (no separate grant) |
| PyPI 3.4.2 metadata (MIT) vs wheel (AGPL) | CONTRADICTORY |
| Formal model-specific grant | NOT DOCUMENTED |
| Maintainer comment (YOLOv8 AGPL, PyPI stale) | CONFIRMED as comment, not formal grant |
| Ultralytics policy (trained models AGPL by default) | CONFIRMED at policy level |
| Exact file covered by Ultralytics policy | UNCONFIRMED |
| Free ad-supported use classification | UNCONFIRMED |
| AGPL source/notice compliance | PARTIAL (gaps) |
| Project copyright notice | NOT DOCUMENTED |
| Contractor/ownership record | NOT DOCUMENTED |
| Training-data provenance (v3.4) | NOT DOCUMENTED |
| C3P finding (CSAEM in public dataset) | Serious risk signal; link to v3.4 not documented |
| Build reproducibility (model hash in builder, not build.py) | PARTIAL / GAP |

Source: `LICENSING_GATE_DECISION.md`, `NUDENET_LICENSE_EVIDENCE_MATRIX.md`, `MODEL_TRAINING_DATA_PROVENANCE_REPORT.md`, `ULTRALYTICS_LICENSE_REQUIREMENTS.md`, `PORNGUARD_AGPL_COMPLIANCE_GAP_REPORT.md`.

## Owen XS

| Item | Status |
|---|---|
| Pinned revision (2b336257...) | CONFIRMED (as string) |
| Declared weight licence (MIT) | UNCONFIRMED (no artifact inspected) |
| Base SwiftFormer (Apache-2.0) | Declared by publisher; not verified |
| ONNX export notices | NOT DOCUMENTED |
| Commercial redistribution conditions | NOT DOCUMENTED |
| Training-data rights and provenance | BLOCKED (proprietary web-scraped data) |
| Model author rights documentation | NOT DOCUMENTED |

Source: `AI_COMPLIANT_INTEGRATION_EXPERIMENT.md`, `OWEN_XS_METADATA_VERIFICATION.md`.

## Complete project compliance audit

| Item | Status |
|---|---|
| Contributor ownership / assignment records | NOT DOCUMENTED |
| Contractor contributions | NOT DOCUMENTED |
| Source publication obligations (AGPL) | PARTIAL |
| ONNX Runtime Web licence | Present in third_party_licenses; needs audit |
| Other dependencies | Needs audit (third_party_inventory.json exists) |
| Licence notices | Present (LICENSE, THIRD_PARTY_NOTICES.md) |
| Build scripts and reproducibility | PARTIAL (hash not enforced by build.py) |
| Model and model-card attribution | NOT DOCUMENTED (no model card) |

## Conclusion

No licence purchase, no public model distribution, no clearance declared. Both NudeNet and Owen XS remain blocked for public distribution. Model-free beta path continues separately.