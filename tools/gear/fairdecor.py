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
from cells import FAIR, FAIR_PANELS, FAIR_SIGNS, FAIR_POSTERS
from core import Box, fbm3, rand2
from blocks import ASSETS, DATA, write

uvn = SD.uvn
glow = SD.glow
grain = ND.grain
to_img = ND.to_img
C = M.C

BORDO = (124, 56, 64)
RED = (160, 62, 58)
YELLOW = (204, 172, 98)
TEAL = (72, 124, 118)
PURPLE = (104, 82, 122)
CREAM = (200, 188, 164)
DARK = (52, 52, 54)
WHITE = (216, 210, 198)
PINK = (198, 138, 150)
BLUE = (84, 112, 150)
TONES = {'red': RED, 'yellow': YELLOW, 'teal': TEAL, 'purple': PURPLE, 'cream': CREAM, 'blue': BLUE}


def paint(color, seed, chip=0.2, rust=0.22):
    return M.rust_over(M.painted(color, chip=chip, seed=seed), rust, seed=seed + 1)


def metal(seed, dark=False, rust=0.3):
    return M.rust_over(M.steel((84, 88, 92) if dark else (150, 152, 154), seed=seed, dark=dark), rust, seed=seed + 1)


def timber(seed, light=(150, 112, 72), dark=(106, 76, 46), axis=1):
    return M.wood(light, dark, axis=axis, seed=seed)


def cloth(color, seed, dirt=0.25):
    base = M.fabric(color, seed=seed, weave=0.05, wrinkle=0.14)

    def fn(f, c):
        n = fbm3(f.pos, 2.2, seed + 9)
        c[..., :3] *= (1 - dirt * np.clip((n - 0.45) * 3, 0, 1))[..., None]
        return c
    return M.decal(base, fn)


def banded(a, b, period, axis, seed, dirt=0.3):
    base = M.stripes(a, b, period, axis=axis, seed=seed)

    def fn(f, c):
        n = fbm3(f.pos, 2.4, seed + 5)
        c[..., :3] *= (0.86 + 0.18 * fbm3(f.pos, 0.5, seed + 6))[..., None]
        c[..., :3] = c[..., :3] * (1 - dirt * np.clip((n - 0.5) * 3, 0, 1))[..., None] + np.array((70, 62, 50)) * (dirt * np.clip((n - 0.5) * 3, 0, 1))[..., None]
        return c
    return M.decal(base, fn)


def wheel(x0, x1, cy, cz, r, tyre, hub=None):
    b = [Box((x0, cy - r * 0.62, cz - r), (x1, cy + r * 0.62, cz + r), tyre), Box((x0, cy - r, cz - r * 0.62), (x1, cy + r, cz + r * 0.62), tyre)]
    if hub:
        b.append(Box((x0 - 0.3, cy - r * 0.35, cz - r * 0.35), (x1 + 0.3, cy + r * 0.35, cz + r * 0.35), hub))
    return b


def label(text, size, bg, fg=(240, 232, 212), seed=1, border=None, px=None, rust=0.1, fade=0.3, tear=0.0):
    img = CD.text_panel(size, bg, [(text, px or int(size[1] * 0.62), 'narrow')], fg=fg, border=border, pad=3)
    return CD.weather(img, seed, rust=rust, tear=tear, fade=fade)


def plate(lo, hi, img, base, face='north', density=4):
    skip = tuple(n for n in ('north', 'south', 'east', 'west', 'up', 'down') if n != face)
    return CD.with_density(Box(lo, hi, CD.sampler(img, base=base, face=face), skip=skip), density)


def shift(boxes, dx, dy, dz):
    for b in boxes:
        b.lo = [b.lo[0] + dx, b.lo[1] + dy, b.lo[2] + dz]
        b.hi = [b.hi[0] + dx, b.hi[1] + dy, b.hi[2] + dz]
        if b.rot:
            axis, angle, o = b.rot
            b.rot = (axis, angle, (o[0] + dx, o[1] + dy, o[2] + dz))
    return boxes


def popcorn():
    def m(f):
        r = rand2(f.i // 1, f.j // 1, 5101)
        c = np.where((r > 0.55)[..., None], C((236, 222, 170)), C((214, 188, 110)))
        c = np.where((r < 0.12)[..., None], C((150, 112, 60)), c)
        return c * (0.9 + 0.15 * fbm3(f.pos, 0.6, 5102))[..., None]
    return m


def glass(seed):
    def m(f):
        u, v = uvn(f)
        c = C((92, 112, 110)) * (0.8 + 0.3 * fbm3(f.pos, 1.5, seed))[..., None]
        sheen = np.abs(u - v * 0.7 - 0.15) < 0.07
        c = np.where(sheen[..., None], c * 0.6 + 96, c)
        grime = fbm3(f.pos, 0.9, seed + 2) > 0.62
        c = np.where(grime[..., None], c * 0.72, c)
        return c
    return m


def popcorn_cart():
    body = paint(RED, 5111, chip=0.22)
    trim = paint(CREAM, 5113, chip=0.2)
    tyre = M.rubber((34, 34, 36), seed=5115)
    hub = paint(YELLOW, 5116)
    post = metal(5117)
    b = wheel(0.4, 2, 5, 9.5, 5, tyre, hub) + wheel(14, 15.6, 5, 9.5, 5, tyre, hub)
    b.append(Box((2, 5, 3), (14, 14, 13), body))
    b.append(Box((1.6, 13.4, 2.6), (14.4, 14.6, 13.4), trim))
    b.append(plate((3, 6.5, 2.9), (13, 11.5, 3), label('POPCORN', (80, 40), RED, fg=(238, 226, 190), seed=5118, border=(238, 226, 190), px=22), body, density=8))
    b.append(Box((7, 0, 3.4), (9, 5, 4.8), post))
    b.append(Box((3, 14.6, 4), (13, 18, 12), popcorn()))
    for x in (2.4, 12.8):
        for z in (3.2, 12):
            b.append(Box((x, 14.6, z), (x + 0.8, 25, z + 0.8), post))
    b.append(Box((2.4, 14.6, 12.4), (13.6, 25, 12.8), glass(5119)))
    b.append(Box((2.4, 14.6, 4), (2.8, 25, 12), glass(5120)))
    b.append(Box((13.2, 14.6, 4), (13.6, 25, 12), glass(5121)))
    b.append(Box((6, 20, 7), (10, 23.5, 10.5), M.steel((170, 172, 170), seed=5122)))
    b.append(Box((7.6, 23.5, 8.4), (8.4, 25, 9.2), post))
    b.append(Box((1.2, 25, 2), (14.8, 26.6, 14), banded(RED, CREAM, 3.4, 0, 5123)))
    b.append(Box((3, 26.6, 3.8), (13, 28, 12.2), banded(RED, CREAM, 3.4, 0, 5124)))
    b.append(Box((5.5, 28, 6), (10.5, 29, 10), body))
    b.append(Box((4, 10.5, 13), (5, 11.5, 16), post))
    b.append(Box((11, 10.5, 13), (12, 11.5, 16), post))
    b.append(Box((4, 10.5, 15.2), (12, 11.5, 16), timber(5125)))
    return b


def cotton_candy_machine():
    body = paint(PINK, 5131, chip=0.24)
    trim = paint(CREAM, 5132)
    steel = M.steel((166, 168, 166), seed=5133)
    post = metal(5134)
    tyre = M.rubber((34, 34, 36), seed=5135)
    b = wheel(1, 2.4, 2.5, 5, 2.5, tyre) + wheel(13.6, 15, 2.5, 5, 2.5, tyre)
    b.append(Box((2.4, 2, 3), (13.6, 11, 13), body))
    b.append(Box((11, 0, 11), (12.4, 2, 12.4), post))
    b.append(Box((3.6, 0, 11), (5, 2, 12.4), post))
    b.append(plate((3.4, 4, 2.9), (12.6, 9, 3), label('COTTON CANDY', (88, 44), PINK, fg=(246, 238, 226), seed=5136, px=17), body, density=8))
    b.append(Box((2, 11, 2.6), (14, 12, 13.4), trim))
    b.append(Box((3, 12, 3.6), (13, 14.5, 12.4), steel))
    b.append(Box((4, 14.5, 4.6), (12, 14.6, 11.4), M.solid((40, 40, 42), 0.05, seed=5137)))
    b.append(Box((7, 14.5, 7), (9, 16, 9), steel))

    def floss(color, seed):
        def m(f):
            n = fbm3(f.pos, 0.8, seed)
            return C(color) * (0.82 + 0.3 * n)[..., None] + (rand2(f.i, f.j, seed) > 0.8)[..., None] * 14
        return m
    for (x, z, col, sd, h) in ((4, 5, (226, 160, 182), 5138, 6), (10, 9.5, (150, 190, 214), 5139, 5)):
        b.append(Box((x + 0.8, 14.5, z + 0.8), (x + 1.2, 16.5, z + 1.2), timber(5140)))
        b.append(Box((x, 16.5, z), (x + 2.2, 16.5 + h, z + 2.2), floss(col, sd)))
        b.append(Box((x - 0.5, 17.5, z - 0.5), (x + 2.7, 15.5 + h, z + 2.7), floss(col, sd + 3)))
    for x in (3, 12.4):
        for z in (3.6, 11.8):
            b.append(Box((x, 14.5, z), (x + 0.6, 22, z + 0.6), post))
    b.append(Box((2.6, 22, 3.2), (13.4, 23, 12.8), trim))
    b.append(Box((4, 9, 13), (5, 10, 15.6), post))
    b.append(Box((11, 9, 13), (12, 10, 15.6), post))
    b.append(Box((4, 9, 14.8), (12, 10, 15.6), post))
    return b


def ice_cream_cart():
    body = paint(WHITE, 5151, chip=0.2)
    trim = paint(TEAL, 5152)
    post = metal(5153)
    tyre = M.rubber((34, 34, 36), seed=5154)
    hub = paint(TEAL, 5155)
    b = wheel(0.6, 2.2, 4, 6, 4, tyre, hub) + wheel(13.8, 15.4, 4, 6, 4, tyre, hub) + wheel(7, 9, 2.5, 13, 2.5, tyre)
    b.append(Box((2.2, 4, 2), (13.8, 13, 12.5), body))
    b.append(Box((2.2, 4, 2), (13.8, 6, 12.5), trim))

    def cone(f, c):
        u, v = uvn(f)
        scoop = ((u - 0.5) ** 2 * 1.2 + (v - 0.34) ** 2 * 3.2) < 0.03
        waf = (v > 0.42) & (v < 0.9) & (np.abs(u - 0.5) < (0.9 - v) * 0.34)
        c = M.paint_where(c, waf, (190, 142, 84))
        c = M.paint_where(c, scoop, (226, 150, 166))
        return c
    b.append(CD.with_density(Box((4.5, 6.4, 1.9), (11.5, 12.6, 2), M.decal(paint(WHITE, 5156, chip=0.1), cone), skip=('south', 'east', 'west', 'up', 'down')), 6))
    b.append(Box((1.8, 13, 1.6), (14.2, 14, 12.9), trim))
    for x in (3, 8.6):
        b.append(Box((x, 14, 3), (x + 4.4, 14.5, 11), M.steel((176, 178, 176), seed=5157 + int(x))))
        b.append(Box((x + 1.6, 14.5, 6.4), (x + 2.8, 15, 7.6), M.solid((40, 40, 42), 0.05, seed=5158)))
    b.append(Box((4, 10, 12.5), (5, 11, 15.8), post))
    b.append(Box((11, 10, 12.5), (12, 11, 15.8), post))
    b.append(Box((4, 10, 15), (12, 11, 15.8), post))
    b.append(Box((7.5, 14, 7.5), (8.5, 28, 8.5), post))
    shade = banded(TEAL, CREAM, 4, 0, 5159)
    b.append(Box((-2, 27, -2), (18, 28.4, 18), shade))
    b.append(Box((1, 28.4, 1), (15, 29.8, 15), shade))
    b.append(Box((4.5, 29.8, 4.5), (11.5, 31, 11.5), shade))
    b.append(Box((7.4, 31, 7.4), (8.6, 32, 8.6), post))
    return b


def turnstile():
    housing = M.rust_over(M.steel((150, 152, 150), seed=5171), 0.25, seed=5172)
    arm = M.steel((178, 180, 178), seed=5173)
    b = [Box((10.5, 0, 4.5), (15.5, 15, 11.5), housing), Box((10, 15, 4), (16, 16, 12), paint(DARK, 5174))]

    def slot(f, c):
        u, v = uvn(f)
        c = M.paint_where(c, (np.abs(u - 0.5) < 0.22) & (np.abs(v - 0.3) < 0.035), (26, 26, 28))
        c = M.paint_where(c, (np.abs(u - 0.5) < 0.12) & (v > 0.5) & (v < 0.62), (150, 44, 40))
        return c
    b.append(CD.with_density(Box((11.5, 6, 4.4), (14.5, 14, 4.5), M.decal(paint(DARK, 5175), slot), skip=('south', 'east', 'west', 'up', 'down')), 6))
    b.append(Box((2, 9.4, 7.4), (10.5, 10.6, 8.6), arm))
    b.append(Box((5, 5, 7.4), (10.8, 6.2, 8.6), arm, rot=('z', 45, (10.5, 9.8, 8))))
    b.append(Box((9.6, 8.6, 6.6), (10.6, 11.4, 9.4), housing))
    b.append(Box((0.4, 0, 6.8), (2, 13, 9.2), housing))
    b.append(Box((0.4, 12, 3), (2, 13.2, 13), arm))
    return b


def balloon_cluster():
    post = metal(5181, dark=True)
    string = M.solid((206, 200, 188), 0.05, seed=5182)
    b = [Box((6, 0, 6), (10, 2, 10), post), Box((7.6, 2, 7.6), (8.4, 20, 8.4), string)]

    def balloon(color, seed):
        def m(f):
            u, v = uvn(f)
            c = C(color) * (0.82 + 0.25 * fbm3(f.pos, 1.0, seed))[..., None]
            hl = ((u - 0.3) ** 2 + (v - 0.28) ** 2) < 0.02
            return np.where(hl[..., None], c * 0.7 + 80, c)
        return m
    for x, y, z, s, col, sd in ((2, 30, 3, 6, RED, 1), (8.5, 34, 7, 6.5, YELLOW, 2), (4.5, 38, 8.5, 6, TEAL, 3), (9, 27, 2.5, 5.5, PURPLE, 4), (1.5, 24, 9, 4, CREAM, 5)):
        b.append(Box((x, y, z), (x + s, y + s * 1.15, z + s), balloon(col, 5183 + sd)))
        b.append(Box((x + s / 2 - 0.5, y - 0.8, z + s / 2 - 0.5), (x + s / 2 + 0.5, y, z + s / 2 + 0.5), balloon(col, 5190 + sd)))
        b.append(Box((x + s / 2 - 0.2, 19, z + s / 2 - 0.2), (x + s / 2 + 0.2, y - 0.8, z + s / 2 + 0.2), string))
    b.append(Box((10.5, 2, 9.5), (14, 5, 12.5), balloon(RED, 5199)))
    b.append(Box((9, 2, 9.4), (10.5, 2.4, 9.8), string))
    return b


def map_image(seed):
    img = Image.new('RGBA', (184, 92), (206, 194, 160, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 183, 17], fill=BORDO + (255,))
    fnt, bb = CD.fitted(d, 'PARK MAP', 14, 170, False)
    d.text(((184 - (bb[2] - bb[0])) // 2 - bb[0], 2 - bb[1]), 'PARK MAP', font=fnt, fill=(240, 230, 200, 255))
    d.line([(92, 90), (92, 58), (40, 44), (92, 58), (140, 46), (92, 58), (92, 30)], fill=(150, 132, 100, 255), width=5)
    d.ellipse([20, 26, 56, 62], outline=RED + (255,), width=4)
    d.line([(38, 26), (38, 62)], fill=RED + (255,), width=2)
    d.line([(20, 44), (56, 44)], fill=RED + (255,), width=2)
    d.polygon([(78, 40), (92, 22), (106, 40)], fill=BORDO + (255,))
    d.rectangle([80, 40, 104, 48], fill=CREAM + (255,))
    d.arc([124, 24, 172, 70], 180, 360, fill=TEAL + (255,), width=4)
    d.arc([136, 40, 164, 66], 0, 200, fill=TEAL + (255,), width=4)
    for x, y, col in ((64, 70, YELLOW), (116, 72, PURPLE), (150, 78, YELLOW), (30, 76, TEAL)):
        d.rectangle([x, y, x + 10, y + 8], fill=col + (255,))
    d.ellipse([88, 80, 96, 88], fill=(196, 40, 36, 255))
    return CD.weather(img, seed, rust=0.1, tear=0.1, fade=0.35)


def park_map_board():
    post = timber(5201)
    b = [Box((2, 0, 7), (4.5, 34, 9.5), post), Box((43.5, 0, 7), (46, 34, 9.5), post), Box((1, 8, 7.6), (47, 31, 8.8), timber(5202, axis=0))]
    b.append(plate((2, 9, 7.5), (46, 30, 7.6), map_image(5203), timber(5202, axis=0), density=4))
    b.append(Box((0, 31, 5.5), (48, 32.5, 11), paint(BORDO, 5204)))
    b.append(Box((0, 32.5, 6.8), (48, 34, 9.8), paint(BORDO, 5205)))
    return shift(b, -16, 0, 0)


def plush(color, seed, ears='round', x=5.0, y=0.0, z=6.0, s=1.0, belly=None):
    fur = cloth(color, seed, dirt=0.4)
    pale = cloth(belly or tuple(min(255, c + 50) for c in color), seed + 1, dirt=0.3)

    def face(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        eye = (np.abs(v - 0.4) < 0.1) & ((np.abs(u - 0.28) < 0.09) | (np.abs(u - 0.72) < 0.09))
        return M.paint_where(c, eye, (24, 22, 22))

    def k(lo, hi, mat):
        return Box((x + lo[0] * s, y + lo[1] * s, z + lo[2] * s), (x + hi[0] * s, y + hi[1] * s, z + hi[2] * s), mat)
    b = [k((0, 0, 0.5), (6, 5.5, 4.5), fur), k((1.2, 0.8, 0.2), (4.8, 4.4, 0.5), pale), k((0.5, 5.5, 0.6), (5.5, 9.6, 4.6), M.decal(fur, face)),
         k((2, 5.9, 0), (4, 7.4, 0.6), pale), k((-1, 0, -1.2), (1.4, 1.8, 2.2), fur), k((4.6, 0, -1.2), (7, 1.8, 2.2), fur),
         k((-1, 2.6, 1.2), (0, 5, 3.4), fur), k((6, 2.6, 1.2), (7, 5, 3.4), fur)]
    if ears == 'round':
        b += [k((0, 9.2, 2), (1.8, 10.8, 3.2), fur), k((4.2, 9.2, 2), (6, 10.8, 3.2), fur)]
    else:
        b += [k((0.8, 9.6, 2.2), (2.2, 14, 3.2), fur), Box((x + 3.8 * s, y + 9.6 * s, z + 2.2 * s), (x + 5.2 * s, y + 13 * s, z + 3.2 * s), fur,
                                                           rot=('z', -45, (x + 4.5 * s, y + 9.6 * s, z + 2.7 * s)))]
    return b


def plush_bear():
    return plush((136, 96, 62), 5211)


def plush_rabbit():
    return plush((170, 150, 156), 5221, ears='long', belly=(214, 204, 200))


def prize_shelf():
    frame = timber(5231, light=(126, 92, 60), dark=(88, 62, 40))
    back = paint(TEAL, 5232, chip=0.3, rust=0.1)
    b = [Box((0.5, 0, 13.5), (15.5, 31, 15), back), Box((0.5, 0, 5), (1.8, 31, 13.5), frame), Box((14.2, 0, 5), (15.5, 31, 13.5), frame),
         Box((0.5, 30, 5), (15.5, 31.5, 15), frame)]
    for y in (0, 10, 20):
        b.append(Box((1.8, y, 5), (14.2, y + 1.2, 13.5), frame))
    toys = [(2.2, 1.2, (136, 96, 62), 'round'), (9.5, 1.2, (150, 80, 84), 'round'), (5.8, 11.2, (170, 150, 156), 'long'), (10.2, 21.2, (96, 120, 140), 'round')]
    for k, (x, y, col, ears) in enumerate(toys):
        b += plush(col, 5240 + k * 5, ears=ears, x=x, y=y, z=7.2, s=0.62)
    b.append(Box((2.4, 21.2, 8), (5.4, 24.2, 11), M.solid((176, 60, 52), 0.1, seed=5261)))
    b.append(Box((11, 11.2, 8.4), (13.4, 15, 10.8), paint(YELLOW, 5262)))
    return b


def toy_box():
    wood = paint(YELLOW, 5271, chip=0.34, rust=0.06)
    inner = timber(5272)
    b = [Box((2, 0, 3), (14, 1, 13), inner), Box((2, 1, 3), (14, 8, 4), wood), Box((2, 1, 12), (14, 8, 13), wood), Box((2, 1, 4), (3, 8, 12), wood),
         Box((13, 1, 4), (14, 8, 12), wood)]
    b.append(Box((2, 7.4, 12.6), (14, 15, 13.6), wood, rot=('x', 22.5, (8, 8, 13))))
    b.append(Box((4, 5, 5), (8, 9, 9), M.solid((170, 56, 50), 0.12, seed=5273)))
    b.append(Box((8.5, 4, 6.5), (11.5, 7, 9.5), paint(TEAL, 5274)))
    b.append(Box((9.5, 6, 9.5), (12.5, 9.5, 11.5), paint(PURPLE, 5275)))
    b += plush((136, 96, 62), 5276, x=3.6, y=4, z=8.6, s=0.55)
    b.append(Box((0, 0, 0.5), (2.6, 2.6, 3.1), paint(BLUE, 5277, chip=0.3)))
    return b


def ring_toss():
    skirt = banded(RED, CREAM, 3.2, 0, 5281)
    top = timber(5282, axis=0)
    b = [Box((0.5, 0, 0.5), (15.5, 8, 15.5), skirt), Box((0, 8, 0), (16, 9.2, 16), top)]
    glassy = [(54, 96, 62), (104, 70, 40), (54, 96, 62), (150, 150, 140)]
    k = 0
    for x in (2, 6.8, 11.6):
        for z in (2, 6.8, 11.6):
            col = glassy[k % 4]
            k += 1
            if k in (3, 8):
                b.append(Box((x - 0.5, 9.2, z + 0.4), (x + 4.2, 11, z + 2.2), M.solid(col, 0.1, seed=5283 + k)))
                continue
            b.append(Box((x, 9.2, z), (x + 2.4, 13.4, z + 2.4), M.solid(col, 0.1, seed=5283 + k)))
            b.append(Box((x + 0.7, 13.4, z + 0.7), (x + 1.7, 15.6, z + 1.7), M.solid(col, 0.1, seed=5290 + k)))
    ring = paint(YELLOW, 5299, chip=0.1)
    for x, y, z in ((1.2, 13.8, 1.2), (10.8, 9.3, 5.8), (5.6, 9.3, 12.2)):
        b += [Box((x, y, z), (x + 4, y + 0.5, z + 0.7), ring), Box((x, y, z + 3.3), (x + 4, y + 0.5, z + 4), ring),
              Box((x, y, z + 0.7), (x + 0.7, y + 0.5, z + 3.3), ring), Box((x + 3.3, y, z + 0.7), (x + 4, y + 0.5, z + 3.3), ring)]
    return b


def can_pyramid():
    shelf = timber(5301, axis=0)
    b = [Box((0, 0, 4), (16, 1.2, 12), shelf), Box((1, 1.2, 5), (2.2, 7, 11), shelf), Box((13.8, 1.2, 5), (15, 7, 11), shelf), Box((0, 7, 4), (16, 8.2, 12), shelf)]

    def can(seed):
        def fn(f, c):
            if f.side:
                u, v = uvn(f)
                c = M.paint_where(c, (v > 0.25) & (v < 0.75), [(160, 52, 48), (62, 96, 128), (198, 168, 80)][seed % 3])
            return c
        return M.decal(M.rust_over(M.steel((176, 178, 176), seed=seed), 0.3, seed=seed + 1), fn)
    spots = [(3.2, 8.2), (6.6, 8.2), (10, 8.2), (4.9, 12), (8.3, 12), (6.6, 15.8)]
    for k, (x, y) in enumerate(spots):
        b.append(Box((x, y, 6.5), (x + 3, y + 3.8, 9.5), can(5302 + k)))
    b.append(Box((12.2, 1.2, 6), (15, 3.8, 8.8), can(5310), rot=('y', 22.5, (13.6, 2, 7.4))))
    b.append(Box((4, 1.2, 6.6), (6.6, 3.8, 9.2), M.solid((196, 190, 170), 0.1, seed=5311)))
    return b


def gift_boxes():
    def wrapped(lo, hi, color, ribbon, seed):
        def fn(f, c):
            u, v = uvn(f)
            band = (np.abs(u - 0.5) < 0.1) | ((np.abs(v - 0.5) < 0.1) if f.name in ('up', 'down') else False)
            return M.paint_where(c, band, ribbon)
        return Box(lo, hi, M.decal(cloth(color, seed, dirt=0.35), fn))
    b = [wrapped((1.5, 0, 6), (9.5, 6.5, 14), PURPLE, YELLOW, 5321), wrapped((9, 0, 2), (15, 5, 8), TEAL, CREAM, 5323),
         wrapped((3.5, 6.5, 7.5), (8.5, 10.5, 12.5), RED, CREAM, 5325)]
    b.append(Box((5, 10.5, 9.4), (7, 11.6, 10.6), cloth(CREAM, 5327)))
    b.append(Box((1, 0, 1), (6, 3.4, 4.6), cloth(YELLOW, 5328, dirt=0.5), rot=('y', 22.5, (3.5, 0, 2.8))))
    return b


def gondola(color, seed, wrecked=False):
    def make():
        shell = paint(TONES[color], seed, chip=0.26, rust=0.3)
        trim = paint(CREAM, seed + 2, chip=0.25)
        steel = metal(seed + 4, dark=True, rust=0.4)
        dark = M.solid((30, 30, 34), 0.08, seed=seed + 6)
        y0 = 2
        b = [Box((7.3, 24, 7.3), (8.7, 32, 8.7), steel), Box((2, 23, 7.2), (14, 24.4, 8.8), steel)]
        b.append(Box((0.5, 21, 1.5), (15.5, 23, 14.5), shell))
        b.append(Box((2.5, 23, 3.5), (13.5, 24, 12.5), shell))
        b.append(Box((1, y0, 2), (15, y0 + 1.2, 14), steel))
        b.append(Box((1, y0 + 1.2, 2), (15, y0 + 8.5, 3.2), shell))
        b.append(Box((1, y0 + 1.2, 12.8), (15, y0 + 8.5, 14), shell))
        b.append(Box((1, y0 + 1.2, 3.2), (2.2, y0 + 8.5, 12.8), shell))
        if not wrecked:
            b.append(Box((13.8, y0 + 1.2, 3.2), (15, y0 + 8.5, 12.8), shell))
        else:
            b.append(Box((13.8, y0 + 1.2, 3.2), (15, y0 + 8.5, 7), shell))
        b.append(Box((0.8, y0 + 8.5, 1.8), (15.2, y0 + 9.6, 14.2), trim))
        for x, z in ((1, 2), (13.8, 2), (1, 12.8), (13.8, 12.8)):
            b.append(Box((x, y0 + 9.6, z), (x + 1.2, 21, z + 1.2), steel))
        b.append(Box((2.4, y0 + 1.2, 3.4), (13.6, y0 + 4.4, 5.6), dark))
        b.append(Box((2.4, y0 + 1.2, 10.4), (13.6, y0 + 4.4, 12.6), dark))
        if not wrecked:
            b.append(Box((2.2, y0 + 9.6, 13), (13.8, 21, 13.6), glass(seed + 8)))
        return b
    return make


def coaster_car(color, seed):
    def make():
        shell = paint(TONES[color], seed, chip=0.24, rust=0.28)
        trim = paint(CREAM, seed + 2, chip=0.22)
        steel = metal(seed + 4, dark=True, rust=0.4)
        seat = M.solid((36, 34, 36), 0.1, seed=seed + 6)
        b = [Box((1, 1, 1), (15, 2.5, 31), steel)]
        for z in (4, 24):
            b += wheel(0, 1.4, 2, z + 1.5, 2, steel) + wheel(14.6, 16, 2, z + 1.5, 2, steel)
        b.append(Box((1.5, 2.5, 6), (2.8, 10, 31), shell))
        b.append(Box((13.2, 2.5, 6), (14.5, 10, 31), shell))
        b.append(Box((1.5, 2.5, 29.6), (14.5, 12, 31), shell))
        b.append(Box((1.5, 2.5, 0.5), (14.5, 9, 6), shell))
        b.append(Box((3, 9, 1.5), (13, 10.5, 5.5), shell))
        b.append(Box((1.2, 5.2, 0.3), (14.8, 6.6, 31.2), trim))

        def grin(f, c):
            u, v = uvn(f)
            eye = (np.abs(v - 0.3) < 0.13) & ((np.abs(u - 0.27) < 0.1) | (np.abs(u - 0.73) < 0.1))
            c = M.paint_where(c, eye, (236, 228, 204))
            pupil = (np.abs(v - 0.33) < 0.07) & ((np.abs(u - 0.29) < 0.045) | (np.abs(u - 0.71) < 0.045))
            c = M.paint_where(c, pupil, (24, 22, 22))
            mouth = (v > 0.6) & (v < 0.82) & (np.abs(u - 0.5) < 0.34)
            c = M.paint_where(c, mouth, (40, 22, 24))
            teeth = mouth & (v < 0.7) & ((np.floor(u * 14) % 2) == 0)
            return M.paint_where(c, teeth, (236, 228, 204))
        b.append(CD.with_density(Box((2, 2.8, 0.4), (14, 8.8, 0.5), M.decal(shell, grin), skip=('south', 'east', 'west', 'up', 'down')), 5))
        for z in (9, 19.5):
            b.append(Box((2.8, 2.5, z), (13.2, 5.5, z + 6), seat))
            b.append(Box((2.8, 5.5, z + 5), (13.2, 12.5, z + 6.4), seat))
            b.append(Box((2.6, 9.6, z - 1.6), (13.4, 10.4, z - 0.8), steel))
            b.append(Box((7.6, 2.5, z - 1.6), (8.4, 9.6, z - 0.8), steel))
        return b
    return make


def carousel_horse(coat, saddle, seed):
    def make():
        hide = paint(coat, seed, chip=0.28, rust=0.05)
        mane = paint(tuple(int(c * 0.45) for c in coat) if sum(coat) > 300 else (190, 180, 160), seed + 2, chip=0.2, rust=0.05)
        tack = paint(saddle, seed + 4, chip=0.3, rust=0.05)
        gold = paint(YELLOW, seed + 6, chip=0.4, rust=0.2)
        b = [Box((7.3, 0, 7.8), (8.7, 32, 9.2), gold)]
        b.append(Box((5, 9, 3), (11, 15.5, 14.5), hide))
        b.append(Box((4.6, 13.2, 6.5), (11.4, 16.2, 11.5), tack))
        b.append(Box((4.8, 9.5, 8), (11.2, 13.2, 9.4), tack))
        b.append(Box((5.8, 14, -1.5), (10.2, 21, 3.5), hide, rot=('x', -22.5, (8, 14.5, 3))))
        b.append(Box((5.5, 19.5, -5.5), (10.5, 24, 0.5), hide))
        b.append(Box((6, 19.5, -8.5), (10, 22.4, -5.5), hide))
        b.append(Box((5.9, 24, -1.6), (7.1, 26, -0.4), hide))
        b.append(Box((8.9, 24, -1.6), (10.1, 26, -0.4), hide))
        b.append(Box((7.2, 16, 0.4), (8.8, 25, 3.6), mane, rot=('x', -22.5, (8, 16, 3))))

        def eye(f, c):
            u, v = uvn(f)
            return M.paint_where(c, ((u - 0.42) ** 2 + (v - 0.36) ** 2) < 0.012, (22, 20, 20))
        b.append(Box((5.4, 19.6, -5.4), (5.5, 23.9, 0.4), M.decal(hide, eye), skip=('north', 'south', 'east', 'up', 'down')))
        b.append(Box((10.5, 19.6, -5.4), (10.6, 23.9, 0.4), M.decal(hide, eye), skip=('north', 'south', 'west', 'up', 'down')))
        b.append(Box((5.6, 20.6, -8.6), (10.4, 21.4, -4), tack))
        for x in (5.2, 9.2):
            b.append(Box((x, 2.5, 3.2), (x + 1.6, 9.5, 5), hide, rot=('x', 22.5, (x + 0.8, 9.5, 4.1))))
            b.append(Box((x, 3.5, 12.4), (x + 1.6, 9.5, 14.2), hide, rot=('x', -22.5, (x + 0.8, 9.5, 13.3))))
        b.append(Box((7, 9, 14.5), (9, 15, 16.4), mane, rot=('x', 22.5, (8, 15, 14.5))))
        return b
    return make


def bumper_car(color, seed):
    def make():
        shell = paint(TONES[color], seed, chip=0.26, rust=0.2)
        bump = M.rubber((30, 30, 32), seed=seed + 2)
        seat = M.solid((44, 38, 36), 0.1, seed=seed + 4)
        steel = metal(seed + 6, dark=True, rust=0.3)
        trim = paint(CREAM, seed + 8, chip=0.25)
        b = [Box((0, 1, -1), (16, 4, 17), bump), Box((1.5, 0, 1), (14.5, 1, 15), steel)]
        b.append(Box((1.2, 4, 0.2), (14.8, 8.5, 6.5), shell))
        b.append(Box((2.2, 8.5, 1), (13.8, 9.6, 5.6), shell))
        b.append(Box((1.2, 4, 6.5), (2.6, 9, 15.8), shell))
        b.append(Box((13.4, 4, 6.5), (14.8, 9, 15.8), shell))
        b.append(Box((1.2, 4, 14.4), (14.8, 12, 15.8), shell))
        b.append(Box((2.6, 4, 9.5), (13.4, 6.4, 14.4), seat))
        b.append(Box((2.6, 6.4, 13.2), (13.4, 11.4, 14.4), seat))
        b.append(Box((7.4, 8.5, 5), (8.6, 11.5, 6.2), steel, rot=('x', 22.5, (8, 8.5, 5.6))))
        b.append(Box((5.8, 10.6, 6), (10.2, 11.6, 7), steel))
        b.append(Box((1.1, 6, 0.1), (14.9, 7, 15.9), trim))
        for x in (3.4, 10.6):
            b.append(glow(Box((x, 5, 0), (x + 2, 6.8, 0.2), M.solid((226, 214, 150), 0.08, seed=seed + 10))))
        b.append(Box((7.5, 12, 14.6), (8.5, 32, 15.6), steel))
        return b
    return make


def teacup(color, seed):
    def make():
        cup = paint(TONES[color], seed, chip=0.24, rust=0.08)
        rim = paint(CREAM, seed + 2, chip=0.2, rust=0.05)
        seat = M.solid((60, 48, 44), 0.1, seed=seed + 4)
        steel = metal(seed + 6)
        b = [Box((2.5, 0, 2.5), (13.5, 1.5, 13.5), rim), Box((0.5, 1.5, 0.5), (15.5, 3, 15.5), cup)]
        b.append(Box((0, 3, 0), (16, 10, 1.6), cup))
        b.append(Box((0, 3, 14.4), (16, 10, 16), cup))
        b.append(Box((0, 3, 1.6), (1.6, 10, 5), cup))
        b.append(Box((0, 3, 11), (1.6, 10, 14.4), cup))
        b.append(Box((14.4, 3, 1.6), (16, 10, 14.4), cup))
        b.append(Box((-0.3, 10, -0.3), (16.3, 11, 1.6), rim))
        b.append(Box((-0.3, 10, 14.4), (16.3, 11, 16.3), rim))
        b.append(Box((14.4, 10, 1.6), (16.3, 11, 14.4), rim))
        b.append(Box((-0.3, 10, 1.6), (1.6, 11, 5), rim))
        b.append(Box((-0.3, 10, 11), (1.6, 11, 14.4), rim))
        b.append(Box((1.6, 3, 11.6), (14.4, 6, 14.4), seat))
        b.append(Box((11.6, 3, 1.6), (14.4, 6, 11.6), seat))
        b.append(Box((7.2, 3, 7.2), (8.8, 9, 8.8), steel))
        b.append(Box((5.4, 9, 5.4), (10.6, 9.8, 10.6), steel))
        b.append(Box((16, 4.5, 6.5), (18, 5.8, 9.5), cup))
        b.append(Box((16, 8, 6.5), (18, 9.3, 9.5), cup))
        b.append(Box((17, 5.8, 6.5), (18, 8, 9.5), cup))
        return b
    return make


def kiddie_train(engine, color, seed):
    def make():
        shell = paint(TONES[color], seed, chip=0.26, rust=0.18)
        trim = paint(YELLOW, seed + 2, chip=0.3)
        steel = metal(seed + 4, dark=True)
        seat = M.solid((50, 42, 40), 0.1, seed=seed + 6)
        b = [Box((2.5, 1.5, 0), (13.5, 3, 16), steel)]
        for z in (3.5, 12.5):
            b += wheel(1.4, 2.6, 2.2, z, 2.2, steel, trim) + wheel(13.4, 14.6, 2.2, z, 2.2, steel, trim)
        if engine:
            b.append(Box((3.5, 3, 0.5), (12.5, 9.5, 9), shell))
            b.append(Box((3, 5.5, 0.2), (13, 6.5, 9.2), trim))
            b.append(Box((6.5, 9.5, 2), (9.5, 13, 5), steel))
            b.append(Box((6, 13, 1.5), (10, 14.2, 5.5), trim))
            b.append(Box((3, 3, 9), (13, 14, 15.5), shell))
            b.append(Box((2.5, 14, 8.5), (13.5, 15.2, 16), trim))
            b.append(Box((2.9, 9.5, 10.5), (3, 13, 14), glass(seed + 8), skip=('east',)))
            b.append(Box((13, 9.5, 10.5), (13.1, 13, 14), glass(seed + 9), skip=('west',)))
            b.append(glow(Box((7, 4, 0.3), (9, 6, 0.5), M.solid((226, 214, 150), 0.08, seed=seed + 10))))
        else:
            b.append(Box((3, 3, 0.5), (13, 8.5, 1.8), shell))
            b.append(Box((3, 3, 14.2), (13, 8.5, 15.5), shell))
            b.append(Box((3, 3, 1.8), (4.2, 8.5, 14.2), shell))
            b.append(Box((11.8, 3, 1.8), (13, 8.5, 14.2), shell))
            b.append(Box((2.7, 8.5, 0.2), (13.3, 9.4, 15.8), trim))
            b.append(Box((4.2, 3, 10), (11.8, 5.4, 14.2), seat))
            b.append(Box((4.2, 3, 3), (11.8, 5.4, 7), seat))
        b.append(Box((7.4, 2, 15.8), (8.6, 3, 17), steel))
        return b
    return make


def ride_console():
    body = paint(YELLOW, 5501, chip=0.25)
    dark = paint(DARK, 5502, chip=0.1)
    steel = metal(5503)
    b = [Box((3, 0, 5), (13, 11, 13), body), Box((2, 11, 3.5), (14, 13, 13.5), dark)]

    def panel(f, c):
        u, v = uvn(f)
        for k, col in enumerate(((176, 44, 40), (60, 140, 72), (206, 176, 60), (176, 44, 40))):
            m = ((u - 0.16 - k * 0.2) ** 2 + (v - 0.3) ** 2 * 0.8) < 0.004
            c = M.paint_where(c, m, col)
        c = M.paint_where(c, (u > 0.1) & (u < 0.55) & (v > 0.56) & (v < 0.84), (28, 40, 34))
        c = M.paint_where(c, (u > 0.66) & (u < 0.9) & (v > 0.58) & (v < 0.82), (150, 150, 146))
        return c
    b.append(CD.with_density(Box((2.4, 13, 4), (13.6, 13.1, 13), M.decal(dark, panel), skip=('north', 'south', 'east', 'west', 'down')), 5))
    b.append(Box((11, 13, 5), (12, 17, 6), steel, rot=('x', -22.5, (11.5, 13, 5.5))))
    b.append(Box((10.6, 16.6, 3), (12.4, 18.4, 4.8), M.solid((176, 44, 40), 0.08, seed=5504)))
    b.append(glow(Box((4, 13.1, 10.5), (5.4, 14.2, 11.9), M.solid((200, 52, 44), 0.08, seed=5505))))

    def hazard(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        return M.paint_where(c, (np.floor((u + v) * 5) % 2 == 0) & (v > 0.7), (34, 34, 36))
    b.append(Box((3, 0, 4.9), (13, 11, 5), M.decal(body, hazard), skip=('south', 'east', 'west', 'up', 'down')))
    return b


def queue_barrier():
    post = M.rust_over(M.steel((166, 168, 166), seed=5511), 0.3, seed=5512)
    rail = M.rust_over(M.steel((150, 152, 150), seed=5513), 0.35, seed=5514)
    b = [Box((0, 0, 6), (1.6, 15, 10), post), Box((14.4, 0, 6), (16, 15, 10), post), Box((0, 13.4, 7), (16, 15, 9), rail), Box((0, 2, 7.2), (16, 3.2, 8.8), rail)]
    for x in (3.2, 6.2, 9.2, 12.2):
        b.append(Box((x, 3.2, 7.5), (x + 0.8, 13.4, 8.5), rail))
    b.append(Box((0, 0, 4), (1.6, 0.8, 12), post))
    b.append(Box((14.4, 0, 4), (16, 0.8, 12), post))
    return b


def figure(kind, seed):
    def make():
        b = []
        if kind == 'ghoul':
            robe = cloth((46, 44, 50), seed, dirt=0.5)
            bone = M.solid((196, 188, 160), 0.1, seed=seed + 2)
            b.append(Box((4, 0, 5.5), (12, 3, 12), robe))
            b.append(Box((4.6, 3, 6), (11.4, 20, 11.4), robe))
            b.append(Box((3, 16, 6.5), (13, 21.5, 11), robe))
            b.append(Box((5, 21, 5), (11, 28.5, 11.5), robe))
            b.append(Box((5, 27.4, 4), (11, 29.4, 6), robe))

            def skull(f, c):
                u, v = uvn(f)
                eye = (np.abs(v - 0.36) < 0.13) & ((np.abs(u - 0.28) < 0.12) | (np.abs(u - 0.72) < 0.12))
                c = M.paint_where(c, eye, (16, 12, 12))
                c = M.paint_where(c, (np.abs(u - 0.5) < 0.06) & (np.abs(v - 0.58) < 0.07), (16, 12, 12))
                teeth = (v > 0.74) & (v < 0.92) & (np.abs(u - 0.5) < 0.3)
                c = M.paint_where(c, teeth & (np.floor(u * 12) % 2 == 0), (30, 24, 22))
                return c
            b.append(CD.with_density(Box((5.8, 21.4, 5.2), (10.2, 27, 5.5), M.decal(bone, skull), skip=('south', 'up', 'down')), 5))
            b.append(Box((1, 14, 1), (3.6, 16.6, 8), robe, rot=('y', 22.5, (3, 15, 8))))
            b.append(Box((12.4, 14, 1), (15, 16.6, 8), robe, rot=('y', -22.5, (13, 15, 8))))
            b.append(Box((1.2, 14.4, -0.8), (3, 16, 1.2), bone))
            b.append(Box((13, 14.4, -0.8), (14.8, 16, 1.2), bone))
        else:
            suit = banded(RED, CREAM, 2.6, 0, seed, dirt=0.4)
            skin = M.solid((214, 208, 196), 0.08, seed=seed + 2)
            hair = cloth((160, 70, 44), seed + 4, dirt=0.3)
            shoe = paint(RED, seed + 6, chip=0.3, rust=0.05)
            b.append(Box((3, 0, 3), (7.4, 2, 9.5), shoe))
            b.append(Box((8.6, 0, 3), (13, 2, 9.5), shoe))
            b.append(Box((4, 2, 6), (7.4, 12, 10), suit))
            b.append(Box((8.6, 2, 6), (12, 12, 10), suit))
            b.append(Box((3.6, 12, 5.4), (12.4, 22, 10.6), suit))
            b.append(Box((1.2, 13, 6), (3.6, 21.5, 10), suit))
            b.append(Box((12.4, 16, 2), (14.8, 21.5, 10), suit))
            b.append(Box((12.2, 15.4, 0.4), (15, 18, 2.4), skin))
            b.append(Box((1, 11, 6.2), (3.8, 13, 9.8), skin))
            b.append(Box((3, 21.4, 5), (13, 23, 11), cloth(CREAM, seed + 8)))

            def grin(f, c):
                u, v = uvn(f)
                c = M.paint_where(c, ((u - 0.5) ** 2 + (v - 0.52) ** 2 * 1.2) < 0.012, (190, 44, 40))
                eye = (np.abs(v - 0.34) < 0.1) & ((np.abs(u - 0.27) < 0.07) | (np.abs(u - 0.73) < 0.07))
                c = M.paint_where(c, eye, (22, 20, 22))
                brow = (np.abs(v - 0.18) < 0.035) & ((np.abs(u - 0.27) < 0.12) | (np.abs(u - 0.73) < 0.12))
                c = M.paint_where(c, brow, (64, 90, 130))
                mouth = (v > 0.68) & (v < 0.9) & (np.abs(u - 0.5) < 0.36 - (v - 0.68) * 0.8)
                c = M.paint_where(c, mouth, (150, 36, 36))
                c = M.paint_where(c, mouth & (v < 0.76) & (np.abs(u - 0.5) < 0.26), (30, 20, 20))
                return c
            b.append(Box((5, 23, 5), (11, 29.5, 11), skin))
            b.append(CD.with_density(Box((5, 23, 4.9), (11, 29.5, 5), M.decal(skin, grin), skip=('south', 'east', 'west', 'up', 'down')), 5))
            b.append(Box((3.4, 25, 6), (5, 30.5, 11.4), hair))
            b.append(Box((11, 25, 6), (12.6, 30.5, 11.4), hair))
            b.append(Box((6.2, 29.5, 6.4), (9.8, 32, 9.6), paint(PURPLE, seed + 10)))
        b.append(Box((2.5, 0, 12), (13.5, 1.2, 15), metal(seed + 12, dark=True)))
        b.append(Box((7.2, 1.2, 12.6), (8.8, 20, 14), metal(seed + 13, dark=True)))
        b.append(Box((7.2, 18.6, 9.5), (8.8, 20, 12.8), metal(seed + 14, dark=True)))
        return b
    return make


def mannequin():
    skin = M.solid((206, 196, 176), 0.07, seed=5601)
    coat = banded(BORDO, YELLOW, 3, 0, 5602, dirt=0.3)
    stand = metal(5603, dark=True)
    b = [Box((4, 0, 4.5), (12, 1, 11.5), stand), Box((7.4, 1, 7.4), (8.6, 13, 8.6), stand)]
    b.append(Box((4.4, 13, 6), (11.6, 23.5, 10), coat))
    b.append(Box((3.6, 22, 5.6), (12.4, 24, 10.4), paint(YELLOW, 5604, chip=0.3)))
    b.append(Box((2.2, 14, 6.4), (4.4, 23, 9.6), coat))
    b.append(Box((11.6, 14, 6.4), (13.8, 23, 9.6), coat))
    b.append(Box((7, 24, 7), (9, 25.2, 9), skin))
    b.append(Box((5.6, 25.2, 5.6), (10.4, 30.4, 10.4), skin))
    b.append(Box((4.6, 30.2, 4.6), (11.4, 31, 11.4), paint(DARK, 5605)))
    b.append(Box((5.8, 31, 5.8), (10.2, 32, 10.2), paint(DARK, 5606)))
    return b


def mask_wall():
    back = timber(5611, axis=0)

    def mask(happy, color, seed):
        def fn(f, c):
            if f.name != 'north':
                return c
            u, v = uvn(f)
            eye = (np.abs(v - 0.34) < 0.09) & ((np.abs(u - 0.28) < 0.13) | (np.abs(u - 0.72) < 0.13))
            c = M.paint_where(c, eye, (20, 18, 18))
            arc = (v - 0.72) + (0.9 if happy else -0.9) * (u - 0.5) ** 2
            c = M.paint_where(c, (np.abs(arc) < 0.06) & (np.abs(u - 0.5) < 0.32), (20, 18, 18))
            return c
        return M.decal(paint(color, seed, chip=0.3, rust=0.05), fn)
    b = [Box((0.5, 2, 15.4), (15.5, 14.5, 16), back)]
    b.append(CD.with_density(Box((1.2, 6, 14.2), (7.4, 14, 15.4), mask(True, CREAM, 5612)), 4))
    b.append(CD.with_density(Box((8.6, 3, 14.2), (14.8, 11, 15.4), mask(False, YELLOW, 5614)), 4))
    b.append(Box((6.4, 4, 15), (9.6, 5, 15.4), cloth(BORDO, 5616)))
    return b


def costume_rack():
    steel = metal(5621)
    b = [Box((0.5, 0, 6), (1.7, 28, 10), steel), Box((14.3, 0, 6), (15.5, 28, 10), steel), Box((0.5, 27, 7.4), (15.5, 28.2, 8.6), steel),
         Box((0.5, 0, 4), (1.7, 1, 12), steel), Box((14.3, 0, 4), (15.5, 1, 12), steel)]
    outfits = [(2.2, banded(RED, CREAM, 2.4, 0, 5622), 18), (5, cloth(PURPLE, 5623), 22), (7.8, banded(YELLOW, TEAL, 2.2, 1, 5624), 16), (11, cloth((60, 60, 66), 5625), 21)]
    for x, mat, length in outfits:
        b.append(Box((x, 26.6 - length, 5.2), (x + 2.4, 26.6, 10.8), mat))
        b.append(Box((x + 0.9, 26.6, 7.6), (x + 1.5, 27.4, 8.4), steel))
    b.append(Box((3, 0, 5), (7, 2.4, 9), paint(RED, 5626, chip=0.3, rust=0.05)))
    return b


def show_trunk():
    hide = paint((84, 60, 48), 5631, chip=0.3, rust=0.1)
    band = M.rust_over(M.steel((150, 138, 96), seed=5632), 0.35, seed=5633)
    b = [Box((1, 0, 3), (15, 9, 13), hide), Box((0.8, 9, 2.8), (15.2, 12, 13.2), hide)]
    for x in (2.6, 12):
        b.append(Box((x, 0, 2.7), (x + 1.4, 12.2, 13.3), band))
    b.append(Box((7, 6.5, 2.5), (9, 9.6, 3), band))

    def star(f, c):
        u, v = uvn(f)
        c = M.paint_where(c, (np.abs(u - 0.5) + np.abs(v - 0.5)) < 0.2, (200, 168, 96))
        return c
    b.append(CD.with_density(Box((4.4, 1.5, 2.9), (7, 6, 3), M.decal(hide, star), skip=('south', 'east', 'west', 'up', 'down')), 4))
    return b


def mirror(broken):
    def make():
        frame = paint(YELLOW, 5641, chip=0.34, rust=0.15)

        def silver(f, c):
            u, v = uvn(f)
            c[..., :3] = C((150, 166, 170)) * (0.72 + 0.4 * (1 - np.abs(u * 0.6 + v * 0.4 - 0.5)))[..., None]
            streak = np.abs(u - v * 0.5 - 0.2) < 0.05
            c[..., :3] = np.where(streak[..., None], c[..., :3] * 0.7 + 78, c[..., :3])
            spots = fbm3(f.pos, 0.9, 5642) > 0.68
            c[..., :3] = np.where(spots[..., None], c[..., :3] * 0.55, c[..., :3])
            if broken:
                lines = np.zeros(u.shape, dtype=bool)
                for a, ox, oy in ((0.9, 0.42, 0.38), (-1.4, 0.42, 0.38), (0.2, 0.42, 0.38), (2.6, 0.42, 0.38), (-0.5, 0.42, 0.38)):
                    lines |= np.abs((v - oy) - a * (u - ox)) < 0.012 * (1 + abs(a))
                c[..., :3] = np.where(lines[..., None], np.array((34, 38, 40.0)), c[..., :3])
                gone = (fbm3(f.pos, 2.6, 5643) > 0.63) & (v > 0.45)
                c[..., :3] = np.where(gone[..., None], np.array((42, 40, 40.0)), c[..., :3])
            return c
        b = [Box((0, 0, 13.6), (16, 32, 16), frame)]
        b.append(CD.with_density(Box((1.4, 1.4, 13.4), (14.6, 30.6, 13.6), M.decal(M.solid((150, 166, 170), 0.02, seed=5644), silver), skip=('south', 'east', 'west', 'up', 'down')), 3))
        return b
    return make


def mascot_statue():
    fur = paint((208, 172, 100), 5651, chip=0.28, rust=0.08)
    belly = paint(CREAM, 5652, chip=0.26, rust=0.08)
    coat = paint(TEAL, 5653, chip=0.3, rust=0.08)
    mane = paint((126, 82, 50), 5654, chip=0.25, rust=0.08)
    base = M.solid((120, 118, 112), 0.1, seed=5655)
    o = 0
    b = [Box((o - 6, 0, o - 6), (o + 22, 4, o + 22), base)]
    b += [Box((o - 2, 4, o + 2), (o + 6, 14, o + 12), fur), Box((o + 10, 4, o + 2), (o + 18, 14, o + 12), fur)]
    b += [Box((o - 3, 4, o - 3), (o + 7, 7, o + 12), fur), Box((o + 9, 4, o - 3), (o + 19, 7, o + 12), fur)]
    b.append(Box((o - 3, 14, o + 1), (o + 19, 36, o + 14), coat))
    b.append(Box((o + 2, 15, o + 0.2), (o + 14, 33, o + 1), belly))
    b.append(Box((o + 6.5, 30, o - 0.4), (o + 9.5, 34, o + 0.4), paint(YELLOW, 5656)))
    b.append(Box((o - 8, 22, o + 3), (o - 3, 35, o + 12), coat))
    b.append(Box((o - 8.5, 17, o + 3.5), (o - 3.5, 22, o + 11.5), fur))
    b.append(Box((o + 19, 30, o + 3), (o + 24, 36, o + 12), coat))
    b.append(Box((o + 19, 36, o + 3), (o + 24, 50, o + 12), coat))
    b.append(Box((o + 18.5, 50, o + 3.5), (o + 24.5, 55, o + 11.5), fur))
    b.append(Box((o - 2, 36, o), (o + 18, 52, o + 15), fur))

    def face(f, c):
        u, v = uvn(f)
        eye = (np.abs(v - 0.34) < 0.1) & ((np.abs(u - 0.27) < 0.07) | (np.abs(u - 0.73) < 0.07))
        c = M.paint_where(c, eye, (22, 20, 20))
        shine = (np.abs(v - 0.3) < 0.03) & ((np.abs(u - 0.25) < 0.025) | (np.abs(u - 0.71) < 0.025))
        c = M.paint_where(c, shine, (236, 230, 214))
        return c
    b.append(CD.with_density(Box((o - 2, 36, o - 0.1), (o + 18, 52, o), M.decal(fur, face), skip=('south', 'east', 'west', 'up', 'down')), 3))
    b.append(Box((o + 3, 37, o - 3), (o + 13, 44, o), belly))
    b.append(Box((o + 6.5, 42, o - 3.6), (o + 9.5, 44, o - 3), paint(DARK, 5657)))

    def smile(f, c):
        u, v = uvn(f)
        arc = (v - 0.3) - 1.4 * (u - 0.5) ** 2
        return M.paint_where(c, (np.abs(arc - 0.3) < 0.07) & (np.abs(u - 0.5) < 0.36), (40, 24, 24))
    b.append(CD.with_density(Box((o + 3, 37, o - 3.1), (o + 13, 42, o - 3), M.decal(belly, smile), skip=('south', 'east', 'west', 'up', 'down')), 4))
    b.append(Box((o - 5, 34, o + 6), (o + 21, 56, o + 17), mane))
    b += [Box((o - 3, 52, o + 3), (o + 2, 58, o + 6), fur), Box((o + 14, 52, o + 3), (o + 19, 58, o + 6), fur)]
    b.append(Box((o + 3, 52, o + 5), (o + 13, 54, o + 11), paint(YELLOW, 5658, chip=0.4)))
    for x in (3, 7, 11):
        b.append(Box((o + x, 54, o + 5), (o + x + 2, 57, o + 11), paint(YELLOW, 5659, chip=0.4)))
    return b


def stage_light(lit=True):
    def make():
        can = paint(DARK, 5661, chip=0.2)
        yoke = metal(5662, dark=True)
        lens = M.solid((244, 232, 180) if lit else (96, 92, 78), 0.08, seed=5663)
        b = [Box((7, 13, 7), (9, 16, 9), yoke), Box((2.5, 12, 7.3), (13.5, 13, 8.7), yoke), Box((2.5, 5, 7.3), (3.5, 12, 8.7), yoke), Box((12.5, 5, 7.3), (13.5, 12, 8.7), yoke)]
        b.append(Box((3.5, 2, 4), (12.5, 11, 12), can))
        b.append(Box((4.5, 11, 5), (11.5, 12, 11), can))
        glass = Box((4.5, 1.2, 5), (11.5, 2, 11), lens)
        b.append(glow(glass) if lit else glass)
        for x0, x1, z0, z1 in ((3, 13, 3.4, 4), (3, 13, 12, 12.6), (3, 3.5, 4, 12), (12.5, 13, 4, 12)):
            b.append(Box((x0, 0, z0), (x1, 2.6, z1), paint(DARK, 5664, chip=0.3)))
        return b
    return make


def bulb_string(lit):
    def make():
        wire = M.solid((30, 30, 32), 0.05, seed=5671)
        b = [Box((0, 12.6, 15.2), (16, 13.2, 15.8), wire)]
        cols = [(214, 84, 70), (226, 196, 96), (90, 170, 160), (150, 110, 180), (226, 196, 96)]
        for k, x in enumerate((1, 4.2, 7.4, 10.6, 13.8)):
            dead = not lit or k in (1, 3)
            col = tuple(int(c * 0.45) for c in cols[k]) if dead else cols[k]
            drop = 0.6 if k % 2 else 0
            bulb = Box((x, 10.2 - drop, 14.6), (x + 1.4, 12.2 - drop, 16), M.solid(col, 0.08, seed=5672 + k))
            b.append(bulb if dead else glow(bulb))
            b.append(Box((x + 0.35, 12.2 - drop, 15.1), (x + 1.05, 12.8, 15.9), wire))
        return b
    return make


def bunting():
    cord = M.solid((70, 62, 50), 0.06, seed=5681)
    b = [Box((0, 13.4, 15.3), (16, 13.9, 15.8), cord)]
    cols = [RED, CREAM, TEAL, YELLOW, PURPLE]
    for k, x in enumerate((0.2, 3.4, 6.6, 9.8, 13)):
        def tri(f, c, k=k):
            u, v = uvn(f)
            keep = np.abs(u - 0.5) < (1 - v) * 0.5
            if k == 3:
                keep &= v < 0.55
            c[..., 3] = np.where(keep, 255.0, 0.0)
            return c
        b.append(CD.with_density(Box((x, 8.6, 15.5), (x + 2.8, 13.4, 15.6), M.decal(cloth(cols[k], 5682 + k, dirt=0.4), tri), skip=('east', 'west', 'up', 'down')), 4))
    return b


def direction_sign():
    post = timber(5691)
    b = [Box((7, 0, 7), (9, 31, 9), post), Box((5.5, 0, 5.5), (10.5, 1.5, 10.5), post)]
    boards = [('RIDES', TEAL, 24, 1), ('CIRCUS', BORDO, 18.5, -1), ('FOOD', YELLOW, 13, 1), ('EXIT', DARK, 7.5, -1)]
    for k, (text, col, y, side) in enumerate(boards):
        x0, x1 = (4, 18) if side > 0 else (-2, 12)
        img = label(text + (' >' if side > 0 else ''), (84, 26), col, fg=(240, 232, 206) if col != YELLOW else (60, 40, 30), seed=5692 + k, px=17)
        if side < 0:
            img = label('< ' + text, (84, 26), col, fg=(240, 232, 206), seed=5692 + k, px=17)
        b.append(Box((x0, y, 6.2), (x1, y + 4.4, 7), paint(col, 5696 + k, chip=0.3)))
        b.append(plate((x0, y, 6.1), (x1, y + 4.4, 6.2), img, paint(col, 5696 + k), density=6))
    return b


def scattered_tickets():
    def fn(f, u, v):
        H, W = u.shape
        c = np.zeros((H, W, 4))
        r = np.random.RandomState(5701)
        for _ in range(9):
            x, y = r.randint(1, W - 6), r.randint(1, H - 4)
            w, h = (5, 3) if r.rand() < 0.5 else (3, 5)
            col = [(206, 176, 104), (176, 80, 76), (200, 192, 170), (96, 140, 132)][r.randint(4)]
            c[y:y + h, x:x + w, :3] = np.array(col) * r.uniform(0.8, 1.0)
            c[y:y + h, x:x + w, 3] = 255
            c[y + h // 2, x:x + w, :3] *= 0.7
        return c
    return [D.flat((0, 0, 0), (16, 0.1, 16), D.plane_mat(fn))]


def food_counter():
    body = paint(CREAM, 5711, chip=0.24)
    top = M.steel((172, 174, 172), seed=5712)
    b = [Box((0, 0, 3), (16, 13, 14), body), Box((0, 13, 2.4), (16, 14.2, 14.6), top)]
    b.append(Box((0, 9, 2.9), (16, 11, 3), banded(RED, CREAM, 2.6, 0, 5713), skip=('south', 'east', 'west', 'up', 'down')))
    b.append(Box((1.5, 14.2, 8), (7, 19, 13), paint(RED, 5714, chip=0.2)))
    b.append(Box((2.2, 15, 7.9), (6.3, 18.2, 8), glass(5715), skip=('south', 'east', 'west', 'up', 'down')))
    for x in (9.5, 11.6, 13.6):
        b.append(Box((x, 14.2, 9.5), (x + 1.4, 18.6, 10.9), M.solid([(176, 60, 52), (204, 172, 98), (220, 214, 200)][int(x) % 3], 0.08, seed=5716 + int(x))))
    b.append(Box((9, 14.2, 4), (14, 14.6, 7.5), M.solid((214, 206, 188), 0.06, seed=5719)))
    return b


def arcade_cabinet(color, seed):
    def make():
        side = paint(TONES[color], seed, chip=0.24, rust=0.12)
        dark = paint(DARK, seed + 2, chip=0.1)
        b = [Box((1, 0, 4), (15, 14, 15), side), Box((1, 14, 7), (15, 26, 15), side), Box((1, 26, 4.5), (15, 31, 15), side)]
        b.append(Box((2, 13, 2.5), (14, 15, 7), dark))
        b.append(Box((4, 15, 4), (5.2, 17.4, 5.2), metal(seed + 4)))
        b.append(Box((3.7, 17.4, 3.7), (5.5, 18.8, 5.5), M.solid((176, 44, 40), 0.08, seed=seed + 5)))
        for x, col in ((8.6, (206, 176, 60)), (10.8, (60, 140, 72)), (12.6, (176, 44, 40))):
            b.append(Box((x, 15, 4.2), (x + 1.2, 15.6, 5.4), M.solid(col, 0.08, seed=seed + 6)))

        def screen(f, c):
            u, v = uvn(f)
            c[..., :3] = C((20, 26, 24)) * (0.8 + 0.4 * fbm3(f.pos, 1.2, seed + 7))[..., None]
            crack = (np.abs((v - 0.3) - 0.8 * (u - 0.6)) < 0.02) | (np.abs((v - 0.3) + 1.6 * (u - 0.6)) < 0.03)
            c[..., :3] = np.where(crack[..., None] & (seed % 2 == 0), np.array((96, 104, 100.0)), c[..., :3])
            return c
        b.append(CD.with_density(Box((2.4, 15.6, 6.9), (13.6, 25.4, 7), M.decal(dark, screen), skip=('south', 'east', 'west', 'up', 'down')), 4))
        b.append(plate((1.6, 26.6, 4.4), (14.4, 30.4, 4.5), label(['STAR RAID', 'TURBO DASH', 'GHOST HUNT', 'BLOCK DROP'][seed % 4], (76, 22), DARK, fg=TONES[color], seed=seed + 8, px=15), dark, density=6))
        b.append(Box((5, 4, 3.9), (11, 9, 4), paint(DARK, seed + 9), skip=('south', 'east', 'west', 'up', 'down')))
        return b
    return make


def claw_machine():
    body = paint(PURPLE, 5801, chip=0.24, rust=0.12)
    steel = metal(5802)
    b = [Box((0.5, 0, 2), (15.5, 12, 15.5), body), Box((0.5, 27, 2), (15.5, 31.5, 15.5), body)]
    for x, z in ((0.5, 2), (14.3, 2), (0.5, 14.3), (14.3, 14.3)):
        b.append(Box((x, 12, z), (x + 1.2, 27, z + 1.2), steel))
    b.append(Box((1.7, 12, 15), (14.3, 27, 15.4), glass(5803)))
    b.append(Box((0.6, 12, 3.2), (1, 27, 14.3), glass(5804)))
    b.append(Box((15, 12, 3.2), (15.4, 27, 14.3), glass(5805)))
    b.append(Box((1.7, 12, 3.2), (14.3, 14.4, 14.3), cloth((120, 110, 116), 5806, dirt=0.4)))
    b += plush((136, 96, 62), 5807, x=3, y=14.2, z=6, s=0.55)
    b += plush((170, 150, 156), 5812, ears='long', x=9.4, y=14.2, z=8.6, s=0.5)
    b.append(Box((7.6, 20, 8), (8.4, 27, 8.8), steel))
    b.append(Box((6.4, 18.6, 7.6), (9.6, 20, 9.2), steel))
    b.append(Box((2, 9.4, 0.5), (6, 11.4, 2), paint(DARK, 5817)))
    b.append(Box((3.6, 11.4, 0.9), (4.4, 13.4, 1.7), steel))
    b.append(Box((9.5, 2, 1.9), (14, 6.5, 2), paint(DARK, 5818), skip=('south', 'east', 'west', 'up', 'down')))
    b.append(plate((1.5, 27.8, 1.9), (14.5, 30.8, 2), label('PRIZE GRAB', (78, 20), PURPLE, fg=(236, 214, 140), seed=5819, px=15), body, density=6))
    return b


def swing_seat():
    chain = M.rust_over(M.steel((120, 122, 124), seed=5821), 0.4, seed=5822)
    seat = paint(TEAL, 5823, chip=0.3, rust=0.15)
    b = [Box((3.2, 6, 5), (3.8, 16, 5.6), chain), Box((12.2, 6, 5), (12.8, 16, 5.6), chain), Box((3.2, 8, 11), (3.8, 16, 11.6), chain), Box((12.2, 8, 11), (12.8, 16, 11.6), chain)]
    b.append(Box((3, 2, 4), (13, 3.2, 12), seat))
    b.append(Box((3, 3.2, 11), (13, 9, 12), seat))
    b.append(Box((3, 5.4, 3.6), (13, 6.2, 4.4), chain))
    return b


def track(slope):
    def make():
        rail = M.rust_over(M.steel((132, 126, 120), seed=5831), 0.55, seed=5832)
        tie = paint(BORDO, 5833, chip=0.4, rust=0.4)
        spine = M.rust_over(M.steel((96, 96, 98), seed=5835, dark=True), 0.45, seed=5836)
        if not slope:
            b = [Box((2, 13, 0), (3.8, 15, 16), rail), Box((12.2, 13, 0), (14, 15, 16), rail), Box((6.5, 8.5, 0), (9.5, 11.5, 16), spine)]
            for z in (2.5, 10.5):
                b.append(Box((2, 11.5, z), (14, 13, z + 3), tie))
            return b
        b = []
        for k in range(8):
            z0 = 14 - k * 2
            y0 = 13 + k * 2
            b.append(Box((2, y0 - 1, z0), (3.8, y0 + 2, z0 + 2), rail))
            b.append(Box((12.2, y0 - 1, z0), (14, y0 + 2, z0 + 2), rail))
            b.append(Box((6.5, y0 - 5, z0), (9.5, y0 - 2, z0 + 2), spine))
            if k in (1, 5):
                b.append(Box((2, y0 - 2.5, z0), (14, y0 - 1, z0 + 2), tie))
        return b
    return make


def canvas(a, b, seed, torn=False):
    yy, xx = np.mgrid[0:32, 0:32]
    band = (xx // 8) % 2 == 0
    c = np.where(band[..., None], np.array(a, dtype=float), np.array(b, dtype=float))
    r = np.random.RandomState(seed)
    field = r.rand(32, 32)
    for _ in range(4):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
    field = (field - field.min()) / (field.max() - field.min())
    c *= (0.84 + 0.26 * field)[..., None]
    c += ((xx + yy) % 2)[..., None] * 5 - 2.5
    stain = field > 0.66
    c[stain] = c[stain] * 0.72 + np.array((80, 70, 54)) * 0.28
    c[:, ::8] *= 0.9
    fold = (np.sin(yy / 32 * np.pi * 2) * 0.04)
    c *= (1 + fold)[..., None]
    alpha = np.full((32, 32), 255.0)
    if torn:
        hole = r.rand(32, 32)
        for _ in range(5):
            hole = (hole + np.roll(hole, 1, 0) + np.roll(hole, -1, 0) + np.roll(hole, 1, 1) + np.roll(hole, -1, 1)) / 5
        hole = (hole - hole.min()) / (hole.max() - hole.min())
        alpha[hole > 0.6] = 0
        edge = (hole > 0.55) & (hole <= 0.6)
        c[edge] *= 0.6
    out = np.concatenate([np.clip(c, 0, 255), alpha[..., None]], axis=-1).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def planks(color, seed):
    yy, xx = np.mgrid[0:32, 0:32]
    r = np.random.RandomState(seed)
    c = np.ones((32, 32, 3)) * np.array(color, dtype=float)
    wood = np.array((120, 92, 62.0))
    field = r.rand(32, 32)
    for _ in range(3):
        field = (field + np.roll(field, 1, 1) + np.roll(field, -1, 1) + np.roll(field, 2, 1) + np.roll(field, -2, 1)) / 5
    field = (field - field.min()) / (field.max() - field.min())
    c *= (0.86 + 0.22 * field)[..., None]
    peel = r.rand(32, 32)
    for _ in range(3):
        peel = (peel + np.roll(peel, 1, 0) + np.roll(peel, -1, 0) + np.roll(peel, 1, 1) + np.roll(peel, -1, 1)) / 5
    peel = (peel - peel.min()) / (peel.max() - peel.min())
    bare = peel > 0.62
    c[bare] = wood * (0.8 + 0.3 * field[bare])[..., None]
    for row in range(4):
        y = row * 8
        c[y, :] *= 0.62
        c[y + 7, :] *= 0.86
        x = r.randint(4, 28)
        c[y:y + 8, x] *= 0.66
        for nx in (x - 2, x + 2):
            c[y + 2, nx % 32] *= 0.5
            c[y + 5, nx % 32] *= 0.5
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), 'RGB')


def truss_tex(seed):
    yy, xx = np.mgrid[0:32, 0:32]
    r = np.random.RandomState(seed)
    c = np.ones((32, 32, 3)) * np.array((150, 142, 132.0))
    field = r.rand(32, 32)
    for _ in range(3):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
    field = (field - field.min()) / (field.max() - field.min())
    c *= (0.8 + 0.3 * field)[..., None]
    rust = field > 0.56
    c[rust] = c[rust] * 0.45 + np.array((128, 72, 44)) * 0.55
    frame = (xx < 4) | (xx > 27) | (yy < 4) | (yy > 27)
    diag = (np.abs(xx - yy) < 3) | (np.abs(xx + yy - 31) < 3)
    keep = frame | diag
    c[(xx == 3) | (xx == 28) | (yy == 3) | (yy == 28)] *= 0.7
    c[(np.abs(xx - yy) == 2) | (np.abs(xx + yy - 31) == 2)] *= 0.78
    for px, py in ((1, 1), (29, 1), (1, 29), (29, 29), (15, 15)):
        c[py:py + 2, px:px + 2] *= 1.25
    alpha = np.where(keep, 255, 0)
    out = np.concatenate([np.clip(c, 0, 255), alpha[..., None]], axis=-1).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def beam_tex(color, seed):
    yy, xx = np.mgrid[0:32, 0:32]
    r = np.random.RandomState(seed)
    c = np.ones((32, 32, 3)) * np.array(color, dtype=float)
    field = r.rand(32, 32)
    for _ in range(3):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
    field = (field - field.min()) / (field.max() - field.min())
    c *= (0.84 + 0.24 * field)[..., None]
    rust = field > 0.6
    c[rust] = c[rust] * 0.4 + np.array((126, 70, 42)) * 0.6
    c[:, :3] *= 0.8
    c[:, 29:] *= 0.74
    c[:3, :] *= 1.06
    for y in (6, 25):
        for x in (6, 25):
            c[y:y + 2, x:x + 2] *= 0.6
    c[15:17, :] *= 0.86
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), 'RGB')


def curtain_tex(seed):
    yy, xx = np.mgrid[0:32, 0:32]
    r = np.random.RandomState(seed)
    fold = 0.5 + 0.5 * np.sin(xx / 32 * np.pi * 8)
    c = np.ones((32, 32, 3)) * np.array((122, 38, 46.0)) * (0.62 + 0.5 * fold)[..., None]
    field = r.rand(32, 32)
    for _ in range(3):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0)) / 3
    c *= (0.9 + 0.2 * field)[..., None]
    dust = r.rand(32, 32) > 0.94
    c[dust] = c[dust] * 0.7 + 40
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), 'RGB')


CUBES = {
    'striped_canvas_red': lambda: canvas(BORDO, CREAM, 5901), 'striped_canvas_teal': lambda: canvas(TEAL, CREAM, 5902),
    'striped_canvas_purple': lambda: canvas(PURPLE, YELLOW, 5903), 'torn_canvas_red': lambda: canvas(BORDO, CREAM, 5904, torn=True),
    'torn_canvas_teal': lambda: canvas(TEAL, CREAM, 5905, torn=True),
    'painted_planks_red': lambda: planks(RED, 5911), 'painted_planks_teal': lambda: planks(TEAL, 5912), 'painted_planks_yellow': lambda: planks(YELLOW, 5913),
    'painted_planks_cream': lambda: planks(CREAM, 5914), 'painted_planks_purple': lambda: planks(PURPLE, 5915),
    'steel_truss': lambda: truss_tex(5921), 'ride_beam_white': lambda: beam_tex((204, 198, 186), 5931), 'ride_beam_red': lambda: beam_tex((156, 60, 56), 5932),
    'ride_beam_teal': lambda: beam_tex((72, 118, 114), 5933), 'velvet_curtain': lambda: curtain_tex(5941),
}
CUTOUT_CUBES = {'torn_canvas_red', 'torn_canvas_teal', 'steel_truss'}

SINGLE = {
    'cotton_candy_machine': (cotton_candy_machine, 'solid', [(1, 0, 3, 15, 23, 13)]),
    'turnstile': (turnstile, 'solid', [(10, 0, 4, 16, 16, 12), (0, 0, 6.8, 2, 13, 9.2), (2, 9, 7, 10.5, 11, 9)]),
    'plush_bear': (plush_bear, 'loose', [(4, 0, 5, 12, 11, 11)]),
    'plush_rabbit': (plush_rabbit, 'loose', [(4, 0, 5, 12, 14, 11)]),
    'toy_box': (toy_box, 'solid', [(2, 0, 3, 14, 9, 13)]),
    'ring_toss': (ring_toss, 'solid', [(0, 0, 0, 16, 9.2, 16)]),
    'can_pyramid': (can_pyramid, 'solid', [(0, 0, 4, 16, 8.2, 12), (3, 8.2, 6.5, 13, 16, 9.5)]),
    'gift_boxes': (gift_boxes, 'loose', [(1, 0, 2, 15, 6.5, 14)]),
    'bumper_car_red': (bumper_car('red', 5401), 'solid', [(0, 0, 0, 16, 9, 16)]),
    'bumper_car_teal': (bumper_car('teal', 5421), 'solid', [(0, 0, 0, 16, 9, 16)]),
    'bumper_car_yellow': (bumper_car('yellow', 5441), 'solid', [(0, 0, 0, 16, 9, 16)]),
    'bumper_car_purple': (bumper_car('purple', 5461), 'solid', [(0, 0, 0, 16, 9, 16)]),
    'teacup_red': (teacup('red', 5471), 'solid', [(0, 0, 0, 16, 3, 16), (0, 3, 14.4, 16, 11, 16), (14.4, 3, 0, 16, 11, 16), (0, 3, 0, 16, 11, 1.6)]),
    'teacup_teal': (teacup('teal', 5481), 'solid', [(0, 0, 0, 16, 3, 16), (0, 3, 14.4, 16, 11, 16), (14.4, 3, 0, 16, 11, 16), (0, 3, 0, 16, 11, 1.6)]),
    'teacup_yellow': (teacup('yellow', 5491), 'solid', [(0, 0, 0, 16, 3, 16), (0, 3, 14.4, 16, 11, 16), (14.4, 3, 0, 16, 11, 16), (0, 3, 0, 16, 11, 1.6)]),
    'kiddie_train_engine': (kiddie_train(True, 'red', 5521), 'solid', [(2.5, 0, 0, 13.5, 15, 16)]),
    'kiddie_train_wagon': (kiddie_train(False, 'teal', 5541), 'solid', [(2.5, 0, 0, 13.5, 9.4, 16)]),
    'ride_console': (ride_console, 'solid', [(2, 0, 3.5, 14, 13, 13.5)]),
    'queue_barrier': (queue_barrier, 'solid', [(0, 0, 6.5, 16, 15, 9.5)]),
    'mask_wall': (mask_wall, 'wall', [(0.5, 2, 14, 15.5, 14.5, 16)]),
    'show_trunk': (show_trunk, 'solid', [(1, 0, 3, 15, 12, 13)]),
    'stage_light': (stage_light(True), 'solid', [(2.5, 0, 3.4, 13.5, 16, 12.6)]),
    'bulb_string': (bulb_string(True), 'wall', [(0, 9, 14.4, 16, 13.4, 16)]),
    'bulb_string_dead': (bulb_string(False), 'wall', [(0, 9, 14.4, 16, 13.4, 16)]),
    'bunting': (bunting, 'wall', [(0, 8.5, 15, 16, 14, 16)]),
    'food_counter': (food_counter, 'solid', [(0, 0, 2.4, 16, 14.2, 14.6)]),
    'swing_seat': (swing_seat, 'solid', [(3, 2, 4, 13, 9, 12)]),
    'coaster_track': (track(False), 'solid', [(2, 8.5, 0, 14, 15, 16)]),
    'coaster_track_slope': (track(True), 'solid', [(2, 6, 8, 14, 16, 16), (2, 14, 0, 14, 24, 8)]),
}
LIGHTS = {'bulb_string': 9}
COLUMN2 = [(0, 0, 0), (0, 1, 0)]
MULTI = {
    'popcorn_cart': (popcorn_cart, (1, 2, 1), (0, 0, 0), [(0.4, 0, 2, 15.6, 14.6, 16), (1.2, 14.6, 2, 14.8, 29, 14)]),
    'ice_cream_cart': (ice_cream_cart, (1, 2, 1), (0, 0, 0), [(0.6, 0, 1.6, 15.4, 15, 15.8), (7.5, 15, 7.5, 8.5, 27, 8.5), (0, 27, 0, 16, 31, 16)]),
    'balloon_cluster': (balloon_cluster, (1, 3, 1), (0, 0, 0), [(6, 0, 6, 10, 2, 10)]),
    'park_map_board': (park_map_board, (3, 3, 1), (1, 0, 0), [(-15, 0, 7, 31, 34, 9.5)]),
    'prize_shelf': (prize_shelf, (1, 2, 1), (0, 0, 0), [(0.5, 0, 5, 15.5, 31.5, 15)]),
    'ferris_gondola_red': (gondola('red', 5331), (1, 2, 1), (0, 0, 0), [(0.5, 2, 1.5, 15.5, 24, 14.5)]),
    'ferris_gondola_yellow': (gondola('yellow', 5341), (1, 2, 1), (0, 0, 0), [(0.5, 2, 1.5, 15.5, 24, 14.5)]),
    'ferris_gondola_teal': (gondola('teal', 5351), (1, 2, 1), (0, 0, 0), [(0.5, 2, 1.5, 15.5, 24, 14.5)]),
    'ferris_gondola_purple': (gondola('purple', 5361), (1, 2, 1), (0, 0, 0), [(0.5, 2, 1.5, 15.5, 24, 14.5)]),
    'ferris_gondola_wrecked': (gondola('cream', 5371, wrecked=True), (1, 2, 1), (0, 0, 0), [(0.5, 2, 1.5, 15.5, 24, 14.5)]),
    'coaster_car_red': (coaster_car('red', 5381), (1, 1, 2), (0, 0, 0), [(0, 0, 0.3, 16, 12.5, 31.2)]),
    'coaster_car_teal': (coaster_car('teal', 5391), (1, 1, 2), (0, 0, 0), [(0, 0, 0.3, 16, 12.5, 31.2)]),
    'carousel_horse_white': (carousel_horse((214, 208, 196), RED, 5601), (1, 2, 2), (0, 0, 1), [(7.3, 0, 7.8, 8.7, 32, 9.2), (4.6, 9, -8, 11.4, 24, 15)]),
    'carousel_horse_black': (carousel_horse((54, 50, 52), YELLOW, 5621), (1, 2, 2), (0, 0, 1), [(7.3, 0, 7.8, 8.7, 32, 9.2), (4.6, 9, -8, 11.4, 24, 15)]),
    'carousel_horse_brown': (carousel_horse((138, 98, 66), TEAL, 5641), (1, 2, 2), (0, 0, 1), [(7.3, 0, 7.8, 8.7, 32, 9.2), (4.6, 9, -8, 11.4, 24, 15)]),
    'scare_figure_ghoul': (figure('ghoul', 5551), (1, 2, 1), (0, 0, 0), [(3, 0, 5, 13, 29, 15)]),
    'scare_figure_clown': (figure('clown', 5571), (1, 2, 1), (0, 0, 0), [(3, 0, 3, 13, 31, 15)]),
    'mannequin': (mannequin, (1, 2, 1), (0, 0, 0), [(3.6, 0, 4.5, 12.4, 32, 11.5)]),
    'costume_rack': (costume_rack, (1, 2, 1), (0, 0, 0), [(0.5, 0, 5, 15.5, 28.2, 11)]),
    'mirror_panel': (mirror(False), (1, 2, 1), (0, 0, 0), [(0, 0, 13.4, 16, 32, 16)]),
    'mirror_panel_broken': (mirror(True), (1, 2, 1), (0, 0, 0), [(0, 0, 13.4, 16, 32, 16)]),
    'mascot_statue': (mascot_statue, (3, 4, 3), (1, 0, 1), [(-6, 0, -6, 22, 4, 22), (-3, 4, 0, 19, 52, 15), (-5, 34, 6, 21, 56, 17)]),
    'direction_sign': (direction_sign, (3, 2, 1), (1, 0, 0), [(7, 0, 7, 9, 31, 9), (-2, 7.5, 6.1, 18, 28.4, 7)]),
    'arcade_cabinet_red': (arcade_cabinet('red', 5701), (1, 2, 1), (0, 0, 0), [(1, 0, 2.5, 15, 31, 15)]),
    'arcade_cabinet_teal': (arcade_cabinet('teal', 5722), (1, 2, 1), (0, 0, 0), [(1, 0, 2.5, 15, 31, 15)]),
    'arcade_cabinet_yellow': (arcade_cabinet('yellow', 5743), (1, 2, 1), (0, 0, 0), [(1, 0, 2.5, 15, 31, 15)]),
    'claw_machine': (claw_machine, (1, 2, 1), (0, 0, 0), [(0.5, 0, 0.5, 15.5, 31.5, 15.5)]),
}
SIGN_TEXT = {
    'sign_tickets': ('TICKETS', BORDO, 'ADMIT ONE - ALL RIDES'), 'sign_snacks': ('SNACKS', (176, 120, 50), 'POPCORN - SODA - HOT DOGS'),
    'sign_prizes': ('PRIZES', PURPLE, 'EVERYBODY WINS'), 'sign_arcade': ('ARCADE', (40, 60, 96), 'GAMES - PINBALL'),
    'sign_ferris': ('SKY WHEEL', TEAL, None), 'sign_coaster': ('WILD COMET', RED, 'ROLLER COASTER'),
    'sign_carousel': ('CAROUSEL', (176, 120, 50), None), 'sign_bumper': ('BUMPER CARS', (40, 60, 96), None),
    'sign_haunted': ('HOUSE OF FEAR', (34, 30, 38), 'ENTER IF YOU DARE'), 'sign_mirrors': ('MIRROR MAZE', PURPLE, None),
    'sign_staff': ('STAFF ONLY', DARK, 'NO ADMITTANCE'), 'sign_circus': ('GRAND CIRCUS', BORDO, 'THE GREATEST SHOW'),
    'sign_gifts': ('GIFT SHOP', TEAL, 'SOUVENIRS - TOYS'), 'sign_ice_cream': ('ICE CREAM', (176, 110, 130), None),
}
NAMES = {
    'striped_canvas_red': ('Striped Canvas (Red)', 'Çizgili Branda (Bordo)'), 'striped_canvas_teal': ('Striped Canvas (Teal)', 'Çizgili Branda (Turkuaz)'),
    'striped_canvas_purple': ('Striped Canvas (Purple)', 'Çizgili Branda (Mor)'), 'torn_canvas_red': ('Torn Canvas (Red)', 'Yırtık Branda (Bordo)'),
    'torn_canvas_teal': ('Torn Canvas (Teal)', 'Yırtık Branda (Turkuaz)'), 'painted_planks_red': ('Faded Red Planks', 'Solmuş Kırmızı Tahta'),
    'painted_planks_teal': ('Faded Teal Planks', 'Solmuş Turkuaz Tahta'), 'painted_planks_yellow': ('Faded Yellow Planks', 'Solmuş Sarı Tahta'),
    'painted_planks_cream': ('Faded Cream Planks', 'Solmuş Krem Tahta'), 'painted_planks_purple': ('Faded Purple Planks', 'Solmuş Mor Tahta'),
    'steel_truss': ('Rusty Steel Truss', 'Paslı Çelik Kafes'), 'ride_beam_white': ('Ride Beam (White)', 'Eğlence Aracı Kirişi (Beyaz)'),
    'ride_beam_red': ('Ride Beam (Red)', 'Eğlence Aracı Kirişi (Kırmızı)'), 'ride_beam_teal': ('Ride Beam (Teal)', 'Eğlence Aracı Kirişi (Turkuaz)'),
    'velvet_curtain': ('Velvet Curtain', 'Kadife Perde'), 'popcorn_cart': ('Popcorn Cart', 'Patlamış Mısır Arabası'),
    'cotton_candy_machine': ('Cotton Candy Machine', 'Pamuk Şeker Makinesi'), 'ice_cream_cart': ('Ice Cream Cart', 'Dondurma Arabası'),
    'turnstile': ('Turnstile', 'Turnike'), 'balloon_cluster': ('Balloon Cluster', 'Balon Demeti'), 'park_map_board': ('Park Map Board', 'Park Haritası Panosu'),
    'prize_shelf': ('Prize Shelf', 'Ödül Rafı'), 'plush_bear': ('Plush Bear', 'Pelüş Ayı'), 'plush_rabbit': ('Plush Rabbit', 'Pelüş Tavşan'),
    'toy_box': ('Toy Box', 'Oyuncak Kutusu'), 'ring_toss': ('Ring Toss Table', 'Halka Atma Masası'), 'can_pyramid': ('Can Knockdown Game', 'Teneke Devirme Oyunu'),
    'gift_boxes': ('Gift Boxes', 'Hediye Kutuları'), 'ferris_gondola_red': ('Ferris Wheel Gondola (Red)', 'Dönme Dolap Kabini (Kırmızı)'),
    'ferris_gondola_yellow': ('Ferris Wheel Gondola (Yellow)', 'Dönme Dolap Kabini (Sarı)'), 'ferris_gondola_teal': ('Ferris Wheel Gondola (Teal)', 'Dönme Dolap Kabini (Turkuaz)'),
    'ferris_gondola_purple': ('Ferris Wheel Gondola (Purple)', 'Dönme Dolap Kabini (Mor)'), 'ferris_gondola_wrecked': ('Wrecked Ferris Wheel Gondola', 'Hasarlı Dönme Dolap Kabini'),
    'coaster_car_red': ('Roller Coaster Car (Red)', 'Hız Treni Vagonu (Kırmızı)'), 'coaster_car_teal': ('Roller Coaster Car (Teal)', 'Hız Treni Vagonu (Turkuaz)'),
    'carousel_horse_white': ('Carousel Horse (White)', 'Atlıkarınca Atı (Beyaz)'), 'carousel_horse_black': ('Carousel Horse (Black)', 'Atlıkarınca Atı (Siyah)'),
    'carousel_horse_brown': ('Carousel Horse (Brown)', 'Atlıkarınca Atı (Kahverengi)'), 'bumper_car_red': ('Bumper Car (Red)', 'Çarpışan Araba (Kırmızı)'),
    'bumper_car_teal': ('Bumper Car (Teal)', 'Çarpışan Araba (Turkuaz)'), 'bumper_car_yellow': ('Bumper Car (Yellow)', 'Çarpışan Araba (Sarı)'),
    'bumper_car_purple': ('Bumper Car (Purple)', 'Çarpışan Araba (Mor)'), 'teacup_red': ('Teacup Seat (Red)', 'Dönen Fincan (Kırmızı)'),
    'teacup_teal': ('Teacup Seat (Teal)', 'Dönen Fincan (Turkuaz)'), 'teacup_yellow': ('Teacup Seat (Yellow)', 'Dönen Fincan (Sarı)'),
    'kiddie_train_engine': ('Kiddie Train Engine', 'Çocuk Treni Lokomotifi'), 'kiddie_train_wagon': ('Kiddie Train Wagon', 'Çocuk Treni Vagonu'),
    'ride_console': ('Ride Control Console', 'Eğlence Aracı Kumanda Paneli'), 'queue_barrier': ('Queue Barrier', 'Kuyruk Bariyeri'),
    'scare_figure_ghoul': ('Scare Figure (Ghoul)', 'Korku Figürü (Hortlak)'), 'scare_figure_clown': ('Scare Figure (Clown)', 'Korku Figürü (Palyaço)'),
    'mannequin': ('Show Mannequin', 'Gösteri Mankeni'), 'mask_wall': ('Theatre Masks', 'Tiyatro Maskeleri'), 'costume_rack': ('Costume Rack', 'Kostüm Askısı'),
    'show_trunk': ('Show Trunk', 'Gösteri Sandığı'), 'mirror_panel': ('Mirror Panel', 'Ayna Paneli'), 'mirror_panel_broken': ('Broken Mirror Panel', 'Kırık Ayna Paneli'),
    'mascot_statue': ('Fair Mascot Statue', 'Panayır Maskot Heykeli'), 'stage_light': ('Stage Light', 'Sahne Işığı'), 'bulb_string': ('Bulb String', 'Ampul Dizisi'),
    'bulb_string_dead': ('Dead Bulb String', 'Sönük Ampul Dizisi'), 'bunting': ('Bunting', 'Bayrak Dizisi'), 'direction_sign': ('Direction Signpost', 'Yön Tabelası'),
    'scattered_tickets': ('Scattered Tickets', 'Dağılmış Biletler'), 'food_counter': ('Snack Counter', 'Büfe Tezgâhı'),
    'arcade_cabinet_red': ('Arcade Cabinet (Red)', 'Oyun Makinesi (Kırmızı)'), 'arcade_cabinet_teal': ('Arcade Cabinet (Teal)', 'Oyun Makinesi (Turkuaz)'),
    'arcade_cabinet_yellow': ('Arcade Cabinet (Yellow)', 'Oyun Makinesi (Sarı)'), 'claw_machine': ('Claw Machine', 'Oyuncak Kapma Makinesi'),
    'swing_seat': ('Swing Ride Seat', 'Zincirli Salıncak Koltuğu'), 'coaster_track': ('Roller Coaster Track', 'Hız Treni Rayı'),
    'coaster_track_slope': ('Roller Coaster Track Slope', 'Hız Treni Rayı (Eğim)'), 'sign_tickets': ('Tickets Sign', 'Bilet Tabelası'),
    'sign_snacks': ('Snacks Sign', 'Büfe Tabelası'), 'sign_prizes': ('Prizes Sign', 'Ödül Tabelası'), 'sign_arcade': ('Arcade Sign', 'Oyun Salonu Tabelası'),
    'sign_ferris': ('Sky Wheel Sign', 'Dönme Dolap Tabelası'), 'sign_coaster': ('Roller Coaster Sign', 'Hız Treni Tabelası'),
    'sign_carousel': ('Carousel Sign', 'Atlıkarınca Tabelası'), 'sign_bumper': ('Bumper Cars Sign', 'Çarpışan Arabalar Tabelası'),
    'sign_haunted': ('House of Fear Sign', 'Korku Evi Tabelası'), 'sign_mirrors': ('Mirror Maze Sign', 'Aynalı Labirent Tabelası'),
    'sign_staff': ('Staff Only Sign', 'Personel Tabelası'), 'sign_circus': ('Grand Circus Sign', 'Büyük Sirk Tabelası'),
    'sign_gifts': ('Gift Shop Sign', 'Hediyelik Eşya Tabelası'), 'sign_ice_cream': ('Ice Cream Sign', 'Dondurma Tabelası'),
    'poster_funfair': ('Funfair Billboard', 'Panayır Panosu'), 'poster_circus': ('Circus Poster', 'Sirk Afişi'),
}


def poster(kind, seed):
    W, H = 320, 192
    if kind == 'funfair':
        img = Image.new('RGBA', (W, H), BORDO + (255,))
        d = ImageDraw.Draw(img)
        for k in range(0, W, 40):
            d.polygon([(k, 0), (k + 20, 0), (k + 20, 30), (k + 10, 40), (k, 30)], fill=CREAM + (255,))
            d.polygon([(k + 20, 0), (k + 40, 0), (k + 40, 30), (k + 30, 40), (k + 20, 30)], fill=YELLOW + (255,))
        d.rectangle([6, 48, W - 7, H - 7], outline=YELLOW + (255,), width=4)
        for text, y, px, color in (('FUNFAIR', 58, 76, (238, 224, 180)), ('RIDES - GAMES - GRAND CIRCUS', 146, 20, YELLOW)):
            fnt, bb = CD.fitted(d, text, px, W - 36, px < 30)
            d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y - bb[1]), text, font=fnt, fill=color + (255,))
        for x in range(16, W - 10, 18):
            d.ellipse([x, 126, x + 6, 132], fill=(236, 214, 150, 255))
    else:
        img = Image.new('RGBA', (W, H), (206, 190, 150, 255))
        d = ImageDraw.Draw(img)
        d.polygon([(40, 150), (100, 40), (160, 150)], fill=BORDO + (255,))
        for k in range(5):
            d.polygon([(100, 40), (52 + k * 24, 150), (64 + k * 24, 150)], fill=CREAM + (255,))
        d.rectangle([97, 22, 100, 42], fill=DARK + (255,))
        d.polygon([(100, 22), (122, 28), (100, 34)], fill=RED + (255,))
        d.rectangle([0, 150, W, H], fill=TEAL + (255,))
        for text, x, y, px, color in (('GRAND', 176, 30, 40, BORDO), ('CIRCUS', 176, 74, 40, BORDO), ('TONIGHT', 176, 118, 22, DARK), ('ONE NIGHT ONLY - UNDER THE BIG TOP', 12, 160, 16, (236, 226, 200))):
            fnt, bb = CD.fitted(d, text, px, (W - x - 10) if x > 100 else W - 24, px < 30)
            d.text((x - bb[0], y - bb[1]), text, font=fnt, fill=color + (255,))
    img = CD.weather(img, seed, rust=0.1, tear=0.14, fade=0.34)
    back = M.wood((120, 96, 70), (90, 70, 50), axis=0, seed=seed + 3)
    return [CD.with_density(Box((0.5, 0.5, 31), (79.5, 47.5, 31.6), CD.sampler(img, base=back), skip=('south',)), 3)]


def sign(text, bg, sub, seed):
    return CD.wall_sign(text, bg, sub=sub, seed=seed, icon=None)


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
    for name, (fn, kind, shape) in SINGLE.items():
        if only and name not in only:
            continue
        D.MODELS[name] = (fn, 'cutout', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': D.horizontal_variants(model)})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})


def multi_assets(only=None):
    for name, (fn, dims, offset, shape) in MULTI.items():
        if only and name not in only:
            continue
        D.multipart(name, shift(fn(), offset[0] * 16, offset[1] * 16, offset[2] * 16), FAIR[name], dims, offset)
    for k, name in enumerate(FAIR_SIGNS):
        if only and name not in only:
            continue
        text, bg, sub = SIGN_TEXT[name]
        D.multipart(name, sign(text, bg, sub, 6100 + k * 7), FAIR[name], (3, 1, 2), (1, 0, 1))
    for k, name in enumerate(FAIR_POSTERS):
        if only and name not in only:
            continue
        D.multipart(name, poster(name[len('poster_'):], 6300 + k * 5), FAIR[name], (5, 3, 2), (2, 0, 1))


def light_assets():
    D.MODELS['stage_light_off'] = (stage_light(False), 'cutout', 2)
    D.build_model('stage_light_off')
    v = {}
    for lit in ('true', 'false'):
        v.update(D.horizontal_variants('deadmeridian:block/stage_light' + ('' if lit == 'true' else '_off'), ',lit=' + lit))
    write(os.path.join(ASSETS, 'blockstates/stage_light.json'), {'variants': v})


def tickets_assets():
    boxes = scattered_tickets()
    D.MODELS['scattered_tickets'] = (lambda: boxes, 'cutout', 2)
    D.build_model('scattered_tickets')
    write(os.path.join(ASSETS, 'blockstates/scattered_tickets.json'), {'variants': D.horizontal_variants('deadmeridian:block/scattered_tickets')})
    write(os.path.join(ASSETS, 'models/item/scattered_tickets.json'), {'parent': 'deadmeridian:block/scattered_tickets'})


def everything():
    return list(CUBES) + list(SINGLE) + list(MULTI) + list(FAIR_SIGNS) + list(FAIR_POSTERS) + ['scattered_tickets']


def data():
    names = everything()
    for name in names:
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    tag = os.path.join(DATA, 'minecraft/tags/block/mineable/pickaxe.json')
    t = json.load(open(tag))
    hard = [n for n in names if n.startswith(('steel_truss', 'ride_beam', 'coaster_track', 'turnstile', 'queue_barrier', 'bumper_car', 'ferris_gondola', 'coaster_car'))]
    for name in hard:
        if 'deadmeridian:' + name not in t['values']:
            t['values'].append('deadmeridian:' + name)
    json.dump(t, open(tag, 'w'), indent=2)
    tag = os.path.join(DATA, 'minecraft/tags/block/mineable/axe.json')
    if os.path.exists(tag):
        t = json.load(open(tag))
        for name in names:
            if name.startswith('painted_planks') and 'deadmeridian:' + name not in t['values']:
                t['values'].append('deadmeridian:' + name)
        json.dump(t, open(tag, 'w'), indent=2)
    for lang, k in (('en_us', 0), ('tr_tr', 1)):
        path = os.path.join(ASSETS, 'lang', lang + '.json')
        d = json.load(open(path, encoding='utf-8'))
        for name in names:
            d['block.deadmeridian.' + name] = NAMES[name][k]
        json.dump(d, open(path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def fmt(v):
    return ('%g' % v)


def java():
    out = []

    def boxes(shape):
        return ', '.join('new double[]{%s}' % ', '.join(fmt(v) for v in b) for b in shape)

    def cells(name):
        return 'new int[][]{%s}' % ', '.join('{%d, %d, %d}' % c for c in FAIR[name])
    for name in CUBES:
        const = name.upper()
        if name.startswith(('striped_canvas', 'velvet')):
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.8F).sound(SoundType.WOOL).ignitedByLava());' % (const, name))
        elif name.startswith('torn_canvas'):
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.6F).sound(SoundType.WOOL).noOcclusion().ignitedByLava().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));' % (const, name))
        elif name.startswith('painted_planks'):
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava());' % (const, name))
        elif name == 'steel_truss':
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(4.0F, 9.0F).sound(SoundType.METAL).requiresCorrectToolForDrops().noOcclusion().isViewBlocking((state, level, pos) -> false).isSuffocating((state, level, pos) -> false));' % (const, name))
        else:
            out.append('    public static final DeferredBlock<Block> %s = plating("%s", MapColor.METAL);' % (const, name))
    for name, (fn, kind, shape) in SINGLE.items():
        const = name.upper()
        if kind == 'wall':
            light = '.lightLevel(state -> %d)' % LIGHTS[name] if name in LIGHTS else ''
            out.append('    public static final DeferredBlock<WallDecalBlock> %s = block("%s", p -> new WallDecalBlock(p, new double[]{%s}), BlockBehaviour.Properties.of().mapColor(MapColor.WOOL).strength(0.4F).sound(SoundType.WOOL).noCollission().noOcclusion()%s);'
                       % (const, name, ', '.join(fmt(v) for v in shape[0]), light))
        elif kind == 'loose':
            out.append('    public static final DeferredBlock<DecorBlock> %s = loose("%s", MapColor.WOOL, SoundType.WOOL, %s);' % (const, name, boxes(shape)))
        else:
            wood = name in ('toy_box', 'ring_toss', 'can_pyramid', 'show_trunk')
            out.append('    public static final DeferredBlock<DecorBlock> %s = solid("%s", MapColor.%s, SoundType.%s, %s);' % (const, name, 'WOOD' if wood else 'METAL', 'WOOD' if wood else 'METAL', boxes(shape)))
    for name, (fn, dims, offset, shape) in MULTI.items():
        out.append('    public static final DeferredBlock<MultiDecorBlock> %s = fixture("%s", MapColor.METAL, %s, %s);' % (name.upper(), name, cells(name), boxes(shape)))
    for name in FAIR_SIGNS:
        out.append('    public static final DeferredBlock<WallPanelBlock> %s = shopSign("%s");' % (name.upper(), name))
    for name in FAIR_POSTERS:
        out.append('    public static final DeferredBlock<WallPanelBlock> %s = poster("%s");' % (name.upper(), name))
    out.append('    public static final DeferredBlock<FloorDecalBlock> SCATTERED_TICKETS = block("scattered_tickets", FloorDecalBlock::new, decal(MapColor.COLOR_YELLOW, SoundType.WOOL).noLootTable());')
    return '\n'.join(out)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'java':
        print(java())
        sys.exit()
    only = set(args) or None
    if not only:
        cube_assets()
        tickets_assets()
        data()
    single_assets(only)
    multi_assets(only)
    light_assets()
