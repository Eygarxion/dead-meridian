import json
import os
import sys

import numpy as np
from PIL import Image

import mats as M
from core import Box, rasterize, rx, ry, texel_quads
from itembuild import ROOT, build

ASSETS = os.path.join(ROOT, 'res/assets/deadmeridian')
DATA = os.path.join(ROOT, 'res/data')
PREV = os.path.join(ROOT, 'build/preview')
C = M.C


def by_y(stops):
    def m(f):
        y = f.pos[..., 1]
        out = None
        for lo, hi, mat in stops:
            c = np.asarray(mat(f), dtype=float)[..., :3]
            mask = ((y >= lo) & (y < hi))[..., None]
            out = np.where(mask, c, 0 if out is None else out)
        return out
    return m


def traffic_cone():
    orange = M.decal(M.solid((226, 104, 28), 0.05, cell=2.0, seed=801), lambda f, c: M.shade_where(c, f.pos[..., 1] < 3.0, 0.85))
    white = M.reflective(802)
    base = M.rubber((32, 32, 34), seed=803)
    cone = by_y([(-1, 5.0, orange), (5.0, 7.0, white), (7.0, 9.6, orange), (9.6, 11.2, white), (11.2, 20, orange)])
    b = [Box((1.5, 0, 1.5), (14.5, 1, 14.5), base)]
    widths = [8.0, 7.2, 6.4, 5.6, 4.8, 4.0, 3.2, 2.4]
    y = 1.0
    for w in widths:
        h = 13.0 / len(widths)
        b.append(Box((8 - w / 2, y, 8 - w / 2), (8 + w / 2, y + h, 8 + w / 2), cone))
        y += h
    b.append(Box((7.0, 14.0, 7.0), (9.0, 14.4, 9.0), orange))
    return b


def sandbag():
    def burlap(seed):
        base = M.fabric((172, 150, 106), seed=seed, weave=0.09, wrinkle=0.14)

        def fn(f, c):
            c = M.shade_where(c, f.edge == 0, 0.82)
            c = M.shade_where(c, (f.i % 2 == 0) & (f.j % 2 == 1), 0.94)
            return c
        return M.decal(base, fn)
    b = []
    rows = [(0.0, 5.0, 2.0, 14.0, [(0, 8), (8, 16)]), (5.0, 9.6, 2.5, 13.5, [(0, 4), (4, 12), (12, 16)]), (9.6, 14.0, 3.0, 13.0, [(0, 8), (8, 16)])]
    k = 0
    for y0, y1, z0, z1, bags in rows:
        for x0, x1 in bags:
            mat = burlap(810 + k)
            k += 1
            b.append(Box((x0 + 0.25, y0, z0 + 0.7), (x1 - 0.25, y1 - 0.5, z1 - 0.7), mat))
            b.append(Box((x0 + 0.9, y0 + 0.45, z0), (x1 - 0.9, y1 - 0.9, z1), mat))
            b.append(Box((x0 + 1.2, y0 + 0.2, z0 + 1.4), (x1 - 1.2, y1, z1 - 1.4), mat))
    return b


def concrete_barrier():
    concrete = M.decal(M.solid((168, 166, 160), 0.08, cell=1.6, seed=820), lambda f, c: stains(f, c))

    def hazard(f, c):
        if f.name in ('north', 'south'):
            y = f.pos[..., 1]
            band = (y > 10.5) & (y < 13.0)
            stripe = ((np.floor((f.pos[..., 0] + y) / 2.0)) % 2 == 0)
            c = M.paint_where(c, band & stripe, (214, 172, 36))
            c = M.paint_where(c, band & ~stripe, (36, 36, 36))
            slot = (y < 2.4) & (np.abs(f.pos[..., 0] - 8) < 2.5)
            c = M.paint_where(c, slot, (40, 40, 40))
        return c
    top = M.decal(concrete, hazard)
    return [
        Box((0, 0, 2), (16, 4, 14), M.decal(concrete, hazard)),
        Box((0, 4, 3.5), (16, 8, 12.5), concrete),
        Box((0, 8, 5), (16, 15, 11), top),
    ]


def stains(f, c):
    n = M.fbm3(f.pos, 2.5, 821)
    c = M.shade_where(c, n > 0.66, 0.86)
    drip = (M.fbm3(f.pos * np.array([1.0, 0.15, 1.0]), 1.0, 822) > 0.7) & f.side
    return M.shade_where(c, drip, 0.9)


def spiked_barrel():
    paint = M.rust_over(M.painted((122, 38, 30), under=M.steel((100, 96, 90), seed=830), chip=0.12, seed=831), 0.35, seed=832)
    rib = M.rust_over(M.steel((110, 100, 92), seed=833), 0.45, seed=834)
    lid = M.decal(M.rust_over(M.steel((90, 86, 82), seed=835), 0.4, seed=836), lambda f, c: M.paint_where(c, (f.name == 'up') & (np.hypot(f.pos[..., 0] - 11, f.pos[..., 2] - 5) < 1.2), (30, 28, 26)))

    def spike_mat(f):
        base = np.asarray(M.rust_over(M.steel((84, 86, 88), seed=837), 0.4, seed=838)(f), dtype=float)[..., :3]
        return base
    b = [Box((2, 0, 1), (14, 15, 15), paint), Box((1, 0, 2), (15, 15, 14), paint)]
    for y in (3.6, 10.6):
        b += [Box((1.6, y, 0.5), (14.4, y + 1, 15.5), rib), Box((0.5, y, 1.6), (15.5, y + 1, 14.4), rib)]
    b.append(Box((2.5, 15, 2.5), (13.5, 15.4, 13.5), lid))
    spikes = [
        ('x', -22.5, (5.0, 7.0, 1.0), (4.5, 6.5, -5.5), (5.5, 7.5, 1.0)),
        ('x', -22.5, (11.0, 12.5, 1.0), (10.5, 12.0, -4.5), (11.5, 13.0, 1.0)),
        ('x', 22.5, (6.0, 12.0, 15.0), (5.5, 11.5, 15.0), (6.5, 12.5, 21.0)),
        ('x', 22.5, (11.0, 6.0, 15.0), (10.5, 5.5, 15.0), (11.5, 6.5, 21.5)),
        ('z', 22.5, (1.0, 8.0, 5.0), (-5.5, 7.5, 4.5), (1.0, 8.5, 5.5)),
        ('z', 22.5, (1.0, 13.0, 11.0), (-4.5, 12.5, 10.5), (1.0, 13.5, 11.5)),
        ('z', -22.5, (15.0, 7.0, 10.0), (15.0, 6.5, 9.5), (21.5, 7.5, 10.5)),
        ('z', -22.5, (15.0, 12.0, 5.0), (15.0, 11.5, 4.5), (21.0, 12.5, 5.5)),
    ]
    for axis, angle, origin, lo, hi in spikes:
        b.append(Box(lo, hi, spike_tip(axis, lo, hi), rot=(axis, angle, origin)))
    for x, z, h in ((5, 5, 5.5), (10.5, 4.5, 6.5), (6, 10.5, 6.0), (11, 11, 5.0)):
        b.append(Box((x - 0.5, 15.4, z - 0.5), (x + 0.5, 15.4 + h, z + 0.5), spike_tip('y', (x, 15.4, z), (x, 15.4 + h, z))))
    return b


def spike_tip(axis, lo, hi):
    base = M.rust_over(M.steel((84, 86, 88), seed=839), 0.45, seed=840)
    k = {'x': 2, 'z': 0, 'y': 1}[axis]
    lo_v, hi_v = lo[k], hi[k]
    far = lo_v if abs(lo_v - 8) > abs(hi_v - 8) else hi_v

    def m(f):
        c = np.asarray(base(f), dtype=float)[..., :3]
        t = np.clip(1 - np.abs(f.pos[..., k] - far) / 2.0, 0, 1)
        return c * (1 - t[..., None]) + C((190, 192, 196)) * t[..., None]
    return m


def bear_trap(armed):
    iron = M.rust_over(M.steel((96, 98, 100), seed=850, dark=True), 0.3, seed=851)
    teeth = M.steel((176, 178, 182), seed=852)
    spring = M.steel((70, 72, 76), seed=853, dark=True)
    b = [Box((3, 0, 7.2), (13, 0.6, 8.8), iron), Box((7.2, 0, 3), (8.8, 0.6, 13), iron)]
    b.append(Box((5.6, 0.6, 5.6), (10.4, 1.1, 10.4), M.decal(iron, lambda f, c: M.shade_where(c, (f.name == 'up') & (f.edge == 0), 1.25))))
    b.append(Box((0.2, 0, 7.0), (2.8, 1.0, 9.0), spring))
    b.append(Box((13.2, 0, 7.0), (15.8, 1.0, 9.0), spring))
    b.append(Box((7.4, 0, 13.0), (8.6, 0.8, 15.5), spring))
    if armed:
        for x0, x1 in ((1.4, 2.6), (13.4, 14.6)):
            b.append(Box((x0, 0, 2.0), (x1, 1.0, 14.0), iron))
        b.append(Box((2.6, 0, 2.0), (13.4, 1.0, 3.2), iron))
        b.append(Box((2.6, 0, 12.8), (13.4, 1.0, 14.0), iron))
        for z in np.arange(3.6, 12.6, 1.6):
            b.append(Box((2.6, 0.2, z), (3.4, 2.0, z + 0.6), teeth))
            b.append(Box((12.6, 0.2, z), (13.4, 2.0, z + 0.6), teeth))
        for x in np.arange(4.0, 12.4, 1.6):
            b.append(Box((x, 0.2, 3.2), (x + 0.6, 2.0, 4.0), teeth))
            b.append(Box((x, 0.2, 12.0), (x + 0.6, 2.0, 12.8), teeth))
    else:
        for x0, x1 in ((7.0, 7.9), (8.1, 9.0)):
            b.append(Box((x0, 0, 2.0), (x1, 7.0, 3.0), iron))
            b.append(Box((x0, 0, 13.0), (x1, 7.0, 14.0), iron))
            b.append(Box((x0, 6.0, 3.0), (x1, 7.0, 13.0), iron))
        for z in np.arange(3.4, 12.6, 1.2):
            b.append(Box((7.4, 4.6, z), (8.6, 6.0, z + 0.6), teeth))
    return b


def barricade():
    def plank(seed, light):
        wood = M.wood(light, tuple(int(v * 0.72) for v in light), axis=0, seed=seed, ring=1.6)

        def fn(f, c):
            weather = M.fbm3(f.pos, 2.0, seed + 5)
            c = M.paint_where(c, weather > 0.62, (120, 116, 106), 0.35)
            if f.name == 'north':
                for nx in (2.75, 13.25):
                    c = M.paint_where(c, (np.abs(f.pos[..., 0] - nx) < 0.5) & (np.abs(f.pos[..., 1] - np.round(f.pos[..., 1] / 5.5) * 5.5 - 2.5) < 0.5), (46, 44, 42))
            return c
        return M.decal(wood, fn)
    b = []
    b.append(Box((2.0, 0, 15.0), (3.5, 16, 16.0), plank(860, (120, 92, 62))))
    b.append(Box((12.5, 0, 15.0), (14.0, 16, 16.0), plank(861, (120, 92, 62))))
    for k, (y0, y1, x0, x1) in enumerate(((0.5, 4.5, 0.0, 16.0), (6.0, 10.0, 0.3, 15.7), (11.5, 15.5, 0.0, 16.0))):
        b.append(Box((x0, y0, 13.0), (x1, y1, 15.0), plank(862 + k, (150 - k * 8, 112 - k * 5, 72))))
    b.append(Box((-0.6, 6.6, 12.2), (16.6, 9.4, 13.0), plank(866, (138, 104, 68)), rot=('z', 45, (8, 8, 12.6))))
    return b


def coil_ring(seed):
    def m(f):
        H, W = f.pos.shape[:2]
        jj, ii = np.mgrid[0:H, 0:W]
        cx, cy = (W - 1) / 2, (H - 1) / 2
        d = np.hypot(ii - cx, jj - cy)
        R = min(W, H) / 2 - 1.6
        ring = np.abs(d - R) < 0.75
        ang = np.arctan2(jj - cy, ii - cx)
        barb = (np.abs(d - R) < 2.4) & (np.cos(ang * 9) > 0.96)
        base = np.asarray(M.rust_over(M.steel((150, 152, 156), seed=seed), 0.3, seed=seed + 1)(f), dtype=float)[..., :3]
        c = np.concatenate([base, np.zeros((H, W, 1))], axis=-1)
        c[..., 3] = np.where(ring | barb, 255, 0)
        c[..., :3] = np.where(barb[..., None] & ~ring[..., None], base * 1.15, base)
        return c
    return m


def barbed_wire():
    wire = M.rust_over(M.steel((150, 152, 156), seed=870), 0.25, seed=871)
    b = []
    cy, cz, r = 7.0, 8.0, 7.0
    for k, x in enumerate((1.5, 4.1, 6.7, 9.3, 11.9, 14.5)):
        angle = 22.5 if k % 2 == 0 else -22.5
        b.append(Box((x, cy - r, cz - r), (x, cy + r, cz + r), coil_ring(873 + k), rot=('y', angle, (x, cy, cz))))
    b.append(Box((0, 0.2, cz - 0.2), (16, 0.6, cz + 0.2), wire))
    return b


BLOCKS = {
    'traffic_cone': (traffic_cone, 'solid'),
    'sandbag': (sandbag, 'solid'),
    'concrete_barrier': (concrete_barrier, 'solid'),
    'spiked_barrel': (spiked_barrel, 'cutout'),
    'bear_trap': (lambda: bear_trap(True), 'cutout'),
    'bear_trap_closed': (lambda: bear_trap(False), 'cutout'),
    'wooden_barricade': (barricade, 'solid'),
    'barbed_wire': (barbed_wire, 'cutout'),
}

HORIZONTAL = {'north': 0, 'east': 90, 'south': 180, 'west': 270}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, 'w'), indent=2)


def build_block(name):
    fn, render = BLOCKS[name]
    boxes = fn()
    extra = {'parent': 'minecraft:block/block', 'ambientocclusion': False}
    if render != 'solid':
        extra['render_type'] = 'minecraft:' + render
    model, faces, size = build(name, boxes, None, model_dir=os.path.join(ASSETS, 'models/block'),
                               tex_dir=os.path.join(ASSETS, 'textures/block'), tex_ref='deadmeridian:block/' + name,
                               display=False, extra=extra, density=2 if name == 'barbed_wire' else 1)
    preview(name, faces)


def blockstates():
    for name in ('traffic_cone', 'sandbag', 'concrete_barrier', 'spiked_barrel', 'barbed_wire'):
        write(os.path.join(ASSETS, 'blockstates', name + '.json'),
              {'variants': {'facing=%s' % d: dict({'model': 'deadmeridian:block/' + name}, **({'y': r} if r else {})) for d, r in HORIZONTAL.items()}})
    variants = {}
    for d, r in HORIZONTAL.items():
        for armed in ('true', 'false'):
            v = {'model': 'deadmeridian:block/bear_trap' + ('' if armed == 'true' else '_closed')}
            if r:
                v['y'] = r
            variants['armed=%s,facing=%s' % (armed, d)] = v
    write(os.path.join(ASSETS, 'blockstates/bear_trap.json'), {'variants': variants})
    variants = {'facing=%s' % d: dict({'model': 'deadmeridian:block/wooden_barricade'}, **({'y': r} if r else {})) for d, r in HORIZONTAL.items()}
    variants['facing=up'] = {'model': 'deadmeridian:block/wooden_barricade', 'x': 270}
    variants['facing=down'] = {'model': 'deadmeridian:block/wooden_barricade', 'x': 90}
    write(os.path.join(ASSETS, 'blockstates/wooden_barricade.json'), {'variants': variants})
    names = ['traffic_cone', 'sandbag', 'concrete_barrier', 'spiked_barrel', 'bear_trap', 'wooden_barricade', 'barbed_wire']
    for name in names:
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name})
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {
            'type': 'minecraft:block',
            'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}],
        })
    tools = {'pickaxe': ['barbed_wire', 'bear_trap', 'spiked_barrel', 'concrete_barrier'], 'axe': ['wooden_barricade'], 'shovel': ['sandbag']}
    for tool, items in tools.items():
        write(os.path.join(DATA, 'minecraft/tags/block/mineable', tool + '.json'), {'replace': False, 'values': ['deadmeridian:' + n for n in items]})
    write(os.path.join(DATA, 'deadmeridian/tags/block/zombie_breakable.json'), {'replace': False, 'values': [
        '#minecraft:wooden_doors', '#minecraft:wooden_trapdoors', '#minecraft:fence_gates',
        {'id': '#c:glass_blocks', 'required': False}, {'id': '#c:glass_panes', 'required': False}]})
    for name, msg in (('barbed_wire', 'barbed_wire'), ('bear_trap', 'bear_trap'), ('spiked_barrel', 'spiked_barrel')):
        write(os.path.join(DATA, 'deadmeridian/damage_type', name + '.json'), {'message_id': 'deadmeridian.' + msg, 'exhaustion': 0.1, 'scaling': 'when_caused_by_living_non_player'})


def preview(name, faces):
    tiles = []
    for yaw, pitch in ((-35, 25), (145, 20), (0, 0)):
        def tf(p, yaw=yaw, pitch=pitch):
            return (rx(pitch) @ ry(yaw) @ (p - 8).T).T
        tiles.append(rasterize(texel_quads(faces), tf, (300, 300), 12.0, center=np.array([0.0, 0.0])))
    sheet = Image.new('RGB', (910, 300), (30, 32, 36))
    for k, t in enumerate(tiles):
        sheet.paste(t, (k * 305, 0))
    os.makedirs(PREV, exist_ok=True)
    sheet.save(os.path.join(PREV, 'block_' + name + '.png'))


if __name__ == '__main__':
    for n in sys.argv[1:] or BLOCKS:
        build_block(n)
        print(n)
    blockstates()
