import numpy as np

import mats as M
from core import Box, fbm3, rand2

C = M.C


def uvn(f):
    return f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)


def glow(b):
    b.glow = True
    return b


def dented(color, seed, chip=0.14, rust=0.18):
    return M.rust_over(M.painted(color, chip=chip, seed=seed), rust, seed=seed + 1)


def slits(base, axis_rows=1, period=1.2, faces=('north',), lo=0.0, hi=99.0, k=0.45):
    def fn(f, c):
        if f.name not in faces:
            return c
        y = f.pos[..., axis_rows]
        mask = (np.floor(y / period) % 2 == 0) & (y > lo) & (y < hi)
        return M.shade_where(c, mask, k)
    return M.decal(base, fn)


def locker():
    body = dented((74, 104, 112), 2001, chip=0.12, rust=0.2)

    def door_fn(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.shade_where(c, np.abs(x - 8) < 0.35, 0.45)
        vent = ((y > 25) & (y < 29) | (y > 3) & (y < 6)) & (np.floor(y * 1.4) % 2 == 0) & (np.abs(x - 4.5) < 2.3 + (x > 8) * 0) | \
               ((y > 25) & (y < 29) | (y > 3) & (y < 6)) & (np.floor(y * 1.4) % 2 == 0) & (np.abs(x - 11.5) < 2.3)
        c = M.shade_where(c, vent, 0.35)
        plate = (y > 22.5) & (y < 23.8) & ((np.abs(x - 4.5) < 1.2) | (np.abs(x - 11.5) < 1.2))
        c = M.paint_where(c, plate, (206, 204, 190))
        return c
    door = M.decal(body, door_fn)
    b = [Box((1, 0, 4), (15, 31, 16), door)]
    b.append(Box((1, 31, 3.5), (15, 32, 16), body))
    for x in (6.4, 9.6):
        b.append(Box((x - 0.4, 14, 3.4), (x + 0.4, 17, 4), M.steel((170, 172, 176), seed=2002)))
    b.append(Box((1, 0, 3.6), (15, 0.8, 4), M.solid((40, 42, 44), 0.05, seed=2003)))
    return b


def server_rack():
    case = M.solid((30, 31, 33), 0.06, seed=2011)

    def units(f, c):
        if f.name != 'north':
            return c
        y = f.pos[..., 1]
        row = np.floor(y / 2.2)
        c = M.shade_where(c, (y % 2.2) < 0.35, 0.55)
        dots = (np.floor(f.pos[..., 0] * 2) % 3 == 0) & ((y % 2.2) > 0.9) & ((y % 2.2) < 1.4) & (rand2(np.floor(f.pos[..., 0] * 2).astype(int), row.astype(int), 2012) > 0.45)
        col = np.where((rand2(np.floor(f.pos[..., 0] * 2).astype(int), row.astype(int), 2013) > 0.7)[..., None], C((230, 160, 40)), C((70, 230, 90)))
        c[..., :3] = np.where(dots[..., None], col, c[..., :3])
        return c
    b = [Box((1, 0, 1), (15, 32, 15), case)]
    front = glow(Box((2, 1.5, 0.9), (14, 30.5, 1), M.decal(M.solid((22, 23, 25), 0.05, seed=2014), units), skip=('south', 'east', 'west', 'up', 'down')))
    b.append(front)
    b.append(Box((1, 1, 0.4), (2, 31, 1), M.steel((80, 82, 86), seed=2015, dark=True)))
    b.append(Box((14, 1, 0.4), (15, 31, 1), M.steel((80, 82, 86), seed=2015, dark=True)))
    for y in (8, 20):
        b.append(Box((2.5, y, 0.1), (13.5, y + 1.6, 0.9), M.solid((48, 50, 54), 0.05, seed=2016)))
    return b


def tank_liquid(seed, creature=True):
    def m(f):
        p = f.pos
        n = fbm3(p, 1.2, seed)
        c = C((70, 200, 110)) * (0.75 + 0.4 * n)[..., None]
        if creature and f.side:
            u, v = uvn(f)
            x = (u - 0.5) * 2
            y = 1 - v
            body = (np.abs(x) < 0.32 - 0.1 * np.abs(y - 0.55)) & (y > 0.22) & (y < 0.75)
            head = ((x / 0.22) ** 2 + ((y - 0.82) / 0.1) ** 2) < 1
            arms = (np.abs(np.abs(x) - 0.42 + (y - 0.6) * 0.3) < 0.07) & (y > 0.35) & (y < 0.72)
            legs = (np.abs(np.abs(x) - 0.16) < 0.08) & (y > 0.04) & (y < 0.3)
            sil = body | head | arms | legs
            c = np.where(sil[..., None], c * 0.28, c)
        bubbles = (rand2(np.floor(p[..., 0] * 2 + p[..., 2] * 2).astype(int), np.floor(p[..., 1] * 1.5).astype(int), seed + 1) > 0.95)
        c = np.where(bubbles[..., None], C((200, 255, 210)), c)
        return c
    return m


def glass_panel(seed, broken=False):
    def m(f):
        H, W = f.pos.shape[:2]
        u, v = uvn(f)
        c = np.ones((H, W, 3)) * C((190, 224, 230))
        edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
        a = (rand2(f.i, f.j, seed) > 0.86) | (np.abs(u - v - 0.15) < 0.02)
        if broken:
            depth = 0.1 + 0.25 * fbm3(f.pos, 1.0, seed + 1) ** 2
            a = (v > 1 - depth * 2.4) & (rand2(f.i // 2, f.j // 2, seed + 2) > 0.2)
            c = np.where(a[..., None], C((170, 206, 214)), c)
        return np.concatenate([c, np.where(a, 255.0, 0.0)[..., None]], axis=-1)
    return m


def specimen_tank(broken=False):
    steel = M.steel((120, 124, 130), seed=2021)
    dark = M.steel((60, 62, 66), seed=2022, dark=True)
    b = [Box((1.5, 0, 1.5), (14.5, 4, 14.5), steel), Box((2.5, 4, 2.5), (13.5, 5, 13.5), dark)]
    b.append(Box((1.5, 27, 1.5), (14.5, 31, 14.5), steel))
    b.append(Box((5, 31, 5), (11, 32, 11), dark))
    for x, z in ((2.5, 2.5), (12.5, 2.5), (2.5, 12.5), (12.5, 12.5)):
        b.append(Box((x, 5, z), (x + 1, 27, z + 1), dark))
    if broken:
        b.append(Box((3.5, 5, 3.5), (12.5, 5.3, 12.5), M.decal(M.solid((60, 150, 80), 0.1, seed=2023), lambda f, c: M.shade_where(c, fbm3(f.pos, 1.0, 2024) > 0.6, 0.6))))
        for side in ('north', 'south', 'east', 'west'):
            lo, hi = {'north': ((3.5, 5, 3), (12.5, 27, 3.5)), 'south': ((3.5, 5, 12.5), (12.5, 27, 13)),
                      'east': ((12.5, 5, 3.5), (13, 27, 12.5)), 'west': ((3, 5, 3.5), (3.5, 27, 12.5))}[side]
            b.append(Box(lo, hi, glass_panel(2025 + len(b), broken=side != 'south')))
        b.append(Box((5, 5, 6), (9, 5.6, 10), M.blood_over(M.solid((80, 110, 70), 0.2, seed=2026), 0.5, seed=2027)))
        b.append(Box((-3, 0, -2), (3, 0.3, 4), M.decal(M.solid((60, 150, 80), 0.12, seed=2028), lambda f, c: M.shade_where(c, fbm3(f.pos, 0.8, 2029) > 0.55, 0.7))))
    else:
        b.append(glow(Box((4, 5, 4), (12, 26, 12), tank_liquid(2030))))
        for side in ('north', 'south', 'east', 'west'):
            lo, hi = {'north': ((3.5, 5, 3), (12.5, 27, 3.5)), 'south': ((3.5, 5, 12.5), (12.5, 27, 13)),
                      'east': ((12.5, 5, 3.5), (13, 27, 12.5)), 'west': ((3, 5, 3.5), (3.5, 27, 12.5))}[side]
            b.append(Box(lo, hi, glass_panel(2031 + len(b))))
    b.append(Box((13, 22, 7), (16, 23, 9), dark))
    b.append(Box((14.5, 23, 7), (15.5, 32, 9), dark))
    return b


def radio_rack():
    case = M.painted((112, 118, 112), chip=0.12, seed=2041)

    def panel(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        for yc in (6, 13, 20.5, 27):
            c = M.shade_where(c, np.abs(y - yc + 3.2) < 0.25, 0.55)
        knob = ((np.hypot((x % 3.2) - 1.6, y - 4.5) < 0.6) | (np.hypot((x % 2.6) - 1.3, y - 18) < 0.5))
        c = M.paint_where(c, knob, (34, 34, 36))
        meter = (np.abs(x - 5) < 2.4) & (np.abs(y - 10.5) < 1.6) | (np.abs(x - 11) < 2.4) & (np.abs(y - 10.5) < 1.6)
        c = M.paint_where(c, meter, (226, 214, 170))
        needle = meter & (np.abs((x % 6) - 5 + (y - 10) * 0.6) < 0.25)
        c = M.paint_where(c, needle, (30, 30, 30))
        screen = (np.abs(x - 8) < 5) & (np.abs(y - 24.5) < 1.6)
        c = M.paint_where(c, screen, (60, 180, 90))
        c = M.paint_where(c, screen & (np.floor(x * 2) % 3 == 0) & (np.abs(y - 24.5) < 0.6), (180, 255, 190))
        return c
    b = [Box((1, 0, 3), (15, 31, 15), M.decal(case, panel))]
    b.append(glow(Box((3, 22.9, 2.9), (13, 26.1, 3), M.decal(M.solid((60, 180, 90), 0.05, seed=2042), lambda f, c: M.paint_where(c, (np.floor(f.pos[..., 0] * 2) % 3 == 0) & (np.abs(f.pos[..., 1] - 24.5) < 0.6), (190, 255, 200))), skip=('south', 'east', 'west', 'up', 'down'))))
    b.append(Box((1, 31, 3), (15, 32, 15), M.solid((50, 52, 50), 0.05, seed=2043)))
    for x in (4, 12):
        b.append(Box((x, 32 - 0.01, 9), (x + 0.6, 32, 9.6), M.solid((20, 20, 20), 0.05)))
    b.append(Box((14, 2, 15), (15, 30, 16), M.rubber((26, 26, 28), seed=2044)))
    return b


def rifle(x, y0, z0, seed, lean=0.0):
    metal = M.steel((48, 50, 52), seed=seed, dark=True)
    stock = M.solid((60, 54, 44), 0.08, seed=seed + 1)
    rot = ('x', lean, (x, y0, z0)) if lean else None
    return [Box((x - 0.5, y0, z0 - 1.5), (x + 0.5, y0 + 6, z0 + 0.5), stock, rot=rot),
            Box((x - 0.45, y0 + 6, z0 - 1.0), (x + 0.45, y0 + 13, z0 + 0.4), metal, rot=rot),
            Box((x - 0.4, y0 + 8.5, z0 - 2.6), (x + 0.4, y0 + 10.5, z0 - 1.0), metal, rot=rot),
            Box((x - 0.25, y0 + 13, z0 - 0.6), (x + 0.25, y0 + 19, z0 - 0.1), metal, rot=rot)]


def weapon_rack():
    wood = M.wood((112, 86, 58), (84, 62, 40), axis=0, seed=2051)
    frame = M.painted((70, 78, 58), chip=0.15, seed=2052)
    b = [Box((0.5, 2, 14.5), (15.5, 28, 16), frame)]
    for y in (6, 20):
        b.append(Box((0.5, y, 12), (15.5, y + 1.2, 14.5), wood))
    b.append(Box((0.5, 0, 11), (15.5, 2, 15), wood))
    for i, x in enumerate((3, 6.5, 10, 13.5)):
        if i == 2:
            continue
        b += rifle(x, 2, 13, 2053 + i * 3)
    return b


def waste_drum():
    b = drum((232, 196, 40), 2611, 'trefoil')
    goo = glow(Box((8, 0, 9), (15, 0.25, 15.5), M.decal(M.solid((120, 240, 60), 0.12, seed=2612), lambda f, c: np.concatenate([c[..., :3], np.where(fbm3(f.pos, 1.1, 2613) > 0.4, 255.0, 0.0)[..., None]], axis=-1))))
    b.append(goo)
    b.append(glow(Box((10.5, 3, 13.3), (12.5, 10, 13.6), M.solid((120, 240, 60), 0.15, seed=2614))))
    return b


def control_panel():
    body = M.painted((96, 104, 98), chip=0.08, seed=2621)
    dark = M.painted((44, 48, 46), chip=0.06, seed=2622)

    def face(f, c):
        if f.name != 'up':
            return c
        u, v = uvn(f)
        c = M.paint_where(c, (np.floor(u * 8) % 2 == 0) & (np.abs(v - 0.3) < 0.06), (220, 60, 40))
        c = M.paint_where(c, (np.floor(u * 8) % 2 == 1) & (np.abs(v - 0.3) < 0.06), (240, 200, 60))
        c = M.paint_where(c, (np.floor(u * 6) % 2 == 0) & (np.abs(v - 0.55) < 0.05), (80, 200, 90))
        return M.paint_where(c, (np.abs(v - 0.8) < 0.08) & (np.abs(u - 0.5) < 0.38), (30, 34, 32))
    b = [Box((0, 0, 4), (16, 9, 16), body)]
    b.append(Box((0, 9, 4), (16, 11, 16), M.decal(dark, face), rot=('x', -22.5, (8, 9, 16))))
    b.append(Box((0, 9, 13), (16, 22, 16), body))

    def screen(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        wave = np.abs(v - (0.5 + 0.25 * np.sin(u * 12.0))) < 0.06
        grid = (np.floor(u * 10) % 2 == 0) & (np.floor(v * 6) % 2 == 0)
        c = M.paint_where(c, grid, (24, 60, 34))
        return M.paint_where(c, wave, (120, 250, 130))
    b.append(glow(Box((1.5, 12.5, 12.7), (8, 20, 13), M.decal(M.solid((18, 34, 22), 0.05, seed=2623), screen))))
    for i, col in enumerate(((230, 60, 40), (240, 200, 60), (80, 200, 90), (230, 60, 40))):
        b.append(glow(Box((9.5 + i * 1.6, 17.5, 12.6), (10.7 + i * 1.6, 18.7, 13), M.solid(col, 0.04, seed=2624 + i))))
    for i in range(3):
        b.append(Box((9.6 + i * 2.1, 13.2, 12.5), (11.2 + i * 2.1, 14.8, 13), M.steel((180, 182, 184), seed=2630 + i)))
    return b


def fuel_rod_rack():
    frame = M.steel((110, 114, 118), seed=2641)
    b = [Box((1, 0, 1), (15, 1.5, 15), frame), Box((1, 14.5, 1), (15, 16, 15), frame)]
    for x, z in ((1, 1), (14, 1), (1, 14), (14, 14)):
        b.append(Box((x, 1.5, z), (x + 1, 14.5, z + 1), frame))
    rod = M.solid((120, 240, 70), 0.12, seed=2642)
    clad = M.steel((150, 156, 160), seed=2643)
    for x in (3.5, 7.0, 10.5):
        for z in (3.5, 7.0, 10.5):
            b.append(Box((x, 1.5, z), (x + 2, 14.5, z + 2), clad))
            b.append(glow(Box((x + 0.5, 3, z - 0.02), (x + 1.5, 13, z + 2.02), rod)))
    return b


MISSILE_CELLS = [(0, 0, 0)] + [(dx, dy, dz) for dy in range(15) for dz in (-1, 0, 1) for dx in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]


def missile():
    white = M.painted((226, 226, 220), chip=0.05, seed=2701)
    black = M.painted((40, 42, 44), chip=0.06, seed=2702)
    olive = M.painted((86, 96, 62), chip=0.1, seed=2703)
    red = M.painted((178, 40, 34), chip=0.08, seed=2704)
    steel = M.steel((120, 122, 126), seed=2705, dark=True)

    def roll(f, c):
        if not f.side:
            return c
        y = f.pos[..., 1]
        band = (np.floor(y / 16) % 4 == 1) & (np.floor((f.pos[..., 0] + f.pos[..., 2]) / 6) % 2 == 0)
        return M.paint_where(c, band, (40, 42, 44))
    body = M.decal(white, roll)
    b = []

    def octa(y0, y1, r, mat):
        lo, hi = 24 - r, 24 + r
        b.append(Box((lo, y0, lo), (hi, y1, hi), mat))
        b.append(Box((lo, y0, lo), (hi, y1, hi), mat, rot=('y', 45, (24, 0, 24))))
    for y0 in range(8, 176, 16):
        octa(y0, y0 + 16, 10, body)
    octa(176, 192, 9, olive)
    octa(192, 204, 8, olive)
    octa(204, 214, 6.5, red)
    octa(214, 222, 4.5, red)
    octa(222, 228, 2.5, red)
    octa(0, 8, 8, steel)
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        if dx:
            lo, hi = ((34, 10, 23), (47, 40, 25)) if dx > 0 else ((1, 10, 23), (14, 40, 25))
        else:
            lo, hi = ((23, 10, 34), (25, 40, 47)) if dz > 0 else ((23, 10, 1), (25, 40, 14))
        b.append(Box(lo, hi, black))
    b.append(Box((16, 150, 13.4), (32, 162, 14), M.decal(M.solid((226, 226, 220), 0.03), lambda f, c: M.paint_where(c, (f.name == 'north') & (np.abs(f.pos[..., 1] - 156) < 2.5) & (np.floor(f.pos[..., 0] / 2.4) % 2 == 0), (40, 42, 44)))))
    return b


SIMPLE_EXTRA = ['waste_drum', 'control_panel', 'fuel_rod_rack', 'toilet', 'kitchen_counter', 'kitchen_sink', 'stove']


def goggles(down):
    strap = M.fabric((34, 36, 34), seed=2801, weave=0.1)
    body = M.painted((46, 52, 44), chip=0.06, seed=2802)
    metal = M.steel((70, 74, 72), seed=2803, dark=True)
    lens = M.decal(M.glass((40, 90, 60)), lambda f, c: M.paint_where(c, (f.name == 'north') & (f.edge == 0), (24, 26, 24)))
    b = [Box((3.6, 10, 3.6), (12.4, 11, 4.0), strap), Box((3.6, 10, 12.0), (12.4, 11, 12.4), strap),
         Box((3.6, 10, 4.0), (4.0, 11, 12.0), strap), Box((12.0, 10, 4.0), (12.4, 11, 12.0), strap),
         Box((7.4, 12, 3.6), (8.6, 12.4, 12.4), strap), Box((6.4, 9.4, 3.2), (9.6, 11.6, 3.6), metal)]
    if down:
        b.append(Box((7.2, 8.8, 2.3), (8.8, 10.6, 3.2), metal))
        b.append(Box((5.8, 8.0, 2.0), (10.2, 9.4, 3.2), body))
        for x0 in (4.4, 8.8):
            b.append(Box((x0, 6.4, 0.9), (x0 + 2.8, 9.2, 3.2), body))
            b.append(Box((x0 + 0.3, 6.7, 0.5), (x0 + 2.5, 8.9, 0.9), lens))
    else:
        b.append(Box((7.2, 11.0, 2.4), (8.8, 12.6, 3.4), metal))
        b.append(Box((5.8, 12.2, 2.0), (10.2, 13.6, 3.4), body))
        for x0 in (4.4, 8.8):
            b.append(Box((x0, 12.2, 1.0), (x0 + 2.8, 15.0, 3.4), body))
            b.append(Box((x0 + 0.3, 12.5, 0.6), (x0 + 2.5, 14.7, 1.0), lens))
    return b


def geiger_worn():
    case = M.painted((222, 180, 40), chip=0.08, seed=2811)

    def face(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        c = M.paint_where(c, (np.abs(u - 0.5) < 0.32) & (v > 0.15) & (v < 0.5), (40, 44, 40))
        return M.paint_where(c, (np.abs(u - 0.5) < 0.22) & (v > 0.22) & (v < 0.42), (110, 210, 100))
    b = [Box((6.6, 6.2, 7.4), (9.4, 9.8, 8.6), M.decal(case, face))]
    b.append(Box((7.2, 9.8, 7.6), (8.8, 10.4, 8.4), M.steel((60, 62, 64), seed=2812, dark=True)))
    b.append(Box((6.8, 6.6, 8.6), (9.2, 9.4, 8.9), M.steel((70, 72, 74), seed=2813, dark=True)))
    return b



def sofa_fabric(seed):
    base = M.fabric((104, 112, 92), seed=seed, weave=0.03, wrinkle=0.22)

    def stains(f, c):
        n = fbm3(f.pos, 0.8, seed + 7)
        c = M.shade_where(c, n > 0.68, 0.7)
        return M.paint_where(c, fbm3(f.pos, 1.6, seed + 9) > 0.82, (88, 70, 46), 0.6)
    return M.decal(base, stains)


def sofa():
    fabric = sofa_fabric(3101)
    cushion = sofa_fabric(3102)
    foot = M.wood((70, 46, 30), (50, 32, 20), axis=1, seed=3103)
    b = [Box((0, 2, 1), (16, 7, 15), fabric)]
    b.append(Box((0.2, 7, 1.4), (15.8, 9.5, 12.5), cushion))
    b.append(Box((0, 7, 12.5), (16, 20, 15.5), fabric))
    b.append(Box((0.2, 9.5, 10.8), (15.8, 18, 12.5), cushion))
    for x in (1, 13.5):
        for z in (1.5, 13):
            b.append(Box((x, 0, z), (x + 1.5, 2, z + 1.5), foot))
    return b


def sofa_arm(side):
    fabric = sofa_fabric(3104)
    x0, x1 = (-0.05, 2.6) if side == 'left' else (13.4, 16.05)
    return [Box((x0, 1.95, 0.95), (x1, 13, 15.55), fabric), Box((x0 - 0.05, 12.6, 0.8), (x1 + 0.05, 13.8, 15.6), fabric)]


def fridge():
    body = M.rust_over(M.painted((226, 222, 206), chip=0.1, seed=3111), 0.16, seed=3112)

    def door(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.shade_where(c, np.abs(y - 21) < 0.3, 0.5)
        c = M.paint_where(c, (x > 2.5) & (x < 6) & (y > 15) & (y < 18.5), (190, 196, 210))
        c = M.paint_where(c, (x > 3) & (x < 5.5) & (y > 15.6) & (y < 18), (220, 120, 60))
        return M.paint_where(c, fbm3(f.pos, 1.4, 3113) > 0.8, (120, 40, 30), 0.5)
    b = [Box((1, 0.8, 2), (15, 31.5, 15.5), M.decal(body, door))]
    handle = M.steel((180, 182, 186), seed=3114)
    b.append(Box((12.6, 22.5, 1.2), (13.6, 29, 2), handle))
    b.append(Box((12.6, 10, 1.2), (13.6, 19.5, 2), handle))
    b.append(Box((1.5, 0, 2.5), (14.5, 0.8, 15), M.solid((40, 40, 42), 0.05, seed=3115)))
    return b


def wardrobe():
    wood = M.wood((132, 90, 56), (96, 62, 36), axis=1, seed=3121)

    def doors(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.shade_where(c, np.abs(x - 8) < 0.25, 0.45)
        panel = ((np.abs(x - 4.6) < 2.6) | (np.abs(x - 11.4) < 2.6)) & (y > 3) & (y < 28)
        inner = ((np.abs(x - 4.6) < 2.2) | (np.abs(x - 11.4) < 2.2)) & (y > 3.4) & (y < 27.6)
        return M.shade_where(c, panel & ~inner, 0.7)
    b = [Box((0.5, 1, 2), (15.5, 31, 16), M.decal(wood, doors))]
    b.append(Box((0, 31, 1.5), (16, 32, 16), wood))
    b.append(Box((0.2, 0, 2.2), (15.8, 1, 15.8), wood))
    brass = M.solid((176, 140, 64), 0.08, seed=3122)
    for x in (6.6, 9.4):
        b.append(Box((x - 0.4, 15, 1.4), (x + 0.4, 17, 2), brass))
    return b


def ceramic(seed):
    return M.decal(M.solid((232, 230, 222), 0.04, seed=seed), lambda f, c: M.paint_where(c, fbm3(f.pos, 1.2, seed + 1) > 0.74, (168, 150, 108), 0.5))


def toilet():
    white = ceramic(3131)
    dark = M.solid((58, 60, 52), 0.08, seed=3133)
    b = [Box((5, 0, 5), (11, 6, 12), white)]
    b.append(Box((3.5, 6, 2.5), (12.5, 9.8, 12.5), white))
    b.append(Box((4.6, 9.6, 3.6), (11.4, 9.9, 11.4), dark))
    b.append(Box((3.3, 9.8, 2.3), (12.7, 10.4, 4), white))
    b.append(Box((3.3, 9.8, 4), (4.6, 10.4, 12.5), white))
    b.append(Box((11.4, 9.8, 4), (12.7, 10.4, 12.5), white))
    b.append(Box((3, 6, 12.5), (13, 17.5, 15.8), white))
    b.append(Box((2.8, 17.5, 12.2), (13.2, 18.5, 16), white))
    b.append(Box((10.5, 15, 12.2), (11.5, 15.6, 12.5), M.steel((180, 182, 186), seed=3134)))
    return b


def bathtub():
    white = ceramic(3141)
    water = M.solid((92, 84, 58), 0.1, seed=3142)
    foot = M.steel((150, 140, 110), seed=3143)
    tap = M.steel((180, 182, 186), seed=3144)
    b = [Box((17, 2, 1), (31, 4, 31), white)]
    for lo, hi in (((17, 4, 1), (31, 11, 2.5)), ((17, 4, 29.5), (31, 11, 31)), ((17, 4, 2.5), (18.5, 11, 29.5)), ((29.5, 4, 2.5), (31, 11, 29.5))):
        b.append(Box(lo, hi, white))
    b.append(Box((18.5, 4, 2.5), (29.5, 6.5, 29.5), water, skip=('north', 'south', 'east', 'west', 'down')))
    for x in (17.5, 29):
        for z in (1.5, 29):
            b.append(Box((x, 0, z), (x + 1.5, 2, z + 1.5), foot))
    b.append(Box((23, 11, 29.6), (25, 14, 30.8), tap))
    b.append(Box((23.4, 13, 27.5), (24.6, 14, 29.6), tap))
    return b


def cabinet_wood():
    wood = M.painted((206, 196, 170), chip=0.16, seed=3151)

    def front(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.shade_where(c, (np.abs(x - 8) < 0.25) | (np.abs(y - 10.5) < 0.25), 0.55)
        return M.paint_where(c, (np.abs(y - 12) < 0.4) & (np.abs(x - 8) < 2.5), (120, 120, 124))
    return M.decal(wood, front)


def plinth():
    return Box((0.5, 0, 2.5), (15.5, 1, 15.5), M.solid((40, 40, 40), 0.05, seed=3153))


def worktop():
    return M.solid((70, 72, 74), 0.08, seed=3152)


def kitchen_counter():
    return [Box((0, 1, 1.5), (16, 14, 16), cabinet_wood()), plinth(), Box((0, 14, 0.5), (16, 16, 16), worktop())]


def kitchen_sink():
    wood = cabinet_wood()
    top = worktop()
    steel = M.steel((176, 180, 184), seed=3154)
    b = [plinth(), Box((0, 1, 1.5), (16, 9, 16), wood)]
    for lo, hi in (((0, 9, 1.5), (16, 14, 3)), ((0, 9, 13), (16, 14, 16)), ((0, 9, 3), (3, 14, 13)), ((13, 9, 3), (16, 14, 13))):
        b.append(Box(lo, hi, wood))
    for lo, hi in (((0, 14, 0.5), (16, 16, 3)), ((0, 14, 13), (16, 16, 16)), ((0, 14, 3), (3, 16, 13)), ((13, 14, 3), (16, 16, 13))):
        b.append(Box(lo, hi, top))
    b.append(Box((3, 9, 3), (13, 9.4, 13), steel))
    for lo, hi in (((3, 9.4, 3), (13, 15.9, 3.3)), ((3, 9.4, 12.7), (13, 15.9, 13)), ((3, 9.4, 3.3), (3.3, 15.9, 12.7)), ((12.7, 9.4, 3.3), (13, 15.9, 12.7))):
        b.append(Box(lo, hi, steel))
    b.append(Box((7.4, 16, 13.5), (8.6, 20, 14.7), steel))
    b.append(Box((7.4, 18.8, 10.5), (8.6, 20, 13.5), steel))
    return b


def stove():
    body = M.rust_over(M.painted((222, 220, 212), chip=0.14, seed=3161), 0.2, seed=3162)

    def front(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.paint_where(c, (x > 2.5) & (x < 13.5) & (y > 3) & (y < 10.5), (34, 34, 36))
        c = M.paint_where(c, (x > 3.5) & (x < 12.5) & (y > 4) & (y < 9.5), (60, 56, 50))
        return M.paint_where(c, (np.abs(y - 13) < 0.8) & (np.abs((x - 2) % 3.5 - 1.75) < 0.8), (30, 30, 30))
    b = [Box((0.5, 0, 1.5), (15.5, 15, 15.5), M.decal(body, front))]
    grate = M.solid((30, 30, 32), 0.06, seed=3163)
    for x, z in ((4, 4.5), (12, 4.5), (4, 11.5), (12, 11.5)):
        b.append(Box((x - 2.4, 15, z - 2.4), (x + 2.4, 15.6, z + 2.4), grate))
    b.append(Box((0.5, 15, 14.5), (15.5, 19, 15.5), body))
    b.append(Box((3, 11, 0.9), (13, 11.8, 1.5), M.steel((180, 182, 186), seed=3164)))
    return b


HOOP_CELLS = [(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0), (-1, 2, -1), (0, 2, -1), (1, 2, -1), (-1, 3, -1), (0, 3, -1), (1, 3, -1)]


def basketball_hoop():
    pole = M.painted((58, 62, 70), chip=0.18, seed=2061)
    pad = M.painted((40, 54, 92), chip=0.1, seed=2065)

    def board_fn(f, c):
        x, y = f.pos[..., 0], f.pos[..., 1]
        if f.name == 'north':
            border = f.edge < 1.2
            box = (np.abs(x - 24) < 6.5) & (y > 40) & (y < 50.5) & ~((np.abs(x - 24) < 5.6) & (y > 40.9) & (y < 49.6))
            c = M.paint_where(c, border | box, (196, 48, 38))
        elif f.name == 'south':
            c = M.shade_where(c, np.ones(x.shape, bool), 0.72)
        return c
    board = M.decal(M.solid((232, 232, 226), 0.04, seed=2062), board_fn)
    rim_m = M.solid((214, 84, 30), 0.05, seed=2063)
    b = [Box((19, 0, 19), (29, 3, 29), pad)]
    b.append(Box((22.5, 3, 22.5), (25.5, 54, 25.5), pole))
    b.append(Box((22.5, 50, 12), (25.5, 53, 22.5), pole))
    b.append(Box((23, 44, 12), (25, 46, 22.5), pole))
    b.append(Box((0, 32, 10), (48, 64, 12), board))
    for lo, hi in (((19, 38.5, 1), (29, 39.5, 2)), ((19, 38.5, 8.6), (22, 39.5, 9.6)), ((26, 38.5, 8.6), (29, 39.5, 9.6)),
                   ((19, 38.5, 2), (20, 39.5, 8.6)), ((28, 38.5, 2), (29, 39.5, 8.6)), ((23, 37, 9.6), (25, 40, 10))):
        b.append(Box(lo, hi, rim_m))
    net = M.decal(M.solid((226, 226, 220), 0.05, seed=2064), lambda f, c: np.concatenate([c[..., :3], np.where(((f.i + f.j) % 3 == 0) | ((f.i - f.j) % 3 == 0), 255.0, 0.0)[..., None]], axis=-1))
    b.append(Box((20, 33, 2), (28, 38.5, 8.6), net, skip=('up', 'down')))
    return b


def school_desk():
    top = M.wood((196, 160, 112), (170, 132, 86), axis=0, seed=2071)
    frame = M.painted((58, 92, 140), chip=0.18, seed=2072)
    seat = M.wood((188, 150, 104), (160, 124, 80), axis=0, seed=2073)
    tray = M.painted((48, 52, 58), chip=0.1, seed=2074)
    b = [Box((1, 11, 1), (15, 12, 8.5), M.decal(top, lambda f, c: M.paint_where(c, (f.name == 'up') & (np.abs(f.pos[..., 0] - 11) < 1.5) & (np.abs(f.pos[..., 2] - 3) < 1.0) & (fbm3(f.pos, 0.6, 2075) > 0.5), (60, 60, 110))))]
    b.append(Box((2, 8.5, 2), (14, 10.5, 8), tray))
    for x in (2, 13):
        b.append(Box((x, 0, 2), (x + 1, 11, 3), frame))
        b.append(Box((x, 0, 7), (x + 1, 11, 8), frame))
        b.append(Box((x, 0.5, 3), (x + 1, 1.3, 7), frame))
        b.append(Box((x, 0, 10), (x + 1, 7, 11), frame))
        b.append(Box((x, 0, 14), (x + 1, 15, 15), frame))
    b.append(Box((2.5, 7, 9.5), (13.5, 8, 15), seat))
    b.append(Box((2.5, 10, 14.2), (13.5, 14.5, 15.2), seat))
    b.append(Box((3, 12, 3), (7, 12.4, 6.5), M.decal(M.solid((230, 226, 214), 0.04, seed=2076), lambda f, c: M.shade_where(c, (f.name == 'up') & (f.j % 2 == 0), 0.8))))
    return b


def backpack():
    cloth = M.fabric((44, 92, 150), seed=2081, wrinkle=0.15)
    dark = M.fabric((30, 40, 60), seed=2082)
    b = [Box((4.5, 0, 6), (11.5, 8.5, 10.5), cloth)]
    b.append(Box((5, 0.5, 4.8), (11, 5, 6), M.decal(cloth, lambda f, c: M.shade_where(c, f.j == 0, 0.7))))
    b.append(Box((4.5, 8, 6.5), (11.5, 9, 10), dark))
    for x in (5.5, 9.5):
        b.append(Box((x, 2, 10.5), (x + 1, 8.5, 11.2), dark))
    b.append(Box((7.5, 8.8, 7.8), (8.5, 9.8, 8.6), dark))
    return b


def ammo_crate():
    olive = M.painted((86, 92, 58), chip=0.12, seed=2091)

    def stencil(f, c):
        if f.name in ('north', 'south'):
            x, y = f.pos[..., 0], f.pos[..., 1]
            band = (np.abs(y - 5) < 0.9) & (np.abs(x - 8) < 5) & (np.floor(x * 1.5) % 3 != 0)
            c = M.paint_where(c, band, (214, 196, 90))
            c = M.paint_where(c, (np.abs(y - 2.6) < 0.4) & (np.abs(x - 8) < 3) & (np.floor(x * 2) % 2 == 0), (214, 196, 90))
        return c
    body = M.decal(olive, stencil)
    b = [Box((1.5, 0, 3.5), (14.5, 7, 12.5), body), Box((1.2, 7, 3.2), (14.8, 8, 12.8), olive)]
    for x in (0.7, 14.5):
        b.append(Box((x, 4, 6.5), (x + 0.8, 5, 9.5), M.steel((60, 62, 60), seed=2092, dark=True)))
    b.append(Box((7, 7.9, 2.9), (9, 8.6, 4), M.steel((150, 150, 146), seed=2093)))
    return b


def military_cot(part):
    canvas = M.fabric((96, 104, 70), seed=2101 if part == 'head' else 2102, wrinkle=0.12)
    frame = M.steel((70, 74, 70), seed=2103, dark=True)
    b = [Box((2, 5, 0), (14, 6, 16), canvas)]
    for x in (1.5, 13.5):
        b.append(Box((x, 5, 0), (x + 1, 6.2, 16), frame))
    for z in ((2, 3) if part == 'head' else (13, 14)):
        b.append(Box((2, 0, z), (3, 5, z + 1), frame))
        b.append(Box((13, 0, z), (14, 5, z + 1), frame))
    b.append(Box((2, 0.5, (2 if part == 'head' else 13)), (14, 1.3, (3 if part == 'head' else 14)), frame))
    if part == 'head':
        b.append(Box((3, 6, 10), (13, 8, 15), M.fabric((196, 190, 168), seed=2104, wrinkle=0.2)))
    else:
        b.append(Box((2.5, 6, 0), (13.5, 7.2, 12), M.fabric((70, 76, 54), seed=2105, wrinkle=0.3)))
    return b


def radio_station():
    case = M.painted((84, 92, 70), chip=0.14, seed=2111)

    def face(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.paint_where(c, (np.abs(x - 6) < 3.2) & (np.abs(y - 4.2) < 1.3), (40, 60, 40))
        c = M.paint_where(c, (np.abs(x - 6) < 2.8) & (np.abs(y - 4.2) < 0.4) & (np.floor(x * 2) % 2 == 0), (120, 230, 120))
        knobs = (np.hypot(x - 11.5, y - 4.5) < 0.9) | (np.hypot(x - 13.2, y - 2.2) < 0.6) | (np.hypot(x - 10.2, y - 2.2) < 0.6)
        c = M.paint_where(c, knobs, (30, 30, 30))
        return c
    b = [Box((2, 0, 4), (14.5, 7, 12), M.decal(case, face))]
    b.append(Box((2.3, 7, 4.5), (14.2, 7.6, 11.5), M.steel((70, 72, 70), seed=2112, dark=True)))
    b.append(Box((12.6, 7.6, 10), (13.2, 22, 10.6), M.steel((40, 40, 40), seed=2113, dark=True)))
    b.append(Box((0.5, 0, 6), (2, 3, 11), M.rubber((28, 28, 30), seed=2114)))
    b.append(Box((0.7, 3, 7.5), (1.8, 4.2, 9.5), M.rubber((28, 28, 30), seed=2115)))
    b.append(Box((3, 7.6, 2), (7, 8.4, 5), M.decal(M.solid((220, 214, 190), 0.05, seed=2116), lambda f, c: M.shade_where(c, (f.name == 'up') & (f.j % 2 == 0), 0.75))))
    return b


def map_table():
    wood = M.wood((112, 84, 56), (86, 62, 40), axis=0, seed=2121)
    leg = M.painted((70, 76, 58), chip=0.2, seed=2122)

    def paper(f, c):
        if f.name != 'up':
            return c
        x, z = f.pos[..., 0], f.pos[..., 2]
        land = fbm3(f.pos, 2.4, 2123) > 0.5
        c = M.paint_where(c, land, (176, 196, 140))
        c = M.paint_where(c, ~land, (150, 186, 206))
        c = M.shade_where(c, (np.floor(x * 1.0) % 4 == 0) | (np.floor(z) % 4 == 0), 0.85)
        road = np.abs(x - z * 0.6 - 3) < 0.3
        c = M.paint_where(c, road, (150, 60, 50))
        pins = ((np.hypot(x - 5, z - 4) < 0.6) | (np.hypot(x - 11, z - 9) < 0.6) | (np.hypot(x - 8, z - 12) < 0.6))
        c = M.paint_where(c, pins, (210, 30, 30))
        circle = np.abs(np.hypot(x - 11, z - 9) - 2.2) < 0.25
        c = M.paint_where(c, circle, (200, 30, 30))
        return c
    b = [Box((0, 14, 0), (16, 15.5, 16), wood)]
    b.append(Box((1, 15.5, 1), (15, 15.7, 15), M.decal(M.solid((222, 212, 180), 0.05, seed=2124), paper)))
    for x, z in ((1, 1), (13.5, 1), (1, 13.5), (13.5, 13.5)):
        b.append(Box((x, 0, z), (x + 1.5, 14, z + 1.5), leg))
    b.append(Box((12, 15.7, 2), (14, 17.5, 3.5), M.rubber((30, 30, 30), seed=2125)))
    return b


def drum(color, seed, symbol=None):
    paint = dented(color, seed, chip=0.18, rust=0.28)

    def ribs(f, c):
        y = f.pos[..., 1]
        if f.side:
            c = M.shade_where(c, (np.abs(y - 5) < 0.4) | (np.abs(y - 10) < 0.4), 0.68)
            if symbol == 'bio':
                u, v = uvn(f)
                x = (u - 0.5) * 2
                yy = 1 - v
                r = np.hypot(x, (yy - 0.5) * 1.6)
                ang = np.arctan2((yy - 0.5) * 1.6, x)
                lobes = (np.abs(r - 0.32) < 0.1) & (np.cos(3 * ang) > -0.2)
                c = M.paint_where(c, lobes | (r < 0.08), (24, 24, 24))
            if symbol == 'trefoil':
                u, v = uvn(f)
                x = (u - 0.5) * 2
                yy = (1 - v - 0.5) * 1.6
                r = np.hypot(x, yy)
                ang = (np.degrees(np.arctan2(yy, x)) + 90) % 120
                blade = (r > 0.12) & (r < 0.42) & (ang < 60)
                c = M.paint_where(c, blade | (r < 0.08), (24, 24, 24))
            if symbol == 'stripe':
                c = M.paint_where(c, (y > 6) & (y < 9) & (np.floor((f.pos[..., 0] + f.pos[..., 2] + y) / 1.5) % 2 == 0), (24, 24, 24))
        return c
    b = [Box((2.5, 0, 2.5), (13.5, 15, 13.5), M.decal(paint, ribs))]
    b.append(Box((3, 15, 3), (13, 15.4, 13), paint))
    b.append(Box((9, 15.4, 4.5), (11, 16, 6.5), M.steel((90, 90, 90), seed=seed + 5)))
    return b


def oil_drum():
    return drum((44, 74, 120), 2131, 'stripe')


def hazard_barrel():
    b = drum((216, 176, 30), 2141, 'bio')
    goo = glow(Box((1, 0, -1), (8, 0.25, 4), M.decal(M.solid((110, 220, 70), 0.12, seed=2142), lambda f, c: np.concatenate([c[..., :3], np.where(fbm3(f.pos, 1.2, 2143) > 0.42, 255.0, 0.0)[..., None]], axis=-1))))
    b.append(goo)
    b.append(Box((2.4, 3, 2.4), (5, 9, 2.6), M.solid((110, 220, 70), 0.15, seed=2144)))
    return b


def jerry_can():
    olive = dented((80, 88, 56), 2151, chip=0.16, rust=0.2)

    def emboss(f, c):
        if f.name in ('east', 'west'):
            u, v = uvn(f)
            x = np.abs(u - 0.5)
            y = np.abs(v - 0.5)
            c = M.shade_where(c, np.abs(x - y * 0.8) < 0.05, 0.75)
        return c
    b = [Box((5, 0, 3), (11, 11, 13), M.decal(olive, emboss))]
    for x in (5.5, 7.5, 9.5):
        b.append(Box((x, 11, 9), (x + 1, 12.5, 12.5), olive))
    b.append(Box((5.5, 12.5, 9), (10.5, 13.3, 12.5), olive))
    b.append(Box((7, 11, 3.5), (9, 13, 5.5), M.steel((60, 62, 60), seed=2152, dark=True)))
    return b


def czech_hedgehog():
    steel = M.rust_over(M.steel((92, 90, 86), seed=2161, dark=True), 0.45, seed=2162)
    b = [Box((-3, 7, 7), (19, 9, 9), steel, rot=('z', 45, (8, 8, 8)))]
    b.append(Box((-3, 7, 7), (19, 9, 9), steel, rot=('z', -45, (8, 8, 8))))
    b.append(Box((7, 7, -3), (9, 9, 19), steel, rot=('x', 45, (8, 8, 8))))
    return b


def satellite_dish():
    frame = M.painted((206, 206, 200), chip=0.12, seed=2171)
    dish = M.decal(M.painted((222, 222, 216), chip=0.08, seed=2172), lambda f, c: M.shade_where(c, (f.name == 'north') & (fbm3(f.pos, 1.5, 2173) > 0.65), 0.82))
    b = [Box((6, 0, 6), (10, 1, 10), frame), Box((7, 1, 7), (9, 9, 9), frame)]
    origin = (8, 12, 9)
    rot = ('x', -22.5, origin)
    for w, z in ((14, 10), (12, 9), (8, 8)):
        h = w
        b.append(Box((8 - w / 2, 12 - h / 2, z), (8 + w / 2, 12 + h / 2, z + 1), dish, rot=rot))
    b.append(Box((7.5, 11.5, 2), (8.5, 12.5, 8), frame, rot=rot))
    b.append(Box((7, 11, 1.5), (9, 13, 2.5), M.solid((40, 40, 42), 0.05, seed=2174), rot=rot))
    return b


def generator():
    body = dented((206, 168, 40), 2181, chip=0.16, rust=0.22)
    dark = M.steel((50, 52, 54), seed=2182, dark=True)

    def vents(f, c):
        if f.name in ('east', 'west'):
            y = f.pos[..., 1]
            c = M.shade_where(c, (y > 3) & (y < 10) & (np.floor(y * 1.5) % 2 == 0) & (np.abs(f.pos[..., 2] - 8) < 4.5), 0.35)
        if f.name == 'north':
            x, y = f.pos[..., 0], f.pos[..., 1]
            c = M.paint_where(c, (np.abs(x - 8) < 4) & (np.abs(y - 8) < 2.5), (40, 40, 40))
            c = M.paint_where(c, (np.hypot(x - 6, y - 8) < 0.8) | (np.hypot(x - 10, y - 8) < 0.8), (220, 220, 210))
            c = M.paint_where(c, (np.abs(x - 8) < 0.5) & (np.abs(y - 4.5) < 0.8), (200, 40, 30))
        return c
    b = [Box((1, 1, 2), (15, 12, 14), M.decal(body, vents))]
    b.append(Box((0.5, 0, 1.5), (15.5, 1, 14.5), dark))
    b.append(Box((11, 12, 9), (13, 16, 11), dark))
    b.append(Box((3, 12, 4), (8, 13, 9), dark))
    b.append(Box((0.5, 8, 6), (1, 12, 10), M.rubber((30, 30, 30), seed=2183)))
    return b


def lab_bench():
    top = M.solid((32, 34, 36), 0.06, seed=2191)
    cab = M.decal(M.painted((214, 216, 214), chip=0.06, seed=2192), lambda f, c: M.shade_where(c, (f.name == 'north') & ((np.abs(f.pos[..., 0] - 8) < 0.3) | (f.edge == 0)), 0.7))
    b = [Box((0, 0, 1.5), (16, 13, 16), cab), Box((-0.01, 13, 0.5), (16.01, 14.5, 16), top)]
    b.append(Box((0.5, 0, 0.5), (15.5, 1.2, 1.5), M.solid((40, 40, 42), 0.05, seed=2193)))
    for x in (6, 10):
        b.append(Box((x - 0.4, 7, 1.2), (x + 0.4, 9.5, 1.5), M.steel((170, 172, 176), seed=2194)))
    steel = M.steel((200, 202, 206), seed=2195)
    dark = M.solid((40, 42, 44), 0.05, seed=2196)
    b += [Box((2, 14.5, 8), (6, 15.2, 12), dark), Box((3.4, 15.2, 10.8), (4.6, 21, 12), dark), Box((3.4, 19, 7.5), (4.6, 20.2, 11), dark),
          Box((3.6, 16.5, 8), (4.4, 19.5, 8.8), steel), Box((2.6, 16, 7), (5.4, 16.4, 10), steel)]
    liquid = [(9, (220, 70, 60)), (11.5, (70, 160, 220)), (14, (120, 220, 90))]
    for x, col in liquid:
        b.append(Box((x - 0.9, 14.5, 4), (x + 0.9, 16.5, 5.8), glass_panel(2197 + int(x))))
        b.append(glow(Box((x - 0.7, 14.5, 4.2), (x + 0.7, 15.6, 5.6), M.solid(col, 0.1, seed=2198 + int(x)))))
    b.append(Box((8, 14.5, 9), (14.5, 15, 13), M.decal(M.solid((230, 228, 220), 0.03, seed=2199), lambda f, c: M.shade_where(c, (f.name == 'up') & (f.j % 2 == 0), 0.8))))
    return b


def chemical_flasks():
    b = []
    rack = M.wood((150, 116, 80), (120, 88, 56), axis=0, seed=2201)
    b.append(Box((2, 0, 9), (10, 3, 12), rack))
    cols = [(210, 60, 50), (70, 170, 220), (120, 220, 90), (230, 190, 60)]
    for i, x in enumerate((3, 5, 7, 9)):
        b.append(Box((x - 0.5, 0.5, 10), (x + 0.5, 5, 11), glass_panel(2202 + i)))
        b.append(glow(Box((x - 0.4, 0.6, 10.1), (x + 0.4, 2.5 + i * 0.4, 10.9), M.solid(cols[i], 0.1, seed=2206 + i))))
    for x, z, col, h in ((11, 4, (120, 220, 90), 6), (6, 4, (210, 60, 50), 4.5)):
        b.append(Box((x - 2, 0, z - 2), (x + 2, h * 0.5, z + 2), glass_panel(2210 + x)))
        b.append(Box((x - 0.8, h * 0.5, z - 0.8), (x + 0.8, h, z + 0.8), glass_panel(2211 + x)))
        b.append(glow(Box((x - 1.7, 0.1, z - 1.7), (x + 1.7, h * 0.3, z + 1.7), M.solid(col, 0.1, seed=2212 + x))))
    return b


def sign(symbol):
    def m(f):
        H, W = f.pos.shape[:2]
        u, v = uvn(f)
        c = np.ones((H, W, 3)) * C((226, 190, 30))
        c = c * (0.9 + 0.15 * fbm3(f.pos, 0.8, 2221))[..., None]
        border = (np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) < 0.07)
        c = np.where(border[..., None], C((24, 24, 24)), c)
        x = (u - 0.5) * 2
        y = (0.42 - v) * 2
        r = np.hypot(x, y)
        ang = np.arctan2(y, x)
        if symbol == 'bio':
            mark = np.zeros(r.shape, bool)
            for a in (np.pi / 2, np.pi / 2 + 2.094, np.pi / 2 + 4.189):
                cx, cy = 0.27 * np.cos(a), 0.27 * np.sin(a)
                d = np.hypot(x - cx, y - cy)
                ix, iy = 0.36 * np.cos(a), 0.36 * np.sin(a)
                mark |= (d < 0.26) & (np.hypot(x - ix, y - iy) > 0.17)
            mark &= r > 0.1
            mark |= np.abs(r - 0.2) < 0.035
        else:
            mark = (r < 0.1) | ((r > 0.2) & (r < 0.55) & (np.cos(3 * (ang - np.pi / 2)) > 0.5))
        c = np.where(mark[..., None], C((24, 24, 24)), c)
        bar = (v > 0.8) & (v < 0.92) & (u > 0.15) & (u < 0.85)
        c = np.where(bar[..., None], C((24, 24, 24)), c)
        c = np.where((bar & (np.floor(u * 22) % 3 == 0))[..., None], C((226, 190, 30)), c)
        rust = fbm3(f.pos, 1.0, 2222) > 0.8
        c = np.where(rust[..., None], C((120, 70, 36)), c)
        return np.concatenate([c, np.full((H, W, 1), 255.0)], axis=-1)
    return m


def biohazard_sign():
    b = Box((3, 4, 15), (13, 14, 16), sign('bio'), skip=('south',))
    b.density = 4
    return [b]


def radiation_sign():
    b = Box((3, 4, 15), (13, 14, 16), sign('rad'), skip=('south',))
    b.density = 4
    return [b]


def keycard_reader(powered=False):
    body = M.solid((48, 50, 54), 0.05, seed=2231)

    def face(f, c):
        if f.name == 'north':
            x, y = f.pos[..., 0], f.pos[..., 1]
            c = M.paint_where(c, (np.abs(x - 8) < 1.6) & (np.abs(y - 6) < 0.25), (14, 14, 14))
            c = M.paint_where(c, (np.abs(x - 8) < 1.8) & (np.abs(y - 9.5) < 1.2), (70, 90, 110))
        return c
    b = [Box((5.5, 4, 14.5), (10.5, 11.5, 16), M.decal(body, face))]
    b.append(glow(Box((7.3, 7.2, 14.4), (8.7, 7.8, 14.5), M.solid((60, 220, 80) if powered else (230, 40, 30), 0.03, seed=2232), skip=('south', 'east', 'west', 'up', 'down'))))
    return b


MODELS = {
    'locker': (locker, 'solid', 2),
    'server_rack': (server_rack, 'solid', 2),
    'specimen_tank': (lambda: specimen_tank(False), 'cutout', 2),
    'specimen_tank_broken': (lambda: specimen_tank(True), 'cutout', 2),
    'radio_rack': (radio_rack, 'solid', 2),
    'weapon_rack': (weapon_rack, 'solid', 2),
    'school_desk': (school_desk, 'solid', 2),
    'backpack': (backpack, 'solid', 2),
    'ammo_crate': (ammo_crate, 'solid', 2),
    'military_cot_head': (lambda: military_cot('head'), 'solid', 2),
    'military_cot_foot': (lambda: military_cot('foot'), 'solid', 2),
    'radio_station': (radio_station, 'solid', 2),
    'map_table': (map_table, 'solid', 2),
    'oil_drum': (oil_drum, 'solid', 2),
    'hazard_barrel': (hazard_barrel, 'cutout', 2),
    'jerry_can': (jerry_can, 'solid', 2),
    'czech_hedgehog': (czech_hedgehog, 'solid', 2),
    'satellite_dish': (satellite_dish, 'solid', 2),
    'generator': (generator, 'solid', 2),
    'lab_bench': (lab_bench, 'cutout', 2),
    'chemical_flasks': (chemical_flasks, 'cutout', 2),
    'biohazard_sign': (biohazard_sign, 'solid', 2),
    'radiation_sign': (radiation_sign, 'solid', 2),
    'keycard_reader': (keycard_reader, 'solid', 2),
    'keycard_reader_on': (lambda: keycard_reader(True), 'solid', 2),
    'waste_drum': (waste_drum, 'cutout', 2),
    'control_panel': (control_panel, 'solid', 2),
    'fuel_rod_rack': (fuel_rod_rack, 'solid', 2),
    'sofa': (sofa, 'solid', 2),
    'sofa_arm_left': (lambda: sofa_arm('left'), 'solid', 2),
    'sofa_arm_right': (lambda: sofa_arm('right'), 'solid', 2),
    'fridge': (fridge, 'solid', 2),
    'wardrobe': (wardrobe, 'solid', 2),
    'toilet': (toilet, 'solid', 2),
    'kitchen_counter': (kitchen_counter, 'solid', 2),
    'kitchen_sink': (kitchen_sink, 'solid', 2),
    'stove': (stove, 'solid', 2),
}
TALL = ['fridge', 'wardrobe', 'locker', 'server_rack', 'specimen_tank', 'specimen_tank_broken', 'radio_rack', 'weapon_rack']
SIMPLE = ['school_desk', 'backpack', 'ammo_crate', 'radio_station', 'map_table', 'oil_drum', 'hazard_barrel', 'jerry_can',
          'czech_hedgehog', 'satellite_dish', 'generator', 'lab_bench', 'chemical_flasks', 'biohazard_sign', 'radiation_sign'] + SIMPLE_EXTRA
RECIPES = {
    'locker': (['III', 'IDI', 'III'], {'I': 'minecraft:iron_ingot', 'D': 'minecraft:iron_door'}, 1),
    'server_rack': (['ICI', 'IRI', 'ICI'], {'I': 'minecraft:iron_ingot', 'C': 'minecraft:comparator', 'R': 'minecraft:redstone_block'}, 1),
    'radio_rack': (['IRI', 'ICI', 'III'], {'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone', 'C': 'minecraft:comparator'}, 1),
    'weapon_rack': (['SSS', 'P P', 'SSS'], {'S': 'minecraft:stick', 'P': '#minecraft:planks'}, 1),
    'basketball_hoop': (['WWW', ' I ', ' I '], {'W': 'minecraft:white_concrete', 'I': 'minecraft:iron_ingot'}, 1),
    'school_desk': (['PPP', 'I I', 'S S'], {'P': '#minecraft:planks', 'I': 'minecraft:iron_nugget', 'S': '#minecraft:wooden_slabs'}, 2),
    'backpack': (['SLS', 'L L', 'LLL'], {'S': 'minecraft:string', 'L': 'minecraft:leather'}, 1),
    'ammo_crate': (['PPP', 'PIP', 'PPP'], {'P': '#minecraft:planks', 'I': 'minecraft:iron_nugget'}, 2),
    'military_cot': (['WWW', 'I I'], {'W': 'minecraft:green_wool', 'I': 'minecraft:iron_ingot'}, 1),
    'radio_station': (['  S', 'IRI', 'III'], {'S': 'minecraft:stick', 'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone'}, 1),
    'map_table': (['MMM', 'PPP', 'S S'], {'M': 'minecraft:map', 'P': '#minecraft:planks', 'S': 'minecraft:stick'}, 1),
    'oil_drum': (['I I', 'I I', 'III'], {'I': 'minecraft:iron_ingot'}, 2),
    'jerry_can': ([' I ', 'IBI', 'III'], {'I': 'minecraft:iron_nugget', 'B': 'minecraft:bucket'}, 1),
    'czech_hedgehog': (['I I', ' I ', 'I I'], {'I': 'minecraft:iron_ingot'}, 2),
    'satellite_dish': ([' I ', 'III', ' I '], {'I': 'minecraft:iron_ingot'}, 1),
    'generator': (['III', 'IRI', 'IFI'], {'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone_block', 'F': 'minecraft:furnace'}, 1),
    'lab_bench': (['BBB', 'III', 'I I'], {'B': 'minecraft:black_concrete', 'I': 'minecraft:iron_ingot'}, 1),
    'chemical_flasks': (['GGG', 'P P'], {'G': 'minecraft:glass_bottle', 'P': '#minecraft:wooden_slabs'}, 1),
    'chalkboard': (['PPP', 'PGP', 'PPP'], {'P': '#minecraft:planks', 'G': 'minecraft:green_concrete'}, 1),
    'control_panel': (['RGR', 'III', 'I I'], {'R': 'minecraft:redstone', 'G': 'minecraft:glass_pane', 'I': 'minecraft:iron_ingot'}, 1),
    'fridge': (['III', 'IRI', 'III'], {'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone'}, 1),
    'wardrobe': (['PPP', 'PCP', 'PPP'], {'P': '#minecraft:planks', 'C': 'minecraft:chest'}, 1),
    'sofa': (['W  ', 'WWW', 'P P'], {'W': '#minecraft:wool', 'P': '#minecraft:wooden_slabs'}, 2),
    'toilet': (['Q  ', 'QBQ', 'QQQ'], {'Q': 'minecraft:quartz', 'B': 'minecraft:bucket'}, 1),
    'bathtub': (['Q Q', 'QBQ', 'QQQ'], {'Q': 'minecraft:quartz_block', 'B': 'minecraft:water_bucket'}, 1),
    'kitchen_counter': (['SSS', 'PPP', 'PPP'], {'S': 'minecraft:smooth_stone_slab', 'P': '#minecraft:planks'}, 2),
    'kitchen_sink': (['S S', 'PIP', 'PPP'], {'S': 'minecraft:smooth_stone_slab', 'P': '#minecraft:planks', 'I': 'minecraft:cauldron'}, 1),
    'stove': (['III', 'IFI', 'III'], {'I': 'minecraft:iron_ingot', 'F': 'minecraft:furnace'}, 1),
    'keycard_reader': (['IRI', 'IGI'], {'I': 'minecraft:iron_nugget', 'R': 'minecraft:redstone', 'G': 'minecraft:glass_pane'}, 1),
}
PICKAXE = ['locker', 'server_rack', 'specimen_tank', 'specimen_tank_broken', 'radio_rack', 'basketball_hoop', 'oil_drum', 'hazard_barrel', 'jerry_can',
           'czech_hedgehog', 'satellite_dish', 'generator', 'lab_bench', 'military_cot', 'radio_station', 'biohazard_sign', 'radiation_sign', 'keycard_reader',
           'waste_drum', 'control_panel', 'fuel_rod_rack', 'missile', 'fridge', 'toilet', 'bathtub', 'stove']
AXE = ['weapon_rack', 'school_desk', 'ammo_crate', 'map_table', 'wardrobe', 'sofa', 'kitchen_counter', 'kitchen_sink']
BATHTUB_CELLS = [(0, 0, 0), (0, 0, -1)]
