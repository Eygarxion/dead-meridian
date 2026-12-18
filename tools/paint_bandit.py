import os
import sys

import numpy as np

from paint import Painter, faces, col

SIDES = ('front', 'west', 'east', 'back')
BASE = {'top': 1.06, 'bottom': 0.78, 'front': 1.0, 'back': 0.9, 'west': 0.94, 'east': 0.94}


def gradient(face, rows, start, total, soft):
    if face in SIDES and total > 1:
        ramp = np.linspace(1.03, 1.0 - soft, total)[start:start + rows]
        return BASE[face] * ramp[:, None]
    return np.full((rows, 1), BASE[face])


class Part:
    def __init__(self, painter, segments):
        self.p = painter
        self.segments = segments
        self.height = sum(c['h'] for c in segments)

    def cells(self, face):
        offset = 0
        for i, c in enumerate(self.segments):
            if face in SIDES:
                yield c, offset, c['h']
            elif face == 'top' and i == 0 or face == 'bottom' and i == len(self.segments) - 1:
                yield c, 0, None
            offset += c['h']

    def paint(self, material, sides=None, mask=None, soft=0.12, opacity=1.0):
        for face in BASE:
            if sides is not None and face not in sides:
                continue
            for c, offset, rows in self.cells(face):
                x, y, w, h = faces(c)[face]
                start = offset if rows is not None else 0
                total = self.height if rows is not None else h
                rgb = material(self.p, x, y, w, h, face) * gradient(face, h, start, total, soft)[..., None]
                keep = np.ones((h, w), bool)
                if mask is not None:
                    keep = mask(face, w, total)[start:start + h]
                old = self.p.img[y:y + h, x:x + w, :3]
                rgb = old * (1 - opacity) + rgb * opacity
                self.p.img[y:y + h, x:x + w, :3][keep] = np.clip(rgb, 0, 255)[keep]
                self.p.img[y:y + h, x:x + w, 3][keep] = 255

    def locate(self, face, fy):
        if face not in SIDES:
            return self.segments[0 if face == 'top' else -1], fy
        for c in self.segments:
            if fy < c['h']:
                return c, fy
            fy -= c['h']
        return None, None

    def dot(self, face, fx, fy, rgb, alpha=255):
        c, row = self.locate(face, fy)
        if c is not None:
            self.p.px(c, face, fx, row, tuple(int(v) for v in rgb), alpha)

    def blend(self, face, fx, fy, rgb, t):
        c, row = self.locate(face, fy)
        if c is not None:
            self.p.blend(c, face, fx, row, rgb, t)


def rows(a, b):
    def mask(face, w, h):
        m = np.zeros((h, w), bool)
        m[max(a, 0):min(b, h)] = True
        return m

    return mask


def cells(cell_list):
    def mask(face, w, h):
        m = np.zeros((h, w), bool)
        for fy, fx in cell_list:
            if 0 <= fy < h and 0 <= fx < w:
                m[fy, fx] = True
        return m

    return mask


def noise(p, x, y, w, h, var):
    return ((p.fine[y:y + h, x:x + w] - 0.5) * var + (p.big[y:y + h, x:x + w] - 0.5) * var * 0.5)[..., None]


def plain(base, var=10):
    base = col(base)
    return lambda p, x, y, w, h, face: base[None, None, :] + noise(p, x, y, w, h, var)


def fabric(base, var=16, grime=0.18):
    base = col(base)

    def material(p, x, y, w, h, face):
        rgb = base[None, None, :] + noise(p, x, y, w, h, var)
        weave = (np.arange(h)[:, None] + np.arange(w)[None, :] + x + y) % 2 == 0
        rgb = rgb * np.where(weave, 1.025, 0.975)[..., None]
        dirt = np.clip((p.big[y:y + h, x:x + w] - (1 - grime)) * 3, 0, 1)[..., None]
        return rgb * (1 - dirt * 0.35) + col((70, 60, 46)) * dirt * 0.35

    return material


def leather(base, var=12):
    base = col(base)

    def material(p, x, y, w, h, face):
        rgb = base[None, None, :] + noise(p, x, y, w, h, var)
        crease = (p.fine[y:y + h, x:x + w] > 0.7)[..., None]
        shine = ((np.arange(w)[None, :] + x * 3 + (np.arange(h)[:, None] + y) // 3) % 5 == 0)[..., None]
        rgb = np.where(shine & ~crease, rgb * 1.22 + 6, rgb)
        return np.where(crease, rgb * 0.82, rgb)

    return material


def denim(base, var=14):
    base = col(base)

    def material(p, x, y, w, h, face):
        rgb = base[None, None, :] + noise(p, x, y, w, h, var)
        twill = ((np.arange(h)[:, None] + y) - (np.arange(w)[None, :] + x)) % 3 == 0
        rgb = rgb * np.where(twill, 1.1, 0.97)[..., None]
        fade = np.clip(p.big[y:y + h, x:x + w] - 0.55, 0, 1)[..., None] * 1.4
        return rgb * (1 - fade * 0.4) + col((150, 165, 185)) * fade * 0.4

    return material


def plaid(dark, mid, light, line=None):
    dark, mid, light = col(dark), col(mid), col(light)

    def material(p, x, y, w, h, face):
        a = ((np.arange(w)[None, :] + x) // 2) % 2 == 0
        b = ((np.arange(h)[:, None] + y) // 2) % 2 == 0
        rgb = np.where((a & b)[..., None], dark, np.where((a | b)[..., None], mid, light))
        if line is not None:
            thin = ((np.arange(w)[None, :] + x) % 4 == 3) | ((np.arange(h)[:, None] + y) % 4 == 3)
            rgb = np.where(thin[..., None], rgb * 0.6 + col(line) * 0.4, rgb)
        return rgb + noise(p, x, y, w, h, 8)

    return material


def camo(colors):
    colors = [col(c) for c in colors]

    def material(p, x, y, w, h, face):
        field = p.big * 0.65 + p.fine * 0.35
        edges = np.quantile(field, np.linspace(0, 1, len(colors) + 1)[1:-1])
        idx = np.digitize(field[y:y + h, x:x + w], edges)
        rgb = np.stack([colors[i] for i in idx.ravel()]).reshape(h, w, 3)
        return rgb + noise(p, x, y, w, h, 6)

    return material


def knit(base, var=10):
    base = col(base)

    def material(p, x, y, w, h, face):
        rib = (np.arange(w)[None, :] + x) % 2 == 0
        rgb = base[None, None, :] + noise(p, x, y, w, h, var)
        return rgb * np.where(rib, 1.08, 0.9)[..., None]

    return material


def tone(rgb, k):
    return tuple(max(0, min(255, int(v * k))) for v in rgb)


LIMBS = ('right_arm', 'left_arm', 'right_leg', 'left_leg')
LOWER = {'right_arm': 'right_forearm', 'left_arm': 'left_forearm', 'right_leg': 'right_shin', 'left_leg': 'left_shin'}


class Bandit:
    def __init__(self, uv, seed, skin):
        self.p = Painter(uv, seed)
        self.skin = skin
        p = self.p
        self.head = Part(p, [p.cube('head', 0)])
        self.hat = Part(p, [p.cube('hat', 0)])
        self.body = Part(p, [p.cube('body', 0)])
        self.jacket = Part(p, [p.cube('body', 1)])
        self.limb = {name: Part(p, [p.cube(name, 0), p.cube(LOWER[name], 0)]) for name in LIMBS}
        self.cover = {name: Part(p, [p.cube(name, 1), p.cube(LOWER[name], 1)]) for name in LIMBS}
        for part in [self.head, self.body] + list(self.limb.values()):
            part.paint(plain(skin, 8), soft=0.06)

    def arms(self):
        return [self.limb['right_arm'], self.limb['left_arm']]

    def legs(self):
        return [self.limb['right_leg'], self.limb['left_leg']]

    def face(self, iris=(70, 52, 36), brow=(40, 30, 24), lip=None, white=(236, 234, 228)):
        h = self.head
        lip = lip or tone(self.skin, 0.72)
        for fx, side in ((1, 1), (5, 0)):
            h.dot('front', fx + (1 - side), 4, white)
            h.dot('front', fx + side, 4, iris)
            h.dot('front', fx, 3, brow)
            h.dot('front', fx + 1, 3, brow)
            h.dot('front', fx, 5, tone(self.skin, 0.96))
            h.dot('front', fx + 1, 5, tone(self.skin, 0.97))
        h.dot('front', 3, 5, tone(self.skin, 0.84))
        h.dot('front', 4, 5, tone(self.skin, 0.88))
        h.dot('front', 3, 6, lip)
        h.dot('front', 4, 6, lip)
        h.dot('front', 2, 6, tone(self.skin, 0.86))
        h.dot('front', 5, 6, tone(self.skin, 0.86))
        for side, ear in (('west', 3), ('east', 4)):
            h.dot(side, ear, 4, tone(self.skin, 0.82))
            h.dot(side, ear, 5, tone(self.skin, 0.86))

    def hair(self, color, front_rows=2, side_rows=4, back_rows=6, fringe=0.0, crop=False, opacity=1.0):
        base = col(color)
        rng = self.p.rng

        def material(p, x, y, w, hh, face):
            strands = (np.arange(w)[None, :] + x + (np.arange(hh)[:, None] + y) // 2) % 3 == 0
            rgb = base[None, None, :] + noise(p, x, y, w, hh, 14)
            return rgb * np.where(strands, 1.15, 0.94)[..., None]

        limit = {'top': 8, 'front': front_rows, 'west': side_rows, 'east': side_rows, 'back': back_rows}

        def mask(face, w, hh):
            m = np.zeros((hh, w), bool)
            if face == 'bottom':
                return m
            m[:limit[face]] = True
            if face == 'front' and fringe > 0:
                for fx in range(w):
                    if rng.random() < fringe:
                        m[min(limit[face], hh - 1), fx] = True
            if face in ('west', 'east') and not crop:
                back = slice(0, 3) if face == 'west' else slice(5, 8)
                m[limit[face]:limit[face] + 2, back] = True
            return m

        self.head.paint(material, mask=mask, soft=0.0, opacity=opacity)

    def stubble(self, color, amount=0.55, full=False):
        rng = self.p.rng
        for fy in (range(5, 8) if full else range(6, 8)):
            for fx in range(8):
                if full and fy == 5 and fx in (2, 3, 4, 5) or fy == 6 and fx in (3, 4):
                    continue
                if rng.random() < amount:
                    self.head.blend('front', fx, fy, color, 0.75 if full else 0.45)
        for side, span in (('west', range(4, 8)), ('east', range(0, 4))):
            for fy in range(5, 8):
                for fx in span:
                    if rng.random() < amount * 0.8:
                        self.head.blend(side, fx, fy, color, 0.7 if full else 0.4)

    def torso(self, material, jacket=None, jacket_mask=None):
        self.body.paint(material)
        if jacket is not None:
            self.jacket.paint(jacket, sides=SIDES + ('top',), mask=jacket_mask)

    def sleeves(self, material, length=12, cover=None, cover_rows=(0, 12), hands=None, hand_rows=2):
        for name in ('right_arm', 'left_arm'):
            if length > 0:
                self.limb[name].paint(material, sides=SIDES + ('top',), mask=rows(0, length))
            if cover is not None:
                self.cover[name].paint(cover, sides=SIDES, mask=rows(*cover_rows))
            if hands is not None:
                self.limb[name].paint(hands, sides=SIDES, mask=rows(12 - hand_rows, 12))
                self.limb[name].paint(hands, sides=('bottom',))

    def trousers(self, material, boots=None, boot_rows=3):
        for leg in self.legs():
            leg.paint(material, sides=SIDES + ('top',))
            if boots is not None:
                leg.paint(boots, sides=SIDES, mask=rows(12 - boot_rows, 12))
                leg.paint(boots, sides=('bottom',))

    def belt(self, color, buckle=(196, 186, 150), row=11):
        for face in SIDES:
            w = faces(self.body.segments[0])[face][2]
            for fx in range(w):
                self.body.dot(face, fx, row, tone(color, 1.0 if fx % 3 else 0.85))
        self.body.dot('front', 3, row, buckle)
        self.body.dot('front', 4, row, tone(buckle, 0.8))

    def laces(self, color, row=9):
        for leg in self.legs():
            leg.dot('front', 1, row, color)
            leg.dot('front', 2, row + 1, color)
            leg.dot('front', 1, row + 1, tone(color, 0.7))

    def soles(self, color):
        for leg in self.legs():
            for face in SIDES:
                for fx in range(4):
                    leg.dot(face, fx, 11, color)
            leg.paint(plain(color, 4), sides=('bottom',))

    def hood(self, material, inner=(24, 24, 26)):
        def mask(face, w, h):
            m = np.ones((h, w), bool)
            if face == 'front':
                m[2:, 1:7] = False
            if face == 'bottom':
                m[:] = False
            return m

        self.hat.paint(material, mask=mask, soft=0.15)
        for fx in range(1, 7):
            self.hat.dot('front', fx, 1, inner)
        for fy in range(2, 8):
            self.head.blend('front', 1, fy, inner, 0.45)
            self.head.blend('front', 6, fy, inner, 0.45)
        for fx in range(2, 6):
            self.head.blend('front', fx, 2, inner, 0.35)

    def bandana(self, material, knot=True, span=(5, 8)):
        a, b = span

        def mask(face, w, h):
            m = np.zeros((h, w), bool)
            if face == 'front':
                m[a:b] = True
            elif face in ('west', 'east'):
                m[a] = True
                for i, fy in enumerate(range(a + 1, b)):
                    if face == 'west':
                        m[fy, 3 + 2 * i:] = True
                    else:
                        m[fy, :5 - 2 * i] = True
            elif face == 'back':
                m[a] = True
                if knot:
                    m[a + 1:a + 3, 3:5] = True
            return m

        self.hat.paint(material, mask=mask, soft=0.0)

    def write(self, path):
        self.p.save(path)


def open_front(gap):
    def mask(face, w, h):
        m = np.ones((h, w), bool)
        if face == 'front':
            m[gap[0]:gap[1], 3:5] = False
        return m

    return mask


def biker(uv):
    b = Bandit(uv, 101, (222, 178, 146))
    b.hair((30, 26, 24), front_rows=2, side_rows=3, back_rows=5, fringe=0.3)
    b.face(iris=(62, 44, 30))
    b.stubble((52, 40, 32), 0.6)
    b.torso(fabric((70, 70, 74), 12, 0.1), leather((38, 36, 38)), open_front((0, 3)))
    j = b.jacket
    for fy in range(3, 12):
        j.dot('front', 4, fy, (150, 150, 156))
    for fy, fx in ((0, 2), (1, 2), (0, 5), (1, 5), (2, 2)):
        j.dot('front', fx, fy, (64, 60, 62))
    j.dot('front', 1, 6, (120, 120, 126))
    j.dot('front', 6, 6, (120, 120, 126))
    for fx in range(8):
        j.dot('front', fx, 11, (28, 26, 28))
    b.sleeves(leather((38, 36, 38)), hands=plain((30, 28, 28), 6), hand_rows=2)
    for arm in b.arms():
        for face in SIDES:
            arm.dot(face, 1, 11, b.skin)
            arm.dot(face, 2, 11, tone(b.skin, 0.92))
    b.trousers(denim((56, 70, 98)), boots=leather((26, 24, 24)), boot_rows=3)
    for leg in b.legs():
        leg.dot('front', 1, 9, (170, 160, 130))
        leg.dot('front', 2, 9, (170, 160, 130))
        for fx in range(4):
            leg.blend('front', fx, 5, (150, 165, 185), 0.25)
    b.soles((14, 12, 12))
    b.belt((44, 30, 22), (200, 192, 160))
    red = fabric((168, 30, 32), 10, 0.0)

    def bandana(p_, x, y, w, h, face):
        rgb = red(p_, x, y, w, h, face)
        spots = ((np.arange(w)[None, :] + x * 2 + (np.arange(h)[:, None] + y) * 3) % 5 == 0)
        return np.where(spots[..., None], col((232, 214, 200)), rgb)

    b.bandana(bandana)
    return b


def scavenger(uv):
    b = Bandit(uv, 202, (186, 136, 102))
    b.hair((70, 50, 34), front_rows=2, side_rows=3, back_rows=4, crop=True)
    b.face(iris=(80, 60, 38))
    olive = fabric((92, 96, 62), 16, 0.3)
    b.torso(olive)
    body = b.body
    for fy in range(1, 4):
        body.dot('front', 3, fy, (214, 210, 196))
        body.dot('front', 4, fy, (214, 210, 196))
    for fy in range(7, 10):
        for fx in range(1, 7):
            body.blend('front', fx, fy, (60, 64, 40), 0.5)
    for fx in range(1, 7):
        body.blend('front', fx, 7, (40, 42, 28), 0.6)
    for fy in range(12):
        body.blend('front', 4, fy, (44, 46, 30), 0.25)
    b.sleeves(olive, hands=plain(b.skin, 8), hand_rows=1)
    for arm in b.arms():
        for face in SIDES:
            for fx in range(4):
                arm.dot(face, fx, 10, (70, 72, 46))
    b.hood(fabric((84, 88, 56), 14, 0.3))
    b.trousers(fabric((98, 80, 58), 14, 0.35), boots=leather((72, 50, 34)), boot_rows=3)
    b.laces((40, 30, 22))
    b.soles((40, 32, 26))
    for name, face in (('right_leg', 'west'), ('left_leg', 'east')):
        b.cover[name].paint(fabric((88, 72, 52), 12, 0.3), sides=(face,), mask=cells([(fy, fx) for fy in range(1, 5) for fx in range(4)]))
        for fx in range(4):
            b.cover[name].dot(face, fx, 1, (70, 56, 40))
    b.belt((52, 44, 34), (150, 150, 146))
    hat = b.hat
    grey = (96, 98, 100)
    for fy in range(5, 8):
        for fx in range(2, 6):
            hat.dot('front', fx, fy, tone(grey, 1.0 - (fy - 5) * 0.08))
    for fx in (1, 6):
        hat.dot('front', fx, 6, (44, 46, 48))
        hat.dot('front', fx, 7, (36, 38, 40))
    hat.dot('front', 2, 6, (60, 62, 64))
    hat.dot('front', 5, 6, (60, 62, 64))
    hat.dot('front', 3, 7, (40, 42, 44))
    hat.dot('front', 4, 7, (40, 42, 44))
    hat.dot('west', 7, 5, (40, 40, 42))
    hat.dot('east', 0, 5, (40, 40, 42))
    return b


def thug(uv):
    b = Bandit(uv, 303, (112, 76, 54))
    b.hair((18, 16, 16), front_rows=1, side_rows=3, back_rows=6, crop=True, opacity=0.8)
    b.face(iris=(36, 26, 20), brow=(20, 16, 14), lip=(84, 52, 42))
    b.stubble((20, 16, 14), 0.95, full=True)
    flannel = plaid((40, 20, 22), (120, 24, 28), (168, 36, 38), line=(30, 30, 30))
    b.torso(fabric((222, 220, 212), 10, 0.25), flannel, open_front((0, 12)))
    j = b.jacket
    for fy in range(0, 12, 3):
        j.dot('front', 2, fy + 1, (210, 206, 196))
    for fx in (1, 2, 5, 6):
        j.dot('front', fx, 0, (60, 20, 22))
    b.sleeves(plain(b.skin, 8), length=0, cover=flannel, cover_rows=(0, 5))
    for name in ('right_arm', 'left_arm'):
        b.cover[name].paint(plaid((60, 22, 24), (140, 28, 32), (180, 44, 46)), sides=SIDES, mask=rows(4, 6))
    for arm in b.arms():
        arm.dot('front', 2, 7, (54, 40, 46))
        arm.dot('front', 1, 8, (54, 40, 46))
    b.trousers(camo([(52, 62, 40), (86, 92, 58), (74, 58, 40), (28, 30, 24)]), boots=leather((22, 22, 24)), boot_rows=2)
    b.laces((200, 200, 196), 10)
    b.soles((220, 220, 214))
    b.belt((20, 20, 20), (170, 170, 176))
    for fx in (2, 3, 4, 5):
        b.body.dot('front', fx, 1 if fx in (2, 5) else 2, (190, 186, 170))
    return b


def raider(uv):
    b = Bandit(uv, 404, (176, 126, 92))
    b.hair((88, 62, 40), front_rows=2, side_rows=4, back_rows=6, fringe=0.5)
    b.face(iris=(56, 80, 60), brow=(70, 48, 30))
    b.stubble((86, 60, 40), 0.7)
    for fy, fx in ((2, 6), (3, 6), (4, 7)):
        b.head.blend('front', fx, fy, (150, 80, 70), 0.7)

    def beanie(face, w, hh):
        if face == 'bottom':
            return np.zeros((hh, w), bool)
        return np.ones((hh, w), bool) if face == 'top' else rows(0, 3)(face, w, hh)

    b.hat.paint(knit((52, 58, 50)), mask=beanie, soft=0.0)
    for face in SIDES:
        for fx in range(8):
            b.hat.dot(face, fx, 2, (38, 42, 36))
    henley = fabric((122, 120, 114), 14, 0.3)
    b.torso(henley, leather((96, 64, 40)), open_front((0, 12)))
    j = b.jacket
    for fy in range(12):
        fx = 1 + fy * 6 // 11
        j.dot('front', fx, fy, (54, 40, 28))
        if fy % 2 == 0:
            j.dot('front', fx, fy, (176, 40, 36))
        j.dot('back', 6 - fy * 6 // 11, fy, (54, 40, 28))
    for fy, fx in ((6, 1), (7, 1), (6, 6), (7, 6)):
        j.dot('front', fx, fy, (74, 48, 30))
    b.sleeves(henley, hands=plain((90, 66, 44), 8), hand_rows=2)
    for arm in b.arms():
        for face in SIDES:
            for fx in range(4):
                arm.dot(face, fx, 9, (100, 98, 92))
    b.trousers(fabric((84, 80, 62), 14, 0.35), boots=leather((60, 42, 28)), boot_rows=3)
    b.laces((30, 24, 18))
    b.soles((30, 24, 18))
    for name in ('right_leg', 'left_leg'):
        b.cover[name].paint(plain((40, 40, 40), 6), sides=('front',), mask=cells([(fy, fx) for fy in (5, 6) for fx in range(4)]))
    b.belt((60, 40, 26), (190, 170, 110))
    return b


def hooded(uv):
    b = Bandit(uv, 505, (224, 186, 158))
    b.hair((120, 84, 50), front_rows=2, side_rows=3, back_rows=4)
    b.face(iris=(60, 90, 120), brow=(110, 78, 48))
    navy = fabric((40, 46, 70), 12, 0.25)
    b.torso(navy)
    for fy in range(1, 5):
        b.body.dot('front', 3, fy, (200, 200, 206))
        b.body.dot('front', 4, fy, (200, 200, 206))
    for fy in range(7, 10):
        for fx in range(1, 7):
            b.body.blend('front', fx, fy, (28, 32, 50), 0.4)
    b.sleeves(navy, hands=plain(b.skin, 8), hand_rows=1)
    for arm in b.arms():
        for face in SIDES:
            for fx in range(4):
                arm.dot(face, fx, 10, (30, 34, 52))
    b.hood(fabric((36, 42, 64), 12, 0.25), inner=(18, 18, 22))
    b.trousers(fabric((112, 112, 116), 10, 0.2), boots=plain((214, 214, 210), 6), boot_rows=2)
    b.soles((150, 150, 150))
    for name, face in (('right_leg', 'west'), ('left_leg', 'east')):
        for fy in range(10):
            b.limb[name].dot(face, 1, fy, (226, 226, 224))
            b.limb[name].dot(face, 2, fy, (226, 226, 224))
    for leg in b.legs():
        leg.dot('front', 1, 10, (40, 46, 70))
        leg.dot('front', 2, 10, (40, 46, 70))
    black = plain((24, 24, 26), 6)

    def skull(p_, x, y, w, hh, face):
        rgb = black(p_, x, y, w, hh, face)
        if face == 'front':
            rgb[5, 3] = rgb[5, 4] = (150, 148, 144)
            for fx in range(1, 7):
                rgb[6, fx] = (232, 230, 222) if fx % 2 else (168, 166, 160)
                rgb[7, fx] = (232, 230, 222) if fx % 2 == 0 else (168, 166, 160)
        return rgb

    b.bandana(skull, knot=False)
    return b


def mercenary(uv):
    b = Bandit(uv, 606, (150, 104, 74))
    b.hair((24, 20, 18), front_rows=1, side_rows=3, back_rows=4, crop=True)
    b.face(iris=(40, 30, 22), brow=(26, 20, 16))
    b.stubble((30, 24, 20), 0.5)
    h = b.head
    for fx in range(1, 7):
        h.dot('front', fx, 4, (18, 18, 20) if fx not in (3, 4) else (40, 40, 42))
    h.dot('front', 1, 4, (70, 90, 110))
    h.dot('front', 5, 4, (70, 90, 110))
    for side, span in (('west', range(4, 8)), ('east', range(0, 4))):
        for fx in span:
            h.dot(side, fx, 4, (24, 24, 26))

    def cap(face, w, hh):
        if face == 'bottom':
            return np.zeros((hh, w), bool)
        return np.ones((hh, w), bool) if face == 'top' else rows(0, 2)(face, w, hh)

    b.hat.paint(fabric((30, 32, 34), 8, 0.1), mask=cap, soft=0.0)
    for fx in range(1, 7):
        b.hat.dot('front', fx, 2, (20, 20, 22))
    b.hat.dot('front', 3, 1, (120, 120, 124))
    b.hat.dot('front', 4, 1, (120, 120, 124))
    shirt = fabric((36, 38, 40), 10, 0.15)

    def carrier(face, w, hh):
        m = np.zeros((hh, w), bool)
        if face in ('front', 'back'):
            m[2:10] = True
            m[0:2, 1:3] = True
            m[0:2, 5:7] = True
        elif face in ('west', 'east'):
            m[4:9] = True
        elif face == 'top':
            m[:, 1:3] = True
            m[:, 5:7] = True
        return m

    b.torso(shirt, fabric((140, 118, 84), 12, 0.25), carrier)
    j = b.jacket
    for fx in (1, 3, 5):
        for fy in range(5, 9):
            j.dot('front', fx, fy, (118, 98, 68))
            j.dot('front', fx + 1, fy, (128, 108, 76))
        j.dot('front', fx, 5, (96, 80, 56))
        j.dot('front', fx + 1, 5, (96, 80, 56))
    for fx in range(8):
        j.dot('front', fx, 2, (110, 92, 64))
        j.dot('back', fx, 2, (110, 92, 64))
    j.dot('front', 6, 3, (60, 60, 60))
    j.dot('front', 6, 4, (180, 40, 30))
    b.sleeves(shirt, hands=plain((26, 26, 28), 6), hand_rows=2)
    for name in ('right_arm', 'left_arm'):
        b.cover[name].paint(fabric((52, 54, 50), 8, 0.1), sides=('west', 'east'), mask=cells([(fy, fx) for fy in range(1, 4) for fx in range(1, 3)]))
    b.trousers(fabric((72, 74, 76), 12, 0.25), boots=leather((24, 22, 22)), boot_rows=3)
    b.laces((50, 50, 50))
    b.soles((12, 12, 12))
    for name in ('right_leg', 'left_leg'):
        b.cover[name].paint(plain((26, 26, 28), 6), sides=('front', 'west', 'east'), mask=cells([(fy, fx) for fy in (5, 6) for fx in range(4)]))
    b.belt((26, 26, 28), (90, 90, 94))
    return b


OUTFITS = [biker, scavenger, thug, raider, hooded, mercenary]

if __name__ == '__main__':
    uv, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for i, make in enumerate(OUTFITS):
        make(uv).write(os.path.join(out, 'bandit_%d.png' % i))
