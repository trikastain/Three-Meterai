#!/usr/bin/env python3
"""Items (Ch. 12/13/57), tileset (Ch. 63/87/88), sect emblems (Ch. 17),
world map (Ch. 4/28/47/51), sheets and manifest."""

import json
import os
import random
from PIL import Image, ImageDraw, ImageFont

import gen_part1 as g
from gen_part1 import (new, ellipse, rect, line, poly, ring, add_outline, save, ROOT,
                      INK, INK2, SOOT, SKIN, WHITE, WHITE_S, CREAM, PAPER, INK_BLACK,
                      INDIGO, INDIGO_L, INDIGO_D, TEAL, TEAL_L, TEAL_D, CRIMSON,
                      CRIMSON_L, CRIMSON_D, GOLD, GOLD_L, GOLD_D, ORANGE, ORANGE_L,
                      CYAN, CYAN_D, CYAN_L, BLUE, BLUE_L, GREEN, GREEN_L, GREEN_D,
                      GRAY, GRAY_D, GRAY_DD, STONE, WATER, WATER_L, WATER_D, SNOW,
                      hx, rgba)


def _icon(fname, title, source, desc, draw_fn, size=32, width=2):
    im, d = new(size, size)
    draw_fn(d)
    im = add_outline(im, INK, width)
    save(im, os.path.join(ROOT, "items", fname + ".png"))
    return {"file": f"items/{fname}.png", "title": title, "size": [size, size],
            "source": source, "desc": desc}


# ── items ──────────────────────────────────────────────────────────────────
def item_sword(d):
    # diagonal qi sword, bottom-left -> top-right
    poly(d, [(6, 26), (12, 30), (26, 12), (22, 8)], fill=CYAN)
    poly(d, [(12, 30), (16, 33), (28, 15), (26, 12)], fill=CYAN_L)
    rect(d, [(22, 8), (28, 14)], fill=WHITE)
    poly(d, [(12, 26), (20, 22), (22, 26), (14, 30)], fill=GOLD_D)
    rect(d, [(10, 28), (22, 33)], fill=hx("#6b3f24"))
    ellipse(d, [(7, 24), (14, 31)], fill=GOLD)
    poly(d, [(22, 8), (26, 12), (22, 14)], fill=WHITE)


def item_scroll(d):
    # parchment scroll with qi runes
    rect(d, [(8, 8), (24, 24)], fill=CREAM)
    rect(d, [(9, 9), (23, 23)], fill=PAPER)
    ellipse(d, [(4, 10), (12, 22)], fill=hx("#c9b58c"))
    ellipse(d, [(20, 10), (28, 22)], fill=hx("#c9b58c"))
    ellipse(d, [(6, 12), (10, 20)], fill=hx("#b8a478"))
    ellipse(d, [(22, 12), (26, 20)], fill=hx("#b8a478"))
    for y in (12, 16, 20):
        line(d, [(12, y), (20, y)], fill=INK2, width=1)
    for x, y in ((14, 13), (17, 17), (14, 21)):
        rect(d, [x, y, x + 2, y + 2], fill=CYAN_D)
    rect(d, [(22, 14), (28, 18)], fill=GOLD_D)


def item_herb(d):
    # root + leaves
    poly(d, [(14, 26), (18, 18), (22, 26)], fill=hx("#c9a26a"))
    poly(d, [(16, 24), (18, 18), (20, 24)], fill=hx("#d9b87a"))
    poly(d, [(10, 12), (24, 10), (20, 22), (12, 22)], fill=GREEN)
    poly(d, [(16, 8), (30, 12), (24, 24), (18, 20)], fill=GREEN_L)
    poly(d, [(8, 18), (16, 16), (14, 26)], fill=GREEN_D)
    for x, y in ((12, 14), (22, 14), (18, 20)):
        rect(d, [x, y, x + 2, y + 2], fill=WHITE_S)


def item_crystal(d):
    # three qi crystals
    poly(d, [(16, 6), (24, 22), (16, 26), (8, 22)], fill=CYAN)
    poly(d, [(16, 6), (18, 14), (16, 26), (12, 22)], fill=CYAN_L)
    poly(d, [(8, 22), (16, 26), (16, 30), (6, 28)], fill=CYAN_D)
    poly(d, [(22, 14), (28, 24), (22, 28), (18, 22)], fill=CYAN)
    poly(d, [(22, 14), (24, 20), (22, 28), (19, 22)], fill=hx("#b9fff1"))
    rect(d, [(12, 28), (24, 31)], fill=INK2)


def item_book(d):
    # closed index book
    rect(d, [(6, 10), (26, 24)], fill=CRIMSON_D)
    rect(d, [(8, 12), (24, 22)], fill=CRIMSON)
    rect(d, [(10, 14), (22, 20)], fill=CREAM)
    rect(d, [(12, 16), (20, 18)], fill=INK2)
    rect(d, [(14, 12), (18, 14)], fill=GOLD_D)
    rect(d, [(20, 10), (26, 24)], fill=INK2)


def item_coin(d):
    # 1 TM coin
    ellipse(d, [(6, 6), (26, 26)], fill=GOLD_D)
    ellipse(d, [(9, 9), (23, 23)], fill=GOLD)
    ellipse(d, [(12, 12), (20, 20)], fill=GOLD_L)
    for x, y in ((14, 13), (19, 17), (14, 20)):
        rect(d, [x, y, x + 2, y + 2], fill=CRIMSON_D)
    rect(d, [(15, 10), (16, 11)], fill=WHITE)


def item_key(d):
    # bronze key
    ellipse(d, [(8, 6), (20, 18)], fill=INK2)
    ellipse(d, [(11, 9), (17, 15)], fill=hx("#8a6a3a"))
    rect(d, [(18, 14), (28, 19)], fill=hx("#a9824f"))
    rect(d, [(24, 18), (28, 24)], fill=hx("#a9824f"))
    rect(d, [(26, 20), (30, 25)], fill=hx("#a9824f"))
    rect(d, [(19, 15), (27, 18)], fill=GOLD_L)


def item_potion(d):
    # medicine flask
    poly(d, [(14, 4), (18, 4), (18, 10), (24, 24), (24, 28), (8, 28), (8, 24), (14, 10)], fill=hx("#bfe8f2"))
    rect(d, [(12, 2), (20, 6)], fill=hx("#6b4a33"))
    ellipse(d, [(10, 22), (22, 30)], fill=hx("#8fd0a0"))
    ellipse(d, [(12, 24), (20, 28)], fill=GREEN_L)
    for x, y in ((13, 18), (18, 20), (16, 25)):
        ellipse(d, [x, y, x + 3, y + 3], fill=GREEN)
    rect(d, [(15, 10), (17, 14)], fill=hx("#bfe8f2"))


def build_items():
    out = []
    out.append(_icon("qi_sword", "Pedang Qi", "Ch. 57 (senjata) / Ch. 3 (qi)",
                    "Pedang pendek dengan bilah qi sian; senjata khusus militia.",
                    item_sword))
    out.append(_icon("scroll_qi", "Scroll Nadi", "Ch. 12/13 (tanaman/hewan qi) / Ch. 57",
                    "Scroll parchment bertuliskan runes qi untuk larut/pelatihan.",
                    item_scroll))
    out.append(_icon("herb_qi", "Herba Qi", "Ch. 12 / Ch. 73 (flora berqi)",
                    "Tanaman qi: akar cokelat dan daun hijau untuk obat.",
                    item_herb))
    out.append(_icon("qi_crystal", "Kristal Qi", "Ch. 3 / Ch. 57 (benda pusaka)",
                    "Kristal qi sian, sumber energi kecil untuk skill.",
                    item_crystal))
    out.append(_icon("buku_index", "Buku Indeks", "Ch. 41/91 (identitas & arsip)",
                    "Buku indeks resmi Tiga Meterai, berukuran rimbang.",
                    item_book))
    out.append(_icon("koin_1tm", "Koin 1 TM", "Ch. 50 (mata uang 1 TM)",
                    "Koin emas dengan tanda tiga bergulir satuan mata uang.",
                    item_coin))
    out.append(_icon("kunci_bronze", "Kunci Perunggu", "Ch. 57/92 (perjanjian & akses)",
                    "Kunci perunggu untuk gerbang arsip dan perjanjian.",
                    item_key))
    out.append(_icon("obat_calon", "Obat Calon", "Ch. 79 (obat/tabib)",
                    "Flask obat calon dengan cairan hijau dan herba.",
                    item_potion))
    return out


# ── tiles (16x16) ──────────────────────────────────────────────────────────
def _tile(fname, draw_fn):
    im, d = new(16, 16)
    draw_fn(d)
    save(im, os.path.join(ROOT, "tiles", fname + ".png"))
    return {"file": f"tiles/{fname}.png", "size": [16, 16]}


def t_grass(d):
    rect(d, [0, 0, 15, 15], fill=GREEN)
    for y in range(0, 16, 2):
        for x in range(0, 16, 2):
            if (x + y) % 4 == 0:
                rect(d, [x, y, x + 1, y + 1], fill=GREEN_D)
    for x, y in ((3, 5), (10, 11), (6, 13)):
        rect(d, [x, y, x + 1, y], fill=GREEN_L)


def t_grass_dark(d):
    rect(d, [0, 0, 15, 15], fill=GREEN_D)
    for y in range(0, 16, 2):
        for x in range(0, 16, 2):
            if (x + y) % 4 == 0:
                rect(d, [x, y, x + 1, y + 1], fill=hx("#39552a"))
    for x, y in ((5, 3), (12, 8)):
        rect(d, [x, y, x + 1, y + 1], fill=GREEN)


def t_dirt(d):
    rect(d, [0, 0, 15, 15], fill=hx("#a97b4f"))
    for y in range(0, 16, 2):
        for x in range(0, 16, 2):
            if (x * 3 + y) % 5 == 0:
                rect(d, [x, y, x + 1, y + 1], fill=hx("#8f6440"))
    for x, y in ((2, 7), (9, 2), (13, 11)):
        rect(d, [x, y, x + 1, y + 1], fill=hx("#c09a6a"))


def t_sand(d):
    rect(d, [0, 0, 15, 15], fill=hx("#d9c48a"))
    for y in range(0, 16, 2):
        for x in range(0, 16, 2):
            if (x + y * 2) % 6 == 0:
                rect(d, [x, y, x + 1, y + 1], fill=hx("#c2aa74"))
    for x, y in ((4, 4), (11, 9), (7, 13)):
        rect(d, [x, y, x + 1, y + 1], fill=hx("#e6d6a8"))


def t_water(d):
    rect(d, [0, 0, 15, 15], fill=WATER)
    for y in range(1, 16, 4):
        rect(d, [0, y, 15, y + 1], fill=WATER_L)
    for x, y in ((3, 6), (11, 10), (6, 13)):
        rect(d, [x, y, x + 1, y + 1], fill=WATER_D)


def t_deep_water(d):
    rect(d, [0, 0, 15, 15], fill=WATER_D)
    for y in range(2, 16, 4):
        rect(d, [0, y, 15, y + 1], fill=hx("#244864"))
    for x, y in ((4, 4), (9, 9), (13, 13)):
        rect(d, [x, y, x + 1, y + 1], fill=WATER)


def t_bamboo(d):
    rect(d, [0, 0, 15, 15], fill=hx("#39552a"))
    for x in (4, 9, 13):
        rect(d, [x, 0, x + 1, 15], fill=hx("#8fbf5f"))
        for y in range(2, 16, 6):
            rect(d, [x - 1, y, x + 2, y + 1], fill=hx("#4d7a3a"))
    rect(d, [7, 0, 8, 15], fill=hx("#5d8a3c"))


def t_tree(d):
    # trunk
    rect(d, [(7, 8), (10, 15)], fill=hx("#6b4a33"))
    # canopy
    ellipse(d, [(2, 4), (14, 14)], fill=GREEN_D)
    ellipse(d, [(6, 1), (18, 12)], fill=GREEN)
    ellipse(d, [(9, 3), (20, 12)], fill=GREEN_L)
    ellipse(d, [(4, 10), (12, 16)], fill=GREEN_D)


def t_path(d):
    rect(d, [0, 0, 15, 15], fill=hx("#a97b4f"))
    # stones
    for x, y, w, h in ((2, 3, 6, 4), (9, 8, 6, 5), (4, 12, 7, 3)):
        ellipse(d, [x, y, x + w, y + h], fill=GRAY_DD)
        ellipse(d, [x + 1, y + 1, x + w - 1, y + h - 1], fill=GRAY)
        rect(d, [x + 1, y + 1, x + w - 2, y + 1], fill=STONE)


def t_brick(d):
    rect(d, [0, 0, 15, 15], fill=hx("#7a4a3e"))
    for row in range(2):
        y0 = row * 8
        offset = 0 if row % 2 == 0 else 4
        for col in range(-1, 2):
            x0 = col * 8 + offset
            rect(d, [x0 + 1, y0 + 1, x0 + 7, y0 + 7], fill=hx("#b06a5a"))
            rect(d, [x0 + 2, y0 + 2, x0 + 6, y0 + 4], fill=hx("#c07a68"))


def t_planks(d):
    rect(d, [0, 0, 15, 15], fill=hx("#a97b4f"))
    for y in (0, 4, 8, 12):
        rect(d, [0, y, 15, y + 1], fill=hx("#6b4a2f"))
    for x, y in ((3, 2), (10, 6), (5, 10), (12, 14)):
        rect(d, [x, y, x + 2, y], fill=hx("#8f6440"))


def t_mountain(d):
    rect(d, [0, 0, 15, 15], fill=hx("#6a6a72"))
    poly(d, [(0, 16), (6, 4), (11, 10), (15, 0)], fill=STONE)
    poly(d, [(6, 4), (11, 10), (6, 10)], fill=hx("#b9b9c0"))
    poly(d, [(8, 8), (11, 4), (14, 10)], fill=hx("#8e8e96"))
    poly(d, [(9, 6), (11, 8), (10, 9)], fill=SNOW)


def t_snow(d):
    rect(d, [0, 0, 15, 15], fill=SNOW)
    for y in range(0, 16, 2):
        for x in range(0, 16, 2):
            if (x * y) % 7 == 0:
                rect(d, [x, y, x + 1, y + 1], fill=hx("#cfe0ea"))
    for x, y in ((3, 5), (11, 3), (7, 11), (13, 12)):
        rect(d, [x, y, x + 1, y + 1], fill=hx("#a8d4e6"))


def t_roof(d):
    rect(d, [0, 0, 15, 15], fill=CRIMSON_D)
    for row in range(3):
        y0 = row * 5
        offset = 0 if row % 2 == 0 else 4
        for col in range(-1, 3):
            x0 = col * 8 + offset
            xa, xb = max(0, x0 + 1), min(15, x0 + 7)
            if xb >= xa:
                rect(d, [xa, y0 + 1, xb, y0 + 4], fill=CRIMSON if row % 2 == 0 else CRIMSON_L)
                rect(d, [xa + 1, y0 + 2, max(xa + 1, xb - 1), y0 + 3], fill=hx("#c07a68"))


def build_tiles():
    out = []
    for fn, name in ((t_grass, "grass"), (t_grass_dark, "grass_dark"), (t_dirt, "dirt"),
                    (t_sand, "sand"), (t_water, "water"), (t_deep_water, "deep_water"),
                    (t_bamboo, "bamboo"), (t_tree, "tree"), (t_path, "stone_path"),
                    (t_brick, "brick_floor"), (t_planks, "wooden_planks"),
                    (t_mountain, "mountain"), (t_snow, "snow"), (t_roof, "roof_tile")):
        out.append(_tile(name, fn))
    return out


# ── emblems (48x48) ────────────────────────────────────────────────────────
def _shield(d, fill, line_col=INK):
    poly(d, [(24, 3), (43, 12), (43, 28), (24, 45), (5, 28), (5, 12)], fill=fill, outline=line_col, width=2)
    poly(d, [(24, 8), (38, 14), (38, 28), (24, 41), (10, 28), (10, 14)], fill=None, outline=line_col, width=1)


def em_cloud_sword(d):
    _shield(d, INDIGO_D)
    # sword
    poly(d, [(14, 34), (34, 14), (40, 20), (20, 38)], fill=hx("#b9c2cc"))
    poly(d, [(14, 34), (20, 28), (34, 14), (28, 20)], fill=WHITE)
    rect(d, [(30, 28), (38, 36)], fill=GOLD_D)
    rect(d, [(33, 31), (35, 39)], fill=hx("#6b3f24"))
    # clouds
    d.arc([8, 26, 24, 40], 0, 180, fill=WHITE, width=2)
    d.arc([28, 24, 44, 38], 0, 180, fill=WHITE, width=2)


def em_red_kiln(d):
    _shield(d, CRIMSON_D)
    # kiln arch
    rect(d, [(16, 22), (32, 42)], fill=INK2)
    ellipse(d, [(19, 26), (29, 42)], fill=INK)
    ellipse(d, [(21, 30), (27, 40)], fill=ORANGE)
    ellipse(d, [(22, 33), (26, 38)], fill=ORANGE_L)
    # flame
    poly(d, [(24, 8), (28, 18), (34, 24), (24, 26), (14, 24), (20, 18)], fill=ORANGE)
    poly(d, [(24, 14), (26, 20), (30, 24), (24, 25), (18, 20)], fill=ORANGE_L)


def em_black_ash(d):
    _shield(d, hx("#17131c"))
    # ash swirls
    d.arc([12, 16, 36, 36], 180, 360, fill=hx("#6a6a72"), width=2)
    d.arc([16, 20, 32, 36], 180, 360, fill=hx("#8e8e96"), width=1)
    # ember
    ellipse(d, [(21, 26), (27, 34)], fill=ORANGE)
    ellipse(d, [(23, 29), (25, 32)], fill=ORANGE_L)
    # crown points
    poly(d, [(18, 14), (22, 6), (26, 14)], fill=hx("#8e8e96"))
    poly(d, [(26, 14), (30, 6), (34, 14)], fill=hx("#8e8e96"))


def em_blood_thread(d):
    _shield(d, hx("#241b22"))
    # needle
    line(d, [(12, 34), (30, 16)], fill=hx("#b9b9c0"), width=2)
    ellipse(d, [(28, 12), (34, 18)], fill=INK2)
    # thread
    line(d, [(12, 34), (18, 26), (24, 24), (30, 16)], fill=CRIMSON_L, width=1)
    # blood drop
    poly(d, [(34, 28), (39, 34), (34, 40), (29, 34)], fill=CRIMSON)
    ellipse(d, [(31, 31), (37, 37)], fill=CRIMSON_L)


def build_emblems():
    out = []
    for fn, name, title, src, desc in (
        (em_cloud_sword, "sk01_perguruan_pedang_awan", "SK01 - Perguruan Pedang Awan",
         "Ch. 17, SK01", "Sekte putih; pedang lurus untuk perubahan sudut."),
        (em_red_kiln, "sk03_sekte_tungku_merah", "SK03 - Sekte Tungku Merah",
         "Ch. 17, SK03", "Sekte abu-abu; tungku dan pengelolaan panas/kerja."),
        (em_black_ash, "sk19_balai_bara_hitam", "SK19 - Balai Bara Hitam",
         "Ch. 17, SK19", "Organisasi hitam; abu bara dan pengelolaan area terlarang."),
        (em_blood_thread, "sk20_sekte_benang_darah", "SK20 - Sekte Benang Darah",
         "Ch. 17, SK20", "Organisasi hitam; benang darah dan jaringan utang."),
    ):
        im, d = new(48, 48)
        fn(d)
        im = add_outline(im, INK, 2)
        save(im, os.path.join(ROOT, "emblems", name + ".png"))
        out.append({"file": f"emblems/{name}.png", "title": title, "size": [48, 48],
                   "source": src, "desc": desc})
    return out


# ── map (256x256) ──────────────────────────────────────────────────────────
DIGITS = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "001", "001"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
}


def _digit(d, x, y, n, scale=2, color=WHITE):
    s = str(n)
    w = len(s) * 3 * scale
    for i, ch in enumerate(s):
        for ry, row in enumerate(DIGITS[ch]):
            for rx, v in enumerate(row):
                if v == "1":
                    rect(d, [x + i * 3 * scale + rx * scale, y + ry * scale,
                             x + i * 3 * scale + rx * scale + scale - 1,
                             y + ry * scale + scale - 1], fill=color)


def build_map():
    W = H = 256
    im, d = new(W, H)
    # sea
    rect(d, [0, 0, W - 1, H - 1], fill=hx("#2b5f8a"))
    for y in range(4, H, 12):
        line(d, [(0, y), (W - 1, y)], fill=(43, 95, 138, 160), width=1)
    # landmasses
    poly(d, [(-8, 90), (30, 60), (80, 70), (110, 110), (90, 170), (40, 210), (-8, 200)],
         fill=GREEN_D, outline=hx("#2f4522"), width=2)
    poly(d, [(120, 130), (170, 110), (220, 140), (240, 200), (180, 230), (130, 200)],
         fill=GREEN, outline=hx("#3f5f2b"), width=2)
    ellipse(d, [(180, 40), (240, 90)], fill=GREEN_D, outline=hx("#2f4522"), width=2)
    ellipse(d, [(20, 160), (70, 210)], fill=GREEN, outline=hx("#3f5f2b"), width=2)
    # river
    line(d, [(70, 120), (90, 150), (110, 170), (140, 190), (180, 210)], fill=BLUE_L, width=4)
    line(d, [(150, 80), (170, 110), (190, 140)], fill=BLUE_L, width=3)
    # mountains
    for x, y, s in ((40, 90, 16), (90, 140, 20), (150, 120, 18), (210, 170, 22), (60, 190, 14)):
        poly(d, [(x - s, y + s), (x, y - s), (x + s, y + s)], fill=STONE, outline=INK2, width=1)
        poly(d, [(x - s // 2, y - s // 2), (x, y - s), (x + s // 2, y - s // 2)], fill=SNOW)
    # forest clusters
    random.seed(99)
    for _ in range(60):
        x = random.randint(6, 250)
        y = random.randint(6, 250)
        # only inside rough land areas
        if (x < 110 and 60 < y < 210) or (120 < x < 240 and 110 < y < 230):
            r = random.randint(1, 3)
            ellipse(d, [x, y, x + r, y + r], fill=GREEN_L if random.random() < 0.5 else GREEN)
    # pins
    pins = [(40, 110, 1), (95, 150, 2), (150, 130, 3), (215, 180, 4),
            (220, 60, 5), (45, 185, 6), (120, 200, 7), (180, 90, 8),
            (90, 80, 9), (240, 220, 10)]
    for x, y, n in pins:
        ellipse(d, [x - 7, y - 7, x + 7, y + 7], fill=INK)
        ellipse(d, [x - 5, y - 5, x + 5, y + 5], fill=GOLD)
        _digit(d, x - 6, y - 5, n, 1, WHITE)
    # compass
    cx, cy = 30, 30
    poly(d, [(cx, cy - 14), (cx + 4, cy - 4), (cx + 14, cy), (cx + 4, cy + 4),
             (cx, cy + 14), (cx - 4, cy + 4), (cx - 14, cy), (cx - 4, cy - 4)], fill=GOLD, outline=INK)
    rect(d, [(cx - 1, cy - 14), (cx + 1, cy - 2)], fill=WHITE)
    # border
    rect(d, [2, 2, W - 3, H - 3], outline=INK, width=3)
    rect(d, [6, 6, W - 7, H - 7], outline=GOLD_D, width=1)
    save(im, os.path.join(ROOT, "map.png"))
    return {"file": "map.png", "title": "Peta kecil wilayah Tiga Meterai",
            "size": [256, 256], "source": "Ch. 4/28/47/51 (batas, jalur, atlas)",
            "desc": "Peta gaya top-down: daratan, sungai, gunung, hutan, 10 titik pin."}


# ── sheets ─────────────────────────────────────────────────────────────────
def _sheet(files, cols, cell, out, bg=(16, 18, 28, 255), padding=8):
    rows = (len(files) + cols - 1) // cols
    im = Image.new("RGBA", (cols * cell + (cols + 1) * padding, rows * cell + (rows + 1) * padding), bg)
    for i, f in enumerate(files):
        im2 = Image.open(f).convert("RGBA")
        x = padding + (i % cols) * (cell + padding)
        y = padding + (i // cols) * (cell + padding)
        im.alpha_composite(im2, (x, y))
    save(im, out)
    return im.size


def build_sheets(manifest):
    # sheets from the manifest, grouped by kind
    groups = {}
    for e in manifest:
        groups.setdefault(e["kind"], []).append(os.path.join(ROOT, e["file"]))
    sheets = {}
    if "portrait" in groups:
        sheets["portraits_sheet.png"] = _sheet(groups["portrait"], 4, 96,
                                              os.path.join(ROOT, "portraits_sheet.png"))
    if "place" in groups:
        sheets["places_sheet.png"] = _sheet(groups["place"], 5, 48,
                                          os.path.join(ROOT, "places_sheet.png"))
    if "item" in groups:
        sheets["items_sheet.png"] = _sheet(groups["item"], 4, 32,
                                         os.path.join(ROOT, "items_sheet.png"))
    if "emblem" in groups:
        sheets["emblems_sheet.png"] = _sheet(groups["emblem"], 4, 48,
                                           os.path.join(ROOT, "emblems_sheet.png"))
    if "tileset" in groups:
        sheets["tileset_sheet.png"] = _sheet(groups["tileset"], 7, 16,
                                           os.path.join(ROOT, "tileset_sheet.png"), padding=2)
    # master contact sheet with labels
    cols, cell = 4, 128
    rows = (len(manifest) + cols - 1) // cols
    im = Image.new("RGBA", (cols * cell + (cols + 1) * 12, rows * 150 + 12), (16, 18, 28, 255))
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None
    for i, e in enumerate(manifest):
        x = 12 + (i % cols) * (cell + 12)
        y = 12 + (i // cols) * 150
        d.rectangle([x, y, x + cell - 16, y + 140], outline=(60, 70, 100, 255), width=1)
        thumb = Image.open(os.path.join(ROOT, e["file"])).convert("RGBA")
        thumb.thumbnail((cell - 24, 110), Image.NEAREST)
        im.alpha_composite(thumb, (x + (cell - 24 - thumb.width) // 2, y + 4))
        label = e.get("title", e["file"])[:28]
        if font:
            d.text((x + 4, y + 116), label, fill=(230, 230, 240, 255), font=font)
    save(im, os.path.join(ROOT, "contact_sheet.png"))
    sheets["contact_sheet.png"] = im.size
    return sheets


def main():
    import gen_part2 as g2
    manifest = []
    for e in g.build_portraits():
        e["kind"] = "portrait"
        manifest.append(e)
    for e in g2.build_places():
        e["kind"] = "place"
        manifest.append(e)
    for e in build_items():
        e["kind"] = "item"
        manifest.append(e)
    for e in build_tiles():
        e["kind"] = "tileset"
        e["title"] = e["file"].split("/")[-1].replace(".png", "").replace("_", " ").title()
        e["desc"] = "Tile 16x16 untuk peta/desa/kota."
        manifest.append(e)
    for e in build_emblems():
        e["kind"] = "emblem"
        manifest.append(e)
    map_entry = build_map()
    map_entry["kind"] = "map"
    manifest.append(map_entry)

    sheets = build_sheets(manifest)

    # JSON manifest
    doc = {
        "project": "Jianghu Tiga Meterai - game assets",
        "source_repo": "https://github.com/trikastain/Three-Meterai",
        "source_markdown": "Jianghu_Tiga_Meterai_Lengkap (1).md",
        "style": "1:1 pixel art, transparent background, ink outline, no anti-aliasing",
        "pixelorama_ready": True,
        "count": len(manifest),
        "assets": manifest,
        "sheets": {k: list(v) for k, v in sheets.items()},
    }
    with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    # CSV manifest
    import csv
    with open(os.path.join(ROOT, "manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "file", "title", "code", "size", "source", "desc"])
        for e in manifest:
            w.writerow([e.get("kind", ""), e["file"], e.get("title", ""),
                       e.get("code", ""), "x".join(map(str, e["size"])),
                       e.get("source", ""), e.get("desc", "")])

    # README
    readme = """# Assets game - Jianghu Tiga Meterai

Kumpulan asset piksel 1:1 untuk adaptasi game dari kanon
[Jianghu Tiga Meterai](https://github.com/trikastain/Three-Meterai).
Semua gambar berlatar transparan, tanpa anti-aliasing, dan siap dibuka/diimpor
di Pixelorama (PNG murni, scale 1x).

## Isi

- `portraits/` - 8 potret 96x96 (H00, H05, H18, H22, H24, H27, H29, H31).
- `places/` - 10 ikon tempat sakral/terlarang 48x48 (TS01, TS02, TS04, TS07,
  TS09, TS10, TS11, TS12, TS13, TS17).
- `items/` - 8 ikon barang 32x32 (pedang qi, scroll, herba, kristal, buku,
  koin 1 TM, kunci perunggu, obat calon).
- `tiles/` - 14 tile 16x16 (grass, dirt, sand, water, bamboo, tree, path,
  brick, planks, mountain, snow, roof, dsb.).
- `emblems/` - 4 emblem sekte 48x48 (SK01, SK03, SK19, SK20).
- `map.png` - peta kecil 256x256 dengan 10 titik pin.
- `*_sheet.png` - lembar kumpulan tiap jenis.
- `contact_sheet.png` - pratinjau seluruh asset dengan label.
- `manifest.json` / `manifest.csv` - metadata, sumber bab/kode, dan ukuran.

## Sumber data

Semua nama, kode, dan konteks diambil dari kanon di repositori:
`Jianghu_Tiga_Meterai_Lengkap (1).md` (100 bab, tabel dunia).

Kode tokoh/tempat:
- H00 Chen Bei Xuan, H05 Chu Feng, H18 Shen Yao, H22 Shen Luhua,
  H24 Pei Suyun, H27 Xue Aran, H29 Guo Yanshu, H31 Yan Shao (Bab 21).
- TS01, TS02, TS04, TS07, TS09, TS10, TS11, TS12, TS13, TS17 (Bab 22).
- SK01, SK03, SK19, SK20 (Bab 17).
- Barang/peta merujuk Bab 3, 12, 13, 28, 47, 50, 51, 57, 73, 79, 87, 88, 91.

## Memakai di Pixelorama

1. Buka Pixelorama, File > Import (atau drag-drop PNG).
2. Set scale 1x dan interpolation Nearest neighbor.
3. Untuk tileset, import `tileset_sheet.png` lalu buka sebagai tile atlas
   (16x16 per sel, 7x2).
4. Untuk animasi/pose, pecah potret ke layer bila perlu; potret dibuat statis.

## Catatan

Asset digenerate dengan skrip deterministic (Pillow) pada grid piksel 1:1,
bukan dengan guillotine/resize; hasilnya tetap rasio piksel asli dan siap
diolah ulang di Pixelorama. `manifest.json` mencatat sumber tiap file.
"""
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    print("assets:", len(manifest))
    print("sheets:", sheets)


if __name__ == "__main__":
    main()