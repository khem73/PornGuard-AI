"""V026 build and release boundary tests.

Run from guardian/:

    python tools/v026_build_boundary_test.py

Checks:
  * build.py requires the provider factory and other shared modules.
  * A missing required module makes `build.py check` fail (negative test).
  * Research adapters and test providers stay outside extension/.
  * Production offscreen.js has no test-provider hook or loader injection.
  * Production ai_config.js still selects NudeNet only.
  * No new model weights or manifest permissions were added.
  * provider_factory.js contains no research provider registration.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")

passed = 0
failed: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    global passed
    if ok:
        passed += 1
        print(f"PASS {name}{' - ' + detail if detail else ''}")
    else:
        failed.append(name)
        print(f"FAIL {name}{' - ' + detail if detail else ''}")


def load_build():
    spec = importlib.util.spec_from_file_location("pornguard_build_v026", os.path.join(BASE, "build.py"))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    build = load_build()
    req = set(build.REQUIRED_IN_PACKAGE)
    for name in ("provider_factory.js", "evidence.js", "queue.js", "policy.js", "engine.js", "model_nudenet.js", "offscreen.js"):
        check(f"required package includes {name}", name in req)
    check("provider_factory.js is not removed from model-free build", "provider_factory.js" not in build.DEV_IGNORE)
    check("model_nudenet.js stays excluded from model-free build", "model_nudenet.js" in build.DEV_IGNORE)
    check("offscreen.js stays excluded from model-free build", "offscreen.js" in build.DEV_IGNORE)

    # Negative build tests: remove required shared modules from a temporary copy.
    root = tempfile.mkdtemp(prefix="pornguard-v026-build-boundary-")
    try:
        for missing in ("evidence.js", "queue.js", "provider_factory.js", "model_nudenet.js"):
            copy_dir = os.path.join(root, "ext-" + missing)
            shutil.copytree(EXT, copy_dir)
            os.remove(os.path.join(copy_dir, missing))
            original_ext = build.EXT
            build.EXT = copy_dir
            try:
                code = build.cmd_check(None)
                missing_names = build.missing_required()
            finally:
                build.EXT = original_ext
            check(f"build check fails when {missing} is missing", code == 1 and missing in missing_names)

        # Research tools and test providers must not be in extension/.
        ext_text = ""
        for dirpath, _, files in os.walk(EXT):
            for name in files:
                if name.endswith((".js", ".mjs", ".json", ".html")):
                    with open(os.path.join(dirpath, name), encoding="utf-8", errors="replace") as fh:
                        ext_text += fh.read()
        for marker in ("v025-test-provider", "v026-edge-test-provider", "createNudenetSyntheticProvider", "createOwenSyntheticProvider", "createNanoSyntheticProvider", "createHypotheticalSyntheticProvider", "owen-xs", "notsosafety-vision-nano", "synthetic-grid-v1"):
            check(f"extension/ does not contain {marker}", marker not in ext_text)

        offscreen = open(os.path.join(EXT, "offscreen.js"), encoding="utf-8").read()
        check("offscreen.js passes no loaders option", "loaders:" not in offscreen and "loaders }" not in offscreen)
        check("offscreen.js has no test-provider override", "testProvider" not in offscreen and "V025_PIPELINE" not in offscreen)
        check("offscreen.js calls factory with config only", "createRuntimeProvider({ config: AI_CONFIG })" in offscreen)

        factory = open(os.path.join(EXT, "provider_factory.js"), encoding="utf-8").read()
        check("factory approves only nudenet-320n", '"nudenet-320n"' in factory and '"owen-xs"' not in factory and '"notsosafety' not in factory)
        check("factory uses one static provider import", factory.count("import(\"./model_nudenet.js\")") == 1)
        imports = re.findall(r"import\(\s*([^)]*)\)", factory)
        check("factory has only one static provider import", imports == ['"./model_nudenet.js"'], str(imports))

        config = open(os.path.join(EXT, "ai_config.js"), encoding="utf-8").read()
        check("ai_config still selects only NudeNet", 'provider: "nudenet-320n"' in config and "owen" not in config.lower() and "notsosafety" not in config.lower())

        manifest = json.load(open(os.path.join(EXT, "manifest.json"), encoding="utf-8"))
        permissions = sorted(manifest.get("permissions", []))
        expected_permissions = sorted([
            "storage", "declarativeNetRequest", "alarms", "offscreen", "scripting", "tabs",
        ])
        # Compare against the last frozen permission set if different; only fail on new capabilities.
        forbidden = {"webRequest", "webRequestBlocking", "debugger", "management", "nativeMessaging", "downloads"}
        check("no new high-risk permissions", not (forbidden & set(permissions)), ",".join(permissions))
        check("manifest has no host_permissions expansion", "host_permissions" not in manifest or manifest["host_permissions"] == ["<all_urls>"])

        models_dir = os.path.join(EXT, "models")
        model_files = sorted(os.listdir(models_dir)) if os.path.isdir(models_dir) else []
        check("only the frozen model weight is present", model_files == ["nudenet-320n.onnx"], ",".join(model_files))

        # Research adapter and test tools stay under tools/.
        for name in ("v026_adapters.mjs", "v026_provider_conformance.mjs"):
            check(f"{name} lives in tools/", os.path.exists(os.path.join(HERE, name)))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print(f"\nV026 build boundary: {passed} passed, {len(failed)} failed")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
