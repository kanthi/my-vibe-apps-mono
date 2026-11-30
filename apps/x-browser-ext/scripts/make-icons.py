#!/usr/bin/env python3
"""Draw the toolbar icons for x-browser-ext. Stdlib only."""

import struct
import zlib
from pathlib import Path

BG = (17, 24, 39, 255)      # deep slate
ACCENT = (56, 189, 248, 255) # sky blue
WHITE = (248, 250, 252, 255)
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


def draw_line(pixels: list, size: int, x0: float, y0: float, x1: float, y1: float, thickness: float, color) -> None:
    dx = x1 - x0
    dy = y1 - y0
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return
    half = thickness / 2.0
    for y in range(size):
        for x in range(size):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / len_sq))
            px = x0 + t * dx
            py = y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= half * half:
                pixels[y * size + x] = color


def draw(size: int) -> list[tuple[int, int, int, int]]:
    pixels = rounded(size)
    pad = size * 0.26
    thick = max(1.8, size * 0.12)
    # Stylized X with sky-blue accent bar on bottom-right
    draw_line(pixels, size, pad, pad, size - pad, size - pad, thick, WHITE)
    draw_line(pixels, size, size - pad, pad, pad, size - pad, thick, ACCENT)
    return pixels


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "shared" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for size in (16, 32, 48, 128):
        write_png(out / f"icon{size}.png", size, draw(size))


if __name__ == "__main__":
    main()
