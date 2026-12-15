"""Guardian proxy - optional device-wide domain blocker.

This is a small HTTP proxy. It refuses connections to domains in blocklist.txt.
Browsers and apps that use the Windows system proxy will then be blocked too,
not only Chrome.

It cannot read HTTPS content, so it blocks whole sites by name. Image and video
scanning still happens in the browser extension.

Start it:  python proxy.py
Then set the Windows proxy to 127.0.0.1:8080 (Settings > Network > Proxy).
"""

from __future__ import annotations

import argparse
import os
import select
import socket
import socketserver
import sys
from urllib.parse import urlsplit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BLOCKLIST_PATH = os.path.join(BASE_DIR, "blocklist.txt")

BLOCKED_PAGE = b"""HTTP/1.1 403 Forbidden
Content-Type: text/html; charset=utf-8
Content-Length: 178
Connection: close

<!doctype html><title>Blocked</title>
<body style="font-family:system-ui;padding:40px">
<h2>Blocked by Guardian</h2>
<p>This site is on the blocklist.</p>
</body>"""


def load_blocklist() -> set[str]:
    domains: set[str] = set()
    if not os.path.exists(BLOCKLIST_PATH):
        return domains
    with open(BLOCKLIST_PATH, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip().lower()
            if line and not line.startswith("#"):
                domains.add(line)
    return domains


BLOCKED = load_blocklist()


def is_blocked(host: str) -> bool:
    host = (host or "").split(":")[0].strip(".").lower()
    if not host:
        return False
    if host in BLOCKED:
        return True
    return any(host.endswith("." + domain) for domain in BLOCKED)


class ProxyHandler(socketserver.StreamRequestHandler):
    timeout = 30

    def handle(self) -> None:
        try:
            request_line = self.rfile.readline(65536).decode("latin-1").strip()
            if not request_line:
                return
            parts = request_line.split()
            if len(parts) < 3:
                return
            method, target = parts[0], parts[1]

            headers: list[str] = []
            host_header = ""
            while True:
                line = self.rfile.readline(65536).decode("latin-1")
                if line in ("\r\n", "\n", ""):
                    break
                headers.append(line.rstrip("\r\n"))
                if line.lower().startswith("host:"):
                    host_header = line.split(":", 1)[1].strip()

            if method.upper() == "CONNECT":
                host, _, port = target.partition(":")
                port = int(port or 443)
                if is_blocked(host):
                    self._deny(host)
                    return
                self._tunnel(host, port)
                return

            url = urlsplit(target)
            host = url.hostname or host_header
            port = url.port or 80
            if is_blocked(host):
                self._deny(host)
                return
            self._forward(host, port, request_line, headers)

        except (socket.timeout, ConnectionError, OSError):
            return

    # ------------------------------------------------------------- helpers

    def _deny(self, host: str) -> None:
        print(f"  BLOCK  {host}", flush=True)
        try:
            self.wfile.write(BLOCKED_PAGE)
        except OSError:
            pass

    def _tunnel(self, host: str, port: int) -> None:
        try:
            upstream = socket.create_connection((host, port), timeout=15)
        except OSError:
            self.wfile.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            return
        self.wfile.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        self.wfile.flush()
        self._relay(self.connection, upstream)

    def _forward(self, host: str, port: int, request_line: str, headers: list[str]) -> None:
        try:
            upstream = socket.create_connection((host, port), timeout=15)
        except OSError:
            self.wfile.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            return
        # Send the request in origin form, as a normal web server expects.
        path = request_line.split()[1]
        path = urlsplit(path).path or "/"
        if urlsplit(request_line.split()[1]).query:
            path += "?" + urlsplit(request_line.split()[1]).query
        out = [f"{request_line.split()[0]} {path} {request_line.split()[2]}"]
        out += [h for h in headers if not h.lower().startswith("proxy-")]
        upstream.sendall(("\r\n".join(out) + "\r\n\r\n").encode("latin-1"))
        self._relay(self.connection, upstream)

    def _relay(self, client: socket.socket, upstream: socket.socket) -> None:
        sockets = [client, upstream]
        try:
            while True:
                readable, _, errored = select.select(sockets, [], sockets, 30)
                if errored or not readable:
                    break
                for sock in readable:
                    data = sock.recv(65536)
                    if not data:
                        return
                    (upstream if sock is client else client).sendall(data)
        except OSError:
            return
        finally:
            upstream.close()


class ThreadedProxy(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Guardian domain-blocking proxy")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    print(f"Guardian proxy on http://{args.host}:{args.port}")
    print(f"  {len(BLOCKED)} domains blocked")
    print("  Set the Windows system proxy to this address to block apps too.")
    print("  Press Ctrl+C to stop.\n", flush=True)

    try:
        with ThreadedProxy((args.host, args.port), ProxyHandler) as server:
            server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    except OSError as exc:
        print(f"Cannot start proxy: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
