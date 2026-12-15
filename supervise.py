"""Guardian watchdog.

Keeps the detector running. It starts server.py, restarts it when it stops,
and writes a log file. Start it with pythonw.exe so no console window shows.

Usage (from this folder):
    pythonw supervise.py
    pythonw supervise.py --port 8765

The log is guardian/logs/guardian.log.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime

import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_PATH = os.path.join(LOG_DIR, "guardian.log")
SERVER = os.path.join(BASE_DIR, "server.py")
MAX_LOG_BYTES = 2 * 1024 * 1024


def log(message: str) -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > MAX_LOG_BYTES:
            os.replace(LOG_PATH, LOG_PATH + ".1")
    except OSError:
        pass
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        fh.write(f"{stamp}  {message}\n")


def healthy(port: int) -> bool:
    try:
        resp = requests.get(f"http://127.0.0.1:{port}/health", timeout=2)
        return resp.status_code == 200 and resp.json().get("ok") is True
    except Exception:  # noqa: BLE001 - any failure means "not ready"
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Guardian watchdog")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    log(f"watchdog start (python {sys.version.split()[0]}, port {args.port})")

    child: subprocess.Popen | None = None
    delay = 3

    try:
        while True:
            if child is None and healthy(args.port):
                log("detector already answers on this port; standing by")
                time.sleep(30)
                continue

            started = time.time()
            with open(LOG_PATH, "a", encoding="utf-8") as out:
                child = subprocess.Popen(
                    [sys.executable, "-u", SERVER, "--port", str(args.port)],
                    cwd=BASE_DIR,
                    stdout=out,
                    stderr=subprocess.STDOUT,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            log(f"detector started (pid {child.pid})")
            code = child.wait()
            child = None

            alive = time.time() - started
            log(f"detector stopped (exit {code}) after {alive:.0f}s")
            if alive > 60:
                delay = 3
            time.sleep(delay)
            delay = min(delay * 2, 60)
    except KeyboardInterrupt:
        log("watchdog stopped by user")
        if child is not None:
            child.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
