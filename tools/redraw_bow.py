"""Redraw the bow and the string on vanilla silhouettes.

The bow used to be a 16x80 five-frame animation, which is a different art form from
everything else in the mod (and from vanilla, where the bow is a single 16x16 image
plus three pull frames). Rebuilding it on vanilla's own four silhouettes gives the
right proportions for free and removes the mcmeta.

The string gets its detail from being drawn twice: a bowstring is twisted, so two
offset copies of vanilla's string read as a doubled cord rather than as noise.

    python redraw_bow.py --jar <client jar> --out <textures/item>
"""
import argparse
import io
import os
import zipfile

import numpy as np
from PIL import Image

AM_D = (0x3A, 0x2A, 0x50)
AM = (0x6B, 0x4E, 0x9A)
AM_L = (0x9F, 0x7F, 0xD0)
AM_HI = (0xC9, 0xA8, 0xF0)
WOOD_D = (0x4A, 0x33, 0x25)
WOOD = (0x6E, 0x4C, 0x36)
WOOD_L = (0x9A, 0x71, 0x50)
STEEL = (0x5E, 0x71, 0x88)
STEEL_L = (0x8B, 0x9E, 0xB8)

BOW_RAMP = [WOOD_D, WOOD, WOOD_L, STEEL_L]
STRING_RAMP = [AM_D, AM, AM_L, AM_HI]


def recolor(im, ramp):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    solid = a[..., 3] >= 128
    out = np.zeros_like(a)
    lum = a[..., :3].mean(axis=2)
    vals = lum[solid]
    if len(vals) == 0:
        return Image.fromarray(out.astype(np.uint8), "RGBA")
    lo, hi = float(vals.min()), float(vals.max())
    span = max(hi - lo, 1e-6)
    idx = np.clip(((lum - lo) / span * (len(ramp) - 1)).round().astype(int), 0, len(ramp) - 1)
    for i, c in enumerate(ramp):
        out[solid & (idx == i)] = (*c, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def add_inlay(img):
    """A line of crystal along the limbs: the bow's identity, 3 pixels wide in total."""
    w, h = img.size
    a = np.asarray(img)
    ys, xs = np.nonzero(a[..., 3] > 0)
    if len(xs) == 0:
        return img
    # walk the silhouette and paint the pixel nearest the centre on each row
    for y in range(h):
        row = np.nonzero(a[y, :, 3] > 0)[0]
        if len(row) < 2:
            continue
        cx = int(row.mean())
        img.putpixel((cx, y), (*AM, 255))
        if y % 4 == 0:
            img.putpixel((cx, y), (*AM_HI, 255))
    return img


def double_string(im):
    """Two offset copies: a bowstring is twisted, so this reads as cord, not noise."""
    a = np.asarray(im.convert("RGBA"))
    h, w = a.shape[:2]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0))
    shifted = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shifted.alpha_composite(im, (1, 0))
    b = np.asarray(shifted)
    # only add the shifted copy where the original has a gap, so the cord thickens
    gap = (a[..., 3] == 0) & (b[..., 3] > 0)
    shifted_arr = b.copy()
    shifted_arr[~gap] = 0
    out.alpha_composite(Image.fromarray(shifted_arr, "RGBA"), (0, 0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jar", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    a = ap.parse_args()

    z = zipfile.ZipFile(a.jar)
    os.makedirs(a.out, exist_ok=True)
    made = []

    # bow: static frame + three pull frames, all vanilla silhouettes
    for src, dst in (("bow", "resonance_bow"),
                     ("bow_pulling_0", "resonance_bow_pulling_0"),
                     ("bow_pulling_1", "resonance_bow_pulling_1"),
                     ("bow_pulling_2", "resonance_bow_pulling_2")):
        im = Image.open(io.BytesIO(z.read(f"assets/minecraft/textures/item/{src}.png")))
        img = recolor(im, BOW_RAMP)
        if src == "bow":
            img = add_inlay(img)
        img.save(os.path.join(a.out, dst + ".png"))
        made.append((dst, img))
        print(f"{dst:26s} base={src:14s} size={img.size}")

    # string: doubled cord with a steel cap
    im = Image.open(io.BytesIO(z.read("assets/minecraft/textures/item/string.png")))
    img = recolor(im, STRING_RAMP)
    img = double_string(img)
    solid = [(x, y) for y in range(16) for x in range(16) if img.getpixel((x, y))[3] > 0]
    if solid:
        x0, y0 = max(solid, key=lambda p: (p[1], p[0]))
        img.putpixel((x0, y0), (*STEEL, 255))
        if (x0, y0 - 1) in solid:
            img.putpixel((x0, y0 - 1), (*STEEL_L, 255))
    img.save(os.path.join(a.out, "resonance_string.png"))
    arr = np.asarray(img)
    print(f"{'resonance_string':26s} doubled        opaque={int((arr[...,3]>0).sum())}")
    made.append(("resonance_string", img))

    # the animation strip is gone; remove its mcmeta so nothing references it
    stale = os.path.join(a.out, "resonance_bow.png.mcmeta")
    if os.path.exists(stale):
        os.remove(stale)
        print("removed resonance_bow.png.mcmeta (bow is no longer animated)")

    if a.preview:
        S = 9
        W = len(made) * (16 * S + 8) + 8
        sheet = Image.new("RGBA", (W, 16 * S + 8), (34, 34, 38, 255))
        for i, (_, img) in enumerate(made):
            sheet.alpha_composite(img.resize((16 * S, 16 * S), Image.NEAREST), (8 + i * (16 * S + 8), 8))
        sheet.save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
