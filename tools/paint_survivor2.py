import json
import os
import sys

import numpy as np
from PIL import Image

from paint_survivor import cloth, denim, leather, plaid, knit, hair_mat, skin_mat, grain, col, tone, mix

S = 2
SIDES = ('front', 'west', 'east', 'back')
LIGHT = {'top': 1.1, 'bottom': 0.62, 'front': 1.0, 'back': 0.84, 'west': 0.9, 'east': 0.9}
TORSO = (('chest', 0, 6), ('waist', 6, 9), ('hips', 9, 12))
ARM = (('right_upper', 0, 6), ('right_fore', 6, 10.5))
LEG = (('right_thigh', 0, 6), ('right_calf', 6, 10.5))


class Canvas:
    def __init__(self, layout, size, seed):
        self.layout = layout
        self.w, self.h = size[0] * S, size[1] * S
        self.img = np.zeros((self.h, self.w, 4))
        self.rng = np.random.default_rng(seed)
        self.noise = self.rng.random((self.h, self.w))
        k = 6
        coarse = self.rng.random((self.h // k + 2, self.w // k + 2))
        ys, xs = np.arange(self.h) / k, np.arange(self.w) / k
        y0, x0 = ys.astype(int), xs.astype(int)
        fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
        self.big = (coarse[y0][:, x0] * (1 - fx) * (1 - fy) + coarse[y0][:, x0 + 1] * fx * (1 - fy)
                    + coarse[y0 + 1][:, x0] * (1 - fx) * fy + coarse[y0 + 1][:, x0 + 1] * fx * fy)

    def rect(self, key, face):
        u, v, w, h, d = self.layout[key]
        r = {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'west': (u, v + d, d, h), 'front': (u + d, v + d, w, h),
             'east': (u + d + w, v + d, d, h), 'back': (u + 2 * d + w, v + d, w, h)}[face]
        return tuple(int(round(k * S)) for k in r)

    def paint(self, key, material, sides=None, mask=None, grad=0.16, light=True, rows_total=None, row0=0, ao=True):
        for face in LIGHT:
            if sides is not None and face not in sides:
                continue
            x, y, w, h = self.rect(key, face)
            if w <= 0 or h <= 0:
                continue
            rgb = material(self, x, y, w, h, face)
            if light:
                k = np.full((h, w), LIGHT[face])
                if face in SIDES:
                    total = rows_total or h
                    ramp = np.linspace(1.05, 1.0 - grad, max(total, 2))[row0:row0 + h]
                    k = k * ramp[:, None]
                    if ao:
                        edge = np.ones(w)
                        edge[0] *= 0.9
                        edge[-1] *= 0.9
                        k = k * edge[None, :]
                rgb = rgb * k[..., None]
            keep = np.ones((h, w), bool) if mask is None else mask(face, w, h)
            region = self.img[y:y + h, x:x + w]
            region[..., :3][keep] = np.clip(rgb, 0, 255)[keep]
            region[..., 3][keep] = 255

    def dot(self, key, face, fx, fy, rgb, alpha=255):
        x, y, w, h = self.rect(key, face)
        if 0 <= fx < w and 0 <= fy < h:
            self.img[y + fy, x + fx, :3] = rgb[:3]
            self.img[y + fy, x + fx, 3] = alpha

    def blend(self, key, face, fx, fy, rgb, t):
        x, y, w, h = self.rect(key, face)
        if 0 <= fx < w and 0 <= fy < h and self.img[y + fy, x + fx, 3] > 0:
            self.img[y + fy, x + fx, :3] = self.img[y + fy, x + fx, :3] * (1 - t) + col(rgb) * t

    def shade_rows(self, key, face, a, b, k):
        x, y, w, h = self.rect(key, face)
        a, b = max(0, a), min(h, b)
        if a < b:
            self.img[y + a:y + b, x:x + w, :3] *= k

    def cut(self, key, face, keep):
        x, y, w, h = self.rect(key, face)
        region = self.img[y:y + h, x:x + w, 3]
        region[~keep(w, h)] = 0

    def save(self, path):
        Image.fromarray(np.clip(self.img, 0, 255).astype(np.uint8), 'RGBA').save(path)


def rows_mask(a, b):
    def mask(face, w, h):
        m = np.zeros((h, w), bool)
        m[max(0, a):max(0, min(h, b))] = True
        return m

    return mask


class Woman:
    def __init__(self, layout, size, seed, skin, eyes, brow, lips, blush=0.12):
        self.p = Canvas(layout, size, seed)
        self.skin, self.eyes, self.brow, self.lips, self.blush = skin, eyes, brow, lips, blush
        sm = skin_mat(skin)
        self.p.paint('head', sm, grad=0.1)
        for key, _, _ in TORSO:
            self.p.paint(key, sm, grad=0.08)
        self.p.paint('bust', sm, grad=0.05)
        for key in ('right_upper', 'right_fore', 'right_hand', 'right_thigh', 'right_calf'):
            self.p.paint(key, sm, grad=0.08)
        self.parts = set()

    def segments(self, chain, a, b, fn):
        for key, s0, s1 in chain:
            lo, hi = max(a, s0), min(b, s1)
            if lo < hi:
                fn(key, int(round((lo - s0) * S)), int(round((hi - s0) * S)), s0, s1)

    def torso(self, material, a, b, layer='', sides=None, mask=None):
        def fn(key, r0, r1, s0, s1):
            base = rows_mask(r0, r1)
            m = base if mask is None else (lambda face, w, h, k=key, s=s0: base(face, w, h) & mask(face, w, h, k, s))
            self.p.paint(key + layer, material, sides=sides, mask=m, rows_total=int(24), row0=int(s0 * S))

        self.segments(TORSO, a, b, fn)
        for face in ('top',):
            if a == 0:
                self.p.paint(TORSO[0][0] + layer, material, sides=(face,), mask=None if mask is None else (lambda f, w, h: mask(f, w, h, 'chest', 0)))
        if b >= 12:
            self.p.paint(TORSO[-1][0] + layer, material, sides=('bottom',), mask=None if mask is None else (lambda f, w, h: mask(f, w, h, 'hips', 9)))

    def bust(self, material, layer='', mask=None):
        self.p.paint('bust' + layer, material, sides=('front', 'top', 'bottom', 'west', 'east'), mask=mask, grad=0.05)

    def limb(self, chain, material, a, b, layer='', sides=SIDES):
        def fn(key, r0, r1, s0, s1):
            self.p.paint(key + layer, material, sides=sides, mask=rows_mask(r0, r1), rows_total=21, row0=int(s0 * S))

        self.segments(chain, a, b, fn)
        if a == 0:
            self.p.paint(chain[0][0] + layer, material, sides=('top',))
        if b >= chain[-1][2]:
            self.p.paint(chain[-1][0] + layer, material, sides=('bottom',))

    def face(self, freckles=False, lashes=(34, 24, 22)):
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
            d(cols[0], 8, tone(white, 0.86))
            d(cols[3], 8, tone(white, 0.86))
            for fx in cols[1:3]:
                d(fx, 7, self.eyes)
                d(fx, 8, tone(self.eyes, 0.78))
            pupil = cols[2] if step == 1 else cols[1]
            d(pupil, 8, tone(self.eyes, 0.42))
            d(pupil, 7, tone(self.eyes, 0.62))
            p.blend('head', 'front', cols[1] if step == 1 else cols[2], 7, (255, 255, 255), 0.6)
            for fx in cols:
                d(fx, 9, tone(s, 0.93))
                p.blend('head', 'front', fx, 5, tone(s, 0.92), 0.35)
            for fx in cols[1:]:
                d(fx if step == 1 else 2 * x0 + 3 - fx, 4, mix(self.brow, s, 0.2))
            d(outer, 4, mix(self.brow, s, 0.35))
            d(inner, 5, mix(self.brow, s, 0.55))
        d(8, 9, tone(s, 0.95))
        d(8, 10, tone(s, 0.9))
        d(7, 10, tone(s, 1.05))
        d(7, 9, tone(s, 1.04))
        d(7, 11, tone(s, 0.86))
        d(8, 11, tone(s, 0.8))
        for fx in (6, 7, 8, 9):
            d(fx, 12, tone(self.lips, 0.9))
            d(fx, 13, tone(self.lips, 1.08))
        d(7, 12, tone(self.lips, 0.76))
        d(8, 12, tone(self.lips, 0.76))
        p.blend('head', 'front', 7, 13, (255, 255, 255), 0.16)
        d(5, 12, tone(s, 0.9))
        d(10, 12, tone(s, 0.9))
        for fx in range(4, 12):
            p.blend('head', 'front', fx, 15, tone(s, 0.84), 0.55)
        for fx in (6, 7, 8, 9):
            p.blend('head', 'front', fx, 14, tone(s, 1.06), 0.5)
        for fx, fy in ((2, 10), (3, 10), (4, 10), (2, 11), (3, 11), (11, 10), (12, 10), (13, 10), (12, 11), (13, 11)):
            p.blend('head', 'front', fx, fy, (232, 120, 120), self.blush)
        for fy in range(16):
            p.blend('head', 'front', 0, fy, tone(s, 0.85), 0.4)
            p.blend('head', 'front', 15, fy, tone(s, 0.85), 0.4)
        if freckles:
            for fx, fy in ((3, 10), (5, 10), (4, 11), (6, 9), (9, 9), (11, 10), (10, 11), (12, 10)):
                p.blend('head', 'front', fx, fy, (160, 96, 64), 0.28)
        for side, ear in (('west', 7), ('east', 8)):
            for fy in (8, 9, 10):
                p.dot('head', side, ear, fy, tone(s, 0.82 if fy == 9 else 0.9))
            p.dot('head', side, ear + (1 if side == 'west' else -1), 9, tone(s, 0.88))
        for side in ('west', 'east', 'back'):
            for fx in range(16):
                p.blend('head', side, fx, 15, tone(s, 0.78), 0.4)
        x, y, w, h = p.rect('head', 'bottom')
        p.img[y:y + h, x:x + w, :3] *= 0.85

    def hair(self, color, style, fringe='side', light=None, part=7, tie=None):
        p = self.p
        mat = hair_mat(color, light)
        dark = hair_mat(tone(color, 0.72), tone(light or tone(color, 1.3), 0.8))
        rng = p.rng
        length = {'long': 16, 'bob': 13, 'pony': 9, 'bun': 9, 'curly': 11}[style]
        side_len = {'long': 16, 'bob': 13, 'pony': 7, 'bun': 7, 'curly': 11}[style]
        p.paint('head', dark, sides=('top',))
        for face in ('west', 'east', 'back'):
            p.paint('head', dark, sides=(face,), mask=rows_mask(0, 16 if face == 'back' else 12))

        def crown(face, w, h):
            m = np.zeros((h, w), bool)
            if face == 'top':
                m[:] = True
            elif face == 'back':
                m[:length] = True
            elif face in ('west', 'east'):
                m[:5] = True
                rear = slice(0, 9) if face == 'west' else slice(7, 16)
                m[:side_len, rear] = True
                for i in range(16):
                    k = i if face == 'east' else 15 - i
                    if k < 9:
                        depth = 5 + int((side_len - 5) * max(0, k) / 9)
                        m[:depth, i] = True
            elif face == 'front':
                m[:2] = True
                m[:4, :1] = True
                m[:4, -1:] = True
            return m

        p.paint('crown', mat, mask=crown, grad=0.3)
        for face in ('west', 'east', 'back'):
            x, y, w, h = p.rect('crown', face)
            for fx in range(w):
                col_alpha = p.img[y:y + h, x + fx, 3]
                idx = np.nonzero(col_alpha)[0]
                if len(idx) and rng.random() < 0.55:
                    p.img[y + idx[-1], x + fx, 3] = 0
        self.parts.add('crown')

        def fringe_mask(face, w, h):
            m = np.zeros((h, w), bool)
            if face != 'front':
                m[:1] = face in ('top', 'west', 'east')
                return m
            for fx in range(w):
                if fringe == 'side':
                    depth = 3 + max(0, part - fx) * 0.6 if fx < part else 2.2 + (fx - part) * 0.12
                elif fringe == 'bangs':
                    depth = 5.5 + (0.8 if rng.random() < 0.5 else 0)
                elif fringe == 'middle':
                    depth = 2 + abs(fx - 8.5) * 0.55
                else:
                    depth = 2.2
                m[:int(min(depth, 7.5)), fx] = True
            return m

        if fringe != 'none':
            p.paint('bangs', mat, mask=fringe_mask, grad=0.25)
            x, y, w, h = p.rect('bangs', 'front')
            for fx in range(w):
                idx = np.nonzero(p.img[y:y + h, x + fx, 3])[0]
                if len(idx):
                    p.img[y + idx[-1], x + fx, :3] *= 0.85
            self.parts.add('bangs')

        def ragged(face, w, h):
            m = np.ones((h, w), bool)
            if face in SIDES:
                for fx in range(w):
                    cut = h - int(rng.integers(0, 4))
                    m[cut:, fx] = False
            return m

        if style == 'long':
            p.paint('lock', mat, mask=ragged, grad=0.35)
            p.paint('hair_back', mat, mask=ragged, grad=0.35)
            x, y, w, h = p.rect('hair_back', 'front')
            p.img[y:y + h, x:x + w, :3] *= 0.7
            self.parts.update({'lock_r', 'lock_l', 'hair_back'})
        if style in ('bob', 'curly'):
            p.paint('lock', mat, mask=rows_mask(0, 9), grad=0.3)
            self.parts.update({'lock_r', 'lock_l'})
        if style == 'pony':
            p.paint('pony', mat, grad=0.3)
            p.paint('pony_tip', mat, mask=ragged, grad=0.4)
            p.paint('pony_tie', leather(tie or (40, 30, 36)), grad=0.1)
            self.parts.add('ponytail')
        if style == 'bun':
            p.paint('bun', mat, grad=0.2)
            p.paint('pony_tie', leather(tie or (40, 30, 36)))
            self.parts.add('bun')
        if style == 'curly':
            def curls(p_, x, y, w, h, face):
                base = mat(p_, x, y, w, h, face)
                c = ((np.arange(w)[None, :] + x) % 3 == 0) ^ ((np.arange(h)[:, None] + y) % 3 == 0)
                return base * np.where(c, 1.14, 0.9)[..., None]

            p.paint('puff', curls, grad=0.25)
            x, y, w, h = p.rect('puff', 'front')
            p.img[y + 4:y + h, x + 3:x + w - 3, 3] = 0
            self.parts.add('puff')

    def neckline(self, depth=3, width=8, shape='v', layer=''):
        x, y, w, h = self.p.rect('chest' + layer, 'front')
        for fy in range(depth):
            half = width // 2 - (fy if shape == 'v' else fy // 3)
            for fx in range(8 - half, 8 + half):
                self.p.img[y + fy, x + fx, :3] = np.array(tone(self.skin, 1.0 - fy * 0.03))
                self.p.img[y + fy, x + fx, 3] = 255

    def shirt(self, material, sleeves=0.0, tucked=True, bottom=9):
        self.torso(material, 0, bottom)
        self.bust(material)
        if sleeves > 0:
            self.limb(ARM, material, 0, sleeves)
        if sleeves >= 10.5:
            pass

    def pants(self, material, length=10.5, top=9):
        self.torso(material, top, 12)
        self.limb(LEG, material, 0, length)

    def jacket(self, material, length=10, sleeves=10.5, open_front=True, collar=True, lapels=True, cuffs=None):
        def open_mask(face, w, h, key, s0):
            m = np.ones((h, w), bool)
            if open_front and face == 'front':
                m[:, 5:11] = False
            if open_front and face == 'bottom':
                m[:4, 5:11] = False
            if open_front and face == 'top':
                m[:, 6:10] = False
            return m

        self.torso(material, 0, length, layer='_c', mask=open_mask)

        def bust_mask(face, w, h):
            m = np.ones((h, w), bool)
            if open_front and face in ('front', 'top', 'bottom'):
                m[:, 3:11] = False
            return m

        self.bust(material, layer='_c', mask=bust_mask)
        if sleeves:
            self.limb(ARM, material, 0, sleeves, layer='_c')
        if collar:
            def collar_mask(face, w, h):
                m = np.ones((h, w), bool)
                if face == 'front' and open_front:
                    m[:, 6:12] = False
                if face == 'bottom' or face == 'top':
                    m[2:-2, 2:-2] = False
                return m

            self.p.paint('collar', material, mask=collar_mask, grad=0.1)
            self.parts.add('collar')
        if lapels and open_front:
            self.p.paint('lapel', material, grad=0.3)
            x, y, w, h = self.p.rect('lapel', 'front')
            self.p.img[y:y + h, x:x + 1, :3] *= 0.75
            self.parts.update({'lapel_r', 'lapel_l'})
        if cuffs is not None:
            self.p.paint('right_cuffband', cuffs, grad=0.1)
            self.parts.update({'right_cuff', 'left_cuff'})

    def hoodie(self, material, sleeves=10.5, inner=(40, 34, 30)):
        self.torso(material, 0, 9.5)
        self.bust(material)
        self.limb(ARM, material, 0, sleeves)
        self.p.paint('hood', material, grad=0.2)
        x, y, w, h = self.p.rect('hood', 'top')
        self.p.img[y + 1:y + h - 1, x + 2:x + w - 2, :3] = np.array(inner)
        self.parts.add('hood')
        x, y, w, h = self.p.rect('chest', 'front')
        for fx in range(3, 13):
            for fy in range(14, 24):
                self.p.blend('chest', 'front', fx, fy, tone(material(self.p, x, y, 1, 1, 'front')[0, 0], 0.88), 0.6)
        for fx in range(3, 13):
            self.p.dot('chest', 'front', fx, 13, tone(material(self.p, x, y, 1, 1, 'front')[0, 0], 0.7))

    def skirt(self, material):
        self.p.paint('skirt', material, grad=0.25)
        x, y, w, h = self.p.rect('skirt', 'front')
        for fx in range(0, w, 3):
            self.p.img[y + 3:y + h, x + fx, :3] *= 0.82
        x, y, w, h = self.p.rect('skirt', 'bottom')
        self.p.img[y + 2:y + h - 2, x + 2:x + w - 2, 3] = 0
        x, y, w, h = self.p.rect('skirt', 'top')
        self.p.img[y + 2:y + h - 2, x + 2:x + w - 2, 3] = 0
        self.parts.add('skirt')

    def tights(self, material):
        self.limb(LEG, material, 0, 10.5)
        self.torso(material, 9, 12)

    def shoes(self, material, sole=(30, 28, 26), shaft=0.0, shaft_mat=None, laces=None, cuff=None):
        p = self.p
        p.paint('right_shoe', material, grad=0.2)
        x, y, w, h = p.rect('right_shoe', 'bottom')
        p.img[y:y + h, x:x + w, :3] = np.array(sole)
        for face in SIDES:
            x, y, w, h = p.rect('right_shoe', face)
            p.img[y + h - 1:y + h, x:x + w, :3] = np.array(sole)
        if laces is not None:
            x, y, w, h = p.rect('right_shoe', 'top')
            for fy in range(1, 5, 2):
                for fx in (3, 4):
                    p.dot('right_shoe', 'top', fx, fy, laces)
        if shaft > 0:
            self.limb(LEG, shaft_mat or material, 10.5 - shaft, 10.5, layer='_c')
        if cuff is not None:
            p.paint('right_bootcuff', cuff, grad=0.1)
            self.parts.update({'right_boot', 'left_boot'})

    def belt(self, color, buckle=(190, 180, 150)):
        p = self.p
        p.paint('belt', leather(color), grad=0.05)
        x, y, w, h = p.rect('belt', 'front')
        p.img[y:y + h, x + w // 2 - 1:x + w // 2 + 1, :3] = np.array(buckle)
        for face in ('top', 'bottom'):
            x, y, w, h = p.rect('belt', face)
            p.img[y + 1:y + h - 1, x + 1:x + w - 1, 3] = 0
        self.parts.add('belt')

    def backpack(self, material, straps=(40, 40, 36)):
        p = self.p
        p.paint('pack', material, grad=0.2)
        p.paint('pack_pocket', material, grad=0.1)
        x, y, w, h = p.rect('pack', 'top')
        p.img[y:y + h, x:x + w, :3] *= 0.9
        self.parts.add('backpack')
        for face in ('front', 'back'):
            for key in ('chest_c', 'waist_c'):
                x, y, w, h = p.rect(key, face)
                for fx in (3, 12):
                    p.img[y:y + h, x + fx:x + fx + 1, :3] = np.array(straps)
                    p.img[y:y + h, x + fx:x + fx + 1, 3] = 255

    def hands(self):
        p = self.p
        x, y, w, h = p.rect('right_hand', 'front')
        p.img[y + h - 1:y + h, x:x + w, :3] *= 0.9
        for face in SIDES:
            x, y, w, h = p.rect('right_hand', face)
            p.img[y:y + 1, x:x + w, :3] *= 0.88

    def folds(self):
        p = self.p
        for key in ('waist', 'waist_c'):
            for face in SIDES:
                x, y, w, h = p.rect(key, face)
                if p.img[y, x:x + w, 3].any():
                    p.img[y:y + 1, x:x + w, :3] *= 0.86
        for key in ('right_fore', 'right_fore_c', 'right_calf', 'right_calf_c'):
            for face in SIDES:
                x, y, w, h = p.rect(key, face)
                p.img[y:y + 1, x:x + w, :3] *= 0.85
        for key in ('hips', 'hips_c'):
            x, y, w, h = p.rect(key, 'front')
            for fx in range(w):
                if (fx + 1) % 5 == 0:
                    p.img[y + 1:y + h - 1, x + fx, :3] *= 0.92

    def write(self, path):
        self.folds()
        self.p.save(path)


def make(layout, size):
    def elena():
        w = Woman(layout, size, 21, (206, 158, 124), (74, 120, 70), (64, 42, 30), (178, 92, 88))
        w.face()
        w.shirt(cloth((126, 126, 122), 10), sleeves=0)
        w.neckline(depth=3, width=10, shape='u')
        w.pants(denim((58, 82, 122)))
        w.jacket(plaid((122, 28, 30), (78, 20, 22), (30, 22, 24)), length=10.5, sleeves=9.5, cuffs=leather((90, 22, 24)))
        w.belt((70, 48, 30))
        w.shoes(leather((92, 62, 38)), shaft=2.5, laces=(60, 44, 30), cuff=leather((80, 54, 32)))
        w.hands()
        w.hair((66, 40, 26), 'long', 'side', light=(128, 90, 60), part=11)
        return w

    def grace():
        w = Woman(layout, size, 22, (238, 204, 182), (86, 140, 190), (150, 116, 70), (204, 112, 118), blush=0.16)
        w.face()
        scrub = cloth((112, 176, 196), 8, 0.02, 0.08)
        w.shirt(scrub, sleeves=3)
        w.neckline(depth=4, width=6, shape='v')
        w.pants(cloth((104, 168, 188), 8, 0.02, 0.1))
        w.jacket(knit((226, 222, 212)), length=10, sleeves=10, collar=False, lapels=True, cuffs=knit((204, 200, 190)))
        for fy in range(6, 14):
            w.p.dot('chest', 'front', 10, fy, (40, 40, 44))
        w.shoes(cloth((236, 236, 232), 6, 0.0, 0.25), sole=(205, 205, 200), laces=(180, 180, 176))
        w.hands()
        w.hair((212, 176, 104), 'pony', 'middle', light=(246, 224, 160), tie=(70, 120, 160))
        return w

    def mira():
        w = Woman(layout, size, 23, (226, 184, 152), (78, 52, 34), (34, 26, 24), (168, 70, 76))
        w.face(lashes=(20, 16, 16))
        w.shirt(cloth((150, 34, 40), 8), sleeves=0)
        w.neckline(depth=3, width=8, shape='u')
        w.pants(denim((40, 44, 58)))
        w.jacket(leather((34, 32, 34)), length=8.5, sleeves=10.5, cuffs=leather((24, 22, 24)))
        x, y, ww, h = w.p.rect('lapel', 'front')
        w.p.img[y + 2:y + h - 2, x + ww - 1:x + ww, :3] = np.array((150, 150, 156))
        w.belt((24, 22, 22), buckle=(160, 160, 166))
        w.shoes(leather((26, 24, 24)), sole=(14, 14, 14), shaft=3.5, cuff=leather((20, 18, 18)))
        w.hands()
        w.hair((26, 22, 24), 'bob', 'bangs', light=(84, 80, 98))
        return w

    def rachel():
        w = Woman(layout, size, 24, (242, 208, 188), (80, 128, 176), (156, 72, 40), (196, 100, 96), blush=0.18)
        w.face(freckles=True, lashes=(96, 50, 34))
        w.shirt(cloth((70, 72, 64), 8), sleeves=2)
        w.neckline(depth=2, width=6, shape='u')
        w.pants(cloth((156, 140, 106), 12, 0.03, 0.2))
        w.jacket(cloth((96, 102, 64), 14, 0.03, 0.25), length=11, sleeves=10.5, cuffs=cloth((80, 86, 54), 10))
        for key in ('chest_c',):
            for fx, fy in ((1, 6), (2, 6), (3, 6), (1, 7), (2, 7), (3, 7), (12, 6), (13, 6), (14, 6), (12, 7), (13, 7), (14, 7)):
                w.p.dot(key, 'front', fx, fy, (78, 84, 52))
        w.p.dot('right_upper_c', 'west', 2, 3, (180, 40, 36))
        w.p.dot('right_upper_c', 'west', 3, 3, (240, 240, 240))
        for fx in range(1, 7):
            w.p.dot('right_thigh', 'west', fx, 6, (126, 112, 84))
            w.p.dot('right_thigh', 'west', fx, 10, (126, 112, 84))
        w.belt((60, 50, 36))
        w.shoes(leather((150, 112, 72)), shaft=3, laces=(90, 66, 40), cuff=leather((130, 96, 60)))
        w.hands()
        w.hair((170, 70, 34), 'long', 'side', light=(228, 128, 70), part=5)
        return w

    def amara():
        w = Woman(layout, size, 25, (122, 82, 60), (52, 34, 24), (26, 18, 16), (110, 54, 52), blush=0.06)
        w.face(lashes=(16, 12, 12))
        w.hoodie(cloth((206, 156, 46), 12, 0.03, 0.18), sleeves=10.5)
        w.pants(cloth((110, 112, 118), 10, 0.03, 0.1))
        for face in ('west', 'east'):
            x, y, ww, h = w.p.rect('right_thigh', face)
            w.p.img[y:y + h, x + ww // 2, :3] = np.array((228, 228, 228))
            x, y, ww, h = w.p.rect('right_calf', face)
            w.p.img[y:y + h, x + ww // 2, :3] = np.array((228, 228, 228))
        w.shoes(cloth((238, 238, 236), 6, 0.0, 0.25), sole=(210, 210, 206), laces=(200, 60, 50))
        w.hands()
        w.hair((32, 24, 22), 'curly', 'none', light=(84, 64, 54))
        return w

    def yuna():
        w = Woman(layout, size, 26, (236, 204, 180), (44, 32, 28), (28, 22, 22), (196, 104, 112), blush=0.17)
        w.face(lashes=(18, 14, 14))
        w.shirt(cloth((236, 236, 232), 6, 0.02, 0.12), sleeves=10.5)
        w.neckline(depth=2, width=4, shape='v')
        w.jacket(knit((98, 100, 106)), length=9.5, sleeves=10, collar=False, cuffs=knit((80, 82, 88)))
        navy = cloth((40, 46, 78), 8, 0.02, 0.1)
        w.torso(navy, 9, 12)
        w.skirt(navy)
        w.tights(cloth((44, 40, 44), 6, 0.0, 0.0))
        w.shoes(leather((22, 20, 22)), sole=(14, 14, 14))
        w.hands()
        w.hair((20, 18, 22), 'long', 'bangs', light=(72, 72, 96))
        return w

    def sara():
        w = Woman(layout, size, 27, (212, 168, 134), (110, 84, 52), (84, 60, 40), (184, 96, 90))
        w.face()
        w.shirt(cloth((232, 228, 220), 6, 0.02, 0.2), sleeves=2)
        w.neckline(depth=2, width=6, shape='u')
        w.pants(cloth((84, 68, 52), 12, 0.03, 0.22))
        w.jacket(denim((86, 116, 156)), length=9, sleeves=9, cuffs=denim((70, 98, 138)))
        w.backpack(cloth((92, 98, 70), 12, 0.03, 0.3))
        w.belt((40, 32, 26))
        w.shoes(leather((70, 52, 38)), shaft=3, laces=(160, 140, 100), cuff=leather((60, 44, 32)))
        w.hands()
        w.hair((122, 86, 54), 'pony', 'side', light=(190, 146, 96), part=10)
        return w

    return [elena, grace, mira, rachel, amara, yuna, sara]


if __name__ == '__main__':
    layout = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    parts = []
    for i, fn in enumerate(make(layout, (128, 64))):
        w = fn()
        w.write(os.path.join(out, 'survivor_%d.png' % i))
        parts.append(sorted(w.parts))
    json.dump(parts, open(os.path.join(out, 'parts.json'), 'w'))
    print(parts)
