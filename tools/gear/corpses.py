import numpy as np

import mats as M
from core import Box, fbm3, rand2

BLOOD_DARK = np.array([62.0, 6, 6])
BLOOD = np.array([112.0, 12, 10])
BLOOD_WET = np.array([150.0, 24, 20])
BLOOD_DRY = np.array([88.0, 34, 26])
BONE = np.array([222.0, 212, 188])


def C(rgb):
    return np.asarray(rgb, dtype=float)


def put(c, mask, color):
    return np.where(mask[..., None], C(color), c)


def mul(c, mask, k):
    return np.where(mask[..., None], c * np.asarray(k, dtype=float), c)


class Skin:
    def __init__(self, hair, shirt, pants, shoes, skin=(196, 178, 164), sleeve=12, eyes='open', coat=None, hem=12,
                 long_hair=False, cap=None, check=None, rotten=False, mask=None, collar=None, belt=(42, 34, 30)):
        self.__dict__.update(locals())
        self.skin = C(skin)


def blood_layer(c, f, seed, amount, wounds=()):
    if amount <= 0 and not wounds:
        return c
    n = fbm3(f.pos, 1.4, seed)
    fine = fbm3(f.pos, 0.45, seed + 1)
    soak = n + 0.25 * (fine - 0.5)
    for (wx, wy, wz), r in wounds:
        d = np.sqrt(((f.pos - np.array([wx, wy, wz])) ** 2).sum(-1))
        soak = soak + np.clip(1.2 - d / r, 0, 1.2) * 0.9
    t = 1 - amount
    wet = soak > t
    core = soak > t + 0.18
    dry = (soak > t - 0.06) & ~wet & (fine > 0.55)
    c = np.where(wet[..., None], c * 0.25 + BLOOD * (0.85 + 0.3 * fine)[..., None] * 0.75, c)
    c = np.where(core[..., None], BLOOD_DARK * (0.9 + 0.3 * fine)[..., None], c)
    c = np.where(dry[..., None], c * 0.5 + BLOOD_DRY * 0.5, c)
    spec = core & (rand2(f.i, f.j, seed + 2) > 0.93)
    return put(c, spec, BLOOD_WET * 1.2)


def wound_marks(c, f, wounds, seed):
    for (wx, wy, wz), r in wounds:
        d = np.sqrt(((f.pos - np.array([wx, wy, wz])) ** 2).sum(-1))
        c = put(c, d < r * 0.28, (34, 4, 4))
        c = put(c, (d >= r * 0.28) & (d < r * 0.45) & (rand2(f.i, f.j, seed) > 0.4), BLOOD_WET)
    return c


def head_px(s, role, col, row, W, H, side, layer):
    sk = s.skin
    c = np.ones(col.shape + (3,)) * sk
    c = mul(c, (col == 0) | (col == W - 1), 0.9)
    hair = C(s.cap or s.hair)
    hl = hair * 1.18
    if layer == 'outer':
        a = np.zeros(col.shape, bool)
        if role == 'top':
            a = np.ones(col.shape, bool)
            c = put(c, a, hair)
            c = put(c, (col + row) % 3 == 0, hl)
        elif role == 'back':
            a = row < (8 if s.long_hair else 4)
            c = put(c, a, hair)
            c = put(c, a & ((col * 2 + row) % 5 == 0), hl)
        elif role == 'side':
            back = col >= W - 3 if side == 'right' else col < 3
            a = (row < 2) | ((row < (8 if s.long_hair else 4)) & back)
            c = put(c, a, hair)
        elif role == 'front':
            a = (row == 0) | ((row == 1) & ((col < 2) | (col > W - 3) | (col % 3 == 0)))
            c = put(c, a, hair)
        return c, a
    if role == 'top':
        return put(c, np.ones(col.shape, bool), hair * 0.85), None
    if role == 'bottom':
        return c * 0.82, None
    if role == 'back':
        c = put(c, row < (7 if s.long_hair else 5), hair * 0.85)
        return c, None
    if role == 'side':
        back = col >= W - 4 if side == 'right' else col < 4
        c = put(c, row < 2, hair * 0.85)
        c = put(c, (row < (7 if s.long_hair else 5)) & back, hair * 0.85)
        ear = (row >= 3) & (row <= 4) & (col == (W // 2 if side == 'right' else W // 2 - 1))
        c = mul(c, ear, 0.85)
        c = mul(c, row >= 6, 0.93)
        return c, None
    c = put(c, row < 2, hair * 0.85)
    c = put(c, (row == 2) & ((col <= 1) | (col >= W - 2)), hair * 0.85)
    c = mul(c, (row == 2) & (col > 1) & (col < W - 2), 0.97)
    brow = (row == 3) & ((col == 1) | (col == 2) | (col == 5) | (col == 6))
    c = put(c, brow, sk * 0.55 + hair * 0.35)
    eye_l = (row == 4) & ((col == 1) | (col == 2))
    eye_r = (row == 4) & ((col == 5) | (col == 6))
    if s.eyes == 'open':
        c = put(c, eye_l | eye_r, (206, 200, 188))
        c = put(c, (row == 4) & ((col == 2) | (col == 5)), (92, 100, 104))
        c = put(c, (row == 4) & ((col == 1) | (col == 6)), (168, 150, 140))
    elif s.eyes == 'closed':
        c = put(c, eye_l | eye_r, sk * 0.72)
        c = put(c, (row == 4) & ((col == 2) | (col == 5)), (96, 64, 62))
    elif s.eyes == 'hollow':
        c = put(c, eye_l | eye_r | brow, (22, 12, 10))
        c = put(c, (row == 4) & ((col == 2) | (col == 5)), (60, 10, 8))
    under = (row == 5) & ((col == 1) | (col == 2) | (col == 5) | (col == 6))
    c = put(c, under, sk * np.array([0.78, 0.72, 0.84]))
    c = put(c, (row == 4) & ((col == 3) | (col == 4)), sk * 1.04)
    c = put(c, (row == 5) & ((col == 3) | (col == 4)), sk * 0.9)
    if s.mask:
        c = put(c, (row >= 5) & (row <= 7) & (col >= 1) & (col <= 6), s.mask)
        c = put(c, (row == 6) & ((col == 0) | (col == 7)), C(s.mask) * 0.8)
        return c, None
    if s.eyes == 'hollow':
        c = put(c, (row == 6) & (col >= 2) & (col <= 5), (60, 30, 26))
        c = put(c, (row == 6) & ((col == 2) | (col == 4)), (214, 202, 172))
        c = put(c, (row == 7) & (col >= 2) & (col <= 5), (200, 188, 160))
    else:
        c = put(c, (row == 6) & (col >= 2) & (col <= 5), (132, 96, 104))
        c = put(c, (row == 6) & ((col == 3) | (col == 4)), (36, 8, 8))
        c = put(c, (row == 7) & (col == 4), BLOOD)
        c = put(c, (row == 7) & ((col == 3) | (col == 5)), sk * 0.88)
    return c, None


def body_px(s, role, col, row, W, H, side, layer):
    sh = C(s.shirt)
    c = np.ones(col.shape + (3,)) * sh
    if s.check:
        c = put(c, ((col // 2 + row // 2) % 2 == 0), s.check)
        c = mul(c, (col % 4 == 1) | (row % 4 == 1), 0.72)
    c = mul(c, (row == 5) | (row == 9), 0.88)
    c = mul(c, (col == 0) | (col == W - 1), 0.9)
    if layer == 'outer':
        if not s.coat:
            return c, np.zeros(col.shape, bool)
        coat = np.ones(col.shape + (3,)) * C(s.coat)
        coat = mul(coat, (row == 6) | (row == 10), 0.9)
        a = np.ones(col.shape, bool)
        if role == 'front':
            a = ~((col >= 3) & (col <= 4))
            coat = put(coat, (col == 2) | (col == 5), C(s.coat) * 0.8)
            coat = put(coat, (row == 7) & (col >= 0) & (col <= 1), C(s.coat) * 0.78)
            coat = put(coat, (row == 6) & (col == 1), (40, 70, 160))
            coat = put(coat, (row == 2) & (col == 6), (60, 60, 64))
        if role in ('top', 'bottom'):
            a = np.zeros(col.shape, bool)
        return coat, a
    if role == 'front':
        c = put(c, (row == 0) & ((col == 3) | (col == 4)), s.skin * 0.95)
        c = put(c, (row == 0) & ((col == 2) | (col == 5)), C(s.collar or s.shirt) * 0.8)
        if not s.check and not s.coat:
            c = mul(c, (col == 3) & (row > 0) & (row < 10), 0.86)
    if role in ('front', 'back', 'side'):
        c = put(c, row >= 10, s.pants)
        c = put(c, row == 10, s.belt)
        c = put(c, (row == 10) & (col == W // 2) & (role == 'front'), (170, 150, 90))
    if s.rotten and role == 'front':
        cavity = (row >= 2) & (row <= 8) & (col >= 1) & (col <= 6)
        c = put(c, cavity, (58, 24, 20))
        c = put(c, cavity & (row % 2 == 0) & (col != 3) & (col != 4), BONE)
        c = put(c, cavity & ((col == 3) | (col == 4)) & (row % 2 == 1), BONE * 0.85)
    if role == 'top':
        c = put(c, (col >= 2) & (col <= 5), s.skin * 0.9)
    return c, None


def arm_px(s, role, col, row, W, H, side, layer):
    base = C(s.coat or s.shirt)
    c = np.ones(col.shape + (3,)) * base
    if s.check and not s.coat:
        c = put(c, ((col // 2 + row // 2) % 2 == 0), s.check)
    if layer == 'outer':
        return c, np.zeros(col.shape, bool)
    if role == 'top':
        return c, None
    if role == 'bottom':
        return np.ones(col.shape + (3,)) * s.skin * 0.9, None
    c = mul(c, row == 5, 0.88)
    c = put(c, row >= s.sleeve, s.skin)
    c = put(c, (row == s.sleeve) & (s.sleeve < 11), base * 0.78)
    c = mul(c, (row >= 10) & (col == 0), 0.85)
    c = put(c, (row == 11) & (col % 2 == 1), s.skin * 0.82)
    if s.rotten:
        c = put(c, (row > 7) & (row < 11) & ((col == 1) | (col == 2)), BONE)
    return c, None


def leg_px(s, role, col, row, W, H, side, layer):
    p = C(s.pants)
    c = np.ones(col.shape + (3,)) * p
    if layer == 'outer':
        return c, np.zeros(col.shape, bool)
    if role == 'top':
        return c, None
    if role == 'bottom':
        return np.ones(col.shape + (3,)) * C(s.shoes if s.shoes is not None else s.skin) * 0.6, None
    c = mul(c, (row == 6), 0.84)
    c = mul(c, (col == 0) | (col == W - 1), 0.9)
    c = put(c, row >= s.hem, s.skin)
    if s.shoes is not None:
        sh = C(s.shoes)
        c = put(c, row >= 10, sh)
        c = put(c, row == 11, sh * 0.55)
        if role == 'front':
            c = put(c, (row == 10) & ((col == 1) | (col == 2)), sh * 1.5)
    return c, None


PAINTERS = {'head': head_px, 'body': body_px, 'arm': arm_px, 'leg': leg_px}


def roles(f, up, front, right):
    n = f.normal
    if n @ front > 0.9:
        return 'front', right, up
    if n @ front < -0.9:
        return 'back', -right, up
    if n @ up > 0.9:
        return 'top', right, -front
    if n @ up < -0.9:
        return 'bottom', right, front
    return 'side', (front if n @ right > 0 else -front), up


def part(kind, s, lo, hi, up, front, seed, blood=0.0, rot=None, row_off=0, rows=None, wounds=(), layer='inner', inflate=0.0):
    up = np.array(up, dtype=float)
    front = np.array(front, dtype=float)
    right = np.cross(up, front)
    base_lo, base_hi = np.array(lo, dtype=float), np.array(hi, dtype=float)

    def coord(p, a):
        lv, hv = base_lo @ a, base_hi @ a
        return p @ a - min(lv, hv), abs(hv - lv)

    def m(f):
        role, h, v = roles(f, up, front, right)
        side = 'right' if f.normal @ right > 0 else 'left'
        p = np.clip(f.pos, base_lo + 1e-4, base_hi - 1e-4)
        th, lh = coord(p, h)
        tv, lv = coord(p, v)
        W, H = int(round(lh)), int(round(lv))
        total = rows or H
        col = np.clip(np.floor(th).astype(int), 0, max(W - 1, 0))
        row = np.clip(np.floor(lv - tv).astype(int), 0, max(H - 1, 0)) + (row_off if v @ up > 0 else 0)
        c, a = PAINTERS[kind](s, role, col, row, W, total, side, layer)
        k = rand2(f.i * 7 + f.j * 13, np.full(f.i.shape, seed), seed)
        c = c * (0.94 + 0.1 * k)[..., None]
        c = blood_layer(c, f, seed + 11, blood, wounds)
        c = wound_marks(c, f, wounds, seed + 12)
        alpha = np.full(c.shape[:2], 255.0) if a is None else np.where(a, 255.0, 0.0)
        return np.concatenate([np.clip(c, 0, 255), alpha[..., None]], axis=-1)

    lo2 = [v - inflate for v in lo]
    hi2 = [v + inflate for v in hi]
    if inflate:
        base_lo, base_hi = np.array(lo2), np.array(hi2)
    return Box(lo2, hi2, m, rot=rot)


def hair_layer(s, lo, hi, up, front, seed, rot=None):
    return part('head', s, lo, hi, up, front, seed, rot=rot, layer='outer', inflate=0.5)


def pool(lo, hi, seed, scale=1.0, cx=0.5, cy=0.5, trail=None):
    def m(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = (f.j + 0.5) / H
        n = fbm3(f.pos * np.array([1, 0, 1]) + seed, 2.4, seed)
        fine = fbm3(f.pos, 0.6, seed + 1)
        r = np.hypot((u - cx) * (hi[0] - lo[0]), (v - cy) * (hi[2] - lo[2])) / (8 * scale)
        edge = r + (n - 0.5) * 0.5
        a = edge < 0.85
        if trail is not None:
            tx0, tx1 = trail
            a |= (np.abs(u - tx0) < 0.08 + 0.05 * n) & (v > tx1)
        drops = (rand2(f.i, f.j, seed) > 0.975) & (edge < 1.25)
        a = a | drops
        c = np.where((edge < 0.55)[..., None], BLOOD_DARK * (0.9 + 0.25 * fine)[..., None], BLOOD * (0.85 + 0.3 * fine)[..., None])
        c = np.where(((edge > 0.7) & (edge < 0.85))[..., None], BLOOD_DRY, c)
        shine = (edge < 0.45) & (np.abs((u - v) - (cx - cy) + 0.08) < 0.02)
        c = put(c, shine, (170, 60, 56))
        return np.concatenate([c, np.where(a, 245.0, 0.0)[..., None]], axis=-1)
    b = Box(lo, hi, m, skip=('north', 'south', 'east', 'west', 'down'))
    b.density = 2
    return b


def wall_smear(lo, hi, seed):
    def m(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = (f.j + 0.5) / H
        n = fbm3(f.pos, 1.0, seed)
        width = 0.18 + 0.2 * v + (n - 0.5) * 0.18
        smear = np.abs(u - 0.5 - 0.05 * np.sin(v * 6)) < width
        top = v > 0.14 + 0.12 * fbm3(f.pos, 0.6, seed + 1)
        cols = np.floor(u * 24).astype(int)
        drip = (rand2(cols, np.zeros_like(cols), seed) > 0.6) & (v > 0.05) & (v < 0.05 + 0.5 * rand2(cols, np.ones_like(cols), seed))
        hand = (np.hypot(u - 0.28, v - 0.3) < 0.07) | ((np.abs(u - 0.28 + (np.floor(u * 40) % 2) * 0) < 0.07) & (v > 0.2) & (v < 0.3) & ((np.floor(u * 40) % 2) == 0))
        a = (smear & top) | drip | hand
        c = BLOOD * (0.55 + 0.35 * n + 0.25 * v)[..., None]
        c = np.where((n > 0.62)[..., None], BLOOD_DARK, c)
        return np.concatenate([c, np.where(a, 230.0, 0.0)[..., None]], axis=-1)
    b = Box(lo, hi, m, skip=('south', 'east', 'west', 'up', 'down'))
    b.density = 2
    return b


def stump(lo, hi, seed, axis=2, end=1):
    def gore(f):
        c = np.asarray(M.solid((128, 20, 16), 0.15, seed=seed)(f), dtype=float)
        return np.where((fbm3(f.pos, 0.4, seed + 3) > 0.6)[..., None], BLOOD_DARK, c)
    bone = M.solid((222, 212, 188), 0.04, seed=seed + 1)
    cx, cy, cz = [(a + b) / 2 for a, b in zip(lo, hi)]
    out = [Box(lo, hi, gore)]
    blo = [cx - 0.7, cy - 0.7, cz - 0.7]
    bhi = [cx + 0.7, cy + 0.7, cz + 0.7]
    edge = hi[axis] if end > 0 else lo[axis]
    blo[axis] = edge - 0.2 if end > 0 else edge - 1.0
    bhi[axis] = edge + 1.0 if end > 0 else edge + 0.2
    out.append(Box(blo, bhi, bone))
    return out


UP = (0, 0, -1)
FRONT = (0, 1, 0)


def lying_body(s, seed, blood, prone=False, wounds=(), head_rot=None, arms='side', legs='straight', missing=()):
    front = (0, -1, 0) if prone else FRONT
    b = []
    hz = (-15.5, -7.5) if head_rot is None else (-13.4, -5.4)
    hrot = None if head_rot is None else (head_rot[0], head_rot[1], (8, 4, -9.4))
    b.append(part('head', s, (4, 0, hz[0]), (12, 8, hz[1]), UP, front, seed, blood * 0.5, rot=hrot))
    b.append(hair_layer(s, (4, 0, hz[0]), (12, 8, hz[1]), UP, front, seed + 1, rot=hrot))
    b.append(part('body', s, (4, 0, -8), (12, 4, 4), UP, front, seed + 2, blood, wounds=wounds))
    if s.coat:
        b.append(part('body', s, (4, 0, -8), (12, 4, 4), UP, front, seed + 3, blood * 0.8, layer='outer', inflate=0.3, wounds=wounds))
    arm_rots = {'side': (None, None), 'spread': (('y', -45, (2, 2, -7)), ('y', 45, (14, 2, -7))),
                'reach': (None, 'reach'), 'bent': (None, 'bent')}[arms]
    for k, (x0, x1) in enumerate(((0, 4), (12, 16))):
        name = 'right_arm' if k == 0 else 'left_arm'
        if name in missing:
            b += stump((x0 + 0.5, 0.4, -8), (x1 - 0.5, 3.6, -6.5), seed + 40 + k)
            continue
        r = arm_rots[k]
        if r == 'reach':
            b.append(part('arm', s, (12, 0, -15.5), (16, 4, -3.5), (0, 0, 1), front, seed + 4 + k, blood * 0.4))
        elif r == 'bent':
            b.append(part('arm', s, (12, 0, -8), (16, 4, -2), UP, front, seed + 4 + k, blood * 0.4, rows=12))
            b.append(part('arm', s, (12, 0, -2), (16, 4, 4), UP, front, seed + 6 + k, blood * 0.4, row_off=6, rows=12, rot=('y', -45, (14, 2, -2))))
        else:
            b.append(part('arm', s, (x0, 0, -8), (x1, 4, 4), UP, front, seed + 4 + k, blood * 0.4, rot=r))
    leg_rots = {'straight': (None, None), 'apart': (('y', -22.5, (6, 2, 4)), ('y', 22.5, (10, 2, 4))),
                'knee': (None, 'knee')}[legs]
    for k, (x0, x1) in enumerate(((4, 8), (8, 12))):
        name = 'right_leg' if k == 0 else 'left_leg'
        if name in missing:
            b.append(part('leg', s, (x0, 0, 4), (x1, 4, 9), UP, front, seed + 8 + k, 0.55, rows=12))
            b += stump((x0 + 0.4, 0.4, 9), (x1 - 0.4, 3.6, 10), seed + 50 + k)
            continue
        r = leg_rots[k]
        if r == 'knee':
            b.append(part('leg', s, (x0, 0, 4), (x1, 4, 10), UP, front, seed + 8 + k, blood * 0.3, rows=12, rot=('x', 22.5, (10, 0, 4))))
            b.append(part('leg', s, (x0, 0, 10), (x1, 4, 16), UP, front, seed + 10 + k, blood * 0.3, row_off=6, rows=12, rot=('x', -22.5, (10, 0, 16))))
        else:
            b.append(part('leg', s, (x0, 0, 4), (x1, 4, 16), UP, front, seed + 8 + k, blood * 0.3, rot=r))
    return b


def sitting_body(s, seed, blood, slump='side', wounds=(), knee=True):
    up, front = (0, 1, 0), (0, 0, -1)
    hrot = ('z', 22.5, (8, 14, 14)) if slump == 'side' else ('x', 22.5, (8, 14, 14))
    b = [part('head', s, (4, 14, 8), (12, 22, 16), up, front, seed, blood * 0.5, rot=hrot),
         hair_layer(s, (4, 14, 8), (12, 22, 16), up, front, seed + 1, rot=hrot),
         part('body', s, (4, 2, 12), (12, 14, 16), up, front, seed + 2, blood, wounds=wounds)]
    if s.coat:
        b.append(part('body', s, (4, 2, 12), (12, 14, 16), up, front, seed + 3, blood * 0.8, layer='outer', inflate=0.3, wounds=wounds))
    b.append(part('arm', s, (0, 2, 12), (4, 14, 16), up, front, seed + 4, blood * 0.4, rot=('z', -22.5, (2, 14, 14))))
    b.append(part('arm', s, (12, 8, 12), (16, 14, 16), up, front, seed + 5, blood * 0.4, rows=12))
    b.append(part('arm', s, (12, 2, 12), (16, 8, 16), up, front, seed + 6, blood * 0.4, row_off=6, rows=12, rot=('x', 45, (14, 8, 14))))
    legup = (0, 0, 1)
    legfront = (0, 1, 0)
    b.append(part('leg', s, (4, 0, 0), (8, 4, 12), legup, legfront, seed + 7, blood * 0.3))
    if knee:
        b.append(part('leg', s, (8, 0, 6), (12, 4, 12), legup, legfront, seed + 8, blood * 0.3, rows=12, rot=('x', 45, (10, 0, 12))))
        b.append(part('leg', s, (8, 0, 0), (12, 4, 6), legup, legfront, seed + 9, blood * 0.3, row_off=6, rows=12, rot=('x', -22.5, (10, 0, 6))))
    else:
        b.append(part('leg', s, (8, 0, 0), (12, 4, 12), legup, legfront, seed + 8, blood * 0.3))
    return b


def corpse_patient():
    s = Skin((96, 66, 42), (160, 196, 216), (196, 178, 164), None, sleeve=3, hem=3, eyes='closed', collar=(120, 160, 190))
    b = lying_body(s, 301, 0.22, head_rot=('y', 22.5, (8, 4, -8)), arms='bent', legs='knee', wounds=(((8, 4, -4), 2.5),))
    tape = Box((0.2, 3.6, -1), (3.8, 4.15, 1), M.solid((236, 236, 228), 0.03, seed=306))
    return b + [tape, pool((-2, 0.02, -16), (18, 0.08, 4), 305, 1.2, 0.5, 0.6)]


def corpse_doctor():
    s = Skin((40, 32, 28), (88, 124, 176), (52, 58, 72), (30, 28, 30), sleeve=11, coat=(230, 230, 224), eyes='open', collar=(70, 100, 150))
    b = lying_body(s, 311, 0.3, prone=True, arms='reach', legs='apart', wounds=(((7, 0, -4), 2.2), ((10, 0, 0), 1.6)))
    return b + [pool((0, 0.02, -16), (16, 0.08, 6), 314, 1.1, 0.5, 0.3)]


def corpse_sitting():
    s = Skin((122, 86, 52), (90, 104, 72), (64, 82, 128), (96, 74, 56), sleeve=11, eyes='open')
    b = sitting_body(s, 371, 0.25, 'side', wounds=(((5, 12, 12), 2.4),))
    b.append(wall_smear((2, 10, 15.9), (14, 30, 16), 374))
    b.append(pool((0, 0.02, 2), (16, 0.08, 16), 375, 1.0, 0.45, 0.7))
    return b


def corpse_slumped_doctor():
    s = Skin((36, 28, 24), (88, 148, 112), (88, 148, 112), (230, 230, 226), sleeve=4, eyes='closed', cap=(88, 148, 112), mask=(150, 200, 196))
    return sitting_body(s, 381, 0.3, 'down', wounds=(((9, 9, 12), 2.0),), knee=False) + [pool((1, 0.02, 0), (15, 0.08, 16), 386, 0.8, 0.5, 0.75)]


def corpse_legless():
    s = Skin((156, 104, 54), (74, 154, 144), (74, 154, 144), (230, 230, 226), sleeve=4, eyes='open', long_hair=True)
    b = lying_body(s, 321, 0.25, missing=('right_leg',), arms='spread', legs='straight')
    return b + [pool((-4, 0.02, -4), (12, 0.08, 16), 324, 0.9, 0.55, 0.45, trail=(0.62, 0.55))]


def corpse_torso():
    s = Skin((28, 24, 22), (46, 48, 56), (46, 48, 56), None, sleeve=4, eyes='open')
    b = [part('head', s, (4, 0, -13.4), (12, 8, -5.4), UP, FRONT, 331, 0.2, rot=('y', -22.5, (8, 4, -9.4))),
         hair_layer(s, (4, 0, -13.4), (12, 8, -5.4), UP, FRONT, 332, rot=('y', -22.5, (8, 4, -9.4))),
         part('body', s, (4, 0, -8), (12, 4, -1), UP, FRONT, 333, 0.45, rows=12),
         part('arm', s, (12, 0, -8), (16, 4, 4), UP, FRONT, 334, 0.3, rot=('y', 45, (14, 2, -7)))]
    b += stump((4.3, 0.3, -1), (11.7, 3.7, 0), 335)
    b += stump((0.5, 0.4, -8), (3.5, 3.6, -6.8), 336, end=-1)
    gut = M.solid((150, 70, 72), 0.18, seed=337)
    b.append(Box((5, 0, 0), (8, 2, 3), gut))
    b.append(Box((7, 0, 2), (10.5, 1.6, 5), gut))
    return b + [pool((-6, 0.02, -14), (22, 0.08, 14), 338, 1.4, 0.5, 0.55)]


def corpse_axe():
    s = Skin((70, 50, 34), (150, 36, 32), (64, 82, 128), (62, 46, 34), sleeve=11, check=(36, 30, 30), eyes='open')
    b = lying_body(s, 341, 0.15, arms='spread', legs='apart', head_rot=None)
    b[0] = part('head', s, (4, 0, -15.5), (12, 8, -7.5), UP, FRONT, 341, 0.3, wounds=(((8, 8, -12), 3.0),))
    wood = M.wood((150, 108, 66), (104, 70, 40), axis=1, seed=345)
    steel = M.rust_over(M.steel((150, 154, 158), seed=346), 0.25, seed=347)
    edge = M.decal(steel, lambda f, c: M.paint_where(c, f.pos[..., 1] < 6.6, (110, 14, 12)))
    b.append(Box((7.4, 7, -13.1), (8.6, 21, -11.9), wood, rot=('x', 22.5, (8, 7, -12.5))))
    b.append(Box((7.25, 5.6, -15.6), (8.75, 10, -11.9), edge, rot=('x', 22.5, (8, 7, -12.5))))
    return b + [pool((-2, 0.02, -16), (18, 0.08, 0), 348, 1.1, 0.5, 0.35)]


def body_bag():
    def bag_mat(f):
        c = np.asarray(M.rubber((26, 26, 28), seed=351)(f), dtype=float)[..., :3]
        fold = np.abs(np.sin(f.pos[..., 2] * 0.9 + fbm3(f.pos, 1.5, 352) * 3)) < 0.18
        c = np.where(fold[..., None], c * 0.65, c)
        c = c + np.where((fbm3(f.pos, 0.8, 353) > 0.7)[..., None], 14.0, 0.0)
        if f.name == 'up':
            zip_line = np.abs(f.pos[..., 0] - 9.5) < 0.3
            c = np.where(zip_line[..., None], np.where(((f.j % 2) == 0)[..., None], 150.0, 90.0) * np.ones(3), c)
        return c
    tag = M.decal(M.solid((226, 214, 170), 0.04, seed=354), lambda f, c: M.paint_where(c, (f.j % 2 == 1) & (f.i > 0), (70, 70, 70)))
    b = [Box((3, 0, -16), (13, 5, 16), bag_mat)]
    b.append(Box((4, 5, -15), (12, 6.6, -8), bag_mat))
    b.append(Box((3.6, 5, -7), (12.4, 6, 4), bag_mat))
    b.append(Box((4.2, 5, 5), (7.6, 5.6, 15), bag_mat))
    b.append(Box((8.4, 5, 5), (11.8, 5.6, 15), bag_mat))
    b.append(Box((12.8, 1, 13), (13.2, 3.6, 15.4), tag))
    hand_skin = Skin((0, 0, 0), (26, 26, 28), (0, 0, 0), None, sleeve=0)
    b.append(part('arm', hand_skin, (11, 4.4, -4.5), (15, 6.4, -1.5), (-1, 0, 0), (0, 1, 0), 355, rot=('z', -22.5, (11, 5.4, -3))))
    return b


def corpse_skeleton():
    s = Skin((52, 44, 36), (86, 74, 56), (68, 60, 48), (50, 40, 32), skin=(128, 132, 104), sleeve=4, hem=8, eyes='hollow', rotten=True)
    b = lying_body(s, 361, 0.1, head_rot=('y', -22.5, (8, 4, -8)), arms='bent', legs='apart')
    moss = M.decal(M.solid((60, 44, 34), 0.2, seed=365), lambda f, c: np.concatenate([c[..., :3], np.where(fbm3(f.pos, 1.5, 366) > 0.5, 210.0, 0.0)[..., None]], axis=-1))
    dirt = Box((0, 0.02, -16), (16, 0.08, 16), moss, skip=('north', 'south', 'east', 'west', 'down'))
    dirt.density = 2
    return b + [dirt]


CORPSES = {
    'corpse_patient': corpse_patient, 'corpse_doctor': corpse_doctor, 'corpse_sitting': corpse_sitting,
    'corpse_slumped_doctor': corpse_slumped_doctor, 'corpse_legless': corpse_legless, 'corpse_torso': corpse_torso,
    'corpse_axe': corpse_axe, 'body_bag': body_bag, 'corpse_skeleton': corpse_skeleton,
}


def concrete(seed, tone=(150, 148, 142)):
    def m(f):
        n = fbm3(f.pos, 0.8, seed)
        c = np.ones(f.pos.shape[:2] + (3,)) * C(tone) * (0.82 + 0.3 * n)[..., None]
        c = put(c, fbm3(f.pos, 0.35, seed + 1) > 0.72, C(tone) * 0.6)
        return c
    return m


def rebar_mat(seed):
    return M.rust_over(M.steel((96, 92, 88), seed=seed, dark=True), 0.55, seed=seed + 1)


def corpse_rubble():
    s = Skin((60, 44, 30), (140, 120, 90), (70, 66, 60), (52, 44, 38), sleeve=11, eyes='closed')
    b = lying_body(s, 391, 0.25, prone=True, arms='reach', legs='apart')
    rocks = [((1, 0, -9), (15, 5, -1), 392, (156, 154, 148), None),
             ((2, 0, -2), (14, 7.5, 6), 393, (140, 138, 132), ('z', 22.5, (8, 3, 2))),
             ((0, 0, 6), (9, 6, 15), 394, (128, 124, 118), None),
             ((8, 0, 7), (16, 4.5, 16), 395, (148, 140, 128), ('y', 22.5, (12, 2, 12))),
             ((4, 5, 1), (12, 9, 8), 396, (160, 158, 152), ('x', -22.5, (8, 7, 4))),
             ((-1, 0, -3), (3, 3, 3), 397, (120, 118, 114), None)]
    for lo, hi, seed, tone, rot in rocks:
        b.append(Box(lo, hi, concrete(seed, tone), rot=rot))
    b.append(Box((9, 6, 3), (9.8, 14, 3.8), rebar_mat(398), rot=('z', 22.5, (9.4, 6, 3.4))))
    b.append(Box((5, 7, 4), (5.8, 13, 4.8), rebar_mat(399), rot=('x', 22.5, (5.4, 7, 4.4))))
    dust = Box((-3, 0.02, -10), (19, 0.08, 18), M.decal(M.solid((132, 128, 120), 0.2, seed=400), lambda f, c: np.concatenate([c[..., :3], np.where(fbm3(f.pos, 1.2, 401) > 0.45, 230.0, 0.0)[..., None]], axis=-1)), skip=('north', 'south', 'east', 'west', 'down'))
    dust.density = 2
    return b + [dust, pool((0, 0.03, -16), (16, 0.09, -4), 402, 0.8, 0.5, 0.6)]


def corpse_rebar():
    s = Skin((30, 26, 22), (178, 130, 46), (52, 60, 74), (44, 36, 30), sleeve=11, eyes='open', collar=(200, 170, 60))
    b = lying_body(s, 411, 0.3, arms='spread', legs='knee', wounds=(((6, 4, -4), 2.2), ((10, 4, 1), 2.0)))
    for (x, z, rot) in ((6, -4.4, ('x', 22.5, (6.4, 0, -4))), (9.6, 0.6, ('z', -22.5, (10, 0, 1))), (3, 8, ('x', -22.5, (3.4, 0, 8.4)))):
        b.append(Box((x, -0.5, z), (x + 0.8, 17, z + 0.8), rebar_mat(412 + int(x)), rot=rot))
    b.append(Box((1, 0, 5), (6, 3, 11), concrete(415)))
    return b + [pool((-2, 0.02, -14), (18, 0.08, 8), 416, 1.2, 0.5, 0.55)]


def corpse_bitten():
    s = Skin((180, 150, 90), (70, 84, 120), (40, 42, 48), (210, 210, 206), sleeve=11, eyes='open')
    b = lying_body(s, 421, 0.35, head_rot=('y', 22.5, (8, 4, -8)), arms='bent', legs='apart', wounds=(((11, 4, -7), 3.2), ((5, 4, 0), 1.8)))
    b.append(Box((11.5, 3.6, -8.5), (14.5, 4.4, -5), M.solid((150, 22, 18), 0.15, seed=423)))
    b.append(Box((12.6, 4.4, -2), (13.4, 4.9, 3), M.solid((222, 212, 188), 0.04, seed=424)))
    return b + [pool((-2, 0.02, -16), (18, 0.08, 6), 425, 1.3, 0.6, 0.35)]


CORPSES.update({'corpse_rubble': corpse_rubble, 'corpse_rebar': corpse_rebar, 'corpse_bitten': corpse_bitten})


def pool_variant(kind):
    def m(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = (f.j + 0.5) / H
        seed = 600 + kind
        n = fbm3(f.pos * np.array([1, 0, 1]) + seed, 2.0, seed)
        fine = fbm3(f.pos, 0.6, seed + 1)
        if kind == 1:
            r = np.hypot(u - 0.5, v - 0.5) * 2 + (n - 0.5) * 0.5
            a = r < 0.82
        elif kind == 2:
            r = np.hypot((u - 0.5) * 2.6, (v - 0.5) * 0.9) * 2 + (n - 0.5) * 0.5
            a = (r < 0.9) | ((np.abs(u - 0.5 - 0.1 * np.sin(v * 9)) < 0.05 + 0.04 * n) & (v > 0.75))
        elif kind == 3:
            r = np.hypot(u - 0.4, v - 0.45) * 2.6 + (n - 0.5) * 0.5
            drops = np.zeros_like(a := r < 0.7)
            for k in range(14):
                cx, cy = rand2(np.array(k), np.array(1), seed), rand2(np.array(k), np.array(2), seed)
                rr = 0.02 + 0.05 * rand2(np.array(k), np.array(3), seed)
                drops |= np.hypot(u - cx, v - cy) < rr
            a = a | drops
        else:
            r1 = np.hypot(u - 0.32, v - 0.35) * 2.4 + (n - 0.5) * 0.5
            r2 = np.hypot(u - 0.68, v - 0.66) * 2.8 + (n - 0.5) * 0.5
            r = np.minimum(r1, r2)
            a = (r < 0.75) | ((np.abs((u - 0.32) - (v - 0.35)) < 0.05) & (u > 0.32) & (u < 0.68))
        c = np.where((r < 0.45)[..., None], BLOOD_DARK * (0.9 + 0.25 * fine)[..., None], BLOOD * (0.85 + 0.3 * fine)[..., None])
        c = np.where(((r > 0.62) & a)[..., None], C((96, 30, 24)) * (0.9 + 0.2 * fine)[..., None], c)
        c = put(c, (r < 0.4) & (np.abs((u - v) + 0.1) < 0.015), (168, 56, 52))
        return np.concatenate([c, np.where(a, 240.0, 0.0)[..., None]], axis=-1)
    b = Box((0, 0, 0), (16, 0.1, 16), m, skip=('north', 'south', 'east', 'west', 'down'))
    b.density = 2
    return [b]


def splatter_variant(kind):
    def m(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = (f.j + 0.5) / H
        seed = 700 + kind
        n = fbm3(f.pos, 1.2, seed)
        cx, cy = (0.5, 0.38) if kind == 1 else ((0.35, 0.3) if kind == 2 else (0.6, 0.5))
        r = np.hypot(u - cx, (v - cy) * 1.1)
        blot = (r + (n - 0.5) * 0.4) < (0.24 if kind != 3 else 0.14)
        ang = np.arctan2(v - cy, u - cx)
        rays = (np.cos(ang * (11 + kind * 3)) > 0.86) & (r < 0.45) & (fbm3(f.pos, 0.4, seed + 1) > 0.42)
        cols = np.floor(u * 16).astype(int)
        drip_len = 0.25 + 0.55 * rand2(cols, np.zeros_like(cols), seed + 2)
        drip = (rand2(cols, np.ones_like(cols), seed + 3) > 0.5) & (v > cy) & (v < cy + drip_len) & (np.abs(u - cx) < 0.3)
        hand = np.zeros_like(blot)
        if kind == 3:
            for k, (dx, dy) in enumerate(((-0.25, -0.15), (-0.18, -0.24), (-0.1, -0.27), (-0.02, -0.25), (0.08, -0.12))):
                hand |= np.hypot((u - 0.32 - dx * 0.5), (v - 0.35 - dy * 0.5) * 0.7) < 0.035
            hand |= np.hypot(u - 0.31, v - 0.4) < 0.08
        a = blot | rays | drip | hand
        c = BLOOD * (0.7 + 0.45 * n)[..., None]
        c = np.where((n > 0.62)[..., None], BLOOD_DARK, c)
        return np.concatenate([c, np.where(a, 235.0, 0.0)[..., None]], axis=-1)
    b = Box((0, 0, 15.85), (16, 16, 16), m, skip=('south', 'east', 'west', 'up', 'down'))
    b.density = 2
    return [b]


def writing_drips():
    def m(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = (f.j + 0.5) / H
        cols = np.floor(u * 32).astype(int)
        start = 0.42 + 0.08 * rand2(cols, np.zeros_like(cols), 801)
        length = 0.08 + 0.4 * rand2(cols, np.ones_like(cols), 802) ** 2
        drip = (rand2(cols, np.full_like(cols, 3), 803) > 0.55) & (v > start) & (v < start + length) & (np.abs(u - 0.5) < 0.48)
        blob = drip & (v > start + length - 0.025)
        c = np.where(blob[..., None], BLOOD_DARK, BLOOD * 0.8)
        return np.concatenate([c, np.where(drip, 225.0, 0.0)[..., None]], axis=-1)
    b = Box((0, 0, 15.88), (16, 16, 16), m, skip=('south', 'east', 'west', 'up', 'down'))
    b.density = 2
    return [b]


def corpse_inmate():
    s = Skin((40, 32, 26), (226, 110, 36), (226, 110, 36), (220, 220, 214), sleeve=4, eyes='open', collar=(200, 90, 30))
    b = sitting_body(s, 431, 0.28, 'side', wounds=(((6, 10, 12), 2.2),))
    b.append(pool((0, 0.02, 1), (16, 0.08, 16), 432, 1.0, 0.5, 0.7))
    return b


def corpse_guard():
    s = Skin((30, 24, 20), (36, 44, 64), (36, 44, 64), (24, 22, 22), sleeve=11, eyes='closed', collar=(28, 34, 50), belt=(20, 20, 20))
    b = lying_body(s, 441, 0.3, prone=True, arms='reach', legs='apart', wounds=(((8, 0, -3), 2.6),))
    vest = part('body', Skin((0, 0, 0), (48, 50, 46), (0, 0, 0), None, coat=(48, 50, 46)), (4, 0, -8), (12, 4, 2), UP, (0, -1, 0), 442, 0.2, layer='outer', inflate=0.45)
    return b + [vest, pool((-1, 0.02, -16), (17, 0.08, 6), 443, 1.1, 0.5, 0.4)]


CORPSES.update({'corpse_inmate': corpse_inmate, 'corpse_guard': corpse_guard})


def corpse_scientist():
    s = Skin((70, 54, 40), (120, 156, 196), (62, 64, 70), (56, 40, 30), sleeve=11, coat=(226, 228, 224), eyes='open', collar=(100, 136, 176))
    b = lying_body(s, 451, 0.32, arms='reach', legs='knee', head_rot=('y', -22.5, (8, 4, -8)), wounds=(((9, 4, -2), 2.6), ((5, 4, 4), 1.8)))
    clip = Box((3, 0.02, 6), (8, 0.3, 11), M.decal(M.solid((230, 226, 214), 0.04, seed=452), lambda f, c: M.shade_where(c, (f.name == 'up') & (f.j % 2 == 0), 0.78)))
    return b + [clip, pool((-1, 0.02, -15), (17, 0.08, 6), 453, 1.1, 0.5, 0.45)]


def corpse_hazmat():
    s = Skin((206, 172, 38), (206, 172, 38), (206, 172, 38), (34, 34, 34), sleeve=12, hem=12, eyes='closed', cap=(206, 172, 38), mask=(46, 48, 46), collar=(176, 146, 30), belt=(176, 146, 30))
    b = sitting_body(s, 461, 0.22, 'side', wounds=(((5, 12, 12), 2.0),))
    b.append(Box((9, 0, 3), (13, 3.5, 7), M.decal(M.painted((84, 92, 56), chip=0.1, seed=462), lambda f, c: M.shade_where(c, f.edge == 0, 0.7))))
    b.append(wall_smear((3, 12, 15.9), (13, 28, 16), 463))
    b.append(pool((0, 0.02, 1), (16, 0.08, 16), 464, 0.9, 0.5, 0.7))
    return b


def corpse_soldier():
    s = Skin((44, 34, 26), (96, 106, 66), (96, 106, 66), (70, 54, 38), sleeve=11, eyes='open', check=(66, 76, 46), collar=(84, 92, 60), cap=(82, 90, 58), belt=(54, 60, 40))
    b = lying_body(s, 471, 0.35, prone=False, arms='side', legs='apart', head_rot=('y', 22.5, (8, 4, -8)), wounds=(((8, 4, -5), 2.8), ((6, 4, 2), 2.0)))
    vest = part('body', Skin((0, 0, 0), (84, 92, 60), (0, 0, 0), None, coat=(84, 92, 60)), (4, 0, -8), (12, 4, 2), UP, (0, 1, 0), 472, 0.25, layer='outer', inflate=0.45)
    gun = [Box((13, 0, -10), (14.2, 1.2, 3), M.steel((48, 50, 52), seed=473, dark=True), rot=('y', 22.5, (13, 0, -3))),
           Box((13, 0, 3), (14.2, 1.6, 7), M.solid((60, 54, 44), 0.08, seed=474), rot=('y', 22.5, (13, 0, -3)))]
    return b + [vest] + gun + [pool((-2, 0.02, -16), (18, 0.08, 5), 475, 1.2, 0.5, 0.45)]


def corpse_soldier_sitting():
    s = Skin((44, 34, 26), (96, 106, 66), (96, 106, 66), (70, 54, 38), sleeve=11, eyes='closed', check=(66, 76, 46), collar=(84, 92, 60), cap=(82, 90, 58), belt=(54, 60, 40))
    b = sitting_body(s, 481, 0.3, 'down', wounds=(((8, 10, 12), 2.4),))
    b.append(Box((11.5, 0, 2), (12.7, 1.2, 14), M.steel((48, 50, 52), seed=482, dark=True), rot=('y', -22.5, (12, 0, 8))))
    b.append(wall_smear((2, 10, 15.9), (14, 26, 16), 483))
    b.append(pool((0, 0.02, 2), (16, 0.08, 16), 484, 1.0, 0.5, 0.7))
    return b


def corpse_irradiated():
    s = Skin((172, 176, 174), (172, 176, 174), (172, 176, 174), (28, 30, 30), sleeve=12, hem=12, eyes='closed', cap=(172, 176, 174), mask=(40, 42, 42),
             collar=(134, 138, 138), belt=(232, 120, 28))
    b = lying_body(s, 491, 0.12, prone=False, arms='reach', legs='apart', head_rot=('y', -22.5, (8, 4, -8)), wounds=(((8, 4, -4), 1.6),))
    meter = Box((12.5, 0, 2), (15, 1.4, 5.5), M.decal(M.painted((222, 180, 40), chip=0.08, seed=492), lambda f, c: M.paint_where(c, (f.name == 'up') & (f.j < 3), (40, 44, 40))))
    return b + [meter, pool((-1, 0.02, -15), (17, 0.08, 6), 493, 0.8, 0.5, 0.45)]


CORPSES.update({'corpse_scientist': corpse_scientist, 'corpse_hazmat': corpse_hazmat, 'corpse_soldier': corpse_soldier,
                'corpse_soldier_sitting': corpse_soldier_sitting, 'corpse_irradiated': corpse_irradiated})
