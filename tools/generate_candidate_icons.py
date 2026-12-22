"""Generate a simple, original geometric icon set for the single-source candidate.

No external image, font, brand mark, or third-party asset is loaded. This script
uses only the Python standard library and writes PNG files to the supplied
extension/icons directory.
"""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

SIZES = (16, 32, 48, 128)
SUPER = 3
NAVY = (14, 35, 56, 255)
CYAN = (53, 190, 207, 255)
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)


def _inside_polygon(x: float, y: float, points: tuple[tuple[float, float], ...]) -> bool:
    inside = False
    j = len(points) - 1
    for i, (xi, yi) in enumerate(points):
        xj, yj = points[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _distance_to_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length_sq))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _rounded_rect_contains(x: float, y: float, size: float, radius: float) -> bool:
    cx = min(max(x, radius), size - radius)
    cy = min(max(y, radius), size - radius)
    return (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2


def _hires_icon() -> list[list[tuple[int, int, int, int]]]:
    n = 128 * SUPER
    scale = SUPER
    shield = tuple((x * scale, y * scale) for x, y in (
        (64, 20), (101, 34), (96, 77), (64, 108), (32, 77), (27, 34)
    ))
    edges = tuple((shield[i], shield[(i + 1) % len(shield)]) for i in range(len(shield)))
    # Letter P built from straight geometric bars.
    bars = (
        (44, 42, 56, 86),  # stem
        (50, 42, 79, 54),  # top
        (68, 48, 80, 68),  # outer right
        (50, 61, 79, 73),  # middle
    )
    bars = tuple(tuple(v * scale for v in rect) for rect in bars)

    pixels: list[list[tuple[int, int, int, int]]] = []
    for yy in range(n):
        row = []
        for xx in range(n):
            x, y = xx + 0.5, yy + 0.5
            if not _rounded_rect_contains(x, y, n, 21 * scale):
                row.append(TRANSPARENT)
                continue
            color = NAVY
            if _inside_polygon(x, y, shield):
                color = CYAN
            if any(_distance_to_segment(x, y, ax, ay, bx, by) <= 2.1 * scale
                   for (ax, ay), (bx, by) in edges):
                color = WHITE
            if any(x1 <= x <= x2 and y1 <= y <= y2 for x1, y1, x2, y2 in bars):
                color = WHITE
            row.append(color)
        pixels.append(row)
    return pixels


def _downsample(src: list[list[tuple[int, int, int, int]]], target: int) -> list[list[tuple[int, int, int, int]]]:
    src_n = len(src)
    step = src_n // target
    out = []
    for y in range(target):
        row = []
        for x in range(target):
            samples = [src[y * step + dy][x * step + dx]
                       for dy in range(step) for dx in range(step)]
            rgba = tuple(sum(p[k] for p in samples) // len(samples) for k in range(4))
            row.append(rgba)
        out.append(row)
    return out


def _png_chunk(kind: bytes, data: bytes) -> bytes:
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _write_png(path: Path, pixels: list[list[tuple[int, int, int, int]]]) -> None:
    height, width = len(pixels), len(pixels[0])
    raw = bytearray()
    for row in pixels:
        raw.append(0)  # PNG filter: None
        for pixel in row:
            raw.extend(pixel)
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", header)
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def generate_icons(output_dir: str | Path) -> list[dict]:
    out = Path(output_dir)
    base = _hires_icon()
    written = []
    for size in SIZES:
        path = out / f"icon{size}.png"
        _write_png(path, _downsample(base, size))
        data = path.read_bytes()
        import hashlib
        written.append({
            "path": f"icons/icon{size}.png",
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "dimensions": [size, size],
        })
    return written


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir")
    args = parser.parse_args()
    for item in generate_icons(args.output_dir):
        print(f"{item['path']} {item['size']} bytes {item['sha256']}")
