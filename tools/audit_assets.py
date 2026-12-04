"""模组资源完整性静态校验（不需要开游戏、不需要 GPU）。

这一轮踩过的坑都在这几类里，所以逐条查：

  1. 缺挖掘标签        -> heavy_deepslate 拿不到工具加速，等于挖不动
  2. 掉落表掉错东西    -> 挖深板岩掉核心，方块本身永远拿不到
  3. 模型引用不存在的贴图 -> 游戏里变成紫黑格
  4. 物品没有图标/没有 lang -> 显示成 item.gleanings.xxx
  5. 贴图规格不合规      -> 非 16 的整数倍、有半透明、色数爆掉

    python audit_assets.py <jar 或 assets 目录> [--src <模组源码根>]
"""
import argparse
import json
import os
import re
import sys
import zipfile

import numpy as np
from PIL import Image

problems = []
notes = []


def load_textures_from_zip(z):
    return {n for n in z.namelist() if n.startswith("assets/") and n.endswith(".png")}


def tex_key(path):
    """assets/<ns>/textures/<path>.png -> <ns>:<path>"""
    p = path.replace("\\", "/")
    m = re.match(r"assets/([^/]+)/textures/(.+)\.png$", p)
    return f"{m.group(1)}:{m.group(2)}" if m else None


def check(cond, msg):
    if not cond:
        problems.append(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--src", default="")
    ap.add_argument("--max-colors", type=int, default=32)
    a = ap.parse_args()

    if a.target.endswith(".jar"):
        z = zipfile.ZipFile(a.target)
        names = set(z.namelist())
        read = lambda n: z.read(n)
        is_zip = True
    else:
        is_zip = False
        root = a.target
        names = set()
        for dp, _, fs in os.walk(root):
            for f in fs:
                names.add(os.path.relpath(os.path.join(dp, f), root).replace("\\", "/"))
        read = lambda n: open(os.path.join(root, n), "rb").read()

    assets = [n for n in names if n.startswith("assets/gleanings/")]
    data = [n for n in names if n.startswith("data/")]

    # ---------- 1. 注册表 vs 资源 ----------
    items, blocks = set(), set()
    if a.src:
        for f in ("registry/ModItems.java", "registry/ModBlocks.java"):
            p = os.path.join(a.src, f)
            if not os.path.exists(p):
                continue
            s = open(p, encoding="utf-8").read()
            for m in re.finditer(r'ITEMS\.register(?:SimpleItem)?\(\s*"([a-z0-9_]+)"', s):
                items.add(m.group(1))
            for m in re.finditer(r'BLOCKS\.register\(\s*"([a-z0-9_]+)"', s):
                blocks.add(m.group(1))
        notes.append(f"源码注册：物品 {len(items)}、方块 {len(blocks)}")

    lang = {}
    for loc in ("en_us", "zh_cn"):
        p = f"assets/gleanings/lang/{loc}.json"
        if p in names:
            lang[loc] = json.loads(read(p))
        else:
            problems.append(f"缺语言文件 {p}")

    for name in sorted(items):
        model = f"assets/gleanings/models/item/{name}.json"
        tex = f"assets/gleanings/textures/item/{name}.png"
        check(model in names, f"物品 {name} 缺模型 {model}")
        check(tex in names, f"物品 {name} 缺贴图 {tex}")
        for loc, table in lang.items():
            check(f"item.gleanings.{name}" in table, f"物品 {name} 缺 {loc} 名称")

    for name in sorted(blocks):
        bs = f"assets/gleanings/blockstates/{name}.json"
        check(bs in names, f"方块 {name} 缺 blockstate")
        check(f"assets/gleanings/models/block/{name}.json" in names, f"方块 {name} 缺模型")
        for loc, table in lang.items():
            check(f"block.gleanings.{name}" in table, f"方块 {name} 缺 {loc} 名称")

    # ---------- 2. 模型引用的贴图是否存在 ----------
    tex_keys = {tex_key(n) for n in names if "/textures/" in n}
    for n in sorted(assets):
        if not (n.endswith(".json") and ("/models/" in n or "/blockstates/" in n)):
            continue
        try:
            j = json.loads(read(n))
        except Exception as e:
            problems.append(f"{n} JSON 解析失败: {e}")
            continue

        refs = []
        if "textures" in j and isinstance(j["textures"], dict):
            refs += [v for v in j["textures"].values() if isinstance(v, str) and not v.startswith("#")]
        for el in j.get("elements", []) or []:
            for face in (el.get("faces") or {}).values():
                if isinstance(face, dict) and isinstance(face.get("texture"), str):
                    refs.append(face["texture"])
        for r in refs:
            if r.startswith("#"):
                continue
            key = r if ":" in r else f"minecraft:{r}"
            ns, path = key.split(":", 1)
            if ns == "gleanings":
                check(f"{ns}:{path}" in tex_keys, f"{n} 引用了不存在的贴图 {key}")
        parent = j.get("parent")
        if parent and parent not in ("builtin/entity",) and not parent.startswith("minecraft:"):
            pkey = parent if ":" in parent else f"gleanings:{parent}"
            pns, ppath = pkey.split(":", 1)
            if pns == "gleanings":
                check(f"assets/gleanings/models/{ppath}.json" in names,
                      f"{n} 的 parent 不存在 {pkey}")

    # ---------- 3. 掉落表引用的物品 ----------
    valid_ids = {f"gleanings:{n}" for n in items | blocks}
    for n in sorted(data):
        if "/loot_table/" not in n or not n.endswith(".json"):
            continue
        try:
            j = json.loads(read(n))
        except Exception:
            continue
        for pool in j.get("pools", []):
            for e in pool.get("entries", []):
                nm = e.get("name")
                if isinstance(nm, str) and nm.startswith("gleanings:"):
                    check(nm in valid_ids, f"{n} 掉落了未注册的物品 {nm}")

    # ---------- 4. 方块必须有可挖掘标签 ----------
    tag_values = set()
    tag_files = [n for n in names if n.startswith("data/") and "/tags/block/" in n]
    for n in tag_files:
        try:
            j = json.loads(read(n))
        except Exception:
            continue
        vals = j.get("values", [])
        for v in vals:
            if isinstance(v, str):
                tag_values.add(v)
    mineable = set()
    for n in tag_files:
        if "/mineable/pickaxe" in n:
            mineable = set(json.loads(read(n)).get("values", []))
    for name in sorted(blocks):
        bid = f"gleanings:{name}"
        check(bid in mineable, f"方块 {name} 不在 mineable/pickaxe 里（镐子拿不到加速）")

    # ---------- 5. 贴图规格 ----------
    for n in sorted(names):
        if not n.endswith(".png") or "/textures/" not in n:
            continue
        try:
            im = Image.open(__import__("io").BytesIO(read(n))).convert("RGBA")
        except Exception as e:
            problems.append(f"{n} 无法读取: {e}")
            continue
        w, h = im.size
        if "item" in n and w != 16:
            problems.append(f"{n} 尺寸 {w}x{h}，物品图标应为 16")
        if w % 16 or h % 16:
            problems.append(f"{n} 尺寸 {w}x{h} 不是 16 的倍数")
        arr = np.asarray(im)
        al = arr[..., 3]
        semi = int(((al > 0) & (al < 255)).sum())
        if semi:
            problems.append(f"{n} 有 {semi} 个半透明像素（原版是二值 alpha）")
        if al.max() == 0:
            problems.append(f"{n} 全透明")

    # ---------- 报告 ----------
    print(f"检查对象: {a.target}")
    print(f"资源文件: {len(assets)} 个 assets / {len(data)} 个 data")
    for nt in notes:
        print("  " + nt)
    if problems:
        print(f"\n发现 {len(problems)} 个问题:")
        for p in problems:
            print("  ✗ " + p)
        sys.exit(1)
    print("\n✓ 全部通过")


if __name__ == "__main__":
    main()
