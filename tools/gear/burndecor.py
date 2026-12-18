import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import mats as M
import decor as D
import structdecor as SD
import nucleardecor as ND
from core import Box
from blocks import ASSETS, DATA, write

glow = SD.glow
uvn = SD.uvn
grain = ND.grain
to_img = ND.to_img
CUBES = ['corrugated_panel', 'sooty_concrete', 'ash_block', 'scrap_bale', 'hazard_block']
COLUMNS = {'scrap_bale'}
NAMES = {'corrugated_panel': ('Corrugated Rusty Panel', 'Oluklu Paslı Panel'), 'sooty_concrete': ('Sooty Concrete', 'İsli Beton'),
         'ash_block': ('Ash Block', 'Kül Bloğu'), 'scrap_bale': ('Scrap Bale', 'Hurda Balyası'), 'hazard_block': ('Hazard Stripe Block', 'Uyarı Şeritli Blok'),
         'conveyor_belt': ('Conveyor Belt', 'Taşıma Bandı'), 'crane_hook': ('Crane Hook', 'Vinç Kancası'), 'industrial_fan': ('Industrial Fan', 'Endüstriyel Fan'),
         'hazard_sign': ('Hazard Sign', 'Tehlike Tabelası')}


def blotch(seed, level):
    r = np.random.RandomState(seed)
    field = r.rand(16, 16)
    for _ in range(3):
        field = (field + np.roll(field, 1, 0) + np.roll(field, -1, 0) + np.roll(field, 1, 1) + np.roll(field, -1, 1)) / 5
    return field > np.quantile(field, 1 - level)


def cubes():
    tdir = os.path.join(ASSETS, 'textures/block')
    yy, xx = np.mgrid[0:16, 0:16]
    c = np.ones((16, 16, 3)) * np.array((122, 104, 92.0)) + grain(8101, 7)[..., None]
    rib = xx % 4
    c[rib == 0] += 20
    c[rib == 1] += 6
    c[rib == 2] -= 16
    c[rib == 3] -= 30
    rust = blotch(8102, 0.42)
    c[rust] = c[rust] * 0.4 + np.array((133, 75, 50)) * 0.6 + grain(8103, 9)[..., None][rust]
    deep = blotch(8104, 0.14)
    c[deep] = c[deep] * 0.5 + np.array((92, 48, 30)) * 0.5
    c[0, :] -= 14
    c[15, :] -= 22
    for x in (1, 9):
        c[3, x] += 30
        c[12, x] += 30
    to_img(c).save(os.path.join(tdir, 'corrugated_panel.png'))
    s = np.ones((16, 16, 3)) * np.array((119, 115, 107.0)) + grain(8111, 6)[..., None]
    soot = blotch(8112, 0.55)
    s[soot] = s[soot] * 0.45 + np.array((48, 45, 43)) * 0.55
    heavy = blotch(8113, 0.2)
    s[heavy] = s[heavy] * 0.5 + np.array((34, 32, 31)) * 0.5
    s[7, :] -= 8
    s[:, 0] -= 10
    for x in (3, 11):
        for y in range(2, 9):
            s[y, x] -= 8 - y
    to_img(s).save(os.path.join(tdir, 'sooty_concrete.png'))
    a = np.ones((16, 16, 3)) * np.array((174, 167, 154.0)) + grain(8121, 9)[..., None]
    r = np.random.RandomState(8122)
    for _ in range(26):
        y, x = r.randint(0, 16, 2)
        a[y, x] = np.array((96, 92, 88)) if r.rand() < 0.6 else np.array((214, 208, 198))
    dark = blotch(8123, 0.25)
    a[dark] -= 18
    to_img(a).save(os.path.join(tdir, 'ash_block.png'))
    tones = [(133, 75, 50), (98, 104, 108), (86, 89, 67), (182, 94, 48), (70, 74, 80), (150, 150, 146), (60, 84, 120), (120, 44, 38)]
    for name, seed in (('scrap_bale', 8131), ('scrap_bale_top', 8141)):
        r = np.random.RandomState(seed)
        b = np.zeros((16, 16, 3))
        y = 0
        while y < 16:
            h = r.randint(1, 4)
            x = 0
            while x < 16:
                w = r.randint(2, 6)
                b[y:y + h, x:x + w] = np.array(tones[r.randint(len(tones))]) * r.uniform(0.75, 1.05)
                b[min(15, y + h - 1), x:x + w] *= 0.72
                x += w
            y += h
        b += grain(seed + 1, 8)[..., None]
        if name == 'scrap_bale':
            for x in (4, 11):
                b[:, x] = np.array((40, 40, 42)) + grain(seed + 2, 5)[:, x][..., None]
                b[:, x + 1] *= 0.8
        b[0, :] *= 0.8
        b[15, :] *= 0.7
        to_img(b).save(os.path.join(tdir, name + '.png'))
    h = np.zeros((16, 16, 3))
    stripe = ((xx + yy) // 4) % 2 == 0
    h[stripe] = (214, 176, 38)
    h[~stripe] = (34, 34, 36)
    h += grain(8151, 8)[..., None]
    worn = blotch(8152, 0.22)
    h[worn] = h[worn] * 0.55 + np.array((110, 104, 96)) * 0.45
    h[0, :] += 12
    h[15, :] -= 22
    to_img(h).save(os.path.join(tdir, 'hazard_block.png'))
    models = os.path.join(ASSETS, 'models/block')
    for name in CUBES:
        if name in COLUMNS:
            model = {'parent': 'minecraft:block/cube_column', 'textures': {'side': 'deadmeridian:block/' + name, 'end': 'deadmeridian:block/%s_top' % name}}
        else:
            model = {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'deadmeridian:block/' + name}}
        write(os.path.join(models, name + '.json'), model)
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': {'': {'model': 'deadmeridian:block/' + name}}})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name})


def conveyor_belt():
    frame = M.rust_over(M.painted((182, 94, 48), chip=0.22, seed=8201), 0.3, seed=8202)
    leg = M.steel((84, 88, 92), seed=8203, dark=True)

    def tread(f, c):
        if f.name != 'up':
            return c
        u, v = uvn(f)
        return M.shade_where(c, np.floor(v * 8) % 2 == 0, 0.8)
    belt = M.decal(M.rubber((38, 38, 40), seed=8204), tread)
    roller = M.steel((120, 124, 128), seed=8205)
    b = [Box((2, 8.5, 0), (14, 10, 16), belt), Box((0.5, 6.5, 0), (2, 11, 16), frame), Box((14, 6.5, 0), (15.5, 11, 16), frame)]
    for z in (2, 8, 14):
        b.append(Box((2, 7, z - 1), (14, 8.5, z + 1), roller))
    for x in (1, 13.5):
        for z in (1.5, 13):
            b.append(Box((x, 0, z), (x + 1.5, 6.5, z + 1.5), leg))
    b.append(Box((1.5, 2.5, 7.25), (14.5, 4, 8.75), leg))
    return b


def crane_hook():
    steel = M.steel((92, 96, 100), seed=8211, dark=True)
    block = M.rust_over(M.painted((214, 176, 38), chip=0.25, seed=8212), 0.3, seed=8213)
    hook = M.rust_over(M.steel((110, 112, 114), seed=8214), 0.35, seed=8215)
    return [Box((7, 12, 7), (9, 16, 9), steel), Box((4, 7, 5.5), (12, 12, 10.5), block), Box((5, 8.5, 5), (11, 10.5, 11), steel),
            Box((7, 4, 7), (9, 7, 9), hook), Box((7, 1, 7), (9, 4, 9), hook), Box((4, 0, 7), (9, 2, 9), hook), Box((3, 0, 7), (5, 5, 9), hook)]


def industrial_fan():
    frame = M.rust_over(M.painted((98, 104, 100), chip=0.2, seed=8221), 0.3, seed=8222)
    dark = M.solid((22, 22, 24), 0.04, seed=8223)
    blade = M.steel((128, 130, 132), seed=8224)
    hub = M.painted((182, 94, 48), chip=0.3, seed=8225)
    b = [Box((1, 1, 15), (15, 15, 16), dark), Box((1, 1, 12.5), (15, 3, 15), frame), Box((1, 13, 12.5), (15, 15, 15), frame),
         Box((1, 3, 12.5), (3, 13, 15), frame), Box((13, 3, 12.5), (15, 13, 15), frame), Box((6.5, 6.5, 12.6), (9.5, 9.5, 14.6), hub)]
    b.append(Box((7, 3.4, 13.4), (9, 12.6, 14), blade, rot=('z', 22.5, (8, 8, 13.7))))
    b.append(Box((3.4, 7, 13.4), (12.6, 9, 14), blade, rot=('z', 22.5, (8, 8, 13.7))))
    for y in (5, 8, 11):
        b.append(Box((3, y - 0.2, 12.5), (13, y + 0.2, 12.9), frame))
    return b


def hazard_sign():
    def face(f, c):
        if f.name != 'north':
            return c
        u, v = uvn(f)
        c = M.paint_where(c, (v < 0.14) | (v > 0.86) | (u < 0.1) | (u > 0.9), (34, 34, 36))
        tri = (v > 0.26) & (v < 0.74) & (np.abs(u - 0.5) < (v - 0.24) * 0.62)
        c = M.paint_where(c, tri, (34, 34, 36))
        mark = (np.abs(u - 0.5) < 0.045) & (v > 0.4) & (v < 0.6) | (np.abs(u - 0.5) < 0.045) & (v > 0.64) & (v < 0.7)
        return M.paint_where(c, mark, (214, 176, 38))
    return [Box((2, 3, 15.2), (14, 14, 16), M.decal(M.rust_over(M.painted((214, 176, 38), chip=0.16, seed=8231), 0.16, seed=8232), face))]


NEW = {'conveyor_belt': conveyor_belt, 'crane_hook': crane_hook, 'industrial_fan': industrial_fan, 'hazard_sign': hazard_sign}


def shaped():
    for name, fn in NEW.items():
        D.MODELS[name] = (fn, 'solid', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': D.horizontal_variants(model)})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})


def data():
    names = list(NEW) + CUBES
    for name in names:
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    tag = os.path.join(DATA, 'minecraft/tags/block/mineable/pickaxe.json')
    t = json.load(open(tag))
    for name in names:
        if name != 'ash_block' and 'deadmeridian:' + name not in t['values']:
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
