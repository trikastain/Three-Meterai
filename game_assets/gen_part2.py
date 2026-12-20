#!/usr/bin/env python3
"""Sacred/forbidden places (Chapter 22) — 48x48 icons."""

import os
from PIL import Image, ImageDraw

import gen_part1 as g
from gen_part1 import (new, ellipse, rect, line, poly, ring, add_outline, save, ROOT,
                      INK, INK2, SOOT, SKIN, WHITE, WHITE_S, CREAM, PAPER, INK_BLACK,
                      INDIGO, INDIGO_L, INDIGO_D, TEAL, TEAL_L, TEAL_D, CRIMSON,
                      CRIMSON_L, CRIMSON_D, GOLD, GOLD_L, GOLD_D, ORANGE, ORANGE_L,
                      CYAN, CYAN_D, CYAN_L, BLUE, BLUE_L, GREEN, GREEN_L, GREEN_D,
                      GRAY, GRAY_D, GRAY_DD, STONE, WATER, WATER_L, WATER_D, SNOW,
                      hx, rgba)


def _icon(fname, title, code, desc, draw_fn):
    im, d = new(48, 48)
    draw_fn(d)
    im = add_outline(im, INK, 2)
    save(im, os.path.join(ROOT, "places", fname + ".png"))
    return {"file": f"places/{fname}.png", "title": title, "code": code,
            "size": [48, 48], "source": f"Ch. 22, {code}", "desc": desc}


def ts01(d):
    # roof
    poly(d, [(6, 14), (24, 2), (42, 14)], fill=GRAY_DD)
    rect(d, [(22, 0), (26, 4)], fill=GOLD_D)
    # posts
    rect(d, [(13, 12), (18, 34)], fill=GRAY_D)
    rect(d, [(30, 12), (35, 34)], fill=GRAY_D)
    # basin
    ellipse(d, [6, 24, 42, 46], fill=GRAY_DD)
    ellipse(d, [10, 28, 38, 44], fill=WATER_D)
    ellipse(d, [13, 30, 35, 42], fill=WATER)
    ellipse(d, [17, 33, 24, 39], fill=WATER_L)
    # ladder
    line(d, [(22, 30), (22, 44)], fill=WHITE_S, width=1)
    line(d, [(26, 30), (26, 44)], fill=WHITE_S, width=1)
    for y in range(32, 44, 4):
        line(d, [(22, y), (26, y)], fill=WHITE_S, width=1)


def ts02(d):
    # three steps
    poly(d, [(2, 42), (46, 42), (38, 32), (10, 32)], fill=GRAY_DD)
    poly(d, [(10, 32), (38, 32), (31, 22), (17, 22)], fill=GRAY)
    poly(d, [(17, 22), (31, 22), (26, 12), (22, 12)], fill=STONE)
    # nine breaths
    for i in range(3):
        for j in range(3):
            x = 19 + j * 4
            y = 14 + i * 3
            rect(d, [x, y, x + 2, y + 2], fill=GOLD_L if (i + j) % 2 == 0 else GOLD_D)
    # railing
    line(d, [(4, 30), (8, 26)], fill=INK2, width=1)
    line(d, [(44, 30), (40, 26)], fill=INK2, width=1)


def ts04(d):
    # rim and water
    ellipse(d, [4, 12, 44, 44], fill=GRAY_DD)
    ellipse(d, [8, 16, 40, 42], fill=WATER_D)
    ellipse(d, [11, 19, 37, 40], fill=WATER)
    # ripples (no reflection)
    d.arc([14, 24, 34, 36], 200, 340, fill=WATER_L, width=1)
    d.arc([20, 27, 30, 34], 200, 340, fill=CYAN_L, width=1)
    # dashed line: nothing reflected
    for x in (16, 21, 26, 31):
        rect(d, [x, 30, x + 2, 31], fill=(200, 240, 255, 160))
    # small stone
    ellipse(d, [26, 30, 34, 36], fill=STONE)
    ellipse(d, [27, 31, 33, 35], fill=GRAY)


def ts07(d):
    # crater rocks
    poly(d, [(4, 44), (10, 26), (20, 20), (34, 22), (44, 44)], fill=GRAY_DD)
    ellipse(d, [14, 34, 34, 46], fill=GRAY_D)
    # furnace
    rect(d, [(16, 22), (32, 40)], fill=INK2)
    ellipse(d, [(19, 26), (29, 40)], fill=INK)
    ellipse(d, [(21, 29), (27, 38)], fill=ORANGE)
    ellipse(d, [(22, 31), (26, 36)], fill=ORANGE_L)
    # flame
    poly(d, [(24, 4), (29, 14), (34, 22), (24, 24), (14, 22), (19, 14)], fill=ORANGE)
    poly(d, [(24, 10), (27, 18), (31, 22), (24, 23), (17, 22), (21, 18)], fill=ORANGE_L)
    # embers
    for x, y in ((12, 20), (36, 18), (18, 14), (32, 14)):
        rect(d, [x, y, x + 2, y + 2], fill=GOLD_L)


def ts09(d):
    # ground
    ellipse(d, [4, 40, 44, 48], fill=GREEN_D)
    # trunk
    rect(d, [(22, 26), (26, 46)], fill=hx("#6b4a33"))
    # foliage
    poly(d, [(8, 44), (24, 20), (40, 44)], fill=GREEN_D)
    poly(d, [(12, 36), (24, 14), (36, 36)], fill=GREEN)
    poly(d, [(16, 30), (24, 8), (32, 30)], fill=GREEN_L)
    # snow
    line(d, [(16, 20), (24, 12)], fill=SNOW, width=2)
    line(d, [(24, 12), (32, 20)], fill=SNOW, width=2)
    line(d, [(20, 34), (24, 22)], fill=SNOW, width=2)
    line(d, [(24, 22), (28, 34)], fill=SNOW, width=2)
    line(d, [(12, 40), (24, 26)], fill=SNOW, width=1)
    line(d, [(36, 40), (24, 26)], fill=SNOW, width=1)


def ts10(d):
    # water
    ellipse(d, [2, 10, 46, 46], fill=WATER_D)
    ellipse(d, [8, 16, 40, 44], fill=WATER)
    # island
    ellipse(d, [12, 24, 36, 46], fill=GREEN_D)
    ellipse(d, [15, 26, 33, 44], fill=GREEN)
    # oath tablet
    rect(d, [(20, 22), (28, 38)], fill=GOLD_D)
    rect(d, [(21, 23), (27, 37)], fill=CREAM)
    line(d, [(22, 28), (26, 28)], fill=INK2, width=1)
    line(d, [(22, 32), (26, 32)], fill=INK2, width=1)
    line(d, [(22, 36), (25, 36)], fill=INK2, width=1)
    # flag
    rect(d, [(32, 14), (33, 26)], fill=WHITE_S)
    poly(d, [(33, 15), (41, 19), (33, 23)], fill=GOLD_L)
    # waves
    d.arc([10, 30, 20, 40], 200, 340, fill=WATER_L, width=1)
    d.arc([(28, 30), (38, 40)], 200, 340, fill=WATER_L, width=1)


def ts11(d):
    # ground
    rect(d, [(2, 44), (46, 47)], fill=GREEN_D)
    # roots
    line(d, [(24, 48), (24, 30)], fill=GREEN_D, width=5)
    line(d, [(24, 34), (12, 24)], fill=GREEN, width=4)
    line(d, [(24, 32), (20, 18)], fill=GREEN_L, width=3)
    line(d, [(24, 30), (36, 20)], fill=GREEN, width=4)
    line(d, [(24, 36), (40, 32)], fill=GREEN_D, width=3)
    line(d, [(20, 24), (14, 16)], fill=GREEN_L, width=2)
    line(d, [(36, 22), (42, 14)], fill=GREEN_L, width=2)
    # doorways (dark arches with gold frames)
    for cx, cy in ((16, 30), (24, 26), (34, 30)):
        ellipse(d, [cx - 4, cy - 6, cx + 4, cy + 8], fill=INK)
        ellipse(d, [cx - 3, cy - 5, cx + 3, cy + 7], fill=GOLD_D)
        ellipse(d, [cx - 2, cy - 4, cx + 2, cy + 6], fill=hx("#0d0b12"))


def ts12(d):
    # storm cloud
    ellipse(d, [6, 6, 26, 18], fill=GRAY_D)
    ellipse(d, [18, 4, 36, 16], fill=GRAY)
    # stairs
    rect(d, [(4, 36), (20, 42)], fill=GRAY_DD)
    rect(d, [(16, 30), (32, 36)], fill=GRAY)
    rect(d, [(28, 24), (44, 30)], fill=STONE)
    rect(d, [(40, 18), (56, 24)], fill=hx("#b9b9c0"))
    # lightning
    poly(d, [(34, 6), (27, 22), (33, 22), (29, 38), (41, 20), (35, 20), (41, 6)], fill=GOLD_L)
    line(d, [(34, 6), (27, 22)], fill=GOLD_D, width=1)
    line(d, [(41, 20), (35, 20)], fill=GOLD_D, width=1)
    # rain
    for x, y in ((10, 24), (16, 28), (46, 26), (44, 32)):
        line(d, [(x, y), (x - 2, y + 5)], fill=WHITE_S, width=1)


def ts13(d):
    # ice pool
    ellipse(d, [3, 12, 45, 45], fill=hx("#9fc9d8"))
    ellipse(d, [7, 16, 41, 43], fill=hx("#cfe8f2"))
    ellipse(d, [11, 20, 37, 41], fill=hx("#e2f2f8"))
    # cracks
    line(d, [(24, 22), (18, 30), (22, 36)], fill=hx("#7fa8b8"), width=1)
    line(d, [(24, 22), (30, 28)], fill=hx("#7fa8b8"), width=1)
    line(d, [(24, 30), (20, 38)], fill=hx("#7fa8b8"), width=1)
    # shards
    poly(d, [(12, 34), (15, 26), (18, 34)], fill=SNOW)
    poly(d, [(30, 32), (33, 24), (36, 32)], fill=SNOW)
    poly(d, [(22, 38), (24, 33), (26, 38)], fill=SNOW)
    # whisper sparkles
    for x, y in ((14, 20), (34, 22), (20, 26)):
        rect(d, [x, y, x + 1, y], fill=CYAN_L)


def ts17(d):
    # dam wall
    poly(d, [(2, 46), (46, 46), (42, 18), (4, 18)], fill=GRAY_DD)
    poly(d, [(4, 18), (42, 18), (40, 22), (6, 22)], fill=STONE)
    # ruined top
    rect(d, [(6, 12), (16, 20)], fill=GRAY_D)
    rect(d, [(28, 10), (38, 20)], fill=GRAY_DD)
    rect(d, [(40, 16), (44, 22)], fill=GRAY_D)
    # arch / spillway
    poly(d, [(16, 46), (16, 26), (24, 20), (32, 26), (32, 46)], fill=INK2)
    ellipse(d, [(19, 28), (29, 44)], fill=WATER_D)
    ellipse(d, [(21, 31), (27, 42)], fill=WATER)
    line(d, [(22, 34), (22, 44)], fill=WATER_L, width=1)
    line(d, [(26, 33), (26, 44)], fill=WATER_L, width=1)
    # rubble
    for x, y in ((10, 44), (38, 44), (14, 46), (34, 46)):
        rect(d, [x, y, x + 3, y + 3], fill=GRAY_D)


def build_places():
    out = []
    out.append(_icon("ts01_sumur_nadi_pertama", "Sumur Nadi Pertama", "TS01",
                    "Baishan / Xueling / Baishi - acuan pengukuran qi tanah, 1 TM.",
                    ts01))
    out.append(_icon("ts02_teras_sembilan_napas", "Teras Sembilan Napas", "TS02",
                    "Yunzhou / Lingyun / Yunmen - sumpah pengawal Pedang Awan 221.",
                    ts02))
    out.append(_icon("ts04_lubuk_cermin_tanpa_bayang", "Lubuk Cermin Tanpa Bayang", "TS04",
                    "Jinheng / Jinghu / Yinbo - permukaan tenang untuk bandingkan pantulan qi.",
                    ts04))
    out.append(_icon("ts07_kawah_tungku_pertama", "Kawah Tungku Pertama", "TS07",
                    "Chiyan / Honglu / Huokou - simbol perjuangan keselamatan 498.",
                    ts07))
    out.append(_icon("ts09_lembah_pinus_putih", "Lembah Pinus Putih", "TS09",
                    "Baishan / Yufeng / Songya - tempat pemulihan, dilindungi 397.",
                    ts09))
    out.append(_icon("ts10_pulau_sumpah", "Pulau Sumpah", "TS10",
                    "Danau Cermin - perundingan 1 TM dan Kuil Tiga Meterai.",
                    ts10))
    out.append(_icon("ts11_akar_seribu_pintu", "Akar Seribu Pintu", "TS11",
                    "Shanyue / Yuesen / Gumu - jaringan akar di bawah Kuil Akar Seribu.",
                    ts11))
    out.append(_icon("ts12_tangga_guntur", "Tangga Guntur", "TS12",
                    "Tianlu / Leiyuan / Leigu - jalur evakuasi pasca-badai 615.",
                    ts12))
    out.append(_icon("ts13_telaga_es_berbisik", "Telaga Es Berbisik", "TS13",
                    "Xuelang / Bingyuan / Bingchi - sumber air musim dingin, penyatuan 487.",
                    ts13))
    out.append(_icon("ts17_reruntuhan_bendungan_ketujuh", "Reruntuhan Bendungan Ketujuh", "TS17",
                    "Lushui / Nanhe / Hedao - pintu air dibuka Mo Yeyan 7 STM.",
                    ts17))
    return out