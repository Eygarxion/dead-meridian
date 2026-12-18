import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import mats as M
import decor as D
import citydecor as CD
import structdecor as SD
import nucleardecor as ND
import fairdecor as FD
from cells import HATCH, HATCH_SIGNS
from core import Box, fbm3
from blocks import ASSETS, DATA, write

uvn = SD.uvn
glow = SD.glow
to_img = ND.to_img
paint = FD.paint
metal = FD.metal
timber = FD.timber
shift = FD.shift

SOIL = (104, 92, 86)
GREYBROWN = (130, 118, 111)
BEIGE = (164, 147, 141)
BORDO = (89, 55, 70)
PURPLE = (130, 70, 95)
PINK = (193, 139, 170)
GLOW = (213, 198, 138)
BRIGHT = (240, 228, 170)
CORE = (38, 24, 32)
BARK = (150, 136, 128)
BARK_DARK = (108, 94, 92)
OLIVE = (118, 128, 84)
DIRT = (134, 96, 67)
CLAY = (158, 96, 70)
LOAM = (74, 58, 46)
TWIG = (96, 78, 56)
WITHER = (128, 112, 96)
FRAME = (196, 206, 190)
HOSE = (62, 112, 72)


def rnd(seed):
    return np.random.RandomState(seed)


def smooth(seed, rounds=3, size=16):
    f = rnd(seed).rand(size, size)
    for _ in range(rounds):
        f = (f + np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 5
    return (f - f.min()) / max(f.max() - f.min(), 1e-6)


def blot(seed, level, rounds=3):
    f = smooth(seed, rounds)
    return f > np.quantile(f, 1 - level)


def base(color, seed, amount=7):
    return np.ones((16, 16, 3)) * np.array(color, dtype=float) + ((rnd(seed).rand(16, 16) - 0.5) * 2 * amount)[..., None]


def mix(c, mask, color, k=1.0):
    c[mask] = c[mask] * (1 - k) + np.array(color, dtype=float) * k
    return c


def veins(c, seed, count, color, rim=None, wrap=True):
    r = rnd(seed)
    for _ in range(count):
        x, y = r.randint(0, 16), r.randint(0, 16)
        dx, dy = r.choice([-1, 1]), r.choice([-1, 1])
        for _ in range(r.randint(6, 13)):
            c[y % 16, x % 16] = np.array(color, dtype=float)
            if rim is not None and r.rand() < 0.5:
                c[(y + 1) % 16, x % 16] = c[(y + 1) % 16, x % 16] * 0.5 + np.array(rim, dtype=float) * 0.5
            if r.rand() < 0.6:
                x += dx
            else:
                y += dy
            if r.rand() < 0.15:
                dx = -dx
    return c


def dots(c, seed, count, color, halo=None):
    r = rnd(seed)
    for _ in range(count):
        x, y = r.randint(1, 15), r.randint(1, 15)
        c[y, x] = np.array(color, dtype=float)
        if halo is not None:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c[y + oy, x + ox] = c[y + oy, x + ox] * 0.45 + np.array(halo, dtype=float) * 0.55
    return c


def soil_tex(seed):
    c = base(SOIL, seed, 9)
    mix(c, blot(seed + 1, 0.3), GREYBROWN, 0.5)
    veins(c, seed + 2, 4, BORDO, rim=PURPLE)
    return dots(c, seed + 3, 3, PINK)


def fuzz_tex(seed):
    c = base(BEIGE, seed, 9)
    mix(c, blot(seed + 1, 0.4), GREYBROWN, 0.7)
    mix(c, blot(seed + 2, 0.2, 2), PURPLE, 0.55)
    mix(c, blot(seed + 3, 0.07, 1), BORDO, 0.8)
    return dots(c, seed + 4, 5, PINK)


def blight_tex(seed):
    c = base(OLIVE, seed, 10)
    mix(c, blot(seed + 1, 0.3), (98, 110, 70), 0.7)
    mix(c, blot(seed + 2, 0.3, 2), BEIGE, 0.75)
    mix(c, blot(seed + 3, 0.1, 2), PURPLE, 0.6)
    return dots(c, seed + 4, 3, PINK)


def side_tex(top, body, seed):
    c = body.copy()
    edge = 2 + (smooth(seed, 1)[0] * 3).astype(int)
    for x in range(16):
        c[:edge[x], x] = top[:edge[x], x]
        c[edge[x], x] = c[edge[x], x] * 0.75
    return c


def dirt_tex(seed):
    c = base(DIRT, seed, 10)
    mix(c, blot(seed + 1, 0.3), (112, 78, 54), 0.7)
    return mix(c, blot(seed + 2, 0.08, 1), (150, 116, 88), 0.8)


def mass_tex(seed):
    c = base(BORDO, seed, 6)
    f = smooth(seed + 1, 2)
    band = (np.sin(f * 22) > 0.35)
    mix(c, band, PURPLE, 0.6)
    mix(c, np.roll(band, 1, 0) & ~band, (62, 38, 50), 0.8)
    mix(c, blot(seed + 2, 0.06, 1), PINK, 0.6)
    return c


def membrane_tex(seed):
    c = base(PURPLE, seed, 7)
    mix(c, blot(seed + 1, 0.3), (150, 96, 118), 0.7)
    mix(c, blot(seed + 2, 0.12, 2), BEIGE, 0.5)
    veins(c, seed + 3, 5, PINK, rim=BORDO)
    return veins(c, seed + 4, 2, BORDO)


def nodule_mask(seed, count=4):
    r = rnd(seed)
    core = np.zeros((16, 16), bool)
    ring = np.zeros((16, 16), bool)
    for _ in range(count):
        x, y = r.randint(2, 13), r.randint(2, 13)
        core[y:y + 2, x:x + 2] = True
        ring[y - 1:y + 3, x - 1:x + 3] = True
    return core, ring & ~core


def stone_tex(seed):
    c = base((112, 108, 108), seed, 9)
    mix(c, blot(seed + 1, 0.3), (96, 92, 94), 0.7)
    veins(c, seed + 2, 4, BORDO, rim=(84, 78, 82))
    mix(c, blot(seed + 3, 0.14, 2), PURPLE, 0.55)
    return dots(c, seed + 4, 2, PINK)


def concrete_tex(seed):
    c = base((142, 140, 134), seed, 5)
    c[0, :] -= 12
    c[:, 0] -= 9
    yy, xx = np.mgrid[0:16, 0:16]
    creep = (smooth(seed + 1, 2) * 9 + yy) > 15
    mix(c, creep, PURPLE, 0.7)
    mix(c, creep & blot(seed + 2, 0.4, 1), BORDO, 0.7)
    veins(c, seed + 3, 3, BORDO, rim=PURPLE)
    return c


def bark_tex(seed, pustules=False):
    c = base(BARK, seed, 6)
    r = rnd(seed + 1)
    for x in range(16):
        if r.rand() < 0.4:
            c[:, x] = c[:, x] * 0.35 + np.array(BARK_DARK, dtype=float) * 0.65
    for _ in range(3):
        x, y0 = r.randint(0, 16), r.randint(0, 10)
        for y in range(y0, min(16, y0 + r.randint(4, 9))):
            c[y, x] = np.array(BORDO, dtype=float)
            c[y, (x + 1) % 16] = c[y, (x + 1) % 16] * 0.5 + np.array(PINK, dtype=float) * 0.5
            if r.rand() < 0.3:
                x = (x + r.choice([-1, 1])) % 16
    if pustules:
        core, ring = nodule_mask(seed + 5, 4)
        mix(c, ring, PURPLE, 0.9)
        mix(c, core, GLOW, 1.0)
    return c


def log_end_tex(seed):
    c = base(BEIGE, seed, 5)
    yy, xx = np.mgrid[0:16, 0:16]
    d = np.maximum(np.abs(xx - 7.5), np.abs(yy - 7.5))
    mix(c, d > 6.6, BARK_DARK, 1.0)
    mix(c, (d.astype(int) % 2 == 1) & (d < 6.6), GREYBROWN, 0.6)
    mix(c, d < 2, BORDO, 0.85)
    return veins(c, seed + 1, 2, PURPLE)


def leaves_tex(seed, colors, holes):
    c = base(colors[0], seed, 12)
    mix(c, blot(seed + 1, 0.4, 1), colors[1], 0.9)
    mix(c, blot(seed + 2, 0.2, 1), colors[2], 0.9)
    shade = blot(seed + 3, 0.3, 0)
    c[shade] *= 0.78
    alpha = np.where(blot(seed + 4, holes, 1), 0, 255)
    return c, alpha


def glass_tex(kind, seed):
    c = np.ones((16, 16, 3)) * np.array((176, 206, 200), dtype=float)
    a = np.full((16, 16), 54.0)
    yy, xx = np.mgrid[0:16, 0:16]
    sheen = (np.abs(xx - yy + 4) < 1) | (np.abs(xx - yy - 5) < 1)
    c[sheen] = (226, 240, 236)
    a[sheen] = 96
    if kind in ('dirty', 'cracked', 'overgrown'):
        grime = blot(seed + 1, 0.3, 2)
        mix(c, grime, (108, 124, 96), 0.8)
        a[grime] = 150
        drip = blot(seed + 2, 0.12, 1) & (yy > 8)
        mix(c, drip, (84, 98, 78), 0.9)
        a[drip] = 190
    if kind == 'cracked':
        r = rnd(seed + 3)
        for _ in range(4):
            x, y = 8, 8
            dx, dy = r.choice([-1, 1]), r.choice([-1, 1])
            for _ in range(9):
                if 0 <= x < 16 and 0 <= y < 16:
                    c[y, x] = (236, 244, 242)
                    a[y, x] = 235
                x += dx if r.rand() < 0.7 else 0
                y += dy if r.rand() < 0.7 else 0
        hole = (np.abs(xx - 8) + np.abs(yy - 8)) < 2
        a[hole] = 0
    if kind == 'overgrown':
        creep = (smooth(seed + 4, 2) * 10 + (15 - yy) * 0.9) > 11.5
        mix(c, creep, PURPLE, 0.95)
        mix(c, creep & blot(seed + 5, 0.35, 1), BORDO, 0.8)
        a[creep] = 255
        v = np.zeros((16, 16, 3))
        v[:] = c
        veins(v, seed + 6, 4, PINK)
        changed = np.any(v != c, axis=-1)
        c[changed] = v[changed]
        a[changed] = 255
    edge = (xx == 0) | (xx == 15) | (yy == 0) | (yy == 15) | (xx == 8)
    paintc = base(FRAME, seed + 7, 6)
    rust = blot(seed + 8, 0.22, 1)
    paintc[rust] = paintc[rust] * 0.4 + np.array((128, 92, 73)) * 0.6
    c[edge] = paintc[edge]
    a[edge] = 255
    c[(xx == 1) | (yy == 1) | (xx == 9)] *= 0.92
    return c, a


def frame_tex(seed):
    c = base(FRAME, seed, 6)
    c[0, :] += 12
    c[15, :] -= 26
    c[:, 0] -= 16
    c[:, 15] -= 10
    for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
        c[y, x] -= 44
        c[y - 1, x] += 10
    rust = blot(seed + 1, 0.24, 2)
    mix(c, rust, (128, 92, 73), 0.7)
    yy, _ = np.mgrid[0:16, 0:16]
    mix(c, blot(seed + 2, 0.25, 2) & (yy > 10), (96, 112, 84), 0.6)
    return c


def flesh(seed, color=BORDO, fold=PURPLE, spot=PINK):
    def m(f):
        n = fbm3(f.pos, 2.4, seed)
        c = M.C(color) * (0.86 + 0.28 * n)[..., None]
        band = np.sin(n * 26) > 0.5
        c = np.where(band[..., None], c * 0.45 + M.C(fold) * 0.55, c)
        s = fbm3(f.pos, 0.9, seed + 7) > 0.74
        c = np.where(s[..., None], c * 0.4 + M.C(spot) * 0.6, c)
        return np.where((f.edge == 0)[..., None], c * 0.86, c)
    return m


def shell(seed, lit=1.0):
    body = flesh(seed)

    def fn(f, c):
        if not f.side:
            return c
        u, v = uvn(f)
        r = np.sqrt((u - 0.5) ** 2 + ((v - 0.5) * 1.15) ** 2)
        c = M.paint_where(c, (r > 0.2) & (r < 0.36), tuple(int(k * lit) for k in GLOW), 0.85)
        c = M.paint_where(c, (r > 0.3) & (r < 0.36), PINK, 0.4)
        return M.paint_where(c, r <= 0.2, CORE, 0.92)
    return M.decal(body, fn)


def bark(seed, pustules=False):
    def m(f):
        n = fbm3(f.pos * np.array([3.0, 0.5, 3.0]), 1.6, seed)
        c = M.C(BARK) * (0.8 + 0.3 * n)[..., None]
        c = np.where((n < 0.36)[..., None], M.C(BARK_DARK) * (0.8 + 0.3 * n)[..., None], c)
        crack = fbm3(f.pos, 1.1, seed + 5) > 0.77
        c = np.where(crack[..., None], M.C(BORDO), c)
        if pustules:
            p = fbm3(f.pos, 0.8, seed + 9) > 0.8
            c = np.where(p[..., None], M.C(PURPLE), c)
        return c
    return m


def lump(cx, cz, w, h, mat, y=0.0, d=None):
    d = w if d is None else d
    return Box((cx - w / 2, y, cz - d / 2), (cx + w / 2, y + h, cz + d / 2), mat)


def egg(cx, cz, w, h, seed, y=0.0, lit=1.0, bright=False):
    skin = flesh(seed + 3)
    mid = lump(cx, cz, w, h * 0.5, shell(seed, lit), y + h * 0.2)
    if bright:
        glow(mid)
    return [lump(cx, cz, w * 0.7, h * 0.2, skin, y), mid, lump(cx, cz, w * 0.72, h * 0.2, skin, y + h * 0.7), lump(cx, cz, w * 0.4, h * 0.1, skin, y + h * 0.9)]


def husk(cx, cz, w, h, seed, y=0.0):
    skin = flesh(seed + 3, color=(74, 48, 60), fold=(98, 60, 78), spot=BEIGE)
    dark = M.solid(CORE, 0.1, seed=seed + 4)
    r = rnd(seed)
    b = [lump(cx, cz, w * 0.72, h * 0.2, skin, y), lump(cx, cz, w - 2.4, 0.4, dark, y + h * 0.2)]
    t = 1.2
    for k, (ox, oz, sw, sd) in enumerate(((-w / 2 + t / 2, 0, t, w), (w / 2 - t / 2, 0, t, w), (0, -w / 2 + t / 2, w - 2 * t, t), (0, w / 2 - t / 2, w - 2 * t, t))):
        b.append(lump(cx + ox, cz + oz, sw, h * (0.22 + 0.3 * r.rand()), skin, y + h * 0.2, sd))
    return b


def pad(x0, z0, x1, z1, seed, h=1.0):
    return Box((x0, 0, z0), (x1, h, z1), flesh(seed, color=PURPLE, fold=BORDO))


def infected_roots():
    m = bark(8101)
    return [Box((1, 0, 6), (15, 2.6, 9), m), Box((6.5, 0, 0.5), (9.5, 2, 6), m), Box((3, 0, 9), (5.6, 3.6, 15.5), m), Box((10, 0, 9), (12.4, 1.8, 13), m),
            Box((6, 2.6, 6.4), (10, 4.2, 8.6), bark(8102, True)), Box((12.4, 0, 2), (14.4, 1.6, 6), m), glow(lump(8, 7.5, 1.4, 1.2, M.solid(GLOW, 0.05, seed=8103), 4.2))]


def root_knot():
    m = bark(8111)
    k = bark(8112, True)
    return [Box((0, 0, 5.5), (4, 7, 10.5), m), Box((3, 5, 5), (13, 9.5, 11), k), Box((12, 0, 5.5), (16, 7, 10.5), m), Box((6, 9.5, 6.5), (10, 11.5, 9.5), m),
            Box((5.5, 0, 10.5), (8.5, 3, 15.5), m), Box((9, 0, 1), (11.5, 2.4, 5.5), m)]


def nodules(glowing, seed):
    skin = flesh(seed, color=PURPLE, fold=BORDO)
    b = [pad(2, 2, 14, 14, seed + 1, 0.8)]
    for cx, cz, w, h in ((5.5, 6, 6, 5), (10.5, 9.5, 5, 7), (6, 11.5, 4, 3.4), (11, 4.5, 3, 2.6)):
        b.append(lump(cx, cz, w, h, skin, 0.8))
        b.append(lump(cx, cz, w * 0.62, 1.2, skin, 0.8 + h))
        if glowing:
            b.append(glow(lump(cx, cz, w * 0.34, 0.9, M.solid(BRIGHT, 0.04, seed=seed + 5), 2.0 + h)))
    return b


def wall_growth():
    skin = flesh(8141, color=PURPLE, fold=BORDO)
    b = [Box((0, 0, 15), (16, 16, 16), flesh(8142)), Box((1, 2, 13.6), (9, 11, 15), skin), Box((7, 8, 13), (15, 15, 15), skin), Box((9, 0, 14), (15, 6, 15), skin),
         Box((3, 4, 12.6), (6.5, 8, 13.6), skin), glow(Box((10, 10.5, 12.4), (12.4, 12.9, 13), M.solid(BRIGHT, 0.04, seed=8143)))]
    return b


def ceiling_growth():
    skin = flesh(8151, color=PURPLE, fold=BORDO)
    b = [Box((0, 15, 0), (16, 16, 16), flesh(8152))]
    for cx, cz, w, h in ((4, 4.5, 5, 4), (11, 6, 4, 7), (7, 12, 6, 3), (13, 13, 3, 5), (3, 11, 2.4, 6)):
        b.append(lump(cx, cz, w, h, skin, 15 - h))
    b.append(glow(lump(11, 6, 1.6, 1, M.solid(BRIGHT, 0.04, seed=8153), 7)))
    return b


def hanging_tendrils():
    skin = flesh(8161, color=(112, 62, 84), fold=BORDO)
    b = [Box((2, 15, 2), (14, 16, 14), flesh(8162))]
    for cx, cz, w, h in ((4, 5, 2, 13), (8.5, 4, 1.6, 9), (11.5, 8, 2.2, 15), (6, 11, 1.8, 11), (10, 12.5, 1.4, 7), (3.5, 9, 1.2, 6)):
        b.append(lump(cx, cz, w, h, skin, 15 - h))
        b.append(lump(cx, cz, w + 1, 1.6, flesh(8163 + int(cx), color=PURPLE), 15 - h - 0.6))
    return b


def organic_pillar():
    skin = flesh(8171)
    rib = flesh(8172, color=PURPLE, fold=PINK)
    b = [Box((3, 0, 3), (13, 16, 13), skin)]
    for x0, z0, x1, z1 in ((1.6, 5, 3, 8), (13, 8, 14.4, 11.5), (5, 1.6, 8.5, 3), (7.5, 13, 11, 14.4)):
        b.append(Box((x0, 0, z0), (x1, 16, z1), rib))
    b.append(Box((2.2, 5, 9.5), (3, 9, 12.5), rib))
    b.append(glow(Box((12.9, 10, 4.5), (13.5, 12.4, 6.9), M.solid(BRIGHT, 0.04, seed=8173))))
    return b


def infected_sprouts():
    stem = M.solid((120, 88, 96), 0.1, seed=8181)
    tip = M.solid(PINK, 0.1, seed=8182)
    b = []
    for cx, cz, h in ((4, 5, 5), (8, 3.5, 8), (11.5, 7, 4), (6, 10, 9), (10.5, 12, 6), (3.5, 12.5, 3)):
        b.append(lump(cx, cz, 1, h, stem))
        b.append(lump(cx, cz, 2.4, 2, tip, h))
    return b


def spore_stalk():
    stem = flesh(8191, color=(112, 84, 92), fold=BORDO)
    cap = flesh(8192, color=PURPLE, fold=PINK)
    b = [lump(8, 8, 2.4, 11, stem), lump(8, 8, 7, 2.6, cap, 11), lump(8, 8, 4.4, 1.6, cap, 13.6), glow(lump(8, 8, 2, 0.8, M.solid(BRIGHT, 0.04, seed=8193), 15.2)),
         lump(4.5, 11.5, 1.4, 5, stem), lump(4.5, 11.5, 3.6, 1.8, cap, 5), lump(12, 4.5, 1.2, 3, stem), lump(12, 4.5, 3, 1.4, cap, 3)]
    return b


def leaf_mat(seed, colors):
    def m(f):
        n = fbm3(f.pos, 1.3, seed)
        c = np.where((n > 0.62)[..., None], M.C(colors[1]), M.C(colors[0]))
        c = np.where((n < 0.36)[..., None], M.C(colors[2]), c)
        return c * (0.84 + 0.3 * fbm3(f.pos, 0.6, seed + 3))[..., None]
    return m


def infected_bush():
    leaf = leaf_mat(8201, ((176, 150, 150), PINK, (128, 104, 112)))
    dry = leaf_mat(8202, (WITHER, (112, 116, 78), (98, 86, 76)))
    stem = M.solid(TWIG, 0.1, seed=8203)
    return [lump(8, 8, 2, 5, stem), lump(8, 8, 12, 5, leaf, 3), lump(7, 9, 8, 4, dry, 8), lump(10.5, 5.5, 5, 3, leaf, 7.5), lump(4, 5, 4, 3, dry, 1.5),
            lump(12.5, 11.5, 4, 4, leaf, 1), lump(7.5, 8.5, 4, 2, leaf, 12), glow(lump(11, 5, 1.2, 1.2, M.solid(GLOW, 0.05, seed=8204), 10.5))]


def egg_small():
    b = [pad(1.5, 2, 14.5, 14, 8211)]
    for k, (cx, cz, w, h) in enumerate(((5, 5.5, 4.4, 5.6), (10.5, 7, 3.6, 4.4), (6.5, 11, 3.4, 4), (11.5, 11.5, 2.6, 3))):
        b += egg(cx, cz, w, h, 8212 + k * 7, 1, lit=0.8)
    return b


def egg_cluster():
    b = [pad(0.5, 0.5, 15.5, 15.5, 8231)]
    for k, (cx, cz, w, h) in enumerate(((5, 5, 6.4, 9.6), (11.5, 9, 5.4, 7.6), (5, 11.5, 4.6, 6), (11.5, 3.5, 3.6, 4.6), (8.5, 13.5, 2.8, 3.4))):
        b += egg(cx, cz, w, h, 8232 + k * 7, 1)
    return b


def egg_single(active):
    b = [pad(1, 1, 15, 15, 8251), lump(8, 8, 9, 1.4, flesh(8252, color=PURPLE, fold=PINK), 1)]
    b += egg(8, 8, 12, 13.6, 8253, 2.4, lit=1.12 if active else 0.9, bright=active)
    for cx, cz in ((2.6, 4), (13.2, 11.5), (4, 13)):
        b.append(lump(cx, cz, 2.2, 2.4, flesh(8254, color=PURPLE), 1))
    return b


def egg_large():
    b = [pad(0.5, 0.5, 15.5, 15.5, 8261), lump(8, 8, 11, 2, flesh(8262, color=PURPLE, fold=PINK), 1)]
    b += egg(8, 8, 14, 25, 8263, 3)
    for cx, cz, w, h in ((2.4, 3, 3, 4), (13.5, 12.5, 3.4, 5), (3, 13, 2.4, 3)):
        b += egg(cx, cz, w, h, 8264 + int(cx), 1, lit=0.8)
    return b


def egg_hatched():
    b = [pad(1, 1, 15, 15, 8271)]
    b += husk(8, 8, 12, 13.6, 8272, 1)
    b.append(lump(12.5, 3.5, 4, 0.8, flesh(8273, color=(74, 48, 60)), 1))
    b.append(lump(3, 12.5, 3, 1.4, flesh(8274, color=(74, 48, 60)), 1))
    return b


def egg_husks():
    b = [pad(0.5, 0.5, 15.5, 15.5, 8281)]
    for k, (cx, cz, w, h) in enumerate(((5, 5, 6.4, 9.6), (11.5, 9.5, 5.4, 7.6), (5, 12, 4.6, 6))):
        b += husk(cx, cz, w, h, 8282 + k * 5, 1)
    b += egg(11.5, 3.5, 3.6, 4.6, 8290, 1, lit=0.7)
    return b


def wall_eggs():
    b = [Box((0, 1, 15), (16, 15, 16), flesh(8301, color=PURPLE, fold=BORDO))]
    for k, (cx, cy, w, h, d) in enumerate(((5, 9, 6, 7, 5.5), (11, 5.5, 5, 6, 4.5), (11.5, 12, 3.4, 3.6, 3), (4, 3.5, 3, 3, 2.6))):
        b.append(Box((cx - w / 2, cy - h / 2, 15 - d), (cx + w / 2, cy + h / 2, 15), shell(8302 + k * 3)))
        b.append(Box((cx - w * 0.3, cy - h * 0.3, 15 - d - 0.9), (cx + w * 0.3, cy + h * 0.3, 15 - d), flesh(8303 + k)))
    return b


def ceiling_sac():
    skin = flesh(8311)
    b = [Box((3, 15, 3), (13, 16, 13), flesh(8312, color=PURPLE)), lump(8, 8, 3, 3, skin, 12), lump(8, 8, 6, 2, skin, 10)]
    mid = lump(8, 8, 9, 6, shell(8313), 4)
    b += [mid, lump(8, 8, 6.4, 2, skin, 2), lump(8, 8, 3.4, 1.4, skin, 0.6)]
    return b


def pot(cx, cz, w, h, seed, y=0.0, soil=LOAM):
    clay = M.solid(CLAY, 0.1, seed=seed)
    return [lump(cx, cz, w - 1, h - 1.2, clay, y), lump(cx, cz, w, 1.2, clay, y + h - 1.2), lump(cx, cz, w - 1.6, 0.3, M.solid(soil, 0.14, seed=seed + 1), y + h)]


def dead_plant(cx, cz, h, seed, y=0.0):
    stem = M.solid(TWIG, 0.12, seed=seed)
    dry = leaf_mat(seed + 1, (WITHER, (112, 116, 78), (98, 86, 76)))
    return [lump(cx, cz, 0.8, h, stem, y), lump(cx + 0.8, cz, 2.6, 1.6, dry, y + h * 0.55), lump(cx - 0.6, cz + 0.4, 2.2, 1.4, dry, y + h - 1.2)]


def growth(cx, cz, w, h, seed, y=0.0):
    return [lump(cx, cz, w, h, flesh(seed, color=PURPLE, fold=BORDO), y), glow(lump(cx, cz, w * 0.4, 0.8, M.solid(BRIGHT, 0.04, seed=seed + 1), y + h))]


def bench_frame(seed):
    wood = timber(seed, light=(150, 122, 84), dark=(108, 84, 56), axis=0)
    fr = metal(seed + 1, rust=0.35)
    b = [Box((0, 11, 1.5), (16, 12.4, 14.5), wood), Box((0.6, 3.6, 2.5), (15.4, 4.6, 13.5), wood)]
    for x in (0.6, 14.2):
        for z in (2, 12.8):
            b.append(Box((x, 0, z), (x + 1.2, 11, z + 1.2), fr))
    b.append(Box((0, 12.4, 13.5), (16, 14, 14.5), wood))
    return b


def potting_bench(infected):
    b = bench_frame(8401)
    b += pot(3.5, 6, 4.4, 3.8, 8402, 12.4) + dead_plant(3.5, 6, 3.4, 8403, 16.2 - 0.0)[:2]
    b += pot(8.5, 9, 3.4, 3, 8404, 12.4) + pot(12.5, 5.5, 3.8, 3.4, 8405, 12.4)
    b += [Box((2, 4.6, 4), (8, 6, 12), M.solid((70, 96, 74), 0.08, seed=8406)), Box((2.6, 6, 4.6), (7.4, 6.3, 11.4), M.solid(LOAM, 0.14, seed=8407))]
    b += pot(12, 8, 4.4, 4, 8408, 4.6)
    if infected:
        b += growth(8.5, 9, 3, 2.4, 8409, 15.4) + growth(12.5, 5.5, 2.4, 1.6, 8411, 15.8)
        b += [Box((0.2, 4.6, 2), (2.2, 11, 5), flesh(8412, color=PURPLE, fold=BORDO)), Box((13.8, 0, 12.4), (16, 6, 15), flesh(8413))]
        b += egg(5, 8, 3.4, 4, 8414, 6.3, lit=0.8)
    else:
        b += dead_plant(12.5, 5.5, 3, 8415, 15.8)[:2]
    return b


def seed_trays():
    fr = metal(8421, rust=0.3)
    tray = M.solid((52, 56, 54), 0.08, seed=8422)

    def cells(f, c):
        if f.name != 'up':
            return c
        return M.shade_where(M.paint_where(c, (f.i % 4 != 0) & (f.j % 4 != 0), LOAM), (f.i % 4 == 2) & (f.j % 4 == 2) & (fbm3(f.pos, 1.0, 8423) > 0.45), 1.9)
    b = []
    for x in (0.8, 14):
        for z in (2, 13):
            b.append(Box((x, 0, z), (x + 1.2, 15, z + 1), fr))
    for y in (3, 8.5, 14):
        b.append(Box((0.8, y - 0.6, 2), (15.2, y, 14), fr))
        b.append(Box((1.6, y, 2.6), (14.4, y + 1.4, 13.4), M.decal(tray, cells)))
    b += dead_plant(5, 6, 1.6, 8424, 15.4)[:2] + dead_plant(11, 10, 1.4, 8425, 15.4)[:2]
    return b


def plant_pots():
    b = pot(4.5, 5, 6, 6, 8431) + dead_plant(4.5, 5, 7, 8432, 6) + pot(11.5, 8.5, 5, 4.6, 8433) + pot(5.5, 12, 4, 3.6, 8434)
    b += dead_plant(11.5, 8.5, 4, 8435, 4.6)[:2]
    b += [Box((10, 0, 1.5), (14.4, 3.4, 5), M.solid(CLAY, 0.1, seed=8436), rot=('y', 22.5, (12, 0, 3)))]
    return b


def large_planter(infected):
    b = pot(8, 8, 12, 9, 8441)
    if infected:
        b += [lump(8, 8, 9, 3.6, flesh(8442, color=PURPLE, fold=BORDO), 9), lump(6.5, 9, 5, 3, flesh(8443), 12.6)]
        b += egg(10.5, 6.5, 4, 5, 8444, 12.2) + growth(4.5, 5, 2.4, 2, 8445, 12.6)
        b.append(Box((13, 0, 5), (15.4, 6, 9), flesh(8446, color=PURPLE)))
    else:
        stem = M.solid(TWIG, 0.12, seed=8447)
        dry = leaf_mat(8448, (WITHER, (112, 116, 78), (98, 86, 76)))
        b += [lump(8, 8, 1.4, 7, stem, 9.3), lump(8, 8, 8, 3, dry, 12), lump(9.5, 7, 5, 1.6, dry, 15), Box((8.6, 11, 7.6), (12.4, 11.8, 8.4), stem), lump(5, 10.5, 3.6, 2, dry, 9.3)]
    return b


def grow_bed():
    wood = timber(8451, light=(136, 108, 74), dark=(98, 76, 50), axis=0)
    soil = M.solid(LOAM, 0.16, seed=8452)
    b = [Box((0, 0, 0), (16, 9, 1.4), wood), Box((0, 0, 14.6), (16, 9, 16), wood), Box((0, 0, 1.4), (1.4, 9, 14.6), wood), Box((14.6, 0, 1.4), (16, 9, 14.6), wood),
         Box((1.4, 0, 1.4), (14.6, 8, 14.6), soil)]
    for cx, cz, h, s in ((4, 4.5, 5, 1), (11, 4, 3.4, 2), (7.5, 8.5, 6, 3), (12, 11.5, 4, 4), (4, 12, 2.6, 5)):
        b += dead_plant(cx, cz, h, 8453 + s, 8)
    return b


def soil_bags():
    def bag(color, seed):
        return M.decal(M.fabric(color, seed=seed, weave=0.03, wrinkle=0.16),
                       lambda f, c: M.paint_where(c, f.side & (np.abs(uvn(f)[1] - 0.5) < 0.2) & (np.abs(uvn(f)[0] - 0.5) < 0.3), (86, 112, 74), 0.8))
    return [Box((1, 0, 2), (15, 4, 9), bag((196, 184, 150), 8461)), Box((2, 4, 2.6), (14.4, 7.6, 9.4), bag((188, 176, 140), 8462)),
            Box((3, 0, 9.6), (13, 3.4, 15), bag((176, 164, 132), 8463), rot=('y', 22.5, (8, 0, 12))), Box((5, 3.4, 10), (9, 4.2, 14), M.solid(LOAM, 0.16, seed=8464))]


def wheelbarrow():
    tray = paint((78, 116, 86), 8471, chip=0.25, rust=0.35)
    fr = metal(8472, rust=0.4)
    tyre = M.rubber(seed=8473)
    return [Box((2.5, 6, 3), (13.5, 7, 12.5), tray), Box((2.5, 7, 3), (3.5, 11, 12.5), tray), Box((12.5, 7, 3), (13.5, 11, 12.5), tray), Box((3.5, 7, 3), (12.5, 11, 4), tray),
            Box((3.5, 7, 11.5), (12.5, 10, 12.5), tray), Box((3.5, 7, 4), (12.5, 8.6, 11.5), M.solid(LOAM, 0.16, seed=8474)),
            Box((7, 0, 0), (9, 5, 5), tyre), Box((6.2, 2, 2), (9.8, 3, 3), fr), Box((3.5, 0, 10.5), (4.5, 6, 11.5), fr), Box((11.5, 0, 10.5), (12.5, 6, 11.5), fr),
            Box((3.5, 5, 2), (4.5, 6, 16), fr), Box((11.5, 5, 2), (12.5, 6, 16), fr), Box((6, 8.6, 5), (7, 12.5, 6), timber(8475), rot=('x', 22.5, (6.5, 8.6, 5.5)))]


def tool_rack():
    board = timber(8481, light=(140, 110, 76), dark=(100, 78, 52), axis=0)
    wood = timber(8482, light=(168, 138, 96), dark=(128, 100, 66))
    fr = metal(8483, rust=0.45)
    return [Box((0.5, 9, 15), (15.5, 11, 16), board), Box((2.4, 0.5, 14), (3.4, 15, 15), wood), Box((1, 12, 13.6), (4.8, 15.6, 14.6), fr),
            Box((7.2, 2, 14), (8.2, 15.5, 15), wood), Box((5.6, 0, 13.6), (9.8, 2, 14.8), fr), Box((6.2, 0, 13), (6.8, 2, 13.6), fr), Box((8.6, 0, 13), (9.2, 2, 13.6), fr),
            Box((12, 4, 14), (13, 14, 15), wood), Box((11.2, 0, 13.6), (13.8, 4.6, 14.6), fr), Box((14.2, 10.6, 14), (15.2, 12, 15), fr)]


def hose_reel():
    fr = metal(8491, rust=0.35)
    hose = M.decal(M.solid(HOSE, 0.08, seed=8492), lambda f, c: M.shade_where(c, (f.j % 2 == 0), 0.8))
    return [Box((2, 0, 4), (3.4, 12, 12), fr), Box((12.6, 0, 4), (14, 12, 12), fr), Box((3.4, 3, 3.5), (12.6, 12.5, 12.5), hose), Box((1, 7, 7.2), (15, 8.6, 8.8), fr),
            Box((14, 6.4, 6.6), (15.4, 9.2, 9.4), fr), Box((5, 0, 12.5), (8, 1.4, 16), hose), Box((8, 0, 13.5), (15.5, 1.4, 15), hose)]


def watering_cans():
    can = paint((92, 124, 96), 8501, chip=0.3, rust=0.3)
    zinc = metal(8502, rust=0.25)
    return [Box((2, 0, 3), (8.5, 7, 9.5), can), Box((8.5, 3, 5.6), (12.5, 4.4, 7), can), Box((12, 3.6, 5), (13.6, 6, 7.6), can), Box((3.4, 7, 5.6), (7, 9, 7), can),
            Box((8.5, 0, 10), (13.5, 5, 15), zinc, rot=('y', 22.5, (11, 0, 12.5))), Box((2.6, 0, 11.5), (6.4, 3, 15.4), M.solid(CLAY, 0.1, seed=8503))]


def jar(cx, cz, seed, y, tint):
    return [lump(cx, cz, 3, 4.6, M.solid(tint, 0.08, seed=seed), y), lump(cx, cz, 2.2, 0.8, M.solid((58, 58, 60), 0.05, seed=seed + 1), y + 4.6),
            lump(cx, cz, 1.2, 3, M.solid((70, 84, 52), 0.14, seed=seed + 2), y + 0.8)]


def specimen_case():
    body = timber(8511, light=(120, 92, 62), dark=(86, 64, 42), axis=0)
    b = [Box((0.5, 0, 2), (15.5, 9, 14), body), Box((0, 9, 1.5), (16, 10, 14.5), body)]
    for k, cx in enumerate((3.2, 8, 12.8)):
        b += jar(cx, 8, 8512 + k * 3, 10, ((150, 182, 150), (176, 150, 170), (158, 176, 190))[k])
    b += [Box((0.5, 10, 2), (15.5, 16, 2.4), M.solid((186, 212, 208), 0.03, seed=8520), skip=('up', 'down')), Box((0, 15.4, 1.5), (16, 16, 14.5), body)]
    b += [Box((0, 10, 1.5), (0.8, 15.4, 2.3), body), Box((15.2, 10, 1.5), (16, 15.4, 2.3), body), Box((0, 10, 13.7), (0.8, 15.4, 14.5), body), Box((15.2, 10, 13.7), (16, 15.4, 14.5), body)]
    return b


def microscope():
    body = paint((214, 212, 200), 8531, chip=0.1, rust=0.05)
    dark = M.solid((42, 44, 48), 0.06, seed=8532)
    return [Box((4.5, 0, 4), (11.5, 1.4, 12), dark), Box((7, 1.4, 9.5), (9, 9, 11.5), body), Box((7, 7.6, 5), (9, 9.6, 10.5), body), Box((7.2, 5, 5.2), (8.8, 7.6, 6.8), dark),
            Box((7.3, 9.6, 5.2), (8.7, 12.6, 6.6), dark, rot=('x', -22.5, (8, 9.6, 6))), Box((5.5, 3.4, 4.6), (10.5, 4, 8.6), dark),
            Box((6.6, 4, 5.6), (9.4, 4.2, 7.6), M.solid((196, 220, 216), 0.03, seed=8533)), Box((12, 0, 6), (14.8, 0.4, 10), M.solid((226, 222, 206), 0.04, seed=8534))]


def specimen_jars():
    b = []
    for k, (cx, cz) in enumerate(((4, 5), (9.5, 4.5), (6.5, 10.5), (12, 10))):
        b += jar(cx, cz, 8541 + k * 3, 0, ((150, 182, 150), (176, 150, 170), (158, 176, 190), (186, 178, 140))[k])
    return b


def botany_board():
    cork = M.solid((162, 124, 84), 0.1, cell=0.8, seed=8551)

    def pins(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        for k, (cx, cy, w, h, col) in enumerate(((0.22, 0.3, 0.14, 0.2, (226, 222, 206)), (0.5, 0.26, 0.12, 0.16, (212, 206, 180)), (0.78, 0.34, 0.14, 0.22, (226, 222, 206)),
                                                 (0.3, 0.72, 0.16, 0.16, (196, 204, 178)), (0.66, 0.72, 0.2, 0.18, (226, 222, 206)))):
            m = (np.abs(u - cx) < w) & (np.abs(v - cy) < h)
            c = M.paint_where(c, m, col)
            leaf = (np.abs(u - cx) < w * 0.45) & (np.abs(v - cy) < h * 0.6) & ((np.abs(u - cx) / w + np.abs(v - cy) / h) < 0.62)
            c = M.paint_where(c, leaf, ((92, 118, 70), (128, 112, 96), (112, 116, 78), PURPLE, (98, 110, 70))[k])
            c = M.paint_where(c, (np.abs(u - cx) < 0.02) & (np.abs(v - (cy - h + 0.03)) < 0.025), (176, 52, 46))
        return c
    fr = timber(8552, light=(120, 92, 62), dark=(86, 64, 42), axis=0)
    return [Box((0.5, 2, 15.2), (15.5, 14, 16), M.decal(cork, pins)), Box((0, 1.4, 15), (16, 2.2, 16), fr), Box((0, 13.8, 15), (16, 14.6, 16), fr),
            Box((0, 2.2, 15), (0.8, 13.8, 16), fr), Box((15.2, 2.2, 15), (16, 13.8, 16), fr)]


def plant_labels():
    stake = timber(8561, light=(176, 150, 104), dark=(136, 112, 74))
    tag = M.decal(M.solid((228, 224, 206), 0.04, seed=8562), lambda f, c: M.shade_where(c, f.side & (f.j % 2 == 1) & (f.edge > 0), 0.55))
    b = []
    for cx, cz, h in ((3.5, 4, 5), (9, 3, 4), (12.5, 8, 6), (5.5, 10.5, 4.4), (10, 13, 5)):
        b += [lump(cx, cz, 0.7, h, stake), Box((cx - 1.6, h - 0.4, cz - 0.3), (cx + 1.6, h + 2, cz + 0.3), tag)]
    return b


def irrigation_pipe():
    pipe = metal(8571, rust=0.3)
    brass = M.solid((176, 150, 84), 0.08, seed=8572)
    b = [Box((0, 12, 6.8), (16, 14.4, 9.2), pipe), Box((7, 14.4, 7.4), (9, 16, 8.6), pipe)]
    for x in (3, 12):
        b += [Box((x, 10.4, 7.3), (x + 1.4, 12, 8.7), brass), Box((x - 0.4, 9.8, 6.9), (x + 1.8, 10.4, 9.1), brass)]
    return b


CUBES = ['infected_soil', 'infected_grass', 'blighted_grass', 'brood_mass', 'brood_membrane', 'glowing_brood_mass', 'infected_stone', 'infected_concrete',
         'infected_log', 'bulging_infected_log', 'infected_leaves', 'withered_leaves', 'greenhouse_glass', 'overgrown_greenhouse_glass', 'greenhouse_frame']
PILLARS = {'infected_log', 'bulging_infected_log'}
LEAVES = {'infected_leaves', 'withered_leaves'}
GLASS = {'greenhouse_glass', 'overgrown_greenhouse_glass'}

SINGLE = {
    'infected_roots': (infected_roots, 'loose', [(1, 0, 0.5, 15, 4, 15.5)], 0),
    'root_knot': (root_knot, 'solid', [(0, 0, 5, 16, 9.5, 11)], 0),
    'infection_nodule': (lambda: nodules(False, 8121), 'loose', [(2, 0, 2, 14, 8, 14)], 0),
    'glowing_nodule': (lambda: nodules(True, 8131), 'loose', [(2, 0, 2, 14, 9, 14)], 7),
    'wall_growth': (wall_growth, 'wall', [(0, 0, 13, 16, 16, 16)], 3),
    'ceiling_growth': (ceiling_growth, 'ceiling', [(0, 8, 0, 16, 16, 16)], 3),
    'hanging_tendrils': (hanging_tendrils, 'ceiling', [(2, 0, 2, 14, 16, 14)], 0),
    'organic_pillar': (organic_pillar, 'solid', [(1.6, 0, 1.6, 14.4, 16, 14.4)], 3),
    'infected_sprouts': (infected_sprouts, 'loose', [(2, 0, 2, 14, 10, 14)], 0),
    'spore_stalk': (spore_stalk, 'loose', [(3, 0, 3, 13, 16, 13)], 6),
    'infected_bush': (infected_bush, 'loose', [(2, 0, 2, 14, 14, 14)], 0),
    'brood_egg_small': (egg_small, 'loose', [(1.5, 0, 2, 14.5, 7, 14)], 2),
    'brood_egg_cluster': (egg_cluster, 'solid', [(0.5, 0, 0.5, 15.5, 1, 15.5), (2, 1, 2, 14, 10, 14)], 4),
    'brood_egg': (lambda: egg_single(False), 'solid', [(1, 0, 1, 15, 1, 15), (2, 1, 2, 14, 16, 14)], 4),
    'active_brood_egg': (lambda: egg_single(True), 'egg', [(1, 0, 1, 15, 1, 15), (2, 1, 2, 14, 16, 14)], 8),
    'hatched_brood_egg': (egg_hatched, 'solid', [(1, 0, 1, 15, 1, 15), (2, 1, 2, 14, 8, 14)], 0),
    'brood_egg_husks': (egg_husks, 'solid', [(0.5, 0, 0.5, 15.5, 1, 15.5), (2, 1, 2, 14, 7, 14)], 0),
    'wall_brood_eggs': (wall_eggs, 'wall', [(0, 1, 9, 16, 15, 16)], 4),
    'hanging_brood_sac': (ceiling_sac, 'ceiling', [(3, 0, 3, 13, 16, 13)], 5),
    'potting_bench': (lambda: potting_bench(False), 'solid', [(0, 0, 1.5, 16, 12.4, 14.5)], 0),
    'infected_potting_bench': (lambda: potting_bench(True), 'solid', [(0, 0, 1.5, 16, 12.4, 14.5)], 3),
    'seed_trays': (seed_trays, 'solid', [(0.8, 0, 2, 15.2, 15.4, 14)], 0),
    'plant_pots': (plant_pots, 'loose', [(1, 0, 1.5, 15, 7, 15)], 0),
    'large_planter': (lambda: large_planter(False), 'solid', [(2, 0, 2, 14, 9.3, 14)], 0),
    'infected_planter': (lambda: large_planter(True), 'solid', [(2, 0, 2, 14, 9.3, 14)], 4),
    'grow_bed': (grow_bed, 'solid', [(0, 0, 0, 16, 9, 16)], 0),
    'soil_bags': (soil_bags, 'solid', [(1, 0, 2, 15, 7.6, 15)], 0),
    'wheelbarrow': (wheelbarrow, 'solid', [(2.5, 0, 0, 13.5, 11, 13)], 0),
    'garden_tool_rack': (tool_rack, 'wall', [(0.5, 0, 13, 15.5, 16, 16)], 0),
    'hose_reel': (hose_reel, 'solid', [(1, 0, 3.5, 15, 12.5, 12.5)], 0),
    'watering_cans': (watering_cans, 'loose', [(2, 0, 3, 14, 9, 15.4)], 0),
    'specimen_case': (specimen_case, 'solid', [(0, 0, 1.5, 16, 16, 14.5)], 0),
    'microscope': (microscope, 'loose', [(4.5, 0, 4, 11.5, 12.6, 12)], 0),
    'specimen_jars': (specimen_jars, 'loose', [(2, 0, 2.5, 14, 5.4, 12.5)], 0),
    'botany_board': (botany_board, 'wall', [(0, 1.4, 15, 16, 14.6, 16)], 0),
    'plant_labels': (plant_labels, 'loose', [(2, 0, 2.5, 14, 8, 13.5)], 0),
    'irrigation_pipe': (irrigation_pipe, 'ceiling', [(0, 9.8, 6.8, 16, 16, 9.2)], 0),
}
MULTI = {
    'large_brood_egg': (egg_large, (1, 2, 1), (0, 0, 0), [(0.5, 0, 0.5, 15.5, 1, 15.5), (1, 1, 1, 15, 28, 15)], 5),
}
SIGN_TEXT = {
    'sign_botanical': ('BOTANICAL RESEARCH', (58, 96, 70), 'STATION 4 - VISITORS REPORT TO OFFICE'), 'sign_greenhouse': ('GREENHOUSE', (58, 96, 70), 'KEEP DOORS CLOSED'),
    'sign_seed_vault': ('SEED STORE', (92, 84, 62), 'CLIMATE CONTROLLED'), 'sign_plant_lab': ('PLANT LABORATORY', (70, 84, 104), None),
}
NAMES = {
    'infected_soil': ('Infected Soil', 'Enfekte Toprak'), 'infected_grass': ('Infected Turf', 'Enfekte Çimen'), 'blighted_grass': ('Blighted Grass', 'Solgun Çimen'),
    'brood_mass': ('Brood Mass', 'Kuluçka Dokusu'), 'brood_membrane': ('Brood Membrane', 'Kuluçka Zarı'), 'glowing_brood_mass': ('Glowing Brood Mass', 'Parlayan Kuluçka Dokusu'),
    'infected_stone': ('Infected Stone', 'Enfekte Taş'), 'infected_concrete': ('Infected Concrete', 'Enfekte Beton'), 'infected_log': ('Infected Log', 'Enfekte Kütük'),
    'bulging_infected_log': ('Bulging Infected Log', 'Urlu Enfekte Kütük'), 'infected_leaves': ('Infected Leaves', 'Enfekte Yapraklar'),
    'withered_leaves': ('Withered Leaves', 'Solmuş Yapraklar'), 'greenhouse_glass': ('Greenhouse Glass', 'Sera Camı'),
    'overgrown_greenhouse_glass': ('Overgrown Greenhouse Glass', 'Enfeksiyon Sarmış Sera Camı'), 'greenhouse_frame': ('Greenhouse Frame', 'Sera İskeleti'),
    'infected_roots': ('Infected Roots', 'Enfekte Kökler'), 'root_knot': ('Infected Root Knot', 'Enfekte Kök Düğümü'), 'infection_nodule': ('Infection Nodules', 'Enfeksiyon Nodülleri'),
    'glowing_nodule': ('Glowing Nodules', 'Parlayan Nodüller'), 'wall_growth': ('Wall Growth', 'Duvar Oluşumu'), 'ceiling_growth': ('Ceiling Growth', 'Tavan Oluşumu'),
    'hanging_tendrils': ('Hanging Tendrils', 'Sarkık Filizler'), 'organic_pillar': ('Organic Pillar', 'Organik Sütun'), 'infected_sprouts': ('Infected Sprouts', 'Enfekte Filizler'),
    'spore_stalk': ('Spore Stalk', 'Spor Sapı'), 'infected_bush': ('Infected Bush', 'Enfekte Çalı'), 'brood_egg_small': ('Small Brood Eggs', 'Küçük Kuluçka Yumurtaları'),
    'brood_egg_cluster': ('Brood Egg Cluster', 'Kuluçka Yumurtası Kümesi'), 'brood_egg': ('Brood Egg', 'Kuluçka Yumurtası'), 'active_brood_egg': ('Active Brood Egg', 'Aktif Kuluçka Yumurtası'),
    'hatched_brood_egg': ('Hatched Brood Egg', 'Açılmış Kuluçka Yumurtası'), 'brood_egg_husks': ('Empty Brood Husks', 'Boş Kuluçka Kabukları'),
    'wall_brood_eggs': ('Wall Brood Eggs', 'Duvar Kuluçka Yumurtaları'), 'hanging_brood_sac': ('Hanging Brood Sac', 'Sarkık Kuluçka Kesesi'),
    'large_brood_egg': ('Large Brood Egg', 'Büyük Kuluçka Yumurtası'), 'potting_bench': ('Potting Bench', 'Bitki Yetiştirme Masası'),
    'infected_potting_bench': ('Infected Potting Bench', 'Enfekte Yetiştirme Masası'), 'seed_trays': ('Seed Tray Rack', 'Tohum Tepsisi Rafı'), 'plant_pots': ('Plant Pots', 'Saksılar'),
    'large_planter': ('Large Planter', 'Büyük Saksı'), 'infected_planter': ('Infected Planter', 'Enfekte Saksı'), 'grow_bed': ('Grow Bed', 'Yetiştirme Kasası'),
    'soil_bags': ('Soil Bags', 'Toprak Çuvalları'), 'wheelbarrow': ('Wheelbarrow', 'El Arabası'), 'garden_tool_rack': ('Garden Tool Rack', 'Bahçe Aletleri Askısı'),
    'hose_reel': ('Hose Reel', 'Hortum Makarası'), 'watering_cans': ('Watering Cans', 'Sulama Kovaları'), 'specimen_case': ('Botanical Specimen Case', 'Botanik Numune Dolabı'),
    'microscope': ('Microscope', 'Mikroskop'), 'specimen_jars': ('Specimen Jars', 'Numune Kavanozları'), 'botany_board': ('Botanical Record Board', 'Botanik Kayıt Panosu'),
    'plant_labels': ('Plant Labels', 'Bitki Etiketleri'), 'irrigation_pipe': ('Irrigation Pipe', 'Sulama Borusu'),
    'sign_botanical': ('Botanical Research Sign', 'Botanik Araştırma Tabelası'), 'sign_greenhouse': ('Greenhouse Sign', 'Sera Tabelası'),
    'sign_seed_vault': ('Seed Store Sign', 'Tohum Deposu Tabelası'), 'sign_plant_lab': ('Plant Laboratory Sign', 'Bitki Laboratuvarı Tabelası'),
}
ORGANIC = {'infected_roots', 'root_knot', 'infection_nodule', 'glowing_nodule', 'wall_growth', 'ceiling_growth', 'hanging_tendrils', 'organic_pillar', 'infected_sprouts',
           'spore_stalk', 'infected_bush', 'brood_egg_small', 'brood_egg_cluster', 'brood_egg', 'active_brood_egg', 'hatched_brood_egg', 'brood_egg_husks', 'wall_brood_eggs',
           'hanging_brood_sac', 'large_brood_egg'}
NO_DROP = {'active_brood_egg', 'hatched_brood_egg', 'brood_egg_husks', 'wall_growth', 'ceiling_growth', 'hanging_tendrils'}
WOODEN = {'potting_bench', 'infected_potting_bench', 'grow_bed', 'specimen_case', 'garden_tool_rack', 'botany_board', 'plant_labels'}
SHOVEL = ['infected_soil', 'infected_grass', 'blighted_grass']
HOE = ['brood_mass', 'brood_membrane', 'glowing_brood_mass', 'infected_leaves', 'withered_leaves']
AXE = ['infected_log', 'bulging_infected_log']
PICKAXE = ['infected_stone', 'infected_concrete', 'greenhouse_frame']


def save(name, rgb, alpha=None):
    to_img(rgb, alpha).save(os.path.join(ASSETS, 'textures/block', name + '.png'))


def cube_assets():
    ref = 'deadmeridian:block/'

    def model(name, body):
        write(os.path.join(ASSETS, 'models/block', name + '.json'), body)
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': ref + name})

    def simple(name, tex, **extra):
        save(name, tex)
        model(name, dict({'parent': 'minecraft:block/cube_all', 'textures': {'all': ref + name}}, **extra))
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'': [{'model': ref + name}, {'model': ref + name, 'y': 90}, {'model': ref + name, 'y': 180},
                                                                                    {'model': ref + name, 'y': 270}]}})
    simple('infected_soil', soil_tex(8001))
    simple('brood_mass', mass_tex(8011))
    simple('brood_membrane', membrane_tex(8021))
    simple('infected_stone', stone_tex(8031))
    simple('infected_concrete', concrete_tex(8041))
    save('greenhouse_frame', frame_tex(8051))
    model('greenhouse_frame', {'parent': 'minecraft:block/cube_all', 'textures': {'all': ref + 'greenhouse_frame'}})
    write(os.path.join(ASSETS, 'blockstates/greenhouse_frame.json'), {'variants': {'': {'model': ref + 'greenhouse_frame'}}})
    for name, top, body, bottom, seed in (('infected_grass', fuzz_tex(8061), soil_tex(8001), ref + 'infected_soil', 8062),
                                          ('blighted_grass', blight_tex(8071), dirt_tex(8072), 'minecraft:block/dirt', 8073)):
        save(name + '_top', top)
        save(name + '_side', side_tex(top, body, seed))
        model(name, {'parent': 'minecraft:block/cube_bottom_top', 'textures': {'top': ref + name + '_top', 'side': ref + name + '_side', 'bottom': bottom}})
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'': [{'model': ref + name}, {'model': ref + name, 'y': 90}, {'model': ref + name, 'y': 180},
                                                                                    {'model': ref + name, 'y': 270}]}})
    body = mass_tex(8081)
    core, ring = nodule_mask(8082, 5)
    mix(body, ring, PURPLE, 0.9)
    lit = np.zeros((16, 16, 3))
    lit[core] = BRIGHT
    lit[ring] = GLOW
    save('glowing_brood_mass', body)
    save('glowing_brood_mass_glow', lit, np.where(core | (ring & blot(8083, 0.5, 0)), 255, 0))
    faces = {f: {'texture': '#all', 'cullface': f} for f in ('north', 'south', 'east', 'west', 'up', 'down')}
    lights = {f: {'texture': '#glow', 'cullface': f} for f in faces}
    model('glowing_brood_mass', {'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout',
                                 'textures': {'all': ref + 'glowing_brood_mass', 'glow': ref + 'glowing_brood_mass_glow', 'particle': ref + 'glowing_brood_mass'},
                                 'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': faces},
                                              {'from': [0, 0, 0], 'to': [16, 16, 16], 'shade': False, 'neoforge_data': {'block_light': 15, 'sky_light': 15}, 'faces': lights}]})
    write(os.path.join(ASSETS, 'blockstates/glowing_brood_mass.json'), {'variants': {'': {'model': ref + 'glowing_brood_mass'}}})
    for name, seed, lumpy in (('infected_log', 8091, False), ('bulging_infected_log', 8095, True)):
        save(name, bark_tex(seed, lumpy))
        save(name + '_top', log_end_tex(seed + 2))
        tex = {'end': ref + name + '_top', 'side': ref + name}
        model(name, {'parent': 'minecraft:block/cube_column', 'textures': tex})
        write(os.path.join(ASSETS, 'models/block', name + '_horizontal.json'), {'parent': 'minecraft:block/cube_column_horizontal', 'textures': tex})
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'axis=y': {'model': ref + name}, 'axis=z': {'model': ref + name + '_horizontal', 'x': 90},
                                                                                'axis=x': {'model': ref + name + '_horizontal', 'x': 90, 'y': 90}}})
    for name, colors, holes, seed in (('infected_leaves', ((170, 150, 146), (186, 146, 160), (128, 108, 110)), 0.26, 8061), ('withered_leaves', (WITHER, (112, 116, 78), (98, 86, 76)), 0.42, 8065)):
        variants = []
        for k in range(2):
            rgb, alpha = leaves_tex(seed + k * 11, colors, holes)
            tex = name + ('' if k == 0 else '_%d' % k)
            save(tex, rgb, alpha)
            write(os.path.join(ASSETS, 'models/block', tex + '.json'), {'parent': 'minecraft:block/cube_all', 'render_type': 'minecraft:cutout_mipped', 'textures': {'all': ref + tex}})
            variants += [{'model': ref + tex}, {'model': ref + tex, 'y': 90}]
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': ref + name})
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'': variants}})
    variants = []
    for k, (kind, weight) in enumerate((('clean', 5), ('dirty', 4), ('cracked', 2))):
        rgb, alpha = glass_tex(kind, 8201 + k * 9)
        tex = 'greenhouse_glass' + ('' if k == 0 else '_' + kind)
        save(tex, rgb, alpha)
        write(os.path.join(ASSETS, 'models/block', tex + '.json'), {'parent': 'minecraft:block/cube_all', 'render_type': 'minecraft:translucent', 'textures': {'all': ref + tex}})
        variants.append({'model': ref + tex, 'weight': weight})
    write(os.path.join(ASSETS, 'models/item/greenhouse_glass.json'), {'parent': ref + 'greenhouse_glass'})
    write(os.path.join(ASSETS, 'blockstates/greenhouse_glass.json'), {'variants': {'': variants}})
    variants = []
    for k in range(2):
        rgb, alpha = glass_tex('overgrown', 8241 + k * 9)
        tex = 'overgrown_greenhouse_glass' + ('' if k == 0 else '_1')
        save(tex, rgb, alpha)
        write(os.path.join(ASSETS, 'models/block', tex + '.json'), {'parent': 'minecraft:block/cube_all', 'render_type': 'minecraft:translucent', 'textures': {'all': ref + tex}})
        variants += [{'model': ref + tex}, {'model': ref + tex, 'y': 180}]
    write(os.path.join(ASSETS, 'models/item/overgrown_greenhouse_glass.json'), {'parent': ref + 'overgrown_greenhouse_glass'})
    write(os.path.join(ASSETS, 'blockstates/overgrown_greenhouse_glass.json'), {'variants': {'': variants}})


def single_assets(only=None):
    for name, (fn, kind, shape, light) in SINGLE.items():
        if only and name not in only:
            continue
        D.MODELS[name] = (fn, 'cutout', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': D.horizontal_variants(model)})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})


def multi_assets(only=None):
    for name, (fn, dims, offset, shape, light) in MULTI.items():
        if only and name not in only:
            continue
        D.multipart(name, shift(fn(), offset[0] * 16, offset[1] * 16, offset[2] * 16), HATCH[name], dims, offset)
    for k, name in enumerate(HATCH_SIGNS):
        if only and name not in only:
            continue
        text, bg, sub = SIGN_TEXT[name]
        D.multipart(name, CD.wall_sign(text, bg, sub=sub, seed=8600 + k * 7), HATCH[name], (3, 1, 2), (1, 0, 1))


def everything():
    return CUBES + list(SINGLE) + list(MULTI) + list(HATCH_SIGNS)


def data():
    names = everything()
    for name in names:
        if name in NO_DROP:
            continue
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    for tool, group in (('shovel', SHOVEL), ('hoe', HOE), ('axe', AXE), ('pickaxe', PICKAXE)):
        tag = os.path.join(DATA, 'minecraft/tags/block/mineable/%s.json' % tool)
        t = json.load(open(tag)) if os.path.exists(tag) else {'replace': False, 'values': []}
        for name in group:
            if 'deadmeridian:' + name not in t['values']:
                t['values'].append('deadmeridian:' + name)
        write(tag, t)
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
    ground = 'BlockBehaviour.Properties.of().mapColor(MapColor.%s).strength(%s).sound(SoundType.%s)'
    for name, color, strength, sound in (('infected_soil', 'TERRACOTTA_GRAY', '0.6F', 'ROOTED_DIRT'), ('infected_grass', 'TERRACOTTA_PINK', '0.6F', 'NYLIUM'),
                                         ('blighted_grass', 'GRASS', '0.6F', 'GRASS'), ('brood_mass', 'TERRACOTTA_PURPLE', '0.8F', 'SLIME_BLOCK'),
                                         ('brood_membrane', 'TERRACOTTA_MAGENTA', '0.6F', 'SLIME_BLOCK'), ('infected_stone', 'STONE', '1.5F, 6.0F', 'STONE'),
                                         ('infected_concrete', 'STONE', '1.8F, 6.0F', 'STONE')):
        extra = '.requiresCorrectToolForDrops()' if 'stone' in name or 'concrete' in name else ''
        out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, %s%s);' % (name.upper(), name, ground % (color, strength, sound), extra))
    out.append('    public static final DeferredBlock<Block> GLOWING_BROOD_MASS = block("glowing_brood_mass", Block::new, %s.lightLevel(state -> 7));'
               % (ground % ('TERRACOTTA_PURPLE', '0.8F', 'SLIME_BLOCK')))
    for name in ('infected_log', 'bulging_infected_log'):
        out.append('    public static final DeferredBlock<RotatedPillarBlock> %s = block("%s", RotatedPillarBlock::new, %s.ignitedByLava()%s);'
                   % (name.upper(), name, ground % ('TERRACOTTA_LIGHT_GRAY', '2.0F', 'STEM'), '.lightLevel(state -> 3)' if 'bulging' in name else ''))
    for name in ('infected_leaves', 'withered_leaves'):
        out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.%s).strength(0.2F).sound(SoundType.AZALEA_LEAVES)'
                   '.noOcclusion().ignitedByLava().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));'
                   % (name.upper(), name, 'TERRACOTTA_PINK' if 'infected' in name else 'TERRACOTTA_BROWN'))
    for name in ('greenhouse_glass', 'overgrown_greenhouse_glass'):
        out.append('    public static final DeferredBlock<GreenhouseGlassBlock> %s = block("%s", GreenhouseGlassBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.NONE).strength(0.4F)'
                   '.sound(SoundType.GLASS).noOcclusion().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));' % (name.upper(), name))
    out.append('    public static final DeferredBlock<Block> GREENHOUSE_FRAME = plating("greenhouse_frame", MapColor.SNOW);')
    for name, (fn, kind, shape, light) in SINGLE.items():
        const = name.upper()
        organic = name in ORGANIC
        color = 'TERRACOTTA_PURPLE' if organic else 'WOOD' if name in WOODEN else 'METAL'
        sound = 'SLIME_BLOCK' if organic else 'WOOD' if name in WOODEN else 'METAL'
        lit = '.lightLevel(state -> %d)' % light if light else ''
        drop = '.noLootTable()' if name in NO_DROP else ''
        if kind == 'wall':
            out.append('    public static final DeferredBlock<WallDecalBlock> %s = block("%s", p -> new WallDecalBlock(p, %s), decal(MapColor.%s, SoundType.%s)%s%s);'
                       % (const, name, boxes(shape), color, sound, lit, drop))
        elif kind == 'egg':
            out.append('    public static final DeferredBlock<BroodEggBlock> %s = block("%s", p -> new BroodEggBlock(p, %s), BlockBehaviour.Properties.of().mapColor(MapColor.%s)'
                       '.strength(1.2F).sound(SoundType.%s).noOcclusion()%s%s);' % (const, name, boxes(shape), color, sound, lit, drop))
        elif name in ('glowing_nodule', 'spore_stalk'):
            out.append('    public static final DeferredBlock<SporeBlock> %s = block("%s", p -> new SporeBlock(p, %s), BlockBehaviour.Properties.of().mapColor(MapColor.%s)'
                       '.strength(0.4F).sound(SoundType.%s).noOcclusion().pushReaction(PushReaction.DESTROY)%s%s);' % (const, name, boxes(shape), color, sound, lit, drop))
        else:
            solid = 'true' if kind == 'solid' else 'false'
            push = '' if kind == 'solid' else '.pushReaction(PushReaction.DESTROY)'
            out.append('    public static final DeferredBlock<DecorBlock> %s = block("%s", p -> new DecorBlock(p, %s, %s), BlockBehaviour.Properties.of().mapColor(MapColor.%s)'
                       '.strength(%s).sound(SoundType.%s).noOcclusion()%s%s%s);' % (const, name, solid, boxes(shape), color, '1.2F' if kind == 'solid' else '0.4F', sound, push, lit, drop))
    for name, (fn, dims, offset, shape, light) in MULTI.items():
        cells = 'new int[][]{%s}' % ', '.join('{%d, %d, %d}' % c for c in HATCH[name])
        out.append('    public static final DeferredBlock<MultiDecorBlock> %s = fixture("%s", MapColor.TERRACOTTA_PURPLE, %s, %s);' % (name.upper(), name, cells, boxes(shape)))
    for name in HATCH_SIGNS:
        out.append('    public static final DeferredBlock<WallPanelBlock> %s = shopSign("%s");' % (name.upper(), name))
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
