"""Shield face texture, 16x16, drawn to the same vanilla measurements as the rest.

There is no vanilla shield *item* texture to derive from - vanilla shields are drawn
by a block-entity renderer from a banner sheet - so this one is drawn directly,
targeting the numbers measured off vanilla items: 16x16, under 10 colours, a dark
but not black rim, and a silhouette that reaches the edges so the 3D elements have
something to show on every face.

    python make_shield_face.py --out <textures/item/heavy_shield.png>
"""
import argparse
import os

import numpy as np
from PIL import Image

DARK = (0x1B, 0x20, 0x2A)
STEEL_D = (0x2E, 0x36, 0x46)
STEEL = (0x44, 0x50, 0x66)
STEEL_L = (0x5E, 0x71, 0x8C)
BOSS_D = (0x22, 0x28, 0x34)
BOSS = (0x50, 0x5E, 0x74)
BOSS_L = (0x8B, 0x9E, 0xB8)

N = 16
g = [[DARK] * N for _ in range(N)]


def put(x, y, c):
    if 0 <= x < N and 0 <= y < N:
        g[y][x] = c


def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, c)


def build():
    # the plate: wide at the top, tapering to a point, rim one pixel darker
    rows = {
        2: (4, 11), 3: (3, 12), 4: (2, 13), 5: (2, 13), 6: (2, 13),
        7: (2, 13), 8: (3, 12), 9: (3, 12), 10: (4, 11), 11: (5, 10),
        12: (6, 9), 13: (7, 8),
    }
    for y, (x0, x1) in rows.items():
        for x in range(x0, x1 + 1):
            put(x, y, STEEL)
        put(x0, y, STEEL_D)
        put(x1, y, STEEL_D)

    # vertical highlight down the left of the plate: light from the upper left
    for y in range(4, 11):
        x0 = rows[y][0]
        put(x0 + 1, y, STEEL_L)

    # rivets on the rim
    for (x, y) in ((2, 4), (13, 4), (2, 8), (13, 8)):
        put(x, y, STEEL_L)

    # boss: a dark ring with a lit centre, off centre by nothing - a shield's boss
    # sits on the middle of the plate, and symmetry is correct here
    for y in range(6, 10):
        for x in range(6, 10):
            put(x, y, BOSS)
    for (x, y) in ((6, 6), (9, 6), (6, 9), (9, 9)):
        put(x, y, BOSS_D)
    put(7, 7, BOSS_L)
    put(7, 8, BOSS)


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
    img = Image.fromarray(arr, "RGBA")
    img.save(a.out)

    cols = {(int(p[0]), int(p[1]), int(p[2])) for p in arr.reshape(-1, 4)}
    print(f"{a.out}  16x16  opaque 256  colours {len(cols)}")

    if a.preview:
        img.resize((N * 10, N * 10), Image.NEAREST).save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
