import sys

import numpy as np

import mats as M
from core import Box
from itembuild import build, preview


def rod(cx, cz, y0, y1, d, mat, ratio=0.62, depth=None, skip=()):
    dz = d if depth is None else depth
    a, b = d / 2, dz / 2
    return [Box((cx - a, y0, cz - b * ratio), (cx + a, y1, cz + b * ratio), mat, skip=skip),
            Box((cx - a * ratio, y0, cz - b), (cx + a * ratio, y1, cz + b), mat, skip=skip)]


def taper(cx, cz, ys, ds, mat, ratio=0.62):
    out = []
    for k in range(len(ds)):
        out += rod(cx, cz, ys[k], ys[k + 1], ds[k], mat, ratio)
    return out


STEEL = M.steel()
DARK_STEEL = M.steel((92, 95, 100), dark=True, seed=13)
BLACK_POLY = M.rubber((34, 35, 37))


def baton():
    grip = M.knurl((30, 30, 32))
    shaft = M.steel((40, 41, 44), dark=True, seed=15, wear=0.03)
    cap = M.rubber((24, 24, 26))
    b = []
    b += rod(8, 8, -2.6, -2.0, 1.9, cap)
    b += rod(8, 8, -2.0, 8.0, 1.6, grip)
    b += rod(8, 8, 8.0, 8.5, 1.8, cap)
    b += rod(8, 8, 8.5, 21.4, 1.3, shaft)
    b += rod(8, 8, 21.4, 22.0, 1.15, cap)
    return b, (8, 3, 8)


def fire_axe():
    handle = M.wood((176, 130, 82), (128, 86, 50), seed=52)
    grip = M.rubber((30, 30, 32))
    red = M.painted((176, 30, 26), chip=0.1, seed=22)
    edge = M.blade((170, 174, 180), seed=103)
    b = []
    b += rod(8, 8, -6.6, -5.8, 1.8, grip, depth=1.3)
    b += rod(8, 8, -5.8, 3.0, 1.6, grip, depth=1.1)
    b += rod(8, 8, 3.0, 29.5, 1.45, handle, depth=1.0)
    b.append(Box((6.8, 24.6, 7.1), (9.2, 30.6, 8.9), red))
    b.append(Box((4.6, 25.2, 7.35), (6.8, 29.9, 8.65), red))
    b.append(Box((2.6, 24.4, 7.55), (4.6, 30.5, 8.45), M.mix_y(red, red, 0) if False else red))
    b.append(Box((1.0, 23.6, 7.75), (2.6, 31.2, 8.25), edge))
    b.append(Box((9.2, 26.5, 7.4), (11.5, 28.6, 8.6), red))
    b.append(Box((11.5, 26.9, 7.55), (13.4, 28.2, 8.45), red))
    b.append(Box((13.4, 27.2, 7.72), (14.8, 27.9, 8.28), DARK_STEEL))
    return b, (8, -3.2, 8)


def bat_body(dirty=False):
    lw = M.wood((196, 160, 112), (150, 112, 70), seed=54, ring=1.6) if not dirty else M.wood((150, 116, 78), (104, 72, 44), seed=55, ring=1.6)
    if dirty:
        lw = M.blood_over(lw, 0.22, seed=44, region=lambda p: np.clip((p[..., 1] - 13) / 8, 0, 1))
    tp = M.tape((32, 32, 36), (16, 16, 18), period=1.0, seed=62)
    b = []
    b += rod(8, 8, -4.0, -3.2, 2.1, lw)
    b += rod(8, 8, -3.2, 6.0, 1.15, tp)
    b += taper(8, 8, [6.0, 9.0, 12.0, 15.0, 18.0, 21.0, 28.6], [1.25, 1.45, 1.75, 2.1, 2.45, 2.7], lw)
    b += rod(8, 8, 28.6, 29.4, 2.35, lw)
    return b


def baseball_bat():
    return bat_body(), (8, -1.6, 8)


def spiked_bat():
    b = bat_body(True)
    nail = M.rust_over(M.steel((150, 152, 156), seed=17), 0.35, seed=33)
    rng = np.random.default_rng(7)
    for k in range(14):
        y = 16.5 + k * 0.85 + rng.uniform(-0.2, 0.2)
        r = 1.35 if y > 21 else 1.2
        side = k % 4
        L = rng.uniform(1.0, 1.5)
        t = 0.16
        if side == 0:
            b.append(Box((8 - r - L, y, 8 - t), (8 - r + 0.3, y + 2 * t, 8 + t), nail))
        elif side == 1:
            b.append(Box((8 + r - 0.3, y, 8 - t), (8 + r + L, y + 2 * t, 8 + t), nail))
        elif side == 2:
            b.append(Box((8 - t, y, 8 - r - L), (8 + t, y + 2 * t, 8 - r + 0.3), nail))
        else:
            b.append(Box((8 - t, y, 8 + r - 0.3), (8 + t, y + 2 * t, 8 + r + L), nail))
    wire = M.rust_over(M.steel((120, 122, 126), seed=18), 0.5, seed=34)
    for y in (13.2, 24.0):
        r = 1.0 if y < 20 else 1.45
        w = 0.22
        b.append(Box((8 - r - w, y, 8 - r - w), (8 + r + w, y + w, 8 - r), wire))
        b.append(Box((8 - r - w, y, 8 + r), (8 + r + w, y + w, 8 + r + w), wire))
        b.append(Box((8 - r - w, y, 8 - r), (8 - r, y + w, 8 + r), wire))
        b.append(Box((8 + r, y, 8 - r), (8 + r + w, y + w, 8 + r), wire))
        for dx, dz in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            cx, cz = 8 + dx * (r + 0.4), 8 + dz * (r + 0.4)
            b.append(Box((cx - 0.12, y - 0.3, cz - 0.12), (cx + 0.12, y + 0.5, cz + 0.12), wire, rot=('y', 45, (cx, y, cz))))
    return b, (8, -1.6, 8)


def machete():
    scale = M.rubber((30, 32, 30))
    bl = M.blade((150, 154, 156), seed=104)
    bl = M.rust_over(bl, 0.12, seed=35)
    bl = M.blood_over(bl, 0.12, seed=45)
    b = []
    b.append(Box((7.35, -2.3, 7.45), (8.65, -1.6, 8.55), DARK_STEEL))
    b.append(Box((7.4, -1.6, 7.5), (8.6, 3.2, 8.5), scale))
    b.append(Box((7.15, 3.2, 7.4), (8.85, 3.6, 8.6), DARK_STEEL))
    b.append(Box((6.7, 3.6, 7.82), (8.6, 9.0, 8.18), bl))
    b.append(Box((6.35, 9.0, 7.82), (8.6, 15.0, 8.18), bl))
    b.append(Box((6.0, 15.0, 7.82), (8.55, 19.4, 8.18), bl))
    b.append(Box((6.1, 19.4, 7.84), (8.25, 20.6, 8.16), bl))
    b.append(Box((6.4, 20.6, 7.86), (7.7, 21.4, 8.14), bl))
    return b, (8, 0.8, 8)


def crowbar():
    paint = M.painted((150, 34, 30), chip=0.16, seed=23)
    bare = M.rust_over(DARK_STEEL, 0.2, seed=36)
    b = []
    b.append(Box((7.6, -2.0, 7.78), (8.4, -1.2, 8.22), bare, rot=('z', 22.5, (8, -1.2, 8))))
    b.append(Box((7.45, -1.3, 7.62), (8.55, 0.4, 8.38), bare))
    b += rod(8, 8, 0.4, 23.6, 1.1, paint, ratio=0.7)
    b.append(Box((7.45, 23.0, 7.45), (8.55, 25.6, 8.55), paint, rot=('z', 22.5, (8, 23.6, 8))))
    b.append(Box((5.3, 25.2, 7.45), (7.6, 26.3, 8.55), paint))
    b.append(Box((4.2, 23.6, 7.45), (5.3, 26.0, 8.55), paint, rot=('z', -22.5, (5.3, 25.6, 8))))
    b.append(Box((4.6, 22.4, 7.45), (5.5, 23.8, 7.9), bare, rot=('z', -22.5, (5.3, 25.6, 8))))
    b.append(Box((4.6, 22.4, 8.1), (5.5, 23.8, 8.55), bare, rot=('z', -22.5, (5.3, 25.6, 8))))
    return b, (8, 6.5, 8)


def sledgehammer():
    glass = M.stripes((204, 168, 40), (196, 160, 36), 6, seed=112)
    grip = M.rubber((26, 26, 28))
    head = M.painted((52, 54, 58), under=M.steel((130, 132, 136), seed=19), chip=0.2, seed=24)
    face = M.steel((150, 152, 158), axis=2, seed=20)
    b = []
    b += rod(8, 8, -6.6, -5.9, 1.9, grip, depth=1.4)
    b += rod(8, 8, -5.9, 2.5, 1.6, grip, depth=1.2)
    b += rod(8, 8, 2.5, 24.6, 1.4, glass, depth=1.05)
    b += rod(8, 8, 24.6, 27.6, 1.75, grip, depth=1.35)
    b.append(Box((4.4, 27.4, 6.35), (11.6, 30.8, 9.65), head))
    b.append(Box((3.8, 27.7, 6.65), (4.4, 30.5, 9.35), face))
    b.append(Box((11.6, 27.7, 6.65), (12.2, 30.5, 9.35), face))
    return b, (8, -3.6, 8)


def metal_pipe():
    galv = M.rust_over(M.steel((150, 156, 158), seed=25, wear=0.05), 0.18, seed=37)
    duct = M.tape((128, 130, 132), (100, 102, 104), period=1.3, seed=63, tilt=0.3)
    b = []
    b += rod(8, 8, -3.0, 5.0, 1.85, duct, ratio=0.7)
    b += rod(8, 8, 5.0, 23.6, 1.7, galv, ratio=0.7)
    fitting = M.rust_over(M.steel((110, 114, 116), seed=26), 0.3, seed=38)
    b += rod(8, 8, 23.6, 25.6, 2.15, fitting, ratio=0.7)
    return b, (8, 1.0, 8)


def hunting_knife():
    handle = M.wood((120, 78, 48), (78, 46, 26), seed=56, ring=3.0)
    bl = M.blade((176, 180, 186), seed=105)
    brass = M.steel((176, 142, 70), seed=27)
    b = []
    b.append(Box((7.3, -1.6, 7.45), (8.7, -0.9, 8.55), brass))
    b.append(Box((7.35, -0.9, 7.5), (8.65, 3.8, 8.5), handle))
    b.append(Box((6.9, 0.5, 7.55), (7.35, 1.1, 8.45), handle))
    b.append(Box((6.9, 1.8, 7.55), (7.35, 2.4, 8.45), handle))
    b.append(Box((6.4, 3.8, 7.6), (9.6, 4.3, 8.4), brass))
    b.append(Box((7.05, 4.3, 7.82), (8.65, 9.0, 8.18), bl))
    b.append(Box((7.15, 9.0, 7.83), (8.35, 10.4, 8.17), bl))
    b.append(Box((7.3, 10.4, 7.85), (7.95, 11.3, 8.15), bl))
    b.append(Box((7.4, 11.3, 7.88), (7.7, 11.8, 8.12), bl))
    return b, (8, 1.5, 8)


def katana():
    ito = M.wrap_diamond()
    fittings = M.steel((58, 54, 50), dark=True, seed=28)
    brass = M.steel((184, 150, 72), seed=29)
    b = []
    b += rod(8, 8, -7.6, -7.1, 1.45, fittings, depth=1.15)
    b += rod(8, 8, -7.1, 2.6, 1.3, ito, depth=1.05)
    b.append(Box((6.5, 2.6, 6.8), (9.5, 3.1, 9.2), fittings))
    b.append(Box((6.8, 2.6, 6.5), (9.2, 3.1, 9.5), fittings))
    b.append(Box((7.35, 3.1, 7.62), (8.7, 3.9, 8.38), brass))
    n = 7
    y0, y1 = 3.9, 30.3
    for k in range(n):
        ya = y0 + (y1 - y0) * k / n
        yb = y0 + (y1 - y0) * (k + 1) / n
        t = (k + 0.5) / n
        dx = 0.75 * t * t
        bl = M.blade((180, 184, 190), seed=106, bevel=0.55)
        b.append(Box((7.38 + dx, ya, 7.83), (8.62 + dx, yb, 8.17), bl))
    tip = M.blade((180, 184, 190), seed=107, bevel=0.5)
    b.append(Box((7.5 + 0.8, 30.3, 7.85), (8.62 + 0.8, 31.3, 8.15), tip))
    b.append(Box((7.9 + 0.82, 31.3, 7.88), (8.55 + 0.82, 31.9, 8.12), tip))
    return b, (8, -0.4, 8)


def hammer():
    glass = M.painted((214, 170, 34), chip=0.05, seed=25, under=M.solid((90, 90, 90)))
    grip = M.rubber((30, 30, 32))
    head = M.steel((112, 116, 122), seed=30, wear=0.15)
    face = M.steel((168, 172, 178), axis=0, seed=31)
    b = []
    b += rod(8, 8, -1.4, -0.8, 1.55, grip, depth=1.2)
    b += rod(8, 8, -0.8, 5.0, 1.35, grip, depth=1.0)
    b += rod(8, 8, 5.0, 10.6, 1.1, glass, depth=0.85)
    b.append(Box((7.25, 10.3, 7.35), (8.75, 12.6, 8.65), head))
    b.append(Box((6.3, 10.75, 7.45), (7.25, 12.15, 8.55), head))
    b.append(Box((5.5, 10.55, 7.3), (6.3, 12.35, 8.7), face))
    b.append(Box((8.75, 11.2, 7.5), (10.1, 12.4, 8.5), head))
    b.append(Box((9.8, 10.2, 7.5), (11.1, 11.6, 7.92), head, rot=('z', -22.5, (10.1, 11.8, 8))))
    b.append(Box((9.8, 10.2, 8.08), (11.1, 11.6, 8.5), head, rot=('z', -22.5, (10.1, 11.8, 8))))
    return b, (8, 2.0, 8)


def cleaver():
    handle = M.wood((96, 62, 40), (60, 36, 22), seed=57, ring=3.0)
    bl = M.blood_over(M.blade((170, 174, 180), seed=108, bevel=0.6, ref=4.6), 0.14, seed=46)

    def holed(f):
        c = np.asarray(bl(f), dtype=float)[..., :3]
        a = np.full(c.shape[:2], 255.0)
        if f.name in ('north', 'south'):
            d = np.hypot(f.pos[..., 0] - 7.6, f.pos[..., 1] - 10.0)
            a = np.where(d < 0.42, 0.0, a)
            c = np.where(((d >= 0.42) & (d < 0.62))[..., None], c * 0.7, c)
        return np.concatenate([c, a[..., None]], axis=-1)
    b = []
    b.append(Box((7.4, -1.3, 7.55), (8.6, 3.6, 8.45), handle))
    b.append(Box((7.3, 3.6, 7.6), (8.7, 4.2, 8.4), DARK_STEEL))
    b.append(Box((6.6, 4.2, 7.76), (8.7, 11.2, 8.24), holed))
    b.append(Box((4.6, 4.2, 7.86), (6.6, 11.2, 8.14), holed))
    return b, (8, 1.4, 8)


def pipe_wrench():
    red = M.painted((168, 36, 30), chip=0.14, seed=26)
    iron = M.rust_over(M.steel((96, 98, 102), seed=32), 0.15, seed=39)
    teeth = M.steel((70, 72, 76), dark=True, seed=33)
    b = []

    def handle(f):
        c = np.asarray(red(f), dtype=float)[..., :3]
        a = np.full(c.shape[:2], 255.0)
        if f.name in ('north', 'south'):
            d = np.hypot(f.pos[..., 0] - 8.0, f.pos[..., 1] - (-0.6))
            a = np.where(d < 0.35, 0.0, a)
        return np.concatenate([c, a[..., None]], axis=-1)
    b.append(Box((7.2, -1.4, 7.62), (8.8, 9.6, 8.38), handle))
    b.append(Box((7.5, -1.2, 7.35), (8.5, 9.6, 8.65), red, skip=('north', 'south')))
    b.append(Box((7.0, 9.6, 7.3), (9.6, 12.4, 8.7), red))
    b.append(Box((5.0, 9.7, 7.4), (7.0, 10.9, 8.6), teeth))
    b.append(Box((8.65, 12.4, 7.5), (9.55, 15.0, 8.5), iron))
    b.append(Box((8.2, 11.2, 7.05), (10.2, 12.6, 8.95), M.knurl((92, 94, 98))))
    b.append(Box((5.0, 13.6, 7.4), (9.6, 15.1, 8.6), iron))
    b.append(Box((5.0, 13.25, 7.45), (7.4, 13.6, 8.55), teeth))
    return b, (8, 2.0, 8)


WEAPONS = {
    'police_baton': baton,
    'fire_axe': fire_axe,
    'baseball_bat': baseball_bat,
    'spiked_bat': spiked_bat,
    'machete': machete,
    'crowbar': crowbar,
    'sledgehammer': sledgehammer,
    'metal_pipe': metal_pipe,
    'hunting_knife': hunting_knife,
    'katana': katana,
    'hammer': hammer,
    'cleaver': cleaver,
    'pipe_wrench': pipe_wrench,
}


TWO_HANDED = {'baseball_bat', 'spiked_bat', 'fire_axe', 'sledgehammer', 'katana'}


def main(names):
    for name in names or WEAPONS:
        boxes, grip = WEAPONS[name]()
        model, faces, size = build(name, boxes, grip, one_handed=name not in TWO_HANDED)
        preview(name, model, faces, size)
        print(name, 'tex', size, 'boxes', len(boxes))


if __name__ == '__main__':
    main(sys.argv[1:])
