import json
import math
import os
import sys

import numpy as np
from PIL import Image

import mats as M
from core import Box, blit, build_faces, fbm3, pack, paint_faces, rand2, rasterize, rx, ry, texel_quads
from blocks import ASSETS, DATA, write

C = M.C
PREV = '/home/claude/prev/vehicles'

GLYPHS = {
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'B': ['11110', '10001', '10001', '11110', '10001', '10001', '11110'],
    'C': ['01111', '10000', '10000', '10000', '10000', '10000', '01111'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
    'H': ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    'I': ['111', '010', '010', '010', '010', '010', '111'],
    'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'M': ['10001', '11011', '10101', '10101', '10001', '10001', '10001'],
    'N': ['10001', '11001', '10101', '10011', '10001', '10001', '10001'],
    'O': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'],
    'P': ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
    'R': ['11110', '10001', '10001', '11110', '10100', '10010', '10001'],
    'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
    'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'],
    'X': ['10001', '10001', '01010', '00100', '01010', '10001', '10001'],
    '0': ['01110', '10011', '10101', '10101', '11001', '10001', '01110'],
    '1': ['010', '110', '010', '010', '010', '010', '111'],
    '2': ['01110', '10001', '00001', '00110', '01000', '10000', '11111'],
    '3': ['11110', '00001', '00001', '01110', '00001', '00001', '11110'],
    '4': ['00010', '00110', '01010', '10010', '11111', '00010', '00010'],
    '7': ['11111', '00001', '00010', '00100', '01000', '01000', '01000'],
    ' ': ['00', '00', '00', '00', '00', '00', '00'],
}
RIGHT = {'west': (2, 1), 'east': (2, -1), 'north': (0, -1), 'south': (0, 1)}


def text_bitmap(text):
    rows = []
    for r in range(7):
        rows.append('0'.join(GLYPHS[ch][r] for ch in text))
    return np.array([[c == '1' for c in row] for row in rows])


def text_mask(f, text, faces, center, top, scale=1.0, bold=False):
    if f.name not in faces:
        return np.zeros(f.pos.shape[:2], bool)
    axis, sign = RIGHT[f.name]
    bm = text_bitmap(text)
    start = np.floor((center * sign - bm.shape[1] * scale / 2) * 2) / 2
    h = f.pos[..., axis] * sign - start
    v = top - f.pos[..., 1]
    col = np.floor(h / scale).astype(int)
    row = np.floor(v / scale).astype(int)
    ok = (col >= 0) & (col < bm.shape[1]) & (row >= 0) & (row < bm.shape[0])
    out = np.zeros(f.pos.shape[:2], bool)
    out[ok] = bm[row[ok], col[ok]]
    return out


def opaque(c):
    c = np.asarray(c, dtype=float)
    if c.shape[-1] == 3:
        c = np.concatenate([c, np.full(c.shape[:2] + (1,), 255.0)], axis=-1)
    return c


def paint(color, seed, rust=0.1, dirt=0.45, low=14.0, decal=None, chip=0.04, dents=0.25):
    col = C(color)

    def m(f):
        p = f.pos
        fine = fbm3(p, 0.7, seed)
        c = col * (0.92 + 0.12 * fine)[..., None]
        if f.name == 'up':
            c = c * 0.9 + 16
        dent = fbm3(p, 3.5, seed + 5)
        c = c * (1 - dents * 0.35 * np.clip((dent - 0.62) * 6, 0, 1))[..., None]
        y = p[..., 1]
        d = np.clip((low - y) / low, 0, 1) ** 1.2 * dirt * (0.55 + 0.7 * fbm3(p, 3.0, seed + 1))
        if f.side:
            streak = fbm3(p * np.array([1, 0.08, 1]), 0.9, seed + 6)
            d = np.maximum(d, np.clip((streak - 0.7) * 3, 0, 1) * dirt * 0.6)
        c = c * (1 - d[..., None]) + C((96, 82, 62)) * d[..., None]
        n = fbm3(p, 4.5, seed + 2)
        fn = fbm3(p, 0.8, seed + 3)
        r = np.clip((n - (1 - rust)) * 5, 0, 1) * (0.5 + 0.6 * fn)
        rc = C((120, 62, 30)) * (0.7 + 0.5 * fn)[..., None]
        c = c * (1 - r[..., None]) + rc * r[..., None]
        scratch = (rand2(np.floor((p[..., 0] + p[..., 2]) * 0.7 + p[..., 1] * 0.2).astype(int), np.floor(p[..., 1] * 0.3).astype(int), seed + 7) > 0.985)
        c = np.where(scratch[..., None], c * 1.25 + 20, c)
        chips = (rand2(f.i, f.j, seed + 4) < chip) & (fbm3(p, 2.0, seed + 8) > 0.55)
        c = np.where(chips[..., None], C((132, 128, 122)), c)
        c = opaque(c)
        return decal(f, c) if decal else c
    return m


def charred(seed, low=14.0):
    def m(f):
        p = f.pos
        n = fbm3(p, 4.0, seed)
        fn = fbm3(p, 0.8, seed + 1)
        black = C((36, 33, 31)) * (0.75 + 0.5 * fn)[..., None]
        rust = C((116, 60, 30)) * (0.7 + 0.55 * fn)[..., None]
        t = np.clip((n - 0.5) * 3.5, 0, 1)[..., None]
        c = black * (1 - t) + rust * t
        grey = (fbm3(p, 2.2, seed + 2) > 0.66) & (p[..., 1] > low)
        c = np.where(grey[..., None], C((96, 92, 88)) * (0.8 + 0.4 * fn)[..., None], c)
        if f.name == 'up':
            ash = fbm3(p, 1.5, seed + 3) > 0.62
            c = np.where(ash[..., None], C((150, 146, 140)) * (0.85 + 0.3 * fn)[..., None], c)
        return opaque(c)
    return m


def plain(color, seed, var=0.1, cell=1.0):
    def m(f):
        n = fbm3(f.pos, cell, seed)
        return opaque(C(color) * (1 - var + 2 * var * n)[..., None])
    return m


def chrome(seed, rust=0.25):
    def m(f):
        p = f.pos
        n = fbm3(p * np.array([1, 0.3, 1]), 0.6, seed)
        c = C((176, 180, 184)) * (0.78 + 0.32 * n)[..., None]
        r = np.clip((fbm3(p, 2.5, seed + 1) - (1 - rust)) * 4, 0, 1)
        c = c * (1 - r[..., None]) + C((118, 64, 34)) * r[..., None]
        return opaque(c)
    return m


def tire(seed, burnt=False):
    def m(f):
        p = f.pos
        n = fbm3(p, 0.6, seed)
        base = C((60, 56, 52)) if burnt else C((34, 34, 36))
        c = base * (0.85 + 0.3 * n)[..., None]
        if f.name in ('up', 'down', 'north', 'south'):
            tread = (np.floor(p[..., 0]) + np.floor(p[..., 1] + p[..., 2])) % 2 == 0
            c = np.where(tread[..., None], c * 0.7, c)
        c = c * (1 - 0.35 * np.clip((fbm3(p, 2.0, seed + 1) - 0.55) * 3, 0, 1))[..., None] + C((70, 60, 46)) * 0.35 * np.clip((fbm3(p, 2.0, seed + 1) - 0.55) * 3, 0, 1)[..., None]
        return opaque(c)
    return m


def rim(seed, cy, cz, rusty=0.3):
    def m(f):
        p = f.pos
        n = fbm3(p, 0.5, seed)
        c = C((150, 152, 154)) * (0.8 + 0.3 * n)[..., None]
        r = np.hypot(p[..., 1] - cy, p[..., 2] - cz)
        c = np.where((r < 1.1)[..., None], C((60, 60, 62)), c)
        bolt = (np.abs(r - 1.9) < 0.5) & (rand2(np.floor(p[..., 1] * 2).astype(int), np.floor(p[..., 2] * 2).astype(int), seed) > 0.6)
        c = np.where(bolt[..., None], C((90, 90, 92)), c)
        t = np.clip((fbm3(p, 1.5, seed + 1) - (1 - rusty)) * 4, 0, 1)
        c = c * (1 - t[..., None]) + C((122, 66, 34)) * t[..., None]
        return opaque(c)
    return m


def glass(kind, seed):
    def m(f):
        H, W = f.pos.shape[:2]
        u, v = f.uu, f.vv
        lu, lv = f.lu, f.lv
        fn = fbm3(f.pos, 0.7, seed)
        c = C((168, 192, 198)) * (0.8 + 0.3 * fn)[..., None]
        a = np.zeros((H, W), bool)
        edge = np.minimum(np.minimum(u, lu - u), np.minimum(v, lv - v))
        if kind == 'cracked':
            rng = np.random.default_rng(seed)
            cu, cv = rng.uniform(0.25, 0.75) * lu, rng.uniform(0.25, 0.7) * lv
            du, dv = u - cu, v - cv
            r = np.hypot(du, dv)
            ang = np.arctan2(dv, du)
            rays = rng.uniform(0, 2 * np.pi, 9)
            for t in rays:
                d = np.abs(np.angle(np.exp(1j * (ang - t)))) * r
                a |= (d < 0.28) & (r < rng.uniform(0.3, 0.6) * min(max(lu, lv), 24))
            for rad in (1.4, 2.8):
                a |= (np.abs(r - rad) < 0.25) & (rand2(np.floor(ang * 3).astype(int), np.zeros_like(f.i), seed) > 0.3)
            a |= r < 0.7
            c = np.where(a[..., None], C((222, 230, 232)), c)
            dust = (fbm3(f.pos, 1.6, seed + 1) > 0.7) & (edge < 3.0)
            a |= dust
            c = np.where(dust[..., None], C((120, 112, 100)), c)
        elif kind == 'shattered':
            depth = 0.6 + 2.6 * fbm3(f.pos, 0.9, seed + 2) ** 2
            a |= edge < depth
            c = np.where((edge < 0.6)[..., None], C((60, 64, 66)), c)
        elif kind == 'dusty':
            dust = fbm3(f.pos, 1.8, seed + 3)
            a |= dust > 0.63
            c = np.where(a[..., None], C((128, 122, 110)) * (0.8 + 0.3 * fn)[..., None], c)
        a |= edge < 0.5
        c = np.where((edge < 0.5)[..., None], C((40, 40, 42)), c)
        return np.concatenate([c, np.where(a, 255.0, 0.0)[..., None]], axis=-1)
    return m


def fabric(color, seed, torn=0.15, blood=0.0):
    def m(f):
        p = f.pos
        n = fbm3(p, 0.5, seed)
        c = C(color) * (0.82 + 0.3 * n)[..., None]
        seam = (np.floor(p[..., 0]) % 4 == 0) & f.side
        c = np.where(seam[..., None], c * 0.8, c)
        stain = np.clip((fbm3(p, 2.5, seed + 1) - 0.6) * 3, 0, 1)
        c = c * (1 - stain[..., None] * 0.35)
        tear = fbm3(p, 1.6, seed + 2) > 1 - torn
        c = np.where(tear[..., None], C((214, 186, 110)) * (0.85 + 0.25 * n)[..., None], c)
        if blood:
            b = np.clip((fbm3(p, 1.8, seed + 3) - (1 - blood)) * 5, 0, 1)
            c = c * (1 - b[..., None] * 0.8) + C((96, 16, 14)) * b[..., None] * 0.8
        return opaque(c)
    return m


def lamp(color, seed, broken=False):
    def m(f):
        n = fbm3(f.pos, 0.4, seed)
        c = C(color) * (0.85 + 0.3 * n)[..., None]
        c = np.where((f.edge == 0)[..., None], c * 0.6, c)
        if broken:
            hole = fbm3(f.pos, 0.8, seed + 1) > 0.5
            c = np.where(hole[..., None], C((30, 30, 32)), c)
        return opaque(c)
    return m


def grille(seed):
    def m(f):
        p = f.pos
        c = C((38, 38, 40)) * (0.85 + 0.25 * fbm3(p, 0.5, seed))[..., None]
        slat = np.floor(p[..., 1] * 1.0) % 2 == 0
        c = np.where(slat[..., None], c * 1.5, c)
        return opaque(c)
    return m


def blocks_mat(seed):
    def m(f):
        p = f.pos
        c = C((128, 126, 120)) * (0.82 + 0.3 * fbm3(p, 0.6, seed))[..., None]
        hole = f.side & (np.abs((p[..., 2] % 4) - 2) < 0.8) & (np.abs((p[..., 1] % 3) - 1.5) < 0.6)
        return opaque(np.where(hole[..., None], C((60, 58, 54)), c))
    return m


def vegetation(seed):
    def m(f):
        p = f.pos
        n = fbm3(p, 0.6, seed)
        c = C((72, 110, 44)) * (0.7 + 0.5 * n)[..., None]
        hole = fbm3(p, 0.9, seed + 1) < 0.42
        a = np.where(hole, 0.0, 255.0)
        return np.concatenate([c, a[..., None]], axis=-1)
    return m


def overgrow(mat, seed, amount=0.4, hang=True):
    def m(f):
        c = opaque(mat(f))
        p = f.pos
        n = fbm3(p, 3.5, seed)
        fn = fbm3(p, 0.6, seed + 1)
        moss = C((76, 104, 46)) * (0.7 + 0.5 * fn)[..., None]
        if f.name == 'up':
            t = np.clip((n - (1 - amount)) * 4, 0, 1)
            c[..., :3] = c[..., :3] * (1 - t[..., None]) + moss * t[..., None]
        elif f.side and hang:
            idx = np.floor(p[..., 0] + p[..., 2]).astype(int)
            zero = np.zeros(p.shape[:2], int)
            col = rand2(idx, zero, seed + 2)
            cluster = fbm3(p * np.array([1, 0, 1]), 6.0, seed + 3)
            length = 2 + rand2(idx, zero + 1, seed + 4) * 12 * amount
            vine = (col > 0.55) & (cluster > 0.62) & (p[..., 1] > f.box.hi[1] - length)
            c[..., :3] = np.where(vine[..., None], moss * 0.85, c[..., :3])
        return c
    return m


class Kit:
    def __init__(self):
        self.boxes = []

    def add(self, lo, hi, mat, rot=None, skip=()):
        b = Box(lo, hi, mat, rot=rot, skip=skip)
        self.boxes.append(b)
        return b

    def wheel(self, x0, x1, cy, cz, r, state, seed, outer, burnt=False):
        if state == 'gone':
            return
        if state != 'rim':
            drop = 1.4 if state == 'flat' else 0.0
            for hz, hy in ((r, 0.6 * r), (0.8 * r, 0.8 * r), (0.6 * r, r)):
                lo_y = max(0.0, cy - drop - hy)
                wide = 1.12 if (state == 'flat' and hy < r * 0.7) else 1.0
                self.add((x0, lo_y, cz - hz * wide), (x1, cy - drop + hy, cz + hz * wide), tire(seed, burnt))
            cy = cy - drop
        rr = r * (0.55 if state != 'rim' else 0.7)
        xo = (x0 - 0.3, x0 + 0.6) if outer < 0 else (x1 - 0.6, x1 + 0.3)
        if state == 'rim':
            xo = (x0 + 0.5, x1 - 0.5)
        self.add((xo[0], cy - rr, cz - rr * 0.6), (xo[1], cy + rr, cz + rr * 0.6), rim(seed + 1, cy, cz, 0.6 if burnt else 0.3))
        self.add((xo[0], cy - rr * 0.6, cz - rr), (xo[1], cy + rr * 0.6, cz + rr), rim(seed + 1, cy, cz, 0.6 if burnt else 0.3))


def car(o):
    k = Kit()
    W = 32
    hatch = o.get('hatch', False)
    L = 45 if hatch else 48
    seed = o['seed']
    burnt = o.get('burnt', False)
    body = o['paint'] if not burnt else charred(seed)
    trim = plain((30, 30, 32), seed + 1) if not burnt else charred(seed + 1)
    bright = chrome(seed + 2) if not burnt else charred(seed + 2)
    interior = plain((44, 44, 46), seed + 3) if not burnt else charred(seed + 3)
    seat = fabric(o.get('seat', (70, 66, 60)), seed + 4, torn=o.get('torn', 0.15), blood=o.get('seat_blood', 0.0)) if not burnt else plain((48, 44, 40), seed + 4, 0.3)
    wheels = o.get('wheels', {})
    front_z, rear_z = 10, L - 10
    for side, (x0, x1, outer) in (('l', (1.5, 5.5, -1)), ('r', (26.5, 30.5, 1))):
        for axle, cz in (('f', front_z), ('r', rear_z)):
            st = wheels.get(axle + side, 'ok' if not burnt else 'rim')
            k.wheel(x0, x1, 5.0, cz, 5.0, st, seed + 10 + len(k.boxes), outer, burnt)
            if st == 'gone':
                k.add((x0 + 0.5, 0, cz - 3), (x0 + 4.5, 3, cz + 3), blocks_mat(seed + 20))
    k.add((4, 3, 2), (28, 6, L - 2), interior)
    gaps = o.get('door_gone', set())
    open_doors = o.get('door_open', set())
    for side, x0, x1 in (('l', 2, 4), ('r', 28, 30)):
        segs = [(1, 4, 3), (4, 16, 10.5), (16, 32 if not hatch else 31, 3), (32 if not hatch else 31, L - 4, 10.5), (L - 4, L - 1, 3)]
        for z0, z1, y0 in segs:
            front_door = z0 == 16
            if front_door:
                door_parts = [(16, 28.5), (28.5, 32 if not hatch else 31)]
                for dz0, dz1 in door_parts:
                    tag = side + ('f' if dz0 == 16 else 'r')
                    if tag in gaps or tag in open_doors:
                        k.add((x0 + (1.5 if side == 'l' else 0), 3, dz0), (x1 - (0 if side == 'l' else 1.5), 6, dz1), body)
                        continue
                    k.add((x0, 3, dz0), (x1, 12.5, dz1), body)
                continue
            k.add((x0, y0, z0), (x1, 12.5, z1), body)
    k.add((4, 6, 1), (28, 12.5, 14), trim)
    crash = o.get('crash', False)
    if crash:
        k.add((3, 12.5, 1), (29, 13, 7), body, rot=('x', 22.5, (16, 12.5, 7)))
        k.add((3, 12.5, 7), (29, 13, 14), body, rot=('x', -22.5, (16, 12.5, 7)))
        k.add((2.5, 3.5, 4), (29.5, 6.5, 5.5), trim, rot=('z', 22.5, (16, 5, 5)))
        k.add((4, 6, 3.5), (28, 11.5, 4), plain((26, 26, 26), seed + 40))
    elif o.get('hood_open'):
        k.add((3, 12.5, 1), (29, 13, 14), body, rot=('x', 45, (16, 12.5, 14)))
        k.add((6, 8, 3), (26, 12.4, 12), plain((58, 56, 54), seed + 41, 0.2))
    else:
        k.add((3, 12.5, 1), (29, 13, 14), body)
    if not crash:
        k.add((2.5, 3.5, 0), (29.5, 6.5, 1.5), trim if not o.get('chrome_bumper') else bright)
        k.add((9, 7, 0.5), (23, 10.5, 1), grille(seed + 5) if not burnt else trim)
        for x0 in (3.5, 23.5):
            k.add((x0, 8, 0.5), (x0 + 5, 11, 1), lamp((226, 222, 196), seed + 6 + int(x0), broken=o.get('lights_broken', False) or burnt))
    k.add((4, 9, 14), (28, 13, 18), interior)
    k.add((4, 12.5, 14), (28, 13.4, 18), trim)
    wx = 7
    for lo, hi in (((wx, 11, 17.5), (wx + 6, 11.8, 18.3)), ((wx, 15.2, 17.5), (wx + 6, 16, 18.3)), ((wx, 11.8, 17.5), (wx + 0.8, 15.2, 18.3)), ((wx + 5.2, 11.8, 17.5), (wx + 6, 15.2, 18.3))):
        k.add(lo, hi, trim)
    if o.get('airbag'):
        k.add((wx + 1, 12, 18.3), (wx + 5, 15, 20), plain((222, 220, 214), seed + 42, 0.06))
    for x0, x1 in ((5, 14), (18, 27)):
        k.add((x0, 6, 21), (x1, 9.5, 27.5), seat)
        k.add((x0, 9.5, 27), (x1, 18, 29), seat)
        k.add((x0 + 2, 18, 27.3), (x1 - 2, 20, 28.7), seat)
    rb = (31, 35.5) if not hatch else (30, 34)
    k.add((5, 6, rb[0]), (27, 9, rb[1]), seat)
    k.add((5, 9, rb[1]), (27, 17, rb[1] + 2), seat)
    glass_kind = o.get('glass', {})
    gl = lambda key, s: glass(glass_kind.get(key, 'cracked'), seed + s)
    if not burnt and glass_kind.get('front') != 'gone':
        k.add((4, 13, 15), (28, 24.3, 15.5), gl('front', 50), rot=('x', 45, (16, 13, 15)))
    for x0 in (3, 27.5):
        k.add((x0, 13, 14.5), (x0 + 1.5, 24.3, 16), body, rot=('x', 45, (16, 13, 15)))
    roof_end = 34 if not hatch else 40.5
    k.add((3, 21, 23), (29, 22.5, roof_end), body)
    if hatch:
        if not burnt and glass_kind.get('back') != 'gone':
            k.add((4, 13, 43.5), (28, 21.66, 44), gl('back', 51), rot=('x', -22.5, (16, 13, 44)))
        for x0 in (3, 27.5):
            k.add((x0, 13, 43.5), (x0 + 1.5, 21.66, 45), body, rot=('x', -22.5, (16, 13, 44)))
        k.add((3, 3, L - 1.5), (29, 13, L - 0.5), body)
        k.add((4, 13, 41), (28, 13.5, 43.5), body)
    else:
        if not burnt and glass_kind.get('back') != 'gone':
            k.add((4, 13, 41.5), (28, 24.3, 42), gl('back', 51), rot=('x', -45, (16, 13, 42)))
        for x0 in (3, 27.5):
            k.add((x0, 13, 41.5), (x0 + 1.5, 24.3, 43), body, rot=('x', -45, (16, 13, 42)))
        k.add((4, 6, 38), (28, 12.5, L - 1), trim)
        k.add((3, 12.5, 39), (29, 13, L - 1), body)
    k.add((2.5, 3.5, L - 1.5), (29.5, 6.5, L), trim if not o.get('chrome_bumper') else bright)
    for x0 in (3, 24):
        k.add((x0, 9, L - 1), (x0 + 5, 11.5, L - 0.5), lamp((178, 28, 24), seed + 7 + x0, broken=burnt or o.get('tail_broken', False)))
    k.add((13, 7, L - 1), (19, 9, L - 0.7), plain((214, 214, 206), seed + 8, 0.08))
    steps = [(13, 15, 17), (15, 17, 19), (17, 19, 21), (19, 21, 23)]
    rsteps = [(13, 15, 41), (15, 17, 39), (17, 19, 37), (19, 21, 35)] if not hatch else [(13, 17, 43.5), (17, 21, 42)]
    for side, gx0, gx1 in (('l', 3, 3.5), ('r', 28.5, 29)):
        k.add((gx0 - 0.3, 12.5, 28.5), (gx1 + 0.3, 21, 29.8), body)
        if burnt:
            continue
        for key, z0, z1, extra in ((side + 'f', 23, 28.5, steps), (side + 'r', 29.8, roof_end, rsteps)):
            if key in gaps or key in open_doors or glass_kind.get(key) == 'gone':
                continue
            k.add((gx0, 13, z0), (gx1, 21, z1), gl(key, 60 + len(k.boxes)))
    for x0, x1 in ((0.5, 2), (30, 31.5)):
        if not burnt:
            k.add((x0, 13, 15.5), (x1, 15, 17), trim)
    for tag in open_doors:
        side, part = tag[0], tag[1]
        x0, x1 = (2, 4) if side == 'l' else (28, 30)
        z0, z1 = (16, 28.5) if part == 'f' else (28.5, 32 if not hatch else 31)
        hinge_x = x0 if side == 'l' else x1
        ang = -45 if side == 'l' else 45
        pivot = (hinge_x, 8, z0)
        k.add((x0, 6, z0), (x1, 12.5, z1), body, rot=('y', ang, pivot))
        if not burnt and glass_kind.get(tag) != 'gone':
            gx = (x0 + 0.5, x0 + 1) if side == 'l' else (x1 - 1, x1 - 0.5)
            k.add((gx[0], 12.5, z0 + 0.5), (gx[1], 19, z1 - 0.5), gl(tag, 70), rot=('y', ang, pivot))
    for extra in o.get('extras', []):
        extra(k)
    return k.boxes


def lightbar(k):
    k.add((6, 22.5, 26), (26, 23.2, 30), plain((30, 30, 32), 901))
    k.add((7, 23.2, 26.5), (15.5, 24.8, 29.5), lamp((196, 36, 34), 902, broken=True))
    k.add((16.5, 23.2, 26.5), (25, 24.8, 29.5), lamp((40, 70, 196), 903))
    k.add((5, 3, -1.5), (27, 4, -0.5), plain((24, 24, 26), 904))
    for x0 in (7, 24):
        k.add((x0, 3, -1.5), (x0 + 1, 10, -0.5), plain((24, 24, 26), 905))
    k.add((7, 8, -1.5), (25, 9, -0.5), plain((24, 24, 26), 906))


def taxi_sign(k):
    k.add((11, 22.5, 26), (21, 27, 29), plain((226, 214, 120), 911, 0.05))
    k.add((11.2, 22.8, 25.8), (20.8, 26.8, 29.2), sign_text('TAXI', 912))


def sign_text(text, seed):
    def m(f):
        c = opaque(C((236, 226, 140)) * (0.9 + 0.15 * fbm3(f.pos, 0.5, seed))[..., None])
        for face in ('north', 'south'):
            t = text_mask(f, text, (face,), 16, 26.5, 0.5)
            c[..., :3] = np.where(t[..., None], C((30, 30, 30)), c[..., :3])
        return c
    return m


def grass_tufts(k, spots, seed):
    for i, (x, y, z) in enumerate(spots):
        for a in (45, -45):
            k.add((x - 3, y, z), (x + 3, y + 4, z), vegetation(seed + i), rot=('y', a, (x, y, z)), skip=())


def police_decal(f, c):
    z = f.pos[..., 2]
    y = f.pos[..., 1]
    white = (z > 15) & (z < 33)
    if f.name == 'up':
        white = (z > 20) & (z < 36)
    black = ~white
    c[..., :3] = np.where(black[..., None], c[..., :3] * 0.14 + 6, c[..., :3])
    t = text_mask(f, 'POLICE', ('east', 'west'), 23.0, 11.0, 0.55)
    c[..., :3] = np.where(t[..., None], C((28, 40, 80)), c[..., :3])
    return c


def taxi_decal(f, c):
    if f.side:
        y = f.pos[..., 1]
        band = (y > 8.5) & (y < 10.5)
        chk = (np.floor(f.pos[..., 2]) + np.floor(y - 8.5)) % 2 == 0
        c[..., :3] = np.where((band & chk)[..., None], C((24, 24, 24)), c[..., :3])
        c[..., :3] = np.where((band & ~chk)[..., None], C((220, 220, 214)), c[..., :3])
    return c


def blood_decal(seed, amount=0.25):
    def fn(f, c):
        n = fbm3(f.pos, 2.0, seed)
        drip = rand2(np.floor(f.pos[..., 0] + f.pos[..., 2]).astype(int), np.zeros(f.pos.shape[:2], int), seed + 1) > 0.8
        t = np.clip((n - (1 - amount)) * 5, 0, 1)
        if f.side:
            t = np.maximum(t, (drip & (n > 1 - amount * 1.8)).astype(float) * 0.9)
        c[..., :3] = c[..., :3] * (1 - t[..., None] * 0.85) + C((92, 14, 12)) * t[..., None] * 0.85
        return c
    return fn


def bullets(seed, density=0.012):
    def fn(f, c):
        cell = np.floor(f.pos / 2.0).astype(int)
        h = rand2(cell[..., 0] * 31 + cell[..., 2], cell[..., 1], seed)
        hit = (h > 1 - density) & f.side
        c[..., :3] = np.where(hit[..., None], C((20, 20, 20)), c[..., :3])
        return c
    return fn


def chain(*fns):
    def fn(f, c):
        for g in fns:
            c = g(f, c)
        return c
    return fn


VEHICLES = {}


def vehicle(name, size, storage=True):
    def deco(fn):
        VEHICLES[name] = (fn, size, storage)
        return fn
    return deco


@vehicle('sedan_blue', (2, 2, 3))
def sedan_blue():
    return car({'seed': 1100, 'paint': paint((52, 84, 140), 1101, rust=0.14), 'chrome_bumper': True,
                'glass': {'front': 'cracked', 'back': 'shattered', 'lf': 'dusty', 'lr': 'shattered', 'rf': 'gone', 'rr': 'dusty'},
                'wheels': {'fl': 'flat', 'rr': 'flat'}})


@vehicle('sedan_burnt', (2, 2, 3))
def sedan_burnt():
    return car({'seed': 1200, 'paint': None, 'burnt': True, 'glass': {}, 'wheels': {}})


@vehicle('sedan_crashed', (2, 2, 3))
def sedan_crashed():
    return car({'seed': 1300, 'paint': paint((150, 34, 30), 1301, rust=0.08, decal=blood_decal(1302, 0.12)), 'crash': True, 'airbag': True,
                'glass': {'front': 'cracked', 'back': 'cracked', 'lf': 'gone', 'rf': 'shattered', 'lr': 'dusty', 'rr': 'dusty'},
                'door_open': {'lf'}, 'seat_blood': 0.3, 'wheels': {'fr': 'flat'}})


@vehicle('police_car', (2, 2, 3))
def police_car():
    return car({'seed': 1400, 'paint': paint((226, 226, 222), 1401, rust=0.05, decal=chain(police_decal, bullets(1402), blood_decal(1403, 0.1))),
                'glass': {'front': 'cracked', 'back': 'shattered', 'lf': 'shattered', 'rf': 'gone', 'lr': 'cracked', 'rr': 'shattered'},
                'door_open': {'rf'}, 'extras': [lightbar], 'seat': (40, 40, 42), 'lights_broken': True})


@vehicle('taxi', (2, 2, 3))
def taxi():
    return car({'seed': 1500, 'paint': paint((222, 178, 30), 1501, rust=0.1, decal=taxi_decal), 'chrome_bumper': True,
                'glass': {'front': 'dusty', 'back': 'gone', 'lf': 'cracked', 'rf': 'cracked', 'lr': 'gone', 'rr': 'shattered'},
                'extras': [taxi_sign], 'wheels': {'rl': 'flat'}, 'tail_broken': True})


@vehicle('hatchback_stripped', (2, 2, 3))
def hatchback_stripped():
    return car({'seed': 1600, 'hatch': True, 'paint': paint((70, 118, 72), 1601, rust=0.2), 'hood_open': True,
                'glass': {'front': 'shattered', 'back': 'gone', 'lf': 'gone', 'rf': 'dusty', 'rr': 'gone'},
                'door_gone': {'lr'}, 'wheels': {'fl': 'gone', 'fr': 'gone', 'rl': 'gone', 'rr': 'gone'}, 'torn': 0.4})


@vehicle('hatchback_overgrown', (2, 2, 3))
def hatchback_overgrown():
    base = paint((168, 160, 146), 1701, rust=0.38, dirt=0.6)
    return car({'seed': 1700, 'hatch': True, 'paint': overgrow(base, 1702, 0.55),
                'glass': {'front': 'dusty', 'back': 'dusty', 'lf': 'dusty', 'rf': 'shattered', 'lr': 'dusty', 'rr': 'dusty'},
                'wheels': {'fl': 'flat', 'fr': 'flat', 'rl': 'flat', 'rr': 'flat'}, 'torn': 0.3,
                'extras': [lambda k: grass_tufts(k, [(10, 22.5, 30), (22, 22.5, 26), (8, 13, 6), (24, 13, 10)], 1703)]})



def suv(o):
    k = Kit()
    seed = o['seed']
    burnt = o.get('burnt', False)
    body = o['paint'] if not burnt else charred(seed, 16)
    trim = plain((30, 30, 32), seed + 1) if not burnt else charred(seed + 1)
    interior = plain((40, 40, 42), seed + 3) if not burnt else charred(seed + 3)
    seat = fabric(o.get('seat', (58, 54, 50)), seed + 4, torn=o.get('torn', 0.2), blood=o.get('seat_blood', 0.0)) if not burnt else plain((48, 44, 40), seed + 4, 0.3)
    glass_kind = o.get('glass', {})
    gl = lambda key, s: glass(glass_kind.get(key, 'cracked'), seed + s)
    jeep = o.get('jeep', False)
    L = 58 if jeep else 63
    fz, rz = 12, L - 12
    wheels = o.get('wheels', {})
    for side, (x0, x1, outer) in (('l', (0.5, 5.5, -1)), ('r', (26.5, 31.5, 1))):
        for axle, cz in (('f', fz), ('r', rz)):
            st = wheels.get(axle + side, 'ok' if not burnt else 'rim')
            k.wheel(x0, x1, 6.0, cz, 6.0, st, seed + 10 + len(k.boxes), outer, burnt)
    k.add((3.5, 4, 2), (28.5, 7.5, L - 1), interior)
    gaps = o.get('door_gone', set())
    for side, x0, x1 in (('l', 1.5, 3.5), ('r', 28.5, 30.5)):
        for z0, z1, y0 in ((1, 5, 4), (5, 19, 13), (19, rz - 7, 4), (rz - 7, rz + 7, 13), (rz + 7, L - 0.5, 4)):
            if z0 == 19:
                mid = 19 + (rz - 7 - 19) / 2
                for dz0, dz1, tag in ((19, mid, side + 'f'), (mid, rz - 7, side + 'r')):
                    if tag in gaps:
                        k.add((x0, 4, dz0), (x1, 7.5, dz1), body)
                    else:
                        k.add((x0, 4, dz0), (x1, 16, dz1), body)
                continue
            k.add((x0, y0, z0), (x1, 16, z1), body)
    k.add((3.5, 7.5, 1), (28.5, 16, 18), trim)
    if o.get('hood_open'):
        k.add((2, 16, 1), (30, 16.6, 18), body, rot=('x', 45, (16, 16, 18)))
    else:
        k.add((2, 16, 1), (30, 16.6, 18), body)
    k.add((1.5, 3.5, -0.5), (30.5, 8, 1.5), trim)
    k.add((7, 9, 0.5), (25, 15, 1), grille(seed + 5) if not burnt else trim)
    for x0 in (2.5, 25):
        k.add((x0, 10, 0.5), (x0 + 4.5, 14.5, 1), lamp((226, 222, 196), seed + 6, broken=burnt or o.get('lights_broken', False)))
    k.add((3.5, 11, 18), (28.5, 17, 22), interior)
    k.add((6, 13, 21.5), (13, 18.5, 22.5), trim)
    for x0, x1 in ((4.5, 14), (18, 27.5)):
        k.add((x0, 7.5, 25), (x1, 11, 31), seat)
        k.add((x0, 11, 31), (x1, 21, 33), seat)
    k.add((4.5, 7.5, 37), (27.5, 11, 42), seat)
    k.add((4.5, 11, 42), (27.5, 20, 44), seat)
    if jeep:
        k.add((1.5, 16, 18), (30.5, 16.6, 19.5), trim)
        if not burnt and glass_kind.get('front') != 'gone':
            k.add((3, 16.6, 18.2), (29, 25.5, 18.8), gl('front', 50), rot=('x', 22.5, (16, 16.6, 18.5)))
        k.add((2, 16.6, 18), (30, 26, 19), trim, rot=('x', 22.5, (16, 16.6, 18.5)), skip=('north', 'south'))
        for x0 in (2, 28.5):
            k.add((x0, 16, 33.5), (x0 + 1.5, 28, 35), trim)
            k.add((x0, 26.5, 22), (x0 + 1.5, 28, 35), trim)
        k.add((2, 26.5, 33.5), (30, 28, 35), trim)
        if o.get('soft_top'):
            k.add((2, 28, 22), (30, 28.6, 52), fabric((92, 88, 62), seed + 80, torn=0.04))
            k.add((2, 16, 51.5), (30, 28, 52), fabric((92, 88, 62), seed + 81, torn=0.06))
        k.add((3.5, 7.5, L - 1), (28.5, 16, L), body)
        k.add((7, 6, L), (25, 18, L + 2.5), tire(seed + 82, burnt))
        k.add((11, 9, L + 2.5), (21, 15, L + 3), rim(seed + 83, 12, L + 2.75))
    else:
        if not burnt and glass_kind.get('front') != 'gone':
            k.add((3.5, 16.6, 18), (28.5, 29.0, 18.5), gl('front', 50), rot=('x', 22.5, (16, 16.6, 18)))
        for x0 in (2, 28.5):
            k.add((x0, 16.6, 17.5), (x0 + 1.5, 29.0, 19), body, rot=('x', 22.5, (16, 16.6, 18)))
        k.add((2, 27.5, 22.5), (30, 29, 60), body)
        for x0 in (4, 26.5):
            k.add((x0, 29, 26), (x0 + 1.5, 30, 58), plain((26, 26, 28), seed + 84))
        k.add((2, 16, L - 1.5), (30, 27.5, L - 0.5), body)
        if not burnt and glass_kind.get('back') != 'gone':
            k.add((4, 17, L - 1.7), (28, 26.5, L - 1.4), gl('back', 51))
        for gx0, gx1, side in ((2, 2.5, 'l'), (29.5, 30, 'r')):
            for z0, z1 in ((22.5, 33), (34.5, 46), (47.5, L - 2)):
                k.add((gx0 - 0.3, 16, z1), (gx1 + 0.3, 27.5, z1 + 1.5), body)
            if burnt:
                continue
            for key, z0, z1 in ((side + 'f', 20, 33), (side + 'r', 34.5, 46), (side + 'q', 47.5, L - 2)):
                if key in gaps or glass_kind.get(key) == 'gone':
                    continue
                k.add((gx0, 16.5, z0 if key[-1] != 'f' else 22.5), (gx1, 27.5, z1), gl(key, 60 + len(k.boxes)))
        for x0 in (2.5, 25.5):
            k.add((x0, 11, L - 0.5), (x0 + 4, 15, L), lamp((178, 28, 24), seed + 7, broken=burnt))
    k.add((1.5, 3.5, L - 0.5), (30.5, 7.5, L + 0.5), trim)
    for x0, x1 in ((-0.5, 1.5), (30.5, 32.5)):
        if not burnt:
            k.add((x0, 16.5, 19), (x1, 19, 21), trim)
    for extra in o.get('extras', []):
        extra(k)
    return k.boxes


class Flipped:
    def __init__(self, f, width, height):
        self._f = f
        self.pos = f.pos * np.array([-1, -1, 1]) + np.array([width, height, 0])
        self.name = {'up': 'down', 'down': 'up', 'east': 'west', 'west': 'east'}.get(f.name, f.name)

    def __getattr__(self, item):
        return getattr(self._f, item)

    @property
    def side(self):
        return self.name in ('north', 'south', 'east', 'west')


def flip(boxes, width, height):
    out = []
    for b in boxes:
        lo = (width - b.hi[0], height - b.hi[1], b.lo[2])
        hi = (width - b.lo[0], height - b.lo[1], b.hi[2])
        rot = None
        if b.rot:
            axis, ang, o = b.rot
            rot = (axis, ang if axis == 'z' else -ang, (width - o[0], height - o[1], o[2]))
        mat = b.mat
        nb = Box(lo, hi, (lambda f, mat=mat: mat(Flipped(f, width, height))), rot=rot,
                 skip={{'up': 'down', 'down': 'up', 'east': 'west', 'west': 'east'}.get(x, x) for x in b.skip})
        out.append(nb)
    return out


def van(o):
    k = Kit()
    seed = o['seed']
    body = o['paint']
    trim = plain((30, 30, 32), seed + 1)
    interior = plain((44, 44, 46), seed + 3)
    seat = fabric((52, 56, 66), seed + 4, torn=0.2)
    glass_kind = o.get('glass', {})
    gl = lambda key, s: glass(glass_kind.get(key, 'cracked'), seed + s)
    L = 79
    for side, (x0, x1, outer) in (('l', (0.5, 5.5, -1)), ('r', (26.5, 31.5, 1))):
        for cz in (13, 64):
            k.wheel(x0, x1, 6.5, cz, 6.5, o.get('wheels', {}).get(side + str(cz), 'ok'), seed + 10 + len(k.boxes), outer)
    k.add((3.5, 4.5, 2), (28.5, 8, L - 1), interior)
    for x0, x1 in ((2, 4), (28, 30)):
        for z0, z1, y0 in ((1, 5.5, 4.5), (5.5, 20.5, 14), (20.5, 24, 4.5)):
            k.add((x0, y0, z0), (x1, 17, z1), body)
    k.add((3.5, 8, 1), (28.5, 17, 12), trim)
    k.add((2.5, 17, 1), (29.5, 17.6, 12), body)
    k.add((2, 4, -0.5), (30, 8.5, 1.5), trim)
    k.add((8, 10, 0.5), (24, 15.5, 1), grille(seed + 5))
    for x0 in (3, 24.5):
        k.add((x0, 11, 0.5), (x0 + 4.5, 15.5, 1), lamp((226, 222, 196), seed + 6, broken=True))
    if glass_kind.get('front') != 'gone':
        k.add((3.5, 17.6, 12), (28.5, 30.5, 12.5), gl('front', 50), rot=('x', 22.5, (16, 17.6, 12)))
    for x0 in (2, 28.5):
        k.add((x0, 17.6, 11.5), (x0 + 1.5, 30.5, 13), body, rot=('x', 22.5, (16, 17.6, 12)))
    k.add((2, 29.5, 16.5), (30, 31, 23), body)
    k.add((3.5, 12, 12), (28.5, 18, 16), interior)
    k.add((6, 14, 15.5), (12, 20, 16.5), trim)
    for x0, x1 in ((4.5, 14), (18, 27.5)):
        k.add((x0, 8, 17), (x1, 12, 21), seat)
        k.add((x0, 12, 21), (x1, 24, 22.5), seat)
    for gx0, gx1, side in ((2, 2.5, 'l'), (29.5, 30, 'r')):
        if glass_kind.get(side) != 'gone':
            k.add((gx0, 17.5, 17), (gx1, 29.5, 22), gl(side, 52))
            k.add((gx0, 17.5, 14), (gx1, 22, 17), gl(side, 53))
    k.add((1, 4.5, 23), (31, 42, 24), body)
    k.add((1, 4.5, 24), (2.5, 42, L), body)
    k.add((29.5, 4.5, 24), (31, 42, L), body)
    k.add((1, 40.5, 24), (31, 42, L), body)
    k.add((2.5, 8, 24), (29.5, 9, L), plain((60, 62, 66), seed + 20))
    k.add((10, 8, 30), (24, 12, 60), plain((214, 210, 200), seed + 21, 0.08))
    k.add((10, 12, 30), (24, 13, 60), fabric((190, 70, 50), seed + 22, torn=0.1, blood=0.4))
    k.add((1, 4.5, L), (16, 40.5, L + 1), body)
    k.add((16, 4.5, L), (31, 40.5, L + 1), body, rot=('y', -45, (31, 20, L + 1)))
    if glass_kind.get('rear') != 'gone':
        k.add((4, 26, L + 1), (13, 37, L + 1.3), gl('rear', 54))
    for x0 in (2, 26):
        k.add((x0, 12, L + 1), (x0 + 4, 17, L + 1.4), lamp((178, 28, 24), seed + 7, broken=True))
    k.add((1, 3.5, L + 1), (31, 6, L + 2.5), trim)
    for x0, x1 in ((0.5, 2), (30, 31.5)):
        k.add((x0, 18, 13), (x1, 23, 15), trim)
    for z0, z1 in ((24.5, 27.5), (L - 3, L)):
        for x0, x1 in ((1.5, 5.5), (26.5, 30.5)):
            k.add((x0, 42, z0), (x1, 43.5, z1), lamp((196, 36, 34) if x0 < 10 else (40, 70, 196), seed + 30, broken=x0 > 10))
    k.add((10, 31, 18), (22, 32.5, 21), lamp((196, 36, 34), seed + 31))
    for extra in o.get('extras', []):
        extra(k)
    return k.boxes


def truck_decal(f, c):
    y = f.pos[..., 1]
    z = f.pos[..., 2]
    if f.name in ('east', 'west'):
        c[..., :3] = np.where(((y > 21) & (y < 22.5))[..., None], C((214, 210, 200)), c[..., :3])
        seam = (np.abs(z - 17) < 0.3) & (y > 15) & (y < 41)
        c[..., :3] = np.where(seam[..., None], c[..., :3] * 0.45, c[..., :3])
        handle = (z > 14.5) & (z < 16.5) & (y > 25) & (y < 26)
        c[..., :3] = np.where(handle[..., None], C((150, 150, 150)), c[..., :3])
    if f.name == 'north':
        c[..., :3] = np.where(((y > 21) & (y < 22.5))[..., None], C((214, 210, 200)), c[..., :3])
    return c


def ambulance_decal(f, c):
    y = f.pos[..., 1]
    z = f.pos[..., 2]
    if f.side:
        band = (y > 18) & (y < 22) & ((z > 24) | (f.name in ('north', 'south')))
        c[..., :3] = np.where(band[..., None], C((200, 40, 34)), c[..., :3])
        stripe = (y > 15) & (y < 17)
        c[..., :3] = np.where(stripe[..., None], C((230, 120, 30)), c[..., :3])
        t = text_mask(f, 'AMBULANCE', ('east', 'west'), 51, 31, 0.55)
        c[..., :3] = np.where(t[..., None], C((200, 40, 34)), c[..., :3])
    return c


def truck(o):
    k = Kit()
    seed = o['seed']
    body = o['paint']
    trim = plain((30, 30, 32), seed + 1)
    frame = plain((40, 40, 42), seed + 2, 0.15)
    steel = chrome(seed + 3, 0.35)
    interior = plain((44, 44, 46), seed + 4)
    seat = fabric((70, 54, 44), seed + 5, torn=0.3)
    glass_kind = o.get('glass', {})
    gl = lambda key, s: glass(glass_kind.get(key, 'cracked'), seed + s)
    for x0, x1, outer in ((3, 10, -1), (38, 45, 1)):
        k.wheel(x0, x1, 8, 14, 8, 'ok', seed + 10 + int(x0), outer)
        for xa, xb in ((x0, x0 + 3.4), (x0 + 3.6, x1)):
            k.wheel(xa, xb, 8, 50, 8, 'flat' if (x0 == 38 and xa > x0) else 'ok', seed + 20 + int(xa), outer)
    k.add((13, 8, 2), (35, 13, 64), frame)
    for x0 in (13, 31):
        k.add((x0, 8, 2), (x0 + 4, 13, 64), frame)
    k.add((12, 13, 44), (36, 15, 58), steel)
    k.add((20, 15, 50), (28, 15.5, 54), trim)
    k.add((3, 11, 30), (11, 19, 42), steel)
    k.add((37, 11, 32), (45, 18, 40), plain((60, 62, 64), seed + 30))
    k.add((40, 14, 27), (42.5, 47, 29.5), steel)
    k.add((3, 4, 58), (10, 14, 58.6), trim)
    k.add((38, 4, 58), (45, 14, 58.6), trim)
    k.add((4, 14, 2), (44, 46, 28), body)
    k.add((5, 14, 1), (43, 19, 2), grille(seed + 6))
    k.add((3, 6, -0.5), (45, 13, 2), steel)
    for x0 in (5, 36):
        k.add((x0, 15, 0.5), (x0 + 7, 19, 1.2), lamp((226, 222, 196), seed + 7, broken=True))
    k.add((6, 20, 0.5), (42, 27, 1), body)
    if glass_kind.get('front') != 'gone':
        k.add((6, 27, 1.2), (42, 41, 1.7), gl('front', 50))
    k.add((4, 41, 1), (44, 45, 2), body)
    for x0, x1 in ((3.5, 4.2), (43.8, 44.5)):
        if glass_kind.get('side') != 'gone':
            k.add((x0, 28, 4), (x1, 40, 14), gl('side', 51))
    k.add((-1, 26, 4), (4, 27, 5), trim)
    k.add((-2, 24, 3), (-0.5, 36, 6), steel)
    k.add((44, 26, 4), (49, 27, 5), trim)
    k.add((48.5, 24, 3), (50, 36, 6), steel)
    for y0 in (8, 14):
        k.add((1, y0, 22), (4, y0 + 1, 27), steel)
    k.add((2, 4, 26), (4, 30, 27), steel)
    k.add((44, 30, 6), (44.4, 40, 14), plain((24, 24, 26), seed + 31))
    k.add((6, 46, 6), (42, 48, 24), body)
    k.add((10, 30, 3), (16, 31, 5), trim)
    for extra in o.get('extras', []):
        extra(k)
    return k.boxes


def bus(o):
    k = Kit()
    seed = o['seed']
    kind = o['kind']
    burnt = o.get('burnt', False)
    body = o['paint'] if not burnt else charred(seed, 20)
    trim = plain((32, 32, 34), seed + 1) if not burnt else charred(seed + 1)
    floor = plain((62, 64, 66), seed + 2, 0.15) if not burnt else charred(seed + 2)
    seat = fabric(o.get('seat', (50, 64, 110)), seed + 3, torn=0.25) if not burnt else charred(seed + 3)
    frame = plain((70, 72, 74), seed + 4, 0.2) if not burnt else charred(seed + 4)
    glass_kind = o.get('glass', {})
    rng = np.random.default_rng(seed)
    L = 160
    school = kind == 'school'
    front = 20 if school else 1
    fz, rzz = (12, 124) if school else (26, 124)
    for x0, x1, outer in ((2, 7.5, -1), (40.5, 46, 1)):
        for cz in (fz, rzz):
            st = 'rim' if burnt else o.get('wheels', {}).get(('l' if outer < 0 else 'r') + str(cz), 'ok')
            k.wheel(x0, x1, 7.5, cz, 7.5, st, seed + 10 + len(k.boxes), outer, burnt)
    k.add((4.5, 4, front), (43.5, 8, L - 1), floor)
    doors = [(front + 3, front + 17)] if not school else [(front + 2, front + 15)]
    if kind == 'city':
        doors.append((86, 102))
    arches = [(fz - 9.5, fz + 9.5), (rzz - 9.5, rzz + 9.5)]

    def wall(x0, x1, side):
        zs = sorted(set([front, L] + [z for a in arches for z in a] + ([z for d in doors for z in d] if side == 'r' else [])))
        for z0, z1 in zip(zs, zs[1:]):
            mid = (z0 + z1) / 2
            in_door = side == 'r' and any(a <= mid <= b for a, b in doors)
            if in_door:
                continue
            in_arch = any(a <= mid <= b for a, b in arches)
            k.add((x0, 16 if in_arch else 4, z0), (x1, 22, z1), body)
        zs = sorted(set([front, L] + ([z for d in doors for z in d] if side == 'r' else [])))
        for z0, z1 in zip(zs, zs[1:]):
            mid = (z0 + z1) / 2
            if side == 'r' and any(a <= mid <= b for a, b in doors):
                k.add((x0, 38, z0), (x1, 44, z1), body)
                continue
            k.add((x0, 38, z0), (x1, 44, z1), body)
            p = z0
            while p < z1 - 1:
                k.add((x0, 22, p), (x1, 38, min(p + 2, z1)), frame if not o.get('paint_pillars') else body)
                q = min(p + 16, z1)
                if q - (p + 2) > 0.5 and not burnt:
                    key = side + str(int(p))
                    gk = glass_kind.get(key, glass_kind.get('side', ['dusty', 'cracked', 'dusty'][int(rng.integers(3))]))
                    if rng.random() < o.get('broken', 0.3):
                        gk = 'shattered' if rng.random() < 0.6 else 'gone'
                    if gk != 'gone':
                        gx = (x0 + 0.5, x0 + 1) if side == 'l' else (x1 - 1, x1 - 0.5)
                        g = k.add((gx[0], 22, p + 2), (gx[1], 38, q), glass(gk, seed + 100 + int(p) + (0 if side == 'l' else 500)))
                    if kind == 'prison':
                        for b in np.arange(p + 4, q - 1, 3):
                            k.add(((x0 - 0.4) if side == 'l' else x1 - 0.2, 22, b), ((x0 + 0.2) if side == 'l' else x1 + 0.4, 38, b + 0.6), frame)
                        for yb in (26, 30, 34):
                            k.add(((x0 - 0.4) if side == 'l' else x1 - 0.2, yb, p + 2), ((x0 + 0.2) if side == 'l' else x1 + 0.4, yb + 0.6, q), frame)
                p = q
            k.add((x0, 22, z1 - 1), (x1, 38, z1), frame)

    wall(3, 4.5, 'l')
    wall(43.5, 45, 'r')
    k.add((3, 44, front), (45, 46, L), body)
    if o.get('roof_vents', True) and not burnt:
        for z0 in (50, 110):
            k.add((14, 46, z0), (34, 47, z0 + 12), plain((150, 150, 150), seed + 5, 0.15))
    for d0, d1 in doors:
        k.add((43.5, 4, d0), (45, 8, d1), trim)
        k.add((44, 8, d0), (45, 38, d0 + 1), frame)
        k.add((44, 8, d1 - 1), (45, 38, d1), frame)
        if not burnt:
            k.add((44.2, 9, d0 + 1), (44.6, 37, d0 + 4), glass('cracked', seed + 300 + d0), rot=('y', 22.5, (44.4, 20, d0 + 1)))
            k.add((44.2, 9, d1 - 4), (44.6, 37, d1 - 1), glass('shattered', seed + 301 + d0), rot=('y', -22.5, (44.4, 20, d1 - 1)))
    k.add((3, 4, L - 1.5), (45, 44, L), body)
    k.add((3, 3, L), (45, 7, L + 1.5), trim)
    for x0 in (5, 39):
        k.add((x0, 10, L), (x0 + 4, 16, L + 0.5), lamp((178, 28, 24), seed + 6, broken=burnt))
    if not burnt and glass_kind.get('rear') != 'gone':
        k.add((7, 28, L - 1.8), (41, 40, L - 1.5), glass(glass_kind.get('rear', 'dusty'), seed + 7))
    if school:
        k.add((9, 4, 1), (39, 26, front), body)
        k.add((9.5, 26, 1), (38.5, 27, front), body)
        k.add((8, 4, -0.5), (40, 8, 1), trim)
        k.add((14, 12, 0.5), (34, 22, 1), grille(seed + 8) if not burnt else trim)
        for x0 in (10, 33.5):
            k.add((x0, 18, 0.5), (x0 + 4.5, 22, 1), lamp((226, 222, 196), seed + 9, broken=True))
        for x0, x1 in ((3, 9), (39, 45)):
            k.add((x0, 14, 3), (x1, 16, front), body)
        k.add((3, 4, front - 0.5), (45, 26, front + 0.5), body)
        k.add((3, 38, front - 0.5), (45, 44, front + 0.5), body)
        k.add((3, 26, front - 0.5), (4.5, 38, front + 0.5), frame)
        k.add((43.5, 26, front - 0.5), (45, 38, front + 0.5), frame)
        k.add((23, 26, front - 0.5), (25, 38, front + 0.5), frame)
        if not burnt:
            k.add((4.5, 26, front), (23, 38, front + 0.4), glass(glass_kind.get('front', 'cracked'), seed + 11))
            k.add((25, 26, front), (43.5, 38, front + 0.4), glass(glass_kind.get('front2', 'shattered'), seed + 12))
            k.add((0, 20, front + 26), (3, 26, front + 32), sign_plate(seed + 13), rot=('y', -45, (3, 23, front + 26)))
    else:
        k.add((3, 4, front), (45, 20, front + 1.5), body)
        k.add((3, 2.5, -0.5), (45, 7, 1.5), trim)
        for x0 in (5, 38):
            k.add((x0, 9, 0.5), (x0 + 5, 13, 1), lamp((226, 222, 196), seed + 9, broken=True))
        k.add((3, 38, front), (45, 44, front + 1.5), body)
        k.add((8, 39.5, front - 0.2), (40, 43, front), dest_sign(o.get('route', '34'), seed + 14))
        k.add((3, 20, front), (4.5, 38, front + 1.5), frame)
        k.add((43.5, 20, front), (45, 38, front + 1.5), frame)
        k.add((23, 20, front), (25, 38, front + 1.5), frame)
        if not burnt:
            k.add((4.5, 20, front + 0.5), (23, 38, front + 1), glass(glass_kind.get('front', 'cracked'), seed + 11))
            k.add((25, 20, front + 0.5), (43.5, 38, front + 1), glass(glass_kind.get('front2', 'cracked'), seed + 12))
        for x0, x1 in ((0, 3), (45, 48)):
            k.add((x0, 34, 2), (x1, 35, 3), trim)
            k.add((x0 if x0 == 0 else x1 - 1.5, 24, 2), (x0 + 1.5 if x0 == 0 else x1, 34, 4), trim)
    dz = front + 2
    k.add((4.5, 8, dz), (20, 16, dz + 6), trim)
    k.add((8, 14, dz + 6), (14, 15, dz + 9), trim, rot=('x', 45, (11, 14.5, dz + 7.5)))
    k.add((6, 8, dz + 10), (15, 12, dz + 16), seat)
    k.add((6, 12, dz + 16), (15, 22, dz + 18), seat)
    if kind == 'prison':
        cz = front + 24
        for x in np.arange(5, 43, 2.5):
            if 20 <= x <= 28:
                continue
            k.add((x, 8, cz), (x + 0.6, 44, cz + 0.6), frame)
        for y in (14, 22, 30, 38):
            k.add((4.5, y, cz), (20, y + 0.6, cz + 0.6), frame)
            k.add((28, y, cz), (43.5, y + 0.6, cz + 0.6), frame)
        k.add((20, 8, cz), (28, 44, cz + 0.6), frame, rot=('y', 45, (28, 20, cz)))
    rows = np.arange(front + 30 if not school else front + 22, L - 14, 11)
    for z in rows:
        for x0, x1 in ((5, 19), (29, 43)):
            if kind == 'city' and x0 == 29 and 84 <= z <= 104:
                continue
            k.add((x0, 8, z), (x1, 12, z + 6), seat)
            k.add((x0, 12, z + 6), (x1, 21, z + 8), seat)
            k.add((x0 + 1, 12, z + 3), (x0 + 2, 13, z + 7), frame)
    if kind == 'city':
        k.add((20, 8, 60), (21, 44, 61), frame)
        k.add((27, 8, 112), (28, 44, 113), frame)
        for x in (8, 40):
            k.add((x, 42, front + 20), (x + 1, 43, L - 10), frame)
    for extra in o.get('extras', []):
        extra(k)
    return k.boxes


def sign_plate(seed):
    def m(f):
        n = fbm3(f.pos, 0.6, seed)
        c = opaque(C((186, 30, 26)) * (0.85 + 0.25 * n)[..., None])
        return c
    return m


def dest_sign(text, seed):
    def m(f):
        c = opaque(C((20, 20, 22)) * (0.9 + 0.2 * fbm3(f.pos, 0.5, seed))[..., None])
        t = text_mask(f, text, ('north',), 24, 42.5, 0.4)
        c[..., :3] = np.where(t[..., None], C((236, 160, 40)), c[..., :3])
        return c
    return m


def school_decal(f, c):
    y = f.pos[..., 1]
    if f.side:
        for y0 in (17, 21.5):
            band = (y > y0) & (y < y0 + 1)
            c[..., :3] = np.where(band[..., None], C((26, 26, 26)), c[..., :3])
        t = text_mask(f, 'SCHOOL BUS', ('east', 'west', 'north'), 80 if f.name != 'north' else 24, 42.5, 0.5)
        c[..., :3] = np.where(t[..., None], C((24, 24, 24)), c[..., :3])
    return c


def city_decal(f, c):
    y = f.pos[..., 1]
    if f.side:
        band = (y > 14) & (y < 18)
        c[..., :3] = np.where(band[..., None], C((36, 76, 150)), c[..., :3])
        band2 = (y > 18.5) & (y < 20)
        c[..., :3] = np.where(band2[..., None], C((190, 44, 40)), c[..., :3])
    return c


def prison_decal(f, c):
    y = f.pos[..., 1]
    if f.side:
        band = (y > 12) & (y < 19)
        c[..., :3] = np.where(band[..., None], C((30, 52, 96)), c[..., :3])
        t = text_mask(f, 'PRISON', ('east', 'west'), 80, 18.2, 0.85)
        c[..., :3] = np.where(t[..., None], C((230, 230, 226)), c[..., :3])
    return c


def graffiti(seed):
    def fn(f, c):
        if not f.side:
            return c
        n = fbm3(f.pos * np.array([1, 1.6, 1]), 3.0, seed)
        mask = (np.abs(n - 0.55) < 0.025) & (f.pos[..., 1] < 22)
        col = [(200, 50, 160), (60, 170, 70), (240, 200, 40)][seed % 3]
        c[..., :3] = np.where(mask[..., None], C(col), c[..., :3])
        return c
    return fn


@vehicle('suv_black', (2, 2, 4))
def suv_black():
    return suv({'seed': 2100, 'paint': paint((34, 36, 40), 2101, rust=0.08, chip=0.008, decal=bullets(2102, 0.02)),
                'glass': {'front': 'cracked', 'back': 'shattered', 'lf': 'gone', 'rf': 'cracked', 'lr': 'shattered', 'rr': 'dusty', 'lq': 'dusty', 'rq': 'gone'},
                'wheels': {'fr': 'flat'}, 'lights_broken': True})


@vehicle('suv_black_burnt', (2, 2, 4))
def suv_black_burnt():
    return suv({'seed': 2200, 'paint': None, 'burnt': True})


@vehicle('offroad_tan', (2, 2, 4))
def offroad_tan():
    return suv({'seed': 2300, 'jeep': True, 'soft_top': True, 'paint': paint((168, 150, 110), 2301, rust=0.16),
                'glass': {'front': 'cracked'}, 'door_gone': {'lf', 'rf'}, 'wheels': {'rl': 'flat'}, 'seat': (90, 70, 46), 'hood_open': True})


@vehicle('offroad_flipped', (2, 2, 4))
def offroad_flipped():
    boxes = suv({'seed': 2400, 'paint': paint((92, 96, 70), 2401, rust=0.22, dirt=0.3, chip=0.01, decal=blood_decal(2402, 0.1)),
                 'glass': {'front': 'shattered', 'back': 'gone', 'lf': 'shattered', 'rf': 'gone', 'lr': 'dusty', 'rr': 'gone', 'lq': 'cracked', 'rq': 'gone'},
                 'wheels': {'fl': 'flat', 'rr': 'gone'}, 'torn': 0.4})
    return flip(boxes, 32, 30.0)


@vehicle('ambulance', (2, 3, 5))
def ambulance():
    return van({'seed': 2500, 'paint': paint((232, 232, 226), 2501, rust=0.06, decal=chain(ambulance_decal, blood_decal(2502, 0.12))),
                'glass': {'front': 'cracked', 'l': 'shattered', 'r': 'gone', 'rear': 'cracked'}})


@vehicle('truck_cab', (3, 3, 4))
def truck_cab():
    return truck({'seed': 2600, 'paint': paint((150, 36, 30), 2601, rust=0.2, low=20, decal=truck_decal),
                  'glass': {'front': 'cracked', 'side': 'shattered'}})


@vehicle('school_bus', (3, 3, 10), False)
def school_bus():
    return bus({'seed': 3100, 'kind': 'school', 'paint': paint((226, 166, 24), 3101, rust=0.12, low=22, decal=school_decal),
                'seat': (40, 70, 52), 'broken': 0.35, 'wheels': {'r124': 'flat'}})


@vehicle('school_bus_burnt', (3, 3, 10), False)
def school_bus_burnt():
    return bus({'seed': 3200, 'kind': 'school', 'paint': None, 'burnt': True})


@vehicle('city_bus', (3, 3, 10), False)
def city_bus():
    return bus({'seed': 3300, 'kind': 'city', 'paint': paint((226, 226, 220), 3301, rust=0.08, low=22, decal=city_decal),
                'broken': 0.3, 'route': '34'})


@vehicle('city_bus_wrecked', (3, 3, 10), False)
def city_bus_wrecked():
    base = paint((214, 214, 206), 3401, rust=0.25, dirt=0.6, low=26, decal=chain(city_decal, blood_decal(3403, 0.08)))
    return bus({'seed': 3400, 'kind': 'city', 'paint': overgrow(base, 3404, 0.5), 'broken': 0.7, 'route': '0',
                'glass': {'front': 'shattered', 'front2': 'gone'}, 'wheels': {'l26': 'flat', 'r26': 'flat', 'l124': 'flat'},
                'extras': [lambda k: grass_tufts(k, [(12, 46, 30), (30, 46, 70), (20, 46, 120), (36, 46, 140)], 3405)]})


@vehicle('prison_bus', (3, 3, 10), False)
def prison_bus():
    return bus({'seed': 3500, 'kind': 'prison', 'paint': paint((214, 214, 208), 3501, rust=0.14, low=22, decal=prison_decal),
                'seat': (90, 90, 92), 'broken': 0.25, 'paint_pillars': True, 'route': '0'})



def canvas(seed, tone=(92, 98, 66)):
    def m(f):
        p = f.pos
        n = fbm3(p, 0.6, seed)
        c = C(tone) * (0.82 + 0.28 * n)[..., None]
        sag = fbm3(p * np.array([0.3, 1, 0.3]), 3.0, seed + 1)
        c = c * (0.9 + 0.15 * sag)[..., None]
        if f.side:
            fold = np.floor(p[..., 2] / 8) % 2 == 0
            c = np.where(fold[..., None], c * 0.94, c)
        hole = fbm3(p, 1.4, seed + 2) > 0.8
        a = np.where(hole, 0.0, 255.0)
        return np.concatenate([c, a[..., None]], axis=-1)
    return m


def military_truck(o):
    k = Kit()
    seed = o['seed']
    body = o['paint']
    trim = plain((30, 30, 32), seed + 1)
    frame = plain((40, 40, 42), seed + 2, 0.15)
    wood = plain((96, 78, 54), seed + 3, 0.2)
    seat = fabric((70, 74, 52), seed + 4, torn=0.25)
    gl = lambda kind, s: glass(kind, seed + s)
    for x0, x1, outer in ((2.5, 10, -1), (38, 45.5, 1)):
        for cz in (16, 78, 96):
            st = o.get('wheels', {}).get(('l' if outer < 0 else 'r') + str(cz), 'ok')
            k.wheel(x0, x1, 8, cz, 8, st, seed + 10 + len(k.boxes), outer)
    k.add((13, 9, 2), (35, 14, 110), frame)
    k.add((9, 14, 2), (39, 27, 18), body)
    k.add((9.5, 27, 2.5), (38.5, 28, 17.5), body)
    k.add((10, 15, 1.5), (38, 26, 2), grille(seed + 5))
    for x0 in (4, 38):
        k.add((x0, 12, 6), (x0 + 6, 13, 30), body)
        k.add((x0, 13, 6), (x0 + 6, 22, 7), body)
        k.add((x0 + 1, 18, 2), (x0 + 5, 21, 3), lamp((226, 222, 196), seed + 6, broken=x0 > 10))
    k.add((4, 7, -1), (44, 12, 2), plain((40, 42, 40), seed + 7, 0.2))
    k.add((6, 14, 18), (42, 28, 38), body)
    for x0, x1 in ((6, 7.5), (40.5, 42)):
        k.add((x0, 28, 18), (x1, 42, 22), body)
        k.add((x0, 28, 33), (x1, 42, 38), body)
        k.add((x0, 28, 22), (x1, 30, 33), body)
        k.add((x0, 40, 22), (x1, 42, 33), body)
        k.add((x0, 14, 21.6), (x1, 28, 22), plain((30, 32, 26), seed + 40))
        k.add((x0, 14, 33), (x1, 28, 33.4), plain((30, 32, 26), seed + 41))
    k.add((6, 28, 36.5), (42, 42, 38), body)
    k.add((6, 42, 18), (42, 44, 38), body)
    k.add((6, 28, 18), (42, 29.5, 19.5), body)
    k.add((23, 29.5, 18), (25, 42, 19.5), body)
    k.add((7.5, 29.5, 18.6), (23, 41, 19), gl('cracked', 50))
    k.add((25, 29.5, 18.6), (40.5, 41, 19), gl('shattered', 51))
    k.add((6.5, 30, 22), (7, 40, 33), gl('dusty', 52))
    k.add((41, 30, 22), (41.5, 40, 33), gl('cracked', 53))
    k.add((7.5, 14, 20), (40.5, 22, 34), plain((44, 44, 46), seed + 8))
    for x0, x1 in ((9, 20), (27, 39)):
        k.add((x0, 22, 28), (x1, 25, 34), seat)
        k.add((x0, 25, 33), (x1, 37, 35), seat)
    k.add((10, 30, 21), (17, 31, 22), trim, rot=('x', 45, (13.5, 30.5, 21.5)))
    for x0, x1 in ((1.5, 4), (44, 46.5)):
        k.add((x0, 30, 20), (x1, 36, 21), trim)
    if o.get('bare'):
        for extra in o.get('extras', []):
            extra(k)
        return k.boxes
    k.add((5, 14, 40), (43, 17, 111), wood)
    for x0, x1 in ((5, 6.5), (41.5, 43)):
        k.add((x0, 17, 40), (x1, 25, 111), body)
    k.add((5, 17, 40), (43, 25, 41.5), body)
    k.add((5, 17, 109.5), (43, 23, 111), body, rot=('x', -22.5, (24, 17, 111)))
    k.add((5, 25, 41), (6, 46, 110), canvas(seed + 20))
    k.add((42, 25, 41), (43, 46, 110), canvas(seed + 21))
    k.add((5, 45, 41), (43, 46.5, 110), canvas(seed + 22))
    k.add((5, 25, 40.5), (43, 46, 41.5), canvas(seed + 23))
    for z in (44, 62, 80, 98):
        k.add((4.6, 24, z), (5.2, 46.6, z + 1), frame)
        k.add((42.8, 24, z), (43.4, 46.6, z + 1), frame)
        k.add((4.6, 46.5, z), (43.4, 47.2, z + 1), frame)
    k.add((5, 40, 109), (43, 46, 110), canvas(seed + 24))
    for x0, x1 in ((6.5, 12), (36, 41.5)):
        k.add((x0, 17, 44), (x1, 21, 106), wood)
    for z0 in (60, 84):
        k.add((18, 17, z0), (30, 24, z0 + 9), plain((86, 92, 58), seed + 30 + z0, 0.12))
    k.add((14, 9, 36), (34, 15, 40), plain((40, 40, 42), seed + 31))
    k.add((16, 28, 38.2), (32, 42, 40), tire(seed + 32))
    for extra in o.get('extras', []):
        extra(k)
    return k.boxes


def army_decal(f, c):
    if f.name in ('east', 'west'):
        y = f.pos[..., 1]
        z = f.pos[..., 2]
        t = text_mask(f, '4021', ('east', 'west'), 28, 22, 0.5)
        c[..., :3] = np.where(t[..., None], C((214, 210, 196)), c[..., :3])
    return c


@vehicle('military_truck', (3, 3, 7))
def military_truck_v():
    return military_truck({'seed': 3600, 'paint': paint((84, 92, 58), 3601, rust=0.18, low=20, chip=0.02, decal=army_decal),
                           'wheels': {'r16': 'flat', 'l96': 'flat'}})


@vehicle('military_jeep', (2, 2, 4))
def military_jeep():
    return suv({'seed': 3700, 'jeep': True, 'soft_top': True, 'paint': paint((86, 94, 60), 3701, rust=0.16, chip=0.02, decal=blood_decal(3702, 0.08)),
                'glass': {'front': 'shattered'}, 'door_gone': {'lf', 'rf'}, 'wheels': {'fr': 'flat'}, 'seat': (70, 66, 46)})


def heli_decal(f, c):
    if f.name in ('east', 'west'):
        t = text_mask(f, '7731', ('east', 'west'), 98, 30, 0.6)
        c[..., :3] = np.where(t[..., None], C((206, 202, 186)), c[..., :3])
    return c


def scorch(seed, amount=0.35):
    def fn(f, c):
        n = fbm3(f.pos, 0.18, seed)
        k = np.clip((n - (1 - amount)) * 4, 0, 1)
        c[..., :3] = c[..., :3] * (1 - 0.85 * k[..., None]) + C((22, 20, 18)) * 0.85 * k[..., None]
        return c
    return fn


@vehicle('helicopter_wreck', (3, 3, 8))
def helicopter_wreck():
    k = Kit()
    seed = 3800
    body = paint((70, 80, 56), 3801, rust=0.12, low=18, chip=0.03, decal=chain(heli_decal, scorch(3802), bullets(3803, 0.008)))
    trim = plain((34, 36, 34), 3804)
    metal = chrome(3805, rust=0.5)
    interior = plain((52, 54, 50), 3806, 0.15)
    seat = fabric((60, 66, 48), 3807, torn=0.3, blood=0.15)
    dark = charred(3808)
    for x0 in (4, 41):
        k.add((x0, 0, 14), (x0 + 3, 1.5, 70), metal)
        k.add((x0, 0.5, 10), (x0 + 3, 1.5, 14), metal, rot=('x', -22.5, (x0, 1, 14)))
        for z in (24, 56):
            k.add((x0 + 0.5, 1.5, z), (x0 + 2.5, 5, z + 2), metal)
    k.add((7, 4, 14), (41, 6, 72), trim)
    k.add((7, 6, 18), (9, 34, 72), body)
    k.add((39, 6, 18), (41, 34, 26), body)
    k.add((39, 6, 54), (41, 34, 72), body)
    k.add((39, 26, 26), (41, 34, 54), body)
    k.add((41, 6, 44), (43, 26, 66), body)
    k.add((7, 32, 18), (41, 35, 72), body)
    k.add((9, 6, 70), (39, 34, 72), interior)
    k.add((9, 6, 18), (39, 7, 70), interior)
    k.add((7, 6, 6), (41, 16, 18), body)
    k.add((8, 16, 8), (40, 31, 9), glass('shattered', 3809), rot=('x', 22.5, (24, 16, 8)))
    k.add((7, 16, 6), (9, 33, 18), body, rot=('x', 22.5, (8, 16, 8)), skip=('north',))
    k.add((39, 16, 6), (41, 33, 18), body, rot=('x', 22.5, (40, 16, 8)), skip=('north',))
    k.add((7.5, 16, 12), (8, 30, 17), glass('cracked', 3810))
    k.add((10, 7, 3), (38, 15, 6), body)
    k.add((14, 9, 2.5), (34, 13, 3), trim)
    k.add((12, 7, 20), (36, 16, 21), interior)
    for x0, x1 in ((11, 21), (27, 37)):
        k.add((x0, 7, 24), (x1, 12, 31), seat)
        k.add((x0, 12, 30), (x1, 24, 32), seat)
    k.add((10, 7, 42), (38, 11, 48), seat)
    k.add((10, 11, 47), (38, 22, 49), seat)
    k.add((14, 7, 56), (24, 14, 66), plain((96, 100, 70), 3811, 0.12))
    k.add((26, 7, 58), (34, 11, 66), plain((150, 40, 34), 3812, 0.1))
    k.add((10, 34.5, 28), (38, 40, 56), trim)
    k.add((14, 35, 56), (34, 38, 66), body)
    k.add((22, 40, 38), (26, 46, 42), metal)
    k.add((20, 45, 36), (28, 47, 44), metal)
    k.add((22.5, 45.5, 48), (25.5, 46.5, 90), dark, rot=('x', 22.5, (24, 46, 44)))
    k.add((2, 45.5, 38.5), (20, 46.5, 41.5), metal, rot=('z', 45, (20, 46, 40)))
    k.add((28, 45.5, 38.5), (46, 46.5, 41.5), metal, rot=('z', -22.5, (28, 46, 40)))
    k.add((22.5, 45.5, 6), (25.5, 46.5, 36), metal, rot=('x', -22.5, (24, 46, 36)))
    k.add((20, 20, 72), (28, 30, 106), body)
    k.add((21, 21, 106), (27, 28, 122), body)
    k.add((22.5, 22, 116), (25.5, 44, 126), body, rot=('x', -22.5, (24, 22, 118)))
    k.add((14, 23, 110), (34, 24.5, 116), body)
    k.add((27, 30, 117), (28, 36, 119), metal)
    k.add((27.2, 20, 117.5), (27.8, 41, 118.5), dark, rot=('z', 22.5, (27.5, 33, 118)))
    k.add((30, 0, 92), (38, 3, 104), dark, rot=('y', 22.5, (34, 1, 98)))
    k.add((6, 0, 100), (24, 1, 103), metal, rot=('y', -45, (15, 0, 101)))
    k.add((24, 34.5, 66), (31, 38, 76), plain((40, 38, 36), 3813, 0.3))
    return k.boxes


def hazard_decal(faces):
    def fn(f, c):
        if f.name in faces:
            stripe = np.floor((f.pos[..., 0] + f.pos[..., 1]) / 3.0) % 2 == 0
            low = f.pos[..., 1] < 22
            c[..., :3] = np.where((stripe & low)[..., None], C((34, 34, 36)), c[..., :3])
            c[..., :3] = np.where((~stripe & low)[..., None], C((214, 176, 38)), c[..., :3])
        return c
    return fn


def refuse_body(seed):
    def build(k):
        shell = paint((196, 192, 180), seed, rust=0.22, dirt=0.6, low=22, chip=0.05)
        hopper = paint((182, 94, 48), seed + 1, rust=0.3, dirt=0.55, low=20, chip=0.06, decal=hazard_decal(('south',)))
        dark = plain((26, 26, 28), seed + 2, 0.2)
        frame = plain((44, 44, 46), seed + 3, 0.15)
        steel = chrome(seed + 4, rust=0.4)
        k.add((5, 15, 40), (43, 45, 96), shell)
        k.add((6, 45, 41), (42, 46.5, 95), shell)
        for z in (46, 58, 70, 82, 92):
            k.add((4.4, 15, z), (5, 45, z + 1.5), frame)
            k.add((43, 15, z), (43.6, 45, z + 1.5), frame)
        k.add((4.4, 28, 40), (5, 30, 96), frame)
        k.add((43, 28, 40), (43.6, 30, 96), frame)
        k.add((5, 12, 42), (43, 15, 108), frame)
        k.add((5, 15, 96), (43, 40, 108), hopper)
        k.add((5, 38, 96), (43, 46, 104), hopper, rot=('x', 22.5, (24, 40, 96)))
        k.add((8, 17, 107.6), (40, 30, 108.3), dark)
        k.add((7, 30, 107.8), (41, 32, 108.6), steel)
        for x0 in (5.2, 41):
            k.add((x0, 18, 99), (x0 + 1.8, 36, 101), steel, rot=('x', -22.5, (24, 27, 100)))
        k.add((6, 8, 108), (42, 12, 111), frame)
        for x0, broken in ((7, False), (37, True)):
            k.add((x0, 13, 108), (x0 + 4, 15, 108.6), lamp((196, 44, 36), seed + 6 + int(x0), broken=broken))
        k.add((20, 46.5, 60), (28, 47.5, 72), frame)
    return build


@vehicle('garbage_truck', (3, 3, 7))
def garbage_truck():
    return military_truck({'seed': 3800, 'bare': True, 'paint': paint((204, 200, 188), 3801, rust=0.2, dirt=0.6, low=20, chip=0.05),
                           'wheels': {'l16': 'flat'}, 'extras': [refuse_body(3810)]})


@vehicle('wheel_loader', (3, 3, 6), storage=False)
def wheel_loader():
    k = Kit()
    seed = 3900
    body = paint((214, 166, 34), seed, rust=0.22, dirt=0.6, low=24, chip=0.07)
    dark = plain((34, 34, 36), seed + 1, 0.18)
    frame = plain((48, 48, 50), seed + 2, 0.15)
    steel = paint((84, 86, 88), seed + 3, rust=0.45, dirt=0.5, low=30, chip=0.1)
    seat = fabric((52, 52, 50), seed + 4, torn=0.3)
    for x0, x1, outer in ((2, 12, -1), (36, 46, 1)):
        for cz in (34, 76):
            k.wheel(x0, x1, 11, cz, 11, 'flat' if (outer > 0 and cz == 76) else 'ok', seed + 10 + len(k.boxes), outer)
    k.add((13, 9, 20), (35, 18, 92), frame)
    k.add((9, 18, 58), (39, 32, 92), body)
    k.add((10, 32, 60), (38, 33.5, 90), body)
    k.add((11, 20, 92), (37, 30, 92.6), grille(seed + 5))
    k.add((8, 9, 90), (40, 20, 96), dark)
    k.add((30, 33.5, 66), (32.5, 44, 68.5), steel)
    k.add((14, 33.5, 78), (20, 36, 84), dark)
    for x0, x1 in ((1, 13), (35, 47)):
        k.add((x0, 23, 22), (x1, 24.5, 46), body)
        k.add((x0, 23, 64), (x1, 24.5, 88), body)
    k.add((11, 18, 36), (37, 24, 58), body)
    for x0 in (11, 35.5):
        for z0 in (36, 56.5):
            k.add((x0, 24, z0), (x0 + 1.5, 44, z0 + 1.5), dark)
    k.add((10, 44, 35), (38, 46, 59), body)
    k.add((12.5, 24, 36.3), (35.5, 44, 36.8), glass('cracked', seed + 20))
    k.add((12.5, 24, 57.2), (35.5, 44, 57.7), glass('dusty', seed + 21))
    k.add((11.3, 24, 37.5), (11.8, 44, 56.5), glass('dusty', seed + 22))
    k.add((36.2, 24, 37.5), (36.7, 44, 56.5), glass('shattered', seed + 23))
    k.add((18, 24, 46), (30, 27, 54), seat)
    k.add((18, 27, 53), (30, 38, 55), seat)
    k.add((23, 24, 39), (25, 33, 41), dark, rot=('x', 22.5, (24, 24, 40)))
    k.add((22, 46, 44), (26, 49, 48), lamp((226, 140, 30), seed + 6))
    for x0 in (13, 31):
        k.add((x0, 12, 8), (x0 + 4, 18, 38), body, rot=('x', -22.5, (x0 + 2, 18, 38)))
        k.add((x0 + 1, 16, 18), (x0 + 3, 19, 36), steel)
    k.add((14, 20, 12), (34, 23, 15), frame)
    k.add((2, 1, 0), (46, 3.5, 13), steel)
    k.add((2, 1, 11), (46, 21, 13), steel)
    k.add((2, 1, 0), (3.5, 17, 13), steel)
    k.add((44.5, 1, 0), (46, 17, 13), steel)
    for x0 in range(5, 44, 7):
        k.add((x0, 0.6, -2.5), (x0 + 3, 2.6, 0.5), dark)
    for x0, x1 in ((5, 9), (39, 43)):
        k.add((x0, 9, 46), (x1, 10.5, 58), frame)
        k.add((x0, 15, 46), (x1, 16.5, 58), frame)
    return k.boxes


def pack_big(rects, pad=1):
    order = sorted(range(len(rects)), key=lambda k: (-rects[k][1], -rects[k][0]))
    for size in (64, 128, 256, 512, 1024, 2048):
        x = y = row = 0
        placed = {}
        ok = True
        for k in order:
            w, h = rects[k][0] + 2 * pad, rects[k][1] + 2 * pad
            if x + w > size:
                x = 0
                y += row
                row = 0
            if y + h > size or w > size:
                ok = False
                break
            placed[k] = (x + pad, y + pad)
            x += w
            row = max(row, h)
        if ok:
            return size, placed
    raise SystemExit('texture overflow')


def bake(name, boxes, density=2, sub='vehicle'):
    for b in boxes:
        b.faces = []
        build_faces(b, getattr(b, 'density', None) or density)
    faces = [f for b in boxes for f in b.faces]
    paint_faces(faces)
    size, placed = pack_big([(f.rgba.shape[1], f.rgba.shape[0]) for f in faces])
    tex = np.zeros((size, size, 4))
    elements = []
    index = {id(f): k for k, f in enumerate(faces)}
    for b in boxes:
        el = {'from': list(b.lo), 'to': list(b.hi), 'faces': {}}
        if b.rot:
            axis, angle, origin = b.rot
            el['rotation'] = {'angle': angle, 'axis': axis, 'origin': list(origin)}
        if getattr(b, 'glow', False):
            el['glow'] = True
        for f in b.faces:
            x, y = placed[index[id(f)]]
            blit(tex, f, x, y)
            H, W = f.rgba.shape[:2]
            el['faces'][f.name] = [x * 16 / size, y * 16 / size, (x + W) * 16 / size, (y + H) * 16 / size]
        elements.append(el)
    tex_dir = os.path.join(ASSETS, 'textures/block', sub)
    os.makedirs(tex_dir, exist_ok=True)
    Image.fromarray(tex.astype(np.uint8), 'RGBA').save(os.path.join(tex_dir, name + '.png'))
    return elements, faces, size


def sub_uv(face, uv, lo, hi, f0, t0):
    U1, V1, U2, V2 = uv
    d = [max(t0[i] - f0[i], 1e-9) for i in range(3)]
    fx = lambda a: (a - f0[0]) / d[0]
    fy = lambda a: (t0[1] - a) / d[1]
    fz = lambda a: (a - f0[2]) / d[2]
    if face == 'south':
        u, v = (fx(lo[0]), fx(hi[0])), (fy(hi[1]), fy(lo[1]))
    elif face == 'north':
        u, v = (1 - fx(hi[0]), 1 - fx(lo[0])), (fy(hi[1]), fy(lo[1]))
    elif face == 'east':
        u, v = (1 - fz(hi[2]), 1 - fz(lo[2])), (fy(hi[1]), fy(lo[1]))
    elif face == 'west':
        u, v = (fz(lo[2]), fz(hi[2])), (fy(hi[1]), fy(lo[1]))
    elif face == 'up':
        u, v = (fx(lo[0]), fx(hi[0])), (fz(lo[2]), fz(hi[2]))
    else:
        u, v = (fx(lo[0]), fx(hi[0])), (1 - fz(hi[2]), 1 - fz(lo[2]))
    return [U1 + (U2 - U1) * u[0], V1 + (V2 - V1) * v[0], U1 + (U2 - U1) * u[1], V1 + (V2 - V1) * v[1]]


KEEP = {'north': (2, 0), 'south': (2, 1), 'west': (0, 0), 'east': (0, 1), 'down': (1, 0), 'up': (1, 1)}


def split(elements, size):
    W, H, L = size
    dims = (W, H, L)
    cells = {}
    glowing = [False]

    def cell_of(c):
        return tuple(int(min(max(math.floor(c[i] / 16), 0), dims[i] - 1)) for i in range(3))

    def emit(cell, lo, hi, faces, rotation=None):
        off = [cell[i] * 16 for i in range(3)]
        el = {'from': [round(lo[i] - off[i], 4) for i in range(3)], 'to': [round(hi[i] - off[i], 4) for i in range(3)], 'faces': faces}
        if glowing[0]:
            el['shade'] = False
            el['neoforge_data'] = {'block_light': 15, 'sky_light': 15}
        for v in el['from'] + el['to']:
            if v < -16 or v > 32:
                raise SystemExit('out of range %s %s' % (cell, el))
        if rotation:
            el['rotation'] = dict(rotation, origin=[round(rotation['origin'][i] - off[i], 4) for i in range(3)])
        cells.setdefault(cell, []).append(el)

    for el in elements:
        f0, t0 = el['from'], el['to']
        glowing[0] = el.get('glow', False)
        if 'rotation' in el:
            c = [(f0[i] + t0[i]) / 2 for i in range(3)]
            faces = {n: {'uv': [round(x, 5) for x in uv], 'texture': '#0'} for n, uv in el['faces'].items()}
            emit(cell_of(c), f0, t0, faces, el['rotation'])
            continue
        cuts = []
        for i in range(3):
            pts = [f0[i]] + [16 * n for n in range(1, dims[i]) if f0[i] < 16 * n < t0[i]] + [t0[i]]
            cuts.append(list(zip(pts, pts[1:])) or [(f0[i], t0[i])])
        for xa in cuts[0]:
            for ya in cuts[1]:
                for za in cuts[2]:
                    lo = [xa[0], ya[0], za[0]]
                    hi = [xa[1], ya[1], za[1]]
                    faces = {}
                    for n, uv in el['faces'].items():
                        axis, high = KEEP[n]
                        edge = hi[axis] if high else lo[axis]
                        orig = t0[axis] if high else f0[axis]
                        if abs(edge - orig) > 1e-6:
                            continue
                        faces[n] = {'uv': [round(x, 5) for x in sub_uv(n, uv, lo, hi, f0, t0)], 'texture': '#0'}
                    if faces:
                        emit(cell_of([(lo[i] + hi[i]) / 2 for i in range(3)]), lo, hi, faces)
    return cells


def origin_index(size):
    W, H, L = size
    return (W - 1) // 2


def part_index(size, i, j, k):
    W, H, L = size
    return i + W * (j + H * k)


def icon(name, quads, size):
    W, H, L = size
    center = np.array([W * 8, H * 8, L * 8])
    span = max(W, L, H) * 16

    def tf(p):
        return (rx(28) @ ry(-135) @ (p - center).T).T
    img = rasterize(quads, tf, (256, 256), 236 / span, center=np.array([0.0, 0.0]), bg=(255, 0, 255))
    a = np.asarray(img).astype(int)
    alpha = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    rgba = np.concatenate([a, (alpha * 255)[..., None]], axis=-1).astype(np.uint8)
    out = Image.fromarray(rgba, 'RGBA').resize((64, 64), Image.LANCZOS)
    o = np.asarray(out).copy()
    o[..., 3] = np.where(o[..., 3] > 110, 255, 0)
    d = os.path.join(ASSETS, 'textures/item/vehicle')
    os.makedirs(d, exist_ok=True)
    Image.fromarray(o, 'RGBA').save(os.path.join(d, name + '.png'))


def export(name):
    fn, size, storage = VEHICLES[name]
    boxes = fn()
    elements, faces, tex_size = bake(name, boxes)
    cells = split(elements, size)
    W, H, L = size
    tex = 'deadmeridian:block/vehicle/' + name
    mdir = os.path.join(ASSETS, 'models/block/vehicle', name)
    os.makedirs(mdir, exist_ok=True)
    for old in os.listdir(mdir):
        os.remove(os.path.join(mdir, old))
    variants = {}
    count = 0
    for k in range(L):
        for j in range(H):
            for i in range(W):
                p = part_index(size, i, j, k)
                els = cells.get((i, j, k), [])
                model = {'parent': 'minecraft:block/block', 'ambientocclusion': False, 'render_type': 'minecraft:cutout',
                         'textures': {'0': tex, 'particle': tex}, 'elements': els}
                write(os.path.join(mdir, '%d.json' % p), model)
                count += len(els)
                for d, r in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
                    v = {'model': 'deadmeridian:block/vehicle/%s/%d' % (name, p)}
                    if r:
                        v['y'] = r
                    variants['facing=%s,part=%d' % (d, p)] = v
    write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': variants})
    write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'deadmeridian:item/vehicle/' + name}})
    icon(name, texel_quads(faces), size)
    return tex_size, count

def vehicle_preview(name, boxes, size):
    W, H, L = size
    for b in boxes:
        b.faces = []
        build_faces(b, 2)
    faces = [f for b in boxes for f in b.faces]
    paint_faces(faces)
    quads = texel_quads(faces)
    center = np.array([W * 8, H * 8, L * 8])
    span = max(W, L, H) * 16
    tiles = []
    for yaw, pitch in ((-140, 22), (40, 18), (-90, 0), (180, 8)):
        def tf(p, yaw=yaw, pitch=pitch):
            return (rx(pitch) @ ry(yaw) @ (p - center).T).T
        tiles.append(rasterize(quads, tf, (360, 260), 300 / span * 0.95, center=np.array([0.0, 0.0])))
    sheet = Image.new('RGB', (4 * 362, 260), (30, 32, 36))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 362, 0))
    os.makedirs(PREV, exist_ok=True)
    sheet.save(os.path.join(PREV, name + '.png'))
    return faces, quads


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'export':
        for n in args[1:] or list(VEHICLES):
            print(n, export(n))
    else:
        for n in args or list(VEHICLES):
            fn, size, storage = VEHICLES[n]
            vehicle_preview(n, fn(), size)
            print(n)
