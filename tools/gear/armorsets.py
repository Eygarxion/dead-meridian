import sys

import numpy as np

import mats as M
from armorbuild import Slot, build_set


def slots():
    return {'helmet': Slot(), 'chestplate': Slot(), 'leggings': Slot(), 'boots': Slot()}


def pair(slot, part, lo, hi, mat):
    other = {'right_arm': 'left_arm', 'right_leg': 'left_leg'}[part]
    slot.add(part, lo, hi, mat)
    slot.add(other, (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), mat)


def sym(slot, part, lo, hi, mat):
    slot.add(part, lo, hi, mat)
    slot.add(part, (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), mat)


def seams(base, lines=(), color_k=0.8, width=0.26):
    def fn(f, c):
        p = f.pos
        for axis, at, faces in lines:
            if faces and f.name not in faces:
                continue
            d = np.abs(p[..., axis] - at)
            c = M.shade_where(c, d < width, color_k)
            c = M.shade_where(c, (d >= width) & (d < width + 0.5), 1.06)
        return c
    return M.decal(base, fn)


def rounded(base, faces=('north',), alpha_corners=True):
    def fn(f, c):
        if f.name in faces and alpha_corners:
            H, W = c.shape[:2]
            for (y, x) in ((0, 0), (0, W - 1), (H - 1, 0), (H - 1, W - 1)):
                c[y, x, 3] = 0
        return c
    return M.decal(base, fn)


def rim(base, color, faces=('north',)):
    def fn(f, c):
        if f.name in faces:
            M.paint_where(c, f.edge == 0, color)
        return c
    return M.decal(base, fn)


def hazmat():
    s = slots()
    suit = M.fabric((206, 172, 38), seed=301, wrinkle=0.1)
    suit_dark = M.fabric((176, 146, 30), seed=302)
    rub = M.rubber((32, 33, 32), seed=303)
    mask_rub = M.rubber((44, 46, 44), seed=304)
    tape = M.fabric((128, 130, 128), seed=305, weave=0.08)
    lens = rim(rounded(M.glass((48, 86, 92))), (120, 122, 118))
    can = M.decal(M.painted((84, 92, 56), chip=0.1, seed=306), lambda f, c: M.shade_where(c, (np.floor(f.pos[..., 2] * 2.2) % 2 == 0) & f.side, 0.82))
    cap = M.decal(M.steel((96, 98, 92), seed=307), lambda f, c: M.shade_where(c, (f.name == 'north') & ((f.i % 3 == 1) & (f.j % 3 == 1)), 0.25))
    hood = seams(suit, [(0, 0.0, ('up', 'south')), (1, -6.9, ('west', 'east', 'south'))])
    h = s['helmet']
    h.add('head', (-4.75, -8.85, -4.75), (4.75, 0.6, 4.75), hood)
    h.add('head', (-4.2, -9.3, -4.2), (4.2, -8.85, 4.2), hood)
    h.add('head', (-3.7, -6.9, -5.15), (3.7, -0.2, -4.75), mask_rub)
    h.add('head', (-3.15, -5.95, -5.5), (-0.65, -3.65, -5.1), lens)
    h.add('head', (0.65, -5.95, -5.5), (3.15, -3.65, -5.1), lens)
    h.add('head', (-1.45, -3.6, -5.9), (1.45, -0.8, -5.15), rub)
    sym(h, 'head', (1.4, -2.9, -5.65), (2.1, -1.6, -5.05), M.steel((70, 72, 70), seed=308))
    h.child('head', 'filter', (0, -2.2, -5.85), (25, 0, 0))
    h.add('filter', (-1.25, -1.2, -2.4), (1.25, 1.2, 0), can)
    h.add('filter', (-0.95, -1.5, -2.4), (0.95, 1.5, 0), can)
    h.add('filter', (-0.85, -0.85, -2.75), (0.85, 0.85, -2.4), cap)

    c = s['chestplate']
    jacket = seams(suit, [(1, 4.6, ('west', 'east', 'south')), (0, 0.0, ('south',))])
    c.add('body', (-4.48, -0.48, -2.48), (4.48, 12.5, 2.48), jacket)
    c.add('body', (-0.7, -0.1, -2.74), (0.7, 12.2, -2.48), M.decal(suit_dark, lambda f, c2: M.shade_where(c2, (f.name == 'north') & (f.j % 4 == 0), 0.75)))
    c.add('body', (1.4, 2.0, -2.78), (2.6, 4.4, -2.48), M.decal(M.solid((150, 154, 150), 0.05), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (f.pos[..., 1] < 2.6), (60, 60, 60))))
    pair(c, 'right_arm', (-3.48, -2.48, -2.48), (1.48, 7.2, 2.48), seams(suit, [(1, 1.6, ())]))
    pair(c, 'right_arm', (-3.62, 6.3, -2.62), (1.62, 7.5, 2.62), tape)
    pair(c, 'right_arm', (-3.78, 7.3, -2.78), (1.78, 8.5, 2.78), rub)
    pair(c, 'right_arm', (-3.56, 8.5, -2.56), (1.56, 10.5, 2.56), M.decal(rub, lambda f, c2: M.shade_where(c2, f.side & (f.j % 3 == 0), 0.8)))

    l = s['leggings']
    l.add('body', (-4.56, 8.4, -2.56), (4.56, 12.45, 2.56), suit)
    l.add('body', (-4.68, 9.6, -2.68), (4.68, 10.7, 2.68), M.decal(M.fabric((30, 30, 30), seed=309), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.8), (150, 150, 146))))
    pair(l, 'right_leg', (-2.38, -0.3, -2.38), (2.38, 9.0, 2.38), seams(suit, [(0, -2.38, ())], width=0.3))
    pair(l, 'right_leg', (-2.52, 4.4, -2.64), (2.52, 7.0, -2.38), suit_dark)

    b = s['boots']
    pair(b, 'right_leg', (-2.62, 6.2, -2.62), (2.62, 12.35, 2.62), rub)
    pair(b, 'right_leg', (-2.76, 5.9, -2.76), (2.76, 7.0, 2.76), tape)
    pair(b, 'right_leg', (-2.62, 9.4, -3.35), (2.62, 11.45, -2.62), rub)
    pair(b, 'right_leg', (-2.74, 11.45, -3.45), (2.74, 12.45, 2.74), M.decal(M.rubber((22, 22, 22), seed=310), lambda f, c2: M.shade_where(c2, f.side & (f.i % 2 == 0), 0.7)))
    return s


PALETTES = {
    'desert': {
        'camo': ((192, 170, 128), [((160, 132, 94), 2.6, 0.55), ((126, 104, 74), 1.8, 0.66), ((214, 200, 162), 1.0, 0.72)]),
        'gear': (176, 152, 110), 'gear2': (150, 128, 92), 'helmet': (178, 156, 112), 'boot': (168, 140, 100),
        'glove': (150, 128, 96), 'sole': (60, 50, 40), 'pad': (140, 118, 86),
    },
    'forest': {
        'camo': ((96, 106, 66), [((96, 76, 50), 2.4, 0.56), ((54, 66, 42), 1.9, 0.6), ((30, 30, 26), 1.3, 0.7)]),
        'gear': (84, 92, 60), 'gear2': (66, 74, 48), 'helmet': (82, 90, 58), 'boot': (70, 54, 38),
        'glove': (60, 62, 46), 'sole': (34, 30, 26), 'pad': (54, 60, 42),
    },
    'night': {
        'camo': ((48, 49, 53), [((38, 39, 43), 2.2, 0.62), ((60, 61, 66), 1.4, 0.7)]),
        'gear': (42, 43, 46), 'gear2': (32, 33, 36), 'helmet': (50, 51, 55), 'boot': (34, 34, 36),
        'glove': (38, 38, 40), 'sole': (24, 24, 24), 'pad': (56, 56, 60),
    },
}


def webbing(color, seed):
    base = M.fabric(color, seed=seed, weave=0.1, wrinkle=0.03)
    return M.decal(base, lambda f, c: M.shade_where(c, f.side & (np.floor(f.pos[..., 1] * 1.6) % 2 == 0), 0.9))


def pouch(color, seed):
    base = M.fabric(color, seed=seed, weave=0.08, wrinkle=0.03)

    def fn(f, c):
        if f.name == 'north':
            H = c.shape[0]
            flap = f.j < max(2, H // 3)
            c = M.shade_where(c, flap, 1.08)
            c = M.shade_where(c, f.j == max(2, H // 3), 0.6)
        if f.name == 'up':
            c = M.shade_where(c, np.ones(c.shape[:2], bool), 1.05)
        return c
    return M.decal(base, fn)


def military(kind):
    P = PALETTES[kind]
    s = slots()
    camo = M.camo(P['camo'][0], P['camo'][1], seed={'desert': 401, 'forest': 411, 'night': 421}[kind])
    gear = webbing(P['gear'], 431)
    gear2 = webbing(P['gear2'], 432)
    pch = pouch(P['gear'], 433)
    pch2 = pouch(P['gear2'], 434)
    helmet = M.decal(M.painted(P['helmet'], under=M.solid((60, 60, 56)), chip=0.08, seed=435, var=0.05), lambda f, c: M.shade_where(c, f.edge == 0, 0.85))
    rail = M.steel((58, 60, 62), dark=True, seed=436)
    black = M.rubber((30, 31, 32), seed=437)
    lens = rim(M.glass((70, 62, 40) if kind == 'desert' else (50, 66, 60)), (40, 40, 40))
    h = s['helmet']
    if kind == 'night':
        bal = M.decal(M.fabric((28, 28, 30), seed=438, weave=0.08), lambda f, c: eye_slot(f, c))
        h.add('head', (-4.56, -8.56, -4.56), (4.56, 0.56, 4.56), bal)
    h.add('head', (-4.85, -8.7, -4.85), (4.85, -5.6, 4.85), helmet)
    h.add('head', (-4.2, -9.3, -4.2), (4.2, -8.7, 4.2), helmet)
    h.add('head', (-4.85, -5.6, 1.0), (4.85, -3.6, 4.85), helmet)
    sym(h, 'head', (3.95, -5.6, -3.4), (4.85, -4.7, 1.0), helmet)
    sym(h, 'head', (4.85, -7.4, -2.8), (5.2, -6.6, 2.4), rail)
    sym(h, 'head', (4.6, -5.0, -1.5), (5.55, -2.6, 1.3), black)
    h.add('head', (-0.9, -8.2, -5.25), (0.9, -6.6, -4.85), rail)
    if kind == 'night':
        h.child('head', 'nvg', (0, -8.0, -5.25), (-35, 0, 0))
        h.add('nvg', (-0.6, -0.6, -1.4), (0.6, 0.6, 0), rail)
        h.add('nvg', (-2.1, -1.1, -3.4), (-0.15, 0.9, -1.4), black)
        h.add('nvg', (0.15, -1.1, -3.4), (2.1, 0.9, -1.4), black)
        h.add('nvg', (-1.9, -0.9, -3.7), (-0.35, 0.7, -3.4), lens)
        h.add('nvg', (0.35, -0.9, -3.7), (1.9, 0.7, -3.4), lens)
    else:
        h.add('head', (-4.95, -6.5, -4.95), (4.95, -5.9, 4.95), M.fabric((36, 36, 34), seed=439))
        h.add('head', (-3.6, -7.5, -5.4), (-0.3, -5.9, -4.95), lens)
        h.add('head', (0.3, -7.5, -5.4), (3.6, -5.9, -4.95), lens)
        h.add('head', (-0.3, -7.2, -5.3), (0.3, -6.2, -4.95), black)
    if kind == 'desert':
        scarf = M.decal(M.fabric((206, 190, 150), seed=440, wrinkle=0.15), lambda f, c: M.shade_where(c, (np.floor(f.pos[..., 0] * 1.2 + f.pos[..., 1] * 1.2 + f.pos[..., 2] * 1.2) % 4 == 0), 0.82))
        h.add('head', (-4.6, -3.5, -4.6), (4.6, 0.6, 4.6), scarf)
        h.add('head', (-4.9, -1.2, -4.9), (4.9, 0.9, 4.9), scarf)
    if kind == 'forest':
        leaf = M.camo((70, 92, 48), [((92, 112, 58), 0.6, 0.55), ((48, 62, 34), 0.5, 0.6)], seed=441)
        for x, z, rot in ((-2.6, -1.0, 0), (1.8, 1.6, 0), (-0.4, 2.8, 0), (2.6, -2.2, 0)):
            h.add('head', (x - 0.9, -9.8, z - 0.5), (x + 0.9, -9.2, z + 0.5), leaf)
        h.add('head', (-4.9, -7.6, -4.9), (4.9, -7.0, 4.9), M.rubber((30, 30, 30), seed=442))

    c = s['chestplate']
    c.add('body', (-4.42, -0.42, -2.42), (4.42, 11.2, 2.42), camo)
    pair(c, 'right_arm', (-3.42, -2.42, -2.42), (1.42, 8.6, 2.42), camo)
    pair(c, 'right_arm', (-3.62, -0.8, -1.3), (-3.42, 2.2, 1.3), M.decal(camo, lambda f, c2: M.paint_where(c2, (f.name == 'west') & (f.pos[..., 1] < 2.0) & (f.pos[..., 1] > 1.0), (60, 60, 56), 0.5)))
    pair(c, 'right_arm', (-3.55, 3.6, -2.55), (1.55, 5.6, 2.55), pouch(P['pad'], 443))
    glove = M.decal(M.fabric(P['glove'], seed=444), lambda f, c2: M.shade_where(c2, f.side & (f.pos[..., 1] > 11.0), 0.8))
    pair(c, 'right_arm', (-3.52, 8.4, -2.52), (1.52, 10.45, 2.52), glove)
    pair(c, 'right_arm', (-3.62, 8.4, -2.62), (1.62, 8.95, 2.62), black)
    c.add('body', (-3.7, 0.8, -3.35), (3.7, 8.8, -2.42), gear)
    c.add('body', (-3.7, 0.8, 2.42), (3.7, 9.2, 3.3), gear)
    sym(c, 'body', (4.42, 4.6, -2.6), (4.8, 8.8, 2.6), gear2)
    sym(c, 'body', (1.6, -0.7, -2.7), (3.1, 1.0, 2.7), gear2)
    for x0 in (-3.4, -1.05, 1.3):
        c.add('body', (x0, 4.2, -4.35), (x0 + 2.1, 7.6, -3.35), pch)
    c.add('body', (-2.0, 1.5, -3.85), (2.0, 3.8, -3.35), pch2)
    c.add('body', (-2.9, 1.8, 3.3), (2.9, 8.0, 4.4), pch2)
    if kind == 'night':
        c.add('body', (2.3, 0.7, -4.2), (3.5, 3.6, -3.35), black)
        c.add('body', (3.0, -2.6, -3.95), (3.3, 0.7, -3.65), black)
        c.add('body', (-2.9, 0.9, -3.48), (-1.1, 1.9, -3.35), M.solid((70, 72, 74), 0.04))
    else:
        c.add('body', (2.4, 1.0, -4.05), (3.4, 3.4, -3.35), black)

    l = s['leggings']
    pair(l, 'right_leg', (-2.32, -0.3, -2.32), (2.32, 9.6, 2.32), camo)
    pair(l, 'right_leg', (-2.6, 1.6, -1.5), (-2.32, 4.8, 1.5), pouch(P['camo'][0], 445))
    pair(l, 'right_leg', (-2.55, 4.8, -2.75), (2.55, 7.4, -2.32), M.decal(M.rubber(P['pad'], seed=446), lambda f, c2: M.shade_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 1] - 18.1) < 0.4), 0.7)))
    l.add('body', (-4.5, 8.6, -2.5), (4.5, 12.3, 2.5), camo)
    l.add('body', (-4.68, 9.0, -2.68), (4.68, 11.0, 2.68), M.decal(gear2, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.9), (70, 70, 66))))
    l.add('body', (-4.95, 9.6, -1.4), (-4.68, 13.6, 1.2), gear)
    l.add('body', (-5.1, 9.0, -0.9), (-4.68, 10.2, 0.4), black)

    b = s['boots']
    boot = M.decal(M.fabric(P['boot'], seed=447, weave=0.1), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(np.abs(f.pos[..., 0]) - 1.9) < 0.45) & (f.j % 2 == 0) & (f.pos[..., 1] < 22.5), (40, 36, 30)))
    pair(b, 'right_leg', (-2.55, 6.6, -2.55), (2.55, 12.35, 2.55), boot)
    pair(b, 'right_leg', (-2.55, 9.8, -3.25), (2.55, 11.5, -2.55), boot)
    pair(b, 'right_leg', (-2.66, 11.5, -3.35), (2.66, 12.45, 2.66), M.decal(M.rubber(P['sole'], seed=448), lambda f, c2: M.shade_where(c2, f.side & (f.i % 2 == 0), 0.75)))
    return s


def eye_slot(f, c):
    if f.name == 'north':
        p = f.pos
        hole = (p[..., 1] > -5.6) & (p[..., 1] < -3.5) & (np.abs(p[..., 0]) < 3.4)
        c[..., 3] = np.where(hole, 0, c[..., 3])
        c = M.shade_where(c, (~hole) & (p[..., 1] > -6.1) & (p[..., 1] < -3.0) & (np.abs(p[..., 0]) < 3.9), 0.75)
    return c


def police():
    s = slots()
    navy = M.fabric((40, 50, 76), seed=501, wrinkle=0.09)
    shirt = M.fabric((116, 142, 178), seed=502, wrinkle=0.1)
    vest = webbing((30, 34, 44), 503)
    black = M.rubber((26, 26, 28), seed=504)
    leather = M.decal(M.rubber((22, 22, 24), seed=505), lambda f, c: M.shade_where(c, f.edge == 0, 1.5))
    silver = M.steel((196, 198, 204), seed=506)
    h = s['helmet']
    cap = M.fabric((34, 42, 66), seed=507, weave=0.08)
    h.add('head', (-4.6, -9.4, -4.6), (4.6, -6.6, 4.6), cap)
    h.add('head', (-5.0, -10.2, -5.0), (5.0, -9.4, 5.0), cap)
    h.add('head', (-4.65, -7.4, -4.65), (4.65, -6.3, 4.65), M.decal(M.fabric((20, 20, 22), seed=508), lambda f, c: M.paint_where(c, f.side & (np.abs(f.pos[..., 1] + 7.0) < 0.18), (190, 190, 196))))
    h.add('head', (-0.75, -9.3, -4.95), (0.75, -7.6, -4.6), M.decal(silver, lambda f, c: M.paint_where(c, (f.name == 'north') & (f.edge > 0) & ((f.i + f.j) % 2 == 0), (214, 176, 70), 0.6)))
    h.child('head', 'peak', (0, -6.4, -4.6), (18, 0, 0))
    h.add('peak', (-3.9, -0.4, -3.4), (3.9, 0.1, 0), leather)

    c = s['chestplate']
    c.add('body', (-4.42, -0.42, -2.42), (4.42, 11.2, 2.42), M.decal(shirt, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.2) & (f.j % 5 == 2), (220, 224, 230))))
    pair(c, 'right_arm', (-3.42, -2.42, -2.42), (1.42, 8.6, 2.42), shirt)
    pair(c, 'right_arm', (-3.6, -2.62, -1.6), (-0.4, -2.42, 1.6), navy)
    pair(c, 'right_arm', (-3.55, 8.3, -2.55), (1.55, 10.45, 2.55), leather)
    c.add('body', (-4.75, 0.5, -2.95), (4.75, 10.0, 2.95), M.decal(vest, lambda f, c2: M.paint_where(c2, (f.name == 'south') & (np.abs(f.pos[..., 1] - 3.2) < 0.55), (196, 198, 190))))
    sym(c, 'body', (1.7, -0.6, -3.0), (3.1, 0.6, 3.0), vest)
    c.add('body', (1.4, 1.3, -3.65), (2.8, 3.6, -2.95), black)
    c.add('body', (2.25, -0.3, -3.45), (2.55, 1.3, -3.15), black)
    c.add('body', (-2.7, 1.8, -3.12), (-1.3, 3.4, -2.95), M.decal(silver, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (f.edge > 0), (214, 176, 70), 0.55)))
    c.add('body', (-3.6, 5.2, -3.4), (-1.2, 7.4, -2.95), pouch((30, 34, 44), 509))
    c.add('body', (1.2, 5.2, -3.4), (3.6, 7.4, -2.95), pouch((30, 34, 44), 510))

    l = s['leggings']
    pants = M.decal(navy, lambda f, c2: M.paint_where(c2, f.side & (f.name in ('west', 'east')) & (np.abs(f.pos[..., 2]) < 0.3), (70, 84, 118)))
    pair(l, 'right_leg', (-2.32, -0.3, -2.32), (2.32, 9.6, 2.32), pants)
    l.add('body', (-4.5, 8.6, -2.5), (4.5, 12.3, 2.5), navy)
    l.add('body', (-4.7, 9.0, -2.7), (4.7, 10.9, 2.7), M.decal(leather, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.7), (190, 192, 198))))
    l.add('body', (-5.1, 9.4, -1.2), (-4.7, 13.4, 1.0), leather)
    l.add('body', (-5.05, 8.5, -0.9), (-4.75, 9.6, 0.3), M.rubber((40, 40, 42), seed=511))
    l.add('body', (4.7, 9.6, -1.0), (5.0, 11.4, 0.6), leather)
    l.add('body', (-1.6, 9.2, 2.7), (1.6, 10.8, 3.2), leather)

    b = s['boots']
    shoe = M.decal(M.rubber((20, 20, 22), seed=512), lambda f, c2: M.shade_where(c2, (f.name == 'north') & (f.j < 2), 1.6))
    pair(b, 'right_leg', (-2.55, 7.4, -2.55), (2.55, 12.35, 2.55), shoe)
    pair(b, 'right_leg', (-2.55, 10.0, -3.2), (2.55, 11.6, -2.55), shoe)
    pair(b, 'right_leg', (-2.65, 11.6, -3.3), (2.65, 12.45, 2.65), M.rubber((14, 14, 14), seed=513))
    return s


def stripes_band(base, bands, faces=None):
    def fn(f, c):
        if faces and f.name not in faces:
            return c
        y = f.pos[..., 1]
        for y0, y1 in bands:
            inside = (y >= y0) & (y < y1)
            mid = (y >= y0 + (y1 - y0) * 0.3) & (y < y1 - (y1 - y0) * 0.3)
            c = M.paint_where(c, inside, (222, 196, 40))
            c = M.paint_where(c, mid, (214, 216, 210))
        return c
    return M.decal(base, fn)


def firefighter():
    s = slots()
    tan = M.fabric((150, 128, 84), seed=601, wrinkle=0.14)
    tan_dark = M.fabric((122, 102, 64), seed=602)
    black = M.rubber((26, 26, 28), seed=603)
    red = M.painted((168, 28, 24), under=M.solid((40, 40, 40)), chip=0.06, seed=604)
    brass = M.steel((190, 150, 64), seed=605)
    h = s['helmet']
    hood = M.decal(M.fabric((132, 118, 92), seed=606), lambda f, c: face_hole(f, c))
    h.add('head', (-4.56, -8.56, -4.56), (4.56, 0.56, 4.56), hood)
    h.add('head', (-4.7, -9.6, -4.7), (4.7, -6.4, 4.7), stripes_band(red, [(-7.4, -6.7)]))
    h.add('head', (-3.9, -10.3, -3.9), (3.9, -9.6, 3.9), red)
    h.add('head', (-0.55, -10.8, -3.8), (0.55, -10.3, 4.2), red)
    h.add('head', (-5.3, -6.5, -5.6), (5.3, -6.0, -4.7), red)
    sym(h, 'head', (4.7, -6.5, -4.7), (5.6, -6.0, 4.7), red)
    h.child('head', 'tail', (0, -6.4, 4.7), (-20, 0, 0))
    h.add('tail', (-5.4, -0.2, 0), (5.4, 0.35, 3.4), red)
    h.add('head', (-1.7, -9.5, -5.15), (1.7, -6.8, -4.7), M.decal(M.fabric((30, 30, 30), seed=607), lambda f, c: M.paint_where(c, (f.name == 'north') & (f.edge == 1), (214, 176, 70))))
    h.add('head', (-1.0, -2.9, -5.3), (1.0, -0.6, -4.56), black)
    h.add('head', (-0.6, -2.4, -5.6), (0.6, -1.0, -5.3), M.steel((90, 92, 94), seed=608))

    c = s['chestplate']
    coat = stripes_band(M.decal(tan, lambda f, c2: M.shade_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0] - 0.0) < 0.25), 0.7)), [(7.0, 8.2), (11.2, 12.4)])
    c.add('body', (-4.7, -0.6, -2.7), (4.7, 13.0, 2.7), coat)
    c.add('body', (-4.5, -1.6, -2.95), (4.5, -0.3, 2.95), tan_dark)
    sym(c, 'body', (-3.2, -0.8, -2.98), (-1.9, 9.6, -2.7), black)
    sym(c, 'body', (-3.2, -0.8, 2.7), (-1.9, 9.6, 3.0), black)
    c.add('body', (-3.4, 0.2, 3.0), (3.4, 11.0, 3.4), black)
    tank = M.decal(M.painted((200, 196, 186), under=M.solid((90, 90, 90)), chip=0.04, seed=609), lambda f, c2: M.paint_where(c2, (np.abs(f.pos[..., 1] - 2.0) < 0.35), (200, 40, 32)))
    c.add('body', (-1.6, 0.4, 3.4), (1.6, 9.6, 6.4), tank)
    c.add('body', (-1.25, 0.1, 3.0), (1.25, 9.9, 6.8), tank)
    c.add('body', (-0.7, 9.6, 4.2), (0.7, 11.0, 5.6), M.steel((120, 122, 126), seed=610))
    c.add('body', (2.1, 3.6, -3.4), (3.3, 4.8, -2.95), M.decal(M.solid((200, 200, 196), 0.03), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (f.edge == 0), (30, 30, 30))))
    sleeve = stripes_band(tan, [(7.0, 8.0)])
    pair(c, 'right_arm', (-3.65, -2.65, -2.65), (1.65, 8.4, 2.65), sleeve)
    glove = M.decal(M.fabric((176, 150, 70), seed=611), lambda f, c2: M.shade_where(c2, f.side & (f.j % 4 == 0), 0.85))
    pair(c, 'right_arm', (-3.75, 8.0, -2.75), (1.75, 10.6, 2.75), glove)

    l = s['leggings']
    pair(l, 'right_leg', (-2.45, -0.3, -2.45), (2.45, 9.0, 2.45), stripes_band(tan, [(16.6, 17.6)]))
    pair(l, 'right_leg', (-2.6, 3.8, -2.7), (2.6, 6.2, -2.45), tan_dark)
    l.add('body', (-4.6, 8.2, -2.6), (4.6, 12.4, 2.6), tan)
    sym(l, 'body', (-3.0, 6.0, -2.85), (-2.0, 9.2, 2.85), M.fabric((170, 30, 26), seed=612))

    b = s['boots']
    boot = M.rubber((22, 22, 24), seed=613)
    pair(b, 'right_leg', (-2.62, 5.0, -2.62), (2.62, 12.35, 2.62), stripes_band(boot, [(17.8, 18.6)]))
    sym(b, 'right_leg', (-2.9, 4.4, -0.5), (-2.62, 5.6, 0.5), boot)
    pair(b, 'right_leg', (-2.62, 9.6, -3.3), (2.62, 11.5, -2.62), boot)
    pair(b, 'right_leg', (-2.72, 11.5, -3.4), (2.72, 12.45, 2.72), M.decal(M.rubber((40, 30, 22), seed=614), lambda f, c2: M.shade_where(c2, f.side & (f.i % 2 == 0), 0.7)))
    return s


def face_hole(f, c):
    if f.name == 'north':
        p = f.pos
        hole = (p[..., 1] > -6.4) & (p[..., 1] < -0.6) & (np.abs(p[..., 0]) < 3.3)
        cut = hole & ~(((p[..., 1] < -5.8) | (p[..., 1] > -1.2)) & (np.abs(p[..., 0]) > 2.7))
        c[..., 3] = np.where(cut, 0, c[..., 3])
        ring = (~cut) & (p[..., 1] > -6.9) & (p[..., 1] < -0.1) & (np.abs(p[..., 0]) < 3.8)
        c = M.paint_where(c, ring, (28, 28, 30))
    return c


def glasses(h, frame, lens_color=(150, 180, 190), round_=False):
    lens = rim(M.glass(lens_color), (30, 30, 30))
    h.add('head', (-3.6, -5.6, -4.7), (-0.6, -3.7, -4.45), lens)
    h.add('head', (0.6, -5.6, -4.7), (3.6, -3.7, -4.45), lens)
    h.add('head', (-0.6, -5.0, -4.65), (0.6, -4.5, -4.45), frame)
    sym(h, 'head', (3.6, -5.2, -4.65), (4.45, -4.7, 1.5), frame)


def scientist():
    s = slots()
    coat = M.fabric((226, 228, 224), seed=701, wrinkle=0.12)
    coat_dark = M.fabric((200, 202, 198), seed=702)
    shirt = M.fabric((120, 156, 196), seed=703, wrinkle=0.06)
    slacks = M.fabric((62, 64, 70), seed=704, wrinkle=0.08)
    shoe = M.decal(M.rubber((56, 40, 30), seed=705), lambda f, c: M.shade_where(c, (f.name == 'north') & (f.j < 2), 1.4))
    frame = M.rubber((24, 24, 26), seed=706)
    h = s['helmet']
    glasses(h, frame, (170, 200, 205))
    mask = M.decal(M.fabric((150, 196, 204), seed=707, weave=0.08), lambda f, c: M.shade_where(c, f.side & (f.j % 2 == 0), 0.94))
    h.add('head', (-3.4, -3.3, -4.75), (3.4, -0.3, -4.45), mask)
    sym(h, 'head', (3.4, -3.0, -4.6), (4.6, -2.6, 1.0), M.fabric((230, 230, 230), seed=708))

    c = s['chestplate']
    c.add('body', (-4.42, -0.42, -2.42), (4.42, 11.2, 2.42), M.decal(shirt, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.55) & (f.pos[..., 1] > 0.6) & (f.pos[..., 1] < 8.0), (110, 34, 40))))
    front = lambda f, c2: M.shade_where(c2, (f.name == 'north') & (np.abs(np.abs(f.pos[..., 0]) - 1.25) < 0.22), 0.78)
    sym(c, 'body', (1.3, -0.6, -2.75), (4.72, 13.6, 2.72), M.decal(coat, front))
    c.add('body', (-1.3, -0.6, 2.42), (1.3, 13.6, 2.72), coat)
    sym(c, 'body', (0.6, -0.9, -2.95), (2.2, 0.6, -2.4), coat_dark)
    c.add('body', (2.0, 2.2, -3.05), (3.6, 4.8, -2.72), M.decal(M.solid((236, 236, 232), 0.03), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (f.pos[..., 1] < 3.4), (40, 90, 160))))
    c.add('body', (-3.6, 2.4, -2.95), (-2.0, 4.2, -2.72), coat_dark)
    c.add('body', (-3.2, 1.6, -3.05), (-2.9, 3.2, -2.85), M.solid((40, 60, 150), 0.04))
    c.add('body', (-3.8, 8.0, -2.95), (-1.6, 10.6, -2.72), coat_dark)
    pair(c, 'right_arm', (-3.55, -2.55, -2.55), (1.55, 9.8, 2.55), M.decal(coat, lambda f, c2: M.shade_where(c2, f.side & (np.abs(f.pos[..., 1] - 8.8) < 0.3), 0.85)))

    l = s['leggings']
    pair(l, 'right_leg', (-2.32, -0.3, -2.32), (2.32, 9.6, 2.32), slacks)
    l.add('body', (-4.5, 8.6, -2.5), (4.5, 12.3, 2.5), slacks)
    l.add('body', (-4.65, 9.4, -2.62), (4.65, 10.4, 2.62), M.decal(M.rubber((30, 24, 20), seed=709), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.6), (190, 180, 140))))
    pair(l, 'right_leg', (-2.6, -0.3, -2.6), (2.6, 2.4, 2.6), coat)

    b = s['boots']
    pair(b, 'right_leg', (-2.45, 9.4, -2.45), (2.45, 12.3, 2.45), shoe)
    pair(b, 'right_leg', (-2.45, 10.4, -3.0), (2.45, 12.3, -2.45), shoe)
    pair(b, 'right_leg', (-2.5, 11.7, -3.1), (2.5, 12.4, 2.5), M.rubber((24, 20, 18), seed=710))
    return s


def technician():
    s = slots()
    hat = M.decal(M.painted((232, 190, 36), under=M.solid((80, 70, 40)), chip=0.05, seed=801, var=0.05), lambda f, c: M.shade_where(c, f.edge == 0, 0.86))
    shirt = M.fabric((52, 70, 104), seed=802, wrinkle=0.1)
    vest = M.fabric((236, 118, 30), seed=803, weave=0.1, wrinkle=0.05)
    reflect = lambda base, bands: M.decal(base, lambda f, c: [c := M.paint_where(c, (f.pos[..., 1] >= a) & (f.pos[..., 1] < b), (214, 216, 210)) for a, b in bands][-1])
    pants = M.fabric((46, 58, 82), seed=804, wrinkle=0.1)
    pad = M.rubber((34, 34, 36), seed=805)
    leather = M.fabric((122, 84, 48), seed=806, weave=0.06)
    boot = M.decal(M.fabric((132, 96, 58), seed=807, weave=0.08), lambda f, c: M.shade_where(c, (f.name == 'north') & (f.pos[..., 1] > 22.0), 0.7))
    h = s['helmet']
    h.add('head', (-4.7, -9.4, -4.7), (4.7, -6.2, 4.7), hat)
    h.add('head', (-4.1, -10.1, -4.1), (4.1, -9.4, 4.1), hat)
    h.add('head', (-0.6, -10.5, -4.3), (0.6, -10.1, 4.3), hat)
    h.add('head', (-5.0, -6.6, -6.2), (5.0, -6.0, 4.9), hat)
    h.add('head', (-4.75, -7.0, -4.75), (4.75, -6.5, 4.75), M.rubber((40, 40, 40), seed=808))
    sym(h, 'head', (4.5, -5.4, -1.2), (5.4, -2.6, 1.2), M.rubber((30, 30, 32), seed=809))
    h.add('head', (4.9, -3.0, -3.6), (5.2, -2.6, -1.2), M.rubber((30, 30, 32), seed=810))

    c = s['chestplate']
    c.add('body', (-4.42, -0.42, -2.42), (4.42, 11.2, 2.42), shirt)
    c.add('body', (-4.7, 0.0, -2.7), (4.7, 10.0, 2.7), reflect(M.decal(vest, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.25), (150, 150, 150))), [(5.4, 6.2), (8.0, 8.8)]))
    sym(c, 'body', (1.2, -0.7, -2.9), (3.0, 0.2, 2.9), vest)
    c.add('body', (1.4, 1.0, -3.0), (3.2, 3.8, -2.7), M.decal(M.solid((214, 216, 210), 0.04), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (f.pos[..., 1] > 2.8), (50, 60, 90))))
    c.add('body', (-3.2, 1.2, -3.1), (-2.4, 4.6, -2.7), M.rubber((26, 26, 28), seed=811))
    pair(c, 'right_arm', (-3.42, -2.42, -2.42), (1.42, 8.0, 2.42), shirt)
    pair(c, 'right_arm', (-3.6, 7.6, -2.6), (1.6, 10.5, 2.6), M.decal(M.fabric((178, 150, 96), seed=812), lambda f, c2: M.shade_where(c2, f.side & (f.pos[..., 1] < 8.4), 0.8)))

    l = s['leggings']
    pair(l, 'right_leg', (-2.32, -0.3, -2.32), (2.32, 9.6, 2.32), pants)
    pair(l, 'right_leg', (-2.55, 4.6, -2.7), (2.55, 7.2, -2.32), pad)
    l.add('body', (-4.5, 8.6, -2.5), (4.5, 12.3, 2.5), pants)
    l.add('body', (-4.75, 9.2, -2.75), (4.75, 10.8, 2.75), leather)
    l.add('body', (-4.9, 10.0, -2.0), (-3.0, 13.6, 1.2), M.decal(leather, lambda f, c2: M.shade_where(c2, f.j == 0, 0.6)))
    l.add('body', (3.0, 10.0, -2.2), (4.9, 12.8, 0.2), leather)
    l.add('body', (3.6, 7.6, -1.6), (4.2, 10.0, -0.8), M.steel((120, 122, 126), seed=813))
    l.add('body', (-4.3, 8.0, -1.0), (-3.6, 10.2, 0.0), M.solid((200, 40, 30), 0.05))

    b = s['boots']
    pair(b, 'right_leg', (-2.6, 6.8, -2.6), (2.6, 12.35, 2.6), boot)
    pair(b, 'right_leg', (-2.6, 9.6, -3.3), (2.6, 11.5, -2.6), boot)
    pair(b, 'right_leg', (-2.7, 11.5, -3.4), (2.7, 12.45, 2.7), M.rubber((36, 30, 24), seed=814))
    return s


def teacher():
    s = slots()
    knit = M.decal(M.fabric((128, 52, 48), seed=901, weave=0.12, wrinkle=0.08), lambda f, c: M.shade_where(c, f.side & (f.i % 2 == 0), 0.9))
    shirt = M.fabric((226, 222, 210), seed=902, wrinkle=0.08)
    khaki = M.fabric((168, 146, 106), seed=903, wrinkle=0.1)
    patch = M.fabric((96, 70, 46), seed=904, weave=0.05)
    frame = M.rubber((70, 44, 30), seed=905)
    loafer = M.decal(M.rubber((80, 46, 30), seed=906), lambda f, c: M.shade_where(c, (f.name == 'north') & (f.j < 2), 1.4))
    h = s['helmet']
    glasses(h, frame, (190, 200, 196))
    h.add('head', (-4.55, -8.55, -4.55), (4.55, -6.8, 4.55), M.fabric((76, 72, 70), seed=907, weave=0.04))

    c = s['chestplate']
    c.add('body', (-4.42, -0.42, -2.42), (4.42, 11.2, 2.42), M.decal(shirt, lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.55) & (f.pos[..., 1] > 0.4) & (f.pos[..., 1] < 7.0), (40, 52, 96))))
    sym(c, 'body', (0.9, 0.2, -2.72), (4.68, 11.6, 2.68), knit)
    c.add('body', (-0.9, 3.2, 2.42), (0.9, 11.6, 2.68), knit)
    c.add('body', (-0.9, 6.6, -2.72), (0.9, 11.6, -2.42), knit)
    for y in (7.2, 9.0, 10.8):
        c.add('body', (-0.25, y, -2.85), (0.25, y + 0.5, -2.72), M.solid((60, 40, 30), 0.03))
    pair(c, 'right_arm', (-3.6, -2.6, -2.6), (1.6, 9.6, 2.6), knit)
    pair(c, 'right_arm', (-3.75, 4.0, -1.2), (-3.6, 6.4, 1.2), patch)
    pair(c, 'right_arm', (-3.45, 9.6, -2.45), (1.45, 10.4, 2.45), shirt)

    l = s['leggings']
    pair(l, 'right_leg', (-2.32, -0.3, -2.32), (2.32, 9.6, 2.32), M.decal(khaki, lambda f, c2: M.shade_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.2), 0.82)))
    l.add('body', (-4.5, 8.6, -2.5), (4.5, 12.3, 2.5), khaki)
    l.add('body', (-4.65, 9.6, -2.62), (4.65, 10.4, 2.62), M.decal(M.rubber((60, 38, 26), seed=908), lambda f, c2: M.paint_where(c2, (f.name == 'north') & (np.abs(f.pos[..., 0]) < 0.6), (196, 170, 90))))

    b = s['boots']
    pair(b, 'right_leg', (-2.45, 9.6, -2.45), (2.45, 12.3, 2.45), loafer)
    pair(b, 'right_leg', (-2.45, 10.6, -3.0), (2.45, 12.3, -2.45), loafer)
    pair(b, 'right_leg', (-2.5, 11.8, -3.1), (2.5, 12.4, 2.5), M.rubber((30, 22, 18), seed=909))
    return s


SETS = {
    'hazmat': ('HazmatArmor', hazmat),
    'desert': ('DesertArmor', lambda: military('desert')),
    'forest': ('ForestArmor', lambda: military('forest')),
    'night': ('NightArmor', lambda: military('night')),
    'police': ('PoliceArmor', police),
    'firefighter': ('FirefighterArmor', firefighter),
    'scientist': ('ScientistArmor', scientist),
    'technician': ('TechnicianArmor', technician),
    'teacher': ('TeacherArmor', teacher),
}


def icons(name, slots, height):
    import armorbuild as A
    A.POSE.update({
        'right_arm': ((-7.0, 2, 0), (0, 0, 22)), 'left_arm': ((7.0, 2, 0), (0, 0, -22)),
        'right_leg': ((-2.9, 12, 0), (0, 0, 4)), 'left_leg': ((2.9, 12, 0), (0, 0, -4)),
    })
    for slot_name, slot in slots.items():
        if slot_name == 'boots':
            A.POSE.update({'right_leg': ((-3.4, 12, 0), (0, 0, 0)), 'left_leg': ((3.4, 12, 0), (0, 0, 0))})
        for c in slot.cubes:
            A.build_faces(slot, c)
        A.paint(slot.cubes, np.zeros((height * A.HD, 128 * A.HD, 4)))
        A.icon(name, slot_name, slot)
    A.POSE.clear()


def main(names):
    for name in names or SETS:
        cls, fn = SETS[name]
        slots = fn()
        h = build_set(name, cls, slots)
        icons(name, slots, h)
        print(name, 'height', h)


if __name__ == '__main__':
    main(sys.argv[1:])
