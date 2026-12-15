"""Guardian local service.

Runs on 127.0.0.1 only. The browser extension sends images and video frames
here, and gets back a verdict: explicit, suggestive or safe.

Start it with:  python server.py
"""

from __future__ import annotations

import argparse
import io
import os
import threading
import time

import requests
from flask import Flask, abort, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from detector import SENSITIVITY, detector, skin_ratio

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BLOCKLIST_PATH = os.path.join(BASE_DIR, "blocklist.txt")
DEMO_DIR = os.path.join(BASE_DIR, "demo")

MAX_IMAGE_BYTES = 12 * 1024 * 1024
VERSION = "0.1.0"

app = Flask(__name__)

_stats_lock = threading.Lock()
_stats = {"scanned": 0, "explicit": 0, "suggestive": 0, "safe": 0, "started": time.time()}


def load_blocklist() -> list[str]:
    domains: list[str] = []
    if not os.path.exists(BLOCKLIST_PATH):
        return domains
    with open(BLOCKLIST_PATH, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip().lower()
            if not line or line.startswith("#"):
                continue
            domains.append(line)
    return domains


BLOCKLIST = load_blocklist()


@app.errorhandler(HTTPException)
def handle_http_error(err):
    return jsonify({"error": err.description, "status": err.code}), err.code


@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Max-Age"] = "600"
    return response


@app.route("/health", methods=["GET", "OPTIONS"])
def health():
    if request.method == "OPTIONS":
        return ("", 204)
    return jsonify(
        {
            "ok": True,
            "version": VERSION,
            "model": "nudenet-320n",
            "blocklist_size": len(BLOCKLIST),
            "sensitivity_levels": list(SENSITIVITY.keys()),
            "uptime_s": round(time.time() - _stats["started"], 1),
        }
    )


@app.route("/blocklist", methods=["GET", "OPTIONS"])
def blocklist():
    if request.method == "OPTIONS":
        return ("", 204)
    return jsonify({"count": len(BLOCKLIST), "domains": BLOCKLIST})


@app.route("/stats", methods=["GET", "OPTIONS"])
def stats():
    if request.method == "OPTIONS":
        return ("", 204)
    with _stats_lock:
        data = dict(_stats)
    data["uptime_s"] = round(time.time() - data.pop("started"), 1)
    return jsonify(data)


@app.route("/classify", methods=["POST", "OPTIONS"])
def classify():
    if request.method == "OPTIONS":
        return ("", 204)

    sensitivity = request.args.get("sensitivity", "medium")
    if sensitivity not in SENSITIVITY:
        sensitivity = "medium"

    image_bytes, source = _read_image_bytes()
    if not image_bytes:
        return jsonify({"error": "empty image"}), 400
    if len(image_bytes) > MAX_IMAGE_BYTES:
        return jsonify({"error": "image too large"}), 413

    result = detector.classify(image_bytes, sensitivity)
    result["skin_ratio"] = skin_ratio(image_bytes)
    result["source"] = source

    with _stats_lock:
        _stats["scanned"] += 1
        _stats[result["verdict"]] += 1

    return jsonify(result)


def _read_image_bytes():
    """Accept raw bytes, a multipart file, or JSON with an image URL.

    Returns (image_bytes, source). Raises an HTTP error on bad input.
    """
    ctype = (request.content_type or "").lower()

    if ctype.startswith("multipart/form-data"):
        file = request.files.get("image")
        if file is None:
            abort(400, "no image field")
        return file.read(), "upload"

    if ctype.startswith("application/json"):
        payload = request.get_json(silent=True) or {}
        url = payload.get("url")
        if not url:
            abort(400, "no url")
        try:
            resp = requests.get(
                url,
                timeout=10,
                stream=True,
                headers={"User-Agent": "Mozilla/5.0 Guardian/0.1"},
            )
            resp.raise_for_status()
            content = resp.raw.read(MAX_IMAGE_BYTES + 1, decode_content=True)
        except Exception as exc:  # noqa: BLE001
            abort(502, f"download failed: {exc}")
        return content, url

    # Anything else: treat the body as the image itself.
    return request.get_data(cache=False), "body"


@app.route("/", methods=["GET"])
def index():
    return jsonify(
        {
            "name": "Guardian detector",
            "version": VERSION,
            "endpoints": ["/health", "/classify", "/blocklist", "/stats", "/demo/"],
        }
    )


@app.route("/demo/", methods=["GET"])
@app.route("/demo/<path:name>", methods=["GET"])
def demo(name: str = "index.html"):
    return send_from_directory(DEMO_DIR, name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Guardian local detector")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    print(f"Guardian {VERSION}")
    print(f"  blocklist : {len(BLOCKLIST)} domains")
    print("  loading model ...", flush=True)
    detector.model  # warm up so the first request is fast
    print(f"  model     : ready")
    print(f"  listening : http://{args.host}:{args.port}")
    print(f"  test page : http://{args.host}:{args.port}/demo/")
    app.run(host=args.host, port=args.port, threaded=True, debug=False)


if __name__ == "__main__":
    main()
