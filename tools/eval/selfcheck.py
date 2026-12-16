"""Guards for the v0.15 evaluation harness.

Checks:
  * data path outside the repository is enforced;
  * delete only removes a folder with the harness marker;
  * synthetic fixtures are deterministic and stay under 20 MB;
  * no fixture file is tracked by Git;
  * evaluation maths and one model inference work with sockets blocked;
  * a report cannot contain file names, paths or image data;
  * the shipped v0.14.1 package, model and thresholds are unchanged;
  * no tools/eval file enters the extension ZIP.

Run from the guardian folder:

    python tools/eval/selfcheck.py
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import zipfile

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
for path in (HERE, TOOLS, BASE):
    if path not in sys.path:
        sys.path.insert(0, path)

import browser_preprocess as bp  # noqa: E402
import dataset  # noqa: E402
import make_synthetic as synthetic  # noqa: E402
import metrics  # noqa: E402
import report  # noqa: E402

MODEL = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
POLICY = os.path.join(BASE, "extension", "policy.js")
ZIP_0141 = os.path.join(BASE, "dist", "pornguard-ai-0.14.1.zip")
MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
ZIP_SHA = "e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d"

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    print(f"{'PASS' if condition else 'FAIL'} {name}{' - ' + detail if detail else ''}")
    if not condition:
        failures.append(name)


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def guard_paths() -> None:
    for bad in (
        dataset.REPO_ROOT,
        os.path.join(BASE, "dist", "eval-data"),
        os.path.join(BASE, "tools", "eval", "fixtures"),
    ):
        try:
            dataset.require_outside_repo(bad)
            check(f"repo path refused: {os.path.relpath(bad, BASE)}", False)
        except dataset.DatasetGuardError:
            check(f"repo path refused: {os.path.relpath(bad, BASE)}", True)

    tmp = tempfile.mkdtemp(prefix="pornguard-selfcheck-path-")
    try:
        ok = dataset.require_outside_repo(tmp) == os.path.realpath(tmp)
        check("outside temp path accepted", ok)
        dataset.write_marker(tmp)
    finally:
        pass
    dataset.delete_fixture_dir(tmp)
    check("marked folder deleted", not os.path.exists(tmp))

    plain = tempfile.mkdtemp(prefix="pornguard-selfcheck-plain-")
    refused = False
    try:
        dataset.delete_fixture_dir(plain)
    except dataset.DatasetGuardError:
        refused = True
    check("unmarked folder is not deleted", refused and os.path.isdir(plain))
    os.rmdir(plain)


def guard_fixtures() -> None:
    first = tempfile.mkdtemp(prefix="pornguard-selfcheck-fx1-")
    second = tempfile.mkdtemp(prefix="pornguard-selfcheck-fx2-")
    try:
        m1 = synthetic.generate(first, seed=synthetic.SEED)
        m2 = synthetic.generate(second, seed=synthetic.SEED)
        m1["_dir"], m2["_dir"] = first, second
        check("120 fixtures generated", m1["count"] == 120, str(m1["count"]))
        check("fixtures under 20 MB", m1["total_bytes"] < 20 * 1024 * 1024, f"{m1['total_bytes']} bytes")
        check("same seed gives byte-identical fixtures", synthetic.digest(m1) == synthetic.digest(m2))
        loaded = dataset.load_manifest(first)
        groups = sorted({item["group"] for item in loaded["items"]})
        check("all expected labels are safe", all(item["expected"] == "safe" for item in loaded["items"]))
        check("group count is complete", len(groups) == len(dataset.ALLOWED_GROUPS), ",".join(groups))
        check("no fixture file looks tracked", dataset.tracked_eval_data() == [])
    finally:
        for folder in (first, second):
            if os.path.exists(folder):
                dataset.delete_fixture_dir(folder)


def guard_no_network() -> None:
    """Run preprocessing, inference and metrics while sockets are blocked."""
    import onnxruntime

    tmp = tempfile.mkdtemp(prefix="pornguard-selfcheck-net-")
    image_path = os.path.join(tmp, "tiny.png")
    try:
        rng = np.random.RandomState(7)
        img = rng.randint(0, 256, (64, 64, 3), dtype=np.uint8)
        cv2.imwrite(image_path, img)
        session = onnxruntime.InferenceSession(MODEL)
        input_name = session.get_inputs()[0].name

        original = (socket.socket, socket.create_connection, socket.getaddrinfo)

        def blocked(*_args, **_kwargs):
            raise OSError("network is blocked by selfcheck")

        socket.socket = blocked  # type: ignore[assignment]
        socket.create_connection = blocked  # type: ignore[assignment]
        socket.getaddrinfo = blocked  # type: ignore[assignment]
        ok = False
        try:
            tensor, width, height = bp.browser_preprocess(image_path)
            session.run(None, {input_name: tensor})
            metrics.aggregate_negative([], "low", 3)
            ok = True
        finally:
            socket.socket, socket.create_connection, socket.getaddrinfo = original
        check("preprocess + inference + metrics run with sockets blocked", ok)
    finally:
        for name in os.listdir(tmp):
            os.remove(os.path.join(tmp, name))
        os.rmdir(tmp)


def guard_report() -> None:
    bad = {"file": "images/0001.png"}
    check("report guard catches file key", len(report.check_aggregate_only(bad)) > 0)
    clean = {
        "schema": "pornguard-eval-report/1",
        "track": "A",
        "items": 120,
        "sensitivity_results": {"low": {"fpr": 0.0}},
    }
    check("aggregate report passes guard", report.check_aggregate_only(clean) == [])


def guard_release() -> None:
    check("model SHA-256 unchanged", sha256_file(MODEL) == MODEL_SHA)
    if os.path.exists(ZIP_0141):
        check("v0.14.1 ZIP SHA-256 unchanged", sha256_file(ZIP_0141) == ZIP_SHA)
        with zipfile.ZipFile(ZIP_0141) as zf:
            names = zf.namelist()
        check("v0.14.1 ZIP still has 30 files", len(names) == 30, str(len(names)))
        check(
            "no eval file in v0.14.1 ZIP",
            not any("tools/" in name or "eval" in name.lower() for name in names),
        )

    # No evaluation file inside extension/ either.
    eval_like = []
    for root, _dirs, files in os.walk(os.path.join(BASE, "extension")):
        for name in files:
            if name.startswith("eval") or "perf_probe" in name:
                eval_like.append(name)
    check("no eval file in extension/", not eval_like, ",".join(eval_like))

    # Thresholds in policy.js must match the evaluation table.
    text = open(POLICY, encoding="utf-8").read()
    for sensitivity, (explicit, suggestive) in metrics.THRESHOLDS.items():
        pattern = rf"{sensitivity}:\s*\[\s*({re.escape(str(explicit))}|{re.escape(str(explicit).rstrip('0').rstrip('.'))})\s*,\s*({re.escape(str(suggestive))})\s*\]"
        match = re.search(pattern, text)
        check(f"policy.js threshold {sensitivity} matches metrics.py", bool(match), str((explicit, suggestive)))

    proc = subprocess.run(
        [sys.executable, os.path.join(BASE, "build.py"), "check"],
        cwd=BASE,
        capture_output=True,
        text=True,
        check=False,
    )
    check("build.py check passes", proc.returncode == 0 and "OK:" in proc.stdout)
    check("version is still 0.14.1", "version:      0.14.1" in proc.stdout)


def main() -> int:
    guard_paths()
    guard_fixtures()
    guard_no_network()
    guard_report()
    guard_release()
    print()
    if failures:
        print(f"FAIL: {len(failures)} check(s) failed: {', '.join(failures)}")
        return 1
    print("OK: all evaluation guards passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
