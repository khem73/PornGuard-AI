"""Negative tests for build.py required-file validation.

Run from guardian/:

    python tools/build_required_files_test.py

It copies build.py and extension/ into a temporary folder, removes one required
file at a time, and checks that both `build.py check` and `build.py zip` refuse
the incomplete package. No real files are changed and no release ZIP is kept.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
BUILD = os.path.join(BASE, "build.py")


def run(project: str, command: str, profile: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if profile == "private-testing":
        env["PORNGUARD_PRIVATE_TESTING"] = "1"
    args = [sys.executable, os.path.join(project, "build.py"), command, "--profile", profile]
    return subprocess.run(
        args,
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=("public", "private-testing", "model-backed"), default="private-testing")
    args = parser.parse_args()
    profile = args.profile

    sys.path.insert(0, BASE)
    import build as build_module
    required_files = build_module.required_files(profile)
    # The public build deliberately generates these staging files; they are not
    # source-tree prerequisites and must not be used as negative-test inputs.
    generated_public = {
        "ai_config.js",
        "provider_factory.js",
        "THIRD_PARTY_NOTICES.md",
        "third_party_licenses/public_suffix_list-LICENSE.txt",
    }
    if profile == "public":
        required_files = [name for name in required_files if name not in generated_public]

    failed: list[str] = []
    passed = 0

    def check(name: str, ok: bool, detail: str = "") -> None:
        nonlocal passed
        if ok:
            passed += 1
            print(f"PASS {name}")
        else:
            failed.append(name)
            print(f"FAIL {name}{' - ' + detail if detail else ''}")

    for required in required_files:
        root = tempfile.mkdtemp(prefix="pornguard-build-check-")
        project = os.path.join(root, "guardian")
        os.makedirs(project, exist_ok=True)
        shutil.copy2(BUILD, os.path.join(project, "build.py"))
        shutil.copytree(EXT, os.path.join(project, "extension"))
        target = os.path.join(project, "extension", required)
        if os.path.exists(target):
            if os.path.isdir(target):
                shutil.rmtree(target)
            else:
                os.remove(target)
        check_result = run(project, "check", profile)
        zip_result = run(project, "zip", profile)
        check(
            f"check refuses missing {required}",
            check_result.returncode != 0,
            (check_result.stdout + check_result.stderr).strip()[:120],
        )
        check(
            f"zip refuses missing {required}",
            zip_result.returncode != 0,
            (zip_result.stdout + zip_result.stderr).strip()[:120],
        )
        shutil.rmtree(root, ignore_errors=True)

    root = tempfile.mkdtemp(prefix="pornguard-build-check-")
    project = os.path.join(root, "guardian")
    os.makedirs(project, exist_ok=True)
    shutil.copy2(BUILD, os.path.join(project, "build.py"))
    shutil.copytree(EXT, os.path.join(project, "extension"))
    complete = run(project, "check", profile)
    check(f"complete temporary tree passes {profile} check", complete.returncode == 0, complete.stdout.strip()[-120:])
    shutil.rmtree(root, ignore_errors=True)

    print(f"\\nRESULT: {'PASS' if not failed else 'FAIL'} ({passed} PASS, {len(failed)} FAIL)")
    if failed:
        for name in failed:
            print(f" - {name}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
