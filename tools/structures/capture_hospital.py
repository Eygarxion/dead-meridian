import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import hospital as H
from region import World

REGION = '/mnt/user-data/uploads/Kiyamet Dev/saves/Yeni Dünya/region'
FLIP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
ROOMS = ['ward', 'operating_room', 'pharmacy', 'morgue', 'office', 'lab', 'radiology', 'waiting', 'storage', 'bathroom', 'quarantine']
PIECES = [('entrance2', 21, 12, 20), ('entrance3', 21, 17, 20), ('stairwell', 11, 17, 11), ('corridor', 5, 17, 13), ('corner', 5, 17, 5), ('junction', 5, 17, 5)]


def rot180(props):
    out = {}
    for k, v in props.items():
        if k in FLIP:
            out[FLIP[k]] = v
        elif k == 'facing' and v in FLIP:
            out[k] = FLIP[v]
        elif k == 'rotation':
            out[k] = str((int(v) + 8) % 16)
        else:
            out[k] = v
    return out


def grab(world, right_x, front_z, sx, sy, sz, rare=False):
    blocks, nbts = {}, {}
    for tx in range(sx):
        for tz in range(sz):
            for ty in range(sy):
                wx, wy, wz = right_x - tx, -60 + ty, front_z - tz
                name, props = world.block(wx, wy, wz)
                short = name[10:] if name.startswith('minecraft:') else name
                blocks[(tx, ty, tz)] = (short, rot180(props))
                be = world.block_entity(wx, wy, wz)
                if be is not None:
                    data = {'id': be['id']}
                    if 'LootTable' in be:
                        data['LootTable'] = be['LootTable']
                    if short in ('chest', 'trapped_chest') and 'LootTable' not in data:
                        data['LootTable'] = H.RARE_LOOT if rare else H.LOOT
                    if short not in ('barrel', 'bed'):
                        nbts[(tx, ty, tz)] = data
    return blocks, nbts


def capture_all():
    world = World(REGION)
    rooms = {}
    x = -80
    for k in ROOMS:
        rooms[k] = grab(world, x + 10, -70, 11, 7, 11, rare=(k == 'quarantine'))
        x += 15
    pieces = {}
    x = -80
    for name, sx, sy, sz in PIECES:
        pieces[name] = grab(world, x + sx - 1, -100, sx, sy, sz)
        x += sx + 8
    return rooms, pieces


def paste(p, src, y_from, y_to, y_dest):
    blocks, nbts = src
    for (x, y, z), b in blocks.items():
        if y_from <= y <= y_to:
            p.blocks[(x, y - y_from + y_dest, z)] = b
            p.nbt.pop((x, y - y_from + y_dest, z), None)
            if (x, y, z) in nbts:
                p.nbt[(x, y - y_from + y_dest, z)] = nbts[(x, y, z)]


def clear_nbt(p):
    for pos in list(p.nbt):
        if pos not in [(j[0], j[1], j[2]) for j in p.jigsaws]:
            del p.nbt[pos]


def stacked(p, src, floors_src, floors):
    clear_nbt(p)
    paste(p, src, 0, floors * H.FH - 1, 0)
    paste(p, src, floors_src * H.FH, floors_src * H.FH + 1, floors * H.FH)


def build(rooms, pieces):
    sets = {f: H.build_set(f) for f in (2, 3)}
    kinds = {}
    for f in (2, 3):
        built, pools = sets[f]
        for name in list(built):
            p = built[name]
            jn = {(j[0], j[1], j[2]): p.nbt[(j[0], j[1], j[2])] for j in p.jigsaws}
            if name == 'corridor_b':
                del built[name]
                continue
            if name == 'entrance':
                clear_nbt(p)
                paste(p, pieces['entrance%d' % f], 0, f * H.FH + 1, 0)
            elif name in ('corridor', 'corner', 'junction'):
                stacked(p, pieces[name], 3, f)
            elif name == 'stairwell':
                stacked(p, pieces['stairwell'], 3, f)
                if f == 2:
                    for i in range(5):
                        for z in (4, 5):
                            for y in range(6 + i, 10):
                                p.blocks[(7 - i, y, z)] = ('air', {})
            elif name.startswith('rooms_') or name == 'quarantine':
                clear_nbt(p)
                ks = p.kinds
                for k, kind in enumerate(ks):
                    paste(p, rooms[kind], 0, H.FH - 1, k * H.FH)
                paste(p, rooms[ks[-1]], H.FH, H.FH + 1, f * H.FH)
                kinds[(f, name)] = ks
            else:
                continue
            p.nbt.update(jn)
            p.seal_jigsaws()
        corr = pools['f%d/corridors' % f]
        pools['f%d/corridors' % f] = (corr[0], [(n, 10 if n == 'corridor' else w) for n, w in corr[1] if n != 'corridor_b'])
    return sets, kinds


if __name__ == '__main__':
    rooms, pieces = capture_all()
    for k, (b, n) in rooms.items():
        names = {}
        for v in b.values():
            names[v[0]] = names.get(v[0], 0) + 1
        mod = {a: c for a, c in names.items() if a.startswith('deadmeridian:')}
        print(k, 'blocks', len(b), 'be', len(n), 'mod', mod)
    sets, kinds = build(rooms, pieces)
    H.write_data(sets)
    for (f, name), ks in sorted(kinds.items()):
        print(f, name, ks)
