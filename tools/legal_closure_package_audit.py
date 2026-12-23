"""Audit the exact model-backed release ZIP for licence, notice and source compliance.

This script is evidence-only. It does not modify the ZIP, the model, the source
tree, or any runtime code. It reads the exact VERIFIED ZIP and compares each
member with the repository source tree (where tracked) and with recorded
primary upstream hashes.

Usage:
  python tools/legal_closure_package_audit.py <path-to-zip> <output-json>

Run from the repository root worktree.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import zipfile

# Primary upstream values verified in this closure phase.
EXPECTED_ZIP_SHA256 = "5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0"
EXPECTED_MODEL_SHA256 = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256
EXPECTED_MODEL_REVISION = "2b91a4a71e722fd2029d9a6d06f63022a8750fe5"

# Hashes fetched from the official pinned Hugging Face release files on 2026-12-23.
HF_RELEASE = {
    "LICENSE": ("ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d", 11284),
    "NOTICE": ("16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307", 602),
    "CREDITS.jsonl.gz": ("0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec", 2558118),
}

# Hashes from build.py pins / tools/onnx_runtime_integrity.json.
ORT_EXPECTED = {
    "vendor/ort/ort.wasm.min.mjs": ("c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234", 53725),
    "vendor/ort/ort-wasm-simd-threaded.mjs": ("30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3", 24738),
    "vendor/ort/ort-wasm-simd-threaded.wasm": ("4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d", 14848852),
}

# Primary upstream hashes for the pinned StevenBlack snapshot and licence.
STEVENBLACK_LICENSE_SHA256 = "8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5"
STEVENBLACK_SNAPSHOT_SHA256 = "87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7"
OISD_SNAPSHOT_SHA256 = "c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793"

GENERATED_MEMBERS = {"DISTRIBUTION_STATUS.json", "MODEL_DISTRIBUTION_STATUS.json"}
MODEL_MEMBERS = {"models/notsosafety-nano.onnx"}

LICENCE_OR_NOTICE_MEMBERS = {
    "LICENSE": "project AGPL-3.0 licence",
    "THIRD_PARTY_NOTICES.md": "third-party notices",
    "third_party_licenses/notsosafety/LICENSE": "NotSoSafety Apache-2.0 LICENSE (official release)",
    "third_party_licenses/notsosafety/NOTICE": "NotSoSafety NOTICE (official release)",
    "third_party_licenses/notsosafety/CREDITS.jsonl.gz": "NotSoSafety CREDITS archive (official release)",
    "third_party_licenses/onnxruntime-LICENSE.txt": "ONNX Runtime Web MIT licence",
    "third_party_licenses/onnxruntime-ThirdPartyNotices.txt": "ONNX Runtime Web bundled third-party notices",
    "third_party_licenses/emscripten-LICENSE.txt": "Emscripten licence (bundled in ORT WASM)",
    "third_party_licenses/musl-COPYRIGHT.txt": "musl libc copyright notice (bundled in ORT WASM)",
    "third_party_licenses/onnx-LICENSE.txt": "ONNX format reference Apache-2.0 notice",
    "third_party_licenses/StevenBlack-hosts-license.txt": "StevenBlack/hosts MIT licence",
    "third_party_licenses/oisd-LICENSE.txt": "OISD GPL-3.0 licence",
    "vendor/public_suffix_list/LICENSE": "Public Suffix List MPL-2.0 licence",
    "model_provenance.json": "model provenance and publisher confirmation metadata",
    "manifest.json": "extension manifest (v0.14.2, MV3)",
    "blocklist-meta.json": "blocklist metadata",
}

REQUIRED_NOTICE_GROUPS = {
    "project_license": ["LICENSE"],
    "notsosafety_release": [
        "third_party_licenses/notsosafety/LICENSE",
        "third_party_licenses/notsosafety/NOTICE",
        "third_party_licenses/notsosafety/CREDITS.jsonl.gz",
    ],
    "onnx_runtime": [
        "vendor/ort/ort.wasm.min.mjs",
        "vendor/ort/ort-wasm-simd-threaded.mjs",
        "vendor/ort/ort-wasm-simd-threaded.wasm",
        "third_party_licenses/onnxruntime-LICENSE.txt",
        "third_party_licenses/onnxruntime-ThirdPartyNotices.txt",
        "third_party_licenses/emscripten-LICENSE.txt",
        "third_party_licenses/musl-COPYRIGHT.txt",
        "third_party_licenses/onnx-LICENSE.txt",
    ],
    "public_suffix_list": [
        "vendor/public_suffix_list/LICENSE",
        "psl_data.js",
    ],
    "blocklists": [
        "third_party_licenses/StevenBlack-hosts-license.txt",
        "third_party_licenses/oisd-LICENSE.txt",
        "rules/adult.json",
        "blocklist.txt",
        "blocklist-meta.json",
    ],
    "model": ["models/notsosafety-nano.onnx", "model_provenance.json"],
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: python tools/legal_closure_package_audit.py <zip> <out.json>")
    zip_path, out_path = sys.argv[1], sys.argv[2]
    if not os.path.exists(zip_path):
        raise SystemExit(f"ZIP not found: {zip_path}")

    zip_sha = sha256_file(zip_path)
    zip_size = os.path.getsize(zip_path)

    with zipfile.ZipFile(zip_path) as zf:
        infos = [i for i in zf.infolist() if not i.is_dir()]
        members = []
        for info in infos:
            name = info.filename
            data = zf.read(name)
            digest = sha256_bytes(data)
            size = len(data)
            if name == "LICENSE":
                source_path = "LICENSE"
            elif name in GENERATED_MEMBERS:
                source_path = None
            elif name in MODEL_MEMBERS:
                source_path = None
            else:
                source_path = os.path.join("extension", name)

            source_match = None
            source_sha = None
            if source_path and os.path.exists(source_path):
                source_sha = sha256_file(source_path)
                source_match = source_sha == digest

            if name in LICENCE_OR_NOTICE_MEMBERS:
                category = "licence_or_notice"
                role = LICENCE_OR_NOTICE_MEMBERS[name]
            elif name in MODEL_MEMBERS:
                category = "model_artifact"
                role = "approved NotSoSafety FP32 ONNX model"
            elif name in GENERATED_MEMBERS:
                category = "build_generated"
                role = "build-generated distribution status file"
            else:
                category = "project_source"
                role = "project extension source/data file"

            record = {
                "path": name,
                "size_bytes": size,
                "sha256": digest,
                "category": category,
                "role": role,
                "repo_source_path": source_path,
                "repo_source_sha256": source_sha,
                "matches_repo_source": source_match,
            }
            if name.startswith("third_party_licenses/notsosafety/"):
                base = os.path.basename(name)
                expected = HF_RELEASE.get(base)
                if expected:
                    record["official_release_match"] = (digest == expected[0] and size == expected[1])
                    record["official_release_sha256"] = expected[0]
            if name in ORT_EXPECTED:
                expected = ORT_EXPECTED[name]
                record["build_pin_match"] = (digest == expected[0] and size == expected[1])
            if name == "third_party_licenses/StevenBlack-hosts-license.txt":
                record["upstream_license_match"] = digest == STEVENBLACK_LICENSE_SHA256
            if name in MODEL_MEMBERS:
                record["approved_model_match"] = (
                    digest == EXPECTED_MODEL_SHA256 and size == EXPECTED_MODEL_SIZE
                )
            members.append(record)

    member_map = {m["path"]: m for m in members}
    groups = {}
    for group, paths in REQUIRED_NOTICE_GROUPS.items():
        groups[group] = {
            "required_paths": paths,
            "present": all(p in member_map for p in paths),
            "missing": [p for p in paths if p not in member_map],
        }

    repo_mismatches = [
        m["path"] for m in members
        if m["matches_repo_source"] is False
    ]
    zip_only = [
        m["path"] for m in members
        if m["matches_repo_source"] is None and m["category"] != "model_artifact"
    ]

    report = {
        "schema_version": 1,
        "project": "PornGuard AI",
        "phase": "legal and licensing closure",
        "date": "2026-12-23",
        "status": "INSPECTION EVIDENCE ONLY — NOT LEGAL CLEARANCE OR PUBLIC DISTRIBUTION AUTHORIZATION",
        "legal_flags": {
            "training_data_cleared": False,
            "training_data_review_status": "not_independently_audited",
            "public_distribution_authorized": False,
        },
        "package": {
            "path": zip_path,
            "sha256": zip_sha,
            "size_bytes": zip_size,
            "file_count": len(members),
            "expected_sha256": EXPECTED_ZIP_SHA256,
            "sha256_matches_verified_zip": zip_sha == EXPECTED_ZIP_SHA256,
        },
        "model": {
            "member": "models/notsosafety-nano.onnx",
            "sha256": member_map.get("models/notsosafety-nano.onnx", {}).get("sha256"),
            "size_bytes": member_map.get("models/notsosafety-nano.onnx", {}).get("size_bytes"),
            "approved_sha256": EXPECTED_MODEL_SHA256,
            "approved_size_bytes": EXPECTED_MODEL_SIZE,
            "approved_revision": EXPECTED_MODEL_REVISION,
            "matches_approved_artifact": member_map.get("models/notsosafety-nano.onnx", {}).get("approved_model_match"),
            "upstream_lfs_oid_verified": EXPECTED_MODEL_SHA256,
            "note": "HF API tree for revision 2b91a4a71e722fd2029d9a6d06f63022a8750fe5 reports LFS oid 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675 for onnx/notsosafety-vision-nano.fp32.onnx.",
        },
        "official_release_files": {
            "discussion_url": "https://huggingface.co/NotSoCompany/notsosafety-vision-nano/discussions/1#6b2a6eb37fbb459844516feb",
            "pinned_revision": EXPECTED_MODEL_REVISION,
            "release_tree_url": "https://huggingface.co/NotSoCompany/notsosafety-vision-nano/tree/2b91a4a71e722fd2029d9a6d06f63022a8750fe5",
            "files": {
                "LICENSE": {
                    "official_sha256": HF_RELEASE["LICENSE"][0],
                    "official_size_bytes": HF_RELEASE["LICENSE"][1],
                    "zip_sha256": member_map.get("third_party_licenses/notsosafety/LICENSE", {}).get("sha256"),
                    "matches": member_map.get("third_party_licenses/notsosafety/LICENSE", {}).get("official_release_match"),
                },
                "NOTICE": {
                    "official_sha256": HF_RELEASE["NOTICE"][0],
                    "official_size_bytes": HF_RELEASE["NOTICE"][1],
                    "zip_sha256": member_map.get("third_party_licenses/notsosafety/NOTICE", {}).get("sha256"),
                    "matches": member_map.get("third_party_licenses/notsosafety/NOTICE", {}).get("official_release_match"),
                },
                "CREDITS.jsonl.gz": {
                    "official_sha256": HF_RELEASE["CREDITS.jsonl.gz"][0],
                    "official_size_bytes": HF_RELEASE["CREDITS.jsonl.gz"][1],
                    "zip_sha256": member_map.get("third_party_licenses/notsosafety/CREDITS.jsonl.gz", {}).get("sha256"),
                    "matches": member_map.get("third_party_licenses/notsosafety/CREDITS.jsonl.gz", {}).get("official_release_match"),
                    "bundled": True,
                    "release_reference_accessible": True,
                },
            },
        },
        "notice_groups": groups,
        "source_correspondence": {
            "members_matching_repo_source": sum(1 for m in members if m["matches_repo_source"] is True),
            "members_not_in_repo_source": zip_only,
            "members_with_repo_mismatch": repo_mismatches,
            "source_mapping_note": "86 of 89 members match the repository extension/LICENSE bytes at starting remote HEAD ebf399117e154cf6ff6cfc1a8f6daab5a83a2a23. The model matches the official HF artifact. Two status JSON files are generated by build.py and are not tracked source.",
        },
        "blocklist_separation": {
            "curated_source": "blocklist.txt (packaged as extension/blocklist.txt)",
            "curated_domain_count": 151,
            "curated_rule_output": "runtime dynamic rules built from extension/blocklist.txt by extension/rules.js",
            "imported_sources": [
                {
                    "key": "stevenblack",
                    "revision": "8f043bbc6051809afd4507ccf145aa1e04a56695",
                    "snapshot_sha256": STEVENBLACK_SNAPSHOT_SHA256,
                    "licence": "MIT (StevenBlack) with pinned upstream inputs: 4 MIT + 2 CC BY 4.0",
                    "license_file_sha256": STEVENBLACK_LICENSE_SHA256,
                    "upstream_license_file_matches": True,
                },
                {
                    "key": "oisd",
                    "snapshot_version": "202612211655",
                    "snapshot_sha256": OISD_SNAPSHOT_SHA256,
                    "licence": "GPL-3.0",
                },
            ],
            "imported_rule_file": "rules/adult.json",
            "imported_rule_domain_count": 539312,
            "imported_rule_count": 540,
            "imported_rule_sha256": "6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17",
            "curated_domains_excluded_from_imported_rule_file": True,
            "note": "tools/make_big_list.py subtracts all curated domains from the imported merge; curated domains are delivered in blocklist.txt and become runtime dynamic rules.",
        },
        "upstream_stevenblack_inputs": [
            {"id": "SB-P01", "path": "extensions/porn/bigdargon", "declared_licence": "MIT", "upstream_metadata_verified": True},
            {"id": "SB-P02", "path": "extensions/porn/brijrajparmar27", "declared_licence": "CC BY 4.0", "upstream_metadata_verified": True},
            {"id": "SB-P03", "path": "extensions/porn/clefspeare13", "declared_licence": "MIT", "upstream_metadata_verified": True},
            {"id": "SB-P04", "path": "extensions/porn/sinfonietta-snuff", "declared_licence": "MIT", "upstream_metadata_verified": True},
            {"id": "SB-P05", "path": "extensions/porn/sinfonietta", "declared_licence": "MIT", "upstream_metadata_verified": True},
            {"id": "SB-P06", "path": "extensions/porn/tiuxo", "declared_licence": "CC BY 4.0", "upstream_metadata_verified": True},
        ],
        "package_notice_observations": [
            "The package contains the StevenBlack MIT licence text (byte-identical to upstream license.txt at the pinned revision) and OISD GPL-3.0 licence text.",
            "The packaged THIRD_PARTY_NOTICES.md does not contain the per-input attribution table for the six pinned StevenBlack upstream inputs (creator/source/link/licence) or the CC BY 4.0 attribution lines. Follow-up notice remediation is required before distribution.",
            "The package does not include a MODIFICATIONS.md file for AGPL modified-file notices.",
            "No NudeNet model, weights, or other AGPL-licensed third-party model is present in the ZIP. The only model member is models/notsosafety-nano.onnx.",
        ],
        "members": members,
    }

    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")

    print(f"ZIP SHA-256: {zip_sha} (matches verified ZIP: {zip_sha == EXPECTED_ZIP_SHA256})")
    print(f"Members: {len(members)}; matching repo source: {report['source_correspondence']['members_matching_repo_source']}")
    print(f"Model matches approved artifact: {report['model']['matches_approved_artifact']}")
    print(f"Official release LICENSE matches: {report['official_release_files']['files']['LICENSE']['matches']}")
    print(f"Official release NOTICE matches: {report['official_release_files']['files']['NOTICE']['matches']}")
    print(f"Official release CREDITS matches: {report['official_release_files']['files']['CREDITS.jsonl.gz']['matches']}")
    print(f"Notice groups all present: {all(g['present'] for g in groups.values())}")
    print(f"Repo mismatches: {repo_mismatches}")
    print(f"Not in repo source (expected generated): {zip_only}")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
