#!/usr/bin/env python3
"""Draw the toolbar icons for obs-browser-ext. Stdlib only."""

import struct
import zlib
from pathlib import Path

BG = (30, 27, 46, 255)        # deep obsidian purple
FACET = (168, 85, 247, 255)   # bright violet
HIGHLIGHT = (233, 213, 255, 255)
CLEAR = (0, 0, 0, 0)


def chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def write_png(path: Path, size: int, pixels: list[tuple[int, int, int, int]]) -> None:
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            row.extend(pixels[y * size + x])
        rows.append(bytes(row))
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def rounded(size: int) -> list[tuple[int, int, int, int]]:
    radius = max(2, round(size * 0.22))
    pixels: list[tuple[int, int, int, int]] = []
    for y in range(size):
        for x in range(size):
            dx = 0 if radius <= x < size - radius else (radius - x if x < radius else x - (size - 1 - radius))
            dy = 0 if radius <= y < size - radius else (radius - y if y < radius else y - (size - 1 - radius))
            inside = dx * dx + dy * dy <= radius * radius
            pixels.append(BG if inside else CLEAR)
    return pixels


def draw(size: int) -> list[tuple[int, int, int, int]]:
    pixels = rounded(size)
    cx = (size - 1) / 2.0
    cy = (size - 1) / 2.0
    rx = size * 0.28
    ry = size * 0.34
    for y in range(size):
        for x in range(size):
            # Diamond crystal silhouette
            if abs(x - cx) / rx + abs(y - cy) / ry <= 1.0:
                pixels[y * size + x] = HIGHLIGHT if x < cx else FACET
    return pixels


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "shared" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for size in (16, 32, 48, 128):
        write_png(out / f"icon{size}.png", size, draw(size))


if __name__ == "__main__":
    main()
