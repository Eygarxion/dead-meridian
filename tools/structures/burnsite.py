import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import burnpit as bp
from arch import Grid, Site, furnish
from city_lib import shatter
from kit import DATA, HORIZ, OPP, PREV, STEP, VEHICLE_SIZES, Struct, full

M = bp.M
NS = bp.NS
SUB = 3
g = SUB
CLEAR = 10
BUILT = {}
STORE = NS + 'chests/nuclear_storage'
QUARTERS = NS + 'chests/nuclear_quarters'
POLICE = NS + 'chests/city_police'
WRECKS = ['sedan_crashed', 'sedan_burnt', 'hatchback_stripped', 'hatchback_overgrown', 'suv_black_burnt', 'offroad_flipped', 'taxi', 'sedan_blue']
CONTAINERS = ['container_red', 'container_blue', 'container_green', 'container_orange', 'container_gray']
LITTER = ['debris', 'debris', 'dead_leaves', 'dead_leaves', 'broken_glass', 'scattered_papers', 'shell_casings', 'blood_pool']


class Yard(Site):
    def __init__(self, name, sx, sz, seed, sy=18):
        super().__init__(bp.ROOT + name, sx, sy + SUB, sz, seed)
        self.name = name

    def ground(self, fn):
        sx, _, sz = self.size
        for x in range(sx):
            for z in range(sz):
                self.set(x, 0, z, 'stone')
                self.set(x, 1, z, 'dirt')
                self.set(x, 2, z, 'dirt')
                self.set(x, g, z, fn(x, z))

    def open(self, x, z, y=None):
        y = g + 1 if y is None else y
        return self.inside(x, z) and self.get(x, y, z) is None and (x, y, z) not in self.keep and (x, z) not in self.no_furniture and full(self.get(x, y - 1, z))

    def park(self, name, x, z, facing, y=None):
        y = g + 1 if y is None else y
        w, h, length = VEHICLE_SIZES[name]
        cells = []
        for k in range(length):
            for i in range(w):
                dx, dz = i - (w - 1) // 2, k
                ox, oz = {'north': (dx, dz), 'east': (-dz, dx), 'south': (-dx, -dz), 'west': (dz, -dx)}[facing]
                cells.append((x + ox, z + oz))
        if any(not self.open(cx, cz, y) for cx, cz in cells):
            return False
        self.vehicle(name, x, y, z, facing)
        self.no_furniture |= set(cells)
        return True

    def prop(self, name, x, z, facing=None, y=None):
        y = g + 1 if y is None else y
        if not self.open(x, z, y):
            return False
        self.mod(name, x, y, z, facing or self.R.choice(HORIZ))
        self.keep.add((x, y, z))
        return True

    def litter(self, count, box=None):
        sx, _, sz = self.size
        x0, z0, x1, z1 = box or (1, 1, sx - 2, sz - 2)
        for _ in range(count):
            x, z = self.R.randint(x0, x1), self.R.randint(z0, z1)
            if self.open(x, z):
                self.mod(self.R.choice(LITTER), x, g + 1, z, self.R.choice(HORIZ))

    def wall(self, x, z, k):
        n = self.n(k, 0, 5, 3)
        if n > 0.86:
            if n < 0.9:
                self.set(x, g + 1, z, 'cobblestone')
            return
        post = k % 6 == 0
        for y in range(g + 1, g + (5 if post else 4)):
            self.set(x, y, z, 'light_gray_concrete' if post else M + 'sooty_concrete' if self.n(k, y, 3, 8) > 0.66 else 'gray_concrete')
        if not post:
            self.mod('barbed_wire', x, g + 4, z, 'north')
        self.no_furniture.add((x, z))

    def crate(self, x0, z0, length, block, along='z', y=None, open_end=False):
        y = g + 1 if y is None else y
        cells = [((x0 + j, z0 + i) if along == 'z' else (x0 + i, z0 + j), i, j) for i in range(length) for j in range(3)]
        if y == g + 1 and any(not self.open(x, z) for (x, z), _, _ in cells):
            return False
        for (x, z), i, j in cells:
            for dy in range(3):
                end = i in (0, length - 1)
                side = j in (0, 2) or dy in (0, 2)
                if end and open_end and i == length - 1 and not side:
                    self.keep.add((x, y + dy, z))
                    continue
                if side or end:
                    self.set(x, y + dy, z, M + ('container_door' if end and not side and i == 0 else block))
                else:
                    self.keep.add((x, y + dy, z))
            self.no_furniture.add((x, z))
        return True

    def bales(self, x0, z0, x1, z1, tall=3):
        for x in range(x0, x1, 3):
            for z in range(z0, z1, 3):
                h = self.R.randint(0, tall)
                if all(self.open(x + dx, z + dz) for dx in (0, 1) for dz in (0, 1)):
                    for dy in range(h):
                        for dx in (0, 1):
                            for dz in (0, 1):
                                self.set(x + dx, g + 1 + dy, z + dz, M + 'scrap_bale', axis='y')
                                self.no_furniture.add((x + dx, z + dz))

    def heap(self, cx, cz, r, h, mats, seed=0):
        sx, _, sz = self.size
        bp.heap(self, cx, cz, r, h, g + 1, mats, seed=seed, clip=lambda x, z: 1 <= x < sx - 1 and 1 <= z < sz - 1 and (x, z) not in self.no_furniture)

    def finish_yard(self, jigs):
        self.grow(0.12)
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check() if self.entry else {'rooms': 0, 'bad': [], 'connections': '-', 'decor': '-'}
        sx, sy, sz = self.size
        tops = {}
        for (x, y, z), b in self.blocks.items():
            if b[0] != 'air':
                tops[(x, z)] = max(tops.get((x, z), 0), y)
        for x in range(sx):
            for z in range(sz):
                for y in range(g + 1, sy):
                    if (x, y, z) not in self.blocks:
                        self.blocks[(x, y, z)] = ('air', {})
        for x, y, z, front, kind in jigs:
            bp.jig(self, x, y, z, front, kind, 'minecraft:empty')
        Struct.save(self, os.path.join(DATA, 'structure', self.path + '.nbt'))
        BUILT[self.name] = self
        bad = report.get('bad') or []
        print('%-12s %3dx%2dx%3d rooms %2d bad %d conn %s decor %s' % (self.name, sx, sy, sz, report.get('rooms', 0), len(bad), report.get('connections'), report.get('decor')),
              bad if bad else '')
        return report


def dirt(p, lane=None):
    def fn(x, z):
        n = p.n(x, z, 5, 4)
        if lane and lane(x, z):
            return 'gravel' if n > 0.86 else 'cobblestone' if n > 0.78 else 'gray_concrete' if n > 0.3 else 'light_gray_concrete'
        return 'grass_block' if n < 0.22 else 'coarse_dirt' if n < 0.62 else 'gravel' if n < 0.8 else 'dirt'
    return fn


def shed(p, x0, z0, w, d, kind, door, loot, h=5, wall=M + 'corrugated_panel'):
    grid = Grid(w, d, kind)
    grid.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1).put('D', door)
    p.loot = loot
    rooms = p.storey(g, h, x0, z0, grid, wall=wall, floor='gray_concrete', glass=bp.GLASS, door='iron_door')
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.set(x, g + h, z, M + 'rusted_panel' if p.n(x, z, 2, 6) > 0.7 else M + 'corrugated_panel')
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            if edge and p.get(x, g + 1, z) not in (None, 'iron_door'):
                p.set(x, g + 1, z, 'gray_concrete')
                if (x + z) % 4 == 1 and p.get(x, g + 3, z) == wall and not (x in (x0, x0 + w - 1) and z in (z0, z0 + d - 1)):
                    p.set(x, g + 3, z, bp.GLASS)
            p.no_furniture.add((x, z)) if edge else None
    for room in rooms:
        furnish(p, room)
    return rooms


def gantry(p, x0, x1, z, h=9):
    for x in (x0, x1):
        for y in range(g + 1, g + h + 1):
            p.set(x, y, z, 'polished_deepslate' if y < g + h else 'yellow_terracotta')
        p.no_furniture.add((x, z))
    for x in range(x0, x1 + 1):
        p.set(x, g + h, z, 'yellow_terracotta' if (x // 2) % 3 else 'black_terracotta')
    cx = (x0 + x1) // 2
    for y in range(g + 5, g + h):
        p.set(cx, y, z, 'chain', axis='y', waterlogged='false')
    p.mod('crane_hook', cx, g + 4, z, 'north')
    p.set(cx, g + 3, z, M + 'scrap_bale', axis='y')
    for y in (g + 1, g + 2):
        if p.get(cx, y, z) is None:
            p.set(cx, y, z, M + 'scrap_bale', axis='y')
    p.no_furniture.add((cx, z))


def crusher(p, x0, z0):
    for x in range(x0, x0 + 7):
        for z in range(z0, z0 + 5):
            edge = x in (x0, x0 + 6) or z in (z0, z0 + 4)
            for y in range(g + 1, g + 6):
                dy = y - g
                b = 'black_concrete' if dy == 1 else M + 'hazard_block' if dy == 3 and edge else M + 'rusted_panel' if p.n(x + z, y, 2, 12) > 0.6 else M + 'metal_panel'
                if dy == 5 and not edge:
                    b = M + 'metal_grate'
                p.set(x, y, z, b)
            p.no_furniture.add((x, z))
    for k in range(1, 7):
        if p.open(x0 + 6 + k, z0 + 2):
            p.mod('conveyor_belt', x0 + 6 + k, g + 1, z0 + 2, 'east')
            p.no_furniture.add((x0 + 6 + k, z0 + 2))
            if k % 3 == 0:
                p.set(x0 + 6 + k, g + 2, z0 + 2, M + 'scrap_bale', axis='y')
    p.prop('control_panel', x0 + 3, z0 + 5, 'south')
    p.mount('hazard_sign', x0 + 1, g + 2, z0 + 5, 'south')
    p.bales(x0 + 9, z0 + 4, x0 + 13, z0 + 8, tall=2)


def west(variant):
    SX, SZ = 30, 101
    p = Yard('west_%d' % variant, SX, SZ, 9100 + variant)
    p.ground(dirt(p, lambda x, z: 23 <= x <= 28))
    for z in range(SZ):
        p.wall(0, z, z)
    for x in range(1, SX):
        p.wall(x, 0, x)
    for z in (50, 86, 12):
        for x in (27, 28, 29):
            p.no_furniture.add((x, z))
    slots = [10, 24, 38, 52, 66, 80, 93]
    features = ['heap', 'cars', 'bales', 'crusher', 'shed', 'crates', 'tires']
    p.R.shuffle(features)
    for z, feature in zip(slots, features):
        if feature == 'heap':
            gantry(p, 3, 19, z)
            p.park('wheel_loader', 16, z + 2, 'north')
            p.heap(8, z + 1, 5.5, 6, bp.RUST, seed=z)
            p.heap(15, z - 2, 4, 4, bp.RUST, seed=z + 3)
        elif feature == 'cars':
            names = p.R.sample(WRECKS, 5)
            for k, (x, f) in enumerate(((4, 'north'), (8, 'south'), (12, 'north'), (16, 'south'), (20, 'north'))):
                p.park(names[k], x, z - 2 if f == 'north' else z + 2, f)
            p.park(p.R.choice(WRECKS[:4]), 8, z - 2, 'north', y=g + 3) if p.get(8, g + 2, z - 1) else None
            p.heap(19, z + 4, 2.5, 2, bp.RUST, seed=z)
        elif feature == 'bales':
            p.bales(3, z - 5, 21, z + 5)
        elif feature == 'crusher':
            crusher(p, 3, z - 3)
        elif feature == 'shed':
            shed(p, 3, z - 4, 11, 8, 's', (10, 4), STORE)
            p.heap(18, z, 3, 3, bp.RUST, seed=z)
            p.mount('wall_light', 14, g + 3, z, 'east')
        elif feature == 'crates':
            p.crate(3, z - 5, 8, p.R.choice(CONTAINERS), open_end=True)
            p.crate(8, z - 4, 8, p.R.choice(CONTAINERS))
            p.crate(8, z - 4, 8, p.R.choice(CONTAINERS), y=g + 4)
            p.crate(14, z - 5, 8, p.R.choice(CONTAINERS), open_end=True)
            p.chest(4, g + 2, z - 4, 'south', STORE)
            p.chest(15, g + 2, z - 4, 'south', bp.LOOT)
        else:
            for cx, cz in ((5, z - 3), (11, z + 2), (17, z - 2), (8, z + 4)):
                p.heap(cx, cz, 2.4, 3, ['black_concrete', 'black_terracotta', 'black_concrete', 'gray_terracotta'], seed=cx + cz)
            for x, zz in ((14, z + 3), (15, z + 3), (14, z + 4), (20, z - 4), (3, z + 1)):
                p.prop('oil_drum', x, zz)
            p.prop('dumpster', 19, z + 2)
    for z in range(8, SZ - 4, 13):
        p.prop('street_lamp', 22, z, 'east') if z not in (86, 12) else None
    for name, x, z in (('corpse_legless', 25, 30), ('corpse_bitten', 24, 71), ('shopping_cart', 26, 44), ('trash_bin', 23, 60), ('traffic_cone', 25, 90)):
        p.prop(name, x, z)
    p.litter(90)
    p.entry = (28, g + 1, 50)
    return p.finish_yard([(SX - 1, g + 1, 50, 'east', 'west')])


def garage(p, x0, z0, variant):
    w, d, h = 20, 42, 9
    grid = Grid(w, d, 'W')
    grid.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    grid.h(28, 0, w - 1).fill(1, 29, 7, 40, 's').v(8, 28, d - 1).fill(9, 29, 13, 40, 'p').v(14, 28, d - 1).fill(15, 29, 18, 40, 'U')
    grid.put('D', (4, 28), (11, 28), (16, 28))
    for r0 in (3, 11, 19):
        for r in range(r0, r0 + 6):
            grid.put('O', (0, r))
    p.loot = STORE
    rooms = p.storey(g, h, x0, z0, grid, wall='light_gray_concrete', floor='gray_concrete', glass=bp.GLASS, door='iron_door')
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            p.set(x, g + h, z, M + 'rusted_panel' if p.n(x, z, 3, 16) > 0.75 else M + 'corrugated_panel')
            if edge:
                k = x if z in (z0, z0 + d - 1) else z
                for y in range(g + 1, g + h):
                    cur = p.get(x, y, z)
                    if cur is None and y - g >= 5:
                        cur = 'x'
                    if cur is not None and cur != 'iron_door':
                        b = bp.facade(p, x, bp.G + (y - g), z, k, bands=(6, 7))
                        if y - g <= 4 and p.get(x, y, z) is None:
                            continue
                        p.set(x, y, z, b or bp.GLASS)
                p.set(x, g + h + 1, z, 'polished_deepslate')
                p.no_furniture.add((x, z))
    for r0 in (3, 11, 19):
        for y in range(g + 1, g + 7):
            for r in (r0 - 1, r0 + 6):
                p.set(x0, y, z0 + r, M + 'hazard_block')
        closed = p.R.choice([0, 0, 2, 3])
        for r in range(r0, r0 + 6):
            p.set(x0, g + 6, z0 + r, M + 'hazard_block')
            for y in range(g + 1, g + 6):
                if g + 6 - y <= closed:
                    p.set(x0, y, z0 + r, M + 'metal_panel')
                else:
                    p.set(x0, y, z0 + r, None)
                    p.keep.add((x0, y, z0 + r))
    for z in range(z0 + 6, z0 + 28, 7):
        bp.truss(p, g + h - 1, x0 + 1, x0 + w - 2, z, depth=2)
    hall = max(rooms, key=lambda r: len(r.cells))
    rides = ['truck_cab', 'suv_black', 'hatchback_stripped', 'military_jeep', 'offroad_tan', 'sedan_blue']
    p.R.shuffle(rides)
    for k, r0 in enumerate((3, 11, 19)):
        zc = z0 + r0 + 3
        if p.chance(0.8):
            if p.park(rides[k], x0 + 5, zc, 'west'):
                for x in range(x0 + 3, x0 + 11):
                    for dz in (-2, 2):
                        p.set(x, g, zc + dz, M + 'hazard_block') if p.get(x, g + 1, zc + dz) is None else None
                top = VEHICLE_SIZES[rides[k]][1]
                if k == 1:
                    for y in range(g + top + 2, g + h - 3):
                        p.set(x0 + 6, y, zc, 'chain', axis='y', waterlogged='false')
                    p.mod('crane_hook', x0 + 6, g + top + 1, zc, 'north')
    east = x0 + w - 2
    for z in range(z0 + 2, z0 + 27):
        name = ['metal_table', 'metal_table', None, 'locker', 'store_shelf', None, 'generator', None, 'oil_drum', 'metal_table', None, 'locker'][z % 12]
        if name and p.fits(hall, [(east, z)]):
            p.item(hall, name, east, z, 'west')
    for x in range(x0 + 3, x0 + w - 3, 4):
        if p.fits(hall, [(x, z0 + 1)]):
            p.item(hall, p.R.choice(['store_shelf', 'oil_drum', 'jerry_can', 'hazard_barrel']), x, z0 + 1, 'south')
    for x, z in ((x0 + 13, z0 + 5), (x0 + 14, z0 + 5), (x0 + 13, z0 + 13), (x0 + 14, z0 + 21), (x0 + 12, z0 + 25)):
        if p.fits(hall, [(x, z)]):
            p.item(hall, p.R.choice(['oil_drum', 'jerry_can', 'traffic_cone', 'trash_bin']), x, z, p.R.choice(HORIZ))
    if p.fits(hall, [(east, z0 + 27)]):
        p.chest(east, g + 1, z0 + 27, 'west', STORE)
    for z in range(z0 + 4, z0 + 27, 6):
        p.mount('wall_light' if z % 4 else 'emergency_lamp', east, g + 5, z, 'west')
    p.mount('hazard_sign', x0 + 1, g + 3, z0 + 9, 'east')
    p.mount('industrial_fan', x0 + 10, g + 6, z0 + 1, 'south')
    p.lights(hall, step=6)
    p.mess(hall, papers=8, blood=3, bodies=1)
    for room in rooms:
        if room is not hall:
            p.loot = QUARTERS if room.kind == 'U' else STORE
            furnish(p, room)


def tank(p, x0, z0):
    for x in range(x0, x0 + 4):
        for z in range(z0, z0 + 8):
            for y in range(g + 1, g + 5):
                corner = x in (x0, x0 + 3) and y in (g + 1, g + 4)
                if corner:
                    continue
                if y == g + 1 and z not in (z0 + 1, z0 + 6):
                    continue
                band = z in (z0 + 2, z0 + 5)
                p.set(x, y, z, 'gray_concrete' if y == g + 1 else M + 'hazard_block' if band else 'white_concrete' if p.n(x + y, z, 2, 18) > 0.3 else M + 'rusted_panel')
            p.no_furniture.add((x, z))


def east(variant):
    SX, SZ = 30, 101
    p = Yard('east_%d' % variant, SX, SZ, 9200 + variant)
    p.ground(dirt(p, lambda x, z: x <= 7 or z >= 52))
    for z in range(SZ):
        p.wall(SX - 1, z, z)
    for x in range(SX - 1):
        p.wall(x, 0, x)
    flip = variant % 2 == 1
    gz = 52 if flip else 5
    yz = 3 if flip else 52
    garage(p, 8, gz, variant)
    for z in (50, 86, 12):
        for x in (0, 1, 2):
            p.no_furniture.add((x, z))
    rows = [yz + 4, yz + 16, yz + 28, yz + 38]
    kinds = ['stack', 'open', 'tank', 'bales']
    p.R.shuffle(kinds)
    for z, kind in zip(rows, kinds):
        if kind == 'stack':
            a, b, c = p.R.sample(CONTAINERS, 3)
            p.crate(10, z, 8, a)
            p.crate(14, z, 8, b)
            p.crate(12, z, 8, c, y=g + 4)
            p.crate(20, z, 8, a, open_end=True)
            p.chest(21, g + 2, z + 1, 'south', STORE)
        elif kind == 'open':
            p.crate(10, z, 9, p.R.choice(CONTAINERS), along='x', open_end=True)
            p.crate(10, z + 5, 9, p.R.choice(CONTAINERS), along='x')
            p.chest(11, g + 2, z + 1, 'east', bp.LOOT)
            p.park('garbage_truck', 24, z + 1, 'north')
        elif kind == 'tank':
            tank(p, 10, z)
            tank(p, 16, z)
            for x in (22, 23, 24):
                p.prop('oil_drum', x, z + 2)
                p.prop('jerry_can', x, z + 4)
            p.prop('hazard_barrel', 22, z + 6)
        else:
            p.bales(10, z, 26, z + 8, tall=3)
    for z in range(8, SZ - 4, 13):
        p.prop('street_lamp', 6, z, 'west') if z not in (86, 12) else None
    for name, x, z in (('corpse_soldier', 3, 34), ('sandbag', 2, 60), ('sandbag', 3, 60), ('sandbag', 4, 60), ('ammo_crate', 3, 61), ('corpse_torso', 5, 77), ('trash_bin', 2, 20)):
        p.prop(name, x, z, 'north' if name == 'sandbag' else None)
    p.litter(80)
    p.entry = (1, g + 1, 50)
    return p.finish_yard([(0, g + 1, 50, 'west', 'east')])


def admin(p, x0, z0, variant):
    w, d, h = 36, 24, 6
    lo = Grid(w, d, 'c')
    lo.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    lo.h(9, 0, 25).fill(1, 1, 14, 8, 'k').v(15, 0, 9).fill(16, 1, 24, 8, 'K').put('D', (7, 9), (20, 9))
    lo.v(25, 0, 9).fill(26, 1, 34, 5, 'G').h(6, 25, 35).put('D', (30, 6)).fill(26, 7, 34, 16, 'l').v(25, 6, 9).v(25, 14, 23).put('O', (25, 11), (25, 12))
    lo.h(14, 0, 25).fill(1, 15, 8, 22, 'U').v(9, 14, 23).fill(10, 15, 17, 22, 'I').v(18, 14, 23).put('D', (4, 14), (13, 14), (21, 14))
    lo.fill(19, 15, 24, 19, 'w').h(20, 19, 24).put('D', (20, 20), (23, 20)).fill(19, 21, 21, 22, 't').v(22, 21, 22).fill(23, 21, 24, 22, 't')
    lo.h(17, 25, 35).put('O', (30, 17), (31, 17)).fill(26, 18, 34, 22, 'c')
    lo.put('O', (35, 11), (35, 12))
    up = Grid(w, d, 'c')
    up.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    north = ['o', 'e'] if variant % 2 == 0 else ['m', 'o']
    south = ['m', 'a'] if variant % 2 == 0 else ['a', 'p']
    up.h(9, 0, 35).fill(1, 1, 24, 8, north[0]).v(25, 0, 9).fill(26, 1, 34, 8, north[1]).put('D', (12, 9), (30, 9))
    up.h(14, 0, 25).fill(1, 15, 11, 22, south[0]).v(12, 14, 23).fill(13, 15, 24, 22, south[1]).v(25, 14, 23).put('D', (6, 14), (18, 14))
    up.fill(26, 10, 34, 22, 'c')
    sx, sz = x0 + 27, z0 + 19
    for c in range(29, 34):
        for r in range(19, 23):
            up.put('_', (c, r))
    wall = 'bricks'
    p.loot = bp.LOOT
    rooms = p.storey(g, h, x0, z0, lo, wall='white_concrete', floor='polished_andesite', door='spruce_door', floors={'K': 'smooth_stone', 'w': 'white_concrete', 't': 'white_concrete'})
    rooms += p.storey(g + h, h, x0, z0, up, wall='white_concrete', floor='light_gray_concrete', door='birch_door')
    box = (x0, z0, x0 + w - 1, z0 + d - 1)
    for y in (g, g + h):
        p.skin(box, y, h, wall, 'glass_pane', 'gray_concrete', solid='KU')
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (box[0], box[2]) or z in (box[1], box[3])
            p.set(x, g + 2 * h, z, 'gray_concrete' if edge else 'smooth_stone')
            if edge:
                p.set(x, g + 2 * h + 1, z, wall)
                p.no_furniture.add((x, z))
    for r in (11, 12):
        for y in (g + 1, g + 2, g + 3):
            p.set(x0 + w - 1, y, z0 + r, None)
            p.keep.add((x0 + w - 1, y, z0 + r))
    p.ustair(sx, sz, [(g, h)], 2, 7, tread='stone_brick_stairs', deck='smooth_stone')
    for x, z in ((x0 + 6, z0 + 5), (x0 + 14, z0 + 16), (x0 + 22, z0 + 8), (x0 + 30, z0 + 4)):
        p.mod('ac_unit', x, g + 2 * h + 1, z, 'south')
    for room in rooms:
        if room.kind == 'I':
            p.loot = NS + 'chests/nuclear_medical'
            p.wall_run(room, ['locker', 'iv_stand', None, 'wheelchair', None, 'chest', 'filing_cabinet', None, 'kitchen_sink'], rate=0.9)
            cx, cz = p.bounds(room)[0] + 3, p.bounds(room)[1] + 4
            if p.fits(room, [(cx, cz)]):
                p.item(room, 'metal_table', cx, cz)
            p.lights(room)
            p.mess(room, papers=2, blood=3, bodies=1)
        elif room.kind == 'G':
            p.loot = POLICE
            p.wall_run(room, ['locker', 'weapon_rack', None, 'chest', 'filing_cabinet', None, 'radio_rack'], rate=0.9)
            p.station(room, p.bounds(room)[0] + 4, p.bounds(room)[1] + 2, 'south')
            p.lights(room)
        elif room.kind == 'c':
            p.lights(room, step=6)
            p.mess(room, papers=5, blood=2, bodies=1)
        else:
            p.loot = QUARTERS if room.kind in 'UkK' else bp.LOOT
            furnish(p, room)
    p.mount('hazard_sign', x0 + w, g + 3, z0 + 9, 'east')
    p.mount('poster_evacuate', x0 + w, g + 2, z0 + 14, 'east')
    shatter(p, 0.35)


def booth(p, x0, z0, door_x):
    shed(p, x0, z0, 6, 6, 'G', (door_x, 3), POLICE, h=4, wall='light_gray_concrete')


def truck(p, cx, z, color, facing='south'):
    return p.park('garbage_truck', cx, z + (6 if facing == 'south' else 0), facing)


def south(variant):
    SX, SZ = 141, 40
    p = Yard('south_%d' % variant, SX, SZ, 9300 + variant, sy=20)

    def paved(x, z):
        return 66 <= x <= 74 or (z <= 8 and 28 <= x <= 112) or (44 <= x <= 64 and 9 <= z <= 31) or (78 <= x <= 112 and 9 <= z <= 31)
    p.ground(dirt(p, paved))
    for z in range(9, SZ):
        if (z // 2) % 2:
            p.set(70, g, z, 'yellow_concrete')
    for x in range(SX):
        if not 66 <= x <= 74:
            p.wall(x, SZ - 1, x)
    for z in range(SZ - 1):
        p.wall(0, z, z)
        p.wall(SX - 1, z, z)
    for x in (65, 75):
        for y in range(g + 1, g + 8):
            p.set(x, y, SZ - 1, M + 'hazard_block' if y - g in (1, 2, 6, 7) else 'gray_concrete')
        p.no_furniture.add((x, SZ - 1))
    for x in range(65, 76):
        p.set(x, g + 7, SZ - 1, M + 'hazard_block' if x % 2 else 'polished_deepslate')
        p.set(x, g + 8, SZ - 1, 'polished_deepslate')
    for x in range(66, 71 if variant % 2 == 0 else 74):
        p.set(x, g + 2, SZ - 3, M + 'hazard_block')
        p.keep.add((x, g + 2, SZ - 3))
    p.set(65, g + 1, SZ - 3, 'gray_concrete')
    p.set(65, g + 2, SZ - 3, 'gray_concrete')
    p.mount('hazard_sign', 65, g + 4, SZ - 2, 'north')
    p.mount('hazard_sign', 75, g + 4, SZ - 2, 'north')
    p.mount('banner_quarantine', 70, g + 6, SZ - 2, 'north')
    booth(p, 58, 32, 5)
    booth(p, 77, 32, 0)
    for x in range(67, 74):
        for z in range(14, 27):
            if x in (67, 73) or z in (14, 26):
                p.set(x, g, z, M + 'hazard_block')
            else:
                p.set(x, g, z, 'polished_deepslate' if (x + z) % 3 else M + 'metal_panel')
    admin(p, 6, 8, variant)
    for x in range(46, 63, 4):
        for z in (10, 11, 12, 13, 14, 26, 27, 28, 29, 30):
            p.set(x, g, z, 'white_concrete')
    cars = WRECKS + ['police_car', 'ambulance', 'suv_black']
    p.R.shuffle(cars)
    k = 0
    for x in range(48, 62, 4):
        for z, f in ((10, 'north'), (30, 'south')):
            if p.chance(0.6):
                p.park(cars[k % len(cars)], x, z, f)
                k += 1
    colors = ['green_terracotta', 'orange_terracotta', 'white_terracotta', 'cyan_terracotta']
    spots = [82, 88, 94, 100, 106]
    p.R.shuffle(spots)
    for i, x in enumerate(spots[:3 if variant % 2 == 0 else 4]):
        truck(p, x, 12 + p.R.randint(0, 6), colors[i % 4])
    p.park('wheel_loader', 112, 12, 'east') if variant % 2 == 0 else p.park('wheel_loader', 124, 22, 'west')
    p.bales(116, 4, 136, 20, tall=3)
    for x in (114, 122, 130):
        for z in (24, 32):
            for y in range(g + 1, g + 6):
                p.set(x, y, z, 'polished_deepslate_wall')
            p.no_furniture.add((x, z))
    for x in range(113, 132):
        for z in range(23, 34):
            p.set(x, g + 6, z, M + 'rusted_panel' if p.n(x, z, 2, 22) > 0.72 else M + 'corrugated_panel')
    p.bales(116, 26, 129, 31, tall=2)
    p.heap(134, 30, 3.5, 4, bp.ASH, seed=5)
    p.heap(52, 20, 2.5, 2, bp.RUST, seed=7) if variant % 2 else p.heap(100, 34, 3, 3, bp.RUST, seed=9)
    for z in (6, 18, 30):
        p.prop('street_lamp', 65, z, 'east')
        p.prop('street_lamp', 75, z, 'west')
    for name, x, z, f in (('stop_sign', 75, 36, 'south'), ('traffic_cone', 67, 35, None), ('traffic_cone', 69, 34, None), ('traffic_cone', 72, 30, None),
                          ('sandbag', 76, 30, 'north'), ('sandbag', 77, 30, 'north'), ('corpse_soldier', 78, 29, None), ('military_jeep', 0, 0, None),
                          ('dumpster', 44, 22, None), ('dumpster', 44, 24, None), ('trash_bin', 43, 12, None), ('corpse_bitten', 60, 20, None),
                          ('newspaper_box', 43, 26, None), ('fire_hydrant', 63, 8, None), ('corpse_legless', 90, 28, None), ('shopping_cart', 110, 22, None)):
        if name == 'military_jeep':
            p.park('military_jeep', 72, 31, 'north') if variant % 2 == 0 else p.park('police_car', 68, 30, 'north')
        else:
            p.prop(name, x, z, f)
    for x in (12, 26, 40, 54, 68):
        for dx in range(-3, 4):
            p.no_furniture.add((30 + x + dx, 0))
    p.litter(170)
    p.entry = (70, g + 1, SZ - 2)
    return p.finish_yard([(70, g + 1, 0, 'north', 'south')])


def pools(variants):
    base = os.path.join(DATA, 'worldgen/template_pool', bp.ROOT.rstrip('/'))
    os.makedirs(base, exist_ok=True)
    table = {'start': ['main'], 'west': ['west_%d' % v for v in range(variants)], 'east': ['east_%d' % v for v in range(variants)],
             'south': ['south_%d' % v for v in range(variants)]}
    for key, names in table.items():
        json.dump({'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': NS + bp.ROOT + n,
                   'processors': 'minecraft:empty', 'projection': 'rigid'}} for n in names]}, open(os.path.join(base, key + '.json'), 'w'), indent=2)


def structure():
    path = os.path.join(DATA, 'worldgen/structure/burn_pit.json')
    s = json.load(open(path))
    s.update({'terrain_adaptation': 'none', 'start_pool': NS + 'burn_pit/start', 'size': 2, 'max_distance_from_center': 92, 'max_slope': 5, 'floor_offset': 1 - bp.G})
    s['distribution'].update({'extent': 93, 'surface_extent': 72, 'terrain': 'normal'})
    s['population'] = {'min': 28, 'max': 40, 'active_cap': 22, 'specials': 1.3, 'respawn_days': 5.0}
    json.dump(s, open(path, 'w'), indent=2)


def overview(pieces, v=0):
    whole = Struct(141, bp.SY, 141)
    offs = {'main': (30, 0, 0), 'west': (0, bp.G - g, 0), 'east': (111, bp.G - g, 0), 'south': (0, bp.G - g, 101)}
    for key, piece in pieces.items():
        ox, oy, oz = offs[key]
        for (x, y, z), b in piece.blocks.items():
            if b[0] not in ('air', 'jigsaw') and y + oy >= bp.G - 1:
                whole.blocks[(x + ox, y + oy, z + oz)] = b
    os.makedirs(PREV, exist_ok=True)
    whole.render(os.path.join(PREV, 'burn_site_%d.png' % v), yaw=-35, pitch=34, scale=6, size=(1700, 1250))


if __name__ == '__main__':
    variants = 2
    built = {}
    for v in range(variants):
        for fn in (west, east, south):
            fn(v)
    main = bp.main_building()
    report = bp.deliver(main, 'main')
    print('main rooms %d bad %s conn %s decor %s' % (report['rooms'], report['bad'], report['connections'], report['decor']))
    bp.audit(main)
    pools(variants)
    structure()
    for v in range(variants):
        overview({'main': main, 'west': BUILT['west_%d' % v], 'east': BUILT['east_%d' % v], 'south': BUILT['south_%d' % v]}, v)
