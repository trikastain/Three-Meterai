#!/usr/bin/env python3
"""
Asset generator for "Jianghu Tiga Meterai" (Three-Meterai).

Every image is drawn pixel-by-pixel with Pillow at 1:1 pixel scale,
with a dark ink outline, so the files open cleanly in Pixelorama
(PNG, transparent background, no anti-aliasing).

Sources are the canonical markdown in the repo:
  Jianghu_Tiga_Meterai_Lengkap (1).md
"""

import math
import os
import json
import random
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/root/tm_assets"
random.seed(1301)


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def rgba(r, g, b, a=255):
    return (r, g, b, a)


# ── palette ────────────────────────────────────────────────────────────────
INK = hx("#17121c")
INK2 = hx("#2a2130")
SOOT = hx("#3a2f3a")
SKIN = hx("#e8b98f")
SKIN_S = hx("#c98f68")
SKIN_D = hx("#a96f4e")
BLUSH = (214, 120, 110, 170)
WHITE = hx("#efeade")
WHITE_S = hx("#c9c2b4")
CREAM = hx("#e3d3ab")
PAPER = hx("#d8c79c")
INK_BLACK = hx("#241f2b")

INDIGO = hx("#2f4a75")
INDIGO_L = hx("#41639a")
INDIGO_D = hx("#1d2f4d")
TEAL = hx("#2e6b66")
TEAL_L = hx("#3f8a80")
TEAL_D = hx("#1d4744")
CRIMSON = hx("#8e3b45")
CRIMSON_L = hx("#b0525a")
CRIMSON_D = hx("#5e252c")
GOLD = hx("#c9a24a")
GOLD_L = hx("#e8c97a")
GOLD_D = hx("#8a6a2c")
ORANGE = hx("#c96f2e")
ORANGE_L = hx("#e0934f")
CYAN = hx("#7fe7d6")
CYAN_D = hx("#3a7f78")
CYAN_L = hx("#b9fff1")
BLUE = hx("#3f6f9e")
BLUE_L = hx("#6fb3d9")
GREEN = hx("#5d8a3c")
GREEN_L = hx("#7aa657")
GREEN_D = hx("#46682f")
GRAY = hx("#8b8b93")
GRAY_D = hx("#6a6a72")
GRAY_DD = hx("#4a4a52")
STONE = hx("#9a9aa2")
WATER = hx("#3f6f9e")
WATER_L = hx("#6fb3d9")
WATER_D = hx("#2c5478")
SNOW = hx("#e8f0f7")


# ── small helpers ───────────────────────────────────────────────────────────
def new(w, h, bg=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w, h), bg)
    return im, ImageDraw.Draw(im)


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)


def line(d, xy, fill=None, width=1):
    d.line(xy, fill=fill, width=width, joint="curve")


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon(pts, fill=fill, outline=outline)


def ring(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def add_outline(im, color=INK, width=1):
    """Dilate alpha and fill the ring with an opaque ink color."""
    alpha = im.getchannel("A")
    size = 2 * width + 1
    mask = alpha.filter(ImageFilter.MaxFilter(size))
    inv = Image.eval(mask, lambda v: 255 - v)
    out = Image.new("RGBA", im.size, color)
    out.putalpha(inv)
    return Image.alpha_composite(out, im)


def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)


# ── portraits (96x96) ──────────────────────────────────────────────────────
def _face(d, skin=SKIN, skin_s=SKIN_S, mouth=None, brows=True, eyes=True):
    # ears
    ellipse(d, [18, 40, 29, 54], fill=skin_s)
    ellipse(d, [67, 40, 78, 54], fill=skin_s)
    ellipse(d, [21, 43, 27, 51], fill=skin)
    ellipse(d, [69, 43, 75, 51], fill=skin)
    # eyes
    if eyes:
        for ex in (38, 54):
            rect(d, [ex, 45, ex + 3, 48], fill=INK)
            rect(d, [ex + 1, 46, ex + 1, 46], fill=WHITE)
    if brows:
        for ex in (37, 53):
            rect(d, [ex, 42, ex + 5, 43], fill=INK2)
    # nose
    rect(d, [48, 49, 49, 52], fill=SKIN_D)
    # mouth
    if mouth == "smile":
        d.arc([43, 52, 55, 60], 10, 170, fill=INK, width=1)
    elif mouth == "smirk":
        rect(d, [49, 56, 56, 57], fill=INK)
        rect(d, [54, 55, 56, 56], fill=INK)
    else:
        rect(d, [46, 56, 52, 57], fill=INK)
    # blush
    rect(d, [33, 52, 37, 54], fill=BLUSH)
    rect(d, [59, 52, 63, 54], fill=BLUSH)


def _robe(d, dark, light, accent, sash=True):
    # torso / robe
    poly(d, [(10, 96), (15, 74), (31, 63), (65, 63), (81, 74), (86, 96)], fill=dark)
    poly(d, [(65, 63), (81, 74), (86, 96), (66, 96)], fill=hx("#211a2a") if dark == INDIGO else INK2)
    # collar
    poly(d, [(39, 63), (48, 80), (57, 63), (66, 70), (48, 91), (30, 70)], fill=light)
    poly(d, [(44, 68), (48, 82), (52, 68)], fill=accent)
    # sleeves
    poly(d, [(12, 96), (14, 76), (28, 68), (34, 80), (26, 96)], fill=light)
    poly(d, [(84, 96), (82, 76), (68, 68), (62, 80), (70, 96)], fill=light)
    # folds
    for x in (26, 46, 68):
        line(d, [(x, 70), (x - 4, 96)], fill=dark, width=1)
    # sash
    if sash:
        poly(d, [(24, 80), (74, 80), (78, 88), (20, 88)], fill=accent)
        rect(d, [(26, 83), (72, 85)], fill=accent)


def _hair_back(d, color, style):
    ellipse(d, [16, 8, 80, 78], fill=color)
    if style == "long":
        poly(d, [(18, 40), (12, 96), (34, 96), (34, 50)], fill=color)
        poly(d, [(78, 40), (84, 96), (62, 96), (62, 50)], fill=color)
    elif style == "bun":
        ellipse(d, [40, 6, 64, 30], fill=color)
        rect(d, [(44, 14), (60, 22)], fill=GOLD_D)
    elif style == "topknot":
        ellipse(d, [40, 4, 62, 26], fill=color)
        rect(d, [(43, 12), (59, 20)], fill=GOLD_D)
    elif style == "hood":
        pass


def _hair_front(d, color, style, crown=False):
    if style == "bun":
        # cap + side frames, bun on top
        poly(d, [(24, 40), (26, 18), (46, 12), (70, 18), (72, 42), (64, 34), (56, 44), (40, 44), (32, 34)], fill=color)
        ellipse(d, [38, 2, 62, 26], fill=color)
        rect(d, [(42, 10), (58, 18)], fill=GOLD_D)
        rect(d, [(46, 13), (54, 17)], fill=GOLD_L)
    elif style == "topknot":
        poly(d, [(24, 42), (26, 18), (48, 10), (72, 20), (72, 44), (62, 34), (52, 46), (36, 42), (28, 32)], fill=color)
        ellipse(d, [40, 0, 62, 24], fill=color)
        rect(d, [(43, 8), (59, 16)], fill=GOLD_D)
        rect(d, [(46, 11), (56, 15)], fill=GOLD_L)
    elif style == "short":
        poly(d, [(24, 42), (26, 20), (48, 14), (72, 22), (72, 44), (62, 34), (52, 44), (36, 40), (28, 32)], fill=color)
    elif style == "long":
        poly(d, [(24, 40), (26, 16), (48, 12), (72, 20), (74, 48), (64, 36), (54, 48), (40, 44), (30, 34)], fill=color)
        poly(d, [(18, 44), (14, 96), (36, 96), (36, 54)], fill=color)
        poly(d, [(78, 44), (82, 96), (60, 96), (60, 54)], fill=color)
    elif style == "hood":
        poly(d, [(22, 40), (24, 16), (48, 10), (74, 20), (76, 46), (64, 34), (54, 46), (40, 42), (30, 32)], fill=color)
    if crown:
        # gold circlet + three points + mirror pendant
        rect(d, [(28, 30), (70, 38)], fill=GOLD_D)
        rect(d, [(30, 27), (68, 34)], fill=GOLD_L)
        poly(d, [(34, 28), (40, 14), (46, 28)], fill=GOLD)
        poly(d, [(46, 28), (52, 12), (58, 28)], fill=GOLD)
        poly(d, [(58, 28), (66, 16), (68, 30)], fill=GOLD)
        ellipse(d, [44, 38, 56, 54], fill=GOLD_D)
        ellipse(d, [46, 40, 54, 52], fill=CYAN_L)


def _prop(d, kind, accent):
    if kind == "book":
        # open book on the chest
        poly(d, [(56, 66), (74, 62), (76, 78), (58, 82)], fill=CREAM)
        poly(d, [(56, 66), (44, 64), (42, 82), (58, 82)], fill=CREAM)
        rect(d, [(55, 65), (57, 82)], fill=GOLD_D)
        line(d, [(46, 70), (70, 67)], fill=INK2, width=1)
        line(d, [(46, 74), (70, 71)], fill=INK2, width=1)
        line(d, [(47, 78), (69, 75)], fill=INK2, width=1)
        poly(d, [(42, 63), (56, 65), (58, 69), (44, 68)], fill=INK2)
    elif kind == "needle":
        line(d, [(58, 62), (76, 84)], fill=WHITE_S, width=2)
        rect(d, [(73, 81), (78, 87)], fill=INK_BLACK)
        ellipse(d, [68, 54, 80, 66], fill=GRAY_D)
        ellipse(d, [71, 57, 77, 63], fill=GRAY)
        line(d, [(70, 60), (60, 72)], fill=accent, width=1)
    elif kind == "sword":
        # sheathed on the back; grip and pommel visible at the right hip
        rect(d, [(66, 34), (72, 78)], fill=hx("#b9c2cc"))
        rect(d, [(67, 36), (71, 74)], fill=hx("#8e99a4"))
        rect(d, [(64, 76), (74, 82)], fill=GOLD_D)
        rect(d, [(68, 80), (70, 90)], fill=hx("#6b3f24"))
        ellipse(d, [(66, 88), (74, 96)], fill=GOLD)
    elif kind == "bow":
        # bow at the right shoulder + quiver
        d.arc([62, 28, 90, 76], 270, 90, fill=INK_BLACK, width=3)
        line(d, [(64, 34), (86, 72)], fill=WHITE, width=1)
        poly(d, [(60, 96), (64, 70), (74, 68), (76, 96)], fill=CRIMSON_D)
        for i, y in enumerate((76, 82, 88)):
            rect(d, [(63, y), (73, y + 3)], fill=ORANGE if i % 2 == 0 else CRIMSON_L)
    elif kind == "mirror":
        ellipse(d, [56, 54, 80, 82], fill=GOLD_D)
        ellipse(d, [59, 57, 77, 79], fill=CYAN)
        ellipse(d, [62, 60, 74, 75], fill=CYAN_L)
        rect(d, [(66, 60), (67, 62)], fill=WHITE)
        rect(d, [(70, 66), (71, 68)], fill=WHITE)
    elif kind == "hammer":
        rect(d, [(58, 56), (80, 66)], fill=GRAY_DD)
        rect(d, [(60, 58), (78, 64)], fill=GRAY)
        rect(d, [(68, 64), (72, 92)], fill=hx("#6b3f24"))
        ellipse(d, [(66, 90), (74, 96)], fill=GOLD_D)
    elif kind == "jar":
        ellipse(d, [56, 62, 82, 96], fill=TEAL_D)
        ellipse(d, [58, 60, 80, 74], fill=TEAL)
        rect(d, [(60, 66), (78, 72)], fill=GREEN_D)
        for i, (x, y) in enumerate(((62, 70), (68, 68), (74, 71), (66, 75))):
            ellipse(d, [x, y, x + 4, y + 4], fill=GREEN_L if i % 2 else ORANGE_L)


def portrait(fname, title, cfg):
    S = 96
    fig, d = new(S, S)

    # shadow under the figure
    ellipse(d, [(22, 86), (76, 96)], fill=(0, 0, 0, 90))

    robe_dark = cfg["robe_dark"]
    robe_light = cfg["robe_light"]
    accent = cfg["accent"]
    _robe(d, robe_dark, robe_light, accent)

    # sword on the back must sit behind the head/body
    if cfg["prop"] == "sword":
        _prop(d, "sword", accent)

    # neck
    rect(d, [43, 54, 53, 76], fill=SKIN_S)
    rect(d, [45, 54, 51, 72], fill=SKIN)

    # hair behind the head (if any)
    if cfg["hair_style"] != "hood":
        _hair_back(d, cfg["hair"], cfg["hair_style"])

    # head
    ellipse(d, [24, 16, 72, 72], fill=SKIN)
    if cfg["hair_style"] == "hood":
        # fur hood behind the face
        ellipse(d, [14, 10, 82, 80], fill=cfg["hood_color"])
        ellipse(d, [20, 18, 76, 78], fill=SKIN)

    # face
    _face(d)

    # hair front / headwear
    _hair_front(d, cfg["hair"], cfg["hair_style"], crown=cfg.get("crown", False))

    # beard / stubble
    if cfg.get("beard"):
        poly(d, [(32, 50), (48, 78), (64, 50), (64, 58), (48, 74), (32, 58)], fill=cfg["hair"])
        rect(d, [(44, 56), (52, 60)], fill=cfg["hair"])
        rect(d, [(46, 60), (50, 64)], fill=cfg["hair"])

    # soot smudge for the kiln apprentice
    if cfg.get("soot"):
        rect(d, [(64, 54), (72, 62)], fill=(40, 34, 40, 180))
        rect(d, [(66, 56), (70, 60)], fill=SOOT)

    # prop
    if cfg["prop"] != "sword":
        _prop(d, cfg["prop"], accent)

    # outline + badge
    fig = add_outline(fig, INK, 2)

    badge, bd = new(S, S)
    ellipse(bd, [0, 0, 95, 95], fill=hx("#0e1422"))
    ellipse(bd, [5, 5, 90, 90], fill=hx("#1b2440"))
    ellipse(bd, [9, 9, 86, 86], outline=hx("#33406b"), width=2)
    # small rivets
    for x, y in ((14, 14), (82, 14), (14, 82), (82, 82)):
        ellipse(bd, [x, y, x + 3, y + 3], fill=hx("#2c385c"))

    badge.alpha_composite(fig)
    save(badge, os.path.join(ROOT, "portraits", fname + ".png"))
    return {"file": f"portraits/{fname}.png", "title": title, "size": [96, 96]}


def build_portraits():
    manifest = []
    manifest.append(portrait("chen_bei_xuan", "Chen Bei Xuan - Guru Besar", {
        "hair": hx("#d9d6cc"), "hair_style": "topknot", "robe_dark": INDIGO_D,
        "robe_light": INDIGO, "accent": GOLD, "prop": "book", "beard": True,
    }))
    manifest.append(portrait("shen_luhua", "Shen Luhua - Nenek Penjahit Nadi", {
        "hair": hx("#d9d6cc"), "hair_style": "bun", "robe_dark": TEAL_D,
        "robe_light": TEAL, "accent": GOLD, "prop": "needle",
    }))
    manifest.append(portrait("pei_suyun", "Pei Suyun - Pedang Awan", {
        "hair": INK_BLACK, "hair_style": "short", "robe_dark": hx("#202a44"),
        "robe_light": hx("#35507d"), "accent": CYAN, "prop": "sword",
    }))
    manifest.append(portrait("xue_aran", "Xue Aran - Serigala Menahan Taring", {
        "hair": INK_BLACK, "hair_style": "hood", "hood_color": hx("#6b5a4a"),
        "robe_dark": hx("#2b2f36"), "robe_light": hx("#4b5560"), "accent": WHITE,
        "prop": "bow",
    }))
    manifest.append(portrait("guo_yanshu", "Guo Yanshu - Permaisuri Cermin Retak", {
        "hair": hx("#1a1620"), "hair_style": "long", "robe_dark": CRIMSON_D,
        "robe_light": CRIMSON, "accent": GOLD, "prop": "mirror", "crown": True,
    }))
    manifest.append(portrait("yan_shao", "Yan Shao - Anak Tungku Hitam", {
        "hair": hx("#241f2b"), "hair_style": "short", "robe_dark": hx("#3a2418"),
        "robe_light": hx("#7a4a2a"), "accent": ORANGE, "prop": "hammer", "soot": True,
    }))
    manifest.append(portrait("chu_feng", "Chu Feng - Pedang Pemutus Jembatan", {
        "hair": INK_BLACK, "hair_style": "short", "robe_dark": hx("#2a1b22"),
        "robe_light": hx("#6b2f38"), "accent": GOLD, "prop": "sword", "beard": True,
    }))
    manifest.append(portrait("shen_yao", "Shen Yao - Tabib Seribu Ranjang", {
        "hair": hx("#d9d6cc"), "hair_style": "bun", "robe_dark": TEAL_D,
        "robe_light": hx("#4b7f86"), "accent": GREEN_L, "prop": "jar",
    }))
    return manifest