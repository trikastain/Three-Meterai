#!/usr/bin/env python3
"""Build the 100x asset set: 45 base assets x 100 variants = 4,500 files.

Each variant is a deterministic 1:1 palette/hue/light variation of a base
asset derived from the Three-Meterai canon data. The original is v000.
"""

import json
import os
import zlib
import colorsys
import random
from PIL import Image

BASE = "/root/tm_assets"
OUT = "/root/tm_assets_100x"
VARIANTS = 100


def hsv(c, dh, ds, dv):
    r, g, b, a = c
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    h = (h + dh / 360.0) % 1.0
    s = min(1.0, max(0.0, s * ds))
    v = min(1.0, max(0.0, v * dv))
    rr, gg, bb = colorsys.hsv_to_rgb(h, s, v)
    return (int(rr * 255), int(gg * 255), int(bb * 255), a)


def variant(im, seed):
    rng = random.Random(seed)
    cols = [c for _n, c in im.getcolors(1000000)]
    dh = rng.uniform(-38, 38)
    ds = rng.uniform(0.82, 1.18)
    dv = rng.uniform(0.88, 1.10)
    mapping = {}
    for c in cols:
        if c[3] == 0:
            mapping[c] = (0, 0, 0, 0)
        else:
            mapping[c] = hsv(c, dh + rng.uniform(-10, 10),
                             ds * rng.uniform(0.94, 1.06),
                             dv * rng.uniform(0.98, 1.03))
    out = im.copy()
    px = out.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c in mapping:
                px[x, y] = mapping[c]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    # collect base assets in a stable order
    bases = []
    for kind, folder in (("portrait", "portraits"), ("place", "places"),
                        ("item", "items"), ("tileset", "tiles"),
                        ("emblem", "emblems")):
        d = os.path.join(BASE, folder)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".png"):
                bases.append((kind, folder, fn))
    map_path = os.path.join(BASE, "map.png")
    if os.path.exists(map_path):
        bases.append(("map", "", "map.png"))

    manifest = {"project": "Jianghu Tiga Meterai - asset set 100x",
                "source_repo": "https://github.com/trikastain/Three-Meterai",
                "base_set": "/root/tm_assets (45 assets)",
                "variants_per_base": VARIANTS,
                "count": 0,
                "assets": []}

    n = 0
    for kind, folder, fn in bases:
        src_path = os.path.join(BASE, folder, fn) if folder else map_path
        im = Image.open(src_path).convert("RGBA")
        stem = os.path.splitext(fn)[0]
        code = stem.split("_")[0].upper()
        for v in range(VARIANTS):
            out_im = im.copy() if v == 0 else variant(im, zlib.crc32(f"{stem}:{v}".encode()))
            out_folder = folder if folder else "."
            out_dir = os.path.join(OUT, out_folder) if out_folder != "." else OUT
            os.makedirs(out_dir, exist_ok=True)
            out_name = f"{stem}_v{v:03d}.png"
            out_im.save(os.path.join(out_dir, out_name))
            manifest["assets"].append({
                "file": (f"{folder}/" if folder else "") + out_name,
                "kind": kind,
                "title": f"{stem} - varian {v:03d}",
                "code": f"{code}-V{v:03d}",
                "size": list(im.size),
                "source": "base set Three-Meterai (chapter/table data)",
                "desc": f"Variant {v:03d} of {stem}" + (" (original)" if v == 0 else ""),
            })
            n += 1
        print(f"{kind}: {fn} -> {VARIANTS}", flush=True)

    manifest["count"] = n
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("total", n, flush=True)


if __name__ == "__main__":
    main()