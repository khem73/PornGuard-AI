#!/usr/bin/env python3
"""Deterministic tests for build.py secure download redirect handling."""

import hashlib
import io
import os
import socket
import sys
import tempfile
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build  # noqa: E402


class FakeResponse:
    def __init__(self, status=200, headers=None, body=b"payload"):
        self.status = status
        self.code = status
        self.headers = headers or {}
        self._body = io.BytesIO(body)
        self.closed = False

    def read(self, size=-1):
        return self._body.read(size)

    def close(self):
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


class FakeOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def open(self, request, timeout=None):
        self.calls.append(request.full_url)
        if not self.responses:
            raise AssertionError("no queued response")
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def make_opener_factory(responses):
    opener = FakeOpener(responses)

    def factory():
        return opener

    return factory, opener


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def test_direct_success(tmp_path):
    body = b"direct payload"
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "direct.bin"
    build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body
    assert opener.calls == ["https://huggingface.co/model.bin"]


def test_same_host_301(tmp_path):
    body = b"redirected"
    factory, opener = make_opener_factory([
        FakeResponse(301, headers={"Location": "/final.bin"}),
        FakeResponse(200, body=body),
    ])
    build._build_opener = factory
    dest = tmp_path / "same301.bin"
    build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body
    assert opener.calls == [
        "https://huggingface.co/start.bin",
        "https://huggingface.co/final.bin",
    ]


def test_same_host_302(tmp_path):
    body = b"redirected302"
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "/final.bin"}),
        FakeResponse(200, body=body),
    ])
    build._build_opener = factory
    dest = tmp_path / "same302.bin"
    build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body


def test_approved_cross_host(tmp_path):
    body = b"cross"
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "https://us.aws.cdn.hf.co/model.bin"}),
        FakeResponse(200, body=body),
    ])
    build._build_opener = factory
    dest = tmp_path / "cross.bin"
    build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(body), len(body))
    assert opener.calls == [
        "https://huggingface.co/start.bin",
        "https://us.aws.cdn.hf.co/model.bin",
    ]


def test_relative_location(tmp_path):
    body = b"relative"
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "nested/final.bin"}),
        FakeResponse(200, body=body),
    ])
    build._build_opener = factory
    dest = tmp_path / "relative.bin"
    build.download("https://huggingface.co/dir/start.bin", str(dest), sha256_bytes(body), len(body))
    assert opener.calls[1] == "https://huggingface.co/dir/nested/final.bin"


def test_multiple_redirects(tmp_path):
    body = b"multi"
    factory, opener = make_opener_factory([
        FakeResponse(301, headers={"Location": "/r1"}),
        FakeResponse(302, headers={"Location": "/r2"}),
        FakeResponse(303, headers={"Location": "/r3"}),
        FakeResponse(200, body=body),
    ])
    build._build_opener = factory
    dest = tmp_path / "multi.bin"
    build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(body), len(body))
    assert len(opener.calls) == 4


def test_redirect_loop(tmp_path):
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "/b"}),
        FakeResponse(302, headers={"Location": "/a"}),
    ])
    build._build_opener = factory
    dest = tmp_path / "loop.bin"
    try:
        build.download("https://huggingface.co/a", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "loop" in str(exc).lower()
    else:
        raise AssertionError("redirect loop was not rejected")
    assert len(opener.calls) == 2
    assert not dest.exists()


def test_redirect_count_exceeded(tmp_path):
    responses = [FakeResponse(302, headers={"Location": f"/r{i}"}) for i in range(6)]
    factory, opener = make_opener_factory(responses)
    build._build_opener = factory
    dest = tmp_path / "too-many.bin"
    try:
        build.download("https://huggingface.co/start", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "too many" in str(exc).lower()
    else:
        raise AssertionError("redirect limit was not enforced")
    assert len(opener.calls) == 6


def test_unapproved_destination_not_contacted(tmp_path):
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "https://evil.example/model.bin"}),
    ])
    build._build_opener = factory
    dest = tmp_path / "unapproved.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "not permitted" in str(exc).lower()
    else:
        raise AssertionError("unapproved destination was accepted")
    assert opener.calls == ["https://huggingface.co/start.bin"]


def test_http_downgrade(tmp_path):
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "http://huggingface.co/model.bin"}),
    ])
    build._build_opener = factory
    dest = tmp_path / "downgrade.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "https" in str(exc).lower()
    else:
        raise AssertionError("HTTP downgrade was accepted")
    assert len(opener.calls) == 1


def test_unsupported_scheme(tmp_path):
    factory, opener = make_opener_factory([])
    build._build_opener = factory
    dest = tmp_path / "scheme.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except Exception:
        pass
    # Redirect to an unsupported scheme must be rejected before a second request.
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "ftp://huggingface.co/model.bin"}),
    ])
    build._build_opener = factory
    dest = tmp_path / "scheme2.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "https" in str(exc).lower() or "scheme" in str(exc).lower()
    else:
        raise AssertionError("unsupported scheme was accepted")
    assert len(opener.calls) == 1


def test_credential_url(tmp_path):
    factory, opener = make_opener_factory([])
    build._build_opener = factory
    dest = tmp_path / "creds.bin"
    try:
        build.download("https://user:pass@huggingface.co/model.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "credential" in str(exc).lower()
    else:
        raise AssertionError("credential URL was accepted")
    assert opener.calls == []


def test_invalid_port(tmp_path):
    factory, opener = make_opener_factory([
        FakeResponse(302, headers={"Location": "https://huggingface.co:8443/model.bin"}),
    ])
    build._build_opener = factory
    dest = tmp_path / "port.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "port" in str(exc).lower()
    else:
        raise AssertionError("invalid port was accepted")
    assert len(opener.calls) == 1


def test_missing_location(tmp_path):
    factory, opener = make_opener_factory([FakeResponse(302, headers={})])
    build._build_opener = factory
    dest = tmp_path / "noloc.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "location" in str(exc).lower()
    else:
        raise AssertionError("missing Location was accepted")
    assert len(opener.calls) == 1


def test_invalid_status(tmp_path):
    factory, opener = make_opener_factory([FakeResponse(404, body=b"missing")])
    build._build_opener = factory
    dest = tmp_path / "status.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except ValueError as exc:
        assert "status" in str(exc).lower() or "404" in str(exc)
    else:
        raise AssertionError("invalid status was accepted")
    assert len(opener.calls) == 1
    assert not dest.exists()


def test_timeout(tmp_path):
    factory, opener = make_opener_factory([socket.timeout("timed out")])
    build._build_opener = factory
    dest = tmp_path / "timeout.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"x"), 1)
    except Exception as exc:
        assert "tim" in str(exc).lower() or isinstance(exc, socket.timeout)
    else:
        raise AssertionError("timeout did not fail")
    assert len(opener.calls) == 1
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


def test_incorrect_hash(tmp_path):
    body = b"wrong"
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "hash.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"right"), len(body))
    except ValueError as exc:
        assert "sha" in str(exc).lower() or "hash" in str(exc).lower()
    else:
        raise AssertionError("incorrect hash was accepted")
    assert not dest.exists()
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


def test_incorrect_size(tmp_path):
    body = b"wrong-size"
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "size.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(body), len(body) + 1)
    except ValueError as exc:
        assert "size" in str(exc).lower()
    else:
        raise AssertionError("incorrect size was accepted")
    assert not dest.exists()


def test_temp_cleanup(tmp_path):
    factory, opener = make_opener_factory([FakeResponse(200, body=b"bad")])
    build._build_opener = factory
    dest = tmp_path / "cleanup.bin"
    try:
        build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(b"good"), 3)
    except ValueError:
        pass
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


def test_existing_cache_wrong_hash(tmp_path):
    body = b"correct"
    dest = tmp_path / "cache.bin"
    dest.write_bytes(b"wrong cache")
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    build.download("https://huggingface.co/start.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body
    assert opener.calls == ["https://huggingface.co/start.bin"]


def test_existing_cache_valid_not_downloaded(tmp_path):
    body = b"cached"
    dest = tmp_path / "valid.bin"
    dest.write_bytes(body)
    digest = sha256_bytes(body)
    factory, opener = make_opener_factory([])
    build._build_opener = factory
    build.download("https://huggingface.co/start.bin", str(dest), digest, len(body))
    assert opener.calls == []


def test_exact_expected_size(tmp_path):
    body = b"exact-size-payload"
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "exact.bin"
    build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body


def test_response_exceeding_expected_size(tmp_path):
    body = b"x" * 10
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "too-big.bin"
    try:
        build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(body[:5]), 5)
    except ValueError as exc:
        assert "size" in str(exc).lower() or "exceed" in str(exc).lower()
    else:
        raise AssertionError("oversized response was accepted")
    assert not dest.exists()
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


def test_missing_content_length(tmp_path):
    body = b"no-cl"
    factory, opener = make_opener_factory([FakeResponse(200, headers={}, body=body)])
    build._build_opener = factory
    dest = tmp_path / "nocl.bin"
    build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body


def test_misleading_content_length(tmp_path):
    body = b"misleading-cl"
    factory, opener = make_opener_factory([FakeResponse(200, headers={"Content-Length": "1"}, body=body)])
    build._build_opener = factory
    dest = tmp_path / "miscl.bin"
    build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(body), len(body))
    assert dest.read_bytes() == body


def test_truncated_response(tmp_path):
    body = b"short"
    factory, opener = make_opener_factory([FakeResponse(200, headers={"Content-Length": "10"}, body=body)])
    build._build_opener = factory
    dest = tmp_path / "trunc.bin"
    try:
        build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(b"longer-payload"), 10)
    except ValueError as exc:
        assert "size" in str(exc).lower()
    else:
        raise AssertionError("truncated response was accepted")
    assert not dest.exists()
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


def test_oversized_interrupted_before_full_body(tmp_path):
    body = b"y" * 1000
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "interrupted.bin"
    try:
        build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(body), 10)
    except ValueError as exc:
        assert "size" in str(exc).lower() or "exceed" in str(exc).lower()
    else:
        raise AssertionError("oversized response was accepted")
    assert not dest.exists()
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


def test_existing_destination_intact_after_failure(tmp_path):
    body = b"new-bad-data"
    dest = tmp_path / "existing.bin"
    original = b"original-keep"
    dest.write_bytes(original)
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    try:
        build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(b"expected"), len(body))
    except ValueError:
        pass
    else:
        raise AssertionError("expected failure did not occur")
    assert dest.read_bytes() == original


def test_no_temp_residue_after_failure(tmp_path):
    body = b"bad"
    factory, opener = make_opener_factory([FakeResponse(200, body=body)])
    build._build_opener = factory
    dest = tmp_path / "residue.bin"
    try:
        build.download("https://huggingface.co/model.bin", str(dest), sha256_bytes(b"good"), 3)
    except ValueError:
        pass
    assert not any(p.name.endswith(".part") for p in tmp_path.iterdir())


if __name__ == "__main__":
    # Minimal runner for environments without pytest.
    import tempfile as _tempfile

    tests = [obj for name, obj in globals().items() if name.startswith("test_") and callable(obj)]
    failures = 0
    for test in tests:
        try:
            with _tempfile.TemporaryDirectory() as td:
                test(__import__("pathlib").Path(td))
            print(f"PASS {test.__name__}")
        except Exception as exc:
            failures += 1
            print(f"FAIL {test.__name__}: {exc}")
    raise SystemExit(1 if failures else 0)
PY