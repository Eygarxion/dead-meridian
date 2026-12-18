import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import mats as M
import decor as D
import citydecor as CD
import structdecor as SD
import nucleardecor as ND
import fairdecor as FD
from cells import QUAR, QUAR_SIGNS, QUAR_POSTERS
from core import Box, fbm3
from blocks import ASSETS, DATA, write

uvn = SD.uvn
grain = ND.grain
to_img = ND.to_img
paint = FD.paint
metal = FD.metal
timber = FD.timber
cloth = FD.cloth
shift = FD.shift
FRONT = ('south', 'east', 'west', 'up', 'down')

CONCRETE = (119, 121, 113)
OLIVE = (98, 107, 80)
CREAM = (181, 173, 152)
ASPHALT = (56, 59, 61)
WARN = (193, 163, 79)
RUST = (128, 92, 73)
MEDWHITE = (208, 206, 194)
TARP = (74, 106, 140)
ORANGE = (188, 106, 52)
MEDGREEN = (70, 128, 96)
TAN = (168, 150, 116)
DARK = (44, 46, 48)


def blotch(seed, level, size=16, rounds=3):
    r = np.random.RandomState(seed)
    field = r.rand(size, size)
    for _ in range(rounds):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
    return field > np.quantile(field, 1 - level)


def panel(kind, seed):
    yy, xx = np.mgrid[0:16, 0:16]
    c = np.ones((16, 16, 3)) * np.array(CONCRETE, dtype=float) + grain(seed, 6)[..., None]
    c += (blotch(seed + 1, 0.35)[..., None] * 7.0) - 3
    c[0, :] -= 16
    c[15, :] += 7
    c[:, 0] -= 12
    c[:, 15] -= 5
    for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
        c[y, x] -= 26
        c[y - 1, x] += 8
    if kind == 'stained':
        r = np.random.RandomState(seed + 2)
        for x in r.choice(16, 6, replace=False):
            length = r.randint(6, 16)
            for y in range(1, length):
                k = 1 - y / length
                c[y, x] = c[y, x] * (1 - 0.42 * k) + np.array((62, 58, 50)) * 0.42 * k
        rust = blotch(seed + 3, 0.08)
        rust[8:, :] = False
        c[rust] = c[rust] * 0.5 + np.array(RUST) * 0.5
    elif kind == 'cracked':
        r = np.random.RandomState(seed + 4)
        for _ in range(3):
            x, y = r.randint(2, 14), 0
            while y < 16 and 0 <= x < 16:
                c[y, x] = np.array((54, 54, 52))
                if x + 1 < 16:
                    c[y, x + 1] += 9
                y += 1
                x += r.choice([-1, 0, 0, 1])
        chip = blotch(seed + 5, 0.07)
        c[chip] = c[chip] * 0.6 + np.array((84, 80, 72)) * 0.4
    elif kind == 'hazard':
        band = (yy >= 5) & (yy <= 10)
        stripe = ((xx + yy) // 3) % 2 == 0
        worn = blotch(seed + 6, 0.3)
        y = np.array(WARN, dtype=float) + grain(seed + 7, 8)[..., None]
        k = np.array(ASPHALT, dtype=float) + grain(seed + 8, 5)[..., None]
        mark = np.where(stripe[..., None], y, k)
        keep = band & ~worn
        c[keep] = c[keep] * 0.18 + mark[keep] * 0.82
    elif kind == 'mossy':
        moss = blotch(seed + 9, 0.4)
        moss &= (yy + (blotch(seed + 10, 0.5) * 5)) > 6
        green = np.array((84, 104, 58), dtype=float) + grain(seed + 11, 12)[..., None]
        c[moss] = c[moss] * 0.25 + green[moss] * 0.75
        damp = blotch(seed + 12, 0.25)
        c[damp & ~moss] *= 0.86
    return to_img(c)


def tent_tex(color, seed, torn=False):
    yy, xx = np.mgrid[0:32, 0:32]
    c = np.ones((32, 32, 3)) * np.array(color, dtype=float)
    r = np.random.RandomState(seed)
    field = r.rand(32, 32)
    for _ in range(4):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
    field = (field - field.min()) / (field.max() - field.min())
    c *= (0.82 + 0.3 * field)[..., None]
    c += ((xx + yy) % 2)[..., None] * 4 - 2
    c[:, ::16] *= 0.84
    c[:, 1::16] *= 1.05
    c[::16, :] *= 0.9
    c *= (1 + np.sin(xx / 32 * np.pi * 4) * 0.035)[..., None]
    stain = field > 0.7
    c[stain] = c[stain] * 0.7 + np.array((84, 74, 58)) * 0.3
    low = yy > 26
    c[low] = c[low] * 0.82 + np.array((92, 80, 60)) * 0.18
    alpha = np.full((32, 32), 255.0)
    if torn:
        hole = r.rand(32, 32)
        for _ in range(5):
            hole = (hole + np.roll(hole, 1, 0) + np.roll(hole, -1, 0) + np.roll(hole, 1, 1) + np.roll(hole, -1, 1)) / 5
        hole = (hole - hole.min()) / (hole.max() - hole.min())
        alpha[hole > 0.6] = 0
        c[(hole > 0.55) & (hole <= 0.6)] *= 0.6
    out = np.concatenate([np.clip(c, 0, 255), alpha[..., None]], axis=-1).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def cross(mat, color=MEDGREEN, cx=0.5, cy=0.5, r=0.28, t=0.09):
    def fn(f, c):
        if not f.side:
            return c
        u, v = uvn(f)
        m = ((np.abs(u - cx) < t) & (np.abs(v - cy) < r)) | ((np.abs(v - cy) < t) & (np.abs(u - cx) < r))
        return M.paint_where(c, m, color)
    return M.decal(mat, fn)


def band(mat, color, lo, hi):
    def fn(f, c):
        if not f.side:
            return c
        u, v = uvn(f)
        return M.paint_where(c, (v > lo) & (v < hi), color, 0.85)
    return M.decal(mat, fn)


def folding_chair():
    fr = metal(7001, rust=0.2)
    seat = cloth(OLIVE, 7002)
    b = [Box((3, 7, 3), (13, 8, 12), seat), Box((3, 9.5, 12), (13, 15.5, 13), seat)]
    for x in (3, 12):
        b += [Box((x, 0, 3), (x + 1, 7, 4), fr), Box((x, 0, 12), (x + 1, 16, 13), fr), Box((x, 3, 4), (x + 1, 4, 12), fr)]
    return b


def folding_table():
    top = paint(TAN, 7011, chip=0.18, rust=0.08)
    fr = metal(7012, rust=0.25)
    b = [Box((0, 11.5, 2), (16, 12.8, 14), top)]
    for x in (1.5, 13.5):
        b += [Box((x, 0, 3), (x + 1, 11.5, 4), fr), Box((x, 0, 12), (x + 1, 11.5, 13), fr), Box((x, 5, 4), (x + 1, 6, 12), fr)]
    b.append(Box((2.5, 9.5, 7.5), (13.5, 10.5, 8.5), fr))
    return b


def blanket_pile():
    b = [Box((2, 0, 3), (14, 3, 13), cloth((108, 110, 106), 7021)), Box((2.5, 3, 3.5), (13.5, 5.6, 12.5), cloth(TARP, 7022)),
         Box((3, 5.6, 4), (13, 8, 12), band(cloth(CREAM, 7023), (140, 70, 60), 0.35, 0.6)), Box((9, 0, 0.5), (15, 2.4, 3), cloth(OLIVE, 7024))]
    return b


def suitcase():
    body = paint((112, 78, 52), 7031, chip=0.22, rust=0.05)
    trim = metal(7032, dark=True)
    b = [Box((2, 0, 6), (14, 9, 10.5), body), Box((1.8, 3, 5.8), (14.2, 3.8, 10.7), trim), Box((6, 9, 7.6), (10, 10.4, 8.9), trim),
         Box((4, 0, 0.8), (12.5, 3.6, 4.8), paint((66, 88, 110), 7033, chip=0.2)), Box((7, 3.6, 2.2), (9.5, 4.4, 3.4), trim)]
    return b


def duffel_bag():
    body = cloth(OLIVE, 7041, dirt=0.35)
    strap = cloth((52, 56, 46), 7042)
    return [Box((1, 0, 5), (15, 5.5, 11), body), Box((2, 5.5, 5.8), (14, 6.6, 10.2), body), Box((4, 0, 4.8), (5.2, 6.8, 11.2), strap),
            Box((10.8, 0, 4.8), (12, 6.8, 11.2), strap), Box((5.2, 6.6, 7.4), (10.8, 7.6, 8.6), strap)]


def water_jugs():
    jug = M.solid((70, 122, 170), 0.08, seed=7051)
    cap = M.solid((226, 226, 220), 0.05, seed=7052)
    b = []
    for x, z, h in ((1, 2, 10), (8.5, 3, 10), (4.5, 9.5, 8)):
        b += [Box((x, 0, z), (x + 6, h, z + 5), jug), Box((x + 1, h, z + 1), (x + 5, h + 1.4, z + 4), jug), Box((x + 2.2, h + 1.4, z + 1.6), (x + 3.8, h + 2.6, z + 3.2), cap)]
    return b


def portable_sink():
    body = paint((92, 116, 132), 7061, chip=0.16, rust=0.1)
    top = paint(MEDWHITE, 7062, chip=0.1, rust=0.05)

    def basin(f, c):
        if f.name != 'up':
            return c
        u, v = uvn(f)
        return M.paint_where(c, (np.abs(u - 0.5) < 0.3) & (np.abs(v - 0.55) < 0.26), (70, 74, 76))
    tap = metal(7063)
    return [Box((2, 0, 4), (14, 11, 13), body), Box((1, 11, 3), (15, 12.6, 14), M.decal(top, basin)), Box((7.2, 12.6, 11.5), (8.8, 16, 12.8), tap),
            Box((7.2, 15, 8.5), (8.8, 16, 11.5), tap), Box((11, 12.6, 4.5), (13, 14.6, 6.5), M.solid((196, 172, 84), 0.06, seed=7064)),
            Box((4, 0, 1.5), (8, 1.4, 4), tap), Box((3, 3, 3.9), (13, 9, 4), band(body, WARN, 0.3, 0.7), skip=FRONT)]


def medical_cart():
    st = M.rust_over(M.steel((176, 178, 176), seed=7071), 0.12, seed=7072)
    b = [Box((1.5, 12, 3), (14.5, 13, 13), st), Box((1.5, 5, 3), (14.5, 6, 13), st)]
    for x in (1.5, 13.5):
        for z in (3, 12):
            b.append(Box((x, 1.5, z), (x + 1, 15, z + 1), st))
            b.append(Box((x - 0.2, 0, z - 0.2), (x + 1.2, 1.5, z + 1.2), M.rubber((34, 34, 36), seed=7073)))
    b += [Box((3, 13, 4.5), (8, 14.2, 8.5), M.solid((206, 210, 206), 0.05, seed=7074)), Box((10, 13, 5), (12, 16, 7), M.solid((122, 78, 46), 0.08, seed=7075)),
          Box((9.5, 13, 9), (13, 14.6, 11.5), cross(M.solid(MEDWHITE, 0.05, seed=7076), t=0.12, r=0.3)), Box((3.5, 6, 5), (12.5, 9, 11), cloth(MEDWHITE, 7077, dirt=0.3))]
    return b


def medical_crate():
    body = cross(paint(MEDWHITE, 7081, chip=0.2, rust=0.12))
    trim = metal(7082, dark=True)
    return [Box((1, 0, 2), (15, 11, 14), body), Box((0.6, 11, 1.6), (15.4, 13, 14.4), paint(MEDWHITE, 7083, chip=0.25, rust=0.15)),
            Box((3.5, 9.5, 1.5), (5, 12, 2), trim), Box((11, 9.5, 1.5), (12.5, 12, 2), trim), Box((0.4, 5, 6.5), (1, 6.5, 9.5), trim), Box((15, 5, 6.5), (15.6, 6.5, 9.5), trim)]


def relief_boxes():
    card = M.solid((172, 138, 96), 0.09, seed=7091)
    tape = (214, 200, 160)
    b = [Box((0.5, 0, 1), (8.5, 7, 9), band(card, tape, 0.42, 0.58)), Box((8.8, 0, 3), (15.5, 6, 11), band(card, TARP, 0.2, 0.42)),
         Box((3, 7, 2.5), (11, 13, 10), band(card, tape, 0.42, 0.58)), Box((2, 0, 9.6), (8, 5, 15), band(card, MEDGREEN, 0.25, 0.5))]
    return b


def supply_crate(color, seed):
    def make():
        wood = timber(seed, light=(150, 124, 86), dark=(110, 88, 60))
        body = band(band(wood, color, 0.08, 0.3), color, 0.7, 0.92)
        slat = timber(seed + 1, light=(128, 104, 72), dark=(92, 72, 50), axis=0)
        b = [Box((0.5, 0, 0.5), (15.5, 14, 15.5), body), Box((0, 14, 0), (16, 15.4, 16), slat)]
        for x in (0, 14.8):
            for z in (0, 14.8):
                b.append(Box((x, 0, z), (x + 1.2, 14, z + 1.2), slat))
        return b
    return make


def relief_pallet():
    wood = timber(7111, light=(156, 128, 90), dark=(116, 92, 62), axis=0)
    wrap = band(cloth((214, 214, 206), 7112, dirt=0.3), TARP, 0.3, 0.42)
    strap = M.solid((40, 42, 44), 0.05, seed=7113)
    b = [Box((0, 2, 0), (16, 3, 16), wood)]
    for z in (0, 6.5, 13):
        b.append(Box((0, 0, z), (16, 2, z + 3), wood))
    b += [Box((1, 3, 1), (15, 13.5, 15), wrap), Box((0.8, 3, 4.5), (15.2, 13.7, 5.5), strap), Box((0.8, 3, 10.5), (15.2, 13.7, 11.5), strap),
          Box((2.5, 13.5, 2.5), (9.5, 16, 9), M.solid((172, 138, 96), 0.09, seed=7114))]
    return b


def ibc_tank():
    cage = metal(7121, rust=0.3)
    tank = M.solid((214, 216, 208), 0.05, seed=7122)

    def level(f, c):
        if not f.side:
            return c
        u, v = uvn(f)
        c = M.paint_where(c, v > 0.45, (150, 176, 186), 0.55)
        return M.paint_where(c, (np.abs(u - 0.5) < 0.18) & (np.abs(v - 0.25) < 0.08), (60, 96, 140))
    b = [Box((0, 0, 0), (16, 2, 16), timber(7123, light=(140, 112, 78), dark=(104, 82, 56), axis=0)), Box((1, 2, 1), (15, 14.6, 15), M.decal(tank, level)),
         Box((6, 14.6, 6), (10, 16, 10), M.solid((40, 42, 44), 0.05, seed=7124)), Box((6.5, 2.4, 0.2), (9.5, 4.4, 1), M.solid((176, 60, 52), 0.06, seed=7125))]
    for y in (5, 9, 13):
        b += [Box((0.4, y, 0.4), (15.6, y + 0.8, 1.2), cage), Box((0.4, y, 14.8), (15.6, y + 0.8, 15.6), cage), Box((0.4, y, 1.2), (1.2, y + 0.8, 14.8), cage),
              Box((14.8, y, 1.2), (15.6, y + 0.8, 14.8), cage)]
    for x in (0.4, 5.2, 10, 14.8):
        b += [Box((x, 2, 0.4), (x + 0.8, 14.6, 1.2), cage), Box((x, 2, 14.8), (x + 0.8, 14.6, 15.6), cage)]
    return b


def field_kitchen():
    st = M.rust_over(M.steel((150, 152, 150), seed=7131), 0.25, seed=7132)
    pot = M.steel((172, 174, 172), seed=7133)
    dark = M.solid((36, 36, 38), 0.06, seed=7134)
    b = [Box((0, 2, 3), (16, 11, 13), st), Box((0, 11, 2.6), (16, 12, 13.4), dark)]
    for x in (0.5, 13.5):
        for z in (3.5, 10.5):
            b.append(Box((x, 0, z), (x + 2, 2, z + 2), st))
    b += [Box((1.5, 12, 4.5), (7.5, 16, 10.5), pot), Box((0.6, 14, 6.5), (1.5, 15, 8.5), pot), Box((7.5, 14, 6.5), (8.4, 15, 8.5), pot),
          Box((9.5, 12, 5), (14.5, 14.6, 10), pot), Box((2, 4, 2.9), (6, 9, 3), dark, skip=FRONT), Box((9, 4, 2.9), (13, 9, 3), dark, skip=FRONT)]
    return b


def food_containers():
    body = paint(OLIVE, 7141, chip=0.2, rust=0.1)
    latch = metal(7142)
    b = []
    for y in (0, 7.2):
        b += [Box((2, y, 3), (14, y + 5.6, 13), band(body, (70, 78, 58), 0.4, 0.6)), Box((1.6, y + 5.6, 2.6), (14.4, y + 7, 13.4), body),
              Box((4, y + 3.6, 2.6), (5.2, y + 6.4, 3), latch), Box((10.8, y + 3.6, 2.6), (12, y + 6.4, 3), latch)]
    b.append(Box((6.5, 14.2, 7), (9.5, 15.2, 9), latch))
    return b


def claw_marks():
    def fn(f, u, v):
        gouge = np.zeros(u.shape, bool)
        edge = np.zeros(u.shape, bool)
        for k, ox in enumerate((0.2, 0.37, 0.55, 0.72)):
            x = ox + (v - 0.5) * 0.22 + np.sin(v * 9 + k) * 0.012
            span = (v > 0.04 + 0.05 * (k % 2)) & (v < 0.96 - 0.07 * ((k + 1) % 2))
            w = 0.028 * (0.55 + np.sin(np.clip(v, 0, 1) * np.pi))
            gouge |= (np.abs(u - x) < w) & span
            edge |= (np.abs(u - x) < w + 0.03) & span
        dust = (fbm3(f.pos, 0.6, 7151) > 0.6) & edge & ~gouge
        rgb = np.where(gouge[..., None], np.array([44.0, 42, 40]) * (0.8 + 0.3 * fbm3(f.pos, 0.3, 7152))[..., None], np.array([168.0, 166, 156]))
        return np.concatenate([rgb, np.where(gouge, 255.0, np.where(dust, 200.0, 0.0))[..., None]], axis=-1)
    return [Box((0, 0, 15.88), (16, 16, 16), D.plane_mat(fn), skip=FRONT)]


def scattered_id_cards():
    def fn(f, u, v):
        H, W = u.shape
        c = np.zeros((H, W, 4))
        r = np.random.RandomState(7161)
        for _ in range(7):
            x, y = r.randint(1, W - 7), r.randint(1, H - 5)
            w, h = (6, 4) if r.rand() < 0.5 else (4, 6)
            c[y:y + h, x:x + w, :3] = np.array((216, 212, 198)) * r.uniform(0.8, 1.0)
            c[y:y + h, x:x + w, 3] = 255
            if w > h:
                c[y, x:x + w, :3] = np.array(TARP)
                c[y + 1:y + 3, x + 1:x + 3, :3] = np.array((70, 70, 72))
            else:
                c[y:y + h, x, :3] = np.array(TARP)
                c[y + 1:y + 3, x + 1:x + 3, :3] = np.array((70, 70, 72))
        return c
    return [D.flat((0, 0, 0), (16, 0.1, 16), D.plane_mat(fn))]


def camp_cot(color, seed):
    def make():
        fr = metal(seed, rust=0.25)
        bed = cloth((120, 124, 104), seed + 1, dirt=0.3)
        b = [Box((1.5, 5, 0.5), (14.5, 6, 31.5), bed), Box((1, 5, 0), (2, 6.2, 32), fr), Box((14, 5, 0), (15, 6.2, 32), fr)]
        for z in (3, 15.5, 28):
            b += [Box((1, 0, z), (2, 5, z + 1), fr), Box((14, 0, z), (15, 5, z + 1), fr), Box((2, 1.5, z), (14, 2.3, z + 1), fr)]
        b += [Box((1.2, 6, 11), (14.8, 7.6, 30), band(cloth(color, seed + 2, dirt=0.3), tuple(int(v * 0.7) for v in color), 0.1, 0.2)),
              Box((3.5, 6, 2), (12.5, 8, 8), cloth(MEDWHITE, seed + 3, dirt=0.35))]
        return b
    return make


def field_bed(bloody):
    def make():
        fr = paint(MEDWHITE, 7201, chip=0.3, rust=0.22)
        sheet = cloth((216, 216, 208), 7202, dirt=0.25)
        if bloody:
            sheet = M.blood_over(sheet, 0.55, seed=7203)
        b = [Box((1, 8, 1), (15, 10.4, 31), sheet), Box((0.5, 6.8, 0.5), (15.5, 8, 31.5), fr)]
        for z in (0.5, 30.5):
            top = 16 if z < 1 else 13
            b += [Box((0.5, 0, z), (1.5, top, z + 1), fr), Box((14.5, 0, z), (15.5, top, z + 1), fr), Box((1.5, top - 1.2, z), (14.5, top, z + 1), fr),
                  Box((1.5, 10.6, z + 0.2), (14.5, 11.6, z + 0.8), fr)]
        b += [Box((3, 10.4, 2.5), (13, 12.2, 8.5), cloth(MEDWHITE, 7204, dirt=0.3)),
              Box((1, 10.4, 16), (15, 11.2, 30.6), cloth((120, 150, 140), 7205, dirt=0.3) if not bloody else M.blood_over(cloth((120, 150, 140), 7205), 0.2, seed=7206))]
        return b
    return make


def exam_table():
    pad = M.solid((92, 118, 116), 0.06, seed=7211)
    st = M.rust_over(M.steel((170, 172, 170), seed=7212), 0.15, seed=7213)
    b = [Box((1.5, 10, 1), (14.5, 12, 31), pad), Box((1.5, 12, 1), (14.5, 13.5, 8), pad), Box((2, 12, 9), (14, 12.3, 30), M.solid((226, 224, 214), 0.04, seed=7214)),
         Box((2, 8.8, 2), (14, 10, 30), st), Box((4, 0, 26), (12, 3, 31.5), st)]
    for z in (2.5, 28.5):
        b += [Box((2.5, 0, z), (3.7, 8.8, z + 1.2), st), Box((12.3, 0, z), (13.5, 8.8, z + 1.2), st)]
    return b


def privacy_screen(stained):
    def make():
        fr = M.rust_over(M.steel((180, 182, 180), seed=7221), 0.15, seed=7222)
        fab = cloth((168, 196, 180), 7223, dirt=0.3)
        if stained:
            fab = M.blood_over(fab, 0.5, seed=7224)
        b = [Box((0.2, 1, 7.4), (1.2, 31, 8.6), fr), Box((14.8, 1, 7.4), (15.8, 31, 8.6), fr), Box((0.2, 30, 7.4), (15.8, 31, 8.6), fr),
             Box((1.2, 6, 7.7), (14.8, 29.6, 8.3), fab), Box((-0.3, 0, 5), (1.7, 1, 11), fr), Box((14.3, 0, 5), (16.3, 1, 11), fr)]
        return b
    return make


def patient_monitor():
    st = metal(7231, rust=0.15)
    body = paint(MEDWHITE, 7232, chip=0.14, rust=0.08)

    def screen(f, c):
        u, v = uvn(f)
        c[..., :3] = np.array((22, 30, 30.0))
        line = np.abs(v - 0.5 - 0.0 * u) < 0.03
        c = M.paint_where(c, line & (u > 0.08) & (u < 0.92), (60, 128, 84))
        return M.paint_where(c, (u > 0.78) & (v > 0.7) & (v < 0.86), (150, 60, 50))
    b = [Box((7.3, 2, 7.3), (8.7, 21, 8.7), st), Box((3, 0, 7), (13, 1.6, 9), st), Box((7, 0, 3), (9, 1.6, 13), st),
         Box((3, 20, 5.5), (13, 29, 10.5), body), CD.with_density(Box((4, 21, 5.4), (12, 28, 5.5), M.decal(M.solid((22, 30, 30), 0.02, seed=7233), screen), skip=FRONT), 4),
         Box((5.5, 12, 6.5), (10.5, 16, 9.5), M.solid((150, 154, 150), 0.05, seed=7234)), Box((10.5, 16, 8.5), (11.3, 20, 9.3), M.solid(DARK, 0.04, seed=7235))]
    return b


def portable_toilet():
    shell = paint((58, 104, 142), 7241, chip=0.14, rust=0.06)
    door = paint((78, 124, 160), 7242, chip=0.2, rust=0.06)
    roof = paint(MEDWHITE, 7243, chip=0.12, rust=0.1)

    def face(f, c):
        u, v = uvn(f)
        c = M.paint_where(c, (np.abs(u - 0.82) < 0.05) & (np.abs(v - 0.52) < 0.06), (40, 42, 44))
        c = M.paint_where(c, (np.abs(u - 0.82) < 0.03) & (np.abs(v - 0.42) < 0.02), (160, 60, 52))
        vent = (v > 0.07) & (v < 0.14) & (np.abs(u - 0.5) < 0.3) & ((u * 24).astype(int) % 2 == 0)
        return M.paint_where(c, vent, (30, 44, 58))
    return [Box((0.5, 0, 0.5), (15.5, 30, 15.5), shell), Box((0, 30, 0), (16, 32, 16), roof), Box((0, 0, 0), (16, 1.2, 16), M.solid(DARK, 0.05, seed=7244)),
            CD.with_density(Box((2, 1.2, 0.3), (14, 28.5, 0.5), M.decal(door, face), skip=FRONT), 3), Box((6, 32, 6), (10, 33, 10), roof)]


def portable_floodlight():
    st = metal(7251, rust=0.25)
    yel = paint(WARN, 7252, chip=0.25, rust=0.2)
    lens = M.solid((58, 62, 64), 0.05, seed=7253)
    b = [Box((4, 0, 4), (12, 6, 12), yel), Box((3, 0, 6.5), (4, 3, 9.5), M.rubber((34, 34, 36), seed=7254)), Box((12, 0, 6.5), (13, 3, 9.5), M.rubber((34, 34, 36), seed=7254)),
         Box((7.2, 6, 7.2), (8.8, 40, 8.8), st), Box((1, 39.5, 7.3), (15, 40.7, 8.7), st)]
    for x in (1, 9):
        b += [Box((x, 36, 5.5), (x + 6, 44, 9), yel), Box((x + 0.6, 36.8, 5.4), (x + 5.4, 43.2, 5.5), lens, skip=FRONT)]
    return b


def loudspeaker_pole():
    pole = timber(7261, light=(120, 96, 68), dark=(84, 66, 46))
    horn = paint((150, 152, 146), 7262, chip=0.25, rust=0.25)
    dark = M.solid(DARK, 0.05, seed=7263)
    b = [Box((6.5, 0, 6.5), (9.5, 46, 9.5), pole), Box((5.5, 38, 7.4), (10.5, 39, 8.6), metal(7264))]
    b += [Box((5, 39, 1), (11, 45, 6.5), horn), Box((4, 38, 0), (12, 46, 1), horn), Box((5.5, 39.5, -0.1), (10.5, 44.5, 0), dark, skip=FRONT)]
    b += [Box((9.5, 39, 5), (15, 45, 11), horn), Box((15, 38, 4), (16, 46, 12), horn)]
    return b


def notice_image(seed):
    W, H = 184, 88
    img = Image.new('RGBA', (W, H), (150, 116, 78, 255))
    d = ImageDraw.Draw(img)
    r = np.random.RandomState(seed)
    for _ in range(260):
        x, y = r.randint(0, W), r.randint(0, H)
        d.point((x, y), fill=(132, 100, 66, 255))
    d.rectangle([0, 0, W - 1, 13], fill=ASPHALT + (255,))
    fnt, bb = CD.fitted(d, 'NOTICES - MISSING - REUNIFICATION', 11, W - 10, True)
    d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], 2 - bb[1]), 'NOTICES - MISSING - REUNIFICATION', font=fnt, fill=(226, 220, 200, 255))
    tones = [(226, 222, 206), (214, 206, 180), (232, 226, 190), (200, 214, 220), (224, 196, 190)]
    x = 5
    while x < W - 18:
        y = 17 + r.randint(0, 5)
        while y < H - 16:
            w, h = r.randint(13, 22), r.randint(12, 22)
            if x + w > W - 3 or y + h > H - 3:
                break
            col = tones[r.randint(len(tones))]
            d.rectangle([x, y, x + w, y + h], fill=col + (255,))
            if r.rand() < 0.45:
                d.rectangle([x + 2, y + 2, x + 8, y + 9], fill=(92, 88, 84, 255))
                for ly in range(y + 3, y + h - 1, 3):
                    d.line([x + 10, ly, x + w - 2, ly], fill=(110, 106, 100, 255))
            else:
                for ly in range(y + 3, y + h - 1, 3):
                    d.line([x + 2, ly, x + w - 2 - r.randint(0, 5), ly], fill=(110, 106, 100, 255))
            d.point((x + w // 2, y + 1), fill=(170, 50, 44, 255))
            y += h + 2 + r.randint(0, 3)
        x += 24 + r.randint(0, 3)
    return CD.weather(img, seed, rust=0.05, tear=0.0, fade=0.3)


def notice_board():
    post = timber(7271, light=(128, 100, 70), dark=(92, 70, 48))
    b = [Box((-12, 0, 7), (-10, 31, 9), post), Box((26, 0, 7), (28, 31, 9), post), Box((-15, 29, 5.5), (31, 31, 10.5), timber(7272, axis=0)),
         FD.plate((-14, 7, 7.4), (30, 29, 8.6), notice_image(7273), base=timber(7274, axis=0), face='north', density=4)]
    return b


def camp_tent(color, seed, sagging=False):
    def make():
        fab = cloth(color, seed, dirt=0.35)
        dark = M.solid((30, 30, 28), 0.04, seed=seed + 1)
        tiers = [(-14, 30, 0, 6), (-10.5, 26.5, 6, 12), (-7, 23, 12, 17.5), (-3, 19, 17.5, 22), (2.5, 13.5, 22, 25)]
        b = []
        for k, (x0, x1, y0, y1) in enumerate(tiers):
            drop = 2.0 * k if sagging else 0.0
            b.append(Box((x0, y0, -13), (x1, y1 - (0 if k < 2 else drop * 0.4), 29), fab))
        b.append(Box((-15, 0, -14), (31, 0.6, 30), cloth(tuple(int(v * 0.6) for v in color), seed + 2)))
        b.append(CD.with_density(Box((1, 0.6, -13.2), (15, 15, -13), dark, skip=FRONT), 2))
        flap = cloth(tuple(min(255, int(v * 1.12)) for v in color), seed + 3)
        b += [Box((0, 0.6, -13.6), (5, 16, -13.2), flap), Box((11, 0.6, -13.6), (16, 16, -13.2), flap), Box((7.4, 25, -14), (8.6, 27, 30), metal(seed + 4, dark=True))]
        return b
    return make


def curfew_poster(seed):
    W, H = 320, 192
    img = Image.new('RGBA', (W, H), (206, 198, 172, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 44], fill=WARN + (255,))
    for k in range(-2, W // 20 + 2):
        d.polygon([(k * 20, 36), (k * 20 + 10, 36), (k * 20 + 18, 44), (k * 20 + 8, 44)], fill=ASPHALT + (255,))
    for text, y, px, color in (('QUARANTINE ORDER', 4, 30, ASPHALT), ('CURFEW 18:00 - 06:00', 54, 34, (150, 44, 40)), ('STAY IN YOUR ASSIGNED SECTOR', 96, 20, ASPHALT),
                               ('REPORT FEVER OR BITES TO MEDICAL STAFF', 122, 17, ASPHALT), ('NO ONE LEAVES THE WALL', 150, 26, (150, 44, 40))):
        fnt, bb = CD.fitted(d, text, px, W - 24, px < 30)
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y - bb[1]), text, font=fnt, fill=color + (255,))
    d.rectangle([4, 48, W - 5, H - 5], outline=ASPHALT + (255,), width=3)
    return CD.weather(img, seed, rust=0.1, tear=0.1, fade=0.35)


def zone_map_poster(seed):
    W, H = 320, 192
    img = Image.new('RGBA', (W, H), (214, 208, 188, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 24], fill=OLIVE + (255,))
    fnt, bb = CD.fitted(d, 'QUARANTINE ZONE - SITE PLAN', 19, W - 20, True)
    d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], 3 - bb[1]), 'QUARANTINE ZONE - SITE PLAN', font=fnt, fill=(232, 226, 204, 255))
    d.rectangle([70, 36, 250, 176], outline=ASPHALT + (255,), width=5)
    zones = [((78, 44, 128, 86), (172, 150, 130), 'A'), ((134, 44, 186, 86), (150, 60, 52), 'Q'), ((192, 44, 242, 86), OLIVE, 'B'),
             ((78, 92, 128, 130), (172, 150, 130), 'C'), ((134, 92, 186, 130), WARN, 'AID'), ((192, 92, 242, 130), MEDGREEN, 'MED'),
             ((78, 136, 128, 168), (120, 124, 128), 'OPS'), ((134, 136, 186, 168), TARP, 'GATE'), ((192, 136, 242, 168), (120, 124, 128), 'IN')]
    for box, col, tag in zones:
        d.rectangle(box, fill=col + (255,))
        f2, b2 = CD.fitted(d, tag, 15, box[2] - box[0] - 4, True)
        d.text((box[0] + (box[2] - box[0] - (b2[2] - b2[0])) // 2 - b2[0], box[1] + (box[3] - box[1] - (b2[3] - b2[1])) // 2 - b2[1]), tag, font=f2, fill=(236, 232, 216, 255))
    for text, y in (('A/C HOUSING', 44), ('B SHELTERS', 62), ('Q HOLDING', 80), ('MED CLINIC', 98), ('AID SUPPLY', 116)):
        f3, b3 = CD.fitted(d, text, 11, 60, True)
        d.text((6 - b3[0], y - b3[1]), text, font=f3, fill=ASPHALT + (255,))
    d.polygon([(288, 44), (296, 66), (288, 60), (280, 66)], fill=ASPHALT + (255,))
    return CD.weather(img, seed, rust=0.08, tear=0.08, fade=0.3)


def poster(name, seed):
    img = curfew_poster(seed) if name == 'poster_curfew' else zone_map_poster(seed)
    back = M.wood((120, 96, 70), (90, 70, 50), axis=0, seed=seed + 3)
    return [CD.with_density(Box((0.5, 0.5, 31), (79.5, 47.5, 31.6), CD.sampler(img, base=back), skip=('south',)), 3)]


CUBES = {
    'concrete_panel': lambda: panel('plain', 7301), 'concrete_panel_stained': lambda: panel('stained', 7311), 'concrete_panel_cracked': lambda: panel('cracked', 7321),
    'concrete_panel_hazard': lambda: panel('hazard', 7331), 'concrete_panel_mossy': lambda: panel('mossy', 7341),
    'tent_canvas_olive': lambda: tent_tex(OLIVE, 7351), 'tent_canvas_white': lambda: tent_tex(MEDWHITE, 7352), 'tent_canvas_tan': lambda: tent_tex(TAN, 7353),
    'tent_canvas_blue': lambda: tent_tex(TARP, 7354), 'torn_tent_canvas_olive': lambda: tent_tex(OLIVE, 7355, torn=True),
    'torn_tent_canvas_white': lambda: tent_tex(MEDWHITE, 7356, torn=True),
}
CUTOUT_CUBES = {'torn_tent_canvas_olive', 'torn_tent_canvas_white'}

SINGLE = {
    'folding_chair': (folding_chair, 'solid', [(3, 0, 3, 13, 8, 13), (3, 8, 12, 13, 16, 13)]),
    'folding_table': (folding_table, 'solid', [(0, 0, 2, 16, 12.8, 14)]),
    'blanket_pile': (blanket_pile, 'loose', [(2, 0, 3, 14, 8, 13)]),
    'suitcase': (suitcase, 'loose', [(2, 0, 1, 14, 9, 10.5)]),
    'duffel_bag': (duffel_bag, 'loose', [(1, 0, 5, 15, 6.6, 11)]),
    'water_jugs': (water_jugs, 'loose', [(1, 0, 2, 15, 11, 14.5)]),
    'portable_sink': (portable_sink, 'solid', [(1, 0, 3, 15, 12.6, 14)]),
    'medical_cart': (medical_cart, 'solid', [(1.5, 0, 3, 14.5, 15, 13)]),
    'medical_crate': (medical_crate, 'solid', [(0.6, 0, 1.6, 15.4, 13, 14.4)]),
    'relief_boxes': (relief_boxes, 'solid', [(0.5, 0, 1, 15.5, 7, 15), (3, 7, 2.5, 11, 13, 10)]),
    'supply_crate_green': (supply_crate(OLIVE, 7101), 'solid', [(0, 0, 0, 16, 15.4, 16)]),
    'supply_crate_blue': (supply_crate(TARP, 7105), 'solid', [(0, 0, 0, 16, 15.4, 16)]),
    'relief_pallet': (relief_pallet, 'solid', [(0, 0, 0, 16, 13.5, 16)]),
    'ibc_tank': (ibc_tank, 'solid', [(0, 0, 0, 16, 16, 16)]),
    'field_kitchen': (field_kitchen, 'solid', [(0, 0, 2.6, 16, 12, 13.4), (1.5, 12, 4.5, 14.5, 16, 10.5)]),
    'food_containers': (food_containers, 'solid', [(1.6, 0, 2.6, 14.4, 14.2, 13.4)]),
    'claw_marks': (claw_marks, 'wall', [(0, 0, 15, 16, 16, 16)]),
}
MULTI = {
    'camp_cot_olive': (camp_cot(OLIVE, 7181), (1, 1, 2), (0, 0, 0), [(1, 0, 0, 15, 7.6, 32)]),
    'camp_cot_blue': (camp_cot(TARP, 7191), (1, 1, 2), (0, 0, 0), [(1, 0, 0, 15, 7.6, 32)]),
    'field_bed': (field_bed(False), (1, 1, 2), (0, 0, 0), [(0.5, 0, 0.5, 15.5, 10.4, 31.5)]),
    'field_bed_bloody': (field_bed(True), (1, 1, 2), (0, 0, 0), [(0.5, 0, 0.5, 15.5, 10.4, 31.5)]),
    'exam_table': (exam_table, (1, 1, 2), (0, 0, 0), [(1.5, 0, 1, 14.5, 12, 31)]),
    'privacy_screen': (privacy_screen(False), (1, 2, 1), (0, 0, 0), [(0, 0, 7, 16, 31, 9)]),
    'privacy_screen_stained': (privacy_screen(True), (1, 2, 1), (0, 0, 0), [(0, 0, 7, 16, 31, 9)]),
    'patient_monitor': (patient_monitor, (1, 2, 1), (0, 0, 0), [(6, 0, 6, 10, 20, 10), (3, 20, 5.5, 13, 29, 10.5)]),
    'portable_toilet': (portable_toilet, (1, 2, 1), (0, 0, 0), [(0, 0, 0, 16, 32, 16)]),
    'portable_floodlight': (portable_floodlight, (1, 3, 1), (0, 0, 0), [(4, 0, 4, 12, 6, 12), (7, 6, 7, 9, 40, 9), (1, 36, 5.5, 15, 44, 9)]),
    'loudspeaker_pole': (loudspeaker_pole, (1, 3, 1), (0, 0, 0), [(6.5, 0, 6.5, 9.5, 46, 9.5)]),
    'notice_board': (notice_board, (3, 2, 1), (1, 0, 0), [(-15, 0, 5.5, 31, 31, 10.5)]),
    'camp_tent_olive': (camp_tent(OLIVE, 7281), (3, 2, 3), (1, 0, 1), [(-14, 0, -13, 30, 12, 29), (-7, 12, -13, 23, 22, 29)]),
    'camp_tent_blue': (camp_tent(TARP, 7286), (3, 2, 3), (1, 0, 1), [(-14, 0, -13, 30, 12, 29), (-7, 12, -13, 23, 22, 29)]),
    'camp_tent_orange': (camp_tent(ORANGE, 7291), (3, 2, 3), (1, 0, 1), [(-14, 0, -13, 30, 12, 29), (-7, 12, -13, 23, 22, 29)]),
}
SIGN_TEXT = {
    'sign_quarantine': ('QUARANTINE ZONE', (150, 44, 40), 'AUTHORIZED PERSONNEL ONLY'), 'sign_checkpoint': ('CHECKPOINT', ASPHALT, 'STOP - PREPARE DOCUMENTS'),
    'sign_triage': ('TRIAGE', MEDGREEN, 'WAIT TO BE CALLED'), 'sign_field_hospital': ('FIELD HOSPITAL', MEDGREEN, None),
    'sign_distribution': ('AID DISTRIBUTION', (58, 92, 128), 'FOOD - WATER - BLANKETS'), 'sign_registration': ('REGISTRATION', OLIVE, 'ONE FAMILY AT A TIME'),
    'sign_decon': ('DECONTAMINATION', (168, 136, 50), None), 'sign_housing': ('SECTOR B', OLIVE, 'TEMPORARY HOUSING'),
}
NAMES = {
    'concrete_panel': ('Concrete Wall Panel', 'Beton Duvar Paneli'), 'concrete_panel_stained': ('Stained Concrete Panel', 'Lekeli Beton Panel'),
    'concrete_panel_cracked': ('Cracked Concrete Panel', 'Çatlak Beton Panel'), 'concrete_panel_hazard': ('Hazard Striped Concrete Panel', 'Uyarı Şeritli Beton Panel'),
    'concrete_panel_mossy': ('Mossy Concrete Panel', 'Yosunlu Beton Panel'), 'tent_canvas_olive': ('Olive Tent Canvas', 'Haki Çadır Bezi'),
    'tent_canvas_white': ('White Tent Canvas', 'Beyaz Çadır Bezi'), 'tent_canvas_tan': ('Tan Tent Canvas', 'Bej Çadır Bezi'), 'tent_canvas_blue': ('Blue Tarpaulin', 'Mavi Branda'),
    'torn_tent_canvas_olive': ('Torn Olive Tent Canvas', 'Yırtık Haki Çadır Bezi'), 'torn_tent_canvas_white': ('Torn White Tent Canvas', 'Yırtık Beyaz Çadır Bezi'),
    'folding_chair': ('Folding Chair', 'Katlanır Sandalye'), 'folding_table': ('Folding Table', 'Katlanır Masa'), 'blanket_pile': ('Blanket Pile', 'Battaniye Yığını'),
    'suitcase': ('Abandoned Suitcases', 'Terk Edilmiş Valizler'), 'duffel_bag': ('Duffel Bag', 'Seyahat Çantası'), 'water_jugs': ('Water Jugs', 'Su Bidonları'),
    'portable_sink': ('Portable Sink', 'Portatif Lavabo'), 'medical_cart': ('Medical Cart', 'Tıbbi Ekipman Arabası'), 'medical_crate': ('Medical Supply Crate', 'Tıbbi Malzeme Kasası'),
    'relief_boxes': ('Relief Boxes', 'Yardım Kolileri'), 'supply_crate_green': ('Green Supply Crate', 'Yeşil Malzeme Kasası'), 'supply_crate_blue': ('Blue Supply Crate', 'Mavi Malzeme Kasası'),
    'relief_pallet': ('Relief Pallet', 'Yardım Paleti'), 'ibc_tank': ('Water Tank', 'Su Tankı'), 'field_kitchen': ('Field Kitchen', 'Sahra Mutfağı'),
    'food_containers': ('Food Containers', 'Yemek Taşıma Kapları'), 'claw_marks': ('Claw Marks', 'Pençe İzleri'), 'scattered_id_cards': ('Scattered ID Cards', 'Dağılmış Kimlik Kartları'),
    'camp_cot_olive': ('Olive Camp Cot', 'Haki Kamp Yatağı'), 'camp_cot_blue': ('Blue Camp Cot', 'Mavi Kamp Yatağı'), 'field_bed': ('Field Hospital Bed', 'Sahra Hastanesi Yatağı'),
    'field_bed_bloody': ('Bloody Field Hospital Bed', 'Kanlı Sahra Hastanesi Yatağı'), 'exam_table': ('Examination Table', 'Muayene Masası'),
    'privacy_screen': ('Medical Privacy Screen', 'Tıbbi Bölme Perdesi'), 'privacy_screen_stained': ('Stained Privacy Screen', 'Lekeli Bölme Perdesi'),
    'patient_monitor': ('Patient Monitor', 'Hasta Monitörü'), 'portable_toilet': ('Portable Toilet', 'Portatif Tuvalet'), 'portable_floodlight': ('Portable Floodlight', 'Mobil Aydınlatma'),
    'loudspeaker_pole': ('Loudspeaker Pole', 'Hoparlör Direği'), 'notice_board': ('Notice Board', 'Duyuru Panosu'), 'camp_tent_olive': ('Olive Camp Tent', 'Haki Kamp Çadırı'),
    'camp_tent_blue': ('Blue Camp Tent', 'Mavi Kamp Çadırı'), 'camp_tent_orange': ('Orange Camp Tent', 'Turuncu Kamp Çadırı'),
    'sign_quarantine': ('Quarantine Zone Sign', 'Karantina Bölgesi Tabelası'), 'sign_checkpoint': ('Checkpoint Sign', 'Kontrol Noktası Tabelası'), 'sign_triage': ('Triage Sign', 'Triyaj Tabelası'),
    'sign_field_hospital': ('Field Hospital Sign', 'Sahra Hastanesi Tabelası'), 'sign_distribution': ('Aid Distribution Sign', 'Yardım Dağıtım Tabelası'),
    'sign_registration': ('Registration Sign', 'Kayıt Tabelası'), 'sign_decon': ('Decontamination Sign', 'Dekontaminasyon Tabelası'), 'sign_housing': ('Housing Sector Sign', 'Barınma Sektörü Tabelası'),
    'poster_curfew': ('Quarantine Order Poster', 'Karantina Emri Afişi'), 'poster_zone_map': ('Quarantine Site Plan', 'Karantina Bölge Planı'),
}
WOODEN = {'folding_table', 'relief_boxes', 'supply_crate_green', 'supply_crate_blue', 'relief_pallet'}
SOFT = {'blanket_pile', 'duffel_bag', 'suitcase'}


def cube_assets():
    tdir = os.path.join(ASSETS, 'textures/block')
    for name, fn in CUBES.items():
        fn().save(os.path.join(tdir, name + '.png'))
        model = {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'deadmeridian:block/' + name}}
        if name in CUTOUT_CUBES:
            model['render_type'] = 'minecraft:cutout'
        write(os.path.join(ASSETS, 'models/block', name + '.json'), model)
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'': {'model': 'deadmeridian:block/' + name}}})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name})


def single_assets(only=None):
    for name, (fn, kind, shape) in list(SINGLE.items()) + [('scattered_id_cards', (scattered_id_cards, 'flat', None))]:
        if only and name not in only:
            continue
        D.MODELS[name] = (fn, 'cutout', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': D.horizontal_variants(model)})
        if kind in ('wall', 'flat'):
            write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model})
        else:
            write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})


def multi_assets(only=None):
    for name, (fn, dims, offset, shape) in MULTI.items():
        if only and name not in only:
            continue
        D.multipart(name, shift(fn(), offset[0] * 16, offset[1] * 16, offset[2] * 16), QUAR[name], dims, offset)
    for k, name in enumerate(QUAR_SIGNS):
        if only and name not in only:
            continue
        text, bg, sub = SIGN_TEXT[name]
        D.multipart(name, CD.wall_sign(text, bg, sub=sub, seed=7400 + k * 7, icon='cross' if name in ('sign_field_hospital',) else None), QUAR[name], (3, 1, 2), (1, 0, 1))
    for k, name in enumerate(QUAR_POSTERS):
        if only and name not in only:
            continue
        D.multipart(name, poster(name, 7500 + k * 5), QUAR[name], (5, 3, 2), (2, 0, 1))


def everything():
    return list(CUBES) + list(SINGLE) + list(MULTI) + list(QUAR_SIGNS) + list(QUAR_POSTERS) + ['scattered_id_cards']


def data():
    names = everything()
    for name in names:
        if name in ('claw_marks', 'scattered_id_cards'):
            continue
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    tag = os.path.join(DATA, 'minecraft/tags/block/mineable/pickaxe.json')
    t = json.load(open(tag))
    for name in names:
        if name.startswith('concrete_panel') and 'deadmeridian:' + name not in t['values']:
            t['values'].append('deadmeridian:' + name)
    json.dump(t, open(tag, 'w'), indent=2)
    for lang, k in (('en_us', 0), ('tr_tr', 1)):
        path = os.path.join(ASSETS, 'lang', lang + '.json')
        d = json.load(open(path, encoding='utf-8'))
        for name in names:
            d['block.deadmeridian.' + name] = NAMES[name][k]
        json.dump(d, open(path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def fmt(v):
    return '%g' % v


def java():
    out = []

    def boxes(shape):
        return ', '.join('new double[]{%s}' % ', '.join(fmt(v) for v in b) for b in shape)

    def cells(name):
        return 'new int[][]{%s}' % ', '.join('{%d, %d, %d}' % c for c in QUAR[name])
    for name in CUBES:
        const = name.upper()
        if name.startswith('concrete_panel'):
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(2.2F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops());' % (const, name))
        elif name.startswith('torn_'):
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.6F).sound(SoundType.WOOL).noOcclusion().ignitedByLava().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));' % (const, name))
        else:
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());' % (const, name))
    for name, (fn, kind, shape) in SINGLE.items():
        const = name.upper()
        if kind == 'wall':
            out.append('    public static final DeferredBlock<WallDecalBlock> %s = block("%s", WallDecalBlock::new, decal(MapColor.STONE, SoundType.STONE).noLootTable());' % (const, name))
        elif kind == 'loose':
            sound = 'WOOL' if name in SOFT else 'METAL'
            out.append('    public static final DeferredBlock<DecorBlock> %s = loose("%s", MapColor.%s, SoundType.%s, %s);' % (const, name, sound, sound, boxes(shape)))
        else:
            wood = name in WOODEN
            out.append('    public static final DeferredBlock<DecorBlock> %s = solid("%s", MapColor.%s, SoundType.%s, %s);' % (const, name, 'WOOD' if wood else 'METAL', 'WOOD' if wood else 'METAL', boxes(shape)))
    for name, (fn, dims, offset, shape) in MULTI.items():
        out.append('    public static final DeferredBlock<MultiDecorBlock> %s = fixture("%s", MapColor.%s, %s, %s);' % (name.upper(), name, 'WOOL' if 'tent' in name or 'cot' in name else 'METAL', cells(name), boxes(shape)))
    for name in QUAR_SIGNS:
        out.append('    public static final DeferredBlock<WallPanelBlock> %s = shopSign("%s");' % (name.upper(), name))
    for name in QUAR_POSTERS:
        out.append('    public static final DeferredBlock<WallPanelBlock> %s = poster("%s");' % (name.upper(), name))
    out.append('    public static final DeferredBlock<FloorDecalBlock> SCATTERED_ID_CARDS = block("scattered_id_cards", FloorDecalBlock::new, decal(MapColor.SNOW, SoundType.WOOL).noLootTable());')
    return '\n'.join(out)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'java':
        print(java())
        sys.exit()
    only = set(args) or None
    if not only:
        cube_assets()
        data()
    single_assets(only)
    multi_assets(only)
