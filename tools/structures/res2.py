import collections
import json
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
from arch import Site
from hosp2 import Simulator, Wing
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full
from school2 import Campus, Draft

LH, WD, RL = 8, 7, 14
M = 'deadmeridian:'
CORR, DOOR, SHAFT = M + 'research_corridor', M + 'research_door', M + 'research_shaft'
CHEST, RARE = M + 'chests/research_facility', M + 'chests/research_rare'
PAL = {1: dict(floor=('white_concrete', 'light_gray_concrete'), wall='white_concrete', stripe='light_blue_concrete', base='light_gray_concrete', ceil='light_gray_concrete', line='light_blue_concrete'),
       2: dict(floor=('white_concrete', 'polished_diorite'), wall='white_concrete', stripe='cyan_concrete', base='cyan_terracotta', ceil='smooth_stone', line='cyan_concrete'),
       3: dict(floor=('polished_deepslate', 'deepslate_tiles'), wall='deepslate_bricks', stripe='yellow_concrete', base='black_concrete', ceil='polished_deepslate', line='yellow_concrete')}
COLORS.update({'cyan_stained_glass': (76, 127, 153), 'light_blue_concrete': (36, 137, 199), 'cyan_concrete': (21, 119, 136), 'deepslate_bricks': (70, 70, 72), 'polished_deepslate': (72, 72, 74), 'deepslate_tiles': (54, 54, 56), 'light_blue_stained_glass': (102, 153, 216),
               M + 'lab_bench': (210, 214, 216), M + 'medical_crate': (230, 230, 230), M + 'control_panel': (70, 80, 90), M + 'server_rack': (30, 32, 36), M + 'grow_bed': (90, 120, 60), M + 'industrial_pipe': (120, 124, 120)})


class Lab(Wing):
    def __init__(self, name, sx, sy, sz, seed, level):
        Wing.__init__(self, name, sx, sy, sz, seed)
        self.path = 'research/' + name
        self.level, self.pal, self.loot, self.allow = level, PAL[level], CHEST, False

    def skin(self, x, dy, z):
        p = self.pal
        return p['base'] if dy <= 1 else p['stripe'] if dy == 3 else p['wall']

    def tiles(self, x, z):
        return self.pal['floor'][(x + z) % 2]

    def put_item(self, room, name, x, z, f, dy=1):
        if name == 'chest' and not self.allow:
            return
        Campus.put_item(self, room, name, x, z, f, dy)

    def stash(self, room, table):
        return False

    def coffer(self, room, table, count=1):
        self.allow, keep, self.loot = True, self.loot, table
        for _ in range(count):
            self.run(room, ['chest']) or self.run(room, ['chest'], False)
        self.allow, self.loot = False, keep

    def ceiling(self, x0, z0, x1, z1, y):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, y, z, self.pal['ceil'])

    def duct(self, cells, axis):
        for x, z in cells:
            if self.get(x, LH - 2, z) is None:
                self.set(x, LH - 2, z, M + 'industrial_pipe', axis=axis)

    def center(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        return (x0 + x1) // 2, (z0 + z1) // 2

    def tank(self, room, x, z, color):
        if self.get(x, room.y + 1, z) is None and self.fits(room, [(x, z)]):
            self.set(x, room.y + 1, z, 'smooth_stone')
            for dy in (2, 3):
                self.set(x, room.y + dy, z, color)
            self.set(x, room.y + 4, z, M + 'vent_duct')
            self.no_furniture.add((x, z))

    def k_g(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 1, x1):
            if self.fits(room, [(x, z0 + 1)]):
                self.item(room, 'metal_table', x, z0 + 1)
                self.item(room, 'computer_monitor', x, z0 + 1, 'south', dy=2, lit='true' if self.chance(0.4) else 'false')
                if x % 2:
                    self.one(room, 'office_chair', x, z0 + 2, 'north')
        self.run(room, ['weapon_rack', 'weapon_rack'])
        self.run(room, ['locker', 'locker', 'locker']) or self.run(room, ['locker'])
        self.run(room, ['control_panel', 'control_panel'], False)
        self.hang(room, 'security_camera', 2, 4)
        self.litter(room, ['shell_casings', 'scattered_papers', 'blood_pool'], 6)

    def k_b(self, room):
        n, used = 0, []
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 8 and all(abs(x - a) + abs(z - b) >= 2 for a, b in used) and self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.cot('bunk_bed', x + dx, room.y + 1, z + dz, OPP[f])
                self.keep |= {(x, room.y + 1, z), (x + dx, room.y + 1, z + dz)}
                self.no_furniture |= {(x, z), (x + dx, z + dz)}
                used.append((x, z))
                n += 1
        self.some(room, ['locker', 'suitcase', 'duffel_bag', 'trash_bin', 'armchair'], 4)
        cx, cz = self.center(room)
        self.rug(room, [(cx + i, cz + j) for i in (-1, 0, 1) for j in (-1, 0, 1)], 'light_blue_carpet')
        self.litter(room, ['scattered_papers'], 5)

    def k_t(self, room):
        self.run(room, ['sofa', 'sofa', 'sofa'], False) or self.run(room, ['sofa'], False)
        self.run(room, ['fridge', 'kitchen_counter', 'stove']) or self.run(room, ['fridge'])
        self.run(room, ['vending_machine'])
        cx, cz = self.center(room)
        if self.fits(room, [(cx, cz), (cx - 1, cz), (cx + 1, cz)]):
            self.item(room, 'wooden_table', cx, cz)
            self.item(room, 'wooden_chair', cx - 1, cz, 'east')
            self.item(room, 'wooden_chair', cx + 1, cz, 'west')
        self.some(room, ['potted_fern', 'bookcase', 'trash_bin'], 2)
        self.litter(room, ['scattered_papers', 'blood_pool'], 4)

    def k_m(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cz = (z0 + z1) // 2
        for x in range(x0 + 2, x1 - 1):
            if self.fits(room, [(x, cz)]):
                self.item(room, 'wooden_table', x, cz)
                self.top(room, ['scattered_papers', None, 'computer_monitor'], x, cz, 'south')
                self.one(room, 'office_chair', x, cz - 1, 'south', 0.85)
                self.one(room, 'office_chair', x, cz + 1, 'north', 0.85)
        self.hang(room, 'chalkboard')
        self.hang(room, 'notice_board')
        self.some(room, ['potted_dead_bush', 'filing_cabinet', 'trash_bin'], 3)
        self.litter(room, ['scattered_papers'], 7)

    def k_x(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x, z in room.cells:
            self.set(x, room.y, z, 'yellow_concrete' if z % 4 == 0 else 'white_concrete')
        for x in (x0 + 2, x1 - 2):
            for z in range(z0 + 3, z1 - 1, 4):
                if self.fits(room, [(x, z)]):
                    for dy in (1, 2, 3):
                        self.set(x, room.y + dy, z, 'light_gray_stained_glass' if dy < 3 else M + 'vent_duct')
                    self.no_furniture.add((x, z))
        self.run(room, ['locker'] * 4) or self.run(room, ['locker'] * 2)
        self.run(room, ['portable_sink', 'portable_sink'], False)
        self.run(room, ['metal_bench', 'metal_bench'], False)
        self.hang(room, 'sign_decon', 1, 4)
        self.litter(room, ['blood_pool', 'scattered_papers'], 4)

    def k_v(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for z in range(z0 + 2, z1 - 1, 3):
            for x in range(x0 + 1, x1):
                if self.fits(room, [(x, z)]) and not self.chance(0.12):
                    self.tall('server_rack', x, room.y + 1, z, 'south')
                    self.keep |= {(x, room.y + 1, z), (x, room.y + 2, z)}
        self.run(room, ['control_panel', 'control_panel'], False)
        self.some(room, ['filing_cabinet', 'trash_bin'], 1)
        self.litter(room, ['debris', 'scattered_papers'], 4)

    def k_f(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in (x0 + 2, x0 + 5, x1 - 5, x1 - 2):
            self.tank(room, x, z1 - 1, 'light_blue_stained_glass')
        for x in range(x0 + 2, x1 - 1):
            if self.fits(room, [(x, z0 + 4)]):
                self.item(room, 'lab_bench', x, z0 + 4, 'south')
                self.top(room, ['chemical_flasks', 'microscope', None, 'computer_monitor'], x, z0 + 4, 'south')
            if self.fits(room, [(x, z0 + 7)]):
                self.mod('conveyor_belt', x, room.y + 1, z0 + 7, 'east')
                self.no_furniture.add((x, z0 + 7))
        self.some(room, ['medical_crate', 'control_panel', 'fridge'], 3)
        self.litter(room, ['broken_glass', 'scattered_papers'], 6)

    def k_y(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x, z in room.cells:
            if self.chance(0.16):
                self.set(x, room.y, z, 'packed_ice' if self.chance(0.4) else 'light_blue_concrete')
        for x in range(x0 + 2, x1, 3):
            for z in range(z0 + 2, z1 - 1, 2):
                if self.fits(room, [(x, z)]) and not self.chance(0.1):
                    self.tall('fridge', x, room.y + 1, z, 'east') if self.chance(0.15) else self.tank(room, x, z, 'light_blue_stained_glass')
        self.run(room, ['control_panel', 'control_panel'], False)
        self.litter(room, ['broken_glass', 'scattered_papers'], 5)

    def k_G(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 1, x1, 3):
            for z in range(z0 + 2, z1):
                if self.fits(room, [(x, z)]):
                    self.item(room, 'grow_bed', x, z, 'north')
                    if self.get(x, room.y + LH - 2, z) is None and z % 3 == 0:
                        self.mod('ceiling_lamp', x, room.y + LH - 2, z, 'north')
        self.some(room, ['soil_bags', 'watering_cans', 'plant_pots', 'ibc_tank'], 3, False)
        self.grow_in(room, 0.25)

    def k_i(self, room):
        self.beds(room, ['field_bed', 'field_bed_bloody'], 1)
        self.run(room, ['steel_toilet']) or self.run(room, ['steel_toilet'], False)
        self.hang(room, 'blood_splatter') if self.chance(0.5) else None
        self.litter(room, ['blood_pool', 'scattered_papers'], 2)

    def k_o(self, room):
        self.run(room, ['control_panel'] * 4, False) or self.run(room, ['control_panel'] * 2, False)
        n = 0
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 3 and self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.item(room, 'metal_table', x, z)
                self.item(room, 'computer_monitor', x, z, f, dy=2, lit='true' if self.chance(0.3) else 'false')
                self.item(room, 'office_chair', x + dx, z + dz, OPP[f])
                n += 1
        self.some(room, ['filing_cabinet', 'trash_bin'], 2)
        self.litter(room, ['scattered_papers', 'blood_pool'], 5)

    def k_n(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cx = (x0 + x1) // 2
        for x in range(cx - 2, cx + 3):
            for dy in range(1, 5):
                self.set(x, room.y + dy, z1, 'polished_blackstone' if not (abs(x - cx) <= 1 and dy in (1, 2)) else 'iron_bars')
            self.no_furniture.add((x, z1))
        for dy in (5, 6):
            self.set(cx, room.y + dy, z1, M + 'industrial_pipe', axis='y')
        for x in (cx - 4, cx + 4):
            for z in (z0 + 4, z0 + 7):
                self.multi(room, 'body_bag', x, z, 'north')
        self.some(room, ['control_panel', 'oil_drum', 'hazard_barrel', 'waste_drum'], 4, False)
        self.litter(room, ['debris', 'blood_pool'], 6)

    def k_h(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for z in range(z0 + 2, z1 - 1, 3):
            for x in range(x0 + 2, x1 - 1):
                if self.fits(room, [(x, z)]):
                    self.item(room, 'lab_bench', x, z, 'south')
                    self.top(room, ['chemical_flasks', 'chemical_flasks', 'specimen_jars', 'microscope', None], x, z, 'south')
        for x in (x0, x1):
            self.tank(room, x, z1, 'lime_stained_glass')
        self.some(room, ['hazard_barrel', 'filing_cabinet', 'kitchen_sink', 'ibc_tank'], 3)
        self.hang(room, 'biohazard_sign', 1, 3)
        self.litter(room, ['broken_glass', 'scattered_papers'], 6)

    def k_Q(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = self.center(room)
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                d = max(abs(dx), abs(dz))
                if d <= 3 and abs(dx) + abs(dz) <= 5:
                    self.set(cx + dx, room.y, cz + dz, 'yellow_concrete' if d == 3 else 'black_concrete')
                if abs(dx) + abs(dz) <= 3 and d <= 2:
                    self.no_furniture.add((cx + dx, cz + dz))
                    edge = d == 2 or abs(dx) + abs(dz) == 3
                    for dy in range(1, LH - 1):
                        self.set(cx + dx, room.y + dy, cz + dz, 'polished_deepslate' if dy in (1, LH - 2) else 'light_blue_stained_glass' if edge else 'sea_lantern' if not (dx or dz) and dy in (3, 4) else 'cyan_stained_glass')
        for x, z in ((x0 + 2, z0 + 3), (x1 - 2, z0 + 3), (x0 + 2, z1 - 3), (x1 - 2, z1 - 3)):
            for dz in range(-1, 2):
                if self.fits(room, [(x, z + dz)]):
                    self.item(room, 'lab_bench', x, z + dz, 'east')
                    self.top(room, ['chemical_flasks', 'microscope', 'computer_monitor'], x, z + dz, 'east')
        self.run(room, ['control_panel'] * 5, False) or self.run(room, ['control_panel'] * 3, False)
        self.run(room, ['server_rack'] * 3)
        self.run(room, ['medical_crate', 'medical_crate'])
        self.beds(room, ['exam_table', 'field_bed_bloody'], 3, 4)
        for x, z, f in self.ring(room, solid_back=True):
            if self.multi(room, 'corpse_hazmat', x, z, f):
                break
        self.coffer(room, RARE, 2)
        self.litter(room, ['blood_pool', 'scattered_papers', 'broken_glass', 'shell_casings'], 16)

    def k_s(self, room):
        Wing.k_s(self, room)
        ammo = {1: 3, 3: 7}.get(self.level, 0)
        while ammo > 0 and len(room.cells) > 60:
            n = min(3, ammo)
            if not (self.run(room, ['ammo_crate'] * n, False) or self.run(room, ['ammo_crate'], False)):
                break
            ammo -= n

    def outfit(self, loot=()):
        big = max((r for r in self.rooms if r.kind != 'C'), key=lambda r: len(r.cells), default=None)
        for table, n in loot:
            self.coffer(big, table, n)
        for room in list(self.rooms):
            fn = getattr(self, 'k_' + room.kind, None)
            if fn:
                fn(room)
            self.lights(room, step=4)
            if self.level < 3:
                self.grow_in(room, 0.03)


def whole(k):
    return lambda d: d.room(k, 1, 1, 12, 12)


def split(a, b):
    return lambda d: d.room('C', 1, 1, 12, 4).room(a, 1, 6, 6, 12).room(b, 8, 6, 12, 12).put('D', 3, 5).put('D', 10, 5)


def three(k):
    return lambda d: d.room('C', 1, 1, 12, 4).room(k, 1, 6, 3, 12).room(k, 5, 6, 8, 12).room(k, 10, 6, 12, 12).put('D', 2, 5).put('D', 6, 5).put('D', 11, 5)


def side(a, b):
    return lambda d: d.room(a, 1, 1, 8, 12).room(b, 10, 1, 12, 12).put('D', 9, 6)


F, RR = CHEST, RARE
ROOMS = {
    1: [('office', split('P', 'P'), 3, [(F, 1)]), ('office_2', side('P', 'P'), 2, [(F, 1)]), ('security', whole('g'), 2, [(F, 1)]), ('dorm', whole('b'), 2, [(F, 1)]), ('dorm_2', side('b', 'H'), 2, [(F, 1)]), ('cafeteria', whole('K'), 3, [(F, 1)]),
        ('storage', whole('s'), 2, [(F, 2)]), ('decon', whole('x'), 2, []), ('server', whole('v'), 2, []), ('lounge', side('t', 's'), 2, []), ('conference', whole('m'), 2, []), ('clinic', three('E'), 2, [])],
    2: [('lab', side('X', 'P'), 3, [(F, 1)]), ('lab_2', whole('X'), 2, [(F, 1)]), ('serum', whole('f'), 2, [(RR, 1)]), ('ward', whole('W'), 3, []), ('surgery', split('U', 'V'), 2, []), ('cryo', whole('y'), 2, []), ('chemical', whole('h'), 2, [(F, 1)]),
        ('garden', whole('G'), 1, []), ('director', side('P', 'a'), 1, [(RR, 1)]), ('office', split('P', 'P'), 1, [(F, 1)]), ('server', whole('v'), 1, []), ('trial', split('W', 'X'), 2, [(F, 1)])],
    3: [('isolation', three('i'), 4, []), ('isolation_2', split('i', 'i'), 2, []), ('observation', split('o', 'i'), 3, []), ('generator', whole('B'), 2, [(F, 1)]), ('incinerator', whole('n'), 1, []), ('archive', whole('a'), 1, [(RR, 1)]),
        ('storage', whole('s'), 2, [(F, 2)]), ('chemical', whole('h'), 2, [(F, 1)]), ('coldstore', whole('y'), 2, [])],
}


def room(level, name, layout, seed, loot):
    p = Lab('l%d/%s' % (level, name), RL, LH, RL, seed, level)
    d = layout(Draft())
    d.put('O', 6, 0, 7, 0)

    p.raise_up(0, LH - 1, d, p.skin, inner=p.pal['wall'], floor=p.pal['floor'][0], door='birch_door' if level < 3 else 'dark_oak_door', front='birch_door')
    for (x, z), ch in d.cells.items():
        if ch not in '#':
            p.set(x, 0, z, {'P': 'oak_planks', 'b': 'birch_planks', 't': 'birch_planks', 'K': 'birch_planks', 's': 'smooth_stone', 'a': 'smooth_stone', 'B': 'stone', 'G': 'podzol'}.get(ch, p.tiles(x, z)) if level < 3 or ch in 'Pa' else p.tiles(x, z))
    p.ceiling(0, 0, RL - 1, RL - 1, LH - 1)
    if any(r.kind == 'i' for r in p.rooms):
        for x in range(1, 13):
            if d.cells.get((x, 5)) == '#' and d.cells.get((x, 6)) == 'i':
                for y in (1, 2, 3):
                    p.set(x, y, 5, 'glass')
    if name == 'observation':
        for z in (8, 9, 10):
            p.set(7, 2, z, 'glass_pane')
            p.set(7, 3, z, 'glass_pane')
    if level > 1:
        p.duct([(x, 2) for x in range(1, 13)], 'x')
    p.outfit(loot)
    p.webs(0.05)
    p.jig(6, 1, 0, 'north', DOOR, 'minecraft:empty')
    return p


def hall(seed):
    p = Lab('l3/serum_hall', 20, LH, 20, seed, 3)
    d = Draft().room('Q', 1, 1, 18, 18).put('O', 9, 0, 10, 0)
    p.raise_up(0, LH - 1, d, p.skin, inner=p.pal['wall'], floor='polished_deepslate')
    for x in range(1, 19):
        for z in range(1, 19):
            p.set(x, 0, z, p.tiles(x, z))
    p.ceiling(0, 0, 19, 19, LH - 1)
    p.outfit()
    p.webs(0.04)
    p.jig(9, 1, 0, 'north', DOOR, 'minecraft:empty')
    return p


def tube(p, cells, opens, arrows=True):
    sx, _, sz = p.size
    for x in range(sx):
        for z in range(sz):
            p.set(x, 0, z, p.tiles(x, z))
            p.set(x, LH - 1, z, p.pal['ceil'])
            if (x, z) not in cells and (x, z) not in opens:
                for y in range(1, LH - 1):
                    p.set(x, y, z, p.skin(x, y, z))


def passage(level, name, seed, look):
    p = Lab('l%d/%s' % (level, name), RL, LH, WD, seed, level)
    cells = {(x, z) for x in range(RL) for z in range(1, 6)}
    tube(p, cells, set())
    for x in range(RL):
        p.set(x, 0, 3, p.pal['line'])
    for x in (6, 7):
        for z in (0, 6):
            for y in (1, 2, 3):
                p.set(x, y, z, None)
    clear = {(x, 3) for x in range(RL)} | {(x, z) for x in (6, 7, 0, 13) for z in range(1, 6)}
    room_ = p.space('C', 0, cells, clear)
    room_.h = LH - 1
    for x in range(RL):
        for z in (1, 5):
            if x % 5 != 2:
                p.set(x, LH - 2, z, M + 'industrial_pipe', axis='x')
    for x in (2, 7, 11):
        p.mod('flickering_lamp' if p.chance(0.5) else 'ceiling_lamp', x, LH - 2, 3, 'north', **({'lit': 'true'}))
    if look == 'blocked':
        for x, z in ((3, 1), (3, 2), (10, 5), (10, 4)):
            p.mod('concrete_barrier', x, 1, z, 'east')
        p.mod('sandbag', 4, 1, 1, 'east')
        p.mod('shell_casings', 4, 1, 2, 'north')
    elif look == 'medical':
        p.cot('stretcher', 2, 1, 1, 'east')
        p.mod('wheelchair', 10, 1, 5, 'north')
        p.mod('medical_cart', 11, 1, 1, 'south')
    elif look == 'bloody':
        for x in range(1, 13, 2):
            p.mod('blood_pool', x, 1, 2 + x % 3, 'north')
        if level < 3:
            p.mod('corpse_scientist', 10, 1, 4, 'north')
        p.mount('blood_writing_help', 3, 2, 1, 'south')
    else:
        p.mod('trash_bin', 2, 1, 1, 'south')
        p.mod('metal_bench', 10, 1, 5, 'north')
        p.mod('metal_bench', 11, 1, 5, 'north')
    if level == 3:
        p.mount('biohazard_sign', 9, 3, 1, 'south')
    p.litter(room_, ['scattered_papers', 'debris', 'blood_pool', 'broken_glass'], 5)
    p.jig(0, 1, 3, 'west', CORR, pool('l%d/corridors' % level), 5)
    p.jig(13, 1, 3, 'east', CORR, pool('l%d/corridors' % level), 5)
    p.jig(7, 1, 0, 'north', DOOR, pool('l%d/rooms' % level))
    p.jig(6, 1, 6, 'south', DOOR, pool('l%d/rooms' % level))
    return p


def node(level, name, seed, sides):
    p = Lab('l%d/%s' % (level, name), WD, LH, WD, seed, level)
    cells = {(x, z) for x in range(1, 6) for z in range(1, 6)}
    opens = set()
    for s in sides:
        for i in range(1, 6):
            opens.add({'n': (i, 0), 's': (i, 6), 'w': (0, i), 'e': (6, i)}[s])
    tube(p, cells, opens)
    p.space('C', 0, cells | opens, cells).h = LH - 1
    p.set(3, 0, 3, p.pal['line'])
    p.mod('flickering_lamp', 3, LH - 2, 3, 'north', lit='true')
    p.litter(p.rooms[0], ['scattered_papers', 'debris'], 1)
    for s, x, z, f in (('n', 3, 0, 'north'), ('s', 3, 6, 'south'), ('w', 0, 3, 'west'), ('e', 6, 3, 'east')):
        if s in sides:
            p.jig(x, 1, z, f, CORR, pool('l%d/corridors' % level), 5)
    return p


def plug(level, name, width, jx, kind):
    p = Lab('l%d/%s' % (level, name), width, LH, 1, 7, level)
    for x in range(width):
        for y in range(LH):
            p.set(x, y, 0, p.pal['ceil'] if y in (0, LH - 1) else p.skin(x, y, 0))
    p.jig(jx, 1, 0, 'north', kind, 'minecraft:empty')
    p.plugged = True
    return p


def pool(key):
    return 'deadmeridian:research/' + key


OX, OZ, TOP, DECK = 10, 7, 4 * LH, 3 * LH


def building(seed):
    p = Lab('surface', 44, TOP + 16, 36, seed, 1)
    quarters = {1: ('g', 'x', 't'), 2: ('X', 'v', 'E'), 3: ('B', 'a', 's')}
    for level in (3, 2, 1):
        y = (3 - level) * LH
        p.pal = PAL[level]
        d = Draft().room('C', OX + 1, OZ + 8, OX + 21, OZ + 12).room('C', OX + 9, OZ + 1, OX + 13, OZ + 19).room('S', OX + 15, OZ + 1, OX + 21, OZ + 6)
        for x in range(OX + 9, OX + 14):
            for z in (OZ + 7, OZ + 13):
                d.put('C', x, z)
        for z in range(OZ + 8, OZ + 13):
            for x in (OX + 8, OX + 14):
                d.put('C', x, z)
        nw, sw, se = quarters[level]
        d.room(nw, OX + 1, OZ + 1, OX + 7, OZ + 6).room(sw, OX + 1, OZ + 14, OX + 7, OZ + 19).room(se, OX + 15, OZ + 14, OX + 21, OZ + 19)
        d.put('D', OX + 8, OZ + 4).put('D', OX + 8, OZ + 17).put('D', OX + 14, OZ + 17).put('O', OX + 14, OZ + 3, OX + 14, OZ + 4)
        d.put('O', OX, OZ + 8, OX, OZ + 12).put('O', OX + 22, OZ + 8, OX + 22, OZ + 12).put('O', OX + 9, OZ + 20, OX + 13, OZ + 20)
        if level == 3:
            d.put('O', OX + 10, OZ, OX + 11, OZ)
        else:
            d.put('O', OX + 9, OZ, OX + 13, OZ)
        before = len(p.rooms)
        p.raise_up(y, LH - 1, d, p.skin, inner=p.pal['wall'], floor=p.pal['floor'][0], door='birch_door' if level < 3 else 'dark_oak_door', front='birch_door')
        for r in p.rooms[before:]:
            r.h = LH - 1
            r.level = level
            for x, z in r.cells:
                p.set(x, y, z, p.pal['line'] if r.kind == 'C' and (z == OZ + 10 or x == OX + 11) else p.tiles(x, z))
            if r.kind == 'C':
                r.clear |= {(x, z) for x, z in r.cells if z == OZ + 10 or x == OX + 11}
                p.no_furniture |= r.clear
        p.ceiling(OX, OZ, OX + 22, OZ + 20, y + LH - 1)
    for x in range(OX + 14, OX + 23):
        for z in range(OZ, OZ + 8):
            edge = x in (OX + 14, OX + 22) or z in (OZ, OZ + 7)
            for y in range(DECK, TOP):
                p.set(x, y, z, p.skin(x, (y - DECK) % LH, z) if edge else p.tiles(x, z) if y == DECK else None)
    for y in (LH - 1, 2 * LH - 1, 3 * LH - 1, DECK):
        for x in range(OX + 17, OX + 22):
            for z in range(OZ + 2, OZ + 6):
                p.set(x, y, z, None)
    p.pal = PAL[1]
    ext = lambda x, dy, z: 'gray_concrete' if dy == 0 else 'light_blue_concrete' if dy == 4 else 'light_gray_concrete' if (x, z) in {(12, 7), (33, 7), (12, 22), (33, 22)} else 'white_concrete'
    g = Draft().room('G', 13, 8, 17, 13).room('P', 19, 8, 22, 13).room('S', 24, 8, 32, 13).room('L', 13, 15, 26, 21).room('E', 28, 15, 32, 21)
    g.put('D', 15, 14).put('D', 21, 14).put('O', 25, 14, 26, 14).put('D', 27, 18).put('O', 17, 22, 19, 22)
    g.glaze(tall='L')
    names = len(p.rooms)
    p.raise_up(TOP, 5, g, ext, inner='white_concrete', floor='smooth_stone', floors={'L': 'polished_andesite', 'P': 'oak_planks', 'E': 'white_concrete', 'G': 'smooth_stone'}, door='birch_door', front='birch_door', glass='light_blue_stained_glass_pane')
    surf = p.rooms[names:]
    for x, z in g.cells:
        p.set(x, TOP + 5, z, 'light_gray_concrete')
        if any((x + dx, z + dz) not in g.cells for dx, dz in STEP.values()):
            p.set(x, TOP + 6, z, 'white_concrete')
    p.ustair(OX + 15, OZ + 2, [(0, LH), (LH, LH), (2 * LH, LH), (3 * LH, LH)], 2, 7)
    for x in range(OX + 17, OX + 22):
        for z in range(OZ + 2, OZ + 6):
            n = p.get(x, TOP, z)
            if n is not None and not n.endswith('_stairs'):
                p.set(x, TOP, z, None)
    for x, z, side_ in g.piers:
        dx, dz = STEP[side_]
        for y in range(TOP, TOP + 5):
            p.set(x + dx, y, z + dz, 'light_gray_concrete')
        p.mask.add((x + dx, z + dz))
    for r in p.rooms:
        if r in surf:
            {'G': lambda r: (p.study(r), p.run(r, ['locker', 'locker']), p.hang(r, 'security_camera', 1, 3)), 'P': p.k_P, 'L': p.k_L, 'E': p.k_E}.get(r.kind, lambda r: None)(r)
        else:
            p.level, p.pal = r.level, PAL[r.level]
            fn = getattr(p, 'k_' + r.kind, None)
            fn(r) if fn else None
        p.lights(r, step=4)
    p.level, p.pal = 1, PAL[1]
    p.coffer(next(r for r in surf if r.kind == 'G'), CHEST)
    paved = lambda x, z: 15 <= x <= 21 and z >= 22 or 22 <= x <= 41 and 25 <= z <= 32
    for x in range(44):
        for z in range(36):
            if (x, z) not in g.cells:
                v = p.n(x, z, 4, 6)
                if p.get(x, TOP, z) is None:
                    p.set(x, TOP, z, ('gravel' if v > 0.85 else 'gray_concrete') if paved(x, z) else 'gravel' if v > 0.68 else 'packed_mud' if v > 0.42 else 'light_gray_concrete' if v > 0.2 else 'brown_terracotta')
    for x in range(1, 43):
        for z in range(1, 35):
            if x not in (1, 42) and z not in (1, 34) or z == 34 and 15 <= x <= 21:
                continue
            post = (x if z in (1, 34) else z) % 5 == 0
            for y in (1, 2, 3):
                if not (x == 42 and 12 <= z <= 14 and y > 1):
                    p.set(x, TOP + y, z, 'andesite_wall' if post else 'iron_bars')
            if post:
                p.mod('barbed_wire', x, TOP + 4, z, 'north')
    for x in (14, 22):
        for y in range(1, 5):
            p.set(x, TOP + y, 34, 'light_blue_concrete' if y == 4 else 'white_concrete')
    for x in range(15, 22):
        for z in (23, 24):
            p.set(x, TOP + 4, z, 'light_blue_concrete' if z == 24 else 'white_concrete')
    for x in (15, 21):
        for y in (1, 2, 3):
            p.set(x, TOP + y, 24, 'white_concrete')
    for x0, z0 in ((5, 8), (5, 16), (37, 9)):
        for x in range(x0, x0 + 3):
            for z in range(z0, z0 + 3):
                p.set(x, TOP + 1, z, 'gray_concrete')
                p.set(x, TOP + 2, z, M + 'vent_duct' if (x, z) != (x0 + 1, z0 + 1) else M + 'metal_grate')
                p.mask.add((x, z))
    for n, x, z in (('ac_unit', 15, 10), ('ac_unit', 18, 10), ('satellite_dish', 22, 18), ('ac_unit', 30, 18)):
        p.prop(n, x, z, 'south', y=TOP + 6)
    for cx in (28,):
        for dx, dy in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
            p.set(cx + dx, TOP + 6 + dy, 22, 'red_concrete')
    from city_lib import car
    for v, x, z, f in (('ambulance', 25, 27, 'west'), ('suv_black', 36, 28, 'west'), ('sedan_crashed', 17, 28, 'north')):
        if not car(p, v, x, z, f, y=TOP + 1):
            print('arac sigmadi', v)
    for n, x, z, f in (('concrete_barrier', 16, 32, 'south'), ('concrete_barrier', 20, 32, 'south'), ('traffic_cone', 18, 31, 'north'), ('portable_floodlight', 13, 26, 'south'), ('body_bag', 10, 25, 'north'), ('body_bag', 12, 25, 'north'), ('medical_crate', 9, 22, 'north'),
                       ('relief_pallet', 8, 24, 'north'), ('supply_crate_blue', 8, 26, 'north'), ('searchlight', 3, 3, 'south'), ('searchlight', 40, 3, 'south'), ('generator', 37, 15, 'west'), ('oil_drum', 38, 17, 'north'), ('wheelchair', 24, 24, 'south')):
        p.prop(n, x, z, f, y=TOP + 1, **({'lit': 'false'} if n == 'generator' else {'lit': 'true'} if n == 'searchlight' else {}))
    p.mod('camp_tent_blue', 6, TOP + 1, 29, 'south')
    p.mod('camp_tent_olive', 11, TOP + 1, 29, 'south')
    p.mount('sign_field_hospital', 18, TOP + 3, 23, 'south')
    for x in (14, 22):
        p.mount('radiation_sign', x, TOP + 2, 35, 'south')
    p.mount('radiation_sign', 15, TOP + 2, 25, 'south')
    p.mount('radiation_sign', 21, TOP + 2, 25, 'south')
    for x in range(2, 42):
        for z in range(2, 34):
            if p.get(x, TOP + 1, z) is None and (x, z) not in p.mask and p.get(x, TOP, z) in ('packed_mud', 'brown_terracotta') and p.chance(0.1):
                p.set(x, TOP + 1, z, 'dead_bush' if p.get(x, TOP, z) == 'brown_terracotta' else 'moss_carpet')
    p.shatter(0.2)
    p.webs(0.04)
    p.entry = (20, TOP + 1, 29)
    return p


def cut(p):
    p.validate(verbose=False, anchors=[(x, TOP, z) for x in range(44) for z in range(36)])
    p.finish(verbose=False)
    import decor
    import shapes
    live = {k: v for k, v in p.blocks.items() if v[0] != 'air'}
    print('merkez', p.check()['bad'], 'baglanti', len(shapes.audit(live)), 'dekor', collections.Counter((a, b) for _, a, b, _, _ in decor.problems(live)).most_common(4))
    chest = {k: d for k, d in p.nbt.items() if p.get(*k) == 'chest'}
    surf, core = Struct(44, 16, 36), Struct(23, TOP, 21)
    for (x, y, z), b in p.blocks.items():
        if b[0] == 'air':
            continue
        if y >= TOP:
            surf.blocks[(x, y - TOP, z)] = b
        elif OX <= x <= OX + 22 and OZ <= z <= OZ + 20:
            core.blocks[(x - OX, y, z - OZ)] = b
    for (x, y, z), d in chest.items():
        if y >= TOP:
            surf.nbt[(x, y - TOP, z)] = d
        else:
            core.nbt[(x - OX, y, z - OZ)] = d
    for s in (surf, core):
        for x in range(s.size[0]):
            for y in range(s.size[1]):
                for z in range(s.size[2]):
                    if s is surf or y < DECK or 14 < x < 22 and 0 < z < 7:
                        s.blocks.setdefault((x, y, z), ('air', {}))

    def jig(s, x, y, z, orient, name, target, final, joint='rollable', place=0):
        s.blocks[(x, y, z)] = ('jigsaw', {'orientation': orient})
        s.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': name, 'target': name, 'pool': target, 'joint': joint, 'final_state': final, 'selection_priority': 0, 'placement_priority': place}
    jig(surf, OX + 14, 0, OZ, 'down_south', SHAFT, pool('core'), 'minecraft:gray_concrete', 'aligned', 1)
    jig(core, 14, TOP - 1, 0, 'up_south', SHAFT, 'minecraft:empty', 'minecraft:white_concrete', 'aligned')
    for k, b in list(core.blocks.items()):
        if k[1] == TOP - 1 and b[0].endswith('_lamp'):
            core.blocks[k] = ('air', {})
    core.jigs, core.rooms = [], []
    for level in (1, 2, 3):
        y = (3 - level) * LH + 1
        for x, z, f in ((0, 10, 'west'), (22, 10, 'east'), (11, 20, 'south'), (11, 0, 'north')):
            if level == 3 and f == 'north':
                x = 11
                name, target = DOOR, 'l3/core'
            else:
                name, target = CORR, 'l%d/first' % level
            jig(core, x, y, z, f + '_up', name, pool(target), 'minecraft:air')
            core.jigs.append((x, y, z, f, name, pool(target), 0, 0))
    for r in p.rooms:
        if r.y < TOP:
            class V:
                pass
            v = V()
            v.kind, v.y, v.cells = r.kind, r.y, {(x - OX, z - OZ) for x, z in r.cells}
            core.rooms.append(v)
    Struct.save(surf, os.path.join(BUILDINGS_DATA, 'structure/research/surface.nbt'))
    Struct.save(core, os.path.join(BUILDINGS_DATA, 'structure/research/core.nbt'))
    return surf, core


def build_all():
    sdir, pdir = os.path.join(BUILDINGS_DATA, 'structure/research'), os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/research')
    shutil.rmtree(sdir, ignore_errors=True)
    shutil.rmtree(pdir, ignore_errors=True)
    pieces = {}
    big = building(9700)
    surf, core = cut(big)
    pieces['core'] = core
    pools = {'start': (None, [('surface', 1)]), 'core': (None, [('core', 1)]), 'l3/core': ('l3/door_ends', [('l3/serum_hall', 1)])}

    def add(p):
        rep = p.deliver()
        pieces[p.path.split('/', 1)[1]] = p
        return rep
    add(hall(9790))
    for level in (1, 2, 3):
        L = 'l%d/' % level
        rooms = []
        for i, (name, layout, w, loot) in enumerate(ROOMS[level]):
            rep = add(room(level, name, layout, 9800 + level * 100 + i, loot))
            rooms.append((L + name, w))
            if rep['chest'] != sum(n for _, n in loot):
                print('sandik farkli', level, name, rep, loot)
        for i, look in enumerate(('plain', 'blocked', 'medical', 'bloody')):
            add(passage(level, 'corridor_' + look, 9850 + level * 100 + i, look))
        for name, sides in (('corner', 'ne'), ('corner_2', 'nw'), ('junction', 'new'), ('cross', 'nesw')):
            add(node(level, name, 9870 + level, sides))
        add(plug(level, 'corridor_end', WD, 3, CORR))
        add(plug(level, 'door_end', 4, 1, DOOR))
        pools[L + 'rooms'] = (L + 'door_ends', rooms)
        pools[L + 'door_ends'] = (None, [(L + 'door_end', 1)])
        pools[L + 'corridor_ends'] = (None, [(L + 'corridor_end', 1)])
        pools[L + 'first'] = (L + 'corridor_ends', [(L + 'corridor_' + k, w) for k, w in (('plain', 4), ('blocked', 2), ('medical', 2), ('bloody', 2))])
        pools[L + 'corridors'] = (L + 'corridor_ends', [(L + 'corridor_plain', 4), (L + 'corridor_blocked', 2), (L + 'corridor_medical', 2), (L + 'corridor_bloody', 2), (L + 'corner', 1), (L + 'corner_2', 1), (L + 'junction', 2), (L + 'cross', 1), (L + 'corridor_end', WEIGHT)])
    for k, (fb, el) in pools.items():
        f = os.path.join(pdir, k + '.json')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump({'fallback': pool(fb) if fb else 'minecraft:empty', 'elements': [{'weight': w, 'element': {'element_type': 'minecraft:single_pool_element', 'location': pool(e), 'processors': 'deadmeridian:research_barrels', 'projection': 'rigid'}} for e, w in el]}, open(f, 'w'), indent=2)
    return Simulator(pieces, pools, [('core', 1)]), big


WEIGHT = 4


def audit(sim, count=40):
    import player
    out, bad, sig = [], collections.Counter(), set()
    for s in range(count):
        placed, boxes, lost = sim.build(s, depth=8, reach=48)
        blocks, cells = sim.blocks(placed)
        seen, _ = player.explore(blocks, (11, 2 * LH + 1, 10))
        reach = collections.defaultdict(set)
        for x, z, h in seen:
            reach[(x, z)].add(h)
        for name, kind, cs, y in cells:
            if not any(any(y + 1 <= h <= y + 1.5 for h in reach.get(c, ())) for c in cs):
                bad[(name, kind)] += 1
        for l in lost:
            bad[('kapanmadi', l)] += 1
        names = [p[0] for p in placed]
        sig.add(tuple(sorted(placed)))
        rooms = [n for n in names if n.split('/')[-1] in {r[0] for lv in ROOMS for r in ROOMS[lv]}]
        cnt = lambda b: sum(1 for n in names for v in sim.pieces[n].blocks.values() if v[0] == b)
        out.append((len(rooms), cnt('chest'), cnt(M + 'ammo_crate'), max(max(abs(b[0] - 11), abs(b[3] - 11), abs(b[2] - 10), abs(b[5] - 10)) for b in boxes), [sum(n.startswith('l%d/' % k) for n in rooms) for k in (1, 2, 3)]))
    return out, bad, len(sig)


if __name__ == '__main__':
    sim, big = build_all()
    out, bad, uniq = audit(sim)
    n = len(out)
    print('oda', sum(o[0] for o in out) / n, min(o[0] for o in out), max(o[0] for o in out), 'sandik', sum(o[1] for o in out) / n + 1, 'muhimmat', sum(o[2] for o in out) / n, 'erisim', max(o[3] for o in out), 'farkli', uniq, out[:6])
    print('sorun', [b for b in bad.most_common() if b[0][0] != 'kapanmadi'][:12])
    s = Struct(44, 16, 36)
    s.blocks = {(x, y - TOP, z): b for (x, y, z), b in big.blocks.items() if y >= TOP}
    s.render(os.path.join(PREV, 'res_surface.png'), yaw=-30, pitch=34, scale=17, size=(800, 800))
    for seed in (1, 2):
        placed, boxes, _ = sim.build(seed, depth=8, reach=48)
        blocks, _ = sim.blocks(placed)
        x0, z0 = min(k[0] for k in blocks), min(k[2] for k in blocks)
        for lv in (1, 2, 3):
            y = (3 - lv) * LH
            st = Struct(110, 10, 110)
            st.blocks = {(x - x0, yy - y, z - z0): b for (x, yy, z), b in blocks.items() if y <= yy <= y + 3}
            st.render(os.path.join(PREV, 'res_%d_l%d.png' % (seed, lv)), yaw=0, pitch=68, scale=10, size=(800, 800))
