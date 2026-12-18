import os
import sys

import numpy as np
from PIL import Image

S = 2
W, H = 128, 64

CUBES = {
    'head': (0, 0, 8, 8, 8),
    'hat': (32, 0, 8, 8, 8),
    'body': (64, 0, 8, 12, 4),
    'jacket': (88, 0, 8, 12, 4),
    'arm': (0, 16, 3, 6, 4),
    'sleeve': (14, 16, 3, 6, 4),
    'fore': (28, 16, 3, 6, 4),
    'cuff': (42, 16, 3, 6, 4),
    'leg': (56, 16, 4, 6, 4),
    'pant': (72, 16, 4, 6, 4),
    'shin': (88, 16, 4, 6, 4),
    'boot': (104, 16, 4, 6, 4),
    'bust': (0, 26, 7, 3, 2),
    'bust_cloth': (18, 26, 7, 3, 2),
    'hair_back': (36, 26, 8, 8, 2),
    'ponytail': (56, 26, 2, 7, 2),
}
SIDES = ('front', 'west', 'east', 'back')
SHADE = {'top': 1.08, 'bottom': 0.74, 'front': 1.0, 'back': 0.88, 'west': 0.93, 'east': 0.93}


def rect(cube, face):
    u, v, w, h, d = CUBES[cube]
    r = {
        'top': (u + d, v, w, d),
        'bottom': (u + d + w, v, w, d),
        'west': (u, v + d, d, h),
        'front': (u + d, v + d, w, h),
        'east': (u + d + w, v + d, d, h),
        'back': (u + 2 * d + w, v + d, w, h),
    }[face]
    return tuple(int(round(k * S)) for k in r)


def col(c):
    return np.array(c, dtype=float)


def tone(c, k):
    return tuple(float(min(255, v * k)) for v in c)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


class Canvas:
    def __init__(self, seed):
        self.img = np.zeros((H * S, W * S, 4))
        self.rng = np.random.default_rng(seed)
        self.noise = self.rng.random((H * S, W * S))
        k = 6
        coarse = self.rng.random((H * S // k + 2, W * S // k + 2))
        ys = np.arange(H * S) / k
        xs = np.arange(W * S) / k
        y0, x0 = ys.astype(int), xs.astype(int)
        fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
        self.big = (coarse[y0][:, x0] * (1 - fx) * (1 - fy) + coarse[y0][:, x0 + 1] * fx * (1 - fy)
                    + coarse[y0 + 1][:, x0] * (1 - fx) * fy + coarse[y0 + 1][:, x0 + 1] * fx * fy)

    def paint(self, cube, material, sides=None, mask=None, grad=0.14, shade=True):
        for face in SHADE:
            if sides is not None and face not in sides:
                continue
            x, y, w, h = rect(cube, face)
            rgb = material(self, x, y, w, h, face)
            if shade:
                k = SHADE[face]
                if cube.startswith('bust') and face == 'top':
                    k = 0.9
                if cube.startswith('bust') and face == 'bottom':
                    k = 0.6
                if face in SIDES:
                    k = k * np.linspace(1.04, 1.0 - grad, h)[:, None]
                rgb = rgb * (k if np.ndim(k) == 0 else k[..., None])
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
            cur = self.img[y + fy, x + fx, :3]
            self.img[y + fy, x + fx, :3] = cur * (1 - t) + col(rgb) * t

    def get(self, cube, face, fx, fy):
        x, y, w, h = rect(cube, face)
        return tuple(self.img[y + fy, x + fx, :3])

    def clear(self, cube):
        for face in SHADE:
            x, y, w, h = rect(cube, face)
            self.img[y:y + h, x:x + w] = 0

    def save(self, path):
        Image.fromarray(self.img.astype(np.uint8), 'RGBA').save(path)


def grain(p, x, y, w, h, amount):
    return ((p.noise[y:y + h, x:x + w] - 0.5) * amount + (p.big[y:y + h, x:x + w] - 0.5) * amount * 0.8)[..., None]


def skin_mat(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        return base[None, None] + grain(p, x, y, w, h, 7)

    return m


def cloth(base, amount=14, weave=0.03, dirt=0.15):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, amount)
        check = ((np.arange(h)[:, None] + np.arange(w)[None, :] + x + y) % 2 == 0)
        rgb = rgb * np.where(check, 1 + weave, 1 - weave)[..., None]
        d = np.clip((p.big[y:y + h, x:x + w] - (1 - dirt)) * 3, 0, 1)[..., None]
        return rgb * (1 - d * 0.3) + col((84, 72, 56)) * d * 0.3

    return m


def denim(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, 14)
        twill = ((np.arange(h)[:, None] + y) - (np.arange(w)[None, :] + x)) % 3 == 0
        rgb = rgb * np.where(twill, 1.09, 0.97)[..., None]
        fade = np.clip(p.big[y:y + h, x:x + w] - 0.5, 0, 1)[..., None] * 1.3
        return rgb * (1 - fade * 0.35) + col((160, 175, 195)) * fade * 0.35

    return m


def leather(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, 10)
        crease = (p.noise[y:y + h, x:x + w] > 0.86)[..., None]
        sheen = (((np.arange(w)[None, :] + x) * 2 + (np.arange(h)[:, None] + y)) % 9 == 0)[..., None]
        rgb = np.where(sheen, rgb * 1.25 + 8, rgb)
        return np.where(crease, rgb * 0.8, rgb)

    return m


def plaid(a, b, c):
    a, b, c = col(a), col(b), col(c)

    def m(p, x, y, w, h, face):
        xx = (np.arange(w)[None, :] + x) % 8
        yy = (np.arange(h)[:, None] + y) % 8
        band_x = xx < 3
        band_y = yy < 3
        rgb = np.where((band_x & band_y)[..., None], c, np.where((band_x | band_y)[..., None], b, a))
        line = ((xx == 5) | (yy == 5))[..., None]
        rgb = np.where(line, rgb * 0.75 + 40, rgb)
        return rgb + grain(p, x, y, w, h, 8)

    return m


def knit(base):
    base = col(base)

    def m(p, x, y, w, h, face):
        rgb = base[None, None] + grain(p, x, y, w, h, 8)
        rib = ((np.arange(w)[None, :] + x) % 2 == 0)
        return rgb * np.where(rib, 1.06, 0.95)[..., None]

    return m


def hair_mat(base, light=None):
    base = col(base)
    light = col(light) if light is not None else base * 1.35 + 12

    def m(p, x, y, w, h, face):
        xs = np.arange(w)[None, :] + x
        ys = np.arange(h)[:, None] + y
        strand = np.sin(xs * 1.7 + np.sin(ys * 0.35 + xs * 0.2) * 1.4)
        rgb = base[None, None] * (0.9 + strand[..., None] * 0.08) + grain(p, x, y, w, h, 10)
        shine = np.clip(np.sin(ys * 0.45 + xs * 0.12) - 0.75, 0, 1)[..., None] * 3.0
        rgb = rgb * (1 - shine * 0.35) + light * shine * 0.35
        dark = (p.noise[y:y + h, x:x + w] < 0.12)[..., None]
        return np.where(dark, rgb * 0.8, rgb)

    return m


def rows(a, b):
    def mask(face, w, h):
        m = np.zeros((h, w), bool)
        m[max(a, 0):min(b, h)] = True
        return m

    return mask


def only(*faces_):
    def mask(face, w, h):
        return np.full((h, w), face in faces_)

    return mask


class Woman:
    def __init__(self, seed, skin, eyes, brow, lips, blush=0.12):
        self.p = Canvas(seed)
        self.skin = skin
        self.eyes = eyes
        self.brow = brow
        self.lips = lips
        self.blush = blush
        for cube in ('head', 'body', 'arm', 'fore', 'leg', 'shin', 'bust'):
            self.p.paint(cube, skin_mat(skin), grad=0.06)

    def face(self, freckles=False, lashes=(34, 24, 22), lid=None):
        p, s = self.p, self.skin
        white = (240, 236, 232)
        d = lambda fx, fy, c: p.dot('head', 'front', fx, fy, c)
        for x0, outer, inner, step in ((2, 1, 6, 1), (10, 14, 9, -1)):
            cols = [x0, x0 + 1, x0 + 2, x0 + 3]
            for fx in cols:
                d(fx, 6, lashes)
            d(outer, 6, tone(lashes, 1.3))
            d(outer, 5, tone(lashes, 1.7))
            d(cols[0], 7, white)
            d(cols[3], 7, white)
            d(cols[0], 8, tone(white, 0.88))
            d(cols[3], 8, tone(white, 0.88))
            for fx in cols[1:3]:
                d(fx, 7, self.eyes)
                d(fx, 8, tone(self.eyes, 0.78))
            d(cols[2] if step == 1 else cols[1], 8, tone(self.eyes, 0.42))
            d(cols[2] if step == 1 else cols[1], 7, tone(self.eyes, 0.62))
            p.blend('head', 'front', cols[1] if step == 1 else cols[2], 7, (255, 255, 255), 0.6)
            for fx in cols:
                d(fx, 9, tone(s, 0.94))
            for fx in cols[1:]:
                d(fx if step == 1 else 2 * x0 + 3 - fx, 4, self.brow)
            d(outer, 4, mix(self.brow, s, 0.35))
            d(inner if step == 1 else inner, 5, mix(self.brow, s, 0.55))
        d(8, 9, tone(s, 0.95))
        d(8, 10, tone(s, 0.9))
        d(7, 10, tone(s, 1.04))
        d(7, 11, tone(s, 0.86))
        d(8, 11, tone(s, 0.82))
        for fx in (6, 7, 8, 9):
            d(fx, 12, tone(self.lips, 0.92))
            d(fx, 13, tone(self.lips, 1.08))
        d(7, 12, tone(self.lips, 0.78))
        d(8, 12, tone(self.lips, 0.78))
        p.blend('head', 'front', 7, 13, (255, 255, 255), 0.14)
        d(5, 12, tone(s, 0.9))
        d(10, 12, tone(s, 0.9))
        for fx in range(5, 11):
            p.blend('head', 'front', fx, 15, tone(s, 0.86), 0.5)
        for fx, fy in ((2, 10), (3, 10), (4, 10), (2, 11), (3, 11), (11, 10), (12, 10), (13, 10), (12, 11), (13, 11)):
            p.blend('head', 'front', fx, fy, (232, 120, 120), self.blush)
        if freckles:
            for fx, fy in ((3, 10), (5, 10), (4, 11), (6, 9), (9, 9), (11, 10), (10, 11), (12, 10), (7, 9), (8, 9)):
                p.blend("head", "front", fx, fy, (160, 96, 64), 0.25)
        for side, ear in (('west', 7), ('east', 8)):
            for fy in (8, 9, 10):
                p.dot('head', side, ear, fy, tone(s, 0.84 if fy == 9 else 0.9))
        for side in ('west', 'east', 'back'):
            for fx in range(16):
                p.blend('head', side, fx, 15, tone(s, 0.8), 0.35)

    def hair(self, color, style='long', fringe='side', light=None, part=7):
        p = self.p
        mat = hair_mat(color, light)
        rng = p.rng
        back = {'long': 16, 'bob': 13, 'pony': 10, 'bun': 10, 'curly': 12}[style]
        side = {'long': 14, 'bob': 12, 'pony': 6, 'bun': 6, 'curly': 11}[style]

        def head_mask(face, w, h):
            m = np.zeros((h, w), bool)
            if face == 'top':
                m[:] = True
            elif face == 'back':
                m[:back] = True
            elif face in ('west', 'east'):
                m[:5] = True
                rear = slice(0, 8) if face == 'west' else slice(8, 16)
                m[:side, rear] = True
                front = slice(8, 16) if face == 'west' else slice(0, 8)
                fr = np.zeros(8, int)
                for i in range(8):
                    fr[i] = 5 + (side - 5) * max(0, 7 - i) // 7 if style in ('long', 'bob', 'curly') else 5
                cols = np.arange(16)[front]
                for i, cx in enumerate(cols):
                    k = i if face == 'east' else 7 - i
                    m[:fr[k], cx] = True
            elif face == 'front':
                m[:2] = True
                if fringe == 'side':
                    for fx in range(16):
                        depth = 2 + max(0, (part - fx)) // 2 if fx < part else 2 + (1 if fx > 13 else 0)
                        m[:min(depth + (1 if rng.random() < 0.3 else 0), 6), fx] = True
                elif fringe == 'bangs':
                    m[:4] = True
                    for fx in range(16):
                        if rng.random() < 0.5:
                            m[4, fx] = True
                elif fringe == 'middle':
                    for fx in range(16):
                        d = abs(fx - 7.5)
                        m[:int(2 + max(0, 4 - d)), fx] = True
                    m[:3, 7:9] = False
                    m[:1, 7:9] = True
                elif fringe == 'back':
                    m[:2] = True
                for fx in (0, 15):
                    m[:min(12, side), fx] = style in ('long', 'bob', 'curly')
                    m[:3, fx] = True
            return m

        p.paint('head', mat, mask=head_mask, grad=0.25)

        def hat_mask(face, w, h):
            m = np.zeros((h, w), bool)
            if face == 'top':
                m[:] = True
            elif face == 'back':
                m[:back - 1] = True
            elif face in ('west', 'east'):
                m[:3] = True
                rear = slice(0, 10) if face == 'west' else slice(6, 16)
                m[:max(3, side - 2), rear] = True
            elif face == 'front':
                m[:1] = True
                if style == 'curly':
                    m[:2] = True
            return m

        if style == 'curly':
            def curls(p_, x, y, w, h, face):
                base = mat(p_, x, y, w, h, face)
                c = ((np.arange(w)[None, :] + x) % 3 == 0) ^ ((np.arange(h)[:, None] + y) % 3 == 0)
                return base * np.where(c, 1.12, 0.92)[..., None]

            p.paint('hat', curls, mask=hat_mask, grad=0.2)
        else:
            p.paint('hat', mat, mask=hat_mask, grad=0.2)
        for fx in range(16):
            for face in ('west', 'east', 'back'):
                x, y, w, h = rect('hat', face)
                for fy in range(h - 1, -1, -1):
                    if p.img[y + fy, x + fx, 3] > 0:
                        if rng.random() < 0.5:
                            p.img[y + fy, x + fx, 3] = 0
                        break
        if style in ('long', 'curly'):
            p.paint('hair_back', mat, grad=0.3)

            def ragged(face, w, h):
                m = np.zeros((h, w), bool)
                for fx in range(w):
                    cut = h - (rng.integers(0, 3) if face in SIDES else 0)
                    m[cut:, fx] = True
                return m

            for face in SIDES:
                x, y, w, h = rect('hair_back', face)
                cut = ragged(face, w, h)
                p.img[y:y + h, x:x + w, 3][cut] = 0
        if style == 'pony':
            p.paint('ponytail', mat, grad=0.3)
            for face in SIDES:
                x, y, w, h = rect('ponytail', face)
                p.img[y + h - 1, x + 1:x + w - 1, 3] = 0
                p.img[y + h - 1, x, 3] = 0
                p.img[y + h - 1, x + w - 1, 3] = 0
            x, y, w, h = rect('ponytail', 'front')
            band = tone(color, 0.5)
            for face in SIDES:
                for fx in range(rect('ponytail', face)[2]):
                    p.dot('ponytail', face, fx, 0, band)
                    p.dot('ponytail', face, fx, 1, band)
        if style == 'bun':
            for face in ('top', 'back'):
                x, y, w, h = rect('hat', face)
                cx, cy = w // 2, (h // 2 if face == 'top' else 4)
                for fy in range(h):
                    for fx in range(w):
                        if (fx - cx + 0.5) ** 2 + (fy - cy + 0.5) ** 2 < (12 if face == 'top' else 8):
                            p.img[y + fy, x + fx, :3] = np.array(tone(color, 1.1 if (fx + fy) % 3 else 0.85))
                            p.img[y + fy, x + fx, 3] = 255

    def neckline(self, top, depth=3, width=6, shape='v'):
        p = self.p
        x, y, w, h = rect('body', 'front')
        for fy in range(depth):
            half = width // 2 - (fy if shape == 'v' else 0)
            for fx in range(8 - half, 8 + half):
                p.img[y + fy, x + fx, :3] = np.array(tone(self.skin, 1.0 - fy * 0.03))
        for fy in range(2):
            p.dot('body', 'front', 7 + fy % 2, depth + 1 + fy, tone(top, 0.85))

    def top(self, material, cover=(0, 24), sleeve=12, collar=None):
        p = self.p
        p.paint('body', material, mask=rows(*cover))
        p.paint('bust', material, sides=('front', 'top', 'bottom', 'west', 'east'))
        if sleeve > 0:
            p.paint('arm', material, sides=SIDES + ('top',), mask=rows(0, min(sleeve, 12)))
            if sleeve > 12:
                p.paint('fore', material, sides=SIDES, mask=rows(0, sleeve - 12))

    def outer(self, material, open_front=True, length=24, sleeves=True, sleeve_len=24, cuff=None):
        p = self.p

        def mask(face, w, h):
            m = np.zeros((h, w), bool)
            m[:length] = True
            if open_front and face == 'front':
                m[2:, 5:11] = False
                m[:2, 6:10] = False
            if face == 'bottom':
                m[:] = True
                if open_front:
                    m[:3, 5:11] = False
            return m

        p.paint('jacket', material, mask=mask, grad=0.18)
        if open_front:
            def bm(face, w, h):
                m = np.zeros((h, w), bool)
                if face in ('west', 'east'):
                    m[:] = True
                if face == 'front':
                    m[:, :3] = True
                    m[:, -3:] = True
                if face == 'top':
                    m[:, :3] = True
                    m[:, -3:] = True
                return m

            p.paint('bust_cloth', material, mask=bm)
        else:
            p.paint('bust_cloth', material, sides=('front', 'top', 'west', 'east', 'bottom'))
        if sleeves:
            p.paint('sleeve', material, sides=SIDES + ('top',), mask=rows(0, min(sleeve_len, 12)))
            if sleeve_len > 12:
                p.paint('cuff', material, sides=SIDES + ('bottom',), mask=rows(0, sleeve_len - 12))
            if cuff is not None and sleeve_len > 12:
                for face in SIDES:
                    x, y, w, h = rect('cuff', face)
                    for fx in range(w):
                        p.dot('cuff', face, fx, sleeve_len - 13, cuff)
                        p.dot('cuff', face, fx, sleeve_len - 14, cuff)

    def pants(self, material, length=24):
        p = self.p
        p.paint('body', material, mask=rows(18, 24))
        p.paint('leg', material, sides=SIDES + ('top',))
        p.paint('shin', material, sides=SIDES, mask=rows(0, max(0, length - 12)))

    def skirt(self, material, tights=None):
        p = self.p
        p.paint('body', material, mask=rows(17, 24))
        p.paint('pant', material, sides=SIDES + ('top',), mask=rows(0, 10))
        p.paint('jacket', material, sides=('front', 'back', 'west', 'east', 'bottom'), mask=rows(17, 24))
        if tights is not None:
            for cube in ('leg', 'shin'):
                p.paint(cube, tights, sides=SIDES + ('top', 'bottom'))

    def shoes(self, material, height=4, sole=(30, 28, 26), laces=None, overlay=False):
        p = self.p
        cube = 'boot' if overlay else 'shin'
        p.paint(cube, material, sides=SIDES, mask=rows(12 - height, 12))
        p.paint('shin', material, sides=('bottom',))
        for face in SIDES:
            for fx in range(8):
                p.dot(cube, face, fx, 11, sole)
        if laces is not None:
            for fy in range(12 - height + 1, 10, 2):
                for fx in (3, 4):
                    p.dot(cube, 'front', fx, fy, laces)

    def belt(self, color, row=18, buckle=(190, 180, 150)):
        p = self.p
        for face in SIDES:
            for fx in range(rect('body', face)[2]):
                p.dot('body', face, fx, row, tone(color, 0.9 if fx % 4 == 0 else 1.0))
                p.dot('body', face, fx, row + 1, tone(color, 0.8))
        for fx in (7, 8):
            p.dot('body', 'front', fx, row, buckle)
            p.dot('body', 'front', fx, row + 1, tone(buckle, 0.8))

    def hands(self):
        p = self.p
        for face in SIDES:
            for fx in range(rect('fore', face)[2]):
                p.dot('fore', face, fx, 11, tone(self.skin, 0.88))

    def write(self, path):
        self.p.save(path)


def elena():
    w = Woman(11, (206, 158, 124), (74, 120, 70), (64, 42, 30), (178, 92, 88))
    w.face()
    tank = cloth((128, 128, 124), 10)
    w.top(tank, cover=(0, 18), sleeve=0)
    w.neckline((128, 128, 124), depth=3, width=8, shape='u')
    flannel = plaid((122, 28, 30), (78, 20, 22), (30, 22, 24))
    w.outer(flannel, open_front=True, length=17, sleeve_len=17, cuff=(90, 22, 24))
    w.pants(denim((58, 82, 122)))
    w.belt((70, 48, 30))
    w.shoes(leather((92, 62, 38)), height=5, laces=(60, 44, 30), overlay=True)
    w.hands()
    w.hair((66, 40, 26), 'long', 'side', light=(128, 90, 60), part=10)
    return w


def grace():
    w = Woman(12, (238, 204, 182), (86, 140, 190), (150, 116, 70), (204, 112, 118), blush=0.16)
    w.face()
    scrub = cloth((112, 176, 196), 8, 0.02, 0.08)
    w.top(scrub, cover=(0, 18), sleeve=6)
    w.neckline((112, 176, 196), depth=4, width=6, shape='v')
    p = w.p
    p.dot('body', 'front', 3, 9, (90, 150, 172))
    p.dot('body', 'front', 4, 9, (90, 150, 172))
    for fx in range(2, 6):
        p.dot('body', 'front', fx, 10, (92, 152, 174))
    cardigan = knit((226, 222, 212))
    w.outer(cardigan, open_front=True, length=19, sleeve_len=20, cuff=(200, 196, 186))
    w.pants(cloth((104, 168, 188), 8, 0.02, 0.1))
    w.shoes(cloth((236, 236, 232), 6, 0.0, 0.25), height=3, sole=(200, 200, 196), overlay=True)
    w.hands()
    for fy in range(4, 10):
        p.dot('body', 'front', 9, fy, (40, 40, 44))
    p.dot('body', 'front', 10, 10, (150, 150, 156))
    w.hair((212, 176, 104), 'pony', 'middle', light=(246, 224, 160))
    return w


def mira():
    w = Woman(13, (226, 184, 152), (78, 52, 34), (34, 26, 24), (168, 70, 76))
    w.face(lashes=(20, 16, 16))
    red = cloth((150, 34, 40), 8)
    w.top(red, cover=(0, 18), sleeve=0)
    w.neckline((150, 34, 40), depth=3, width=6, shape='u')
    w.outer(leather((34, 32, 34)), open_front=True, length=18, sleeve_len=22, cuff=(24, 22, 24))
    p = w.p
    for fy in range(2, 16):
        p.dot('jacket', 'front', 4, fy, (150, 150, 156))
    p.dot('jacket', 'front', 2, 9, (110, 110, 116))
    w.pants(denim((40, 44, 58)))
    w.belt((24, 22, 22), buckle=(160, 160, 166))
    w.shoes(leather((26, 24, 24)), height=6, sole=(14, 14, 14), overlay=True)
    w.hands()
    w.hair((26, 22, 24), 'bob', 'bangs', light=(80, 76, 92))
    return w


def rachel():
    w = Woman(14, (242, 208, 188), (80, 128, 176), (156, 72, 40), (196, 100, 96), blush=0.18)
    w.face(freckles=True, lashes=(96, 50, 34))
    tee = cloth((70, 72, 64), 8)
    w.top(tee, cover=(0, 18), sleeve=4)
    w.neckline((70, 72, 64), depth=2, width=6, shape='u')
    jacket = cloth((96, 102, 64), 14, 0.03, 0.25)
    w.outer(jacket, open_front=True, length=20, sleeve_len=21, cuff=(80, 86, 54))
    p = w.p
    for fx, fy in ((1, 6), (2, 6), (1, 7), (2, 7), (13, 6), (14, 6), (13, 7), (14, 7)):
        p.dot('jacket', 'front', fx, fy, (82, 88, 54))
    p.dot('jacket', 'front', 2, 4, (60, 60, 40))
    p.dot('jacket', 'west', 3, 3, (180, 40, 36))
    p.dot('jacket', 'west', 4, 3, (240, 240, 240))
    w.pants(cloth((156, 140, 106), 12, 0.03, 0.2))
    for face in ('west', 'east'):
        for fx in range(2, 6):
            p.dot('leg', face, fx, 7, (130, 116, 86))
            p.dot('leg', face, fx, 10, (130, 116, 86))
    w.belt((60, 50, 36))
    w.shoes(leather((150, 112, 72)), height=5, laces=(90, 66, 40), overlay=True)
    w.hands()
    w.hair((170, 70, 34), 'long', 'side', light=(228, 128, 70), part=5)
    return w


def amara():
    w = Woman(15, (122, 82, 60), (52, 34, 24), (26, 18, 16), (110, 54, 52), blush=0.06)
    w.face(lashes=(16, 12, 12), lid=(104, 70, 52))
    hoodie = cloth((206, 156, 46), 12, 0.03, 0.18)
    w.top(hoodie, cover=(0, 18), sleeve=24)
    w.neckline((206, 156, 46), depth=2, width=6, shape='u')
    p = w.p
    for fx in range(3, 13):
        p.dot('body', 'front', fx, 12, (180, 134, 36))
    for fx in range(3, 13):
        for fy in range(13, 17):
            p.blend('body', 'front', fx, fy, (170, 126, 34), 0.5)
    p.dot('body', 'front', 6, 2, (240, 240, 236))
    p.dot('body', 'front', 6, 3, (240, 240, 236))
    p.dot('body', 'front', 9, 2, (240, 240, 236))
    p.dot('body', 'front', 9, 4, (240, 240, 236))
    p.paint('fore', hoodie, sides=SIDES + ('bottom',), mask=rows(0, 10))
    w.pants(cloth((110, 112, 118), 10, 0.03, 0.1))
    for face in ('west', 'east'):
        for fy in range(12):
            p.dot('leg', face, 4, fy, (230, 230, 230))
            p.dot('shin', face, 4, fy, (230, 230, 230))
    w.shoes(cloth((238, 238, 236), 6, 0.0, 0.25), height=3, sole=(210, 210, 206), overlay=True)
    w.hands()
    w.hair((32, 24, 22), 'curly', 'back', light=(80, 60, 50))
    return w


def yuna():
    w = Woman(16, (236, 204, 180), (44, 32, 28), (28, 22, 22), (196, 104, 112), blush=0.17)
    w.face(lashes=(18, 14, 14))
    blouse = cloth((236, 236, 232), 6, 0.02, 0.12)
    w.top(blouse, cover=(0, 18), sleeve=24)
    p = w.p
    p.paint('fore', blouse, sides=SIDES + ('bottom',), mask=rows(0, 11))
    w.neckline((236, 236, 232), depth=2, width=4, shape='v')
    cardigan = knit((98, 100, 106))
    w.outer(cardigan, open_front=True, length=17, sleeve_len=21, cuff=(80, 82, 88))
    for fy in (4, 8, 12):
        p.dot('jacket', 'front', 4, fy, (210, 210, 214))
        p.dot('jacket', 'front', 11, fy, (210, 210, 214))
    navy = cloth((40, 46, 78), 8, 0.02, 0.1)
    w.skirt(navy, tights=cloth((44, 40, 44), 6, 0.0, 0.0))
    w.shoes(leather((22, 20, 22)), height=2, sole=(14, 14, 14), overlay=True)
    w.hands()
    w.hair((20, 18, 22), 'long', 'bangs', light=(70, 70, 92))
    return w


def sara():
    w = Woman(17, (212, 168, 134), (110, 84, 52), (84, 60, 40), (184, 96, 90))
    w.face()
    tee = cloth((232, 228, 220), 6, 0.02, 0.2)
    w.top(tee, cover=(0, 18), sleeve=4)
    w.neckline((232, 228, 220), depth=2, width=6, shape='u')
    jean = denim((86, 116, 156))
    w.outer(jean, open_front=True, length=17, sleeve_len=20, cuff=(70, 98, 138))
    p = w.p
    for fx, fy in ((1, 5), (2, 5), (13, 5), (14, 5)):
        p.dot('jacket', 'front', fx, fy, (64, 92, 130))
    for face in ('front', 'back'):
        for fy in range(0, 16):
            p.dot('jacket', face, 3, fy, (40, 40, 36))
            p.dot('jacket', face, 12, fy, (40, 40, 36))
    for fy in range(2, 15):
        for fx in range(3, 13):
            p.dot('jacket', 'back', fx, fy, tone((92, 98, 70), 1.0 if (fx + fy) % 4 else 0.9))
    w.pants(cloth((84, 68, 52), 12, 0.03, 0.22))
    w.belt((40, 32, 26))
    w.shoes(leather((70, 52, 38)), height=6, laces=(160, 140, 100), overlay=True)
    w.hands()
    w.hair((122, 86, 54), 'pony', 'side', light=(190, 146, 96), part=9)
    return w


OUTFITS = [elena, grace, mira, rachel, amara, yuna, sara]
STYLES = ['long', 'pony', 'bob', 'long', 'curly', 'long', 'pony']

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, make in enumerate(OUTFITS):
        make().write(os.path.join(out, 'survivor_%d.png' % i))
