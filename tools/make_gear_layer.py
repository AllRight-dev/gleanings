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
STEEL_D = (0x3E, 0x4C, 0x60)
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
        if out[y, x, 3] > 0:
            out[y, x] = (*c, 255)

    # UV layout of the vanilla leather layer (verified by dumping it):
    #   head front   x 8..15,  y 8..12
    #   head top     x 8..15,  y 0..7
    #   legs/boots   x 0..15,  y 26..31   (leg front is x 4..7)
    # Earlier stamps landed on y 23..26, which is the body area - that is why the
    # boots showed no detail at all.

    # helmet: steel brim along the bottom of the front face
    for x in range(8, 16):
        put(x, 12, STEEL)
    # helmet: a 4x3 lamp in the middle of the front face, hot corner upper left
    for y in range(9, 12):
        for x in range(10, 14):
            put(x, y, LAMP)
    put(10, 9, HOT)
    put(11, 9, HOT)
    # helmet: steel frame around the lamp
    for x in range(9, 15):
        put(x, 8, STEEL)
        put(x, 12, STEEL)
    for y in range(9, 12):
        put(9, y, STEEL)
        put(14, y, STEEL)
    # helmet: rivets on the sides
    for (x, y) in ((1, 9), (3, 9), (20, 9), (22, 9)):
        put(x, y, STEEL_L)

    # boots: steel cuff, brass sole, folded wing on the outer side
    for x in range(0, 16):
        put(x, 27, STEEL)
        put(x, 30, BRASS)
        put(x, 31, BRASS)
    for (x, y) in ((1, 28), (1, 29), (2, 28), (3, 28)):
        put(x, y, PALE)

    # --- structure, so the pieces read as gear rather than as tinted skin -------
    # helmet: a chin strap down both sides of the face, and a crown seam
    for x in range(8, 16):
        put(x, 8, STEEL)                       # band across the brow
    for y in range(9, 13):
        put(8, y, STEEL_D)
        put(15, y, STEEL_D)
    for x in range(9, 15):
        put(x, 11, STEEL_D)                    # jaw line under the lamp

    # body: two shoulder straps and a belt buckle
    for y in range(20, 26):
        put(21, y, STEEL_D)
        put(34, y, STEEL_D)
    for x in range(24, 32):
        put(x, 24, BRASS)
    put(27, 24, PALE)
    put(28, 24, PALE)

    # boots: three lace crossbars over the ankle
    for y in (28, 29):
        for x in range(4, 8):
            put(x, y, STEEL_D)
    put(4, 28, PALE)
    put(7, 29, PALE)

    # grain: a deterministic stipple of the next-darker tone. Leather is not a flat
    # colour at 64x32, and this is what makes it read as material instead of paint.
    order = [DARK, MID, LIGHT, PALE]
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            if out[y, x, 3] == 0:
                continue
            if (x * 7 + y * 13) % 5 != 0:
                continue
            cur = tuple(int(v) for v in out[y, x, :3])
            if cur in order:
                idx = order.index(cur)
                out[y, x] = (*order[max(0, idx - 1)], 255)

    # top edge catches light, bottom edge falls into shadow: the same bevel logic
    # the blocks use, applied per column
    for x in range(out.shape[1]):
        col = [y for y in range(out.shape[0]) if out[y, x, 3] > 0]
        if not col:
            continue
        out[col[0], x] = (*PALE, 255)
        out[col[-1], x] = (*DARK, 255)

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
