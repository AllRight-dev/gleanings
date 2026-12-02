"""沉重深板岩方块贴图：深色石体 + 金属反光点。

第一版整块偏暗（亮度均值 43，深板岩是 81），在没灯的矿洞里等于隐形——
既找不到，也躲不开。这里保留"重"的暗色底，但抬起局部对比并加入少量接近纯白的
反光点，让它在火把光和夜视里先亮出来。

    python make_heavy_deepslate.py --out <textures/block>
"""
import argparse
import os

import numpy as np
from PIL import Image

# 石体：压暗但比旧版抬一档，保持蓝灰
BG0 = (0x3A, 0x44, 0x54)
BG1 = (0x4A, 0x56, 0x69)
MID = (0x5C, 0x6A, 0x80)
LIT = (0x74, 0x84, 0x9C)
EDGE = (0x94, 0xA6, 0xBE)
# 反光：只在少数像素上，制造"金属感"和远距离可见性
SPEC = (0xDC, 0xE6, 0xF2)
SPEC_HOT = (0xF6, 0xFA, 0xFF)

N = 16


def build():
    g = np.zeros((N, N, 3), dtype=np.uint8)

    # 2x2 聚簇的颗粒，保证可平铺（周期整除 16）
    for y in range(N):
        for x in range(N):
            seed = ((x // 2) % 8) * 8 + ((y // 2) % 8)
            v = (seed * 37 + (x // 2) * 11 + (y // 2) * 7) % 100
            if v < 18:
                g[y, x] = BG0
            elif v < 46:
                g[y, x] = BG1
            elif v < 78:
                g[y, x] = MID
            else:
                g[y, x] = LIT

    # 石块的边：每 8 像素一道暗缝，暗示它比普通石更致密
    for i in range(N):
        g[0, i] = BG0
        g[i, 0] = BG0

    # 反光点：确定性布点，约 10 个像素，靠近亮面
    spec_seeds = [(3, 4), (4, 4), (11, 2), (10, 9), (5, 12), (12, 12), (7, 7), (2, 10), (13, 5), (8, 14)]
    for i, (x, y) in enumerate(spec_seeds):
        # 每个亮点带一个相邻的次亮像素，避免单像素噪点感
        g[y, x] = SPEC_HOT if i % 3 == 0 else SPEC
        nx, ny = (x + 1) % N, y
        if g[ny, nx].mean() > 100:      # 只落在本来就亮的像素旁
            g[ny, nx] = EDGE

    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    a = ap.parse_args()

    g = build()
    arr = np.zeros((N, N, 4), dtype=np.uint8)
    arr[..., :3] = g
    arr[..., 3] = 255

    img = Image.fromarray(arr, "RGBA")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    img.save(a.out)

    mean = g.mean()
    sigma = g.mean(axis=2).std()
    bright = int((g.mean(axis=2) > 190).sum())
    cols = len({tuple(int(v) for v in p) for p in g.reshape(-1, 3)})
    print(f"{a.out}  亮度均值={mean:.1f} σ={sigma:.1f} 高光像素={bright} 色数={cols}")

    if a.preview:
        tile = Image.new("RGBA", (N * 3 * 10, N * 3 * 10))
        for i in range(3):
            for j in range(3):
                tile.alpha_composite(img.resize((N * 10, N * 10), Image.NEAREST), (i * N * 10, j * N * 10))
        tile.save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
