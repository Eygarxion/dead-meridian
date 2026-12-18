import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import mats as M
import decor as D
import structdecor as SD
from core import Box, fbm3, rand2
from blocks import ASSETS, DATA, write

glow = SD.glow
uvn = SD.uvn
LEVEL_COLORS = {1: (232, 196, 40), 2: (226, 122, 34), 3: (118, 214, 62)}
DIGITS = {1: ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'],
          2: ['.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'],
          3: ['.###.', '#...#', '....#', '..##.', '....#', '#...#', '.###.']}


def pipe():
    body = M.rust_over(M.painted((92, 104, 96), chip=0.14, seed=7101), 0.2, seed=7102)
    ring = M.steel((112, 116, 120), seed=7103, dark=True)
    return [Box((4.5, 0, 4.5), (11.5, 16, 11.5), body), Box((3.5, 0, 3.5), (12.5, 1.5, 12.5), ring), Box((3.5, 14.5, 3.5), (12.5, 16, 12.5), ring)]


def pipe_joint():
    body = M.rust_over(M.painted((92, 104, 96), chip=0.14, seed=7111), 0.22, seed=7112)
    ring = M.steel((112, 116, 120), seed=7113, dark=True)
    red = M.painted((150, 44, 36), chip=0.2, seed=7114)
    b = [Box((3.5, 3.5, 3.5), (12.5, 12.5, 12.5), body)]
    for lo, hi in (((4.5, 12.5, 4.5), (11.5, 16, 11.5)), ((4.5, 0, 4.5), (11.5, 3.5, 11.5)), ((12.5, 4.5, 4.5), (16, 11.5, 11.5)),
                   ((0, 4.5, 4.5), (3.5, 11.5, 11.5)), ((4.5, 4.5, 12.5), (11.5, 11.5, 16)), ((4.5, 4.5, 0), (11.5, 11.5, 3.5))):
        b.append(Box(lo, hi, ring))
    b.append(Box((6.5, 6.5, 2.4), (9.5, 9.5, 3.5), red))
    return b


def emergency_lamp():
    plate = M.steel((70, 72, 76), seed=7121, dark=True)
    lens = M.solid((214, 44, 36), 0.1, seed=7122)
    b = [Box((5, 5, 15), (11, 11, 16), plate), glow(Box((6, 6, 11.5), (10, 10, 15), lens))]
    for x in (5.6, 9.9):
        b.append(Box((x, 5.6, 11), (x + 0.5, 10.4, 15), plate))
    b.append(Box((5.6, 7.75, 11), (10.4, 8.25, 11.5), plate))
    return b


def wall_light():
    plate = M.steel((96, 100, 104), seed=7131, dark=True)
    tube = M.solid((236, 232, 208), 0.05, seed=7132)
    return [Box((2.5, 8, 15), (13.5, 13, 16), plate), glow(Box((3.5, 9, 13.6), (12.5, 12, 15), tube)),
            Box((2.5, 8, 13.2), (3.5, 13, 15), plate), Box((12.5, 8, 13.2), (13.5, 13, 15), plate)]


def level_sign(level):
    color = LEVEL_COLORS[level]
    rows = DIGITS[level]

    def face(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        c = M.paint_where(c, (v < 0.12) | (v > 0.88), color)
        col = np.clip(np.floor((u - 0.29) / 0.084), -1, 5).astype(int)
        row = np.clip(np.floor((v - 0.2) / 0.086), -1, 7).astype(int)
        mask = np.zeros(u.shape, dtype=bool)
        for r, line in enumerate(rows):
            for k, ch in enumerate(line):
                if ch == '#':
                    mask |= (row == r) & (col == k)
        return M.paint_where(c, mask, color)
    return [Box((2, 3, 15.2), (14, 14, 16), M.decal(M.painted((34, 36, 38), chip=0.08, seed=7140 + level), face))]


def broken_control_panel():
    body = M.rust_over(M.painted((88, 94, 90), chip=0.2, seed=7151), 0.25, seed=7152)
    dark = M.painted((36, 38, 38), chip=0.2, seed=7153)

    def face(f, c):
        if f.name != 'up':
            return c
        u, v = uvn(f)
        c = M.paint_where(c, (np.floor(u * 8) % 3 == 0) & (np.abs(v - 0.3) < 0.06), (96, 40, 34))
        return M.paint_where(c, (np.abs(v - 0.8) < 0.08) & (np.abs(u - 0.5) < 0.38), (22, 24, 24))

    def screen(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        crack = (np.abs((u - 0.3) - (v - 0.2) * 0.8) < 0.035) | (np.abs((u - 0.75) + (v - 0.4) * 0.6) < 0.03) | (np.abs(v - 0.55 - (u - 0.5) * 0.3) < 0.025)
        return M.paint_where(c, crack, (120, 128, 124))
    b = [Box((0, 0, 4), (16, 9, 16), body), Box((0, 9, 4), (16, 11, 16), M.decal(dark, face), rot=('x', -22.5, (8, 9, 16))),
         Box((0, 9, 13), (16, 22, 16), body), Box((1.5, 12.5, 12.7), (8, 20, 13), M.decal(M.solid((14, 18, 16), 0.05, seed=7154), screen)),
         Box((9.4, 12.8, 11.6), (13.6, 13.4, 13), dark, rot=('z', -22.5, (9.4, 13, 12)))]
    for i in range(3):
        b.append(Box((9.6 + i * 2.1, 16.2, 12.5), (11.2 + i * 2.1, 17.8, 13), M.steel((120, 122, 124), seed=7160 + i, dark=True)))
    return b


def missile():
    white = M.rust_over(M.painted((196, 194, 182), chip=0.16, seed=2701), 0.1, seed=2711, color=(110, 92, 70))
    dark = M.painted((58, 62, 64), chip=0.12, seed=2702)
    olive = M.rust_over(M.painted((92, 100, 78), chip=0.16, seed=2703), 0.08, seed=2712)
    red = M.painted((124, 54, 44), chip=0.3, seed=2704)
    steel = M.steel((96, 98, 102), seed=2705, dark=True)

    def seams(mat):
        def fn(f, c):
            if not f.side:
                return c
            y = f.pos[..., 1]
            c = M.shade_where(c, np.abs(y % 32 - 16) < 0.5, 0.72)
            streak = (fbm3(f.pos * np.array([1.0, 0.12, 1.0]), 1.6, 2720) > 0.62)
            return M.shade_where(c, streak, 0.86)
        return M.decal(mat, fn)

    def checker(f, c):
        if not f.side:
            return c
        y = f.pos[..., 1]
        band = (np.floor((y - 120) / 6) % 2 == 0) & (y > 120) & (y < 132) & (np.floor((f.pos[..., 0] + f.pos[..., 2]) / 6) % 2 == 0)
        return M.paint_where(c, band, (58, 62, 64))
    body = M.decal(seams(white), checker)
    b = []

    def octa(y0, y1, r, mat):
        lo, hi = 24 - r, 24 + r
        b.append(Box((lo, y0, lo), (hi, y1, hi), mat))
        b.append(Box((lo, y0, lo), (hi, y1, hi), mat, rot=('y', 45, (24, 0, 24))))
    octa(0, 6, 7.5, steel)
    octa(6, 10, 9, dark)
    octa(10, 42, 10, seams(olive))
    octa(42, 46, 10.6, dark)
    for y0 in range(46, 142, 16):
        octa(y0, y0 + 16, 10, body)
    octa(142, 146, 10.6, dark)
    octa(146, 168, 10, seams(olive))
    octa(168, 172, 10.4, red)
    octa(172, 184, 9.6, seams(white))
    octa(184, 194, 8.8, seams(white))
    octa(194, 203, 7.6, seams(white))
    octa(203, 211, 6.2, dark)
    octa(211, 218, 4.6, dark)
    octa(218, 224, 3.0, dark)
    octa(224, 228, 1.5, steel)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if dx:
            lo, hi = ((34, 10, 23.2), (46, 36, 24.8)) if dx > 0 else ((2, 10, 23.2), (14, 36, 24.8))
            tip_lo, tip_hi = ((34, 36, 23.2), (41, 42, 24.8)) if dx > 0 else ((7, 36, 23.2), (14, 42, 24.8))
        else:
            lo, hi = ((23.2, 10, 34), (24.8, 36, 46)) if dz > 0 else ((23.2, 10, 2), (24.8, 36, 14))
            tip_lo, tip_hi = ((23.2, 36, 34), (24.8, 42, 41)) if dz > 0 else ((23.2, 36, 7), (24.8, 42, 14))
        b.append(Box(lo, hi, olive))
        b.append(Box(tip_lo, tip_hi, olive))
    for y in (60, 100):
        b.append(Box((22, y, 13.2), (26, y + 10, 14), dark))
    return b


NEW = {'industrial_pipe': pipe, 'pipe_joint': pipe_joint, 'emergency_lamp': emergency_lamp, 'wall_light': wall_light,
       'level_sign_1': lambda: level_sign(1), 'level_sign_2': lambda: level_sign(2), 'level_sign_3': lambda: level_sign(3),
       'broken_control_panel': broken_control_panel}
CUBES = ['metal_panel', 'rusted_panel', 'metal_grate', 'blast_door', 'reactor_casing', 'vent_duct']
NAMES = {'industrial_pipe': ('Industrial Pipe', 'Endüstriyel Boru'), 'pipe_joint': ('Pipe Joint', 'Boru Bağlantısı'),
         'emergency_lamp': ('Emergency Lamp', 'Acil Durum Lambası'), 'wall_light': ('Industrial Wall Light', 'Endüstriyel Duvar Lambası'),
         'level_sign_1': ('Level 1 Sign', 'Kat 1 Tabelası'), 'level_sign_2': ('Level 2 Sign', 'Kat 2 Tabelası'), 'level_sign_3': ('Level 3 Sign', 'Kat 3 Tabelası'),
         'broken_control_panel': ('Broken Control Panel', 'Bozuk Kontrol Paneli'), 'metal_panel': ('Industrial Metal Panel', 'Endüstriyel Metal Panel'),
         'rusted_panel': ('Worn Metal Panel', 'Aşınmış Metal Panel'), 'metal_grate': ('Metal Floor Grate', 'Metal Zemin Izgarası'),
         'blast_door': ('Quarantine Door Plating', 'Karantina Kapısı Plakası'), 'reactor_casing': ('Reactor Casing', 'Reaktör Gövdesi'),
         'vent_duct': ('Ventilation Duct', 'Havalandırma Kanalı')}


def grain(seed, amount):
    r = np.random.RandomState(seed)
    return (r.rand(16, 16) - 0.5) * 2 * amount


def to_img(a, alpha=None):
    a = np.clip(a, 0, 255).astype(np.uint8)
    if alpha is None:
        return Image.fromarray(a, 'RGB')
    return Image.fromarray(np.dstack([a, alpha.astype(np.uint8)]), 'RGBA')


def plate(base, seed, rust=0.0, split=True):
    a = np.ones((16, 16, 3)) * np.array(base, dtype=float)
    a += grain(seed, 7)[..., None]
    yy, xx = np.mgrid[0:16, 0:16]
    a[0, :] += 16
    a[:, 0] += 10
    a[15, :] -= 26
    a[:, 15] -= 20
    if split:
        a[7, 1:15] -= 22
        a[8, 1:15] += 9
    for y, x in ((2, 2), (2, 13), (13, 2), (13, 13)) + (((5, 2), (5, 13), (10, 2), (10, 13)) if split else ()):
        a[y, x] += 26
        a[y + 1, x] -= 18
    if rust:
        r = np.random.RandomState(seed + 5)
        field = r.rand(16, 16)
        for _ in range(2):
            field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
        mask = field > np.quantile(field, 1 - rust)
        a[mask] = a[mask] * 0.35 + np.array((124, 70, 40)) * 0.65 + grain(seed + 9, 10)[..., None][mask]
        drip = mask & (r.rand(16, 16) < 0.5)
        for y, x in zip(*np.where(drip)):
            for k in range(1, 4):
                if y + k < 15:
                    a[y + k, x] = a[y + k, x] * 0.7 + np.array((104, 60, 38)) * 0.3
    return a


def cubes():
    tdir = os.path.join(ASSETS, 'textures/block')
    yy, xx = np.mgrid[0:16, 0:16]
    to_img(plate((104, 110, 116), 7201)).save(os.path.join(tdir, 'metal_panel.png'))
    to_img(plate((98, 100, 100), 7202, rust=0.3)).save(os.path.join(tdir, 'rusted_panel.png'))
    g = np.ones((16, 16, 3)) * np.array((86, 90, 94.0)) + grain(7203, 6)[..., None]
    alpha = np.full((16, 16), 255)
    hole = (xx % 4 >= 1) & (xx % 4 <= 2) & (yy % 4 >= 1) & (yy % 4 <= 2) & (xx > 0) & (xx < 15) & (yy > 0) & (yy < 15)
    alpha[hole] = 0
    g[(yy % 4 == 3) & ~hole] -= 16
    g[(yy % 4 == 0) & ~hole] += 12
    g[0, :] += 14
    g[15, :] -= 20
    to_img(g, alpha).save(os.path.join(tdir, 'metal_grate.png'))
    d = plate((72, 76, 80), 7204, split=False)
    for y in range(11, 15):
        for x in range(1, 15):
            d[y, x] = np.array((214, 180, 40) if ((x + y) // 3) % 2 == 0 else (30, 30, 32)) + grain(7205, 6)[y, x]
    d[3:5, 3:13] -= 20
    d[5, 3:13] += 12
    d[7, 6:10] = (150, 44, 36)
    to_img(d).save(os.path.join(tdir, 'blast_door.png'))
    to_img(plate((60, 64, 68), 7206, split=False)).save(os.path.join(tdir, 'blast_door_top.png'))
    r = plate((48, 54, 52), 7207, split=False)
    for x in (4, 7, 10):
        r[4:12, x] = np.array((96, 232, 84)) + grain(7208, 14)[4:12, x][..., None]
        r[3, x] = (150, 250, 140)
        r[4:12, x + 1] -= 14
    to_img(r).save(os.path.join(tdir, 'reactor_casing.png'))
    to_img(plate((44, 48, 48), 7209, split=False)).save(os.path.join(tdir, 'reactor_casing_top.png'))
    v = plate((112, 116, 118), 7210, split=False)
    for y in range(3, 13, 2):
        v[y, 2:14] = np.array((40, 42, 44)) + grain(7211, 5)[y, 2:14][..., None]
        v[y + 1, 2:14] = np.array((132, 136, 138)) + grain(7212, 5)[y + 1, 2:14][..., None]
    to_img(v).save(os.path.join(tdir, 'vent_duct.png'))
    m = plate((92, 96, 98), 7213, split=False)
    m[(xx + yy) % 3 == 0] -= 30
    m[0, :] += 20
    m[15, :] -= 10
    to_img(m).save(os.path.join(tdir, 'vent_duct_top.png'))
    models = os.path.join(ASSETS, 'models/block')
    states = os.path.join(ASSETS, 'blockstates')
    for name in ('metal_panel', 'rusted_panel'):
        write(os.path.join(models, name + '.json'), {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'deadmeridian:block/' + name}})
    write(os.path.join(models, 'metal_grate.json'), {'parent': 'minecraft:block/cube_all', 'render_type': 'minecraft:cutout', 'textures': {'all': 'deadmeridian:block/metal_grate'}})
    for name in ('blast_door', 'reactor_casing', 'vent_duct'):
        write(os.path.join(models, name + '.json'), {'parent': 'minecraft:block/cube_column', 'textures': {'side': 'deadmeridian:block/' + name, 'end': 'deadmeridian:block/%s_top' % name}})
    for name in CUBES:
        write(os.path.join(states, name + '.json'), {'variants': {'': {'model': 'deadmeridian:block/' + name}}})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name})


def shaped():
    for name, fn in NEW.items():
        D.MODELS[name] = (fn, 'solid', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        if name == 'industrial_pipe':
            states = {'variants': {'axis=y': {'model': model}, 'axis=z': {'model': model, 'x': 90}, 'axis=x': {'model': model, 'x': 90, 'y': 90}}}
        else:
            states = {'variants': D.horizontal_variants(model)}
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), states)
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})
    D.multipart('missile', missile(), SD.MISSILE_CELLS, (3, 15, 3))


def data():
    for name in list(NEW) + CUBES:
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    tag = os.path.join(DATA, 'minecraft/tags/block/mineable/pickaxe.json')
    t = json.load(open(tag))
    for name in list(NEW) + CUBES:
        if 'deadmeridian:' + name not in t['values']:
            t['values'].append('deadmeridian:' + name)
    json.dump(t, open(tag, 'w'), indent=2)
    for lang, k in (('en_us', 0), ('tr_tr', 1)):
        path = os.path.join(ASSETS, 'lang', lang + '.json')
        d = json.load(open(path, encoding='utf-8'))
        for name, pair in NAMES.items():
            d['block.deadmeridian.' + name] = pair[k]
        json.dump(d, open(path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


if __name__ == '__main__':
    cubes()
    shaped()
    data()
