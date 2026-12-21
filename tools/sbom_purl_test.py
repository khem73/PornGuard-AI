#!/usr/bin/env python3
"""Regression tests for SBOM PURL coverage."""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from generate_sbom import PURL_MODEL, PURL_ORT, PURL_PROJECT, PURL_PSL, PURL_STEVENBLACK

try:
    from packageurl import PackageURL
except Exception as exc:  # pragma: no cover
    raise SystemExit(f"packageurl is required: {exc}")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def all_sbom_paths():
    return (
        "tools/sbom_public.json",
        "tools/sbom_model_backed.json",
        "tools/sbom_development.json",
    )


def test_unique_bom_refs():
    for path in ("tools/sbom_public.json", "tools/sbom_model_backed.json", "tools/sbom_development.json"):
        sbom = load(os.path.join(ROOT, path))
        refs = [c.get("bom-ref") for c in sbom["components"]]
        assert None not in refs, f"{path} has a component without bom-ref"
        assert len(refs) == len(set(refs)), f"{path} has duplicate bom-ref values"


def test_all_purls_parse():
    for path in all_sbom_paths():
        sbom = load(os.path.join(ROOT, path))
        for component in sbom["components"]:
            purl = component.get("purl")
            if purl:
                PackageURL.from_string(purl)


def test_canonical_github_casing():
    assert "khem73/pornguard-ai" in PURL_PROJECT
    assert "stevenblack/hosts" in PURL_STEVENBLACK
    # Hugging Face namespace must keep exact case.
    assert "NotSoCompany" in PURL_MODEL

    for path in ("tools/sbom_public.json", "tools/sbom_model_backed.json"):
        sbom = load(os.path.join(ROOT, path))
        purls = {c.get("purl") for c in sbom["components"]}
        assert any("khem73/pornguard-ai" in (p or "") for p in purls)
        assert PURL_STEVENBLACK in purls or any("stevenblack/hosts" in (p or "") for p in purls)


def test_public_required_purls():
    sbom = load(os.path.join(ROOT, "tools/sbom_public.json"))
    purls = {c.get("purl") for c in sbom["components"]}
    assert PURL_PROJECT in purls
    assert PURL_PSL in purls


def test_model_required_purls():
    sbom = load(os.path.join(ROOT, "tools/sbom_model_backed.json"))
    purls = {c.get("purl") for c in sbom["components"]}
    assert PURL_PROJECT in purls
    assert PURL_MODEL in purls
    assert PURL_ORT in purls
    assert PURL_PSL in purls
    # ONNX Runtime must be one package component, not three duplicates.
    ort_components = [c for c in sbom["components"] if c.get("purl") == PURL_ORT]
    assert len(ort_components) == 1


def test_package_relationships():
    sbom = load(os.path.join(ROOT, "tools/sbom_model_backed.json"))
    deps = {d["ref"]: d.get("dependsOn", []) for d in sbom.get("dependencies", [])}
    assert PURL_PROJECT in deps
    depends = deps[PURL_PROJECT]
    assert PURL_ORT in depends
    assert PURL_MODEL in depends
    assert PURL_PSL in depends

    public = load(os.path.join(ROOT, "tools/sbom_public.json"))
    pdeps = {d["ref"]: d.get("dependsOn", []) for d in public.get("dependencies", [])}
    assert PURL_PROJECT in pdeps
    assert PURL_ORT not in pdeps[PURL_PROJECT]
    assert PURL_MODEL not in pdeps[PURL_PROJECT]
    assert PURL_PSL in pdeps[PURL_PROJECT]


def test_development_sbom_purls():
    sbom = load(os.path.join(ROOT, "tools/sbom_development.json"))
    refs = [c.get("bom-ref") for c in sbom["components"]]
    assert len(refs) == len(set(refs))
    for c in sbom["components"]:
        if c.get("purl"):
            PackageURL.from_string(c["purl"])


if __name__ == "__main__":
    tests = [obj for name, obj in globals().items() if name.startswith("test_") and callable(obj)]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as exc:
            failures += 1
            print(f"FAIL {test.__name__}: {exc}")
    raise SystemExit(1 if failures else 0)
PY