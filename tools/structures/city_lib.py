import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, CW, DATA, HORIZ, OPP, STEP, VEHICLE_SIZES, footprint, full, loot

CITY_LOOT = 'deadmeridian:chests/city'
HOUSE_LOOT = 'deadmeridian:chests/house'
POLICE_LOOT = 'deadmeridian:chests/city_police'
STORE_LOOT = 'deadmeridian:chests/city_store'
GLASS = {'glass_pane', 'light_blue_stained_glass_pane', 'gray_stained_glass_pane', 'black_stained_glass_pane', 'cyan_stained_glass_pane',
         'white_stained_glass_pane', 'blue_stained_glass_pane', 'brown_stained_glass_pane', 'glass', 'light_blue_stained_glass', 'gray_stained_glass'}
DEBRIS = ['cobblestone', 'gravel', 'andesite', 'tuff', 'light_gray_concrete', 'cobbled_deepslate', 'stone', 'gray_concrete']
DEBRIS_SLABS = ['cobblestone_slab', 'andesite_slab', 'stone_slab', 'smooth_stone_slab', 'cobbled_deepslate_slab', 'tuff_slab']
CORPSES = ['corpse_bitten', 'corpse_legless', 'corpse_torso', 'corpse_skeleton', 'body_bag', 'corpse_axe', 'corpse_patient']
PLANTS = ['potted_fern', 'potted_dead_bush', 'potted_oak_sapling', 'potted_bamboo', 'potted_dead_bush']
SNOWY = {'grass_block', 'podzol', 'mycelium'}
WOODEN = ('_planks', '_log', '_wood', 'bookshelf', '_door', '_trapdoor', '_fence', '_wool', '_bed', '_carpet')
BURNT = {'white_concrete': 'gray_concrete', 'light_gray_concrete': 'gray_concrete', 'smooth_quartz': 'light_gray_concrete', 'bricks': 'black_terracotta',
         'white_terracotta': 'gray_terracotta', 'red_terracotta': 'black_terracotta', 'stone_bricks': 'cracked_stone_bricks',
         'polished_andesite': 'andesite', 'smooth_stone': 'stone', 'terracotta': 'brown_terracotta', 'mud_bricks': 'black_terracotta'}
TUFTS = ['short_grass', 'short_grass', 'short_grass', 'fern']


class Plot(B):
    def __init__(self, path, sx, sy, sz, seed):
        super().__init__(sx, sy, sz, seed)
        self.path = path
        self.no_furniture = set()
        self.spare = set()

    def n(self, x, z, cell, salt=0):
        return noise2(x, z, cell, self.seed * 7 + salt)

    def chance(self, p):
        return self.R.random() < p

    def inside(self, x, z):
        return 0 <= x < self.size[0] and 0 <= z < self.size[2]

    def put(self, x, y, z, name, **props):
        if self.get(x, y, z) is None:
            self.set(x, y, z, name, **props)

    def free(self, x, y, z):
        return (self.get(x, y, z) is None and full(self.get(x, y - 1, z)) and (x, y, z) not in self.keep
                and (x, z) not in self.no_furniture and 0 < x < self.size[0] - 1 and 0 < z < self.size[2] - 1)

    def place(self, name, x, y, z, facing='north', **props):
        if not self.free(x, y, z):
            return False
        self.mod(name, x, y, z, facing, **props)
        self.keep.add((x, y, z))
        return True

    def item(self, name, x, y, z):
        if self.free(x, y, z):
            self.set(x, y, z, name)
            self.keep.add((x, y, z))

    def write(self, preview=True):
        self.validate(verbose=False)
        count = self.save(os.path.join(DATA, 'structure', self.path + '.nbt'))
        if preview:
            self.preview(self.path.replace('/', '_'))
        return count


def surface(p, x, z, kind):
    r = p.R.random()
    if kind == 'sidewalk':
        if r < 0.035:
            return 'moss_block'
        if r < 0.2:
            return p.R.choice(['stone', 'andesite', 'cracked_stone_bricks', 'stone_bricks'])
        return 'smooth_stone'
    if kind == 'plaza':
        if r < 0.04:
            return 'moss_block'
        if r < 0.1:
            return 'cracked_stone_bricks'
        return 'polished_andesite' if (x // 2 + z // 2) % 2 == 0 else 'stone_bricks'
    if kind == 'asphalt':
        if r < 0.05:
            return 'black_concrete'
        if r < 0.1:
            return 'andesite'
        if r < 0.12:
            return 'cobblestone'
        if r < 0.135:
            return 'moss_block'
        return 'gray_concrete'
    if kind == 'grass':
        n = p.n(x, z, 5)
        if n > 0.74:
            return 'coarse_dirt'
        if n < 0.16:
            return 'moss_block'
        return 'podzol' if r < 0.03 else 'grass_block'
    if kind == 'dirt':
        return p.R.choice(['coarse_dirt', 'coarse_dirt', 'dirt', 'gravel', 'rooted_dirt', 'coarse_dirt'])
    if kind == 'gravel':
        return 'gravel' if r < 0.6 else p.R.choice(['coarse_dirt', 'andesite', 'cobblestone'])
    return kind


def ground(p, x, y, z, block):
    p.set(x, y, z, block, **({'snowy': 'false'} if block in SNOWY else {}))


def pave(p, x0, z0, x1, z1, kind, y=0):
    for x in range(max(0, x0), min(p.size[0] - 1, x1) + 1):
        for z in range(max(0, z0), min(p.size[2] - 1, z1) + 1):
            ground(p, x, y, z, surface(p, x, z, kind))


def tufts(p, rate=0.3, flowers=False):
    for (x, y, z), (name, _) in list(p.blocks.items()):
        if name not in ('grass_block', 'moss_block') or p.get(x, y + 1, z) is not None or (x, y + 1, z) in p.keep or not p.chance(rate):
            continue
        pick = p.R.random()
        if flowers and pick < 0.08:
            p.set(x, y + 1, z, p.R.choice(['dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy']))
        elif name == 'grass_block' and pick < 0.2 and p.get(x, y + 2, z) is None:
            p.set(x, y + 1, z, 'tall_grass', half='lower')
            p.set(x, y + 2, z, 'tall_grass', half='upper')
        else:
            p.set(x, y + 1, z, p.R.choice(TUFTS))


def tree(p, x, z, height, y=0, leaves='oak_leaves', log='oak_log', dead=False, radius=2):
    p.set(x, y, z, 'dirt')
    for i in range(1, height + 1):
        p.set(x, y + i, z, log, axis='y')
    top = y + height
    if dead:
        for d in p.R.sample(HORIZ, p.R.randint(1, 3)):
            dx, dz = STEP[d]
            h = top - p.R.randint(0, 2)
            reach = p.R.randint(1, 2)
            for i in range(1, reach + 1):
                p.put(x + dx * i, h, z + dz * i, log, axis='x' if dx else 'z')
            p.put(x + dx * reach, h + 1, z + dz * reach, log, axis='y')
        return
    for dx in range(-radius, radius + 1):
        for dz in range(-radius, radius + 1):
            for dy in range(-1, 3):
                if (dx, dz) == (0, 0) and dy <= 0:
                    continue
                reach = abs(dx) + abs(dz) + max(0, dy) * 1.5 + (1 if dy < 0 else 0)
                if reach <= radius + 0.6 and p.R.random() > 0.12:
                    p.put(x + dx, top + dy, z + dz, leaves, persistent='true', distance='1', waterlogged='false')


def planter_tree(p, x, z, height=None, leaves=None):
    height = height or p.R.randint(4, 6)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) != (0, 0):
                ground(p, x + dx, 0, z + dz, 'podzol' if p.chance(0.5) else 'coarse_dirt')
    if p.chance(0.15):
        tree(p, x, z, height - 1, dead=True)
    else:
        tree(p, x, z, height, leaves=leaves or p.R.choice(['oak_leaves', 'oak_leaves', 'birch_leaves', 'dark_oak_leaves']))


def perimeter(x0, z0, x1, z1):
    return {'north': [(x, z0) for x in range(x1, x0 - 1, -1)], 'south': [(x, z1) for x in range(x0, x1 + 1)],
            'west': [(x0, z) for z in range(z0, z1 + 1)], 'east': [(x1, z) for z in range(z1, z0 - 1, -1)]}


def curtain(glass, frame, bay=4):
    def face(u, w, dy, k, side):
        return frame if u in (0, w - 1) or u % bay == 0 else glass
    return face


def strips(wall, glass, pier=3):
    def face(u, w, dy, k, side):
        if u in (0, w - 1) or dy == 3:
            return wall
        return wall if u % pier == 0 else glass
    return face


def punched(wall, glass, corner=None, bay=4):
    def face(u, w, dy, k, side):
        if u in (0, w - 1):
            return corner or wall
        return glass if dy in (1, 2) and u % bay in (1, 2) else wall
    return face


def storefront(frame, glass, door=1, sides=('south',)):
    def face(u, w, dy, k, side):
        if u in (0, w - 1) or dy == 3:
            return frame
        if side not in sides:
            return frame if dy != 2 or u % 4 == 0 else glass
        if side == 'south' and abs(u - w // 2) < door and dy < 3:
            return None
        return frame if u % 4 == 0 else glass
    return face


class Box:
    def __init__(self, x0, z0, x1, z1, y0, floors, h=4):
        self.x0, self.z0, self.x1, self.z1 = x0, z0, x1, z1
        self.y0, self.floors, self.h = y0, floors, h

    @property
    def top(self):
        return self.y0 + self.floors * self.h

    def level(self, k):
        return self.y0 + k * self.h

    def contains(self, x, z):
        return self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1


def shell(p, box, face, band, slab, lobby=None, roof=None):
    for k in range(box.floors + 1):
        y = box.level(k)
        for x in range(box.x0, box.x1 + 1):
            for z in range(box.z0, box.z1 + 1):
                edge = x in (box.x0, box.x1) or z in (box.z0, box.z1)
                p.set(x, y, z, band if edge else roof if k == box.floors and roof else slab)
        if k == box.floors:
            break
        wall = lobby if k == 0 and lobby else face
        for side, cells in perimeter(box.x0, box.z0, box.x1, box.z1).items():
            for u, (x, z) in enumerate(cells):
                for dy in range(1, box.h):
                    p.set(x, y + dy, z, wall(u, len(cells), dy, k, side))


def parapet(p, box, block, height=1, cap=None):
    y = box.top + 1
    for cells in perimeter(box.x0, box.z0, box.x1, box.z1).values():
        for x, z in cells:
            for dy in range(height):
                p.set(x, y + dy, z, block)
            if cap:
                p.slab(x, y + height, z, cap)


class Core:
    def __init__(self, sx, sz):
        self.sx, self.sz = sx, sz

    def area(self, lift=True):
        return {(x, z) for x in range(self.sx, self.sx + 8) for z in range(self.sz, self.sz + (8 if lift else 4))}

    def door(self, k):
        return (self.sx, self.sz + 1) if k % 2 == 0 else (self.sx + 7, self.sz + 2)


def stair_core(p, core, box, wall='light_gray_concrete', step='stone_brick_stairs', penthouse=True, lift=True):
    sx, sz = core.sx, core.sz
    p.no_furniture |= {(x, z) for x in range(sx - 1, sx + 9) for z in range(sz - 1, sz + (9 if lift else 5))}
    p.spare |= core.area(lift)
    for k in range(box.floors):
        y = box.level(k)
        for x in range(sx, sx + 8):
            for z in range(sz, sz + 4):
                edge = x in (sx, sx + 7) or z in (sz, sz + 3)
                for dy in range(1, box.h):
                    p.set(x, y + dy, z, wall if edge else None)
        dx, dz = core.door(k)
        p.set(dx, y + 1, dz, None)
        p.set(dx, y + 2, dz, None)
        if k % 2 == 0:
            for i in range(4):
                p.stairs(sx + 2 + i, y + 1 + i, sz + 1, 'east', block=step)
            for x in range(sx + 2, sx + 5):
                p.set(x, y + box.h, sz + 1, None)
        else:
            for i in range(4):
                p.stairs(sx + 5 - i, y + 1 + i, sz + 2, 'west', block=step)
            for x in range(sx + 3, sx + 6):
                p.set(x, y + box.h, sz + 2, None)
        if p.chance(0.7):
            p.lamp(sx + 6 if k % 2 == 0 else sx + 1, y + box.h - 1, sz + 2 if k % 2 == 0 else sz + 1, flicker=p.chance(0.5))
    if lift:
        lift_shaft(p, core, box, wall)
    if penthouse:
        y = box.top
        for x in range(sx, sx + 8):
            for z in range(sz, sz + 4):
                edge = x in (sx, sx + 7) or z in (sz, sz + 3)
                for dy in range(1, 4):
                    p.set(x, y + dy, z, wall if edge else None)
                p.set(x, y + 4, z, wall)
        dx, dz = core.door(box.floors)
        p.set(dx, y + 1, dz, None)
        p.set(dx, y + 2, dz, None)
        p.door(dx, y + 1, dz, 'west' if box.floors % 2 == 0 else 'east', open_=p.chance(0.6), block='iron_door')


def lift_shaft(p, core, box, wall):
    x0, z0, x1, z1 = core.sx, core.sz + 3, core.sx + 4, core.sz + 7
    for k in range(box.floors + 1):
        y = box.level(k)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                if k == box.floors:
                    p.set(x, y, z, wall)
                    continue
                p.set(x, y, z, wall if edge else 'iron_block' if k == 0 else None)
                for dy in range(1, box.h):
                    p.set(x, y + dy, z, wall if edge else None)
        if k == box.floors:
            break
        if p.chance(0.6):
            p.door(x0 + 2, y + 1, z1, 'south', block='iron_door')
        else:
            p.set(x0 + 2, y + 1, z1, None)
            p.set(x0 + 2, y + 2, z1, None)
    for y in range(3, box.top):
        p.set(x0 + 2, y, z0 + 2, 'chain', axis='y', waterlogged='false')
    p.set(x0 + 1, 1, z0 + 1, 'iron_bars')
    p.set(x0 + 3, 1, z0 + 3, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')


def lamps(p, box, y, step=6, flicker=0.45, off=0.3):
    y += box.h - 1
    for x in range(box.x0 + 3, box.x1 - 1, step):
        for z in range(box.z0 + 3, box.z1 - 1, step):
            if p.get(x, y, z) is None and full(p.get(x, y + 1, z)) and (x, z) not in p.no_furniture and not p.chance(off):
                p.lamp(x, y, z, flicker=p.chance(flicker))


def desk(p, x, y, z, facing, table='metal_table'):
    dx, dz = STEP[facing]
    if not (p.free(x, y, z) and p.free(x + dx, y, z + dz)):
        return False
    p.place(table, x, y, z)
    if p.chance(0.7):
        p.mod('computer_monitor', x, y + 1, z, facing, lit='false')
    elif p.chance(0.5):
        p.mod('scattered_papers', x, y + 1, z, p.R.choice(HORIZ))
    if p.chance(0.85):
        p.place('office_chair', x + dx, y, z + dz, OPP[facing] if p.chance(0.8) else p.R.choice(HORIZ))
    return True


def glass_room(p, x0, z0, x1, z1, y, door_side='south'):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)) or (x, z) in p.no_furniture or not full(p.get(x, y - 1, z)):
                continue
            mid = (x0 + x1) // 2 if door_side in ('north', 'south') else (z0 + z1) // 2
            on_door = {'south': z == z1 and x == mid, 'north': z == z0 and x == mid, 'east': x == x1 and z == mid, 'west': x == x0 and z == mid}[door_side]
            for dy in range(3):
                if p.get(x, y + dy, z) is None and not on_door:
                    p.set(x, y + dy, z, 'white_concrete' if dy == 2 or x in (x0, x1) and z in (z0, z1) else 'white_stained_glass_pane')


def office(p, box, y, rooms=True):
    level = y
    y += 1
    x0, z0, x1, z1 = box.x0 + 1, box.z0 + 1, box.x1 - 1, box.z1 - 1
    if rooms and x1 - x0 > 14:
        glass_room(p, x0, z0, x0 + 6, z0 + 5, y, 'south')
        p.place('wooden_table', x0 + 3, y, z0 + 2)
        p.mod('computer_monitor', x0 + 3, y + 1, z0 + 2, 'south', lit='false')
        p.place('office_chair', x0 + 3, y, z0 + 3, 'north')
        p.place('filing_cabinet', x0 + 1, y, z0 + 1, 'south')
        p.place('filing_cabinet', x0 + 2, y, z0 + 1, 'south')
        p.place('armchair', x0 + 5, y, z0 + 4, 'west')
        glass_room(p, x1 - 7, z1 - 6, x1, z1, y, 'north')
        for t in range(x1 - 5, x1 - 1):
            p.place('wooden_table', t, y, z1 - 3)
            p.place('office_chair', t, y, z1 - 4, 'south')
            p.place('office_chair', t, y, z1 - 2, 'north')
    for zz in range(z0 + 2, z1 - 2, 5):
        for xx in range(x0 + 1, x1 - 1, 3):
            if p.chance(0.2):
                continue
            for t in (xx, xx + 1):
                desk(p, t, y, zz, 'north')
                desk(p, t, y, zz + 1, 'south')
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            if p.chance(0.07):
                p.place('filing_cabinet', x, y, z, 'south' if z == z0 else 'north')
            elif p.chance(0.05):
                p.item(p.R.choice(PLANTS), x, y, z)
    scatter_mess(p, x0, z0, x1, z1, y, papers=8)
    lamps(p, box, level)


def scatter_mess(p, x0, z0, x1, z1, y, papers=4, blood=2, corpses=1, debris=3, chest=0.12, loot_table=CITY_LOOT):
    p.scatter(x0, z0, x1, z1, y, ['scattered_papers'], papers)
    for _ in range(blood):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.free(x, y, z):
            p.blood(x, y, z)
    for _ in range(corpses):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.chance(0.6) and p.free(x, y, z):
            p.mod(p.R.choice(CORPSES), x, y, z, p.R.choice(HORIZ))
            p.keep.add((x, y, z))
    for _ in range(debris):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.free(x, y, z):
            p.slab(x, y, z, p.R.choice(DEBRIS_SLABS))
    if p.chance(chest):
        for _ in range(30):
            x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
            if p.free(x, y, z):
                p.chest(x, y, z, p.R.choice(HORIZ), loot_table)
                break


def partition(p, x, y, z, wall):
    if (x, z) in p.no_furniture or not full(p.get(x, y - 1, z)):
        return
    for dy in range(3):
        if p.get(x, y + dy, z) is None:
            p.set(x, y + dy, z, wall)


def opening(p, x, y, z, door=None, facing='north'):
    p.set(x, y, z, None)
    p.set(x, y + 1, z, None)
    if door:
        p.door(x, y, z, facing, open_=p.chance(0.6), block=door)


def apartment_floor(p, box, y, g, core, wall='white_concrete', floor='spruce_planks', door='spruce_door', bed='red_bed', rug='gray_carpet'):
    level = y
    y += 1
    x0, z0, x1, z1 = box.x0 + 1, box.z0 + 1, box.x1 - 1, box.z1 - 1
    cx0, cz0, cx1, cz1 = core.sx - 3, core.sz - 3, core.sx + 10, core.sz + 10
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if p.get(x, y - 1, z) is not None and not (cx0 <= x <= cx1 and cz0 <= z <= cz1):
                p.set(x, y - 1, z, floor)
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if x in (cx0, cx1) or z in (cz0, cz1):
                partition(p, x, y, z, wall)
    sides = [(x0, z0, cx0 - 1, z1, 'east', cx0), (cx1 + 1, z0, x1, z1, 'west', cx1), (cx0, z0, cx1, cz0 - 1, 'south', cz0),
             (cx0, cz1 + 1, cx1, z1, 'north', cz1)]
    for ux0, uz0, ux1, uz1, inner, ring in sides:
        if ux1 - ux0 >= 2 and uz1 - uz0 >= 2:
            units(p, ux0, uz0, ux1, uz1, y, inner, ring, wall, door, bed, rug)
    for d in ((cx0, core.door(g)[1]), (cx1, core.door(g)[1]), (core.sx + 2, cz1)):
        opening(p, d[0], y, d[1])
    lamps(p, box, level, step=7, off=0.45)


def units(p, x0, z0, x1, z1, y, inner, ring, wall, door, bed, rug):
    along_x = inner in ('north', 'south')
    lo, hi = (x0, x1) if along_x else (z0, z1)
    cuts = list(range(lo + 6, hi - 3, 7))
    for c in cuts:
        for t in range(z0, z1 + 1) if along_x else range(x0, x1 + 1):
            partition(p, *((c, y, t) if along_x else (t, y, c)), wall)
    bounds = [lo - 1] + cuts + [hi + 1]
    for a, b in zip(bounds, bounds[1:]):
        if b - a < 4:
            continue
        mid = (a + b) // 2
        dx, dy_, dz = (mid, y, ring) if along_x else (ring, y, mid)
        if p.get(dx, y, dz) is not None and (dx, dz) not in p.no_furniture:
            opening(p, dx, y, dz, door if p.chance(0.65) else None, OPP[inner])
        room = (a + 1, z0, b - 1, z1) if along_x else (x0, a + 1, x1, b - 1)
        dwelling(p, *room, y, bed, rug)


def wall_slots(p, x0, z0, x1, z1, y):
    ring = [(x, z0, 'south') for x in range(x0, x1 + 1)] + [(x1, z, 'west') for z in range(z0 + 1, z1 + 1)]
    ring += [(x, z1, 'north') for x in range(x1 - 1, x0 - 1, -1)] + [(x0, z, 'east') for z in range(z1 - 1, z0, -1)]
    slots = []
    for x, z, f in ring:
        bx, bz = STEP[OPP[f]]
        back = p.get(x + bx, y, z + bz) or ''
        if not (full(back) or back.endswith('pane')):
            continue
        near_gap = False
        for ax, az in STEP.values():
            n = p.get(x + ax, y, z + az)
            outside = not (x0 <= x + ax <= x1 and z0 <= z + az <= z1)
            if n and n.endswith('_door') or outside and n is None:
                near_gap = True
        if not near_gap:
            slots.append((x, z, f))
    return slots


def dwelling(p, x0, z0, x1, z1, y, bed='red_bed', rug='gray_carpet'):
    slots = wall_slots(p, x0, z0, x1, z1, y)
    p.R.shuffle(slots)
    order = ['bed', 'kitchen', 'sofa', 'fridge', 'wardrobe', 'tv', 'table', 'armchair', 'plant', 'chest']
    used = set()
    for item in order:
        for x, z, f in slots:
            if (x, z) in used or not p.free(x, y, z):
                continue
            if furnish(p, item, x, y, z, f, slots, used, bed):
                break
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 1):
            if p.free(x, y, z) and p.chance(0.85):
                p.set(x, y, z, rug)
    scatter_mess(p, x0, z0, x1, z1, y, papers=1, blood=1, corpses=1, debris=1, chest=0.0)


def furnish(p, item, x, y, z, f, slots, used, bed):
    dx, dz = STEP[f]
    lx, lz = STEP[CW[f]]
    if item == 'bed':
        if not p.free(x + dx, y, z + dz):
            return False
        p.set(x, y, z, bed, facing=OPP[f], part='head', occupied='false')
        p.set(x + dx, y, z + dz, bed, facing=OPP[f], part='foot', occupied='false')
        p.keep |= {(x, y, z), (x + dx, y, z + dz)}
        used |= {(x, z), (x + dx, z + dz)}
        return True
    if item in ('wardrobe', 'fridge'):
        if p.get(x, y + 1, z) is not None:
            return False
        p.tall(item, x, y, z, f)
        p.keep |= {(x, y, z), (x, y + 1, z)}
    elif item == 'kitchen':
        run = [(x, z)] + [(x + lx * i, z + lz * i) for i in (1, 2) if (x + lx * i, z + lz * i, f) in slots and p.free(x + lx * i, y, z + lz * i)]
        if len(run) < 2:
            return False
        for i, (rx, rz) in enumerate(run):
            p.place(('kitchen_counter', 'kitchen_sink', 'stove')[i], rx, y, rz, f)
            used.add((rx, rz))
    elif item == 'sofa':
        p.place('sofa', x, y, z, f)
        if (x + lx, z + lz, f) in slots and p.place('sofa', x + lx, y, z + lz, f):
            used.add((x + lx, z + lz))
    elif item == 'tv':
        if p.chance(0.5):
            p.place('lcd_tv', x, y, z, f, lit='false')
        else:
            p.place('broken_lcd_tv', x, y, z, f)
    elif item == 'table':
        p.place('wooden_table', x, y, z, f)
        p.place('wooden_chair', x + dx, y, z + dz, OPP[f])
    elif item == 'plant':
        p.item(p.R.choice(PLANTS), x, y, z)
    elif item == 'chest':
        if not p.chance(0.4):
            return False
        p.chest(x, y, z, f, HOUSE_LOOT)
    elif item == 'armchair':
        p.place('armchair', x, y, z, f)
    used.add((x, z))
    return True


def hang(p, name, x, y, z, facing, backing):
    bx, bz = STEP[OPP[facing]]
    for cx, cy, cz in p.cells(x, y, z, facing, footprint(name)):
        p.set(cx, cy, cz, None)
        p.set(cx + bx, cy, cz + bz, backing)
    p.mod(name, x, y, z, facing)
    p.keep.add((x, y, z))


def shatter(p, rate, region=None):
    for (x, y, z), (name, _) in list(p.blocks.items()):
        if name in GLASS and (x, y, z) not in p.keep and p.R.random() < rate and (region is None or region(x, y, z)):
            p.set(x, y, z, None)


def blast(p, cx, cy, cz, r, rubble=0.6, squash=1.0):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for y in range(max(1, int(cy - r * squash - 1)), int(cy + r * squash + 2)):
            for z in range(int(cz - r - 1), int(cz + r + 2)):
                d = ((x - cx) ** 2 + ((y - cy) / squash) ** 2 + (z - cz) ** 2) ** 0.5
                if d < r - 0.5 + p.R.random() and (x, z) not in p.spare:
                    p.set(x, y, z, None)
                    p.keep.discard((x, y, z))
    for x in range(int(cx - r), int(cx + r + 1)):
        for z in range(int(cz - r), int(cz + r + 1)):
            if (x, z) in p.spare:
                continue
            for y in range(int(cy + r * squash) + 1, 0, -1):
                if p.get(x, y, z) is None and full(p.get(x, y - 1, z)):
                    if p.R.random() < rubble * 0.4:
                        pile(p, x, y, z)
                    break


def pile(p, x, y, z):
    if p.chance(0.45):
        p.set(x, y, z, p.R.choice(DEBRIS))
    else:
        p.slab(x, y, z, p.R.choice(DEBRIS_SLABS))


def scorch(p, test, rate=0.85):
    for (x, y, z), (name, props) in list(p.blocks.items()):
        if not test(x, y, z):
            continue
        r = p.R.random()
        short = name.split(':')[-1]
        if name.startswith('deadmeridian:'):
            if 'part' not in props and not short.startswith(('blood', 'corpse')) and r < 0.6:
                p.set(x, y, z, None)
        elif short.endswith(WOODEN) or short == 'bookshelf':
            if r < 0.5 or not short.endswith(('_planks', '_log', '_wood')):
                p.set(x, y, z, None)
            else:
                p.set(x, y, z, 'black_terracotta' if r < 0.8 else 'coal_block')
        elif name in BURNT and r < rate:
            p.set(x, y, z, BURNT[name] if r < rate * 0.7 else p.R.choice(['black_concrete', 'gray_concrete', 'coal_block', 'blackstone']))
        elif name in GLASS:
            p.set(x, y, z, None)


def soot(p, test, rate=0.25):
    for (x, y, z), (name, _) in list(p.blocks.items()):
        if test(x, y, z) and full(name) and p.R.random() < rate and (x, y, z) not in p.keep:
            p.set(x, y, z, p.R.choice(['black_concrete', 'gray_concrete', 'black_terracotta', 'blackstone']))


def interior_decay(p, x0, y0, z0, x1, y1, z1, moss=0.03, web=0.015, rubble=0.02):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(max(1, y0), y1 + 1):
                if p.get(x, y, z) is not None or (x, y, z) in p.keep or (x, z) in p.no_furniture:
                    continue
                below, above = p.get(x, y - 1, z), p.get(x, y + 1, z)
                r = p.R.random()
                if full(below) and r < moss:
                    p.set(x, y, z, 'moss_carpet')
                elif full(below) and r < moss + rubble:
                    p.slab(x, y, z, p.R.choice(DEBRIS_SLABS))
                elif full(above) and r < web:
                    p.set(x, y, z, 'cobweb')


def vines(p, rate=0.04, walls=None, longest=8):
    for (x, y, z), (name, _) in list(p.blocks.items()):
        if y < 2 or not full(name) or walls and name not in walls or p.R.random() > rate:
            continue
        for d, (dx, dz) in STEP.items():
            vx, vz = x + dx, z + dz
            if not p.inside(vx, vz) or p.get(vx, y, vz) is not None:
                continue
            for i in range(p.R.randint(2, longest)):
                yy = y - i
                if yy < 1 or p.get(vx, yy, vz) is not None:
                    break
                p.set(vx, yy, vz, 'vine', **{f: 'true' if f == OPP[d] else 'false' for f in ('north', 'south', 'east', 'west', 'up')})
            break


def roof_moss(p, box, rate=0.2):
    y = box.top + 1
    for x in range(box.x0 + 1, box.x1):
        for z in range(box.z0 + 1, box.z1):
            if p.get(x, y, z) is None and full(p.get(x, y - 1, z)) and p.n(x, z, 4, 77) < rate:
                p.set(x, y, z, 'moss_carpet')


def rubble_heap(p, cx, cz, rx, rz, height, y0=1, test=None):
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
            if not p.inside(x, z) or test and not test(x, z):
                continue
            d = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
            if d > 1:
                continue
            h = int(round(height * (1 - d) ** 0.8 + p.R.random() * 1.2 - 0.6))
            for y in range(y0, y0 + max(0, h)):
                if p.get(x, y, z) is None:
                    p.set(x, y, z, p.R.choice(DEBRIS + ['stone_bricks', 'cracked_stone_bricks', 'light_gray_concrete']))
            top = y0 + max(0, h)
            if p.get(x, top, z) is None and full(p.get(x, top - 1, z)) and p.chance(0.35):
                if p.chance(0.15):
                    p.set(x, top, z, 'iron_bars')
                else:
                    p.slab(x, top, z, p.R.choice(DEBRIS_SLABS))


def car(p, name, x, z, facing, y=1):
    W, H, L = VEHICLE_SIZES[name]
    cells = []
    for k in range(L):
        for i in range(W):
            dx, dz = i - (W - 1) // 2, k
            ox, oz = {'north': (dx, dz), 'east': (-dz, dx), 'south': (-dx, -dz), 'west': (dz, -dx)}[facing]
            cells.append((x + ox, z + oz))
    for cx, cz in cells:
        if not (0 < cx < p.size[0] - 1 and 0 < cz < p.size[2] - 1) or not full(p.get(cx, y - 1, cz)):
            return False
        if any(p.get(cx, y + j, cz) is not None for j in range(H)):
            return False
    p.vehicle(name, x, y, z, facing)
    return True


def survivors(p, x0, z0, x1, z1, y):
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    p.set(cx, y, cz, 'campfire', lit='false', signal_fire='false', facing='north', waterlogged='false')
    p.keep.add((cx, y, cz))
    for f in HORIZ:
        dx, dz = STEP[f]
        p.place('stool' if p.chance(0.5) else 'wooden_chair', cx + dx * 2, y, cz + dz * 2, OPP[f])
    for dx, dz in ((-3, -3), (3, -3), (-3, 3)):
        if p.free(cx + dx, y, cz + dz) and p.free(cx + dx, y, cz + dz + 1):
            p.cot('military_cot', cx + dx, y, cz + dz, 'south')
            p.keep |= {(cx + dx, y, cz + dz), (cx + dx, y, cz + dz + 1)}
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            if p.chance(0.35):
                p.place('sandbag', x, y, z, 'north')
    p.place('ammo_crate', cx + 3, y, cz - 1, 'west')
    p.place('jerry_can', cx + 3, y, cz, 'west')
    if p.free(cx - 3, y, cz):
        p.chest(cx - 3, y, cz, 'east', CITY_LOOT)
    if full(p.get(x0 - 1, y + 1, cz)):
        p.wall_writing(p.R.choice(['help', 'stay_away', 'no_way_out']), x0, y + 1, cz, 'east')


def write_loot():
    for name in ('city', 'city_police', 'city_store'):
        loot(name)
