import json
import math
import os
import random
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(__file__))
import lib
from kit import BUILDINGS_DATA, footprint, turn

M = 'deadmeridian:'
PREV = '/home/claude/prev/sea'
STEP = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
FAMILY_SPACING = {'life_raft': 160, 'fishing_boat': 240, 'speedboat': 240, 'sailboat': 240, 'cargo_ship': 1500, 'oil_rig': 1200}
ZOMBIE = {'id': 'minecraft:zombie', 'PersistenceRequired': 1}
lib.MOD_COLORS.update({M + 'rusted_panel': (122, 72, 44), M + 'metal_panel': (140, 144, 148), M + 'corrugated_panel': (128, 134, 138), M + 'metal_grate': (96, 100, 104),
                       M + 'steel_truss': (150, 140, 120), M + 'container_blue': (52, 86, 140), M + 'container_red': (150, 52, 44), M + 'container_green': (60, 112, 72),
                       M + 'container_orange': (200, 110, 40), M + 'container_gray': (120, 124, 128), M + 'container_door': (100, 104, 108), M + 'industrial_pipe': (110, 116, 120),
                       M + 'oil_drum': (60, 80, 120), M + 'life_ring': (222, 104, 36), M + 'mooring_bollard': (44, 46, 50), M + 'rope_coil': (176, 150, 104),
                       M + 'wellhead': (158, 46, 38), M + 'crane_hook': (220, 180, 40), M + 'hazard_barrel': (210, 190, 40), M + 'generator': (200, 160, 40)})
for name, color in (('moss_block', (88, 110, 44)), ('moss_carpet', (88, 110, 44)), ('vine', (60, 100, 40)), ('orange_wool', (236, 118, 22)), ('white_wool', (232, 236, 236)),
                    ('gray_wool', (62, 68, 72)), ('red_terracotta', (142, 60, 46)), ('brown_terracotta', (77, 51, 36)), ('black_concrete', (20, 22, 28)),
                    ('yellow_terracotta', (186, 133, 36)), ('yellow_concrete', (240, 175, 21)), ('spruce_planks', (114, 84, 48)), ('dark_oak_planks', (66, 43, 20)),
                    ('smooth_quartz', (236, 230, 222)), ('blue_concrete', (44, 46, 143)), ('red_concrete', (142, 32, 32)), ('smooth_stone', (158, 158, 158)),
                    ('azalea_leaves', (90, 114, 44)), ('oak_leaves', (72, 110, 40)), ('oak_log', (110, 86, 52)), ('grass_block', (110, 150, 70)), ('ladder', (150, 116, 60)),
                    ('iron_bars', (130, 132, 134)), ('glass_pane', (190, 220, 230)), ('spruce_fence', (114, 84, 48)), ('cobweb', (228, 232, 236)), ('chain', (70, 76, 90)),
                    ('white_terracotta', (210, 178, 161)), ('light_gray_terracotta', (135, 107, 98)), ('cyan_terracotta', (87, 91, 91)), ('orange_concrete', (224, 97, 1)),
                    ('green_concrete', (73, 91, 36)), ('lime_concrete', (94, 169, 24))):
    lib.COLORS.setdefault(name, color)
lib.SOLID.update({'moss_block', 'orange_wool', 'white_wool', 'gray_wool', 'red_terracotta', 'brown_terracotta', 'black_concrete', 'yellow_terracotta', 'yellow_concrete',
                  'spruce_planks', 'dark_oak_planks', 'smooth_quartz', 'blue_concrete', 'red_concrete', 'smooth_stone', 'white_concrete', 'gray_concrete', 'light_gray_concrete',
                  'orange_concrete', 'green_concrete', 'white_terracotta', 'cyan_terracotta', M + 'rusted_panel', M + 'metal_panel', M + 'corrugated_panel',
                  M + 'container_blue', M + 'container_red', M + 'container_green', M + 'container_orange', M + 'container_gray', M + 'container_door'})


def noise(x, y, z, cell, seed):
    def h(i, j, k):
        return random.Random((i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (seed * 2654435761)).random()
    fx, fy, fz = x / cell, y / cell, z / cell
    x0, y0, z0 = math.floor(fx), math.floor(fy), math.floor(fz)
    tx, ty, tz = fx - x0, fy - y0, fz - z0
    v = 0.0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                v += h(x0 + i, y0 + j, z0 + k) * (tx if i else 1 - tx) * (ty if j else 1 - ty) * (tz if k else 1 - tz)
    return v


class Sea(lib.Struct):
    def __init__(self, name, sx, sy, sz, draft, seed):
        super().__init__(sx, sy, sz, seed=seed)
        self.name, self.draft, self.seed = name, draft, seed
        self.R = self.rng
        self.entities = {}
        self.outside = set()

    def mod(self, name, x, y, z, facing='north', **props):
        self.set(x, y, z, M + name, facing=facing, **props)

    def deco(self, name, x, y, z, facing='north'):
        cells = footprint(name)
        if cells is None:
            self.mod(name, x, y, z, facing)
            return
        for i, (dx, dy, dz) in enumerate(cells):
            ox, oz = turn(facing, dx, dz)
            self.set(x + ox, y + dy, z + oz, M + name, facing=facing, part=i)

    def tall(self, name, x, y, z, facing):
        self.mod(name, x, y, z, facing, half='lower')
        self.mod(name, x, y + 1, z, facing, half='upper')

    def table(self, x, y, z):
        self.set(x, y, z, M + 'metal_table', north='false', south='false', east='false', west='false')

    def bed(self, x, y, z, facing, color='red'):
        dx, dz = STEP[facing]
        self.set(x, y, z, color + '_bed', facing=facing, part='foot', occupied='false')
        self.set(x + dx, y, z + dz, color + '_bed', facing=facing, part='head', occupied='false')

    def chest(self, x, y, z, facing, loot):
        self.set(x, y, z, 'chest', facing=facing, type='single', waterlogged='false')
        self.nbt[(x, y, z)] = {'id': 'minecraft:chest', 'LootTable': M + 'chests/' + loot}

    def stairs(self, x, y, z, block, facing, half='bottom'):
        self.set(x, y, z, block, facing=facing, half=half, shape='straight', waterlogged='false')

    def slab(self, x, y, z, block, kind='bottom'):
        self.set(x, y, z, block, type=kind, waterlogged='false')

    def ladder(self, x, y, z, facing, outside=False):
        if outside:
            self.outside.add((x, y, z))
        self.set(x, y, z, 'ladder', facing=facing, waterlogged=str(y < self.draft).lower())

    def vine(self, x, y, z, toward):
        self.set(x, y, z, 'vine', **{f: str(f == toward).lower() for f in ('north', 'south', 'east', 'west', 'up')})

    def leaves(self, x, y, z, block='oak_leaves'):
        self.set(x, y, z, block, persistent='true', distance=7, waterlogged='false')

    def zombie(self, x, y, z):
        self.entities[(x, y, z)] = dict(ZOMBIE)

    def free(self, x, y, z):
        return self.get(x, y, z) in (None, 'air')

    def full(self, x, y, z):
        n = self.get(x, y, z)
        return n is not None and (n in lib.SOLID or n == 'moss_block' or n.startswith(M + 'container_'))

    def dry(self):
        sx, sy, sz = self.size
        seen = set()
        queue = deque()
        for x in range(sx):
            for z in range(sz):
                for y in range(self.draft):
                    if (x in (0, sx - 1) or z in (0, sz - 1) or y == 0) and (x, y, z) not in self.blocks:
                        seen.add((x, y, z))
                        queue.append((x, y, z))
        while queue:
            x, y, z = queue.popleft()
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                c = (x + dx, y + dy, z + dz)
                if 0 <= c[0] < sx and 0 <= c[1] < self.draft and 0 <= c[2] < sz and c not in seen and c not in self.blocks:
                    seen.add(c)
                    queue.append(c)
        leaks = [c for c in seen for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
                 if (c[1] + d[1]) < self.draft and self.blocks.get((c[0] + d[0], c[1] + d[1], c[2] + d[2]), ('', 0))[0] in ('air', 'ladder') and (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in self.outside]
        if leaks:
            print('SIZINTI', self.name, leaks[:6], len(leaks))
        count = 0
        for x in range(sx):
            for z in range(sz):
                for y in range(self.draft):
                    if (x, y, z) not in self.blocks and (x, y, z) not in seen:
                        self.blocks[(x, y, z)] = ('air', {})
                        count += 1
        return count

    def overgrow(self, carpet=0.1, vines=0.05, floor=None, min_y=None):
        low = self.draft if min_y is None else min_y
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if y < low or not self.full(x, y, z):
                continue
            if self.free(x, y + 1, z) and (floor is None or name in floor) and self.R.random() < carpet * (0.4 + 1.2 * noise(x, y, z, 5, self.seed)):
                self.set(x, y + 1, z, 'moss_carpet')
            if self.R.random() < vines:
                for d, (dx, dz) in STEP.items():
                    vx, vz = x + dx, z + dz
                    if not (0 <= vx < self.size[0] and 0 <= vz < self.size[2]) or not self.free(vx, y, vz) or (vx, y, vz) in self.blocks:
                        continue
                    for i in range(self.R.randint(2, 6)):
                        if y - i < low or (vx, y - i, vz) in self.blocks:
                            break
                        self.vine(vx, y - i, vz, OPP[d])
                    break

    def write(self, clearance, depth, pillar=None, cut=None):
        dried = self.dry()
        path = os.path.join(BUILDINGS_DATA, 'structure/sea', self.name + '.nbt')
        count = self.save(path)
        pool = {'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': M + 'sea/' + self.name,
                                                                                         'processors': 'minecraft:empty', 'projection': 'rigid'}}]}
        dump(os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/sea', self.name + '.json'), pool)
        large = clearance >= 40
        body = {'type': M + 'afloat', 'biomes': '#deadmeridian:has_structure/' + ('open_sea' if large else 'sea'), 'step': 'surface_structures', 'spawn_overrides': {},
                'terrain_adaptation': 'none', 'start_pool': M + 'sea/' + self.name, 'draft': self.draft, 'clearance': clearance, 'min_depth': depth}
        if pillar:
            body['pillar'] = 'minecraft:' + pillar
        half = max(self.size[0], self.size[2]) // 2 + 1
        body['distribution'] = {'family': self.name, 'category': 'large' if large else 'micro', 'rarity': 'rare' if large else 'common', 'extent': half,
                                'family_spacing': FAMILY_SPACING[self.name], 'terrain': 'any', 'exempt': ['budget', 'guarantee']}
        dump(os.path.join(BUILDINGS_DATA, 'worldgen/structure', self.name + '.json'), body)
        zoom = max(9, min(60, 1250 // max(self.size[0], self.size[2])))
        self.render(os.path.join(PREV, self.name + '_a.png'), yaw=-35, pitch=32, scale=zoom, size=(1500, 1000))
        self.render(os.path.join(PREV, self.name + '_b.png'), yaw=145, pitch=32, scale=zoom, size=(1500, 1000))
        for i, y in enumerate(cut or ()):
            c = lib.Struct(*self.size)
            c.blocks = {k: v for k, v in self.blocks.items() if k[1] <= y}
            c.render(os.path.join(PREV, '%s_cut%d.png' % (self.name, i)), yaw=-35, pitch=55, scale=zoom, size=(1500, 1000))
        print(self.name, self.size, 'blocks', count, 'dry', dried, 'entities', len(self.entities))


def dump(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(body, open(path, 'w'), indent=2)


def life_raft():
    s = Sea('life_raft', 13, 7, 13, 1, 11)
    c = 6

    def door(x, z):
        return x > c and abs(z - c) <= 1
    for x in range(13):
        for z in range(13):
            r = math.hypot(x - c, z - c)
            tape = x == c or z == c
            if r <= 3.4:
                s.set(x, 0, z, 'gray_wool')
            elif r <= 4.7:
                s.set(x, 0, z, 'orange_concrete')
                if not door(x, z):
                    s.set(x, 1, z, 'white_concrete' if tape and r > 4.0 else 'orange_concrete')
            if 3.0 < r <= 4.2 and not door(x, z):
                s.set(x, 2, z, 'white_wool' if x == c or z == c else 'orange_wool')
            if 1.8 < r <= 3.3:
                s.set(x, 3, z, 'white_wool' if x == c or z == c else 'orange_wool')
            if r <= 2.2:
                s.set(x, 4, z, 'white_wool' if x == c or z == c else 'orange_wool')
    for z in (c - 1, c, c + 1):
        s.set(c + 5, 0, z, 'gray_wool')
        s.set(c + 3, 3, z, 'orange_wool')
    s.set(c, 5, c, 'end_rod', facing='up')
    s.chest(c - 3, 1, c, 'east', 'life_raft')
    s.mod('backpack', c - 2, 1, c - 2, 'east')
    s.mod('water_jugs', c, 1, c - 3, 'south')
    s.mod('relief_boxes', c - 1, 1, c - 3, 'south')
    s.mod('emergency_transmitter', c + 1, 1, c - 3, 'south', used='true')
    s.mod('blanket_pile', c - 2, 1, c + 2, 'north')
    s.deco('corpse_skeleton', c, 1, c + 3, 'north')
    s.mod('jerry_can', c + 2, 1, c + 2, 'west')
    s.mod('rope_coil', c + 2, 1, c - 2, 'north')
    s.write(24, 5, cut=(2,))


def hull2(s, x0, length, c, beam, y0, taper, bottom, side, rim, gap=1, stern_round=True):
    half = beam // 2

    def hb(i):
        if i < 0 or i >= length:
            return -1
        h = half
        if i > taper:
            h = half * (1 - ((i - taper) / float(length - 1 - taper)) ** 1.8)
        if stern_round and i == 0:
            h = min(h, half - 1)
        return int(round(h))
    upper = {(x0 + i, z) for i in range(length) for z in range(c - hb(i), c + hb(i) + 1)}
    sides = {p for p in upper if any((p[0] + dx, p[1] + dz) not in upper for dx, dz in STEP.values())}
    inner = upper - sides
    for x, z in inner:
        s.set(x, y0, z, bottom(x, z) if callable(bottom) else bottom)
        s.set(x, y0 + 1, z, 'air')
    for x, z in sides:
        i = x - x0
        s.set(x, y0 + 1, z, side(x, z) if callable(side) else side)
        if i == 0 and abs(z - c) < gap:
            continue
        block, kind = rim(i, x, z)
        if block is None:
            continue
        if kind:
            s.slab(x, y0 + 2, z, block, kind)
        else:
            s.set(x, y0 + 2, z, block)
    return inner, sides


def fishing_boat():
    s = Sea('fishing_boat', 25, 14, 15, 2, 21)
    c, x0, L = 7, 2, 21
    teal = M + 'painted_planks_teal'
    cream = M + 'painted_planks_cream'

    def rim(i, x, z):
        if i >= L - 5 or i <= 1:
            return 'spruce_planks', None
        return 'spruce_slab', 'bottom'
    inner, sides = hull2(s, x0, L, c, 7, 0, 11, 'dark_oak_planks', lambda x, z: teal if s.R.random() < 0.85 else 'spruce_planks', rim, gap=2)
    s.slab(x0 + L - 1, 3, c, 'spruce_slab')
    s.slab(x0 + L - 2, 3, c, 'spruce_slab')
    for z in (c - 1, c, c + 1):
        s.set(x0 - 1, 1, z, 'spruce_planks')
    H0, H1 = x0 + 2, x0 + 6
    for x in range(H0, H1 + 1):
        for z in range(c - 2, c + 3):
            wall = x in (H0, H1) or abs(z - c) == 2
            for y in (1, 2, 3, 4):
                if not wall:
                    s.set(x, y, z, 'air')
                    continue
                corner = x in (H0, H1) and abs(z - c) == 2
                window = y == 3 and not corner
                door = x == H1 and z == c and y in (1, 2)
                s.set(x, y, z, 'air' if door else ('glass_pane' if s.R.random() < 0.75 else 'air') if window else 'spruce_planks' if corner else cream)
    for x in range(H0 - 1, H1 + 2):
        for z in range(c - 3, c + 4):
            if abs(z - c) < 3 or H0 <= x <= H1:
                s.slab(x, 5, z, 'dark_oak_slab')
    s.mod('searchlight', H1, 6, c, 'east', lit='false')
    s.set(H0 + 1, 6, c - 1, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    s.set(H0 + 1, 6, c + 1, 'chain', axis='y')
    s.set(H0 + 1, 7, c + 1, 'chain', axis='y')
    s.mod('control_panel', H0 + 1, 1, c, 'east')
    s.mod('office_chair', H0 + 2, 1, c, 'west')
    s.chest(H0 + 1, 1, c + 1, 'east', 'boat')
    s.mod('radio_rack', H0 + 1, 1, c - 1, 'east')
    s.mod('life_ring', H0 + 2, 3, c + 3, 'south')
    s.mod('life_ring', H0 + 2, 3, c - 3, 'north')
    mx = x0 + 9
    for y in range(1, 11):
        s.set(mx, y, c, 'spruce_fence')
    for i in range(1, 6):
        s.set(mx + i, 8, c, 'spruce_fence')
    for i, y in ((2, 7), (2, 6), (3, 7), (4, 7), (4, 6), (4, 5), (5, 7), (3, 6)):
        if s.R.random() < 0.8:
            s.set(mx + i, y, c, 'cobweb')
    for side in (-1, 1):
        for k in range(1, 5):
            s.set(mx, 6, c + side * k, 'spruce_fence')
        s.set(mx, 5, c + side * 4, 'chain', axis='y')
        s.set(mx, 4, c + side * 4, 'cobweb')
    s.set(mx - 1, 1, c + 1, 'grindstone', face='floor', facing='east')
    for x, z in ((mx + 2, c - 1), (mx + 2, c), (mx + 3, c - 1), (mx + 3, c)):
        s.set(x, 1, z, 'spruce_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
    s.set(mx + 2, 1, c + 2, 'barrel', facing='up', open='false')
    s.set(mx + 3, 1, c + 2, 'barrel', facing='up', open='false')
    s.set(mx + 3, 2, c + 2, 'barrel', facing='east', open='true')
    s.set(mx + 1, 1, c - 2, 'composter', level=3)
    s.set(mx + 4, 1, c + 1, 'cobweb')
    s.set(mx + 5, 1, c - 1, 'cobweb')
    s.mod('rope_coil', mx + 6, 1, c, 'north')
    s.mod('mooring_bollard', mx + 8, 1, c, 'north')
    s.mod('oil_drum', x0 + 1, 1, c - 2, 'north')
    s.mod('jerry_can', x0 + 1, 1, c + 2, 'north')
    s.deco('corpse_bitten', mx + 1, 1, c + 1, 'east')
    s.overgrow(0.22, 0.1)
    s.write(24, 5, cut=(3,))


def speedboat():
    s = Sea('speedboat', 19, 8, 9, 2, 31)
    c, x0, L = 4, 2, 15

    def rim(i, x, z):
        if i >= 8:
            return 'smooth_quartz', None
        return 'smooth_quartz_slab', 'bottom'
    inner, sides = hull2(s, x0, L, c, 5, 0, 7, 'white_concrete', 'red_concrete', rim, gap=2, stern_round=False)
    for x, z in inner:
        i = x - x0
        if i >= 9:
            s.set(x, 2, z, 'smooth_quartz')
        elif i == 8:
            s.set(x, 1, z, 'white_concrete')
            s.set(x, 2, z, 'glass_pane')
    for z in (c - 2, c + 2):
        s.set(x0 + 8, 3, z, 'air')
    for z in (c - 1, c, c + 1):
        s.set(x0 - 1, 1, z, 'smooth_quartz')
    for z in (c - 1, c + 1):
        s.set(x0 - 2, 2, z, 'blast_furnace', facing='west', lit='false')
        s.set(x0 - 2, 1, z, 'iron_bars')
    s.stairs(x0 + 6, 1, c - 1, 'quartz_stairs', 'west')
    s.stairs(x0 + 6, 1, c + 1, 'quartz_stairs', 'west')
    s.set(x0 + 7, 1, c - 1, 'lever', face='floor', facing='east', powered='false')
    for z in (c - 1, c, c + 1):
        s.stairs(x0 + 2, 1, z, 'quartz_stairs', 'west')
    for z in (c - 2, c + 2):
        s.set(x0 + 4, 3, z, 'iron_bars')
        s.set(x0 + 4, 4, z, 'iron_bars')
    for z in range(c - 2, c + 3):
        s.slab(x0 + 4, 5, z, 'smooth_quartz_slab')
    s.set(x0 + 4, 6, c, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    s.chest(x0 + 1, 1, c, 'east', 'boat')
    s.mod('backpack', x0 + 4, 1, c + 1, 'west')
    s.mod('jerry_can', x0 + 4, 1, c - 1, 'north')
    s.deco('corpse_sitting', x0 + 7, 1, c + 1, 'west')
    s.mod('life_ring', x0 + 9, 3, c, 'up') if False else None
    s.overgrow(0.15, 0.08)
    s.write(24, 5, cut=(1,))


def sailboat():
    s = Sea('sailboat', 27, 25, 9, 3, 41)
    c, x0, L = 4, 2, 23

    def rim(i, x, z):
        if 9 <= i <= 15:
            return ('light_blue_stained_glass' if i in (10, 12, 14) else 'smooth_quartz'), None
        if i >= L - 4:
            return 'iron_bars', None
        if i <= 1:
            return 'iron_bars', None
        return 'spruce_slab', 'bottom'
    inner, sides = hull2(s, x0, L, c, 5, 1, 12, 'smooth_quartz', lambda x, z: 'blue_concrete' if s.R.random() < 0.9 else 'smooth_quartz', rim, gap=1, stern_round=False)
    for x in range(x0 + 8, x0 + 15):
        s.set(x, 0, c, 'blue_concrete')
    for x, z in inner:
        i = x - x0
        if 9 <= i <= 15:
            s.slab(x, 4, z, 'smooth_quartz_slab')
            s.set(x, 3, z, 'air')
        if i == 16 or i == 9:
            if i == 16:
                s.set(x, 2, z, 'smooth_quartz')
                s.set(x, 3, z, 'smooth_quartz')
    for x, z in sides:
        if 9 <= x - x0 <= 15:
            s.slab(x, 4, z, 'smooth_quartz_slab')
    s.set(x0 - 1, 2, c, 'smooth_quartz')
    mast = x0 + 12
    for y in range(2, 22):
        s.set(mast, y, c, 'spruce_fence')
    for x in range(x0 + 3, mast):
        s.set(x, 6, c, 'spruce_fence')
    for x in range(x0 + 3, mast):
        top = 7 + (x - (x0 + 3)) / 8.0 * 13
        for y in range(7, 21):
            if y < top and noise(x, y, 0, 3.0, 7) > 0.42 and s.R.random() < 0.85:
                s.set(x, y, c, 'white_wool')
    for x in range(mast + 1, mast + 4):
        top = 19 - (x - mast) * 3.5
        for y in range(6, 20):
            if y < top and noise(x, y, 5, 2.5, 9) > 0.6:
                s.set(x, y, c, 'white_wool')
    for z in (c - 2, c + 2):
        for y in (4, 5, 6):
            s.set(mast, y, z, 'iron_bars')
    s.set(x0 + 11, 5, c - 1, 'daylight_detector', inverted='false', power=0)
    s.set(x0 + 14, 5, c + 1, 'daylight_detector', inverted='false', power=0)
    s.set(x0 + 18, 4, c, 'white_wool')
    s.set(x0 + 19, 4, c, 'white_wool')
    s.set(x0 + 2, 2, c, 'lever', face='floor', facing='west', powered='false')
    s.stairs(x0 + 4, 2, c - 1, 'spruce_stairs', 'south')
    s.stairs(x0 + 4, 2, c + 1, 'spruce_stairs', 'north')
    s.stairs(x0 + 5, 2, c - 1, 'spruce_stairs', 'south')
    s.stairs(x0 + 5, 2, c + 1, 'spruce_stairs', 'north')
    s.bed(x0 + 13, 2, c - 1, 'east', 'blue')
    s.chest(x0 + 15, 2, c, 'west', 'boat')
    s.mod('duffel_bag', x0 + 11, 2, c + 1, 'west')
    s.mod('water_jugs', x0 + 10, 2, c - 1, 'south')
    s.mod('rope_coil', x0 + 17, 2, c, 'north')
    s.deco('corpse_skeleton', x0 + 7, 2, c, 'west')
    s.mod('life_ring', x0 + 8, 3, c, 'west') if False else None
    s.overgrow(0.16, 0.08)
    s.write(24, 6, cut=(3,))


HULL = ['black_concrete'] * 11 + ['gray_concrete'] * 2 + [M + 'rusted_panel'] * 4 + ['brown_terracotta'] * 2
WHITE = ['white_concrete'] * 14 + ['light_gray_concrete'] * 3 + [M + 'rusted_panel'] * 2
COLORS = ('blue', 'red', 'green', 'orange', 'gray')


def container(s, x0, y0, z0, color, opened=False, fill=None, length=9):
    for i in range(length):
        for j in range(3):
            for dy in range(3):
                x, y, z = x0 + i, y0 + dy, z0 + j
                end, side = i in (0, length - 1), j in (0, 2)
                shell = end or side or dy in (0, 2)
                if not shell:
                    s.set(x, y, z, 'air')
                    continue
                if opened and i == length - 1 and not side and dy < 2:
                    s.set(x, y, z, 'air')
                    continue
                gate = end and not side and dy < 2 and i == length - 1
                s.set(x, y, z, M + ('container_door' if gate else 'container_' + color), rail=('bottom', 'none', 'top')[dy], post=str(end and side).lower())
    if opened:
        s.set(x0 + length - 1, y0, z0 + 1, M + 'container_' + color, rail='bottom', post='false')
        s.set(x0 + length - 1, y0 + 1, z0 + 1, 'air')
    y, z = y0 + 1, z0 + 1
    if fill == 'chest':
        s.chest(x0 + 2, y, z, 'east', 'cargo_container')
        s.mod('supply_crate_blue', x0 + 1, y, z, 'east')
        if s.R.random() < 0.5:
            s.chest(x0 + 4, y, z, 'east', 'cargo_container')
    elif fill == 'crates':
        for i in range(1, length - 2):
            if s.R.random() < 0.6:
                s.mod(s.R.choice(['supply_crate_blue', 'supply_crate_green', 'relief_boxes']), x0 + i, y, z, 'east')
    elif fill == 'drums':
        for i in range(1, length - 2):
            if s.R.random() < 0.7:
                s.mod(s.R.choice(['oil_drum', 'oil_drum', 'hazard_barrel', 'jerry_can']), x0 + i, y, z, 'east')
    elif fill == 'zombie':
        s.zombie(x0 + 3, y, z)
        s.zombie(x0 + 5, y, z)


def stack(s, x0, y0, z0, tiers, top_open=0.25):
    for t in range(tiers):
        fill = s.R.choices(['chest', 'crates', 'drums', 'zombie', None], [3, 3, 2, 1, 4])[0]
        container(s, x0, y0 + t * 3, z0, s.R.choice(COLORS), opened=t == 0 and s.R.random() < top_open and fill != 'zombie', fill=fill)


def cargo_ship():
    L, B, P, D, DECK = 105, 21, 2, 6, 11
    s = Sea('cargo_ship', L + 2 * P, 40, B + 2 * P + 2, D, 51)
    c = P + 1 + B // 2
    X0 = P

    def half(i, y):
        h = 10.0
        if i >= 86:
            h = 10 * (1 - ((i - 86) / 19.0) ** 1.7)
        if i < 4:
            h = min(h, 7 + i)
        if y < 2:
            h -= 2 - y
        return int(h + 0.5)

    def span(y):
        return max(0, 6 - y) if y < 6 else 0, L - 1 - max(0, (DECK - y)) // 2

    def foot(y):
        lo, hi = span(min(y, DECK))
        return {(X0 + i, z) for i in range(lo, hi + 1) for z in range(c - half(i, min(y, DECK)), c + half(i, min(y, DECK)) + 1)}
    feet = {y: foot(y) for y in range(0, DECK + 1)}

    def skin(x, y, z):
        if y < D - 1:
            return 'moss_block' if noise(x, y, z, 4, 3) > 0.72 else 'brown_terracotta' if noise(x, y, z, 3, 4) > 0.66 else 'red_terracotta'
        n = noise(x, y, z, 5, 5)
        if n > 0.68:
            return M + 'rusted_panel'
        if y >= DECK - 1 and noise(x, y, z, 3, 6) > 0.7:
            return 'moss_block'
        return 'brown_terracotta' if noise(x, y, z, 4, 15) > 0.7 else 'gray_concrete' if s.R.random() < 0.07 else 'black_concrete'
    for y in range(0, DECK + 1):
        f = feet[y]
        below = feet.get(y - 1, set())
        for (x, z) in f:
            edge = any((x + dx, z + dz) not in f for dx, dz in STEP.values())
            if edge or (x, z) not in below or y == 0:
                s.set(x, y, z, skin(x, y, z))
            elif y == DECK:
                s.set(x, y, z, 'moss_block' if noise(x, 0, z, 4, 8) > 0.74 else M + 'rusted_panel' if noise(x, 0, z, 5, 9) > 0.66 else s.R.choice(['gray_concrete', 'gray_concrete', 'light_gray_concrete', 'cyan_terracotta']))
            else:
                s.set(x, y, z, 'air')
    deck = feet[DECK]
    rim = {p for p in deck if any((p[0] + dx, p[1] + dz) not in deck for dx, dz in STEP.values())}
    for (x, z) in rim:
        i = x - X0
        if i >= 84 or i <= 22:
            s.set(x, DECK + 1, z, skin(x, DECK + 1, z))
        elif s.R.random() < 0.8:
            s.set(x, DECK + 1, z, 'iron_bars')
    for (x, z) in deck:
        if x - X0 >= 90:
            for y in (DECK + 1, DECK + 2):
                edge = (x, z) in rim or x - X0 == 90
                s.set(x, y, z, skin(x, y, z) if edge or y == DECK + 2 else 'air')
            if (x, z) in rim:
                s.set(x, DECK + 3, z, skin(x, DECK + 3, z) if x - X0 >= 98 else 'iron_bars')
    for z in range(c - 3, c + 4):
        s.stairs(X0 + 89, DECK + 1, z, 'stone_brick_stairs', 'east') if abs(z - c) == 3 else None
        s.slab(X0 + 89, DECK + 1, z, 'smooth_stone_slab', 'top') if abs(z - c) == 3 and False else None
    for z in (c - 3, c + 3):
        s.stairs(X0 + 88, DECK + 1, z, 'stone_brick_stairs', 'east')
        s.set(X0 + 89, DECK + 1, z, 'stone_bricks')
        s.stairs(X0 + 89, DECK + 2, z, 'stone_brick_stairs', 'east')
        s.set(X0 + 90, DECK + 2, z, 'gray_concrete')
    fy = DECK + 3
    for x, z, name in ((X0 + 93, c - 3, 'mooring_bollard'), (X0 + 93, c + 3, 'mooring_bollard'), (X0 + 96, c - 1, 'rope_coil'), (X0 + 96, c + 1, 'rope_coil'), (X0 + 99, c, 'mooring_bollard')):
        s.mod(name, x, fy, z, 'north')
    for y in range(fy, fy + 9):
        s.set(X0 + 94, y, c, M + 'steel_truss')
    for i in range(1, 6):
        s.set(X0 + 94 - i, fy + 8 - i // 2, c, M + 'steel_truss')
    s.set(X0 + 94, fy + 9, c, 'redstone_lamp', lit='false')
    for i in range(3):
        s.set(X0 + 100 + i, fy, c - 1, 'chain', axis='x')
    for bx in (24, 56, 88):
        for (x, z) in feet[DECK]:
            if x == X0 + bx:
                for y in range(1, DECK):
                    if (x, z) in feet[y] and s.get(x, y, z) == 'air':
                        s.set(x, y, z, M + 'rusted_panel' if noise(x, y, z, 3, 12) > 0.6 else 'gray_concrete')
        for y in (1, 2):
            s.set(X0 + bx, y, c, 'air')
    for (x, z) in feet[DECK]:
        if x - X0 < 24 and s.get(x, 6, z) == 'air':
            s.set(x, 6, z, M + 'metal_panel' if (x + z) % 3 else M + 'metal_grate')
    A0, A1, W = X0 + 6, X0 + 21, 8
    floors = (DECK, DECK + 4, DECK + 8)
    for k, fl in enumerate(floors):
        x0 = A0 if k < 2 else A0 + 6
        w = W if k < 2 else W - 1
        for x in range(x0, A1 + 1):
            for z in range(c - w, c + w + 1):
                edge = x in (x0, A1) or abs(z - c) == w
                for y in range(fl + 1, fl + 4):
                    if edge:
                        win = y == fl + 2 and ((abs(z - c) == w and (x - x0) % 3 == 1) or (x == A1 and (z - c) % 2 == 0) or (k == 2 and x == x0 and (z - c) % 3 == 0))
                        if k == 2 and y == fl + 2 and (x == A1 or abs(z - c) == w):
                            win = True
                        s.set(x, y, z, ('glass_pane' if s.R.random() < 0.7 else 'air') if win else s.R.choice(WHITE))
                    else:
                        s.set(x, y, z, 'air')
                s.set(x, fl + 4, z, s.R.choice(['light_gray_concrete', 'gray_concrete', 'light_gray_concrete', 'moss_block' if k == 2 else 'gray_concrete']))
        for z in (c - 5, c + 5):
            if k == 0:
                s.set(A1, fl + 1, z, 'air')
                s.set(A1, fl + 2, z, 'air')
    for z in range(c - 10, c + 11):
        if abs(z - c) > W - 1:
            for x in range(A1 - 3, A1 + 1):
                s.set(x, floors[2], z, 'gray_concrete') if (x, z) not in deck or True else None
                if abs(z - c) == 10 or x in (A1 - 3, A1):
                    s.set(x, floors[2] + 1, z, 'iron_bars')
    for z in (c - W + 1, c + W - 1):
        s.set(A1 - 2, floors[2] + 1, z - (1 if z < c else -1), 'air')
        s.set(A1 - 2, floors[2] + 1, z - (2 if z < c else -2), 'air')
        s.set(A1 - 2, floors[2] + 2, z - (1 if z < c else -1), 'air')
    lx, lz = A0 + 1, c + 5
    for y in range(7, floors[2] + 1):
        s.set(A0, y, lz, 'gray_concrete') if y <= DECK else None
        s.ladder(lx, y, lz, 'east')
    for y in (floors[2] + 1, floors[2] + 2):
        s.set(A0 + 6, y, c + 4, 'air')
    for x in range(X0 + 8, X0 + 20, 3):
        for side in (-1, 1):
            s.bed(x, 7, c + side * 8, 'east', 'gray')
            if s.R.random() < 0.5:
                s.mod(s.R.choice(['supply_crate_green', 'duffel_bag', 'relief_boxes', 'backpack']), x + 2, 7, c + side * 8, 'north' if side > 0 else 'south')
    s.chest(X0 + 5, 7, c, 'east', 'cargo_ship')
    s.zombie(X0 + 12, 7, c - 2)
    s.zombie(X0 + 17, 7, c + 2)
    for y in range(1, 7):
        s.set(A0 + 4, y, c - 6, 'air') if y == 6 else None
        s.ladder(A0 + 4, y, c - 6, 'east') if False else None
    for y in range(1, 7):
        s.set(X0 + 22, y, c - 5, 'air') if y == 6 else None
        s.ladder(X0 + 22, y, c - 5, 'east')
        if y < 6:
            s.set(X0 + 21, y, c - 5, 'gray_concrete') if s.free(X0 + 21, y, c - 5) else None
    for x in range(A0, A0 + 5):
        for z in range(c - 2, c + 3):
            for y in range(floors[2] + 1, floors[2] + 11):
                ring = x in (A0, A0 + 4) or abs(z - c) == 2
                s.set(x, y, z, ('red_concrete' if y in (floors[2] + 7, floors[2] + 8) else 'black_concrete') if ring else 'air')
    roof = floors[2] + 4
    for y in range(roof + 1, roof + 8):
        s.set(A1 - 4, y, c, 'iron_bars')
    s.mod('satellite_dish', A1 - 4, roof + 8, c, 'east')
    s.mod('satellite_dish', A1 - 7, roof + 1, c + 4, 'south')
    s.mod('searchlight', A1 - 1, roof + 1, c - 5, 'east', lit='false')
    b = floors[2] + 1
    for z in range(c - 4, c + 5, 2):
        s.mod('control_panel', A1 - 1, b, z, 'west')
    s.mod('radio_station', A0 + 7, b, c + 5, 'east')
    s.mod('map_table', A1 - 5, b, c - 3, 'north')
    s.chest(A0 + 7, b, c - 5, 'east', 'cargo_ship')
    s.deco('corpse_sitting', A1 - 3, b, c, 'west')
    s.mod('office_chair', A1 - 3, b, c + 2, 'east')
    s.zombie(A1 - 6, b, c + 2)
    a = floors[0] + 1
    for x in range(A0 + 5, A1 - 3, 3):
        s.table(x, a, c - 4)
        s.table(x, a, c - 5)
        s.mod('metal_chair', x, a, c - 3, 'north')
        s.mod('metal_chair', x, a, c - 6, 'south')
    for i, name in enumerate(('kitchen_counter', 'stove', 'kitchen_counter', 'kitchen_sink')):
        s.mod(name, A0 + 5 + i, a, c + W - 1, 'north')
    s.tall('fridge', A0 + 9, a, c + W - 1, 'north')
    s.tall('fridge', A0 + 10, a, c + W - 1, 'north')
    s.mod('vending_machine', A1 - 1, a, c + 2, 'west') if False else None
    s.zombie(A0 + 8, a, c)
    s.zombie(A0 + 12, a, c + 3)
    s.mod('life_ring', A1 + 1, a + 1, c - 2, 'east')
    s.mod('life_ring', A1 + 1, a + 1, c + 2, 'east')
    q = floors[1] + 1
    for x in range(A0 + 4, A1, 4):
        for side in (-1, 1):
            for zz in range(1, W):
                for y in range(q, q + 3):
                    s.set(x, y, c + side * zz, s.R.choice(WHITE)) if zz > 2 else None
            s.set(x - 2, q, c + side * 3, 'air')
    for x in range(A0 + 1, A1):
        for side in (-1, 1):
            for y in range(q, q + 3):
                if s.get(x, y, c + side * 3) in (None, 'air'):
                    s.set(x, y, c + side * 3, s.R.choice(WHITE))
    for x in range(A0 + 2, A1, 4):
        for side in (-1, 1):
            s.set(x, q, c + side * 3, 'air')
            s.set(x, q + 1, c + side * 3, 'air')
            s.bed(x - 1, q, c + side * 6, 'east', s.R.choice(['red', 'blue', 'gray']))
            if s.R.random() < 0.6:
                s.tall('locker', x + 1, q, c + side * 7, 'north' if side > 0 else 'south')
            if s.R.random() < 0.35:
                s.mod(s.R.choice(['duffel_bag', 'suitcase', 'backpack']), x - 1, q, c + side * 4, 'east')
    s.chest(A1 - 1, q, c + 6, 'west', 'cargo_ship')
    s.deco('corpse_bitten', A1 - 3, q, c - 5, 'east')
    s.zombie(A0 + 6, q, c)
    s.zombie(A0 + 10, q, c)
    for x in range(X0 + 8, X0 + 20):
        for z in (c - 3, c + 3):
            for y in (1, 2, 3):
                s.set(x, y, z, 'iron_block' if y < 3 and (x % 4) else 'blast_furnace' if y < 3 else M + 'industrial_pipe', **({'facing': 'north' if z < c else 'south', 'lit': 'false'} if y < 3 and not x % 4 else {'axis': 'x'} if y == 3 else {}))
    for x in range(X0 + 6, X0 + 23, 2):
        s.set(x, 5, c, M + 'industrial_pipe', axis='x')
        s.set(x + 1, 5, c, M + 'industrial_pipe', axis='x')
    for x, z, name in ((X0 + 7, c - 6, 'generator'), (X0 + 9, c - 6, 'oil_drum'), (X0 + 10, c - 6, 'oil_drum'), (X0 + 12, c + 6, 'control_panel'), (X0 + 14, c + 6, 'oil_drum'),
                       (X0 + 16, c - 6, 'jerry_can'), (X0 + 18, c + 6, 'hazard_barrel')):
        s.mod(name, x, 1, z, 'south' if z < c else 'north', **({'lit': 'false'} if name == 'generator' else {}))
    s.chest(X0 + 20, 1, c + 6, 'north', 'oil_rig')
    s.zombie(X0 + 14, 1, c)
    s.zombie(X0 + 18, 1, c - 5)
    s.deco('corpse_axe', X0 + 11, 1, c, 'east')
    rows = [c - 7 + 3 * r for r in range(5)]
    for hold, x0 in ((1, X0 + 26), (2, X0 + 58)):
        for bay in range(3):
            for r, z in enumerate(rows):
                tiers = s.R.choice([0, 1, 1, 2, 2, 3]) if hold == 1 else s.R.choice([1, 2, 2, 3, 3])
                if hold == 1 and bay == 1 and r == 2:
                    tiers = 0
                if tiers:
                    stack(s, x0 + bay * 10, 1, z, tiers)
        s.zombie(x0 + 9, 1, c - 9) if False else None
    for x in range(X0 + 28, X0 + 53):
        for z in range(c - 6, c + 7):
            edge = x in (X0 + 28, X0 + 52) or abs(z - c) == 6
            if edge:
                s.set(x, DECK + 1, z, M + 'rusted_panel' if s.R.random() < 0.6 else 'gray_concrete')
            else:
                keep = noise(x, 0, z, 6, 21) > 0.66
                s.set(x, DECK, z, M + 'corrugated_panel' if keep else 'air')
    for y in range(1, DECK + 1):
        s.ladder(X0 + 25, y, c + 4, 'east')
    for x in range(X0 + 58, X0 + 87):
        for z in range(c - 7, c + 8):
            edge = x in (X0 + 58, X0 + 86) or abs(z - c) == 7
            s.set(x, DECK + 1, z, (M + 'rusted_panel' if edge and s.R.random() < 0.5 else 'gray_concrete') if edge else M + 'corrugated_panel')
    for bay in range(3):
        for r, z in enumerate(rows):
            tiers = s.R.choice([0, 1, 2, 2, 3, 3])
            if tiers and not (bay == 0 and r == 0):
                stack(s, X0 + 59 + bay * 9, DECK + 2, z, tiers, top_open=0.4)
    for y in range(1, DECK + 1):
        s.ladder(X0 + 87, y, c + 4, 'west')
    for x in range(X0 + 54, X0 + 58):
        for z in range(c - 1, c + 2):
            for y in range(DECK + 1, DECK + 9):
                s.set(x, y, z, 'yellow_terracotta' if s.R.random() < 0.75 else M + 'rusted_panel')
    for i in range(0, 20):
        s.set(X0 + 53 - i, DECK + 9 + i // 5, c, M + 'steel_truss')
        if i % 5 == 0:
            s.set(X0 + 53 - i, DECK + 8 + i // 5, c, M + 'steel_truss')
    for y in range(DECK + 6, DECK + 12):
        s.set(X0 + 35, y, c, 'chain', axis='y')
    s.mod('crane_hook', X0 + 35, DECK + 5, c, 'north')
    for x in range(X0 + 54, X0 + 59):
        for z in range(c - 2, c + 3):
            s.set(x, DECK + 9, z, 'yellow_terracotta')
            if x in (X0 + 54, X0 + 58) or abs(z - c) == 2:
                s.set(x, DECK + 10, z, 'glass_pane' if s.R.random() < 0.6 else 'yellow_terracotta')
                s.set(x, DECK + 11, z, 'yellow_terracotta')
            s.set(x, DECK + 12, z, 'yellow_terracotta')
    for side in (-1, 1):
        z = c + side * 11
        for y in range(D - 1, DECK + 1):
            s.ladder(X0 + 40, y, z, 'south' if side > 0 else 'north', outside=True)
        s.set(X0 + 40, DECK + 1, c + side * 10, 'air')
    for x, z in ((X0 + 30, c + 8), (X0 + 44, c - 8), (X0 + 50, c + 8), (X0 + 25, c - 6), (X0 + 72, c + 9), (X0 + 60, c - 9)):
        s.zombie(x, DECK + 1, z)
    for x, z in ((X0 + 36, c), (X0 + 45, c + 2), (X0 + 62, c - 8), (X0 + 80, c + 8), (X0 + 70, c)):
        if s.free(x, 1, z):
            s.zombie(x, 1, z)
    hullish = ('black_concrete', 'gray_concrete', 'brown_terracotta')
    for _ in range(60):
        x = X0 + s.R.randint(6, 92)
        for z in (c - 10, c + 10) if s.R.random() < 0.5 else (c + 10, c - 10):
            if s.get(x, DECK - 1, z) is None:
                continue
            for y in range(DECK, DECK - s.R.randint(3, 6), -1):
                if s.get(x, y, z) in hullish:
                    s.set(x, y, z, M + 'rusted_panel')
            break
    by = floors[1] + 1
    for side in (-1, 1):
        zz = c + side * 10
        for x in (A0 + 5, A0 + 11):
            for y in range(by, by + 3):
                s.set(x, y, c + side * 9, M + 'steel_truss')
            s.set(x, by + 3, c + side * 9, M + 'steel_truss')
            s.set(x, by + 3, zz, M + 'steel_truss')
        if side > 0:
            for x in range(A0 + 6, A0 + 11):
                for y in (by, by + 1):
                    s.set(x, y, zz, 'white_concrete' if y == by + 1 and A0 + 7 <= x <= A0 + 9 else 'orange_concrete')
                s.set(x, by, c + side * 9, 'orange_concrete')
            s.set(A0 + 6, by + 2, zz, 'chain', axis='y')
            s.set(A0 + 10, by + 2, zz, 'chain', axis='y')
        else:
            for x in (A0 + 5, A0 + 11):
                for y in (by + 2, by + 1):
                    s.set(x, y, zz, 'chain', axis='y')
    for z in (c - 5, c + 5):
        for x in (X0 + 24, X0 + 25):
            for y in range(DECK + 1, DECK + 9):
                s.set(x, y, z, 'yellow_terracotta' if noise(x, y, z, 2, 61) < 0.72 else M + 'rusted_panel')
    for z in range(c - 5, c + 6):
        s.set(X0 + 24, DECK + 9, z, M + 'steel_truss')
    for i in range(1, 9):
        s.set(X0 + 25 + i, DECK + 8 - i // 3, c - 5, M + 'steel_truss')
    for x in range(X0 + 30, X0 + 52):
        s.set(x, DECK + 1, c + 9, M + 'industrial_pipe', axis='x')
    for x in (X0 + 3, X0 + 30, X0 + 55, X0 + 86):
        for z in (c - 9, c + 9):
            if s.free(x, DECK + 1, z) and s.get(x, DECK, z) is not None:
                s.mod('mooring_bollard', x, DECK + 1, z, 'north')
    for x, z, name in ((X0 + 2, c - 3, 'rope_coil'), (X0 + 2, c + 2, 'rope_coil'), (X0 + 4, c, 'mooring_bollard'), (X0 + 3, c + 5, 'oil_drum'), (X0 + 26, c, 'hose_reel'),
                       (X0 + 56, c + 5, 'hose_reel'), (X0 + 27, c - 9, 'oil_drum'), (X0 + 53, c - 8, 'supply_crate_green')):
        if s.free(x, DECK + 1, z):
            s.mod(name, x, DECK + 1, z, 'east')
    s.set(X0 + 96, fy, c - 2, 'grindstone', face='floor', facing='east')
    s.set(X0 + 96, fy, c + 2, 'grindstone', face='floor', facing='east')
    for side in (-1, 1):
        ax = X0 + 96
        az = c + side * (half(96, DECK) + 1)
        for y in range(D, DECK + 1):
            if s.get(ax, y, az) is None:
                s.set(ax, y, az, 'chain', axis='y')
    s.set(X0 + 103, fy + 1, c, 'iron_bars')
    s.set(X0 + 103, fy + 2, c, 'iron_bars')
    for z in (c - 9, c + 9):
        s.mod('searchlight', A1 - 1, floors[2] + 1, z, 'east', lit='false')
    for dz in (-2, -1, 1, 2):
        s.set(A1 - 4, roof + 6, c + dz, 'iron_bars')
    for x in range(A0, A0 + 5):
        for z in range(c - 2, c + 3):
            if x in (A0, A0 + 4) or abs(z - c) == 2:
                s.set(x, floors[2] + 11, z, 'gray_concrete') if (x + z) % 2 else None
    tx, tz = X0 + 46, c - 8
    s.set(tx, DECK, tz, 'grass_block', snowy='false')
    for y in range(DECK + 1, DECK + 5):
        s.set(tx, y, tz, 'oak_log', axis='y')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in (3, 4, 5):
                if abs(dx) + abs(dz) + (dy - 3) * 1.2 < 3.6 and (dx or dz or dy == 5) and s.free(tx + dx, DECK + dy, tz + dz):
                    s.leaves(tx + dx, DECK + dy, tz + dz)
    for (x, z) in deck:
        if s.get(x, DECK, z) == 'moss_block' and s.free(x, DECK + 1, z) and s.R.random() < 0.18:
            s.set(x, DECK + 1, z, s.R.choice(['short_grass', 'short_grass', 'fern', 'azalea']))
    s.overgrow(0.16, 0.06, min_y=D)
    s.write(112, 14, cut=(DECK - 1, 5))



def oil_rig():
    N, D = 43, 4
    CELLAR, MAIN = 13, 18
    s = Sea('oil_rig', N, 62, N, D, 61)
    c = N // 2
    legs = [(8, 8), (8, 34), (34, 8), (34, 34)]
    LEG = 'light_gray_concrete'

    def plate(x, z, y):
        n = noise(x, y, z, 5, 31)
        return 'moss_block' if noise(x, y, z, 4, 32) > 0.76 else M + 'rusted_panel' if n > 0.66 else M + 'metal_panel' if n < 0.3 else 'gray_concrete'
    for lx, lz in legs:
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 4:
                    for y in range(0, MAIN):
                        skin = abs(dx) == 2 or abs(dz) == 2 or abs(dx) + abs(dz) == 3
                        s.set(lx + dx, y, lz + dz, ('yellow_terracotta' if y in (D + 1, D + 2) else M + 'rusted_panel' if noise(lx + dx, y, lz + dz, 3, 33) > 0.7 else
                                                    'moss_block' if y <= D + 1 and noise(lx + dx, y, lz + dz, 2, 34) > 0.6 else LEG) if y else LEG)
    for a, b in ((legs[0], legs[1]), (legs[2], legs[3]), (legs[0], legs[2]), (legs[1], legs[3])):
        along_z = a[0] == b[0]
        for t in range(11, 24):
            x, z = (a[0], a[1] + t - 8) if along_z else (a[0] + t - 8, a[1])
            for y in (7, CELLAR - 1):
                s.set(x, y, z, M + 'steel_truss')
            k = t - 11
            for y in (8 + int(k * 4 / 12), 12 - int(k * 4 / 12)):
                if 7 < y < CELLAR - 1:
                    s.set(x, y, z, M + 'steel_truss')
    for x in range(5, 38):
        for z in range(5, 38):
            edge = x in (5, 37) or z in (5, 37)
            s.set(x, CELLAR, z, M + 'steel_truss' if edge or x % 8 == 5 or z % 8 == 5 else M + 'metal_grate')
            if edge and s.R.random() < 0.85:
                s.set(x, CELLAR + 1, z, 'iron_bars')
    for x in range(2, 41):
        for z in range(2, 41):
            edge = x in (2, 40) or z in (2, 40)
            s.set(x, MAIN, z, plate(x, z, MAIN))
            if edge and s.R.random() < 0.88:
                s.set(x, MAIN + 1, z, 'iron_bars')
    for lx, lz in legs:
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 4:
                    for y in range(CELLAR, MAIN):
                        s.set(lx + dx, y, lz + dz, LEG)
    px, pz = 34, 37
    for y in range(D - 1, CELLAR + 1):
        s.ladder(px, y, pz, 'south', outside=True)
    s.set(px, CELLAR + 1, pz, 'air')
    for x in range(px - 2, px + 3):
        for z in (pz, pz + 1, pz + 2):
            if (x, z) != (px, pz):
                s.set(x, D - 1, z, M + 'metal_grate')
    for i in range(5):
        s.stairs(20 + i, CELLAR + 1 + i, 30, 'stone_brick_stairs', 'east')
        s.set(20 + i, MAIN, 30, 'air')
        s.set(20 + i, MAIN, 31, s.get(20 + i, MAIN, 31))
        for y in range(CELLAR + 2 + i, MAIN + 1):
            s.set(20 + i, y, 30, 'air')
    for x in range(19, 26):
        for z in (29, 31):
            s.set(x, MAIN + 1, z, 'iron_bars')
    s.set(19, MAIN + 1, 30, 'iron_bars')
    g = MAIN + 1
    for h in range(0, 27):
        r = max(1, int(round(4 - h / 7.5)))
        for sx in (-1, 1):
            for sz in (-1, 1):
                s.set(c + sx * r, g + h, c + sz * r, M + 'steel_truss')
        if h % 5 == 4 or h == 26:
            for t in range(-r, r + 1):
                for q in (-r, r):
                    s.set(c + t, g + h, c + q, M + 'steel_truss')
                    s.set(c + q, g + h, c + t, M + 'steel_truss')
        elif r > 1:
            t = (h % 5) * (2 * r) // 4 - r
            for q in (-r, r):
                s.set(c + max(-r, min(r, t)), g + h, c + q, M + 'steel_truss')
                s.set(c + q, g + h, c + max(-r, min(r, -t)), M + 'steel_truss')
    for x in range(c - 1, c + 2):
        for z in range(c - 1, c + 2):
            s.set(x, g + 27, z, 'yellow_terracotta')
    s.set(c, g + 28, c, 'redstone_lamp', lit='false')
    for y in range(0, g + 27):
        s.set(c, y, c, M + 'industrial_pipe', axis='y')
    for x in range(c - 1, c + 2):
        for z in range(c - 1, c + 2):
            if (x, z) != (c, c):
                s.set(x, MAIN, z, M + 'metal_grate')
    for x, z in ((c - 2, c - 2), (c + 2, c - 2), (c - 2, c + 2), (c + 2, c + 2), (c - 3, c), (c + 3, c)):
        s.mod('wellhead', x, CELLAR + 1, z, 'north')
    for x in range(c - 6, c - 2):
        s.set(x, CELLAR + 2, c, M + 'industrial_pipe', axis='x') if x < c - 3 else None
    Q0, Q1, Z0, Z1 = 4, 15, 4, 17
    for k in range(2):
        fl = MAIN + 4 * k
        for x in range(Q0, Q1 + 1):
            for z in range(Z0, Z1 + 1):
                edge = x in (Q0, Q1) or z in (Z0, Z1)
                for y in range(fl + 1, fl + 4):
                    if edge:
                        win = y == fl + 2 and ((x in (Q0, Q1) and (z - Z0) % 3 == 2) or (z in (Z0, Z1) and (x - Q0) % 3 == 2))
                        s.set(x, y, z, ('glass_pane' if s.R.random() < 0.7 else 'air') if win else 'orange_concrete' if y == fl + 3 and k == 1 else s.R.choice(WHITE))
                    else:
                        s.set(x, y, z, 'air')
                s.set(x, fl + 4, z, 'gray_concrete' if k == 1 else 'light_gray_concrete')
    for y in (g, g + 1):
        s.set(Q1, y, 10, 'air')
    for y in range(g, MAIN + 9):
        s.ladder(Q0 + 1, y, Z1 - 1, 'east')
    HP = MAIN + 8
    hx, hz = 10, 10
    for x in range(hx - 8, hx + 9):
        for z in range(hz - 8, hz + 9):
            if abs(x - hx) + abs(z - hz) <= 12 and 0 <= x < N and 0 <= z < N:
                r = math.hypot(x - hx, z - hz)
                mark = (abs(x - hx) == 2 and abs(z - hz) <= 3) or (z == hz and abs(x - hx) <= 2)
                s.set(x, HP, z, 'white_concrete' if mark else 'yellow_concrete' if 5.6 <= r < 6.6 else 'green_concrete' if noise(x, 0, z, 4, 41) < 0.72 else 'moss_block')
    s.set(Q0 + 1, HP, Z1 - 1, 'air')
    s.ladder(Q0 + 1, HP, Z1 - 1, 'east')
    a = g
    for x in (7, 10):
        s.table(x, a, 7)
        s.table(x, a, 8)
        s.mod('metal_chair', x - 1, a, 7, 'east')
        s.mod('metal_chair', x + 1, a, 8, 'west')
    for i, name in enumerate(('kitchen_counter', 'stove', 'kitchen_sink', 'kitchen_counter')):
        s.mod(name, Q0 + 1, a, 11 + i, 'east')
    s.tall('fridge', Q0 + 1, a, 15, 'east')
    s.tall('vending_machine', Q1 - 1, a, 14, 'west') if False else None
    s.mod('life_ring', Q1 + 1, a + 1, 7, 'east')
    s.mod('life_ring', Q1 + 1, a + 1, 14, 'east')
    s.deco('corpse_bitten', 12, a, 13, 'east')
    s.zombie(9, a, 12)
    s.zombie(12, a, 6)
    b = MAIN + 5
    for z in (6, 9, 12):
        s.bed(Q1 - 2, b, z, 'east', 'red')
        s.tall('locker', Q1 - 1, b, z + 1, 'west')
    s.mod('radio_station', 7, b, Z0 + 1, 'south')
    s.mod('control_panel', 9, b, Z0 + 1, 'south')
    s.mod('office_chair', 8, b, Z0 + 2, 'north')
    s.chest(11, b, Z0 + 1, 'south', 'oil_rig')
    s.chest(Q0 + 1, b, 12, 'east', 'oil_rig')
    s.deco('corpse_sitting', 6, b, 9, 'east')
    s.zombie(9, b, 10)
    for cx, cz in ((30, 6), (36, 14)):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 4:
                    for y in range(g, g + 6):
                        s.set(cx + dx, y, cz + dz, 'white_concrete' if noise(cx + dx, y, cz + dz, 3, 43) < 0.7 else M + 'rusted_panel')
        s.set(cx, g + 6, cz, M + 'pipe_joint', facing='north')
    for z in range(8, 14):
        s.set(33, g + 2, z, M + 'industrial_pipe', axis='z') if z > 8 else None
    for x in range(22, 34):
        s.set(x, g, 12, M + 'industrial_pipe', axis='x')
    for z in range(13, 19):
        s.set(22, g, z, M + 'industrial_pipe', axis='z')
    s.mod('pipe_joint', 22, g, 12, 'north')
    container(s, 26, g, 34, 'orange', opened=True, fill='chest')
    container(s, 26, g + 3, 34, 'blue', fill='crates')
    container(s, 6, g, 36, 'gray', fill='drums')
    for x, z, name in ((24, 6, 'generator'), (25, 6, 'oil_drum'), (26, 6, 'oil_drum'), (25, 7, 'oil_drum'), (37, 22, 'hazard_barrel'), (37, 23, 'hazard_barrel'), (36, 26, 'ibc_tank'),
                       (5, 24, 'oil_drum'), (5, 25, 'jerry_can'), (6, 30, 'supply_crate_green'), (16, 36, 'relief_boxes'), (38, 30, 'rope_coil'), (30, 38, 'mooring_bollard'),
                       (18, 5, 'control_panel'), (20, 5, 'generator'), (38, 38, 'searchlight'), (3, 38, 'searchlight')):
        extra = {'lit': 'false'} if name in ('generator', 'searchlight') else {}
        s.mod(name, x, g, z, 'south' if z < c else 'north', **extra)
    kx, kz = 36, 34
    for y in range(g, g + 7):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                s.set(kx + dx, y, kz + dz, 'yellow_terracotta' if noise(kx + dx, y, kz + dz, 2, 45) < 0.75 else M + 'rusted_panel')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            s.set(kx + dx, g + 7, kz + dz, 'yellow_terracotta')
            if abs(dx) == 2 or abs(dz) == 2:
                s.set(kx + dx, g + 8, kz + dz, 'glass_pane' if s.R.random() < 0.6 else 'air')
            s.set(kx + dx, g + 9, kz + dz, 'yellow_terracotta')
    for i in range(1, 17):
        s.set(kx, g + 10 + i // 4, kz - 2 - i, M + 'steel_truss')
        if i % 4 == 0:
            s.set(kx, g + 9 + i // 4, kz - 2 - i, M + 'steel_truss')
    for y in range(g + 8, g + 14):
        s.set(kx, y, kz - 18, 'chain', axis='y')
    s.mod('crane_hook', kx, g + 7, kz - 18, 'north')
    fx, fz = 39, 3
    for i in range(0, 14):
        s.set(fx, g + i, fz, M + 'steel_truss' if i % 3 else M + 'industrial_pipe', **({} if i % 3 else {'axis': 'y'}))
    s.set(fx, g + 14, fz, 'campfire', lit='false', facing='north', signal_fire='false', waterlogged='false')
    for x in range(c - 4, c + 5):
        for z in range(c - 4, c + 5):
            if (x, z) != (c, c):
                s.set(x, g + 2, z, M + 'metal_grate' if abs(x - c) < 4 and abs(z - c) < 4 else M + 'steel_truss')
    for i in range(2):
        s.stairs(c - 6 + i, g + i, c + 3, 'stone_brick_stairs', 'east')
    s.set(c - 4, g + 2, c + 3, M + 'metal_grate')
    for x in range(c + 2, c + 5):
        for z in range(c - 4, c - 1):
            for y in (g + 3, g + 4):
                edge = not (x == c + 3 and z == c - 3)
                s.set(x, y, z, ('glass_pane' if y == g + 4 and (x == c + 3 or z == c - 3) else 'white_concrete') if edge else 'air')
            s.set(x, g + 5, z, 'light_gray_concrete')
    s.set(c + 2, g + 3, c - 3, 'air')
    s.set(c + 2, g + 4, c - 3, 'air')
    s.mod('control_panel', c + 3, g + 3, c - 3, 'west')
    for z in range(22, 27):
        for y in (g, g + 1):
            for x in range(25, 34):
                if not (y == g + 1 and z in (22, 26)):
                    s.set(x, y, z, M + 'industrial_pipe', axis='x')
    for x in (24, 34):
        for z in (21, 27):
            for y in (g, g + 1, g + 2):
                s.set(x, y, z, M + 'steel_truss')
    for side_z in (13, 24):
        for x in (41, 42):
            for z in range(side_z, side_z + 4):
                for y in (MAIN, MAIN + 1):
                    s.set(x, y, z, 'white_concrete' if y == MAIN + 1 and side_z < z < side_z + 3 else 'orange_concrete')
        for z in (side_z, side_z + 3):
            for y in (MAIN + 2, MAIN + 3):
                s.set(40, y, z, M + 'steel_truss')
            s.set(41, MAIN + 3, z, M + 'steel_truss')
            s.set(41, MAIN + 2, z, 'chain', axis='y')
        for z in range(side_z, side_z + 4):
            s.set(40, MAIN + 1, z, 'air')
    for x in range(26, 37):
        s.set(x, MAIN, 40, M + 'hazard_block') if x % 2 else None
    for z in range(28, 40):
        s.set(40, MAIN, z, M + 'hazard_block') if z % 2 else None
    for x, z in ((hx - 5, hz - 3), (hx - 5, hz + 3), (hx + 5, hz - 3), (hx + 5, hz + 3), (hx - 3, hz - 5), (hx + 3, hz - 5), (hx - 3, hz + 5), (hx + 3, hz + 5)):
        s.set(x, HP, z, 'redstone_lamp', lit='false')
    wx, wz = Q1 + 2, Z1 + 2
    for y in range(HP + 1, HP + 5):
        s.set(hx + 7, y, hz + 7, 'spruce_fence') if s.get(hx + 7, HP, hz + 7) else None
    if s.get(hx + 7, HP, hz + 7):
        s.set(hx + 6, HP + 4, hz + 7, 'orange_wool')
        s.set(hx + 5, HP + 4, hz + 7, 'white_wool')
    for y in range(g, g + 9):
        s.set(18, y, 3, M + 'steel_truss')
    s.mod('satellite_dish', 18, g + 9, 3, 'south')
    s.mod('satellite_dish', 19, g + 6, 3, 'east')
    lx2, lz2 = 8, 5
    for y in range(D - 1, CELLAR + 1):
        s.ladder(lx2, y, lz2, 'north', outside=True)
    s.set(lx2, CELLAR + 1, lz2, 'air')
    for x in range(lx2 - 2, lx2 + 3):
        for z in (lz2, lz2 - 1, lz2 - 2):
            if (x, z) != (lx2, lz2):
                s.set(x, D - 1, z, M + 'metal_grate')
    for x, z, name in ((14, 20, 'generator'), (14, 22, 'ibc_tank'), (28, 12, 'ibc_tank'), (30, 24, 'oil_drum'), (31, 24, 'oil_drum'), (12, 12, 'hazard_barrel'), (26, 30, 'supply_crate_blue'),
                       (16, 28, 'control_panel'), (24, 16, 'oil_drum')):
        s.mod(name, x, CELLAR + 1, z, 'north', **({'lit': 'false'} if name == 'generator' else {}))
    for z in range(8, 34):
        if z not in (20, 21, 22):
            s.set(26, CELLAR + 3, z, M + 'industrial_pipe', axis='z') if z % 9 else s.set(26, CELLAR + 3, z, M + 'pipe_joint', facing='north')
    for x, z in ((20, 26), (30, 20), (12, 30), (33, 30), (20, 10), (28, 28)):
        s.zombie(x, g, z)
    for x, z in ((12, 20), (28, 14), (20, 34)):
        s.zombie(x, CELLAR + 1, z)
    s.overgrow(0.14, 0.08, min_y=D + 1)
    s.write(48, 12, pillar=LEG, cut=(MAIN + 3, CELLAR + 2))


if __name__ == '__main__':
    which = sys.argv[1:] or ['life_raft', 'fishing_boat', 'speedboat', 'sailboat', 'cargo_ship', 'oil_rig']
    for name in which:
        globals()[name]()
