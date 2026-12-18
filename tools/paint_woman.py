import os
import sys

import numpy as np
from PIL import Image

W, H = 128, 64
CUBES = {
    'head': (0, 0, 8, 8, 8), 'hat': (32, 0, 8, 8, 8), 'body': (64, 0, 8, 12, 4), 'jacket': (88, 0, 8, 12, 4),
    'arm': (0, 16, 3, 6, 4), 'sleeve': (14, 16, 3, 6, 4), 'fore': (28, 16, 3, 6, 4), 'cuff': (42, 16, 3, 6, 4),
    'leg': (56, 16, 4, 6, 4), 'pant': (72, 16, 4, 6, 4), 'shin': (88, 16, 4, 6, 4), 'boot': (104, 16, 4, 6, 4),
    'bust': (0, 26, 7, 3, 2), 'bust_c': (18, 26, 7, 3, 2),
}
SIDES = ('front', 'west', 'east', 'back')
LIGHT = {'top': 1.06, 'bottom': 0.76, 'front': 1.0, 'back': 0.9, 'west': 0.94, 'east': 0.94}
ARM = (('arm', 0, 6), ('fore', 6, 12))
SLEEVE = (('sleeve', 0, 6), ('cuff', 6, 12))
LEG = (('leg', 0, 6), ('shin', 6, 12))
PANT = (('pant', 0, 6), ('boot', 6, 12))


def col(c):
    return np.array(c, dtype=float)


def tone(c, k):
    return tuple(float(min(255, v * k)) for v in c)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def rect(cube, face):
    u, v, w, h, d = CUBES[cube]
    return {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'west': (u, v + d, d, h), 'front': (u + d, v + d, w, h),
            'east': (u + d + w, v + d, d, h), 'back': (u + 2 * d + w, v + d, w, h)}[face]


class Canvas:
    def __init__(self, seed):
        self.img = np.zeros((H, W, 4))
        self.rng = np.random.default_rng(seed)
        self.noise = self.rng.random((H, W))
        k = 4
        coarse = self.rng.random((H // k + 2, W // k + 2))
        ys, xs = np.arange(H) / k, np.arange(W) / k
        y0, x0 = ys.astype(int), xs.astype(int)
        fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
        self.big = (coarse[y0][:, x0] * (1 - fx) * (1 - fy) + coarse[y0][:, x0 + 1] * fx * (1 - fy)
                    + coarse[y0 + 1][:, x0] * (1 - fx) * fy + coarse[y0 + 1][:, x0 + 1] * fx * fy)

    def paint(self, cube, material, sides=None, mask=None, grad=0.12, total=None, row0=0):
        for face in LIGHT:
            if sides is not None and face not in sides:
                continue
            x, y, w, h = rect(cube, face)
            rgb = material(self, x, y, w, h, face)
            k = np.full((h, w), LIGHT[face])
            if cube.startswith('bust') and face == 'top':
                k[:] = 0.96
            if cube.startswith('bust') and face == 'bottom':
                k[:] = 0.8
            if face in SIDES and w > 2:
                k[:, 0] *= 0.93
                k[:, -1] *= 0.93
            if face in SIDES:
                t = total or h
                k = k * np.linspace(1.04, 1.0 - grad, max(t, 2))[row0:row0 + h][:, None]
            rgb = shade(rgb, k)
            keep = np.ones((h, w), bool) if mask is None else mask(face, w, h)
            region = self.img[y:y + h, x:x + w]
            region[..., :3][keep] = np.clip(rgb, 0, 255)[keep]
            region[..., 3][keep] = 255

    def dot(self, cube, face, fx, fy, rgb, alpha=255):
        x, y, w, h = rect(cube, face)
        if 0 <= fx < w and 0 <= fy < h:
            self.img[y + fy, x + fx, :3] = rgb[:3]
            self.img[y + fy, x + fx, 3] = alpha

    def blend(self, cube, face, fx, fy, rgb, t):
        x, y, w, h = rect(cube, face)
        if 0 <= fx < w and 0 <= fy < h and self.img[y + fy, x + fx, 3] > 0:
            self.img[y + fy, x + fx, :3] = self.img[y + fy, x + fx, :3] * (1 - t) + col(rgb) * t

    def save(self, path):
        Image.fromarray(np.clip(self.img, 0, 255).astype(np.uint8), 'RGBA').save(path)


def shade(rgb, k):
    k = k[..., None] if np.ndim(k) == 2 else k
    out = rgb * k
    cool = np.clip(1.0 - k, 0, 1)
    warm = np.clip(k - 1.0, 0, 1)
    out = out + cool * np.array([-10.0, -4.0, 16.0]) + warm * np.array([14.0, 8.0, -6.0])
    return out


def grain(p, x, y, w, h, amount):
    return ((p.noise[y:y + h, x:x + w] - 0.5) * amount + (p.big[y:y + h, x:x + w] - 0.5) * amount * 0.9)[..., None]


def plain(base, var=8):
    base = col(base)
    return lambda p, x, y, w, h, face: base[None, None] + grain(p, x, y, w, h, var)


def cloth(base, var=14, dirt=0.15):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, var)
        d = np.clip((p.big[y:y + h, x:x + w] - (1 - dirt)) * 3, 0, 1)[..., None]
        return rgb * (1 - d * 0.28) + col((84, 72, 56)) * d * 0.28

    return m


def denim(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, 14)
        twill = ((np.arange(h)[:, None] + y) - (np.arange(w)[None, :] + x)) % 3 == 0
        rgb = rgb * np.where(twill, 1.07, 0.97)[..., None]
        fade = np.clip(p.big[y:y + h, x:x + w] - 0.55, 0, 1)[..., None] * 1.2
        return rgb * (1 - fade * 0.35) + col((160, 175, 195)) * fade * 0.35

    return m


def leather(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, 10)
        sheen = (((np.arange(w)[None, :] + x) * 2 + (np.arange(h)[:, None] + y)) % 7 == 0)[..., None]
        return np.where(sheen, rgb * 1.2 + 6, rgb)

    return m


def plaid(a, b, c):
    a, b, c = col(a), col(b), col(c)

    def m(p, x, y, w, h, face):
        xx = (np.arange(w)[None, :] + x) % 4
        yy = (np.arange(h)[:, None] + y) % 4
        bx, by = xx < 2, yy < 2
        rgb = np.where((bx & by)[..., None], c, np.where((bx | by)[..., None], b, a))
        return rgb + grain(p, x, y, w, h, 8)

    return m


def knit(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, 8)
        return rgb * np.where((np.arange(w)[None, :] + x) % 2 == 0, 1.05, 0.95)[..., None]

    return m


def hair_mat(base, light):
    base, light = col(base), col(light)

    def m(p, x, y, w, h, face):
        xs = np.arange(w)[None, :] + x
        ys = np.arange(h)[:, None] + y
        strand = ((xs + ys // 3) % 3 == 0)
        rgb = base[None, None] * np.where(strand, 1.14, 0.93)[..., None] + grain(p, x, y, w, h, 12)
        if face in ('front', 'west', 'east', 'back'):
            rgb = rgb * np.linspace(1.12, 0.82, h)[:, None, None]
        shine = (p.noise[y:y + h, x:x + w] > 0.86)[..., None]
        return np.where(shine, rgb * 0.6 + light * 0.4, rgb)

    return m


def rows(a, b):
    def mask(face, w, h):
        m = np.zeros((h, w), bool)
        m[max(a, 0):min(b, h)] = True
        return m

    return mask


class Woman:
    def __init__(self, seed, skin, eyes, lips, lash=(36, 26, 24)):
        self.p = Canvas(seed)
        self.skin, self.eyes, self.lips, self.lash = skin, eyes, lips, lash
        for cube in ('head', 'body', 'arm', 'fore', 'leg', 'shin', 'bust'):
            self.p.paint(cube, plain(skin, 7), grad=0.06)

    def chain(self, segs, material, a, b, sides=SIDES):
        for cube, s0, s1 in segs:
            lo, hi = max(a, s0), min(b, s1)
            if lo < hi:
                self.p.paint(cube, material, sides=sides, mask=rows(lo - s0, hi - s0), total=12, row0=s0)
        if a == 0:
            self.p.paint(segs[0][0], material, sides=('top',))
        if b >= 12:
            self.p.paint(segs[-1][0], material, sides=('bottom',))

    def face(self, blush=0.22, freckles=False):
        p, s = self.p, self.skin
        d = lambda fx, fy, c: p.dot('head', 'front', fx, fy, c)
        white = (236, 234, 230)
        d(1, 3, self.lash)
        d(2, 3, tone(self.lash, 1.2))
        d(5, 3, tone(self.lash, 1.2))
        d(6, 3, self.lash)
        d(0, 3, tone(self.lash, 1.6))
        d(7, 3, tone(self.lash, 1.6))
        d(1, 4, white)
        d(2, 4, self.eyes)
        d(5, 4, self.eyes)
        d(6, 4, white)
        d(3, 4, tone(s, 0.97))
        d(4, 4, tone(s, 0.97))
        d(3, 5, tone(s, 0.94))
        d(4, 5, tone(s, 0.88))
        d(3, 6, self.lips)
        d(4, 6, tone(self.lips, 0.9))
        d(1, 5, mix(s, (236, 126, 126), blush))
        d(6, 5, mix(s, (236, 126, 126), blush))
        d(3, 7, tone(s, 0.95))
        d(4, 7, tone(s, 0.93))
        if freckles:
            p.blend('head', 'front', 2, 5, (170, 104, 70), 0.35)
            p.blend('head', 'front', 5, 5, (170, 104, 70), 0.35)
        for side, ear in (('west', 4), ('east', 3)):
            p.dot('head', side, ear, 4, tone(s, 0.86))
            p.dot('head', side, ear, 5, tone(s, 0.9))

    def hair(self, color, light, style='long', fringe='side'):
        p = self.p
        mat = hair_mat(color, light)
        back = {'long': 8, 'bob': 7, 'pony': 6, 'bun': 6, 'curly': 7}[style]

        def head_mask(face, w, h):
            m = np.zeros((h, w), bool)
            if face == 'top':
                m[:] = True
            elif face == 'back':
                m[:back] = True
            elif face in ('west', 'east'):
                m[:3] = True
                rear = slice(0, 4) if face == 'west' else slice(4, 8)
                front = slice(4, 8) if face == 'west' else slice(0, 4)
                m[:back, rear] = True
                if style in ('long', 'bob', 'curly'):
                    m[:back - 1, front] = True
            elif face == 'front':
                m[:2] = True
                if fringe == 'side':
                    m[2, :3] = True
                    m[2, 7] = True
                elif fringe == 'bangs':
                    m[2, :] = True
                elif fringe == 'middle':
                    m[2, 0:2] = True
                    m[2, 6:8] = True
                    m[1, 3:5] = False
                if style in ('long', 'bob', 'curly'):
                    m[:back - (1 if style == 'long' else 2), 0] = True
                    m[:back - (1 if style == 'long' else 2), 7] = True
            return m

        p.paint('head', mat, mask=head_mask, grad=0.2)

        def hat_mask(face, w, h):
            m = np.zeros((h, w), bool)
            if face == 'top':
                m[:] = True
            elif face == 'back':
                m[:back] = True
                if style == 'pony':
                    m[:, :] = False
                    m[:3] = True
                    m[3:, 3:5] = True
            elif face in ('west', 'east'):
                m[:2] = True
                rear = slice(0, 4) if face == 'west' else slice(4, 8)
                m[:back - 1, rear] = True
                if style in ('long', 'curly'):
                    front = slice(4, 7) if face == 'west' else slice(1, 4)
                    m[:back - 2, front] = True
            elif face == 'front':
                m[:1] = True
                if fringe == 'side':
                    m[1, :4] = True
                elif fringe == 'bangs':
                    m[1, :] = True
                    m[2, ::2] = True
                if style in ('long', 'curly'):
                    m[:6, 0] = True
                    m[:6, 7] = True
            return m

        p.paint('hat', mat, mask=hat_mask, grad=0.2)
        if style == 'curly':
            x, y, w, h = rect('hat', 'top')
            p.img[y:y + h, x:x + w, :3] *= np.where(((np.arange(w)[None, :] + np.arange(h)[:, None]) % 2 == 0), 1.1, 0.9)[..., None]
        if style == 'long':
            for cube in ('body', 'jacket'):
                x, y, w, h = rect(cube, 'back')
                n = 5 if cube == 'body' else 6
                for fx in range(w):
                    length = n - (1 if fx in (0, w - 1) else 0) - (self.p.rng.integers(0, 2))
                    for fy in range(length):
                        self.p.img[y + fy, x + fx, :3] = mat(self.p, x + fx, y + fy, 1, 1, 'back')[0, 0] * (1.0 - fy * 0.03)
                        self.p.img[y + fy, x + fx, 3] = 255
        if style == 'pony':
            for cube in ('jacket',):
                x, y, w, h = rect(cube, 'back')
                for fy in range(4):
                    for fx in (3, 4):
                        if fy < 3 or fx == 3:
                            self.p.img[y + fy, x + fx, :3] = mat(self.p, x + fx, y + fy, 1, 1, 'back')[0, 0]
                            self.p.img[y + fy, x + fx, 3] = 255
            x, y, w, h = rect('hat', 'back')
            p.img[y + 2, x + 3:x + 5, :3] = np.array(tone(color, 0.45))
        if style == 'bun':
            x, y, w, h = rect('hat', 'top')
            for fy in range(4, 8):
                for fx in range(2, 6):
                    p.img[y + fy, x + fx, :3] = np.array(tone(color, 1.15 if (fx + fy) % 2 else 0.9))
            x, y, w, h = rect('hat', 'back')
            for fy in range(0, 3):
                for fx in range(2, 6):
                    p.img[y + fy, x + fx, :3] = np.array(tone(color, 1.1 if (fx + fy) % 2 else 0.85))
                    p.img[y + fy, x + fx, 3] = 255

    def top(self, material, bottom=9, sleeves=12, neck='u'):
        p = self.p
        p.paint('body', material, mask=rows(0, bottom), total=12)
        p.paint('body', material, sides=('top',))
        p.paint('bust', material, sides=('front', 'top', 'bottom', 'west', 'east'))
        if sleeves > 0:
            self.chain(ARM, material, 0, sleeves)
        if neck == 'u':
            for fx in (3, 4):
                p.dot('body', 'front', fx, 0, tone(self.skin, 1.0))
        elif neck == 'v':
            for fx in (3, 4):
                p.dot('body', 'front', fx, 0, tone(self.skin, 1.0))
            p.dot('body', 'front', 3, 1, tone(self.skin, 0.95))
        elif neck == 'wide':
            for fx in range(2, 6):
                p.dot('body', 'front', fx, 0, tone(self.skin, 1.0))

    def jacket(self, material, length=10, sleeves=11, open_front=True, trim=None):
        p = self.p

        def mask(face, w, h):
            m = np.zeros((h, w), bool)
            m[:length] = True
            if open_front and face == 'front':
                m[1:, 3:5] = False
                m[0, 3:5] = False
            if face == 'top':
                m[:] = True
                if open_front:
                    m[:, 3:5] = False
            return m

        p.paint('jacket', material, mask=mask, grad=0.16)

        def bmask(face, w, h):
            m = np.ones((h, w), bool)
            if open_front and face in ('front', 'top', 'bottom'):
                m[:, 1:6] = False
            return m

        p.paint('bust_c', material, mask=bmask)
        if sleeves:
            self.chain(SLEEVE, material, 0, sleeves)
        if trim is not None:
            for face in SIDES:
                x, y, w, h = rect('cuff', face)
                p.img[y + sleeves - 7, x:x + w, :3] = np.array(trim)
            if open_front:
                for fy in range(length):
                    p.dot('jacket', 'front', 2, fy, trim)
                    p.dot('jacket', 'front', 5, fy, trim)

    def pants(self, material, top=9):
        self.p.paint('body', material, mask=rows(top, 12), total=12, row0=0)
        self.p.paint('body', material, sides=('bottom',))
        self.chain(LEG, material, 0, 12)

    def skirt(self, material, length=4):
        p = self.p
        p.paint('body', material, mask=rows(9, 12), total=12)
        p.paint('jacket', material, sides=('front', 'back', 'west', 'east'), mask=rows(9, 12))
        self.chain(PANT, material, 0, length, sides=SIDES)
        x, y, w, h = rect('pant', 'front')
        for fx in range(w):
            p.img[y + length - 1, x + fx, :3] *= 0.85

    def tights(self, material):
        self.chain(LEG, material, 0, 12)

    def shoes(self, material, height=2, sole=(30, 28, 26), overlay=None, laces=None):
        p = self.p
        self.chain(LEG, material, 12 - height, 12)
        for face in SIDES:
            x, y, w, h = rect('shin', face)
            p.img[y + h - 1, x:x + w, :3] = np.array(sole)
        if overlay is not None:
            self.chain(PANT, overlay[0], 12 - overlay[1], 12 - overlay[1] + 1)
        if laces is not None:
            p.dot('shin', 'front', 1, 6 - height, laces)
            p.dot('shin', 'front', 2, 6 - height, laces)

    def belt(self, color, buckle=(186, 176, 140), row=9):
        p = self.p
        for face in SIDES:
            x, y, w, h = rect('body', face)
            for fx in range(w):
                p.img[y + row, x + fx, :3] = np.array(tone(color, 1.0 if fx % 3 else 0.85))
        p.dot('body', 'front', 3, row, buckle)
        p.dot('body', 'front', 4, row, tone(buckle, 0.8))


    def mul(self, cube, face, pts, k):
        x, y, w, h = rect(cube, face)
        for fx, fy in pts:
            if 0 <= fx < w and 0 <= fy < h and self.p.img[y + fy, x + fx, 3] > 0:
                self.p.img[y + fy, x + fx, :3] = np.clip(shade(self.p.img[y + fy, x + fx, :3], np.float64(k)), 0, 255)

    def put(self, cube, face, pts, rgb, jitter=6):
        for fx, fy in pts:
            c = tuple(v + self.p.rng.normal(0, jitter) for v in rgb)
            self.p.dot(cube, face, fx, fy, c)

    def jeans(self, worn=False, torn=None):
        for cube in ('leg', 'shin'):
            for face in ('west', 'east'):
                self.mul(cube, face, [(1, fy) for fy in range(6)], 1.12)
        self.mul('leg', 'front', [(0, 0), (1, 0), (0, 1)], 0.8)
        self.mul('leg', 'front', [(3, 0), (2, 0), (3, 1)], 0.8)
        self.mul('leg', 'back', [(1, 1), (2, 1), (1, 2), (2, 2)], 0.88)
        self.mul('leg', 'front', [(1, 5), (2, 5)], 0.88)
        self.mul('shin', 'front', [(1, 0), (2, 0), (1, 1)], 1.12 if worn else 1.05)
        self.mul('shin', 'back', [(0, 0), (1, 0), (2, 0), (3, 0)], 0.86)
        self.mul('leg', 'front', [(3, fy) for fy in range(2, 6)], 0.9)
        if torn:
            self.put('leg', 'front', [(1, 5), (2, 5)], self.skin, 4)
            self.put('leg', 'front', [(0, 5), (3, 5)], (226, 224, 214), 6)
            self.put('shin', 'front', [(1, 0)], (226, 224, 214), 6)

    def coat_details(self, pockets=True, zip_color=None, elbow=True):
        if pockets:
            for fx in (0, 1, 6, 7):
                self.mul('jacket', 'front', [(fx, 7)], 0.78)
                self.mul('jacket', 'front', [(fx, 8)], 0.92)
        if zip_color is not None:
            self.put('jacket', 'front', [(3, fy) for fy in range(10)], zip_color, 8)
        for face in SIDES:
            self.mul('sleeve', face, [(fx, 0) for fx in range(4)], 1.1)
            if elbow:
                self.mul('sleeve', face, [(fx, 5) for fx in range(4)], 0.86)
                self.mul('cuff', face, [(fx, 0) for fx in range(4)], 0.9)
        self.mul('jacket', 'front', [(0, fy) for fy in range(10)], 0.92)
        self.mul('jacket', 'back', [(fx, 9) for fx in range(8)], 0.88)
        self.mul('jacket', 'back', [(2, 4), (3, 5), (5, 4), (4, 5)], 0.9)

    def folds(self):
        self.mul('body', 'front', [(1, 7), (2, 8), (6, 7), (5, 8)], 0.88)
        self.mul('body', 'back', [(3, 8), (4, 8), (2, 2), (5, 2)], 0.9)
        for face in ('west', 'east'):
            self.mul('body', face, [(fx, 0) for fx in range(4)], 1.08)
        self.mul('arm', 'front', [(1, 5), (2, 5)], 0.92)

    def blood(self, cube, face, at, n=3):
        fx, fy = at
        pts = [(fx, fy)] + [(fx + int(self.p.rng.integers(-1, 2)), fy + int(self.p.rng.integers(0, 2))) for _ in range(n - 1)]
        for i, pt in enumerate(pts):
            self.put(cube, face, [pt], (92 - i * 8, 18, 16), 4)

    def dirt(self, cube, face, pts, k=0.8):
        x, y, w, h = rect(cube, face)
        for fx, fy in pts:
            if 0 <= fx < w and 0 <= fy < h and self.p.img[y + fy, x + fx, 3] > 0:
                c = self.p.img[y + fy, x + fx, :3]
                self.p.img[y + fy, x + fx, :3] = c * k + np.array((70, 58, 44)) * (1 - k)

    def bandage(self, cube, rows_, color=(222, 216, 200)):
        for face in SIDES:
            x, y, w, h = rect(cube, face)
            for fy in rows_:
                for fx in range(w):
                    tint = 1.0 if (fx + fy) % 3 else 0.86
                    self.p.img[y + fy, x + fx, :3] = np.array(tone(color, tint)) + self.p.rng.normal(0, 4, 3)
                    self.p.img[y + fy, x + fx, 3] = 255
        x, y, w, h = rect(cube, 'front')
        self.p.img[y + rows_[0], x + 1, :3] = np.array((150, 40, 36))

    def boots(self, color, laces=None):
        self.mul('shin', 'front', [(1, 5), (2, 5)], 1.15)
        self.mul('shin', 'front', [(0, 5), (3, 5)], 1.05)
        if laces is not None:
            self.put('shin', 'front', [(1, 3), (2, 4), (2, 3), (1, 4)], laces, 5)

    def strands(self, color, n=6):
        for face in ('west', 'east', 'back'):
            x, y, w, h = rect('hat', face)
            for fx in range(w):
                col_ = self.p.img[y:y + h, x + fx, 3]
                idx = np.nonzero(col_)[0]
                if len(idx) and self.p.rng.random() < 0.35 and idx[-1] + 1 < h:
                    self.p.img[y + idx[-1] + 1, x + fx, :3] = np.array(tone(color, 0.85))
                    self.p.img[y + idx[-1] + 1, x + fx, 3] = 255

    def detail(self):
        p, s = self.p, self.skin
        x, y, w, h = rect('body', 'front')
        for fx in range(1, 7):
            p.img[y + 3, x + fx, :3] *= 0.86
        p.img[y + 4, x + 1:x + 7, :3] *= 0.93
        for fy, fx in ((5, 2), (6, 2), (7, 5), (8, 5), (6, 6)):
            p.img[y + fy, x + fx, :3] *= 0.9
        for cube in ('leg', 'shin'):
            for face, edge in (('front', -1), ('west', -1), ('east', 0)):
                pass
        for cube in ('jacket', 'sleeve'):
            for face in SIDES:
                x, y, w, h = rect(cube, face)
                p.img[y:y + 1, x:x + w, :3] *= 1.08
        for face in ('west', 'east'):
            x, y, w, h = rect('body', face)
            p.img[y:y + 4, x:x + w, :3] *= 0.88
        x, y, w, h = rect('leg', 'front')
        p.img[y:y + 2, x + w - 1, :3] *= 0.85
        p.img[y + 5, x:x + w, :3] *= 0.92
        x, y, w, h = rect('shin', 'front')
        p.img[y, x + 1:x + 3, :3] *= 1.07
        for cube in ('fore', 'shin'):
            for face in SIDES:
                x, y, w, h = rect(cube, face)
                p.img[y, x:x + w, :3] *= 0.92
        x, y, w, h = rect('head', 'front')
        for fx in range(8):
            if p.img[y + 2, x + fx, 3] and (p.img[y + 2, x + fx, :3] > 60).all() and abs(p.img[y + 2, x + fx, 0] - s[0]) < 30:
                p.img[y + 2, x + fx, :3] *= 0.9
        for fx in range(8):
            for fy in range(8):
                c = p.img[y + fy, x + fx, :3]
                if abs(c[0] - s[0]) < 35 and abs(c[1] - s[1]) < 35:
                    if fx in (0, 7):
                        p.img[y + fy, x + fx, :3] *= 0.93

    def write(self, path):
        self.detail()
        self.p.save(path)


def elena():
    w = Woman(31, (212, 164, 130), (82, 136, 78), (188, 98, 94))
    w.face()
    w.top(cloth((132, 132, 128), 10), sleeves=0, neck='wide')
    w.pants(denim((60, 86, 128)))
    w.jeans(worn=True, torn=True)
    w.jacket(plaid((128, 32, 34), (86, 24, 26), (36, 26, 28)), length=10, sleeves=9)
    w.coat_details(pockets=True)
    w.belt((78, 54, 34))
    w.shoes(leather((98, 66, 42)), height=3, overlay=(leather((82, 56, 36)), 3))
    w.boots((98, 66, 42), laces=(62, 44, 30))
    w.folds()
    w.dirt('jacket', 'front', [(1, 8), (6, 9), (7, 8)])
    w.hair((72, 46, 30), (150, 106, 70), 'long', 'side')
    w.strands((72, 46, 30))
    return w


def grace():
    w = Woman(32, (240, 210, 188), (92, 150, 200), (214, 120, 126))
    w.face(blush=0.28)
    scrub = cloth((112, 178, 198), 8, 0.08)
    w.top(scrub, sleeves=3, neck='v')
    w.pants(cloth((104, 168, 188), 8, 0.1))
    w.mul('body', 'front', [(1, 5), (2, 5), (1, 6), (2, 6)], 0.88)
    w.jacket(knit((228, 224, 214)), length=10, sleeves=11, trim=(206, 202, 192))
    w.coat_details(pockets=True, elbow=False)
    w.p.dot('body', 'front', 5, 3, (44, 44, 48))
    w.p.dot('body', 'front', 5, 4, (44, 44, 48))
    w.p.dot('body', 'front', 6, 5, (160, 160, 166))
    w.put('body', 'front', [(2, 2)], (230, 230, 236), 2)
    w.put('body', 'front', [(2, 3)], (40, 120, 200), 2)
    w.shoes(cloth((236, 236, 232), 5, 0.2), height=2, sole=(196, 196, 192))
    w.folds()
    w.blood('jacket', 'front', (6, 8), 2)
    w.blood('body', 'front', (2, 7), 2)
    w.hair((218, 182, 108), (252, 232, 172), 'pony', 'middle')
    w.strands((218, 182, 108))
    return w


def mira():
    w = Woman(33, (230, 190, 158), (88, 58, 38), (178, 76, 82), lash=(20, 16, 16))
    w.face()
    w.top(cloth((156, 36, 44), 8), sleeves=0, neck='u')
    w.pants(denim((42, 46, 60)))
    w.jeans()
    w.jacket(leather((38, 36, 38)), length=8, sleeves=12, trim=(28, 26, 28))
    w.coat_details(pockets=False)
    for fy in range(1, 7):
        w.p.dot('jacket', 'front', 2, fy, (150, 150, 156) if fy % 2 else (110, 110, 116))
    w.put('jacket', 'front', [(1, 1), (6, 1)], (60, 58, 62), 3)
    w.belt((24, 22, 22), buckle=(160, 160, 166))
    w.shoes(leather((28, 26, 26)), height=4, sole=(14, 14, 14))
    w.boots((28, 26, 26))
    w.folds()
    w.dirt('pant', 'front', [(0, 8), (1, 9)])
    w.hair((30, 26, 28), (96, 92, 112), 'bob', 'bangs')
    w.strands((30, 26, 28))
    return w


def rachel():
    w = Woman(34, (244, 214, 194), (86, 136, 184), (206, 106, 102), lash=(112, 60, 38))
    w.face(blush=0.26, freckles=True)
    w.top(cloth((74, 76, 68), 8), sleeves=2, neck='u')
    w.pants(cloth((160, 144, 110), 12, 0.2))
    for face in ('west', 'east'):
        w.mul('leg', face, [(1, 2), (2, 2), (1, 3), (2, 3), (1, 4), (2, 4)], 0.86)
        w.mul('leg', face, [(1, 2), (2, 2)], 0.8)
    w.jacket(cloth((100, 106, 68), 14, 0.25), length=11, sleeves=11, trim=(82, 88, 56))
    w.coat_details(pockets=True, zip_color=(150, 150, 140))
    w.p.dot('sleeve', 'west', 1, 1, (186, 40, 36))
    w.p.dot('sleeve', 'west', 2, 1, (240, 240, 240))
    w.belt((64, 54, 40))
    w.shoes(leather((154, 116, 76)), height=3, laces=(96, 72, 44), overlay=(leather((134, 100, 64)), 3))
    w.boots((154, 116, 76), laces=(96, 72, 44))
    w.bandage('fore', [3, 4])
    w.folds()
    w.dirt('jacket', 'front', [(0, 10), (7, 9), (6, 10)])
    w.hair((180, 76, 38), (236, 140, 80), 'long', 'side')
    w.strands((180, 76, 38))
    return w


def amara():
    w = Woman(35, (126, 86, 64), (58, 38, 28), (114, 58, 56), lash=(16, 12, 12))
    w.face(blush=0.1)
    hood = cloth((212, 162, 50), 12, 0.18)
    w.top(hood, bottom=10, sleeves=12, neck='u')
    w.jacket(hood, length=10, sleeves=0, open_front=False)
    x, y, ww, h = rect('jacket', 'front')
    w.p.img[y:y + h, x:x + ww, 3] = 0
    for fx in range(1, 7):
        w.p.dot('body', 'front', fx, 6, (182, 138, 40))
        w.p.dot('body', 'front', fx, 7, (192, 146, 42))
    w.mul('body', 'front', [(1, 8), (6, 8)], 0.85)
    for pt in ((3, 1), (4, 1), (3, 2), (4, 3)):
        w.put('body', 'front', [pt], (238, 238, 234), 3)
    x, y, ww, h = rect('jacket', 'back')
    for fy in range(0, 3):
        for fx in range(1, 7):
            w.p.img[y + fy, x + fx, :3] = np.array(tone((212, 162, 50), 0.85 - fy * 0.05))
            w.p.img[y + fy, x + fx, 3] = 255
    w.pants(cloth((114, 116, 122), 10, 0.1), top=10)
    for face in ('west', 'east'):
        for cube in ('leg', 'shin'):
            x, y, ww, h = rect(cube, face)
            w.p.img[y:y + h, x + 2, :3] = np.array((226, 226, 226))
    w.mul('shin', 'front', [(1, 0), (2, 0)], 1.08)
    w.shoes(cloth((236, 236, 234), 5, 0.2), height=2, sole=(206, 206, 202))
    w.put('shin', 'front', [(1, 4), (2, 4)], (200, 60, 50), 4)
    w.bandage('fore', [5])
    w.folds()
    w.hair((36, 28, 26), (92, 70, 60), 'curly', 'none')
    w.strands((36, 28, 26))
    return w


def yuna():
    w = Woman(36, (240, 210, 186), (48, 36, 32), (206, 112, 120), lash=(18, 14, 14))
    w.face(blush=0.27)
    w.top(cloth((238, 238, 234), 6, 0.12), sleeves=12, neck='v')
    w.put('body', 'front', [(3, 2), (3, 4), (3, 6)], (200, 200, 206), 2)
    w.jacket(knit((100, 102, 110)), length=9, sleeves=11, trim=(82, 84, 92))
    w.coat_details(pockets=True, elbow=False)
    for fy in (2, 5, 8):
        w.p.dot('jacket', 'front', 2, fy, (214, 214, 218))
    navy = cloth((42, 48, 84), 8, 0.1)
    w.tights(plain((48, 44, 48), 5))
    w.skirt(navy, length=4)
    w.mul('pant', 'front', [(1, 1), (2, 2), (1, 3)], 0.86)
    w.mul('shin', 'front', [(1, 1)], 1.18)
    w.shoes(leather((24, 22, 24)), height=1, sole=(14, 14, 14))
    w.folds()
    w.dirt('jacket', 'front', [(6, 7), (7, 8)])
    w.blood('cuff', 'front', (1, 3), 2)
    w.hair((24, 22, 26), (80, 80, 106), 'long', 'bangs')
    w.strands((24, 22, 26))
    return w


def sara():
    w = Woman(37, (216, 172, 138), (118, 90, 58), (192, 102, 96))
    w.face()
    w.top(cloth((234, 230, 222), 6, 0.2), sleeves=2, neck='u')
    w.pants(cloth((88, 72, 56), 12, 0.22))
    for face in ('west', 'east'):
        w.mul('leg', face, [(1, 2), (2, 2), (1, 3), (2, 3)], 0.84)
    w.jacket(denim((90, 120, 160)), length=9, sleeves=10, trim=(72, 100, 140))
    w.coat_details(pockets=True)
    for fy in range(0, 9):
        w.p.dot('jacket', 'front', 1, fy, (46, 44, 40))
        w.p.dot('jacket', 'front', 6, fy, (46, 44, 40))
    w.put('jacket', 'front', [(1, 4), (6, 4)], (150, 150, 140), 4)
    x, y, ww, h = rect('jacket', 'back')
    for fy in range(1, 9):
        for fx in range(1, 7):
            w.p.img[y + fy, x + fx, :3] = np.array(tone((98, 104, 74), 1.0 if (fx + fy) % 3 else 0.88))
    for fx in range(2, 6):
        w.p.img[y + 5, x + fx, :3] = np.array((78, 84, 58))
    w.p.img[y + 2, x + 3:x + 5, :3] = np.array((150, 150, 140))
    w.belt((44, 36, 30))
    w.shoes(leather((74, 56, 42)), height=3, laces=(166, 146, 106), overlay=(leather((64, 48, 36)), 3))
    w.boots((74, 56, 42), laces=(166, 146, 106))
    w.folds()
    w.dirt('pant', 'front', [(0, 7), (1, 8), (3, 9)])
    w.hair((130, 94, 58), (200, 156, 104), 'pony', 'side')
    w.strands((130, 94, 58))
    return w


OUTFITS = [elena, grace, mira, rachel, amara, yuna, sara]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(OUTFITS):
        fn().write(os.path.join(out, 'survivor_%d.png' % i))
