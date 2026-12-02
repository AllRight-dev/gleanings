"""Hand-drawn boots and string at 16x16.

Both were failing for the same reason: deriving from a vanilla silhouette only works
when that silhouette *is* the thing. leather_boots is a pair seen head-on, seven rows
tall in the middle of the canvas - it cannot become a winged spring boot, and the
wing stamp landed inside the shaft as a stray bright pixel. The string was drawn
twice to suggest a twisted cord, which at 16 px became stipple noise.

So these two are drawn directly, pixel by pixel, against the same measurements the
vanilla items obey: 16x16, under 10 colours, dark rim that is not black, silhouette
filling the canvas.

    python draw_boots_string.py --out <textures/item>
"""
import argparse
import os

import numpy as np
from PIL import Image

PAL = {
    "K": (0x2A, 0x1E, 0x16),   # rim
    "B": (0x6E, 0x4C, 0x36),   # leather
    "L": (0x9A, 0x71, 0x50),   # lit leather
    "W": (0xE8, 0xE8, 0xE8),   # feather
    "w": (0xB8, 0xC2, 0xD0),   # feather shade
    "S": (0x8A, 0x6B, 0x33),   # brass
    "s": (0xC9, 0xA2, 0x52),   # brass lit
    "P": (0x3A, 0x2A, 0x50),   # cord deep
    "V": (0x6B, 0x4E, 0x9A),   # cord
    "v": (0x9F, 0x7F, 0xD0),   # cord lit
    "M": (0x5E, 0x71, 0x88),   # steel cap
}

BOOTS = [
    "................",
    "................",
    "............wW..",
    "...........wWW..",
    "....KKKK...wWW..",
    "...KBBBBBK.wW...",
    "...KBLLBBK.wW...",
    "...KBLLBBKwW....",
    "...KBBBBBKK.....",
    "...KBBBBBK......",
    "...KBBBBBK......",
    "...KBBBBBK......",
    "..KKBBBBBKK.....",
    "..KsSSSSSsK.....",
    "..KKKKKKKKK.....",
    "................",
]

STRING = [
    "................",
    "......KKKK......",
    ".....KvvvVK.....",
    "....KvK.KvVK....",
    "....KvK..KvK....",
    "....KvVK.KvK....",
    ".....KvVKKvK....",
    "......KvvvK.....",
    "......KvVK......",
    "......KvK.......",
    "....KKvvK.......",
    "...KvvvvK.......",
    "...KvVKK........",
    "....KKM.........",
    "......M.........",
    "................",
]


def render(rows):
    h = len(rows)
    w = max(len(r) for r in rows)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            arr[y, x] = (*PAL[ch], 255)
    return Image.fromarray(arr, "RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    made = []
    for name, rows in (("winged_boots", BOOTS), ("resonance_string", STRING)):
        img = render(rows)
        img.save(os.path.join(a.out, f"{name}.png"))
        arr = np.asarray(img)
        cols = {tuple(int(v) for v in px) for px in arr[..., :3][arr[..., 3] > 0]}
        print(f"{name:18s} opaque={int((arr[...,3]>0).sum()):3d} colours={len(cols)}")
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
