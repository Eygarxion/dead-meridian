import numpy as np

import mats as M
from core import Box, fbm3, rand2
from corpses import BLOOD, BLOOD_DARK, BONE, blood_layer, pool, put


def pixel(base, var=0.08, seed=1):
    def m(f):
        k = rand2(f.i * 5 + f.j * 11, np.full(f.i.shape, seed), seed)
        c = np.asarray(base(f) if callable(base) else np.ones(f.pos.shape[:2] + (3,)) * np.asarray(base, dtype=float), dtype=float)
        return c * (1 - var + 2 * var * k)[..., None]
    return m


def coat(color, seed, patches=None, belly=None, belly_axis=None, blood=0.0, wounds=()):
    def m(f):
        c = np.ones(f.pos.shape[:2] + (3,)) * np.asarray(color, dtype=float)
        if patches is not None:
            col, th = patches
            n = fbm3(f.pos, 2.6, seed)
            c = put(c, n > th, col)
        if belly is not None:
            c = np.where((f.normal @ np.array(belly_axis) > 0.9), np.asarray(belly, dtype=float), c)
        k = rand2(f.i * 5 + f.j * 11, np.full(f.i.shape, seed), seed)
        c = c * (0.92 + 0.14 * k)[..., None]
        return blood_layer(c, f, seed + 7, blood, wounds)
    return m


def wool(color, seed, blood=0.0):
    def m(f):
        n = fbm3(f.pos, 0.7, seed)
        c = np.ones(f.pos.shape[:2] + (3,)) * np.asarray(color, dtype=float) * (0.84 + 0.24 * n)[..., None]
        c = np.where(((f.i + f.j * 2) % 5 == 0)[..., None], c * 0.86, c)
        return blood_layer(c, f, seed + 3, blood)
    return m


def face(base_color, seed, front, eye_rows=(0.35, 0.5), snout=None, closed=True, side=False):
    def m(f):
        c = np.ones(f.pos.shape[:2] + (3,)) * np.asarray(base_color, dtype=float)
        k = rand2(f.i * 5 + f.j * 11, np.full(f.i.shape, seed), seed)
        c = c * (0.92 + 0.14 * k)[..., None]
        if f.name == front:
            H, W = f.pos.shape[:2]
            u = (f.i + 0.5) / W
            v = (f.j + 0.5) / H
            if side:
                u, v = v, 1 - u
            eye = (v > eye_rows[0]) & (v < eye_rows[1]) & (((u > 0.08) & (u < 0.28)) | ((u > 0.72) & (u < 0.92)))
            c = put(c, eye, (40, 30, 30) if closed else (230, 226, 220))
            if not closed:
                c = put(c, eye & ((np.abs(u - 0.2) < 0.06) | (np.abs(u - 0.8) < 0.06)), (20, 16, 16))
            if snout is not None:
                c = put(c, v > 0.62, snout)
        return c
    return m


def bone(seed):
    return pixel(np.array([222.0, 212, 188]), 0.05, seed)


def gore(seed):
    def m(f):
        n = fbm3(f.pos, 0.5, seed)
        c = np.where((n > 0.55)[..., None], np.array([150.0, 40, 44]), np.array([110.0, 14, 12]))
        return c * (0.85 + 0.3 * fbm3(f.pos, 0.3, seed + 1))[..., None]
    return m


def guts(seed, x0, y0, z0, n=3):
    pink = pixel(np.array([186.0, 96, 104]), 0.12, seed)
    out = []
    for k in range(n):
        out.append(Box((x0 + k * 1.2, y0, z0 + k * 1.6), (x0 + k * 1.2 + 2.2, y0 + 1.6, z0 + k * 1.6 + 2.6), pink))
    return out


def lying(head, top_x):
    hx, hy, _ = head

    def place(lo, hi, mat, **kw):
        return Box((top_x + hy[1] - hi[1], lo[0] - hx[0], lo[2]), (top_x + hy[1] - lo[1], hi[0] - hx[0], hi[2]), mat, **kw)
    return place


def quadruped(body_mat, leg_mat, hoof, head_mat, body, head, legs, seed, torn=False, snout=None, extras=(), top_x=None):
    (bx0, bx1), (by0, by1), (bz0, bz1) = body
    b = [Box((bx0, by0, bz0), (bx1, by1, bz1), body_mat)]
    hx, hy, hz = head
    place = lying(head, bx0 + 1 if top_x is None else top_x)
    b.append(place((hx[0], hy[0], hz[0]), (hx[1], hy[1], hz[1]), head_mat))
    for lo, hi, mat in ([snout] if snout else []) + list(extras):
        b.append(place(lo, hi, mat))
    length, thick, zs, ys = legs
    for k, (z, y) in enumerate([(z, y) for z in zs for y in ys]):
        if torn and k == 3:
            b.append(Box((bx1, y, z), (bx1 + 2.5, y + thick, z + thick), gore(seed + 40)))
            b.append(Box((bx1 + 2.5, y + thick / 2 - 0.6, z + thick / 2 - 0.6), (bx1 + 3.4, y + thick / 2 + 0.6, z + thick / 2 + 0.6), bone(seed + 41)))
            continue
        angle = 22.5 if k % 2 == 0 else -22.5
        b.append(Box((bx1, y, z), (bx1 + length - 2, y + thick, z + thick), leg_mat, rot=('y', angle, (bx1, y, z + thick / 2))))
        b.append(Box((bx1 + length - 2, y, z), (bx1 + length, y + thick, z + thick), hoof, rot=('y', angle, (bx1, y, z + thick / 2))))
    if torn:
        mid = (bz0 + bz1) / 2
        b.append(Box((bx1 - 0.2, by0 + 1.5, mid - 4), (bx1 + 0.3, by1 - 2, mid + 4), gore(seed + 42), skip=('west',)))
        for k in range(4):
            z = mid - 3 + k * 2
            b.append(Box((bx1 - 0.1, by0 + 2.5, z), (bx1 + 0.8, by1 - 3, z + 0.8), bone(seed + 43)))
        b += guts(seed + 44, bx1 + 0.5, 0, mid - 3)
    return b


def dead_cow(torn=False):
    hide = coat((70, 54, 40), 501, patches=((196, 194, 190), 0.6), belly=(150, 140, 132), belly_axis=(1, 0, 0), blood=0.28 if torn else 0.08)
    leg = coat((62, 50, 40), 502, patches=((180, 178, 174), 0.45))
    hoof = pixel(np.array([46.0, 40, 36]), 0.06, 503)
    head = face((70, 54, 40), 504, 'north', snout=(150, 138, 132), closed=not torn, side=True)
    horn = pixel(np.array([214.0, 212, 204]), 0.05, 505)
    snout = ((5, 0, -12), (11, 4.5, -10), pixel(np.array([150.0, 138, 132]), 0.06, 506))
    extras = [((4, 8, -8), (5, 10, -6.5), horn), ((11, 8, -8), (12, 10, -6.5), horn)]
    b = quadruped(hide, leg, hoof, head, ((3, 13), (0, 12), (-4, 14)), ((4, 12), (0, 8), (-10, -4)),
                  (12, 4, (-3, 9), (0.5, 6)), 507, torn, snout, extras)
    b.append(pool((-4, 0.02, -12), (26, 0.08, 18), 508, 1.6 if torn else 0.9, 0.55, 0.5))
    return b


def dead_pig(torn=False):
    pink = (236, 142, 138)
    skin = coat(pink, 511, patches=((222, 122, 120), 0.74), belly=(242, 166, 164), belly_axis=(1, 0, 0), blood=0.3 if torn else 0.1)
    leg = coat(pink, 512)
    hoof = pixel(np.array([150.0, 96, 92]), 0.06, 513)
    head = face(pink, 514, 'north', closed=not torn, side=True)
    snout = ((6, 1.5, -13), (10, 4.5, -12), pixel(np.array([244.0, 168, 166]), 0.05, 515))
    b = quadruped(skin, leg, hoof, head, ((4, 12), (0, 10), (-4, 12)), ((4, 12), (0, 8), (-12, -4)),
                  (7, 4, (-3, 7), (0.5, 5)), 516, torn, snout)
    b.append(pool((-4, 0.02, -14), (22, 0.08, 16), 517, 1.5 if torn else 0.8, 0.55, 0.45))
    return b


def dead_sheep(torn=False):
    fleece = wool((238, 236, 232), 521, blood=0.35 if torn else 0.06)
    skin = (204, 184, 172)
    leg = coat(skin, 522)
    sleeve = wool((236, 234, 230), 528)
    hoof = pixel(np.array([180.0, 156, 142]), 0.06, 523)
    head = face(skin, 524, 'north', closed=not torn, side=True)
    cap = ((4, 4.8, -9), (12, 7, -3.4), wool((238, 236, 232), 525))
    b = quadruped(fleece, leg, hoof, head, ((3, 13), (0, 11), (-5, 14)), ((4.5, 10.5), (0, 6), (-12, -5)),
                  (11, 4, (-3, 9), (0.5, 6)), 526, torn, None, [cap])
    for z in (-3, 9):
        for y in (0.5, 6):
            if torn and (z, y) == (9, 6):
                continue
            angle = 22.5 if (z, y) in ((-3, 0.5), (9, 0.5)) else -22.5
            b.append(Box((13, y - 0.6, z - 0.6), (17.5, y + 4.6, z + 4.6), sleeve, rot=('y', angle, (13, y, z + 2))))
    b.append(pool((-4, 0.02, -12), (26, 0.08, 18), 527, 1.6 if torn else 0.8, 0.55, 0.5))
    return b


def feathers(seed, white=(236, 234, 228)):
    def m(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = (f.j + 0.5) / H
        r = np.hypot(u - 0.5, v - 0.5)
        a = (rand2(f.i, f.j, seed) > 0.93) & (r < 0.48)
        c = np.ones((H, W, 3)) * np.asarray(white, dtype=float)
        c = np.where((rand2(f.i, f.j, seed + 1) > 0.6)[..., None], c * 0.8, c)
        return np.concatenate([c, np.where(a, 255.0, 0.0)[..., None]], axis=-1)
    b = Box((-2, 0.1, -2), (18, 0.14, 18), m, skip=('north', 'south', 'east', 'west', 'down'))
    b.density = 2
    return b


def dead_chicken(torn=False):
    white = coat((236, 234, 228), 531, blood=0.35 if torn else 0.05)
    beak = pixel(np.array([238.0, 168, 40]), 0.05, 532)
    wattle = pixel(np.array([196.0, 32, 30]), 0.05, 533)
    legc = pixel(np.array([232.0, 172, 50]), 0.05, 534)
    b = [Box((5, 0, 3), (11, 6, 11), white)]
    b.append(Box((11, 0.5, 4), (12, 5, 10), white, rot=('z', 22.5, (11, 0.5, 7))))
    b.append(Box((4, 0, 4.5), (5, 4.5, 9.5), white))
    if torn:
        b.append(Box((6, 0.5, 2.4), (10, 5.5, 3), M.solid((140, 20, 16), 0.15, seed=535)))
        b.append(Box((12, 0, -1), (16, 4, 2), coat((236, 234, 228), 536, blood=0.4)))
    else:
        b.append(Box((6, 0, -1), (10, 4, 3), face((236, 234, 228), 537, 'north', eye_rows=(0.2, 0.4))))
        b.append(Box((7, 1.5, -3), (9, 3, -1), beak))
        b.append(Box((7.5, 0.3, -2), (8.5, 1.5, -1), wattle))
    for z in (5.5, 8):
        b.append(Box((11, 1, z), (15, 1.6, z + 0.6), legc))
        b.append(Box((15, 0.4, z - 0.6), (16, 1.8, z + 1.2), legc))
    b.append(feathers(538))
    b.append(pool((1, 0.02, -2), (15, 0.08, 14), 539, 0.8 if torn else 0.45, 0.5, 0.5))
    return b


def dead_fox(torn=False):
    orange = (222, 124, 44)
    fur = coat(orange, 541, belly=(236, 226, 212), belly_axis=(1, 0, 0), blood=0.35 if torn else 0.1)
    legc = pixel(np.array([40.0, 32, 30]), 0.06, 542)

    def tail_mat(f):
        c = np.asarray(coat(orange, 543)(f), dtype=float)
        return np.where((f.pos[..., 2] > 13.5)[..., None], np.array([236.0, 232, 224]), c)
    head = face(orange, 544, 'north', closed=not torn, side=True)
    b = [Box((5, 0, -2), (11, 6, 8), fur)]
    place = lying(((4.5, 11.5), (0, 6), (-8, -2)), 5)
    b.append(place((4.5, 0, -8), (11.5, 6, -2), head))
    b.append(place((6.5, 0, -11), (9.5, 2.6, -8), coat((236, 226, 212), 545)))
    b.append(place((6.8, 1.6, -11.5), (9.2, 2.6, -11), legc))
    for x0 in (4.8, 9.2):
        b.append(place((x0, 6, -6), (x0 + 2, 8, -4.6), coat(orange, 549)))
        b.append(place((x0 + 0.4, 7.2, -5.8), (x0 + 1.6, 8.2, -4.8), legc))
    for z in (-1, 5.5):
        for y in (0.5, 3):
            b.append(Box((11, y, z), (16, y + 2, z + 2), legc, rot=('y', 22.5 if y < 2 else -22.5, (11, y, z + 1))))
    b.append(Box((6, 0.5, 8), (10, 4.5, 16), tail_mat, rot=('y', -22.5, (8, 2, 8))))
    if torn:
        b.append(Box((10.8, 1, 0), (11.2, 5, 5), gore(546), skip=('west',)))
        b += guts(547, 11.2, 0, 0, 2)
    b.append(pool((0, 0.02, -8), (16, 0.08, 12), 548, 0.9 if torn else 0.5, 0.55, 0.4))
    return b


ANIMALS = {
    'dead_cow': lambda: dead_cow(False), 'dead_cow_torn': lambda: dead_cow(True),
    'dead_pig': lambda: dead_pig(False), 'dead_pig_torn': lambda: dead_pig(True),
    'dead_sheep': lambda: dead_sheep(False), 'dead_sheep_torn': lambda: dead_sheep(True),
    'dead_chicken': lambda: dead_chicken(False), 'dead_chicken_torn': lambda: dead_chicken(True),
    'dead_fox': lambda: dead_fox(False), 'dead_fox_torn': lambda: dead_fox(True),
}
