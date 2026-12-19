"""Negative tests for build.py required-file validation.

Run from guardian/:

    python tools/build_required_files_test.py

It copies build.py and extension/ into a temporary folder, removes one required
file at a time, and checks that both `build.py check` and `build.py zip` refuse
the incomplete package. No real files are changed and no release ZIP is kept.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
BUILD = os.path.join(BASE, "build.py")

REQUIRED = [
    "manifest.json", "background.js", "content.js", "content.css", "popup.html",
    "popup.js", "options.html", "options.js", "blocked.html", "blocked.js",
    "onboarding.html", "onboarding.js", "settings.js", "shorts_settings.js", "activity.js",
    "ai_status.js", "rules.js", "policy.js",
    "domains.js", "psl_data.js", "keywords.js", "ai_config.js", "model_nudenet.js",
    "categories.json", "blocklist.txt", "blocklist-meta.json", "rules/adult.json",
    "offscreen.html", "offscreen.js", "engine.js", "icons/icon16.png",
]


def run(project: str, command: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PORNGUARD_PRIVATE_TESTING"] = "1"
    args = [sys.executable, os.path.join(project, "build.py"), command, "--profile", "private-testing"]
    return subprocess.run(
        args,
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )


def main() -> int:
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

    for required in REQUIRED:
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
        check_result = run(project, "check")
        zip_result = run(project, "zip")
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

    # Complete tree still passes check.
    root = tempfile.mkdtemp(prefix="pornguard-build-check-")
    project = os.path.join(root, "guardian")
    os.makedirs(project, exist_ok=True)
    shutil.copy2(BUILD, os.path.join(project, "build.py"))
    shutil.copytree(EXT, os.path.join(project, "extension"))
    complete = run(project, "check")
    check("complete temporary tree passes check", complete.returncode == 0, complete.stdout.strip()[-80:])
    shutil.rmtree(root, ignore_errors=True)

    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} ({passed} PASS, {len(failed)} FAIL)")
    if failed:
        for name in failed:
            print(f" - {name}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
