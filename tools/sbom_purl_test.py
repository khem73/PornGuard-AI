#!/usr/bin/env python3
"""Regression tests for SBOM PURL coverage."""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from generate_sbom import PURL_MODEL, PURL_ORT, PURL_PROJECT, PURL_PSL

try:
    from packageurl import PackageURL
except Exception as exc:  # pragma: no cover
    raise SystemExit(f"packageurl is required: {exc}")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def test_unique_bom_refs():
    for path in ("tools/sbom_public.json", "tools/sbom_model_backed.json"):
        sbom = load(os.path.join(ROOT, path))
        refs = [c.get("bom-ref") for c in sbom["components"]]
        assert None not in refs, f"{path} has a component without bom-ref"
        assert len(refs) == len(set(refs)), f"{path} has duplicate bom-ref values"


def test_all_purls_parse():
    for path in ("tools/sbom_public.json", "tools/sbom_model_backed.json"):
        sbom = load(os.path.join(ROOT, path))
        for component in sbom["components"]:
            purl = component.get("purl")
            if purl:
                PackageURL.from_string(purl)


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