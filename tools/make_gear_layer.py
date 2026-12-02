"""Armour layer texture for the mining helmet and the winged boots.

Both pieces share one material, so one 64x32 layer covers both: the head block of
the sheet draws the helmet, the leg block draws the boots. Vanilla's leather layer
is a greyscale tint mask, which renders white when used directly - so the luminance
is mapped onto our leather/steel ramp here, then the lamp and the boot trim are
stamped in.

    python make_gear_layer.py
"""
import argparse
import os

import numpy as np
from PIL import Image

DARK = (0x4A, 0x33, 0x25)
MID = (0x6E, 0x4C, 0x36)
LIGHT = (0x9A, 0x71, 0x50)
PALE = (0xC9, 0xA2, 0x7A)
STEEL = (0x5E, 0x71, 0x8C)
STEEL_L = (0x8B, 0x9E, 0xB8)
BRASS = (0x8A, 0x6B, 0x33)
LAMP = (0xE6, 0xCE, 0x3E)
HOT = (0xFF, 0xF3, 0xB0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    a = ap.parse_args()

    im = Image.open(a.src).convert("RGBA")
    arr = np.asarray(im).astype(np.float32)
    alpha = arr[..., 3]

    lum = arr[..., :3].mean(axis=2) / 255.0
    out = np.zeros_like(arr)

    # four steps instead of three: the vanilla mask has a wide range and a
    # three-step map collapses it into flat blocks
    edges = (0.30, 0.55, 0.78)
    out[lum < edges[0]] = (*DARK, 255)
    out[(lum >= edges[0]) & (lum < edges[1])] = (*MID, 255)
    out[(lum >= edges[1]) & (lum < edges[2])] = (*LIGHT, 255)
    out[lum >= edges[2]] = (*PALE, 255)
    out[..., 3] = np.where(alpha > 0, 255, 0)

    def put(x, y, c):
        out[y, x] = (*c, 255)

    # helmet face is the 8x8 block at (8,8); put the lamp on the forehead
    for y in range(9, 13):
        for x in range(5, 14):
            if out[y, x, 3] > 0 and 0x08 <= x < 0x10:
                out[y, x] = (*STEEL, 255)          # the whole front reads as a frame
    # a 4x3 lamp with a hot corner, framed in steel: at 64x32 the head block is the
    # whole helmet, so the lamp must be big enough to read as a light source
    for y in range(9, 13):
        for x in range(9, 15):
            if out[y, x, 3] > 0:
                out[y, x] = (*STEEL, 255)
    for y in range(10, 12):
        for x in range(10, 14):
            put(x, y, LAMP)
    put(10, 10, HOT)
    put(11, 10, HOT)
    # rivets either side of the lamp
    for (x, y) in ((7, 11), (16, 11)):
        if out[y, x, 3] > 0:
            out[y, x] = (*STEEL_L, 255)

    # ankle guard: a steel band just above the sole
    for y in range(23, 26):
        for x in range(0, 16):
            if out[y, x, 3] > 0:
                out[y, x] = (*STEEL, 255)

    # boots: a brass sole band across the leg block, lower edge only
    for y in range(26, 31):
        for x in range(0, 16):
            if out[y, x, 3] > 0:
                out[y, x] = (*BRASS, 255)
    for x in range(0, 16):
        if out[25, x, 3] > 0:
            out[25, x] = (*STEEL, 255)

    # two feather hints on the outer side of each boot
    # a folded wing: three descending strokes on the outer face
    for (x, y) in ((1, 18), (1, 19), (1, 20), (2, 19), (2, 20), (3, 20)):
        if out[y, x, 3] > 0:
            out[y, x] = (*PALE, 255)
    for (x, y) in ((1, 21), (2, 21)):
        if out[y, x, 3] > 0:
            out[y, x] = (*LIGHT, 255)

    result = Image.fromarray(out.astype(np.uint8), "RGBA")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    result.save(a.out)

    opaque = int((np.asarray(result)[..., 3] > 0).sum())
    print(f"wrote {a.out}  {result.size}  opaque {opaque}")

    if a.preview:
        result.resize((result.width * 8, result.height * 8), Image.NEAREST).save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
