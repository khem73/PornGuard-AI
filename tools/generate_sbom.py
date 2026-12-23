#!/usr/bin/env python3
"""Generate CycloneDX SBOMs from package inventories."""

import argparse
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_COMMIT = "57af3093634d61dd867e140d264cf8a797792fc8"
# Implementation source commit (application code) and package build-input commit are tracked separately.
IMPLEMENTATION_COMMIT = "2779caf1ca512dc97fa8e09993a4519ec371897c"
BUILD_INPUT_COMMIT = "57af3093634d61dd867e140d264cf8a797792fc8"

PURL_PROJECT = "pkg:github/khem73/pornguard-ai@" + SOURCE_COMMIT
PURL_MODEL = "pkg:huggingface/NotSoCompany/notsosafety-vision-nano@2b91a4a71e722fd2029d9a6d06f63022a8750fe5"
PURL_ORT = "pkg:npm/onnxruntime-web@1.31.1"
PURL_PSL = "pkg:github/publicsuffix/list@d55ac0cfb7319178f9a0fa26a12a5d259a553226"
PURL_STEVENBLACK = "pkg:github/stevenblack/hosts"
PURL_OISD = "pkg:url/nsfw.oisd.nl/domainswild"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_inventory(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def find_entry(inventory, path):
    return next((f for f in inventory["files"] if f["path"] == path), None)


def file_component(bom_ref, name, entry, component_type="file", licenses=None, purl=None, properties=None):
    component = {
        "bom-ref": bom_ref,
        "name": name,
        "type": component_type,
    }
    if purl:
        component["purl"] = purl
    if licenses:
        component["licenses"] = [{"license": {"name": lic}} for lic in licenses]
    if entry:
        component["hashes"] = [{"alg": "SHA-256", "content": entry["sha256"]}]
    if properties:
        component["properties"] = properties
    return component


def make_production_sbom(profile, inventory):
    components = []
    dependencies = []

    # Profile-specific application version.
    app_version = "0.14.2" if profile == "model-backed" else "0.14.1"

    # Application project.
    project_ref = PURL_PROJECT
    components.append({
        "bom-ref": project_ref,
        "name": "PornGuard AI",
        "version": app_version,
        "type": "application",
        "purl": project_ref,
        "licenses": [{"license": {"name": "AGPL-3.0"}}],
        "supplier": {"name": "PornGuard AI project"},
        "properties": [{"name": "sourceCommit", "value": SOURCE_COMMIT}],
    })

    # Model artifact.
    model_entry = find_entry(inventory, "models/notsosafety-nano.onnx")
    model_ref = PURL_MODEL
    if model_entry:
        components.append({
            "bom-ref": model_ref,
            "name": "NotSoSafety vision nano",
            "version": "v0.10-preview",
            "type": "machine-learning-model",
            "purl": model_ref,
            "licenses": [{"license": {"name": "Apache-2.0"}}],
            "hashes": [{"alg": "SHA-256", "content": model_entry["sha256"]}],
            "properties": [
                {"name": "revision", "value": "2b91a4a71e722fd2029d9a6d06f63022a8750fe5"},
                {"name": "size", "value": str(model_entry["size"])},
                {"name": "trainingDataReviewStatus", "value": "not_independently_audited"},
            ],
        })

    # One package identity for ONNX Runtime Web, even though three files ship.
    ort_entry = find_entry(inventory, "vendor/ort/ort.wasm.min.mjs")
    if ort_entry:
        components.append({
            "bom-ref": PURL_ORT,
            "name": "onnxruntime-web",
            "version": "1.31.1",
            "type": "library",
            "purl": PURL_ORT,
            "licenses": [{"license": {"name": "MIT"}}],
            "scope": "required",
            "properties": [
                {"name": "source", "value": "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/"},
                {"name": "transitiveNotice", "value": "Emscripten and musl identities are not individually established; retain bundled notices."},
            ],
        })
        for ort_name in ("ort.wasm.min.mjs", "ort-wasm-simd-threaded.mjs", "ort-wasm-simd-threaded.wasm"):
            entry = find_entry(inventory, f"vendor/ort/{ort_name}")
            if entry:
                components.append(file_component(
                    f"file:vendor/ort/{ort_name}",
                    ort_name,
                    entry,
                    component_type="file",
                    properties=[
                        {"name": "package", "value": "onnxruntime-web"},
                        {"name": "path", "value": entry["path"]},
                    ],
                ))

    # NotSoSafety license and notice files remain associated with the model.
    for rel in ("third_party_licenses/notsosafety/LICENSE", "third_party_licenses/notsosafety/NOTICE", "third_party_licenses/notsosafety/CREDITS.jsonl.gz"):
        entry = find_entry(inventory, rel)
        if entry:
            components.append(file_component(
                f"file:{rel}",
                os.path.basename(rel),
                entry,
                component_type="file",
                licenses=["Apache-2.0"],
                properties=[{"name": "package", "value": "notsosafety-vision-nano"}, {"name": "path", "value": rel}],
            ))

    # Public Suffix List package and its vendored license file.
    psl_entry = find_entry(inventory, "psl_data.js")
    psl_license_entry = find_entry(inventory, "vendor/public_suffix_list/LICENSE")
    if psl_entry or psl_license_entry:
        components.append({
            "bom-ref": PURL_PSL,
            "name": "Public Suffix List",
            "version": "d55ac0cfb7319178f9a0fa26a12a5d259a553226",
            "type": "library",
            "purl": PURL_PSL,
            "licenses": [{"license": {"name": "MPL-2.0"}}],
            "hashes": [{"alg": "SHA-256", "content": psl_entry["sha256"]}] if psl_entry else [],
            "properties": [{"name": "source", "value": "https://github.com/publicsuffix/list"}],
        })
    if psl_license_entry:
        components.append(file_component(
            "file:vendor/public_suffix_list/LICENSE",
            "public_suffix_list LICENSE",
            psl_license_entry,
            component_type="file",
            licenses=["MPL-2.0"],
            properties=[{"name": "package", "value": "publicsuffix/list"}],
        ))

    # StevenBlack domain data, pinned immutable revision.
    steven_entry = find_entry(inventory, "third_party_licenses/StevenBlack-hosts-license.txt")
    if steven_entry:
        components.append({
            "bom-ref": "component:stevenblack-hosts",
            "name": "StevenBlack hosts porn-only domain data",
            "version": "8f043bbc6051809afd4507ccf145aa1e04a56695",
            "type": "data",
            "purl": PURL_STEVENBLACK,
            "licenses": [{"license": {"name": "MIT"}}],
            "properties": [
                {"name": "source", "value": "https://github.com/StevenBlack/hosts"},
                {"name": "exactRevision", "value": "8f043bbc6051809afd4507ccf145aa1e04a56695"},
                {"name": "snapshotPath", "value": "third_party_data/stevenblack_hosts_porn-only.txt"},
                {"name": "snapshotSha256", "value": "87111b33d4bb86f4d61914ad79436d46ddff52840db455aad1c16afe10a96fe7"},
                {"name": "acquiredUtc", "value": "2026-12-21T17:18:25Z"},
                {"name": "licenseFile", "value": "third_party_licenses/StevenBlack-hosts-license.txt"},
            ],
        })
        components.append(file_component(
            "file:third_party_licenses/StevenBlack-hosts-license.txt",
            "StevenBlack-hosts-license.txt",
            steven_entry,
            component_type="file",
            properties=[{"name": "package", "value": "StevenBlack/hosts"}],
        ))

    # OISD domain data, pinned immutable snapshot.
    oisd_entry = find_entry(inventory, "third_party_licenses/oisd-LICENSE.txt")
    if oisd_entry:
        components.append({
            "bom-ref": "component:oisd-nsfw",
            "name": "OISD nsfw domain data",
            "version": "202612211655",
            "type": "data",
            "licenses": [{"license": {"name": "GPL-3.0"}}],
            "properties": [
                {"name": "source", "value": "https://nsfw.oisd.nl/domainswild"},
                {"name": "exactSnapshot", "value": "202612211655"},
                {"name": "snapshotPath", "value": "third_party_data/oisd_nsfw_domainswild.txt"},
                {"name": "snapshotSha256", "value": "c2feab310ee0ebf09cf1895763fb7b761a5790e64ca7e3f7f838388b413cf793"},
                {"name": "acquiredUtc", "value": "2026-12-21T17:18:25Z"},
                {"name": "licenseFile", "value": "third_party_licenses/oisd-LICENSE.txt"},
            ],
        })
        components.append(file_component(
            "file:third_party_licenses/oisd-LICENSE.txt",
            "oisd-LICENSE.txt",
            oisd_entry,
            component_type="file",
            properties=[{"name": "package", "value": "oisd"}],
        ))

    # Project license and notice files are tracked as files, without PURLs.
    for rel in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        entry = find_entry(inventory, rel)
        if entry:
            components.append(file_component(
                f"file:{rel}",
                rel,
                entry,
                component_type="file",
                properties=[{"name": "path", "value": rel}],
            ))

    # ONNX Runtime license and bundled notices.
    for rel in ("third_party_licenses/onnxruntime-LICENSE.txt", "third_party_licenses/onnxruntime-ThirdPartyNotices.txt", "third_party_licenses/onnx-LICENSE.txt", "third_party_licenses/emscripten-LICENSE.txt", "third_party_licenses/musl-COPYRIGHT.txt"):
        entry = find_entry(inventory, rel)
        if entry:
            components.append(file_component(
                f"file:{rel}",
                os.path.basename(rel),
                entry,
                component_type="file",
                properties=[{"name": "path", "value": rel}],
            ))

    # Dependency relationships that are actually known.
    ort_depends = [PURL_ORT] if find_entry(inventory, "vendor/ort/ort.wasm.min.mjs") else []
    model_depends = [PURL_MODEL] if model_entry else []
    project_depends = ort_depends + model_depends + ([PURL_PSL] if psl_entry or psl_license_entry else [])
    dependencies.append({"ref": project_ref, "dependsOn": project_depends})

    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "component": {
                "bom-ref": project_ref,
                "name": "PornGuard AI",
                "version": app_version,
                "type": "application",
                "purl": project_ref,
            },
            "properties": [
                {"name": "profile", "value": profile},
                {"name": "package_sha256", "value": inventory["zip_sha256"]},
                {"name": "sourceCommit", "value": SOURCE_COMMIT},
                {"name": "implementationCommit", "value": IMPLEMENTATION_COMMIT},
                {"name": "packageBuildCommit", "value": BUILD_INPUT_COMMIT},
            ],
        },
        "components": components,
        "dependencies": dependencies,
    }
    return sbom


def make_development_sbom():
    components = []
    req_path = os.path.join(ROOT, "requirements.txt")
    if os.path.isfile(req_path):
        with open(req_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                # Keep the original constraint; PURL has no exact version.
                match = re.match(r"^([A-Za-z0-9_.-]+)", line)
                name = match.group(1).lower() if match else line.lower()
                constraint = line[len(name):].strip() if match else ""
                components.append({
                    "bom-ref": f"pkg:pypi/{name}",
                    "name": name,
                    "version": "unspecified",
                    "type": "library",
                    "purl": f"pkg:pypi/{name}",
                    "scope": "optional",
                    "properties": [
                        {"name": "development-only", "value": "true"},
                        {"name": "versionConstraint", "value": constraint or "unspecified"},
                    ],
                })
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "component": {
                "bom-ref": PURL_PROJECT,
                "name": "PornGuard AI development dependencies",
                "version": "0.14.2",
                "type": "application",
            },
            "properties": [
                {"name": "profile", "value": "development"},
                {"name": "sourceCommit", "value": SOURCE_COMMIT},
                {"name": "implementationCommit", "value": IMPLEMENTATION_COMMIT},
                {"name": "packageBuildCommit", "value": BUILD_INPUT_COMMIT},
            ],
        },
        "components": components,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile")
    parser.add_argument("--inventory")
    parser.add_argument("--out", required=True)
    parser.add_argument("--development", action="store_true")
    args = parser.parse_args()

    if args.development:
        sbom = make_development_sbom()
    else:
        if not args.profile or not args.inventory:
            raise SystemExit("--profile and --inventory are required unless --development is used")
        inventory = load_inventory(args.inventory)
        sbom = make_production_sbom(args.profile, inventory)

    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(sbom, fh, indent=2)
        fh.write("\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    raise SystemExit(main())