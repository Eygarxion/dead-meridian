import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lib import Struct, SOLID

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'res/data/deadmeridian')
FH = 5
FACINGS = ['north', 'east', 'south', 'west']
STEP = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
CORRIDOR = 'deadmeridian:hospital_corridor'
DOOR = 'deadmeridian:hospital_door'
LOOT = 'deadmeridian:chests/hospital'
RARE_LOOT = 'deadmeridian:chests/hospital_rare'
ROOM = 11
FLOORS = {'white_concrete', 'light_gray_concrete', 'light_blue_concrete', 'gray_concrete', 'spruce_planks', 'white_terracotta', 'smooth_stone'}
WALLS = {'white_concrete', 'light_gray_concrete', 'light_blue_terracotta', 'white_terracotta', 'gray_concrete'}
STAIR = {'facing': 'east', 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'}


class Piece(Struct):
    def __init__(self, name, sx, sz, floors, seed):
        super().__init__(sx, floors * FH + 2, sz, seed=seed)
        self.name = name
        self.floors = floors
        self.jigsaws = []
        self.keep = set()

    def jigsaw(self, x, z, facing, name, pool, final='minecraft:air'):
        self.nbt[(x, 1, z)] = {'id': 'minecraft:jigsaw', 'name': name, 'target': name, 'pool': pool,
                               'joint': 'rollable', 'final_state': final, 'selection_priority': 0, 'placement_priority': 0}
        self.jigsaws.append((x, 1, z, facing, name, pool, final))

    def seal_jigsaws(self):
        for x, y, z, facing, *_ in self.jigsaws:
            self.set(x, y, z, 'jigsaw', orientation=facing + '_up')

    def chest(self, x, y, z, facing, loot=LOOT):
        self.set(x, y, z, 'chest', facing=facing, type='single', waterlogged='false')
        self.nbt[(x, y, z)] = {'id': 'minecraft:chest', 'LootTable': loot}


class Level:
    def __init__(self, piece, k, rng):
        self.p = piece
        self.k = k
        self.y0 = k * FH
        self.rng = rng

    def set(self, x, y, z, name, **props):
        self.p.set(x, self.y0 + y, z, name, **props)

    def get(self, x, y, z):
        return self.p.get(x, self.y0 + y, z)

    def fill(self, x0, y0, z0, x1, y1, z1, name, **props):
        self.p.fill(x0, self.y0 + y0, z0, x1, self.y0 + y1, z1, name, **props)

    def chest(self, x, y, z, facing, loot=LOOT):
        self.p.chest(x, self.y0 + y, z, facing, loot)


def shell(p, floor=('white_concrete', 'light_gray_concrete'), windows=True):
    sx, sy, sz = p.size
    for k in range(p.floors):
        y0 = k * FH
        for x in range(sx):
            for z in range(sz):
                edge = x in (0, sx - 1) or z in (0, sz - 1)
                p.set(x, y0, z, 'light_gray_concrete' if edge else floor[(x + z) % 2])
                for y in range(1, FH):
                    if edge:
                        p.set(x, y0 + y, z, 'light_gray_concrete' if y == 1 else ('light_blue_terracotta' if y == 4 and k == 0 else 'white_concrete'))
                    else:
                        p.set(x, y0 + y, z, 'air')
        for x in range(2, sx - 2, 3):
            for z in range(2, sz - 2, 3):
                if k > 0:
                    p.set(x, y0, z, 'white_stained_glass')
        if windows:
            for x in range(2, sx - 2, 3):
                for y in (2, 3):
                    p.set(x, y0 + y, 0, 'glass_pane')
                    p.set(x, y0 + y, sz - 1, 'glass_pane')
            for z in range(2, sz - 2, 3):
                for y in (2, 3):
                    p.set(0, y0 + y, z, 'glass_pane')
                    p.set(sx - 1, y0 + y, z, 'glass_pane')
    top = p.floors * FH
    for x in range(sx):
        for z in range(sz):
            p.set(x, top, z, 'light_gray_concrete')
            edge = x in (0, sx - 1) or z in (0, sz - 1)
            p.set(x, top + 1, z, 'smooth_stone_slab', type='bottom') if edge else p.set(x, top + 1, z, 'air')
    return p


def opening(p, x, z, facing, width=3, height=3):
    half = width // 2
    for k in range(p.floors):
        for d in range(-half, half + 1):
            for y in range(1, 1 + height):
                pos = (x + d, k * FH + y, z) if facing in ('north', 'south') else (x, k * FH + y, z + d)
                p.set(*pos, 'air')
                p.keep.add(pos)
        for d in range(-half - 1, half + 2):
            for y in range(1, 1 + height + 1):
                pos = (x + d, k * FH + y, z) if facing in ('north', 'south') else (x, k * FH + y, z + d)
                p.keep.add(pos)
        for dz in range(-2, 3):
            for y in range(1, 4):
                if facing in ('north', 'south'):
                    p.keep.add((x, k * FH + y, z + dz))
                else:
                    p.keep.add((x + dz, k * FH + y, z))


def stair_core(p, cx, cz, material='stone_brick'):
    for k in range(p.floors - 1):
        y0 = k * FH
        even = k % 2 == 0
        rows = (cz + 3, cz + 4) if even else (cz, cz + 1)
        for i in range(5):
            x = cx + 1 + i if even else cx + 5 - i
            for z in rows:
                p.set(x, y0 + 1 + i, z, material + '_stairs', **dict(STAIR, facing='east' if even else 'west'))
                for y in range(y0 + 2 + i, y0 + 4 + i):
                    if y % FH:
                        p.set(x, y, z, 'air')
                p.keep.update({(x, y0 + 1 + i + d, z) for d in range(3)})
        for x in range(cx + 2, cx + 5):
            for z in rows:
                p.set(x, y0 + FH, z, 'air')
        for x in range(cx + 1, cx + 5):
            p.set(x, y0 + FH + 1, cz + 2, 'iron_bars', east='true', west='true', north='false', south='false', waterlogged='false')
        for x in range(cx, cx + 7):
            for z in range(cz, cz + 5):
                for y in range(y0 + 1, y0 + FH * 2):
                    p.keep.add((x, y, z))


def weather(p, seed):
    r = random.Random(seed)
    sx, sy, sz = p.size
    top = p.floors * FH

    def free(x, y, z):
        return (x, y, z) not in p.keep and p.get(x, y, z) == 'air'

    def inside(x, z):
        return 0 < x < sx - 1 and 0 < z < sz - 1

    for (x, y, z), (name, props) in list(p.blocks.items()):
        if (x, y, z) in p.keep:
            continue
        edge = x in (0, sx - 1) or z in (0, sz - 1)
        if name == 'glass_pane' and r.random() < 0.55:
            p.set(x, y, z, 'air')
        elif name == 'white_stained_glass' and r.random() < 0.5:
            p.set(x, y, z, 'air')
        elif name in WALLS and edge and y % FH and r.random() < 0.06:
            p.set(x, y, z, r.choice(['light_gray_concrete_powder', 'white_terracotta', 'andesite', 'mossy_cobblestone', 'tuff']))
        elif name in WALLS and edge and y % FH > 1 and y > FH and r.random() < 0.025:
            p.set(x, y, z, 'air')
        elif name in FLOORS and y % FH == 0 and y < top and inside(x, z):
            roll = r.random()
            if roll < 0.13:
                p.set(x, y, z, 'moss_block')
            elif roll < 0.18:
                p.set(x, y, z, 'coarse_dirt')
            elif roll < 0.21:
                p.set(x, y, z, 'gravel')
            elif roll < 0.24:
                p.set(x, y, z, 'mossy_cobblestone')

    holes = []
    if r.random() < 0.75:
        w, d = r.randint(3, max(3, min(5, sx - 3))), r.randint(3, max(3, min(5, sz - 3)))
        hx, hz = r.randint(1, max(1, sx - w - 1)), r.randint(1, max(1, sz - d - 1))
        holes.append((hx, hz, w, d, top))
    if p.floors > 1 and r.random() < 0.4:
        w, d = r.randint(2, 4), r.randint(2, 4)
        hx, hz = r.randint(1, max(1, sx - w - 1)), r.randint(1, max(1, sz - d - 1))
        holes.append((hx, hz, w, d, FH * r.randint(1, p.floors - 1)))
    for hx, hz, w, d, hy in holes:
        cells = [(x, z) for x in range(hx, hx + w) for z in range(hz, hz + d)
                 if inside(x, z) and (x, hy, z) not in p.keep and (x, hy + 1, z) not in p.keep and (x, hy - FH + 1, z) not in p.keep]
        for x, z in cells:
            corner = x in (hx, hx + w - 1) and z in (hz, hz + d - 1)
            if corner and r.random() < 0.5:
                continue
            p.set(x, hy, z, 'air')
            if hy == top:
                p.set(x, hy + 1, z, 'air')
        floor_y = hy - FH
        for x, z in cells:
            if p.get(x, floor_y, z) is None or (x, floor_y + 1, z) in p.keep or p.get(x, floor_y + 1, z) not in ('air', None):
                continue
            pile = r.random()
            if pile < 0.55:
                p.set(x, floor_y + 1, z, r.choice(['gravel', 'cobblestone', 'andesite', 'moss_block', 'coarse_dirt']))
                if pile < 0.18 and free(x, floor_y + 2, z):
                    p.set(x, floor_y + 2, z, r.choice(['gravel', 'cobblestone', 'mossy_cobblestone']))
            elif pile < 0.8:
                p.set(x, floor_y, z, 'moss_block')
                p.set(x, floor_y + 1, z, r.choice(['short_grass', 'fern', 'moss_carpet']))
        if hy == top and cells and r.random() < 0.5:
            x, z = r.choice(cells)
            if (x, floor_y + 1, z) not in p.keep:
                tree(p, x, floor_y, z, r)

    for (x, y, z), (name, props) in list(p.blocks.items()):
        if name != 'air' or (x, y, z) in p.keep or not inside(x, z) or y >= top:
            continue
        below = p.get(x, y - 1, z)
        level = y % FH
        if level == 1 and below in FLOORS | {'moss_block', 'coarse_dirt'}:
            roll = r.random()
            if below == 'moss_block' and roll < 0.45:
                p.set(x, y, z, r.choice(['short_grass', 'short_grass', 'fern', 'moss_carpet']))
            elif below == 'coarse_dirt' and roll < 0.3:
                p.set(x, y, z, r.choice(['short_grass', 'dead_bush']))
            elif roll < 0.07:
                p.set(x, y, z, 'moss_carpet')
            elif roll < 0.085:
                p.set(x, y, z, r.choice(['white_carpet', 'light_gray_carpet', 'brown_carpet']))
            elif roll < 0.092:
                p.set(x, y, z, r.choice(['cobblestone', 'gravel', 'andesite_slab', 'cobblestone_slab']), **({'type': 'bottom', 'waterlogged': 'false'} if r.random() < 2 and False else {}))
        elif level == FH - 1 and p.get(x, y + 1, z) in FLOORS | {'light_gray_concrete', 'white_stained_glass'}:
            roll = r.random()
            if roll < 0.04:
                p.set(x, y, z, 'hanging_roots', waterlogged='false')
            elif roll < 0.07:
                p.set(x, y, z, 'cobweb')

    for (x, y, z), (name, props) in list(p.blocks.items()):
        if name not in WALLS or y % FH != FH - 1 or y >= top:
            continue
        for dx, dz, face in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
            vx, vz = x + dx, z + dz
            if not inside(vx, vz) or r.random() > 0.1:
                continue
            length = r.randint(1, FH - 2)
            for i in range(length):
                if not free(vx, y - i, vz):
                    break
                p.set(vx, y - i, vz, 'vine', **{f: 'true' if f == face else 'false' for f in ('north', 'south', 'east', 'west', 'up')})

    for k in range(p.floors):
        y = k * FH + FH - 1
        for x, z in ((1, 1), (sx - 2, 1), (1, sz - 2), (sx - 2, sz - 2)):
            if free(x, y, z) and r.random() < 0.6:
                p.set(x, y, z, 'cobweb')
        if r.random() < 0.35:
            x, z = r.randint(1, sx - 2), r.randint(1, sz - 2)
            for dx in range(2):
                for dz in range(2):
                    for dy in range(1, 3):
                        if free(x + dx, k * FH + dy, z + dz) and inside(x + dx, z + dz) and r.random() < 0.75:
                            p.set(x + dx, k * FH + dy, z + dz, r.choice(['azalea_leaves', 'azalea_leaves', 'flowering_azalea_leaves']),
                                  distance='7', persistent='true', waterlogged='false')

    for x in range(sx):
        for z in range(sz):
            if p.get(x, top, z) == 'light_gray_concrete':
                roll = r.random()
                if roll < 0.12:
                    p.set(x, top, z, 'moss_block')
                    if p.get(x, top + 1, z) == 'air' and r.random() < 0.5:
                        p.set(x, top + 1, z, r.choice(['short_grass', 'moss_carpet', 'fern']))
                elif roll < 0.2:
                    p.set(x, top, z, 'gravel')
    for x in range(sx):
        for z in (0, sz - 1):
            exterior_vines(p, r, x, z, 'north' if z == 0 else 'south')
    for z in range(sz):
        for x in (0, sx - 1):
            exterior_vines(p, r, x, z, 'west' if x == 0 else 'east')


def exterior_vines(p, r, x, z, side):
    if r.random() > 0.09:
        return
    top = p.floors * FH
    dx, dz = STEP[side]
    vx, vz = x - dx, z - dz
    if not (0 < vx < p.size[0] - 1 and 0 < vz < p.size[2] - 1):
        return
    if p.get(x, top - 1, z) not in WALLS:
        return
    for y in range(top - 1, top - r.randint(3, 8), -1):
        if p.get(vx, y, vz) != 'air' or (vx, y, vz) in p.keep or y % FH == 0:
            break
        p.set(vx, y, vz, 'vine', **{f: 'true' if f == side else 'false' for f in ('north', 'south', 'east', 'west', 'up')})


def tree(p, x, y, z, r):
    p.set(x, y, z, 'dirt')
    h = r.randint(3, 5)
    for i in range(1, h + 1):
        p.set(x, y + i, z, 'birch_log', axis='y')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dy in (h - 1, h, h + 1):
                if (dx or dz or dy > h) and r.random() < 0.8:
                    if p.get(x + dx, y + dy, z + dz) in ('air', None):
                        p.set(x + dx, y + dy, z + dz, 'birch_leaves', distance='7', persistent='true', waterlogged='false')


def entrance(floors, seed):
    p = Piece('entrance', 21, 20, floors, seed)
    shell(p)
    for x in range(21):
        for z in range(3):
            for y in range(p.size[1]):
                p.set(x, y, z, None)
    for x in range(21):
        for z in range(3):
            p.set(x, 0, z, 'smooth_stone' if 5 <= x <= 15 else 'gravel' if (x + z) % 3 == 0 else 'coarse_dirt')
    for x in range(5, 16):
        for z in range(3):
            p.set(x, 4, z, 'smooth_stone_slab', type='top')
    for x in (5, 15):
        for y in range(1, 4):
            p.set(x, y, 0, 'white_concrete')
    for x in range(1, 20):
        p.set(x, 1, 2, None)
    p.fill(5, 1, 0, 15, 3, 2, 'air')
    for x in (5, 15):
        p.fill(x, 1, 0, x, 3, 0, 'white_concrete')
    for k in range(floors):
        y0 = k * FH
        for x in range(21):
            p.set(x, y0, 3, 'light_gray_concrete')
            for y in range(1, FH):
                p.set(x, y0 + y, 3, 'light_gray_concrete' if y == 1 else ('light_blue_terracotta' if y == 4 and k == 0 else 'white_concrete'))
        for x in range(1, 20):
            for y in (1, 2, 3):
                if k == 0 and 6 <= x <= 14:
                    p.set(x, y0 + y, 3, 'glass_pane' if x not in (6, 10, 14) else 'white_concrete')
                elif y in (2, 3) and x % 3 == 2:
                    p.set(x, y0 + y, 3, 'glass_pane')
    for x in (9, 10, 11):
        for y in (1, 2, 3):
            p.set(x, y, 3, 'air')
            p.keep.add((x, y, 3))
            for z in range(0, 6):
                p.keep.add((x, y, z))
    for x in range(21):
        p.set(x, floors * FH, 3, 'light_gray_concrete')
        p.set(x, floors * FH + 1, 3, 'smooth_stone_slab', type='bottom')
    sy = (floors - 1) * FH + 1
    for dx in range(7):
        for dy in range(5):
            p.set(7 + dx, sy + dy - (1 if floors == 2 else 0), 2, 'light_blue_concrete')
    sign = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (1, 2), (2, 2), (3, 2)]
    for dx, dy in sign:
        if dy < 4 or floors == 3:
            p.set(8 + dx, sy + dy - (1 if floors == 2 else 0), 1, 'white_concrete')
    for x in range(8, 13):
        p.set(x, 1, 9, 'smooth_quartz')
        p.set(x, 2, 9, 'quartz_slab', type='bottom', waterlogged='false')
    p.set(8, 1, 10, 'smooth_quartz')
    p.set(12, 1, 10, 'smooth_quartz')
    p.chest(12, 1, 11, 'west')
    for x in range(2, 7):
        p.set(x, 1, 6, 'spruce_stairs', facing='south', half='bottom', shape='straight', waterlogged='false')
        p.set(x, 1, 8, 'spruce_stairs', facing='north', half='bottom', shape='straight', waterlogged='false')
    for x, z in ((1, 4), (1, 18), (19, 4)):
        p.set(x, 1, z, 'flower_pot')
    for y in range(1, floors * FH):
        for x in (2, 4):
            p.set(x, y, 16, 'iron_bars' if y % FH else 'air', **({'east': 'true', 'west': 'true', 'north': 'false', 'south': 'false', 'waterlogged': 'false'} if y % FH else {}))
        p.set(3, y, 16, 'air')
        for x in (1, 2, 3, 4, 5):
            p.set(x, y, 18, 'gray_concrete')
            p.set(x, y, 17, 'air') if y % FH else p.set(x, y, 17, 'air')
        p.set(1, y, 17, 'gray_concrete')
        p.set(5, y, 17, 'gray_concrete')
    p.set(3, 1, 17, 'smooth_stone')
    p.set(3, 0, 17, 'black_concrete')
    p.set(1, 1, 16, 'gray_concrete')
    p.set(5, 1, 16, 'gray_concrete')
    stair_core(p, 13, 13)
    for k in range(1, floors):
        lv = Level(p, k, p.rng)
        for x in range(2, 8):
            lv.set(x, 1, 6, 'spruce_stairs', facing='south', half='bottom', shape='straight', waterlogged='false')
        lv.set(9, 1, 6, 'barrel', facing='up', open='false')
        lv.set(10, 1, 9, 'white_bed', facing='south', part='head', occupied='false')
        lv.set(10, 1, 8, 'white_bed', facing='south', part='foot', occupied='false')
    p.jigsaw(10, 19, 'south', CORRIDOR, 'deadmeridian:hospital/f%d/corridors' % floors)
    opening(p, 10, 19, 'south')
    p.jigsaw(0, 11, 'west', DOOR, 'deadmeridian:hospital/f%d/rooms' % floors)
    opening(p, 0, 11, 'west')
    p.jigsaw(20, 8, 'east', CORRIDOR, 'deadmeridian:hospital/f%d/corridors' % floors)
    opening(p, 20, 8, 'east')
    weather(p, seed + 7)
    for x in (9, 10, 11):
        for y in (1, 2, 3):
            for z in range(0, 5):
                if p.get(x, y, z) not in (None,):
                    p.set(x, y, z, 'air')
    return p


def corridor(floors, seed):
    p = Piece('corridor', 5, 13, floors, seed)
    shell(p, floor=('white_concrete', 'white_concrete'), windows=False)
    for k in range(floors):
        for z in range(13):
            p.set(2, k * FH, z, 'light_blue_concrete')
        for z in (3, 9):
            for y in (2, 3):
                p.set(0, k * FH + y, z, 'glass_pane')
                p.set(4, k * FH + y, z, 'glass_pane')
    pools = 'deadmeridian:hospital/f%d/corridors' % floors, 'deadmeridian:hospital/f%d/rooms' % floors
    p.jigsaw(2, 0, 'north', CORRIDOR, pools[0])
    opening(p, 2, 0, 'north')
    p.jigsaw(2, 12, 'south', CORRIDOR, pools[0])
    opening(p, 2, 12, 'south')
    p.jigsaw(0, 6, 'west', DOOR, pools[1])
    opening(p, 0, 6, 'west')
    p.jigsaw(4, 6, 'east', DOOR, pools[1])
    opening(p, 4, 6, 'east')
    r = random.Random(seed)
    for k in range(floors):
        if r.random() < 0.6:
            z = r.choice((2, 9))
            p.set(1, k * FH + 1, z, 'white_bed', facing='north', part='head', occupied='false')
            p.set(1, k * FH + 1, z + 1, 'white_bed', facing='north', part='foot', occupied='false')
        if r.random() < 0.5:
            p.set(3, k * FH + 1, 1, 'barrel', facing='up', open='false')
        if r.random() < 0.5:
            p.set(1, k * FH + 1, 9, 'iron_trapdoor', facing='east', half='top', open='false', powered='false', waterlogged='false')
    weather(p, seed + 3)
    return p


def corner(floors, seed):
    p = Piece('corner', 5, 5, floors, seed)
    shell(p, floor=('white_concrete', 'white_concrete'), windows=False)
    pool = 'deadmeridian:hospital/f%d/corridors' % floors
    p.jigsaw(2, 0, 'north', CORRIDOR, pool)
    opening(p, 2, 0, 'north')
    p.jigsaw(4, 2, 'east', CORRIDOR, pool)
    opening(p, 4, 2, 'east')
    weather(p, seed + 3)
    return p


def junction(floors, seed):
    p = Piece('junction', 5, 5, floors, seed)
    shell(p, floor=('white_concrete', 'white_concrete'), windows=False)
    pool = 'deadmeridian:hospital/f%d/corridors' % floors
    p.jigsaw(2, 0, 'north', CORRIDOR, pool)
    opening(p, 2, 0, 'north')
    p.jigsaw(4, 2, 'east', CORRIDOR, pool)
    opening(p, 4, 2, 'east')
    p.jigsaw(0, 2, 'west', CORRIDOR, pool)
    opening(p, 0, 2, 'west')
    weather(p, seed + 3)
    return p


def plug(name, kind, floors, seed):
    p = Piece(name, 5, 1, floors, seed)
    for k in range(floors):
        for x in range(5):
            p.set(x, k * FH, 0, 'light_gray_concrete')
            for y in range(1, FH):
                p.set(x, k * FH + y, 0, 'light_gray_concrete' if y == 1 else ('light_blue_terracotta' if y == 4 and k == 0 else 'white_concrete'))
        p.set(2, k * FH + 3, 0, 'glass_pane' if seed % 2 else 'white_terracotta')
    for x in range(5):
        p.set(x, floors * FH, 0, 'light_gray_concrete')
        p.set(x, floors * FH + 1, 0, 'smooth_stone_slab', type='bottom')
    p.jigsaw(2, 0, 'north', kind, 'minecraft:empty', final='minecraft:light_gray_concrete')
    return p


def bed_pair(lv, x, z, facing):
    dz = {'south': -1, 'north': 1}[facing]
    lv.set(x, 1, z, 'white_bed', facing=facing, part='head', occupied='false')
    lv.set(x, 1, z + dz, 'white_bed', facing=facing, part='foot', occupied='false')


def ward(lv):
    for x in (2, 4, 6, 8):
        if lv.rng.random() < 0.85:
            bed_pair(lv, x, 9, 'south')
        lv.set(x + 1 if x < 8 else x - 1, 1, 9, 'iron_bars', east='false', west='false', north='false', south='false', waterlogged='false')
        lv.set(x + 1 if x < 8 else x - 1, 2, 9, 'chain', axis='y', waterlogged='false')
    for x in (3, 5, 7):
        for y in (1, 2, 3):
            if lv.rng.random() < 0.6:
                lv.set(x, y, 7, 'white_stained_glass_pane', north='false', south='false', east='false', west='false', waterlogged='false')
    if lv.rng.random() < 0.7:
        bed_pair(lv, 2, 3, 'north')
    lv.chest(9, 1, 2, 'west')


def operating_room(lv):
    lv.fill(1, 0, 1, 9, 0, 9, 'light_blue_concrete')
    for x in (4, 5, 6):
        lv.set(x, 1, 6, 'smooth_stone')
        lv.set(x, 2, 6, 'smooth_quartz_slab', type='bottom', waterlogged='false')
    lv.set(5, 4, 6, 'lantern', hanging='true', waterlogged='false')
    for x in (2, 8):
        lv.set(x, 1, 8, 'iron_trapdoor', facing='north', half='top', open='false', powered='false', waterlogged='false')
    for z in range(3, 9):
        lv.set(9, 1, z, 'smooth_quartz')
        lv.set(9, 2, z, 'quartz_slab', type='bottom', waterlogged='false')
    lv.set(1, 1, 8, 'cauldron')
    lv.chest(9, 1, 2, 'west')


def pharmacy(lv):
    for z in (5, 8):
        for x in range(2, 9):
            if lv.rng.random() < 0.85:
                lv.set(x, 1, z, 'barrel', facing='north', open='false')
            lv.set(x, 2, z, 'spruce_slab', type='top', waterlogged='false')
            if lv.rng.random() < 0.7:
                lv.set(x, 3, z, 'spruce_slab', type='top', waterlogged='false')
    for x in range(2, 9):
        lv.set(x, 1, 2, 'smooth_quartz')
        if lv.rng.random() < 0.5:
            lv.set(x, 2, 2, 'glass_pane', north='false', south='false', east='true', west='true', waterlogged='false')
    lv.chest(1, 1, 9, 'east')
    lv.chest(9, 1, 9, 'west')


def morgue(lv):
    lv.fill(1, 0, 1, 9, 0, 9, 'light_gray_concrete')
    for x in range(1, 10):
        for y in (1, 2, 3):
            if (x + y) % 2 == 0:
                lv.set(x, y, 9, 'smooth_stone')
            else:
                lv.set(x, y, 9, 'iron_trapdoor', facing='north', half='bottom', open='true' if lv.rng.random() < 0.3 else 'false', powered='false', waterlogged='false')
    for x in (3, 7):
        for z in (4, 5):
            lv.set(x, 1, z, 'smooth_stone_slab', type='top')
            lv.set(x, 2, z, 'white_carpet')
    lv.set(1, 1, 2, 'bone_block', axis='y')
    lv.chest(9, 1, 2, 'west')


def office(lv):
    lv.fill(1, 0, 1, 9, 0, 9, 'spruce_planks')
    for x, z in ((2, 4), (7, 4)):
        for dx in (0, 1):
            lv.set(x + dx, 1, z, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
            lv.set(x + dx, 2, z, 'spruce_slab', type='bottom', waterlogged='false')
        lv.set(x, 1, z + 1, 'spruce_stairs', facing='north', half='bottom', shape='straight', waterlogged='false')
    for x in range(1, 10):
        lv.set(x, 1, 9, 'chiseled_bookshelf', facing='north', **{'slot_%d_occupied' % i: 'false' for i in range(6)})
        if x % 2:
            lv.set(x, 2, 9, 'barrel', facing='north', open='false')
    lv.chest(9, 1, 2, 'west')


def lab(lv):
    for z in range(3, 9):
        for x in (2, 8):
            lv.set(x, 1, z, 'smooth_quartz')
            lv.set(x, 2, z, 'quartz_slab', type='bottom', waterlogged='false')
    lv.set(2, 2, 4, 'brewing_stand', has_bottle_0='false', has_bottle_1='false', has_bottle_2='false')
    lv.set(8, 2, 6, 'brewing_stand', has_bottle_0='false', has_bottle_1='false', has_bottle_2='false')
    lv.set(2, 2, 7, 'cauldron')
    for x in range(4, 7):
        lv.set(x, 1, 9, 'light_gray_concrete')
        lv.set(x, 2, 9, 'glass')
        lv.set(x, 3, 9, 'glass')
    lv.chest(5, 1, 6, 'north')


def radiology(lv):
    lv.fill(1, 0, 1, 9, 0, 9, 'light_gray_concrete')
    for x in range(3, 8):
        lv.set(x, 1, 6, 'smooth_stone')
    for y in (1, 2, 3):
        lv.set(3, y, 8, 'light_gray_concrete')
    lv.set(4, 3, 8, 'light_gray_concrete')
    lv.set(5, 3, 8, 'smooth_stone')
    lv.set(5, 3, 7, 'iron_trapdoor', facing='south', half='top', open='false', powered='false', waterlogged='false')
    for z in range(2, 5):
        lv.set(8, 1, z, 'gray_concrete')
        lv.set(8, 2, z, 'gray_concrete' if z % 2 else 'glass_pane')
        lv.set(8, 3, z, 'gray_concrete')
    lv.set(9, 1, 3, 'lever', face='floor', facing='north', powered='false')
    lv.chest(9, 1, 9, 'west')


def waiting(lv):
    for z in (4, 7):
        for x in range(2, 9):
            if lv.rng.random() < 0.8:
                lv.set(x, 1, z, 'spruce_stairs', facing='north', half='bottom', shape='straight', waterlogged='false')
    for x in (4, 5, 6):
        lv.set(x, 2, 9, 'black_concrete')
        lv.set(x, 3, 9, 'black_concrete')
    lv.set(9, 1, 2, 'smooth_stone')
    lv.set(9, 2, 2, 'red_concrete')
    lv.set(1, 1, 9, 'flower_pot')
    lv.set(9, 1, 9, 'flower_pot')
    if lv.rng.random() < 0.5:
        lv.chest(1, 1, 2, 'east')


def storage(lv):
    for x in (2, 4, 6, 8):
        for z in range(3, 10):
            if lv.rng.random() < 0.75:
                lv.set(x, 1, z, 'barrel', facing=lv.rng.choice(['up', 'north', 'east']), open='false')
            if lv.rng.random() < 0.45:
                lv.set(x, 2, z, 'barrel', facing='up', open='false')
            if lv.rng.random() < 0.15:
                lv.set(x, 3, z, 'hay_block' if lv.rng.random() < 0.3 else 'barrel', axis='y') if False else None
    lv.chest(9, 1, 9, 'west')
    lv.chest(1, 1, 9, 'east')


def bathroom(lv):
    lv.fill(1, 0, 1, 9, 0, 9, 'white_terracotta')
    for x in (2, 4, 6, 8):
        lv.set(x, 1, 9, 'cauldron')
        lv.set(x, 1, 8, 'spruce_trapdoor', facing='south', half='bottom', open='true' if lv.rng.random() < 0.5 else 'false', powered='false', waterlogged='false')
        if x < 8:
            for y in (1, 2):
                lv.set(x + 1, y, 9, 'white_concrete')
    for x in range(2, 9, 2):
        lv.set(x, 1, 2, 'cauldron')
        lv.set(x, 2, 1, 'glass_pane', north='false', south='false', east='true', west='true', waterlogged='false')


def quarantine_floor(lv):
    lv.fill(1, 0, 1, 9, 0, 9, 'gray_concrete')
    for x in range(1, 10):
        lv.set(x, 1, 3, 'iron_bars', east='true', west='true', north='false', south='false', waterlogged='false')
        lv.set(x, 2, 3, 'iron_bars', east='true', west='true', north='false', south='false', waterlogged='false')
        lv.set(x, 3, 3, 'yellow_concrete' if x % 2 else 'black_concrete')
    lv.set(5, 1, 3, 'iron_door', facing='north', half='lower', hinge='left', open='true', powered='false')
    lv.set(5, 2, 3, 'iron_door', facing='north', half='upper', hinge='left', open='true', powered='false')
    for x in (2, 8):
        for y in (1, 2, 3):
            lv.set(x, y, 6, 'glass')
            lv.set(x, y, 7, 'lime_stained_glass')
            lv.set(x, y, 8, 'glass')
        lv.set(x, 0, 7, 'sea_lantern')
    for x in range(4, 7):
        lv.set(x, 1, 9, 'smooth_quartz')
        lv.set(x, 2, 9, 'quartz_slab', type='bottom', waterlogged='false')
    lv.chest(4, 1, 6, 'north', RARE_LOOT)
    lv.chest(6, 1, 6, 'north', RARE_LOOT)
    lv.chest(5, 2, 9, 'north', RARE_LOOT)
    for x in (1, 9):
        lv.set(x, 4, 5, 'redstone_lamp', lit='false')


ROOMS = {'ward': ward, 'operating_room': operating_room, 'pharmacy': pharmacy, 'morgue': morgue, 'office': office,
         'lab': lab, 'radiology': radiology, 'waiting': waiting, 'storage': storage, 'bathroom': bathroom, 'quarantine': quarantine_floor}
GROUND_ONLY = {'morgue', 'quarantine'}


def room_stack(name, kinds, seed, stairs=False):
    p = Piece(name, ROOM, ROOM, len(kinds), seed)
    p.kinds = kinds
    shell(p)
    rng = random.Random(seed)
    opening(p, 5, 0, 'north')
    if stairs:
        stair_core(p, 2, 4)
    for k, kind in enumerate(kinds):
        if kind:
            ROOMS[kind](Level(p, k, rng))
    p.jigsaw(5, 0, 'north', DOOR, 'minecraft:empty')
    weather(p, seed + 5)
    return p


def stacks(floors, count, seed):
    r = random.Random(seed)
    normal = [k for k in ROOMS if k != 'quarantine']
    out = []
    seen = set()
    while len(out) < count:
        kinds = [r.choice(normal)]
        for _ in range(floors - 1):
            kinds.append(r.choice([k for k in normal if k not in GROUND_ONLY and k not in kinds]))
        if tuple(kinds) in seen:
            continue
        seen.add(tuple(kinds))
        out.append(kinds)
    return out


def build_set(floors):
    base = floors * 1000
    pieces = {
        'entrance': entrance(floors, base + 1),
        'corridor': corridor(floors, base + 2),
        'corridor_b': corridor(floors, base + 12),
        'corner': corner(floors, base + 3),
        'junction': junction(floors, base + 4),
        'corridor_end': plug('corridor_end', CORRIDOR, floors, base + 5),
        'door_end': plug('door_end', DOOR, floors, base + 6),
        'stairwell': room_stack('stairwell', [None] * floors, base + 7, stairs=True),
    }
    rooms = []
    for i, kinds in enumerate(stacks(floors, 16, base + 8)):
        name = 'rooms_%02d' % (i + 1)
        pieces[name] = room_stack(name, kinds, base + 100 + i)
        rooms.append((name, 3))
    upper = random.Random(base + 9).sample([k for k in ROOMS if k not in GROUND_ONLY], floors - 1)
    pieces['quarantine'] = room_stack('quarantine', ['quarantine'] + upper, base + 200)
    for p in pieces.values():
        p.seal_jigsaws()
    pools = {
        'f%d/corridors' % floors: ('deadmeridian:hospital/f%d/corridor_ends' % floors, [('corridor', 6), ('corridor_b', 4), ('corner', 4), ('junction', 2)]),
        'f%d/corridor_ends' % floors: ('minecraft:empty', [('corridor_end', 1)]),
        'f%d/rooms' % floors: ('deadmeridian:hospital/f%d/door_ends' % floors, rooms + [('stairwell', 4), ('quarantine', 1)]),
        'f%d/door_ends' % floors: ('minecraft:empty', [('door_end', 1)]),
    }
    return pieces, pools


def write_data(sets, data=DATA):
    import shutil
    shutil.rmtree(os.path.join(data, 'structure/hospital'), ignore_errors=True)
    shutil.rmtree(os.path.join(data, 'worldgen/template_pool/hospital'), ignore_errors=True)
    all_pools = {'start': ('minecraft:empty', [])}
    for floors, (pieces, pools) in sets.items():
        for name, p in pieces.items():
            p.save(os.path.join(data, 'structure/hospital/f%d' % floors, name + '.nbt'))
        for key, (fallback, elements) in pools.items():
            all_pools[key] = (fallback, [('f%d/%s' % (floors, n), w) for n, w in elements])
        all_pools['start'][1].append(('f%d/entrance' % floors, 1))
    for key, (fallback, elements) in all_pools.items():
        path = os.path.join(data, 'worldgen/template_pool/hospital', key + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({'fallback': fallback, 'elements': [{'weight': w, 'element': {
            'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:hospital/' + n,
            'processors': 'minecraft:empty', 'projection': 'rigid'}} for n, w in elements]}, open(path, 'w'), indent=2)
    return all_pools


def rotate(piece, turns):
    sx, sy, sz = piece.size
    out = Struct(sx if turns % 2 == 0 else sz, sy, sz if turns % 2 == 0 else sx)
    jig = []
    for (x, y, z), b in piece.blocks.items():
        nx, nz, cd = x, z, sz
        cw = sx
        for _ in range(turns):
            nx, nz = cd - 1 - nz, nx
            cw, cd = cd, cw
        out.blocks[(nx, y, nz)] = b
    for x, y, z, facing, name, pool, final in piece.jigsaws:
        nx, nz, cw, cd, f = x, z, sx, sz, facing
        for _ in range(turns):
            nx, nz = cd - 1 - nz, nx
            cw, cd = cd, cw
            f = FACINGS[(FACINGS.index(f) + 1) % 4]
        jig.append((nx, y, nz, f, name, pool, final))
    return out, jig


def assemble(sets, floors, seed, depth=5, max_dist=56):
    pieces, pools = sets[floors]
    rng = random.Random(seed)
    placed = []
    start, sj = rotate(pieces['entrance'], 0)
    queue = [(start, sj, (0, 0), 0, 'entrance')]
    boxes = [((0, 0), (start.size[0], start.size[2]))]
    while queue:
        piece, jigs, (px, pz), d, pname = queue.pop(0)
        placed.append((piece, (px, pz), pname))
        for x, y, z, f, name, pool, final in jigs:
            if pool == 'minecraft:empty':
                continue
            fallback, elements = pools[pool.split('hospital/')[1]]
            cands = []
            if d < depth:
                bag = [n for n, w in elements for _ in range(w)]
                rng.shuffle(bag)
                for n in bag:
                    if n not in cands:
                        cands.append(n)
            cands += [n for n, _ in pools[fallback.split('hospital/')[1]][1]]
            sx, sz = STEP[f]
            tx, tz = px + x + sx, pz + z + sz
            done = False
            for n in cands:
                for t in rng.sample([0, 1, 2, 3], 4):
                    rp, rj = rotate(pieces[n], t)
                    for kx, ky, kz, kf, kname, kpool, kfinal in rj:
                        if kname != name or kf != OPP[f]:
                            continue
                        bx, bz = tx - kx, tz - kz
                        box = ((bx, bz), (bx + rp.size[0], bz + rp.size[2]))
                        if any(not (box[1][0] <= b[0][0] or box[0][0] >= b[1][0] or box[1][1] <= b[0][1] or box[0][1] >= b[1][1]) for b in boxes):
                            continue
                        if max(abs(box[0][0]), abs(box[0][1]), abs(box[1][0]), abs(box[1][1])) > max_dist:
                            continue
                        boxes.append(box)
                        queue.append((rp, [j for j in rj if (j[0], j[2]) != (kx, kz)], (bx, bz), d + 1, n))
                        done = True
                        break
                    if done:
                        break
                if done:
                    break
    xs = [px for _, (px, pz), _ in placed] + [px + p.size[0] for p, (px, pz), _ in placed]
    zs = [pz for _, (px, pz), _ in placed] + [pz + p.size[2] for p, (px, pz), _ in placed]
    out = Struct(max(xs) - min(xs), floors * FH + 2, max(zs) - min(zs))
    for piece, (px, pz), _ in placed:
        for (x, y, z), b in piece.blocks.items():
            if b[0] != 'jigsaw':
                out.blocks[(x + px - min(xs), y, z + pz - min(zs))] = b
    return out, [n for _, _, n in placed]


if __name__ == '__main__':
    sets = {f: build_set(f) for f in (2, 3)}
    write_data(sets)
    os.makedirs('/home/claude/prev', exist_ok=True)
    for floors, seed in ((2, 1), (3, 2), (2, 3), (3, 4)):
        comp, names = assemble(sets, floors, seed)
        rooms = [n for n in names if n.startswith('rooms') or n in ('stairwell', 'quarantine')]
        print('floors', floors, 'seed', seed, 'pieces', len(names), 'rooms', len(rooms), 'size', comp.size)
        comp.render('/home/claude/prev/hosp_%d_%d.png' % (floors, seed), yaw=-30, pitch=35, scale=11, size=(1700, 1200))
