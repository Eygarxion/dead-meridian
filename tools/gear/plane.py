import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
import vehicles as V
from core import texel_quads
from vehicles import Kit, bake, chain, charred, chrome, fabric, glass, icon, paint, plain, scorch, split, write

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
OUT = os.path.join(ROOT, 'res/assets/deadmeridian')
ID = 'deadmeridian'
DIRS = (('north', 0), ('east', 90), ('south', 180), ('west', 270))


def stripe(f, c):
    if f.name in ('east', 'west'):
        y = f.pos[..., 1]
        mark = (y > 12) & (y < 15.5) | (y > 17) & (y < 18)
        c[..., :3] = V.np.where(mark[..., None], V.C((150, 44, 38)), c[..., :3])
    return c


def tip(f, c):
    x = f.pos[..., 0]
    c[..., :3] = V.np.where(((x < 14))[..., None], V.C((150, 44, 38)), c[..., :3])
    return c


def plane():
    k = Kit()
    white = (204, 202, 194)
    body = paint(white, 5101, rust=0.1, low=16, chip=0.03, decal=chain(stripe, scorch(5102, 0.3)))
    wing = paint(white, 5103, rust=0.1, low=6, chip=0.04, decal=chain(tip, scorch(5104, 0.25)))
    dark, metal, inner = charred(5105), chrome(5106, rust=0.5), plain((60, 60, 58), 5107, 0.15)
    seat = fabric((92, 70, 54), 5108, torn=0.3, blood=0.2)
    k.add((64, 5, 4), (80, 19, 18), dark)
    k.add((66, 7, 2), (78, 16, 4), metal)
    k.add((70, 9, 0), (74, 14, 2), metal)
    k.add((70.5, 12, 0.5), (73.5, 28, 1.5), dark, rot=('z', 22.5, (72, 12, 1)))
    k.add((70.5, 2, 0.5), (73.5, 12, 1.5), dark, rot=('x', -22.5, (72, 12, 1)))
    k.add((61, 3, 18), (83, 5, 70), body)
    k.add((61, 5, 18), (63, 16, 70), body)
    k.add((81, 5, 18), (83, 16, 34), body)
    k.add((81, 5, 48), (83, 16, 70), body)
    k.add((63, 5, 18), (81, 16, 20), body)
    k.add((63, 14, 18), (81, 16, 24), inner)
    k.add((63, 16, 22), (81, 28, 23), glass('shattered', 5109), rot=('x', -22.5, (72, 16, 22)))
    for x in (61, 81):
        k.add((x, 16, 46), (x + 2, 27, 70), body)
        k.add((x, 16, 32), (x + 2, 27, 34), body)
    k.add((61.5, 16, 34), (62.5, 26, 46), glass('cracked', 5110))
    k.add((61, 26, 26), (83, 28, 70), body)
    k.add((63, 5, 68), (81, 26, 70), inner)
    for x0 in (64, 73):
        k.add((x0, 5, 30), (x0 + 7, 10, 37), seat)
        k.add((x0, 10, 36), (x0 + 7, 21, 38), seat)
    k.add((64, 5, 52), (80, 10, 58), seat)
    k.add((64, 10, 57), (80, 19, 59), seat)
    k.add((64, 6, 70), (80, 25, 84), body)
    k.add((67, 9, 84), (77, 23, 104), body)
    k.add((69, 11, 104), (75, 21, 118), body)
    k.add((71, 20, 100), (73, 42, 116), paint((150, 44, 38), 5111, rust=0.15))
    k.add((71, 20, 92), (73, 30, 100), body)
    k.add((50, 17, 104), (69, 19, 116), body)
    k.add((75, 17, 104), (86, 19, 116), body)
    k.add((84, 10, 106), (98, 12, 116), body, rot=('z', -45, (86, 18, 111)))
    k.add((2, 28, 28), (83, 31, 50), wing)
    k.add((2, 28.5, 50), (44, 30, 56), wing)
    k.add((83, 28, 28), (100, 31, 50), wing)
    k.add((100, 28.5, 30), (106, 30, 42), dark)
    k.add((98, 29, 34), (112, 29.8, 36), metal, rot=('z', -22.5, (100, 29, 35)))
    k.add((30, 16, 38), (62, 17.5, 40), metal, rot=('z', -22.5, (62, 10, 39)))
    for x in (56, 85):
        k.add((x, 0, 40), (x + 3, 8, 48), V.tire(5112))
    k.add((58, 3, 43), (61, 5, 45), metal)
    k.add((83, 3, 43), (86, 5, 45), metal)
    return k.boxes


def wing():
    k = Kit()
    skin = paint((204, 202, 194), 5203, rust=0.12, low=2, chip=0.04, decal=chain(tip, scorch(5204, 0.3)))
    k.add((2, 1, 4), (70, 4, 26), skin)
    k.add((10, 1.5, 26), (50, 3, 31), skin)
    k.add((70, 1.5, 7), (76, 3.5, 20), charred(5205))
    k.add((68, 2, 12), (79, 2.8, 14), chrome(5206, 0.6), rot=('y', 22.5, (70, 2, 13)))
    return k.boxes


MODELS = {'plane_wreck': (plane, (7, 3, 8), (4, 0, 2), [(64, 3, 2, 80, 19, 18), (61, 3, 18, 83, 28, 70), (64, 6, 70, 80, 25, 84), (67, 9, 84, 77, 23, 118), (71, 20, 92, 73, 42, 116), (50, 17, 104, 86, 19, 116), (2, 28, 28, 104, 31, 50)]),
          'plane_wing': (wing, (5, 1, 2), (2, 0, 0), [(2, 0, 4, 72, 4, 28)])}


def run(name):
    fn, size, origin, shape = MODELS[name]
    V.ASSETS = os.path.join(ROOT, 'build/plane')
    elements, faces, tex = bake(name, fn())
    cells = split(elements, size)
    icon(name, texel_quads(faces), size)
    solid = set(cells)
    for x0, y0, z0, x1, y1, z1 in shape:
        for i in range(size[0]):
            for j in range(size[1]):
                for k in range(size[2]):
                    if x0 < i * 16 + 16 and x1 > i * 16 and y0 < j * 16 + 16 and y1 > j * 16 and z0 < k * 16 + 16 and z1 > k * 16:
                        solid.add((i, j, k))
    order = [origin] + sorted(c for c in solid if c != origin)
    for sub, dst in (('block/vehicle', 'block'), ('item/vehicle', 'item')):
        os.makedirs(os.path.join(OUT, 'textures', dst), exist_ok=True)
        shutil.copy(os.path.join(V.ASSETS, 'textures', sub, name + '.png'), os.path.join(OUT, 'textures', dst, name + '.png'))
    ref = '%s:block/%s' % (ID, name)
    variants = {}
    for p, c in enumerate(order):
        write(os.path.join(OUT, 'models/block', name, '%d.json' % p), {'parent': 'minecraft:block/block', 'ambientocclusion': False, 'render_type': 'minecraft:cutout', 'textures': {'0': ref, 'particle': ref}, 'elements': cells.get(c, [])})
        for d, r in DIRS:
            variants['facing=%s,part=%d' % (d, p)] = dict({'model': '%s:block/%s/%d' % (ID, name, p)}, **({'y': r} if r else {}))
    write(os.path.join(OUT, 'blockstates', name + '.json'), {'variants': variants})
    write(os.path.join(OUT, 'models/item', name + '.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': '%s:item/%s' % (ID, name)}})
    rel = [[c[i] - origin[i] for i in range(3)] for c in order]
    boxes = [[b[0] - origin[0] * 16, b[1] - origin[1] * 16, b[2] - origin[2] * 16, b[3] - origin[0] * 16, b[4] - origin[1] * 16, b[5] - origin[2] * 16] for b in shape]
    print(name, tex, len(order))
    return {'cells': rel, 'boxes': boxes}


if __name__ == '__main__':
    out = {n: run(n) for n in MODELS}
    json.dump(out, open(os.path.join(ROOT, 'tools/structures/base/plane.json'), 'w'))
    for n, (fn, size, _, _) in MODELS.items():
        V.vehicle_preview(n, fn(), size)
