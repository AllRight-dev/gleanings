"""Redraw four icons on vanilla silhouettes so they belong to the same family.

The generated 32 px icons failed the style test for a measurable reason: vanilla
items are 16x16 with 5-9 colours, 50-90 opaque pixels and a dark-but-not-black
outline. 32 px chunky art with dithering is a different medium.

So the silhouettes come from vanilla itself - string, gunpowder, iron_helmet,
leather_boots - and only the ramp and a few stamped details are ours. That makes
style match structural rather than a matter of taste.

    python redraw_icons.py --jar <client jar> --out <textures/item>
"""
import argparse
import io
import os
import zipfile

import numpy as np
from PIL import Image

# one shared ramp so the whole set reads as one mod
DARK = (0x24, 0x1A, 0x12)
LEATHER_D = (0x4A, 0x33, 0x25)
LEATHER = (0x6E, 0x4C, 0x36)
LEATHER_L = (0x9A, 0x71, 0x50)
AM_D = (0x3A, 0x2A, 0x50)
AM = (0x6B, 0x4E, 0x9A)
AM_L = (0x9F, 0x7F, 0xD0)
AM_HI = (0xC9, 0xA8, 0xF0)
STEEL = (0x5E, 0x71, 0x88)
STEEL_L = (0x8B, 0x9E, 0xB8)
LAMP = (0xE6, 0xCE, 0x3E)
HOT = (0xFF, 0xF6, 0xC0)
WHITE = (0xE8, 0xE8, 0xE8)

RAMPS = {
    "resonance_string": [AM_D, AM, AM_L, AM_HI],
    "resonance_dregs": [AM_D, AM, AM_L, AM_HI],
    "mining_helmet": [DARK, LEATHER_D, LEATHER, LEATHER_L],
    "winged_boots": [LEATHER_D, LEATHER, LEATHER_L, (0xC9, 0xA2, 0x7A)],
}

BASE = {
    "resonance_string": "string",
    "mining_helmet": "iron_helmet",
    "winged_boots": "leather_boots",
}

# 残渣不是一整块：把紫水晶碎片的剪影缩成三种尺寸拼起来，才像"碎渣"
DREGS_BASE = "amethyst_shard"


def recolor(im, ramp):
    """Map the vanilla luminance onto our ramp, keeping the silhouette exactly."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    alpha = a[..., 3]
    solid = alpha >= 128

    out = np.zeros_like(a)
    lum = a[..., :3].mean(axis=2)
    vals = lum[solid]
    if len(vals) == 0:
        return Image.fromarray(out.astype(np.uint8), "RGBA")

    lo, hi = float(vals.min()), float(vals.max())
    span = max(hi - lo, 1e-6)
    n = len(ramp)
    idx = np.clip(((lum - lo) / span * (n - 1)).round().astype(int), 0, n - 1)

    for i, colour in enumerate(ramp):
        mask = solid & (idx == i)
        out[mask] = (*colour, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def stamp_string(img):
    """A metal cap on a pixel that is actually part of the cord."""
    solid = [(x, y) for y in range(16) for x in range(16) if img.getpixel((x, y))[3] > 0]
    if not solid:
        return
    # the cap goes on the lowest-right end of the cord
    x0, y0 = max(solid, key=lambda p: (p[1], p[0]))
    img.putpixel((x0, y0), (*STEEL_L, 255))
    if (x0, y0 - 1) in solid:
        img.putpixel((x0, y0 - 1), (*STEEL, 255))


def stamp_helmet(img):
    """A 3x3 lamp with a 1 px steel rim, sized like a lamp rather than a window."""
    for y in range(6, 10):
        for x in range(6, 10):
            if x in (6, 9) or y in (6, 9):
                if img.getpixel((x, y))[3] > 0:
                    img.putpixel((x, y), (*STEEL, 255))
    for y in range(7, 9):
        for x in range(7, 9):
            img.putpixel((x, y), (*LAMP, 255))
    img.putpixel((7, 7), (*HOT, 255))


def stamp_boots(img):
    """A folded wing on the outer side plus a brass sole."""
    for (x, y) in ((2, 6), (3, 5), (3, 6), (4, 4), (4, 5)):
        if img.getpixel((x, y))[3] > 0:
            img.putpixel((x, y), (*WHITE, 255))
    for x in range(16):
        for y in (13, 14):
            if img.getpixel((x, y))[3] > 0:
                img.putpixel((x, y), (*LEATHER_D, 255))


STAMPS = {
    "resonance_string": stamp_string,
    "mining_helmet": stamp_helmet,
    "winged_boots": stamp_boots,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jar", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    a = ap.parse_args()

    z = zipfile.ZipFile(a.jar)
    os.makedirs(a.out, exist_ok=True)
    made = []

    # dregs first: three shards at different scales
    try:
        shard = Image.open(io.BytesIO(z.read(f"assets/minecraft/textures/item/{DREGS_BASE}.png"))).convert("RGBA")
        canvas = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for src_size, dst_size, pos in ((16, 9, (1, 4)), (16, 7, (7, 8)), (16, 5, (10, 3))):
            piece = recolor(shard, RAMPS["resonance_dregs"]).resize((dst_size, dst_size), Image.LANCZOS)
            canvas.alpha_composite(piece, pos)
        out = recolor(canvas, RAMPS["resonance_dregs"])
        out.save(os.path.join(a.out, "resonance_dregs.png"))
        arr = np.asarray(out)
        cols = {tuple(int(v) for v in px) for px in arr[..., :3][arr[..., 3] > 0]}
        print(f"{'resonance_dregs':20s} base=3x shard     opaque={int((arr[...,3]>0).sum()):3d} colours={len(cols)}")
        made.append(("resonance_dregs", out))
    except KeyError:
        print("!! amethyst_shard missing")

    for name, base in BASE.items():
        path = f"assets/minecraft/textures/item/{base}.png"
        try:
            im = Image.open(io.BytesIO(z.read(path)))
        except KeyError:
            print(f"!! {base} missing in jar")
            continue
        img = recolor(im, RAMPS[name]).convert("RGBA")
        if name in STAMPS:
            STAMPS[name](img)
        dst = os.path.join(a.out, f"{name}.png")
        img.save(dst)
        arr = np.asarray(img)
        cols = {tuple(int(v) for v in px) for px in arr[..., :3][arr[..., 3] > 0]}
        print(f"{name:20s} base={base:14s} opaque={int((arr[...,3]>0).sum()):3d} colours={len(cols)}")
        made.append((name, img))

    if a.preview:
        S = 10
        W = len(made) * (16 * S + 8) + 8
        sheet = Image.new("RGBA", (W, 16 * S + 8), (34, 34, 38, 255))
        for i, (_, img) in enumerate(made):
            sheet.alpha_composite(img.resize((16 * S, 16 * S), Image.NEAREST), (8 + i * (16 * S + 8), 8))
        sheet.save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
