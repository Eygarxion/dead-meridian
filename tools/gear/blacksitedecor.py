import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import mats as M
import decor as D
import structdecor as SD
import nucleardecor as ND
import fairdecor as FD
from cells import BLACK
from core import Box, fbm3, rand2
from blocks import ASSETS, DATA, write

glow = SD.glow
uvn = SD.uvn
grain = ND.grain
to_img = ND.to_img
shift = FD.shift

CONC = (179, 183, 179)
PANEL = (116, 127, 131)
BLUE = (69, 107, 118)
NAVY = (38, 52, 61)
PALE = (214, 228, 228)
CYAN = (112, 221, 229)
BORDO = (116, 60, 73)
INK = (16, 24, 30)


def flat(color, seed, amount=5):
    return np.ones((16, 16, 3)) * np.array(color, dtype=float) + grain(seed, amount)[..., None]


def bevel(a, up=10, down=18):
    a[0, :] += up
    a[:, 0] += up * 0.6
    a[15, :] -= down
    a[:, 15] -= down * 0.7
    return a


def inset(a, lo, hi, depth=10, line=22):
    a[lo:hi + 1, lo:hi + 1] -= depth
    a[lo, lo:hi + 1] -= line
    a[lo:hi + 1, lo] -= line * 0.7
    a[hi, lo:hi + 1] += line * 0.5
    a[lo:hi + 1, hi] += line * 0.4
    return a


def tile(color, seed):
    a = flat(color, seed, 4)
    for k in (0, 8):
        a[k, :] -= 16
        a[:, k] -= 16
        a[k + 1, 1:] += 6
        a[1:, k + 1] += 4
    r = np.random.RandomState(seed + 3)
    for _ in range(7):
        y, x = r.randint(1, 15, 2)
        a[y, x] -= 12
    return a


def cube_textures():
    tdir = os.path.join(ASSETS, 'textures/block')
    yy, xx = np.mgrid[0:16, 0:16]
    a = bevel(flat(PALE, 8101, 3), 8, 20)
    for y, x in ((2, 2), (2, 13), (13, 2), (13, 13)):
        a[y, x] -= 34
    to_img(a).save(os.path.join(tdir, 'lab_panel.png'))
    b = a.copy()
    b[10:14, :] = np.array(BLUE, dtype=float) + grain(8102, 5)[10:14, :, None]
    b[9, :] -= 30
    b[14, :] -= 22
    b[10, :] += 14
    to_img(b).save(os.path.join(tdir, 'lab_panel_blue.png'))
    to_img(inset(bevel(flat(PANEL, 8103)), 3, 12)).save(os.path.join(tdir, 'tech_panel.png'))
    to_img(inset(bevel(flat(NAVY, 8104, 4), 12, 12), 3, 12, 6, 12)).save(os.path.join(tdir, 'tech_panel_dark.png'))
    v = bevel(flat((52, 66, 74), 8105, 4), 10, 12)
    for y in range(3, 13, 2):
        v[y, 2:14] = np.array((18, 24, 28), dtype=float) + grain(8106, 3)[y, 2:14, None]
        v[y + 1, 2:14] += 12
    to_img(v).save(os.path.join(tdir, 'tech_panel_vent.png'))
    lit = bevel(flat(NAVY, 8107, 4), 12, 12)
    lit[6, 1:15] = lit[6, 1:15] * 0.5 + np.array(CYAN) * 0.5
    lit[9, 1:15] = lit[9, 1:15] * 0.6 + np.array(CYAN) * 0.4
    lit[7:9, 1:15] = np.array((196, 246, 250), dtype=float)
    lit[7:9, 1] = CYAN
    lit[7:9, 14] = CYAN
    to_img(lit).save(os.path.join(tdir, 'tech_panel_lit.png'))
    to_img(tile((168, 174, 172), 8108)).save(os.path.join(tdir, 'lab_floor.png'))
    to_img(tile((58, 72, 80), 8109)).save(os.path.join(tdir, 'lab_floor_dark.png'))
    acc = tile((58, 72, 80), 8110)
    frame = ((yy == 3) | (yy == 12)) & (xx >= 3) & (xx <= 12) | ((xx == 3) | (xx == 12)) & (yy >= 3) & (yy <= 12)
    acc[frame] = np.array(BORDO, dtype=float) + grain(8111, 6)[frame][..., None]
    to_img(acc).save(os.path.join(tdir, 'lab_floor_accent.png'))
    lp = flat((232, 248, 248), 8112, 2)
    lp[(xx % 5 == 0) | (yy % 5 == 0)] = (188, 232, 238)
    edge = (xx == 0) | (xx == 15) | (yy == 0) | (yy == 15)
    lp[edge] = (112, 124, 128)
    to_img(lp).save(os.path.join(tdir, 'light_panel.png'))
    dead = flat((66, 76, 80), 8113, 5)
    dead[(xx % 5 == 0) | (yy % 5 == 0)] -= 16
    dead[edge] = (96, 106, 110)
    crack = (np.abs(xx - yy * 0.6 - 3) < 0.6) | (np.abs(xx + yy * 0.4 - 12) < 0.5) & (yy > 6)
    dead[crack & ~edge] += 44
    dead[10:14, 3:8] -= 22
    to_img(dead).save(os.path.join(tdir, 'light_panel_dead.png'))
    c = flat(CONC, 8114, 6)
    c[yy % 5 == 4] -= 15
    c[yy % 5 == 0] += 5
    for y, x in ((2, 3), (12, 12), (7, 8)):
        c[y, x] -= 44
        c[y, x + 1] -= 16
    to_img(c).save(os.path.join(tdir, 'board_concrete.png'))
    s = c.copy()
    r = np.random.RandomState(8115)
    for x in (2, 6, 7, 11, 13):
        n = r.randint(6, 15)
        for y in range(n):
            s[y, x] = s[y, x] * (0.72 + 0.2 * y / n)
    line = np.abs(xx - 9 - np.sin(yy * 0.9) * 1.4) < 0.6
    s[line & (yy > 4)] -= 50
    to_img(s).save(os.path.join(tdir, 'board_concrete_stained.png'))
    g = np.ones((16, 16, 3)) * np.array((150, 214, 222), dtype=float)
    alpha = np.full((16, 16), 46.0)
    alpha[np.abs(xx + yy - 11) < 1.2] = 112
    alpha[np.abs(xx + yy - 17) < 0.6] = 86
    g[edge] = (92, 106, 112)
    alpha[edge] = 255
    to_img(g, alpha).save(os.path.join(tdir, 'observation_glass.png'))
    g2, a2 = g.copy(), alpha.copy()
    web = (np.abs(xx - 6 - (yy - 5) * 0.9) < 0.6) | (np.abs(yy - 5 + (xx - 6) * 0.5) < 0.6) | (np.abs(xx - 6 + (yy - 5) * 0.35) < 0.5) | (np.abs(yy - 9 - (xx - 9) * 0.25) < 0.5) & (xx > 6)
    web &= ~edge
    g2[web] = (226, 240, 242)
    a2[web] = 230
    to_img(g2, a2).save(os.path.join(tdir, 'observation_glass_cracked.png'))


CUBES = ['lab_panel', 'lab_panel_blue', 'tech_panel', 'tech_panel_dark', 'tech_panel_vent', 'tech_panel_lit', 'lab_floor', 'lab_floor_dark', 'lab_floor_accent',
         'light_panel', 'light_panel_dead', 'board_concrete', 'board_concrete_stained', 'observation_glass', 'observation_glass_cracked']
GLASS = ('observation_glass', 'observation_glass_cracked')


def cube_assets():
    cube_textures()
    models = os.path.join(ASSETS, 'models/block')
    for name in CUBES:
        if name == 'lab_panel_blue':
            model = {'parent': 'minecraft:block/cube_column', 'textures': {'side': 'deadmeridian:block/lab_panel_blue', 'end': 'deadmeridian:block/lab_panel'}}
        else:
            model = {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'deadmeridian:block/' + name}}
        if name in GLASS:
            model['render_type'] = 'minecraft:translucent'
        write(os.path.join(models, name + '.json'), model)
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'': {'model': 'deadmeridian:block/' + name}}})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name})


def shell(seed, color=PALE, chip=0.06):
    return M.painted(color, chip=chip, seed=seed, var=0.04)


def dark(seed, color=NAVY):
    return M.painted(color, chip=0.08, seed=seed, var=0.05)


def steel(seed):
    return M.steel((126, 134, 138), seed=seed, dark=True)


def display(seed, kind='data', face='north'):
    def fn(f, c):
        if f.name != face:
            return c
        u, v = uvn(f)
        c[..., :3] = np.array(INK, dtype=float)
        if kind == 'dead':
            crack = (np.abs((u - 0.3) - (v - 0.2) * 0.8) < 0.03) | (np.abs((u - 0.72) + (v - 0.45) * 0.6) < 0.025) | (np.abs(v - 0.6 - (u - 0.5) * 0.3) < 0.02)
            return M.paint_where(c, crack, (92, 108, 114))
        c = M.paint_where(c, v < 0.16, BLUE)
        c = M.paint_where(c, (v < 0.16) & (u > 0.06) & (u < 0.4) & (v > 0.05) & (v < 0.11), CYAN)
        if kind == 'wave':
            line = np.abs(v - 0.58 - 0.16 * np.sin(u * 19.0) * np.exp(-((u - 0.5) * 2.4) ** 2)) < 0.035
            c = M.paint_where(c, line & (u > 0.05) & (u < 0.95), CYAN)
            return M.paint_where(c, (v > 0.86) & (u > 0.7) & (u < 0.94), BORDO)
        rows = np.floor(v * 14).astype(int)
        length = 0.3 + 0.55 * rand2(rows, np.zeros_like(rows), seed)
        text = (v > 0.24) & (rows % 2 == 0) & (u > 0.07) & (u < length)
        c = M.paint_where(c, text, (86, 170, 180))
        bars = (u > 0.62) & (u < 0.94) & (v > 0.4)
        col = np.floor((u - 0.62) / 0.08).astype(int)
        height = 0.15 + 0.4 * rand2(col, np.ones_like(col), seed + 1)
        c = M.paint_where(c, bars & (col % 2 == 0) & (v > 0.94 - height) & (v < 0.94), CYAN)
        return M.paint_where(c, (rows == 12) & (u > 0.07) & (u < 0.2), BORDO)
    return M.decal(M.solid(INK, 0.02, seed=seed), fn)


def keys(seed, lit=True):
    def fn(f, c):
        if f.name != 'up':
            return c
        u, v = uvn(f)
        grid = (np.floor(u * 12) % 2 == 0) & (np.floor(v * 5) % 2 == 1)
        c = M.paint_where(c, grid, (74, 92, 100) if lit else (48, 56, 60))
        if lit:
            c = M.paint_where(c, (u > 0.78) & (v > 0.2) & (v < 0.5), CYAN)
            c = M.paint_where(c, (u > 0.06) & (u < 0.14) & (v > 0.2) & (v < 0.5), BORDO)
        return c
    return M.decal(dark(seed, (30, 40, 46)), fn)


def lab_console(dead=False):
    body = shell(8201, chip=0.14 if dead else 0.06)
    if dead:
        body = M.rust_over(body, 0.12, seed=8209, color=(92, 86, 78))
    b = [Box((0, 0, 5), (16, 9.5, 16), body), Box((1, 0, 4.4), (15, 1.4, 5), dark(8202)),
         Box((0, 9.5, 4), (16, 11.5, 16), keys(8203, not dead), rot=('x', -22.5, (8, 9.5, 16))),
         Box((0, 9.5, 12.8), (16, 24, 16), dark(8204)), Box((0, 23, 12.2), (16, 24, 12.8), dark(8205))]
    screen = Box((1, 12.5, 12.5), (15, 22.5, 12.8), display(8206, 'dead' if dead else 'data'))
    b.append(screen if dead else glow(screen))
    strip = Box((0.5, 7.6, 4.8), (15.5, 8.4, 5), M.solid((40, 60, 66) if dead else CYAN, 0.03, seed=8207))
    b.append(strip if dead else glow(strip))
    if dead:
        b.append(Box((10, 9.5, 2.5), (15, 10, 5), M.solid((34, 38, 40), 0.1, seed=8208), rot=('y', 22.5, (12, 9.5, 4))))
    return b


def research_computer():
    b = [Box((3, 0, 5), (13, 1.5, 15), dark(8211)), Box((5.5, 1.5, 8), (10.5, 13, 13), shell(8212)),
         Box((2, 12, 5.5), (14, 21.5, 9), dark(8213), rot=('x', -22.5, (8, 12, 9))),
         glow(Box((3, 13, 5.2), (13, 20.5, 5.5), display(8214, 'wave'), rot=('x', -22.5, (8, 12, 9)))),
         Box((3, 9.6, 3), (13, 10.6, 8), keys(8215), rot=('x', -22.5, (8, 9.6, 8))),
         glow(Box((7, 4, 7.8), (9, 9, 8), M.solid(CYAN, 0.03, seed=8216)))]
    return b


def data_terminal():
    return [Box((3, 2.5, 14.6), (13, 14, 16), shell(8221)), Box((3.6, 3, 14), (12.4, 13.5, 14.6), dark(8222)),
            glow(Box((4.2, 7.4, 13.8), (11.8, 12.9, 14), display(8223, 'data'))),
            Box((4.2, 3.6, 12.6), (11.8, 4.6, 14.6), keys(8224), rot=('x', 22.5, (8, 4.6, 14.6))),
            glow(Box((12.5, 12, 14.4), (12.9, 13.4, 14.6), M.solid(CYAN, 0.03, seed=8225)))]


def info_screen(broken=False):
    b = [Box((0.5, 2.5, 15), (15.5, 13.5, 16), dark(8231)), Box((7, 13.5, 15.2), (9, 16, 15.8), steel(8232))]
    screen = Box((1.3, 3.3, 14.7), (14.7, 12.7, 15), display(8233, 'dead' if broken else 'wave'))
    b.append(screen if broken else glow(screen))
    if broken:
        b.append(Box((1.5, 1.6, 14.2), (6.5, 2.6, 15.6), dark(8234), rot=('z', -22.5, (4, 2.6, 15))))
    return b


def cold_wall_light():
    return [Box((6, 1, 15), (10, 15, 16), steel(8241)), Box((6, 1, 13.4), (10, 2, 15), steel(8242)), Box((6, 14, 13.4), (10, 15, 15), steel(8243)),
            glow(Box((6.8, 2, 13.8), (9.2, 14, 15), M.solid((206, 246, 250), 0.02, seed=8244)))]


def service_panel():
    def guts(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        c[..., :3] = np.array((22, 28, 32), dtype=float)
        for k, color in enumerate((BORDO, (86, 170, 180), (150, 150, 110), (58, 72, 80))):
            x = 0.16 + k * 0.2 + 0.05 * np.sin(v * 9.0 + k)
            c = M.paint_where(c, np.abs(u - x) < 0.035, color)
        c = M.paint_where(c, (v > 0.08) & (v < 0.2) & (u > 0.1) & (u < 0.9) & (np.floor(u * 10) % 2 == 0), (112, 124, 128))
        return M.paint_where(c, (v > 0.72) & (v < 0.86) & (u > 0.62) & (u < 0.84), (150, 60, 50))
    return [Box((2, 2, 15.4), (14, 14, 16), steel(8251)), Box((3, 3, 15.1), (13, 13, 15.4), M.decal(M.solid((22, 28, 32), 0.03, seed=8252), guts)),
            Box((13.4, 2.4, 9.5), (14, 13.6, 15.4), shell(8253, chip=0.16)), Box((5, 3, 14.2), (6, 9, 15.1), M.rubber((30, 32, 34), seed=8254), rot=('z', 22.5, (5.5, 9, 14.6)))]


def research_table():
    top = M.steel((178, 186, 188), seed=8261)
    b = [Box((0, 11.2, 1), (16, 12.6, 15), top), Box((1, 3, 2), (15, 4, 14), steel(8262))]
    for x in (0.6, 14.2):
        for z in (1.6, 13.2):
            b.append(Box((x, 0, z), (x + 1.2, 11.2, z + 1.2), steel(8263)))
    b += [Box((2, 12.6, 8), (8.5, 18.5, 14), shell(8264)), glow(Box((3, 14.6, 7.8), (7.5, 17.5, 8), display(8265, 'wave'))),
          Box((10, 12.6, 3.5), (15, 13.3, 9), dark(8266))]
    for k in range(4):
        vial = Box((10.7 + k * 1.05, 13.3, 5 + (k % 2) * 1.8), (11.4 + k * 1.05, 15.6, 5.7 + (k % 2) * 1.8), M.solid(CYAN if k % 2 == 0 else BORDO, 0.05, seed=8267 + k))
        b.append(glow(vial) if k % 2 == 0 else vial)
    b.append(Box((3, 12.6, 2.5), (8, 12.9, 6.5), M.solid((226, 228, 220), 0.04, seed=8271), rot=('y', 22.5, (5.5, 12.6, 4.5))))
    return b


def pane(seed, broken=False):
    def m(f):
        H, W = f.pos.shape[:2]
        u, v = uvn(f)
        c = np.ones((H, W, 3)) * np.array((196, 232, 238), dtype=float)
        a = (np.abs(u * 0.6 - v + 0.28) < 0.012) | (np.abs(u * 0.6 - v + 0.36) < 0.006) | (v < 0.02) | (v > 0.98)
        if broken:
            depth = 0.08 + 0.3 * fbm3(f.pos, 1.1, seed + 1) ** 2
            a = ((v > 1 - depth * 2.2) | (v < depth * 0.9)) & (rand2(f.i // 2, f.j // 2, seed + 2) > 0.12)
            c = np.where(a[..., None], np.array((166, 206, 214), dtype=float), c)
        return np.concatenate([c, np.where(a, 255.0, 0.0)[..., None]], axis=-1)
    return m


def sample_cabinet():
    body = shell(8281)
    b = [Box((1, 0, 14), (15, 31, 16), body), Box((1, 0, 3), (2, 31, 14), body), Box((14, 0, 3), (15, 31, 14), body), Box((2, 28.5, 3), (14, 31, 14), body),
         Box((2, 0, 3), (14, 2.5, 14), body), Box((2, 2.5, 13.7), (14, 28.5, 14), M.solid((26, 36, 42), 0.04, seed=8287)),
         Box((1, 0, 2.6), (15, 2.5, 3), dark(8282)), Box((1, 28.5, 2.6), (15, 31, 3), dark(8283)),
         Box((1, 2.5, 2.6), (2, 28.5, 3), steel(8284)), Box((14, 2.5, 2.6), (15, 28.5, 3), steel(8285)), Box((7.6, 2.5, 2.6), (8.4, 28.5, 3), steel(8286))]
    for k, y in enumerate((8.5, 15, 21.5)):
        b.append(Box((2, y, 4), (14, y + 0.6, 13.7), steel(8288 + k)))
    for k, y in enumerate((2.5, 9.1, 15.6, 22.1)):
        for i in range(5):
            if (k * 5 + i) % 7 == 3:
                continue
            color = CYAN if (k + i) % 3 == 0 else BORDO if (k + i) % 5 == 1 else (198, 214, 216)
            vial = Box((2.8 + i * 2.3, y, 5), (4 + i * 2.3, y + 3.4, 6.2), M.solid(color, 0.05, seed=8300 + k * 5 + i))
            b.append(glow(vial) if color == CYAN else vial)
    b.append(glow(Box((2, 27.9, 4), (14, 28.5, 4.6), M.solid((206, 246, 250), 0.02, seed=8330))))
    for x in (2, 8.4):
        b.append(Box((x, 2.5, 2.7), (x + 5.6, 28.5, 2.8), pane(8331 + int(x))))
    return b


def liquid(seed):
    def m(f):
        n = fbm3(f.pos, 1.4, seed)
        c = np.array((54, 150, 164), dtype=float) * (0.7 + 0.5 * n)[..., None]
        bubble = rand2(f.i, f.j, seed + 1) > 0.965
        return np.where(bubble[..., None], np.array((206, 246, 250), dtype=float), c)
    return m


def stasis_pod(kind):
    base = dark(8401)
    rim = steel(8402)
    b = [Box((0, 0, 0), (16, 2, 16), rim), Box((1, 2, 1), (15, 6.5, 15), base), Box((1, 41.5, 1), (15, 46, 15), base), Box((0, 46, 0), (16, 48, 16), rim),
         Box((5, 6.5, 13.4), (11, 41.5, 15), dark(8403, (52, 66, 74)))]
    for x, z in ((1.6, 1.6), (13.2, 1.6), (1.6, 13.2), (13.2, 13.2)):
        b.append(Box((x, 6.5, z), (x + 1.2, 41.5, z + 1.2), rim))
    lamp = Box((6, 3.2, 0.7), (10, 4.6, 1), M.solid(CYAN if kind == 'full' else BORDO if kind == 'broken' else (58, 72, 80), 0.03, seed=8404))
    b.append(lamp if kind == 'empty' else glow(lamp))
    if kind == 'full':
        b.append(glow(Box((3.2, 6.5, 3.2), (12.8, 41, 12.8), liquid(8405))))
        b.append(glow(Box((2.4, 41, 2.4), (13.6, 41.5, 13.6), M.solid((206, 246, 250), 0.02, seed=8406), skip=('up',))))
    else:
        b += [Box((5.4, 8, 11.6), (10.6, 38, 12.6), M.solid((196, 206, 204), 0.06, seed=8407)), Box((4.6, 30, 10.8), (11.4, 31.4, 12.6), steel(8408)),
              Box((4.6, 16, 10.8), (11.4, 17.4, 12.6), steel(8409)), Box((2.4, 6.5, 2.4), (13.6, 6.9, 13.6), M.solid((40, 52, 58), 0.08, seed=8410), skip=('down',))]
    if kind == 'broken':
        b.append(Box((-2, 0, -5), (9, 0.3, 1), M.decal(M.solid((54, 150, 164), 0.14, seed=8411), lambda f, c: M.shade_where(c, fbm3(f.pos, 0.9, 8412) > 0.55, 0.65))))
        b.append(Box((4.6, 30, 9.4), (11.4, 31.4, 10.8), M.blood_over(steel(8413), 0.5, seed=8414)))
    for side in ('north', 'south', 'east', 'west'):
        lo, hi = {'north': ((2.8, 6.5, 2.2), (13.2, 41.5, 2.6)), 'south': ((2.8, 6.5, 13), (13.2, 41.5, 13.4)),
                  'east': ((13.4, 6.5, 2.8), (13.8, 41.5, 13.2)), 'west': ((2.2, 6.5, 2.8), (2.6, 41.5, 13.2))}[side]
        if kind == 'empty' and side == 'north':
            continue
        b.append(Box(lo, hi, pane(8420 + len(b), broken=kind == 'broken' and side != 'south')))
    return b


def subject_platform():
    rim = steel(8501)
    deck = M.painted((176, 190, 192), chip=0.1, seed=8502, var=0.05)

    def marks(f, c):
        if f.name != 'up':
            return c
        u, v = uvn(f)
        r = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2)
        c = M.paint_where(c, np.abs(r - 0.33) < 0.012, BORDO)
        c = M.paint_where(c, (np.abs(u - 0.5) < 0.008) | (np.abs(v - 0.5) < 0.008), (120, 132, 136))
        return M.paint_where(c, r < 0.07, (58, 72, 80))
    b = [Box((-14, 0, -14), (30, 2, 30), rim), Box((-12, 2, -12), (28, 3, 28), M.decal(deck, marks))]
    for lo, hi in (((-12.6, 2, -12.6), (28.6, 2.6, -12)), ((-12.6, 2, 28), (28.6, 2.6, 28.6)), ((-12.6, 2, -12), (-12, 2.6, 28)), ((28, 2, -12), (28.6, 2.6, 28))):
        b.append(glow(Box(lo, hi, M.solid(CYAN, 0.03, seed=8503))))
    for x, z in ((-11, -11), (25.5, -11), (-11, 25.5), (25.5, 25.5)):
        b += [Box((x, 3, z), (x + 1.5, 6, z + 1.5), dark(8504)), Box((x + 0.3, 6, z + 0.3), (x + 1.2, 6.6, z + 1.2), rim)]
    return b


SINGLE = {
    'lab_console': (lambda: lab_console(False), 'solid', [(0, 0, 4, 16, 12, 16), (0, 12, 12.4, 16, 24, 16)]),
    'lab_console_broken': (lambda: lab_console(True), 'solid', [(0, 0, 4, 16, 12, 16), (0, 12, 12.4, 16, 24, 16)]),
    'research_computer': (research_computer, 'solid', [(3, 0, 5, 13, 13, 15), (2, 12, 4, 14, 22, 11)]),
    'research_table': (research_table, 'solid', [(0, 0, 1, 16, 12.6, 15), (2, 12.6, 8, 8.5, 18.5, 14)]),
    'data_terminal': (data_terminal, 'wall', [(3, 2.5, 12.6, 13, 14, 16)]),
    'info_screen': (lambda: info_screen(False), 'wall', [(0.5, 2.5, 14.6, 15.5, 13.5, 16)]),
    'info_screen_broken': (lambda: info_screen(True), 'wall', [(0.5, 2.5, 14.6, 15.5, 13.5, 16)]),
    'cold_wall_light': (cold_wall_light, 'wall', [(6, 1, 13.4, 10, 15, 16)]),
    'service_panel': (service_panel, 'wall', [(2, 2, 14, 14, 14, 16)]),
}
MULTI = {
    'sample_cabinet': (sample_cabinet, (1, 2, 1), (0, 0, 0), [(1, 0, 2.6, 15, 31, 16)]),
    'stasis_pod': (lambda: stasis_pod('full'), (1, 3, 1), (0, 0, 0), [(0, 0, 0, 16, 48, 16)]),
    'stasis_pod_empty': (lambda: stasis_pod('empty'), (1, 3, 1), (0, 0, 0), [(0, 0, 0, 16, 6.5, 16), (0, 41.5, 0, 16, 48, 16), (1, 6.5, 12.8, 15, 41.5, 15), (1, 6.5, 1, 2.8, 41.5, 15), (13.2, 6.5, 1, 15, 41.5, 15)]),
    'stasis_pod_broken': (lambda: stasis_pod('broken'), (1, 3, 1), (0, 0, 0), [(0, 0, 0, 16, 6.5, 16), (0, 41.5, 0, 16, 48, 16), (1, 6.5, 12.8, 15, 41.5, 15)]),
    'subject_platform': (subject_platform, (3, 1, 3), (1, 0, 1), [(-14, 0, -14, 30, 3, 30)]),
}
LIGHT = {'lab_console': 6, 'research_computer': 5, 'research_table': 3, 'data_terminal': 5, 'info_screen': 7, 'cold_wall_light': 13, 'sample_cabinet': 4,
         'stasis_pod': 10, 'stasis_pod_broken': 2, 'subject_platform': 5, 'light_panel': 15, 'tech_panel_lit': 7}
NAMES = {
    'lab_panel': ('Laboratory Wall Panel', 'Laboratuvar Duvar Paneli'), 'lab_panel_blue': ('Banded Laboratory Panel', 'Şeritli Laboratuvar Paneli'),
    'tech_panel': ('Technical Wall Panel', 'Teknik Duvar Paneli'), 'tech_panel_dark': ('Dark Technical Panel', 'Koyu Teknik Panel'),
    'tech_panel_vent': ('Vented Technical Panel', 'Izgaralı Teknik Panel'), 'tech_panel_lit': ('Light Strip Panel', 'Işık Şeritli Panel'),
    'lab_floor': ('Laboratory Floor Tile', 'Laboratuvar Zemin Karosu'), 'lab_floor_dark': ('Dark Laboratory Floor Tile', 'Koyu Laboratuvar Zemin Karosu'),
    'lab_floor_accent': ('Marked Laboratory Floor Tile', 'İşaretli Laboratuvar Zemin Karosu'), 'light_panel': ('Ceiling Light Panel', 'Tavan Aydınlatma Paneli'),
    'light_panel_dead': ('Dead Ceiling Light Panel', 'Sönük Tavan Aydınlatma Paneli'), 'board_concrete': ('Board-Formed Concrete', 'Kalıp İzli Beton'),
    'board_concrete_stained': ('Stained Board-Formed Concrete', 'Lekeli Kalıp İzli Beton'), 'observation_glass': ('Observation Glass', 'Gözlem Camı'),
    'observation_glass_cracked': ('Cracked Observation Glass', 'Çatlak Gözlem Camı'), 'lab_console': ('Laboratory Console', 'Laboratuvar Konsolu'),
    'lab_console_broken': ('Broken Laboratory Console', 'Bozuk Laboratuvar Konsolu'), 'research_computer': ('Research Computer', 'Araştırma Bilgisayarı'),
    'research_table': ('Research Table', 'Araştırma Masası'), 'data_terminal': ('Data Terminal', 'Veri Terminali'), 'info_screen': ('Information Screen', 'Bilgi Ekranı'),
    'info_screen_broken': ('Broken Information Screen', 'Bozuk Bilgi Ekranı'), 'cold_wall_light': ('Cold Wall Light', 'Soğuk Duvar Lambası'),
    'service_panel': ('Open Service Panel', 'Açık Servis Paneli'), 'sample_cabinet': ('Sample Cabinet', 'Numune Dolabı'), 'stasis_pod': ('Test Capsule', 'Deney Kapsülü'),
    'stasis_pod_empty': ('Empty Test Capsule', 'Boş Deney Kapsülü'), 'stasis_pod_broken': ('Broken Test Capsule', 'Kırık Deney Kapsülü'),
    'subject_platform': ('Observation Platform', 'Gözlem Platformu'),
}


def single_assets(only=None):
    for name, (fn, kind, shape) in SINGLE.items():
        if only and name not in only:
            continue
        D.MODELS[name] = (fn, 'cutout', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': D.horizontal_variants(model)})
        if kind == 'wall':
            write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model})
        else:
            write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})


def multi_assets(only=None):
    for name, (fn, dims, offset, shape) in MULTI.items():
        if only and name not in only:
            continue
        D.multipart(name, shift(fn(), offset[0] * 16, offset[1] * 16, offset[2] * 16), BLACK[name], dims, offset)


def everything():
    return CUBES + list(SINGLE) + list(MULTI)


def data():
    names = everything()
    for name in names:
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    tag = os.path.join(DATA, 'minecraft/tags/block/mineable/pickaxe.json')
    t = json.load(open(tag))
    for name in CUBES:
        if name not in GLASS and 'deadmeridian:' + name not in t['values']:
            t['values'].append('deadmeridian:' + name)
    json.dump(t, open(tag, 'w'), indent=2)
    for lang, k in (('en_us', 0), ('tr_tr', 1)):
        path = os.path.join(ASSETS, 'lang', lang + '.json')
        d = json.load(open(path, encoding='utf-8'))
        for name in names:
            d['block.deadmeridian.' + name] = NAMES[name][k]
        json.dump(d, open(path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def fmt(v):
    return '%g' % v


def java():
    out = []

    def boxes(shape):
        return ', '.join('new double[]{%s}' % ', '.join(fmt(v) for v in b) for b in shape)

    def light(name):
        return '.lightLevel(state -> %d)' % LIGHT[name] if name in LIGHT else ''
    for name in CUBES:
        const = name.upper()
        if name in GLASS:
            out.append('    public static final DeferredBlock<GreenhouseGlassBlock> %s = block("%s", GreenhouseGlassBlock::new, BlockBehaviour.Properties.of().mapColor(MapColor.NONE).strength(1.2F, 6.0F).sound(SoundType.GLASS).noOcclusion().isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false));' % (const, name))
        else:
            stone = 'concrete' in name or 'floor' in name
            out.append('    public static final DeferredBlock<Block> %s = block("%s", Block::new, BlockBehaviour.Properties.of().mapColor(MapColor.%s).strength(2.4F, 6.0F).sound(SoundType.%s).requiresCorrectToolForDrops()%s);'
                       % (const, name, 'STONE' if stone else 'COLOR_LIGHT_GRAY', 'STONE' if stone else 'METAL', light(name)))
    for name, (fn, kind, shape) in SINGLE.items():
        const = name.upper()
        if kind == 'wall':
            out.append('    public static final DeferredBlock<WallDecalBlock> %s = block("%s", p -> new WallDecalBlock(p, %s), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(0.8F).sound(SoundType.METAL).noCollission().noOcclusion()%s);'
                       % (const, name, boxes(shape), light(name)))
        else:
            out.append('    public static final DeferredBlock<DecorBlock> %s = block("%s", p -> new DecorBlock(p, true, %s), BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_LIGHT_GRAY).strength(1.5F).sound(SoundType.METAL).noOcclusion()%s);'
                       % (const, name, boxes(shape), light(name)))
    for name, (fn, dims, offset, shape) in MULTI.items():
        cells = 'new int[][]{%s}' % ', '.join('{%d, %d, %d}' % c for c in BLACK[name])
        out.append('    public static final DeferredBlock<MultiDecorBlock> %s = litFixture("%s", MapColor.COLOR_LIGHT_GRAY, %d, %s, %s);' % (name.upper(), name, LIGHT.get(name, 0), cells, boxes(shape)))
    return '\n'.join(out)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'java':
        print(java())
        sys.exit()
    only = set(args) or None
    if not only:
        cube_assets()
        data()
    single_assets(only)
    multi_assets(only)
