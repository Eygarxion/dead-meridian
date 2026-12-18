import collections
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import reconnect
from arch import Site
from reconnect import nbt
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full
from school2 import Campus, Draft
from scrap2 import HUB, JX, M, ROT, SD, SW, Yard, turn

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base', 'waste_depot')
JIG = 'deadmeridian:waste_depot_sector'
LOOT, RARE = 'deadmeridian:chests/waste_depot', 'deadmeridian:chests/waste_depot_control'
SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'packed_mud'}
PLANTS = {'short_grass', 'tall_grass', 'fern', 'poppy', 'dandelion', 'dead_bush', 'oak_sapling', 'moss_carpet', 'azalea'}
COLORS.update({M + 'waste_drum': (220, 190, 30), M + 'hazard_barrel': (230, 170, 30), M + 'generator': (200, 140, 30), M + 'control_panel': (70, 80, 90), M + 'server_rack': (30, 32, 36), M + 'radio_rack': (40, 44, 48),
               M + 'industrial_pipe': (120, 124, 120), M + 'vent_duct': (150, 154, 156), M + 'concrete_panel_hazard': (200, 170, 40), M + 'metal_grate': (110, 112, 114), M + 'emergency_lamp': (200, 40, 30)})


class Depot(Yard, Campus):
    def __init__(self, name, size, seed, v=0):
        Site.__init__(self, 'waste_depot/' + name, *size, seed)
        self.loot, self.v, self.base, self.gap = LOOT, v, 0, None
        self.mask, self.outer, self.windows, self.boards, self.chests, self.climb = set(), [], [], [], 0, []
        self.jigs = []

    @classmethod
    def load(cls, name, seed):
        root, _, blocks, _ = reconnect.read(os.path.join(BASE, name + '.nbt'))
        size = [max(k[i] for k in blocks) + 1 for i in range(3)]
        p = cls(name, size, seed, int(name[-1]))
        for pos, (n, props) in blocks.items():
            if n not in ('air', 'cave_air', 'jigsaw'):
                p.blocks[pos] = (n, dict(props))
        for e in root['blocks'].value:
            pos = tuple(e['pos'].value)
            if 'nbt' in e and p.get(*pos) == 'chest':
                p.nbt[pos] = {'id': 'minecraft:chest', 'LootTable': nbt.plain(e['nbt'].value['LootTable'])}
                p.keep.add(pos)
        jx, jy, jz = next(k for k, v in blocks.items() if v[0] == 'jigsaw')
        p.base = jy - 1
        return p

    def surface(self):
        g = self.base
        for pos, (n, _) in list(self.blocks.items()):
            if n in PLANTS or n.endswith(('_leaves', '_log')) and pos[1] > g and n != 'spruce_log':
                self.blocks.pop(pos)
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                for y in range(g, -1, -1):
                    n = self.get(x, y, z)
                    if n in SOIL and (y == g or self.get(x, y + 1, z) in (None, 'water')):
                        k = self.n(x, z, 4, 31)
                        self.set(x, y, z, 'gravel' if k > 0.66 and y == g else 'tuff' if k > 0.5 else 'light_gray_concrete' if k > 0.28 else 'brown_terracotta')
                    if n is not None:
                        break
        for x in range(1, self.size[0]):
            for z in range(1, self.size[2]):
                n, r = self.get(x, g, z), self.R.random()
                if self.get(x, g + 1, z) is None and self.get(x, g, z) is not None:
                    if n == 'brown_terracotta' and r < 0.22:
                        self.set(x, g + 1, z, 'dead_bush')
                    elif n in ('tuff', 'gravel') and r < 0.05:
                        self.set(x, g + 1, z, 'moss_carpet')

    def gate(self, x0, x1):
        g = self.base
        self.gap = (x0, x1)
        for x in range(x0, x1 + 1):
            for y in range(g + 1, g + 5):
                self.set(x, y, 0, None)
            for z in range(0, 3):
                if (self.get(x, g + 1, z) or '') in PLANTS or z == 0:
                    self.set(x, g + 1, z, None)
        x = x0 - 2
        for y in range(g + 1, g + 5):
            self.set(x, y, 0, None)
        if self.get(x, g + 1, 1) is None or self.get(x, g + 1, 1) in PLANTS:
            for y in range(g + 1, g + 4):
                self.set(x, y, 1, 'polished_basalt', axis='y')
            self.mod('radiation_sign', x, g + 2, 0, 'north')
        else:
            for y in range(g + 1, g + 4):
                self.set(x, y, 0, 'iron_bars')

    def free(self, x, z, n=1):
        g = self.base
        return all((self.get(x, g + 1 + k, z) is None or self.get(x, g + 1 + k, z) in PLANTS) for k in range(n)) and full(self.get(x, g, z))

    def put_decor(self, items):
        g = self.base
        for name, x, z, f in items:
            if self.free(x, z, 2):
                if name in ('locker', 'server_rack'):
                    self.tall(name, x, g + 1, z, f)
                else:
                    self.mod(name, x, g + 1, z, f, **({'lit': 'false'} if name == 'generator' else {}))
                self.keep.add((x, g + 1, z))

    def deliver(self, strict=False):
        self.fix_bodies()
        if strict:
            self.validate(verbose=False)
        self.finish(verbose=False)
        import decor
        import shapes
        live = {k: v for k, v in self.blocks.items() if v[0] != 'air'}
        report = {'baglanti': len(shapes.audit(live)), 'dekor': collections.Counter((n, w) for _, n, w, _, _ in decor.problems(live)).most_common(4),
                  'sandik': [self.nbt[k]['LootTable'].split('/')[1] for k in self.nbt if self.get(*k) == 'chest'],
                  'toprak': sum(1 for (x, y, z), (n, _) in live.items() if n in SOIL - {'packed_mud'} and (x, y + 1, z) not in live),
                  'deger': sum(1 for n, _ in live.values() if n in ('iron_block', 'anvil', 'hopper', 'cauldron', 'lightning_rod', 'smooth_quartz') or 'copper' in n and 'door' not in n)}
        if strict:
            report.update({k: v for k, v in self.check().items() if k in ('bad', 'rooms')})
        self.nbt = {k: d for k, d in self.nbt.items() if self.get(*k) == 'chest'}
        self.fill_air()
        y = self.base + 1
        for x, z, front, pool in self.jigs:
            self.set(x, y, z, 'jigsaw', orientation=front + '_up')
            self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': JIG, 'target': JIG, 'pool': pool, 'joint': 'rollable', 'final_state': 'minecraft:air', 'selection_priority': 0, 'placement_priority': 0}
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report

    def fix_bodies(self):
        import decor
        live = {k: v for k, v in self.blocks.items() if v[0] != 'air'}
        for pos, name, why, _, _ in decor.problems(live):
            if why == 'support' and name.startswith('corpse'):
                self.set(*pos, None)
                below = (pos[0], pos[1] - 1, pos[2])
                if full(self.get(*below)) and self.get(*pos) is None:
                    self.swaps = getattr(self, 'swaps', []) + [pos]
        for x, y, z in getattr(self, 'swaps', [])[:1]:
            if self.get(x, y, z) is None and self.get(x, y, z - 1) is None and full(self.get(x, y - 1, z - 1)):
                self.mod('body_bag', x, y, z, 'north')

    def trailer(self, x, z, color):
        g = self.base
        for dz in range(5):
            for dx in (-1, 0, 1):
                if not self.free(x + dx, z + dz, 4):
                    return False
        for dz in range(5):
            for dx in (-1, 0, 1):
                end, side = dz in (0, 4), dx != 0
                for dy in range(3):
                    gate = dz == 4 and not side and dy < 2
                    self.set(x + dx, g + 2 + dy, z + dz, M + ('container_door' if gate else 'container_' + color), rail=('bottom', 'none', 'top')[dy], post=str(end and side).lower())
                if dz in (2, 3) and side or dz == 0 and dx == 0:
                    self.set(x + dx, g + 1, z + dz, 'black_concrete' if side else 'polished_basalt', **({} if side else {'axis': 'y'}))
                else:
                    self.set(x + dx, g + 1, z + dz, None)
        return True


def dock(p):
    spans = collections.defaultdict(set)
    for (x, y, z), (n, _) in p.blocks.items():
        if n == M + 'truck_cab':
            spans[x // 8].add((x, z))
    done = 0
    for cells in spans.values():
        xs, zs = sorted({c[0] for c in cells}), [c[1] for c in cells]
        if len(xs) == 3 and p.trailer(xs[1], max(zs) + 1, p.R.choice(['red', 'blue', 'green', 'orange', 'gray'])):
            done += 1
    if all(p.free(x, z, 3) for x in range(48, 52) for z in range(13, 18)):
        p.crate(48, 13, 4, 'gray')
    p.put_decor([('traffic_cone', 5, 12, 'north'), ('traffic_cone', 49, 12, 'north'), ('portable_floodlight', 3, 13, 'east'), ('oil_drum', 50, 19, 'north'), ('jerry_can', 51, 19, 'north')])
    return done


def warehouse(p):
    walls = {(x, z) for (x, y, z), (n, _) in p.blocks.items() if y == p.base + 4 and n in ('light_gray_concrete', 'gray_concrete', 'yellow_concrete', 'glass_pane')}
    x0, x1 = min(c[0] for c in walls if c[0] > 1), max(c[0] for c in walls)
    z0, z1 = min(c[1] for c in walls if c[1] > 0), max(c[1] for c in walls)
    top = max(y for (x, y, z), (n, _) in p.blocks.items() if x0 < x < x1 and z0 < z < z1 and n.startswith('smooth_stone'))
    for x in range(x0, x1 + 1, 6):
        for z in (z0 - 1, z1 + 1):
            if all(p.get(x, y, z) in (None, 'vine') or p.get(x, y, z) in PLANTS for y in range(1, top)):
                for y in range(0, top + 1):
                    p.set(x, y, z, M + 'steel_truss' if y else 'gray_concrete')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                p.set(x, top + 1, z, M + 'corrugated_panel')
    mid = (z0 + z1) // 2
    for x in range(x0 + 3, x1 - 2):
        for dz in (-1, 0, 1):
            p.set(x, top + 1, mid + dz, M + 'corrugated_panel' if dz else 'glass')
        if x % 6 == 0:
            p.set(x, top + 2, mid, M + 'vent_duct')
    for x in range(x0 + 5, x1 - 4, 9):
        for dz in (-4, 4):
            p.set(x, top + 1, mid + dz, M + 'vent_duct')
            p.set(x, top + 2, mid + dz, M + 'metal_grate')
    g = p.base
    inside = [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)]
    for x in range(x0 + 4, x1 - 2, 8):
        for z in (z0 + 3, z1 - 3):
            for y in range(top - 1, g + 2, -1):
                if p.get(x, y, z) is None and full(p.get(x, y + 1, z)):
                    p.lamp(x, y, z, flicker=True)
                    break
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if p.get(x, top - 1, z) is None and z == mid:
                p.set(x, top - 1, z, M + 'industrial_pipe', axis='x')
    for z in (z0 + 1, z1 - 1):
        for x in range(x0 + 2, x1 - 5, 12):
            if all(p.free(x + i, z, 3) for i in range(3)):
                for i, name in enumerate(('control_panel', 'locker', 'locker')):
                    p.put_decor([(name, x + i, z, 'south' if z == z0 + 1 else 'north')])
    p.R.shuffle(inside)
    made = 0
    for x, z in inside:
        if made < 3 and all(p.free(x + i, z + j, 3) for i in range(-1, 6) for j in range(-1, 4) if x0 < x + i < x1 and z0 < z + j < z1) and x + 6 < x1 and z + 4 < z1 and z > z0 + 1 and x > x0 + 1 and abs(z + 1 - mid) > 2:
            for i in range(5):
                for j in range(3):
                    for dy in range(3):
                        end, side = i in (0, 4), j in (0, 2)
                        p.set(x + i, g + 1 + dy, z + j, M + ('container_door' if end and not side and dy < 2 else 'container_' + ('green', 'gray', 'orange')[made]), rail=('bottom', 'none', 'top')[dy], post=str(end and side).lower())
            made += 1
    return made


def ponds(p):
    g = p.base
    water = {(x, z) for (x, y, z), (n, _) in p.blocks.items() if n == 'water'}
    rim = {(x + dx, z + dz) for x, z in water for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - water
    for x, z in rim:
        y = g + 1 if p.get(x, g + 1, z) == 'light_gray_concrete' else g
        if p.get(x, y, z) is not None:
            p.set(x, y, z, 'yellow_concrete' if (x + z) % 4 < 2 else 'black_concrete')
            if p.get(x, y + 1, z) is None and (x + z) % 6 and p.chance(0.8):
                p.set(x, y + 1, z, 'iron_bars')
    p.put_decor([('waste_drum', 4, 17, 'north'), ('waste_drum', 5, 17, 'north'), ('hazard_barrel', 6, 18, 'north'), ('ibc_tank', 22, 17, 'north'), ('ibc_tank', 23, 17, 'north'), ('portable_floodlight', 30, 17, 'north'), ('waste_drum', 47, 18, 'north')])


def casks(p):
    p.put_decor([('portable_floodlight', 4, 19, 'north'), ('portable_floodlight', 52, 19, 'north'), ('waste_drum', 10, 20, 'north'), ('waste_drum', 11, 20, 'north'), ('traffic_cone', 20, 20, 'north'), ('traffic_cone', 36, 20, 'north')])
    if all(p.free(x, z, 4) for x in range(13, 18) for z in range(19, 22)):
        p.crate(13, 19, 5, 'gray')


def sector(name, seed):
    p = Depot.load(name, seed)
    kind = name[:-2]
    p.surface()
    if kind in EXTRA:
        EXTRA[kind](p)
    p.gate(*((28, 31) if kind == 'gatehouse' else (57, 58)))
    if kind == 'gatehouse':
        for x in range(28, 32):
            for y in (1, 2, 3):
                p.set(x, y, 1, None)
    p.jigs.append((JX, SD - 1, 'south', 'minecraft:empty'))
    p.set(JX, p.base + 1, SD - 1, None)
    return p


EXTRA = {'dock': dock, 'warehouse': warehouse, 'ponds': ponds, 'casks': casks}


def engine_hall(p, room):
    x0, z0, x1, z1 = p.bounds(room)
    for x in range(x0 + 1, x1, 3):
        for z in (z0 + 2, z0 + 5):
            if p.fits(room, [(x, z), (x, z - 1)]):
                p.item(room, 'generator', x, z, 'south', lit='true' if p.chance(0.25) else 'false')
                for y in range(2, 5):
                    p.set(x, y, z - 1, M + 'industrial_pipe', axis='y')
                p.set(x, 1, z - 1, M + 'vent_duct')
                p.no_furniture.add((x, z - 1))
    for x in range(x0, x1 + 1):
        if p.get(x, 4, z0 + 3) is None:
            p.set(x, 4, z0 + 3, M + 'industrial_pipe', axis='x')
    p.run(room, ['control_panel', 'control_panel']) or p.run(room, ['control_panel'], False)
    p.run(room, ['oil_drum', 'oil_drum'], False)
    p.some(room, ['jerry_can', 'locker', 'ibc_tank'], 3, False)
    p.stash(room, LOOT)


def power_room(p, room):
    x0, z0, x1, z1 = p.bounds(room)
    for z in (z0 + 2, z0 + 5):
        for x in range(x0 + 1, x1):
            if p.fits(room, [(x, z)]) and p.chance(0.9):
                p.tall(p.R.choice(['server_rack', 'radio_rack']), x, 1, z, 'south')
                p.keep |= {(x, 1, z), (x, 2, z)}
    p.run(room, ['control_panel', 'control_panel', 'control_panel']) or p.run(room, ['control_panel'])
    p.some(room, ['filing_cabinet', 'trash_bin'], 2)


def control_room(p, room, table=None):
    x0, z0, x1, z1 = p.bounds(room)
    y = room.y
    for z, names in ((z0 + 2, ['computer_monitor', 'computer_monitor', 'radio_station']), (z0 + 5, ['computer_monitor', 'scattered_papers', 'computer_monitor'])):
        for k, x in enumerate(range(x0 + 1, x1)):
            if p.fits(room, [(x, z)]):
                p.item(room, 'metal_table', x, z)
                n = names[k % 3]
                p.item(room, n, x, z, 'south', dy=2, **({'lit': 'true' if p.chance(0.2) else 'false'} if n == 'computer_monitor' else {}))
                if k % 2 == 0:
                    p.one(room, 'office_chair', x, z + 1, 'north')
    p.run(room, ['control_panel'] * 4) or p.run(room, ['control_panel'] * 2, False)
    p.run(room, ['map_table'], False)
    p.some(room, ['filing_cabinet', 'trash_bin', 'locker'], 2)
    if table:
        p.stash(room, table)


def wash(p, room):
    p.run(room, ['locker'] * 3)
    p.run(room, ['metal_bench', 'metal_bench'], False)
    for _ in range(3):
        p.run(room, ['portable_sink'], False)
    x0, z0, x1, z1 = p.bounds(room)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            p.set(x, 0, z, 'yellow_concrete' if z % 3 == 0 else 'white_concrete')
    p.hang(room, 'sign_decon', 1, 3)
    p.stash(room, LOOT)


def lounge(p, room):
    p.run(room, ['fridge', 'kitchen_counter', 'stove']) or p.run(room, ['fridge'])
    p.run(room, ['sofa', 'sofa'], False)
    p.run(room, ['locker', 'locker'])
    x0, z0, x1, z1 = p.bounds(room)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    if p.fits(room, [(cx, cz), (cx - 1, cz), (cx + 1, cz)]):
        p.item(room, 'wooden_table', cx, cz)
        p.item(room, 'wooden_chair', cx - 1, cz, 'east')
        p.item(room, 'wooden_chair', cx + 1, cz, 'west')
    n = 0
    for x, z, f in p.ring(room):
        dx, dz = STEP[f]
        if n < 2 and p.fits(room, [(x, z), (x + dx, z + dz)]):
            p.cot('bunk_bed', x + dx, room.y + 1, z + dz, OPP[f])
            p.keep |= {(x, room.y + 1, z), (x + dx, room.y + 1, z + dz)}
            n += 1


def stack(p, x, z, y0, y1):
    for y in range(y0, y1 + 1):
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            p.set(x + dx, y, z + dz, 'red_concrete' if y >= y1 - 1 else 'white_concrete' if y >= y1 - 3 else 'gray_concrete')


def hub(v, seed):
    p = Depot('hub_%d' % v, (HUB, 24, HUB), seed, v)
    c = HUB // 2
    mx = lambda x, w=1: x if v == 0 else HUB - 1 - x - (w - 1)
    for x in range(HUB):
        for z in range(HUB):
            k = p.n(x, z, 4, 8)
            lane = abs(x - c) <= 2 or abs(z - c) <= 2
            p.set(x, 0, z, ('gravel' if k > 0.85 else 'gray_concrete') if lane else 'light_gray_concrete' if k > 0.62 else 'tuff' if k > 0.54 else 'brown_terracotta' if k < 0.14 else 'gray_concrete')
            if lane and (abs(x - c) == 2 and abs(z - c) > 12 or abs(z - c) == 2 and abs(x - c) > 12):
                p.set(x, 0, z, 'yellow_concrete' if (x + z) % 4 < 2 else 'black_concrete')

    def mirror(d):
        if v:
            d.cells = {(HUB - 1 - x, z): ch for (x, z), ch in d.cells.items()}
        return d

    def ext(x, dy, z):
        if dy == 0:
            return 'gray_concrete'
        if (x, z) in {(a, b) for a in (6, 28) for b in (6, 19, 28)}:
            return 'gray_concrete'
        if dy == 1:
            return 'yellow_concrete' if (x + z) % 4 < 2 else 'black_concrete'
        return M + 'concrete_panel' if dy < 4 else 'gray_concrete'

    def ext2(x, dy, z):
        return 'gray_concrete' if dy in (0, 4) or (x, z) in {(a, b) for a in (6, 28) for b in (6, 19)} else M + 'corrugated_panel'
    g = Draft().room('C', 7, 16, 27, 18).room('C', 16, 7, 18, 27)
    for x in range(16, 19):
        for z in (15, 19):
            g.put('C', x, z)
    for z in range(16, 19):
        for x in (15, 19):
            g.put('C', x, z)
    g.room('R', 7, 7, 14, 14).room('V', 20, 7, 27, 14).room('U', 7, 20, 10, 27).room('S', 12, 20, 14, 27).room('E', 20, 20, 27, 27)
    g.put('D', 15, 11).put('D', 19, 11).put('D', 9, 19).put('O', 15, 27).put('O', 19, 23, 19, 24)
    g.put('O', 16, 6, 18, 6).put('O', 16, 28, 18, 28).put('O', 6, 16, 6, 18).put('O', 28, 16, 28, 18)
    g = mirror(g).glaze(private='U')
    fl = {'C': 'smooth_stone', 'R': 'polished_andesite', 'V': 'polished_andesite', 'E': 'stone', 'U': 'white_concrete', 'S': 'smooth_stone', 'N': 'oak_planks', 'L': 'oak_planks'}
    p.raise_up(0, 5, g, ext, inner='white_concrete', floor='smooth_stone', floors=fl, front='spruce_door', door='spruce_door')
    u = Draft().room('C', 7, 16, 27, 18).room('R', 7, 7, 17, 14).room('L', 19, 7, 27, 14).room('S', 12, 20, 14, 27)
    u.put('D', 12, 15).put('D', 23, 15).put('O', 13, 19).put('D', 24, 19).put('_', 12, 22, 14, 27)
    u = mirror(u).glaze(lambda x, z: False)
    p.raise_up(5, 5, u, ext2, inner='white_concrete', floor='smooth_stone', floors=fl, front='spruce_door', door='spruce_door')
    for x in range(6, 29):
        for z in range(20, 29):
            if (x, z) not in u.cells:
                p.set(x, 5, z, 'light_gray_concrete')
                if x in (6, 28) or z == 28:
                    p.set(x, 6, z, 'gray_concrete')
                    if (x + z) % 3:
                        p.set(x, 7, z, 'iron_bars')
    for x, z in u.cells:
        p.set(x, 10, z, 'light_gray_concrete')
        if any((x + dx, z + dz) not in u.cells for dx, dz in STEP.values()):
            p.set(x, 11, z, 'gray_concrete')
    p.flight(mx(12, 3), 26, 0, 5, 'north', width=3, tread='stone_brick_stairs', deck='smooth_stone')
    for x, z, side in g.piers:
        dx, dz = STEP[side]
        for y in range(0, 6):
            p.set(x + dx, y, z + dz, 'gray_concrete' if y < 5 else 'yellow_concrete')
        p.mask.add((x + dx, z + dz))
    for x0, z0, dx, dz in ((15, 5, 1, 0), (15, 29, 1, 0), (5, 15, 0, 1), (29, 15, 0, 1)):
        for i in range(5):
            p.set(x0 + dx * i, 4, z0 + dz * i, 'yellow_concrete' if i % 2 else 'black_concrete')
    for room in p.rooms:
        if room.kind == 'R':
            control_room(p, room, RARE if room.y else None)
        elif room.kind == 'V':
            power_room(p, room)
        elif room.kind == 'E':
            engine_hall(p, room)
        elif room.kind == 'U':
            wash(p, room)
        elif room.kind == 'L':
            lounge(p, room)
        elif room.kind == 'C':
            p.hang(room, 'notice_board')
            p.hang(room, 'radiation_sign', 2)
            p.litter(room, ['scattered_papers', 'debris', 'blood_pool', 'shell_casings'], 10)
        p.lights(room, step=4)
    for x in (mx(21, 2), mx(25, 2)):
        stack(p, x, 25, 6, 15)
    for x in range(20, 28):
        p.set(mx(x), 6, 21, M + 'industrial_pipe', axis='x')
        if x % 3 == 0:
            p.set(mx(x), 6, 22, M + 'vent_duct')
            p.set(mx(x), 7, 22, M + 'metal_grate')
    for x, z, n in ((8, 23, 'ac_unit'), (8, 25, 'ac_unit'), (10, 23, 'ac_unit')):
        p.prop(n, mx(x), z, 'south', y=6)
    for x, z in ((9, 9), (9, 12), (13, 9)):
        p.prop('ac_unit', mx(x), z, 'south', y=11)
    p.prop('satellite_dish', mx(24), 9, 'south', y=11)
    p.prop('satellite_dish', mx(21), 12, 'south', y=11)
    for x in range(15, 20):
        for z in range(9, 13):
            p.set(x, 11, z, M + 'corrugated_panel')
            if x in (15, 19) or z in (9, 12):
                p.set(x, 12, z, M + 'metal_grate')
    for y in range(11, 20):
        p.set(mx(26), y, 17, M + 'steel_truss' if y < 18 else 'iron_bars')
    for side, z0 in ((5, 8), (29, 22)):
        for z in range(z0, z0 + 5):
            for y in (2, 3):
                if p.get(side, y, z) is None and full(p.get(side + (1 if side == 5 else -1), y, z)):
                    p.set(side, y, z, M + 'industrial_pipe', axis='z')
    for x, z, f in ((2, 2, 'south'), (32, 2, 'south'), (2, 32, 'north'), (32, 32, 'north')):
        p.mod('searchlight', x, 1, z, f, lit='true' if p.chance(0.5) else 'false')
    for x, z, f in ((10, 3, 'north'), (24, 31, 'south')):
        p.banner(x, z, f)
    for x, z, f in ((3, 24, 'west'), (31, 10, 'east')):
        p.banner(x, z, f)
    for name, x, z, f in (('hazard_barrel', 7, 31, 'north'), ('waste_drum', 8, 31, 'north'), ('waste_drum', 8, 32, 'north'), ('concrete_barrier', 22, 3, 'north'), ('concrete_barrier', 23, 3, 'north'), ('traffic_cone', 12, 2, 'north'),
                          ('waste_drum', 30, 30, 'north'), ('hazard_barrel', 31, 29, 'north'), ('corpse_scientist', 21, 32, 'north'), ('body_bag', 3, 13, 'north'), ('jerry_can', 30, 22, 'north'), ('oil_drum', 31, 23, 'north')):
        p.prop(name, x, z, f)
    for x, z in ((13, 4), (21, 30)):
        p.pole(x, z, 'south', True)
    p.shatter(0.2)
    p.webs(0.05)
    p.ivy(0.015, test=lambda x, y, z: y < 5)
    p.weeds()
    for x, z, f in ((c, 0, 'north'), (HUB - 1, c, 'east'), (c, HUB - 1, 'south'), (0, c, 'west')):
        p.jigs.append((x, z, f, 'deadmeridian:waste_depot/sectors'))
        p.set(x, 1, z, None)
    p.entry = (c, 1, 3)
    return p


def assemble(center, parts):
    out = {}
    for (x, y, z), b in center.blocks.items():
        if b[0] not in ('jigsaw', 'air'):
            out[(x + SD, y + 3, z + SD)] = b
    c = HUB // 2
    for r, (tx, tz) in enumerate([(c, -1), (HUB, c), (c, HUB), (-1, c)]):
        jx, jz = turn(JX, SD - 1, r)
        for (x, y, z), b in parts[r].blocks.items():
            if b[0] in ('jigsaw', 'air'):
                continue
            rx, rz = turn(x, z, r)
            props = dict(b[1])
            if props.get('facing') in ROT:
                props['facing'] = ROT[(ROT.index(props['facing']) + r) % 4]
            key = (rx - jx + tx + SD, y - parts[r].base + 3, rz - jz + tz + SD)
            assert key not in out, key
            out[key] = (b[0], props)
    return out


def combos(hubs, sectors):
    import player
    R = random.Random(4)
    bad = collections.Counter()
    sets = [[s] * 4 for s in sectors] + [R.sample(sectors, 4) for _ in range(24)]
    for i, parts in enumerate(sets):
        blocks = assemble(hubs[i % 2], parts)
        assert len({(k[0], k[2]) for k in blocks}) == 85 * 85
        seen, _ = player.explore(blocks, (SD + HUB // 2, 4, SD + 3))
        cells = {(x, z) for x, z, t in seen if 3.4 < t < 5.6}
        for r, part in enumerate(parts):
            tx, tz = [(HUB // 2, -1), (HUB, HUB // 2), (HUB // 2, HUB), (-1, HUB // 2)][r]
            jx, jz = turn(JX, SD - 1, r)
            gx, gz = turn(part.gap[0], 0, r)
            if (gx - jx + tx + SD, gz - jz + tz + SD) not in cells:
                bad[(part.path, 'giris')] += 1
    return len(sets), bad


def build_all():
    hubs = [hub(v, 71000 + v) for v in (0, 1)]
    sectors = [sector('%s_%d' % (n, v), 71100 + 10 * k + v) for k, n in enumerate(('trenches', 'warehouse', 'casks', 'ponds', 'gatehouse', 'dock')) for v in (0, 1)]
    for p in hubs:
        print(p.path, p.size, p.deliver(True))
    for p in sectors:
        print(p.path, p.size, p.deliver())
    print('birlesim', combos(hubs, sectors))
    for p in hubs + sectors:
        p.render(os.path.join(PREV, 'depot_%s.png' % p.path.split('/')[1]), yaw=-25, pitch=38, scale=14, size=(800, 800))
    for p in hubs:
        for lo, tag in ((0, 'g'), (5, 'u')):
            s = Struct(HUB, 24, HUB)
            s.blocks = {(k[0], k[1] - lo, k[2]): b for k, b in p.blocks.items() if lo <= k[1] <= lo + 3}
            s.render(os.path.join(PREV, '%s_%s.png' % (p.path.split('/')[1], tag)), yaw=0, pitch=68, scale=22, size=(800, 800))
    s = Struct(85, 30, 85)
    s.blocks = assemble(hubs[0], [sectors[0], sectors[2], sectors[8], sectors[10]])
    s.render(os.path.join(PREV, 'depot_all.png'), yaw=-35, pitch=42, scale=11, size=(1500, 1200))


if __name__ == '__main__':
    build_all()
