"""Serve the Guardian demo pages with the right file types.

Windows tells Python that a `.mjs` file is `text/plain`, and the browser then
refuses to load it as a module. This server sets the type by hand.

Start it with:  python tools/serve_demo.py
Then open:      http://127.0.0.1:8771/demo/live.html
"""

from __future__ import annotations

import argparse
import http.server
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".mjs": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".json": "application/json",
        ".wasm": "application/wasm",
        ".onnx": "application/octet-stream",
        ".jpg": "image/jpeg",
        ".png": "image/png",
        ".txt": "text/plain; charset=utf-8",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Guardian demo server")
    parser.add_argument("--port", type=int, default=8771)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    handler = lambda *a, **kw: Handler(*a, directory=BASE_DIR, **kw)  # noqa: E731
    with http.server.ThreadingHTTPServer((args.host, args.port), handler) as httpd:
        print(f"Guardian demo: http://{args.host}:{args.port}/demo/live.html", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
