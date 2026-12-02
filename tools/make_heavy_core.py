"""Heavy core block texture, revision 3 - and the point where the agent's spec and
the actual pixel work diverge.

v1 tiled into a face. v2 broke the symmetry but replaced it with floating plates:
the brief drew the core at *icon* scale, 4x4 and 3x3, on a 16 px square. That is a
third of the face. A Minecraft block instead reads as one continuous surface whose
value range is narrow, with structure only a few pixels wide - deepslate spans five
close greys, and its ore fleck is 2-3 px.

So v3 keeps the agent's two good ideas (asymmetry, more than one core) and changes
what it got wrong:
  - the field is one dense metal with a 5-value band and a tiling grain, not patches
  - the cores shrink to 2x2 and 1x1 - a glint, not a lamp
  - faults are 1 px lines that wrap through the edges, so no edge is special
  - no bevel frames, no big rectangles

    python make_heavy_core.py --out <textures/block/heavy_core.png>
"""
import argparse
import os

import numpy as np
from PIL import Image

BG0 = (0x1E, 0x24, 0x30)
BG1 = (0x2A, 0x32, 0x42)
MID = (0x37, 0x42, 0x58)
LIT = (0x47, 0x55, 0x6E)
EDGE = (0x5E, 0x71, 0x8C)
DEEP = (0x14, 0x18, 0x22)
GLOW = (0x2A, 0x64, 0x78)
HOT = (0xC8, 0xF2, 0xF8)

N = 16
g = [[BG0] * N for _ in range(N)]


def put(x, y, c):
    g[y % N][x % N] = c


def build():
    # One continuous metal: a chunky grain with period 4, so every tile boundary
    # matches by construction. Five values, close together - that is what makes
    # the surface feel dense rather than patchy.
    def grain(x, y):
        # hash of the position inside an 8x8 cell: still periodic (so it tiles),
        # but without the diagonal banding a linear index produces
        # sample every 2x2 cell so the metal clumps like vanilla deepslate
        # instead of dithering per pixel; 16 % 8 == 0 keeps it tileable
        h = (x // 2 % 8) * 73856093 ^ (y // 2 % 8) * 19349663
        h ^= h >> 13
        return (h & 0xFFFF) % 100

    for y in range(N):
        for x in range(N):
            r = grain(x, y)
            if r < 34:
                g[y][x] = BG0
            elif r < 62:
                g[y][x] = BG1
            elif r < 82:
                g[y][x] = MID
            elif r < 93:
                g[y][x] = LIT
            else:
                g[y][x] = BG0

    # Sparse 1 px faults that wrap, so no face is "the one with the crack".
    for i in range(5):
        put(2 + i, 6 + i, DEEP)
    for i in range(4):
        put(11 - i, 3 + i, DEEP)
    for i in range(3):
        put(6 + i, 13 - i, DEEP)

    # A couple of lit 2 px bevels: pressure ridges, not plates.
    put(2, 9, EDGE); put(3, 9, EDGE)
    put(12, 12, EDGE); put(13, 12, EDGE)
    put(8, 1, EDGE)

    # Two cores, off centre, sized like a fleck of ore rather than a lamp.
    put(10, 5, GLOW); put(11, 5, GLOW)
    put(10, 6, GLOW)
    put(11, 5, HOT)
    put(4, 11, GLOW)
    put(5, 11, GLOW)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    a = ap.parse_args()

    build()
    arr = np.zeros((N, N, 4), dtype=np.uint8)
    for y in range(N):
        for x in range(N):
            r, gg, b = g[y][x]
            arr[y, x] = (r, gg, b, 255)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    Image.fromarray(arr, "RGBA").save(a.out)

    flat = arr.reshape(-1, 4)
    colours = {(int(p[0]), int(p[1]), int(p[2])) for p in flat}
    print(f"size {N}x{N}  opaque {int((arr[..., 3] == 255).sum())}/256  colours {len(colours)}")
    for name, c in (("GLOW", GLOW), ("HOT", HOT)):
        n = sum(1 for p in flat if (int(p[0]), int(p[1]), int(p[2])) == c)
        print(f"  {name} {n} px")

    if a.preview:
        big = Image.fromarray(arr, "RGBA").resize((N * 12, N * 12), Image.NEAREST)
        tile = Image.new("RGBA", (N * 36, N * 36))
        for ty in range(3):
            for tx in range(3):
                tile.paste(big, (tx * N * 12, ty * N * 12))
        tile.save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
