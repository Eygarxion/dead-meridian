import math
import os
import sys

import numpy as np
from PIL import Image

S = 4
W, H = 64 * S, 64 * S
img = np.zeros((H, W, 4), float)


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    g = r.random((h // cell + 2, w // cell + 2))
    ys, xs = np.mgrid[0:h, 0:w] / cell
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def fbm(h, w, seed, cells=(8, 4, 2)):
    out = np.zeros((h, w))
    amp = 0.5
    for i, c in enumerate(cells):
        out += noise(h, w, c, seed + i) * amp
        amp *= 0.5
    return out / (1 - amp * 2 + 1e-9) / 1.0


def faces(u, v, w, h, d):
    f = {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'east': (u, v + d, d, h), 'north': (u + d, v + d, w, h),
         'west': (u + d + w, v + d, d, h), 'south': (u + d + w + d, v + d, w, h)}
    return {k: (int(math.floor(a * S)), int(math.floor(b * S)), int(math.ceil(c * S)), int(math.ceil(e * S))) for k, (a, b, c, e) in f.items()}


def region(rect):
    x, y, w, h = rect
    return img[y:y + h, x:x + w]



def material(base, h, w, seed, var=0.06, cell=(6, 3, 1)):
    n = fbm(h, w, seed, cell)
    c = np.array(base, float)[None, None, :] * (1 - var + 2 * var * n)[..., None]
    return c


def shade_vertical(c, top=1.04, bottom=0.9):
    h = c.shape[0]
    return c * np.linspace(top, bottom, h)[:, None, None]


SKIN = (222, 184, 156)
COAT = (240, 240, 235)
SHIRT = (150, 176, 208)
TROUSER = (72, 74, 80)
SHOE = (64, 42, 28)
HAIR = (222, 222, 216)
seed = [100]


def nxt():
    seed[0] += 7
    return seed[0]


def fill_box(u, v, w, h, d, painter, only=None):
    for name, rect in faces(u, v, w, h, d).items():
        if only and name not in only:
            continue
        x, y, fw, fh = rect
        out = painter(name, fh, fw)
        if out is None:
            continue
        rgb, a = out
        r = region(rect)
        r[..., :3] = rgb
        r[..., 3] = a


def skin_painter(name, h, w):
    c = material(SKIN, h, w, nxt(), 0.05)
    if name in ('east', 'west', 'north', 'south'):
        c = shade_vertical(c, 1.03, 0.92)
    return c, 255


def coat_painter(name, h, w, hem=True):
    c = material(COAT, h, w, nxt(), 0.025, (5, 2, 1))
    folds = np.sin(np.arange(w)[None, :] * 0.55 + fbm(h, w, nxt(), (12, 6)) * 5.0)
    c = c * (1 + 0.035 * folds)[..., None]
    c = shade_vertical(c, 1.02, 0.9)
    grime = fbm(h, w, nxt(), (6, 3)) > 0.78
    c[grime] *= 0.94
    c[:, :1] *= 0.86
    c[:, -1:] *= 0.86
    if hem:
        c[-2:] *= 0.8
    a = np.full((h, w), 255.0)
    return c, a


def trouser_painter(name, h, w, shoes=0):
    c = material(TROUSER, h, w, nxt(), 0.07, (4, 2, 1))
    weave = ((np.arange(h)[:, None] + np.arange(w)[None, :]) % 3 == 0)
    c[weave] *= 0.94
    if name in ('north', 'south'):
        c[:, w // 2 - 1:w // 2 + 1] *= 1.12
    if shoes:
        s = material(SHOE, shoes, w, nxt(), 0.08)
        s[0] *= 0.7
        if name == 'north':
            s[1:3, 2:w - 2] = s[1:3, 2:w - 2] * 1.35
        c[h - shoes:] = s
        c[-1] = (30, 22, 16)
    if name == 'bottom' and shoes:
        c[:] = (34, 24, 18)
    return c, 255


def hair_strands(h, w, sd):
    c = material(HAIR, h, w, sd, 0.05)
    strands = np.sin(np.arange(w)[None, :] * 1.7 + np.arange(h)[:, None] * 0.6 + fbm(h, w, sd + 1, (4, 2)) * 6)
    c = c * (1 + 0.07 * strands)[..., None]
    return c


def head():
    rects = faces(0, 0, 8, 8, 8)
    fill_box(0, 0, 8, 8, 8, skin_painter)
    fx, fy, fw, fh = rects['north']
    f = region(rects['north'])
    yy, xx = np.mgrid[0:fh, 0:fw]
    sk = f[..., :3]
    sk *= (1 - 0.06 * ((xx - fw / 2) / (fw / 2)) ** 2)[..., None]
    for y0 in (5, 8):
        line = (yy == y0) & (xx > 8) & (xx < 24) & (np.sin(xx * 0.8) > -0.3)
        sk[line] *= 0.9
    side = (yy < 10) & ((xx < 5) | (xx > 26))
    hs = hair_strands(fh, fw, 31)
    sk[side] = hs[side]
    for x0 in (5, 19):
        brow = (yy >= 12) & (yy <= 14) & (xx >= x0) & (xx <= x0 + 8)
        brow &= ~((yy == 12) & ((xx == x0) | (xx == x0 + 8)))
        sk[brow] = hs[brow] * 0.98
    for x0, iris_x in ((7, 9), (20, 22)):
        sk[(yy >= 15) & (yy <= 17) & (xx >= x0) & (xx <= x0 + 5)] = (238, 236, 230)
        sk[(yy >= 15) & (yy <= 17) & (xx >= iris_x) & (xx <= iris_x + 1)] = (70, 104, 140)
        sk[(yy == 16) & (xx == iris_x)] = (20, 24, 30)
        sk[(yy == 18) & (xx >= x0) & (xx <= x0 + 5)] *= 0.86
        sk[(yy == 19) & (xx >= x0 + 1) & (xx <= x0 + 4)] *= 0.93
    nose = (xx >= 14) & (xx <= 17) & (yy >= 15) & (yy <= 21)
    sk[nose & (xx == 14)] *= 0.9
    sk[nose & (xx >= 15) & (xx <= 16) & (yy <= 19)] *= 1.05
    sk[(yy == 21) & ((xx == 14) | (xx == 17))] = (120, 84, 70)
    beard_shape = (yy >= 21) | ((yy >= 15) & ((xx <= 3) | (xx >= 28))) | ((yy >= 19) & ((xx <= 6) | (xx >= 25)))
    beard = hair_strands(fh, fw, 37) * 0.97
    jitter = fbm(fh, fw, 38, (2, 1)) > 0.35
    mask = beard_shape & (jitter | (yy >= 23))
    sk[mask] = beard[mask]
    sk[(yy >= 21) & (yy <= 23) & (xx >= 9) & (xx <= 22)] = hair_strands(fh, fw, 39)[(yy >= 21) & (yy <= 23) & (xx >= 9) & (xx <= 22)] * 1.02
    sk[(yy == 25) & (xx >= 12) & (xx <= 19)] = (110, 70, 62)
    sk[(yy == 26) & (xx >= 13) & (xx <= 18)] = (176, 120, 108)
    for name in ('east', 'west'):
        r = region(rects[name])
        h, w = r.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        hs = hair_strands(h, w, 41 if name == 'east' else 43)
        back = (xx < 14) if name == 'east' else (xx >= w - 14)
        m = (yy < 12) | (back & (yy < 26))
        r[m, :3] = hs[m]
        ear_x = (14, 19) if name == 'east' else (w - 20, w - 15)
        ear = (yy >= 12) & (yy <= 21) & (xx >= ear_x[0]) & (xx <= ear_x[1])
        r[ear, :3] = r[ear, :3] * 0.9
        beard = (yy >= 18) & (((xx >= w - 8) if name == 'east' else (xx < 8)))
        r[beard, :3] = hair_strands(h, w, 45)[beard] * 0.97
    r = region(rects['south'])
    h, w = r.shape[:2]
    yy = np.mgrid[0:h, 0:w][0]
    m = yy < 26
    r[m, :3] = hair_strands(h, w, 47)[m]
    r = region(rects['top'])
    h, w = r.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    bald = ((xx - w / 2) ** 2 / (w * 0.34) ** 2 + (yy - h * 0.42) ** 2 / (h * 0.36) ** 2) < 1
    hs = hair_strands(h, w, 49)
    r[~bald, :3] = hs[~bald]
    r[bald, :3] = material(SKIN, h, w, 50, 0.04)[bald] * 1.06
    r = region(rects['bottom'])
    r[..., :3] = hair_strands(r.shape[0], r.shape[1], 51) * 0.85


def hat():
    rects = faces(32, 0, 8, 8, 8)
    for name, rect in rects.items():
        r = region(rect)
        h, w = r.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        n = fbm(h, w, 60 + len(name), (3, 2, 1))
        hs = hair_strands(h, w, 61 + len(name)) * 1.03
        if name == 'top':
            ring = ((xx - w / 2) ** 2 / (w * 0.42) ** 2 + (yy - h * 0.45) ** 2 / (h * 0.42) ** 2) >= 1
            m = ring & (n > 0.38)
        elif name == 'north':
            m = (yy < 9) & ((xx < 6) | (xx > 25)) & (n > 0.4)
        elif name in ('east', 'west'):
            back = (xx < 16) if name == 'east' else (xx >= w - 16)
            m = ((yy < 10) | (back & (yy < 22))) & (n > 0.45)
        elif name == 'south':
            m = (yy < 22) & (n > 0.42)
        else:
            m = np.zeros((h, w), bool)
        r[m, :3] = hs[m]
        r[m, 3] = 255
        r[~m, 3] = 0


def body(u, v):
    rects = faces(u, v, 8, 12, 4)
    for name, rect in rects.items():
        r = region(rect)
        h, w = r.shape[:2]
        c = material(SHIRT, h, w, nxt(), 0.04)
        c[:, ::3] *= 0.95
        r[..., :3] = c
        r[..., 3] = 255
    r = region(rects['north'])
    h, w = r.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    tie = (np.abs(xx - w / 2 + 0.5) <= 2 + yy / 20) & (yy >= 3) & (yy <= 34)
    tie |= (np.abs(xx - w / 2 + 0.5) <= 2) & (yy < 4)
    tc = material((128, 34, 40), h, w, 71, 0.06)
    stripe = ((xx + yy) // 3) % 3 == 0
    tc[stripe] = tc[stripe] * 0.65 + np.array((210, 180, 90)) * 0.35
    r[tie, :3] = tc[tie]
    r[(yy == 4) & tie, :3] *= 0.7
    r[(yy >= 42) & (yy <= 44), :3] = (40, 34, 30)
    r[(yy >= 42) & (yy <= 44) & (np.abs(xx - w / 2) < 2), :3] = (190, 170, 110)


def jacket(u, v):
    rects = faces(u, v, 8, 12, 4)
    for name, rect in rects.items():
        r = region(rect)
        h, w = r.shape[:2]
        c, a = coat_painter(name, h, w, hem=False)
        r[..., :3] = c
        r[..., 3] = a
        if name in ('top', 'bottom'):
            r[..., 3] = 0
    r = region(rects['north'])
    h, w = r.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    gap = np.abs(xx - w / 2 + 0.5) < np.where(yy < 18, 7 - yy * 0.18, 3.6)
    r[gap, 3] = 0
    lapel = (np.abs(np.abs(xx - w / 2 + 0.5) - (7 - yy * 0.18)) < 1.1) & (yy < 18)
    r[lapel, :3] *= 0.82
    edge = (np.abs(np.abs(xx - w / 2 + 0.5) - 3.6) < 1) & (yy >= 18)
    r[edge & (r[..., 3] > 0), :3] *= 0.85
    for by in (22, 30, 38):
        r[(yy >= by) & (yy <= by + 1) & (xx >= w // 2 + 4) & (xx <= w // 2 + 5), :3] = (190, 190, 186)
    px0, py0 = 21, 14
    pocket = (xx >= px0) & (xx <= px0 + 8) & (yy >= py0) & (yy <= py0 + 8)
    r[pocket, :3] *= 0.96
    r[(yy == py0) & (xx >= px0) & (xx <= px0 + 8), :3] *= 0.82
    r[pocket & ((xx == px0) | (xx == px0 + 8) | (yy == py0 + 8)), :3] *= 0.88
    r[(xx >= px0 + 2) & (xx <= px0 + 3) & (yy >= py0 - 3) & (yy <= py0 + 2), :3] = (40, 70, 150)
    r[(xx >= px0 + 2) & (xx <= px0 + 3) & (yy == py0 - 3), :3] = (200, 200, 205)
    r[(xx == px0 + 5) & (yy >= py0 - 2) & (yy <= py0 + 1), :3] = (30, 30, 32)
    bx0, by0 = 2, 16
    card = (xx >= bx0) & (xx <= bx0 + 7) & (yy >= by0) & (yy <= by0 + 10)
    r[card, :3] = (236, 238, 240)
    r[card, 3] = 255
    r[card & (yy <= by0 + 2), :3] = (170, 40, 40)
    r[(xx >= bx0 + 1) & (xx <= bx0 + 3) & (yy >= by0 + 4) & (yy <= by0 + 7), :3] = (150, 140, 130)
    r[(xx >= bx0 + 4) & (xx <= bx0 + 6) & ((yy == by0 + 5) | (yy == by0 + 7)), :3] = (60, 60, 64)
    clip = (xx == bx0 + 3) & (yy >= by0 - 4) & (yy < by0)
    r[clip, :3] = (60, 60, 66)
    r[clip, 3] = 255
    for side_x in (3, w - 12):
        sp = (xx >= side_x) & (xx <= side_x + 8) & (yy >= 36) & (yy <= 44)
        r[sp & (r[..., 3] > 0), :3] *= 0.95
        r[(yy == 36) & (xx >= side_x) & (xx <= side_x + 8) & (r[..., 3] > 0), :3] *= 0.84
    r = region(rects['south'])
    h, w = r.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r[(np.abs(xx - w / 2 + 0.5) < 0.6), :3] *= 0.88
    r[(yy >= 30) & (yy <= 33) & (xx >= 6) & (xx <= w - 7), :3] *= 0.9
    r[(yy == 31) & ((xx == 7) | (xx == w - 8)), :3] = (196, 196, 192)


def arm(u, v, su, sv):
    def base(n, h, w):
        c = material(COAT, h, w, nxt(), 0.03)
        c[h - 8:] = material(SKIN, 8, w, nxt(), 0.05)
        if n == 'bottom':
            c[:] = material(SKIN, h, w, nxt(), 0.05)
        return c, 255

    def sleeve(n, h, w):
        c, a = coat_painter(n, h, w, hem=False)
        a = a.copy()
        if n in ('top', 'bottom'):
            a[:] = 0
        else:
            a[h - 9:] = 0
            c[h - 12:h - 9] *= 0.86
        return c, a
    fill_box(u, v, 4, 12, 4, base)
    fill_box(su, sv, 4, 12, 4, sleeve)


def leg(u, v, pu, pv, inner):
    fill_box(u, v, 4, 12, 4, lambda n, h, w: trouser_painter(n, h, w, shoes=12))

    def tail(n, h, w):
        c, a = coat_painter(n, h, w, hem=False)
        a = a.copy()
        a[22:] = 0
        c[20:22] *= 0.8
        if n in ('top', 'bottom') or n == inner:
            a[:] = 0
        if n == 'north':
            xx = np.arange(w)
            open_side = xx >= w - 5 if inner == 'west' else xx < 5
            a[:, open_side] = 0
        if n == 'south':
            xx = np.arange(w)
            vent = xx >= w - 2 if inner == 'west' else xx < 2
            a[8:, vent] = 0
        return c, a
    fill_box(pu, pv, 4, 12, 4, tail)


def glasses_on(rect, lens):
    r = region(rect)
    h, w = r.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    frame = np.zeros((h, w), bool)
    for x0 in (6, 18):
        box = (xx >= x0) & (xx <= x0 + 8) & (yy >= 14) & (yy <= 19)
        inner = (xx > x0) & (xx < x0 + 8) & (yy > 14) & (yy < 19)
        frame |= box & ~inner
    frame |= (yy == 15) & (xx >= 14) & (xx <= 18)
    frame |= (yy == 15) & ((xx <= 5) | (xx >= 27))
    r[frame, :3] = (34, 32, 36)
    r[frame, 3] = 255
    if lens:
        for x0 in (6, 18):
            g = (xx > x0) & (xx < x0 + 8) & (yy == 15)
            r[g, :3] = r[g, :3] * 0.6 + np.array((210, 225, 235)) * 0.4


head()
hat()
glasses_on(faces(0, 0, 8, 8, 8)['north'], True)
glasses_on(faces(32, 0, 8, 8, 8)['north'], False)
body(16, 16)
jacket(16, 32)
arm(40, 16, 40, 32)
arm(32, 48, 48, 48)
leg(0, 16, 0, 32, 'west')
leg(16, 48, 0, 48, 'east')
out = np.clip(img, 0, 255).astype(np.uint8)
path = sys.argv[1] if len(sys.argv) > 1 else 'res/assets/deadmeridian/textures/entity/professor.png'
os.makedirs(os.path.dirname(path), exist_ok=True)
Image.fromarray(out, 'RGBA').save(path)
print('ok', path)
