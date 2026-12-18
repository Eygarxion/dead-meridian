import collections
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import quarantine
from arch import Site
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full
from prison2 import Jail
from school2 import Campus, Draft

quarantine.G = 0
M = 'deadmeridian:'
LOOT, ARMS = M + 'chests/military_base', M + 'chests/military_armory'
MEDICAL, RELIEF = M + 'containers/medical_barrel', M + 'containers/relief'
SX, SY, SZ = 64, 24, 60
COLORS.update({M + 'military_truck': (84, 92, 60), M + 'military_jeep': (110, 106, 70), M + 'suv_black': (30, 30, 34), M + 'offroad_tan': (170, 150, 110), M + 'helicopter_wreck': (90, 96, 80), M + 'ammo_crate': (70, 84, 50),
               M + 'weapon_rack': (90, 70, 50), 'green_terracotta': (76, 83, 42), M + 'map_table': (120, 100, 70), M + 'field_kitchen': (150, 152, 150)})


class Base(Jail):
    def __init__(self, name, seed):
        Site.__init__(self, name, SX, SY, SZ, seed)
        self.loot = LOOT
        self.mask, self.outer, self.windows, self.boards, self.chests, self.climb = set(), [], [], [], 0, []

    def stash(self, room, table):
        return Campus.stash(self, room, LOOT if table.endswith('school') else table)

    def fix_doors(self):
        return Campus.fix_doors(self)

    def ops(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        for x in (cx, cx + 1):
            for z in (cz, cz + 1):
                if self.fits(room, [(x, z)]):
                    self.item(room, 'map_table' if x == cx else 'metal_table', x, z, 'north')
        self.run(room, ['control_panel', 'control_panel', 'control_panel'], False)
        self.run(room, ['radio_rack', 'server_rack'])
        n = 0
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 4 and self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.item(room, 'metal_table', x, z)
                self.item(room, 'computer_monitor', x, z, f, dy=2, lit='true' if self.chance(0.2) else 'false')
                self.item(room, 'office_chair', x + dx, z + dz, OPP[f])
                n += 1
        self.hang(room, 'poster_zone_map')
        self.litter(room, ['scattered_papers', 'scattered_papers', 'shell_casings', 'blood_pool'], 7)

    def signals(self, room):
        for names in (['radio_rack'] * 3, ['server_rack'] * 3, ['radio_rack', 'server_rack']):
            self.run(room, names)
        n = 0
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 3 and self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.item(room, 'metal_table', x, z)
                self.item(room, 'radio_station', x, z, f, dy=2)
                self.item(room, 'stool', x + dx, z + dz, OPP[f])
                n += 1
        self.run(room, ['generator'], False)
        self.litter(room, ['scattered_papers', 'debris'], 5)

    def briefing(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.mount('chalkboard', (x0 + x1) // 2, room.y + 2, z0, 'south') or self.hang(room, 'chalkboard')
        for z in range(z0 + 2, z1 + 1, 2):
            for x in range(x0 + 1, x1):
                self.one(room, 'folding_chair', x, z, 'north', 0.75)
        self.hang(room, 'notice_board')
        self.litter(room, ['scattered_papers', 'blood_pool'], 6)

    def meeting(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cz = (z0 + z1) // 2
        for x in range(x0 + 1, x1):
            if self.fits(room, [(x, cz)]):
                self.item(room, 'wooden_table', x, cz)
                self.top(room, ['scattered_papers', None, None], x, cz)
                self.one(room, 'office_chair', x, cz - 1, 'south', 0.8)
                self.one(room, 'office_chair', x, cz + 1, 'north', 0.8)
        self.some(room, ['filing_cabinet', 'potted_dead_bush', 'locker'], 3)
        self.hang(room, 'notice_board')

    def bunks(self, room, limit, pitch=2):
        n, used = 0, []
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < limit and all(abs(x - a) + abs(z - b) >= pitch for a, b in used) and self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.cot('bunk_bed', x + dx, room.y + 1, z + dz, OPP[f])
                self.keep |= {(x, room.y + 1, z), (x + dx, room.y + 1, z + dz)}
                self.no_furniture |= {(x, z), (x + dx, z + dz)}
                used.append((x, z))
                n += 1

    def dorm(self, room):
        self.run(room, ['locker'] * 3)
        self.run(room, ['locker'] * 2)
        self.bunks(room, 10)
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        if self.fits(room, [(cx, cz), (cx - 1, cz), (cx + 1, cz)]):
            self.item(room, 'wooden_table', cx, cz)
            self.item(room, 'stool', cx - 1, cz, 'east')
            self.item(room, 'stool', cx + 1, cz, 'west')
        self.some(room, ['duffel_bag', 'trash_bin', 'lcd_tv'], 2, False)
        self.litter(room, ['scattered_papers', 'shell_casings', 'blood_pool', 'debris'], 9)
        self.stash(room, LOOT)

    def armory(self, room):
        keep, self.loot = self.loot, ARMS
        for _ in range(2):
            self.run(room, ['chest'])
        self.loot = keep
        for names in (['weapon_rack'] * 3, ['weapon_rack'] * 3, ['weapon_rack']):
            self.run(room, names)
        for names in (['ammo_crate'] * 3, ['ammo_crate'] * 3, ['ammo_crate'] * 2):
            self.run(room, names, False)
        self.hang(room, 'security_camera', 1, 3)
        self.litter(room, ['shell_casings', 'shell_casings', 'scattered_papers'], 5)

    def medic_tent(self, room):
        n = 0
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 6 and self.fits(room, [(x, z), (x + dx, z + dz)]) and not any((x + a, z + b) in self.no_furniture - {(x, z)} and (x + a, z + b) in room.cells and self.taken(room, x + a, z + b) for a, b in STEP.values()):
                self.mod(self.R.choice(['field_bed', 'field_bed', 'field_bed_bloody']), x, 1, z, OPP[f])
                self.keep |= {(x, 1, z), (x + dx, 1, z + dz)}
                self.no_furniture |= {(x, z), (x + dx, z + dz)}
                n += 1
        for name in ('iv_stand', 'iv_stand', 'medical_cart', 'medical_crate', 'portable_sink'):
            self.run(room, [name], False)
        x0, z0, x1, z1 = self.bounds(room)
        self.multi(room, 'exam_table', x1 - 2, (z0 + z1) // 2, 'north')
        self.stash(room, MEDICAL)
        self.litter(room, ['blood_pool', 'scattered_papers', 'broken_glass'], 6)

    def mess_tent(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 2, x1 - 2, 4):
            for z in range(z0 + 1, z1, 3):
                cells = [(x, z), (x + 1, z)]
                if self.fits(room, cells + [(x, z + 1), (x + 1, z + 1)]):
                    for c in cells:
                        self.item(room, 'folding_table', *c)
                        self.top(room, ['food_containers', None, None], *c)
                        self.item(room, 'folding_chair', c[0], c[1] + 1, 'north')
        self.run(room, ['field_kitchen', 'field_kitchen'], False) or self.run(room, ['field_kitchen'], False)
        self.run(room, ['water_jugs'], False)
        self.run(room, ['food_containers'], False)
        self.stash(room, RELIEF)
        self.litter(room, ['debris', 'scattered_papers'], 5)

    def sleep_tent(self, room):
        n = 0
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 7 and self.fits(room, [(x, z), (x + dx, z + dz)]) and (x + z) % 2:
                self.cot('military_cot', x + dx, 1, z + dz, OPP[f])
                self.keep |= {(x, 1, z), (x + dx, 1, z + dz)}
                self.no_furniture |= {(x, z), (x + dx, z + dz)}
                n += 1
        self.run(room, ['duffel_bag', 'duffel_bag'], False)
        self.run(room, ['supply_crate_green'], False)
        self.litter(room, ['scattered_papers', 'shell_casings', 'blood_pool'], 5)

    def store_tent(self, room):
        for names in (['supply_crate_green', 'supply_crate_green'], ['ammo_crate', 'ammo_crate', 'ammo_crate'], ['ammo_crate', 'ammo_crate', 'ammo_crate'], ['relief_pallet'], ['jerry_can', 'oil_drum']):
            self.run(room, names, False)
        self.stash(room, LOOT)
        self.stash(room, LOOT)

    def canopy(self, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, 5, z, M + ('corrugated_panel' if (x - x0) % 6 else 'rusted_panel'))
        for x in range(x0, x1 + 1, 6):
            for z in (z0, z1):
                for y in range(1, 5):
                    self.set(x, y, z, M + 'steel_truss')
                self.mask.add((x, z))

    def nest(self, x, z, f):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) == 2 and not (abs(dx) == 2 and abs(dz) == 2):
                    if (dx, dz) == (2 * STEP[f][0], 2 * STEP[f][1]):
                        continue
                    self.prop('sandbag', x + dx, z + dz, 'north')
        self.prop('ammo_crate', x, z, f)


def build(name, seed):
    p = Base(name, seed)
    ext = lambda x, dy, z: 'gray_concrete' if dy == 0 or (x, z) in {(17, 38), (37, 38), (17, 55), (37, 55)} else 'green_terracotta' if dy == 4 else M + p.R.choice(['concrete_panel'] * 6 + ['concrete_panel_stained', 'concrete_panel_cracked'])
    fl = {'C': 'smooth_stone', 'R': 'polished_andesite', 'V': 'polished_andesite', 'Y': 'spruce_planks', 'P': 'spruce_planks', 'T': 'oak_planks', 'L': 'oak_planks', 'N': 'oak_planks', 'S': 'smooth_stone', 'H': 'polished_diorite', 'B': 'spruce_planks'}
    g = Draft().room('C', 26, 39, 28, 54).room('R', 18, 39, 24, 46).room('V', 18, 48, 24, 54).room('Y', 30, 39, 36, 44).room('S', 30, 46, 36, 49).room('N', 30, 51, 36, 54)
    g.put('O', 26, 38, 28, 38).put('D', 25, 43).put('D', 25, 51).put('D', 29, 42).put('D', 29, 53).put('O', 29, 46, 29, 47)
    g.glaze()
    p.raise_up(0, 5, g, ext, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    u = Draft().room('C', 26, 39, 28, 54).room('R', 18, 39, 24, 46).room('P', 18, 48, 24, 54).room('T', 30, 39, 36, 44).room('S', 30, 46, 36, 49).room('L', 30, 51, 36, 54)
    u.put('D', 25, 43).put('D', 25, 51).put('D', 29, 42).put('D', 29, 53).put('O', 29, 46, 29, 49).put('_', 31, 48, 35, 49).put('=', 32, 47, 35, 47)
    u.glaze()
    p.raise_up(5, 5, u, ext, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door', rail='iron_bars')
    p.flight(35, 48, 0, 5, 'west', width=2, tread='stone_brick_stairs', deck='smooth_stone')
    for x, z in u.cells:
        p.set(x, 10, z, 'gray_concrete')
        if any((x + dx, z + dz) not in u.cells for dx, dz in STEP.values()):
            p.set(x, 11, z, 'green_terracotta')
    for x, z, side in g.piers:
        dx, dz = STEP[side]
        for y in range(0, 10):
            p.set(x + dx, y, z + dz, 'gray_concrete')
        p.mask.add((x + dx, z + dz))
    for x in range(24, 31):
        for z in (35, 36, 37):
            p.set(x, 4, z, 'green_terracotta' if z == 35 or x in (24, 30) else 'gray_concrete')
            p.set(x, 0, z, 'smooth_stone')
    for x in (24, 30):
        for y in (1, 2, 3):
            p.set(x, y, 35, 'gray_concrete')
        p.mask.add((x, 35))
    for y in range(11, 21):
        for dx, dz in ((0, 0), (2, 0), (0, 2), (2, 2)):
            if y < 19:
                p.set(20 + dx, y, 50 + dz, M + 'steel_truss')
        if y % 3 == 2 or y == 18:
            for dx in range(3):
                for dz in range(3):
                    p.set(20 + dx, y, 50 + dz, M + 'metal_grate')
        p.set(21, y, 51, M + 'steel_truss')
    p.set(21, 21, 51, 'iron_bars')
    p.set(21, 22, 51, 'iron_bars')
    for x, z in ((20, 41), (34, 41), (34, 52)):
        p.prop('satellite_dish', x, z, 'south', y=11)
    for x, z in ((25, 44), (28, 48)):
        p.prop('ac_unit', x, z, 'south', y=11)
    bunker = lambda x, dy, z: 'stone_bricks' if dy <= 1 else 'gray_concrete'
    a = Draft().room('X', 4, 44, 13, 46).room('W', 4, 48, 13, 53).put('O', 8, 43, 9, 43).put('D', 8, 47)
    p.raise_up(0, 5, a, bunker, inner='gray_concrete', floor='smooth_stone', door='iron_door')
    for x in range(3, 15):
        for z in range(43, 55):
            p.set(x, 5, z, 'gray_concrete')
            if x in (3, 14) or z in (43, 54):
                p.mod('sandbag', x, 6, z, 'north' if z in (43, 54) else 'east')
    for half, dy in (('lower', 1), ('upper', 2)):
        p.set(8, dy, 47, 'iron_door', facing='south', half=half, hinge='right', open='false', powered='false')
        p.keep.add((8, dy, 47))
    p.mod('keycard_reader', 9, 2, 46, 'north', powered='false')
    p.mod('keycard_reader', 9, 2, 48, 'south', powered='false')
    p.keep |= {(9, 2, 46), (9, 2, 48)}
    p.no_furniture |= {(9, 46), (9, 48)}
    q = Draft().room('B', 41, 47, 52, 54).room('H', 54, 47, 59, 50).room('s', 54, 52, 59, 54).put('D', 53, 49).put('D', 53, 53).put('O', 46, 46, 47, 46)
    q.glaze()
    hut = lambda x, dy, z: 'gray_concrete' if dy == 0 else 'spruce_planks' if dy in (2, 3) else 'green_terracotta'
    p.raise_up(0, 5, q, hut, inner='spruce_planks', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    for x, z in q.cells:
        p.set(x, 5, z, 'spruce_planks')
    p.gable([(40, 46, 60, 55, 'x')], 5, 'dark_oak_stairs', 'dark_oak_slab', 'dark_oak_planks', 'green_terracotta')
    k = Draft().room('G', 38, 5, 41, 8).put('D', 37, 6)
    k.glaze()
    p.raise_up(0, 5, k, hut, inner='spruce_planks', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    for x, z in k.cells:
        p.set(x, 5, z, M + 'corrugated_panel')
    t1 = quarantine.tent(p, 45, 14, 15, 9, 'white', 'm', door='west', torn=0.06, floor='smooth_stone')
    t2 = quarantine.tent(p, 45, 25, 15, 9, 'tan', 'e', door='west', torn=0.1, floor='spruce_planks')
    t3 = quarantine.tent(p, 45, 36, 15, 9, 'olive', 'y', door='west', torn=0.16, floor='spruce_planks')
    t4 = quarantine.tent(p, 14, 4, 11, 9, 'olive', 'k', door='east', torn=0.06, floor='spruce_planks')
    for room in (t1, t2, t3, t4):
        p.mask |= room.cells
        xs, zs = [c[0] for c in room.cells], [c[1] for c in room.cells]
        for x in range(min(xs) - 2, max(xs) + 3):
            for z in range(min(zs) - 2, max(zs) + 3):
                if p.get(x, 1, z) is not None:
                    p.mask.add((x, z))
                if p.get(x, 0, z) == 'coarse_dirt':
                    p.set(x, 0, z, 'packed_mud')
    tar = lambda x, z: 17 <= x <= 43 and 14 <= z <= 34 or 28 <= x <= 35 and z <= 14 or 2 <= x <= 17 and 16 <= z <= 31 or 26 <= x <= 28 and 34 <= z <= 37
    for x in range(SX):
        for z in range(SZ):
            if p.get(x, 0, z) is None:
                v, w = p.n(x, z, 4, 5), p.n(x, z, 2, 9)
                p.set(x, 0, z, ('gravel' if v > 0.86 else 'gray_concrete') if tar(x, z) else 'gravel' if v > 0.62 else 'packed_mud' if v > 0.34 else 'tuff' if w > 0.7 else 'brown_terracotta')
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            d = dx * dx + dz * dz
            if 30 <= d <= 42:
                p.set(9 + dx, 0, 23 + dz, 'yellow_concrete')
            elif abs(dx) == 2 and abs(dz) <= 3 or dz == 0 and abs(dx) <= 2:
                p.set(9 + dx, 0, 23 + dz, 'white_concrete')
    for x in range(19, 44, 5):
        for z in range(26, 33):
            p.set(x, 0, z, 'yellow_concrete')
    for z in range(2, 14, 3):
        p.set(31, 0, z, 'white_concrete')
        p.set(32, 0, z, 'white_concrete')
    for x in range(1, SX - 1):
        for z in range(1, SZ - 1):
            if x not in (1, SX - 2) and z not in (1, SZ - 2) or z == 1 and 28 <= x <= 35:
                continue
            i = x if z in (1, SZ - 2) else z
            broken = x == SX - 2 and 8 <= z <= 10 or z == SZ - 2 and 36 <= x <= 38
            for y in (1, 2, 3, 4):
                if broken and y > 1:
                    continue
                p.set(x, y, z, 'gray_concrete' if i % 6 == 0 else M + p.R.choice(['concrete_panel'] * 4 + ['concrete_panel_mossy', 'concrete_panel_stained']) if y <= 2 else 'iron_bars')
            p.mask.add((x, z))
            if not broken:
                p.mod('barbed_wire', x, 5, z, 'north')
    for x, z, f in ((2, 2, 'south'), (57, 2, 'south'), (2, 35, 'east')):
        p.tower(x, z, f, 'green_terracotta', 'gray_concrete', True)
    for pos, (n, pr) in list(p.blocks.items()):
        if n == M + 'corpse_guard':
            p.blocks[pos] = (M + 'corpse_soldier', pr)
    for x in (27, 36):
        for y in range(1, 6):
            p.set(x, y, 1, 'yellow_concrete' if y % 2 else 'black_concrete')
    for x in range(28, 32):
        p.set(x, 3, 2, 'red_concrete' if x % 2 else 'white_concrete')
    for y in (1, 2, 3):
        p.set(27, y, 2, 'gray_concrete')
    p.mount('sign_checkpoint', 25, 3, 0, 'north')
    p.canopy(18, 25, 43, 33)
    p.no_furniture |= set(t1.gates + t2.gates + t3.gates + t4.gates)
    for room in list(p.rooms):
        {'R': p.ops, 'V': p.signals, 'Y': p.briefing, 'T': p.meeting, 'P': p.principal, 'N': p.r_G, 'G': p.r_G, 'L': lambda r: p.bunks(r, 3), 'B': p.dorm, 'H': p.r_H, 's': p.store, 'W': p.armory, 'm': p.medic_tent, 'e': p.mess_tent,
         'y': p.sleep_tent, 'k': p.store_tent, 'C': p.r_C, 'X': lambda r: (p.run(r, ['locker', 'locker']), p.run(r, ['metal_table']), p.hang(r, 'security_camera', 1, 3))}.get(room.kind, lambda r: None)(room)
        if room.kind not in 'meyk':
            p.lights(room, step=4)
    for x0, z in ((50, 18), (52, 29), (50, 40), (19, 8)):
        for y in range(8, 2, -1):
            if p.get(x0, y, z) is None and full(p.get(x0, y + 1, z)):
                p.mod('flickering_lamp', x0, y, z, 'north', lit='true')
                break
    for v, x, z, f in (('military_truck', 21, 26, 'north'), ('military_truck', 26, 26, 'north'), ('military_jeep', 31, 27, 'north'), ('offroad_tan', 36, 27, 'north'), ('military_truck', 37, 15, 'west'), ('suv_black', 20, 17, 'north'),
                       ('military_jeep', 30, 10, 'south'), ('helicopter_wreck', 45, 7, 'west')):
        if not p.park(v, x, z, f):
            print('arac sigmadi', v)
    ch = [(41, 31, 'west')]
    for x, z, f in ch:
        p.chest(x, 1, z, f, LOOT)
    p.nest(38, 11, 'west')
    p.nest(11, 34, 'north')
    for n, x, z, f in (('czech_hedgehog', 29, 4, 'north'), ('czech_hedgehog', 34, 6, 'north'), ('concrete_barrier', 33, 3, 'south'), ('concrete_barrier', 34, 3, 'south'), ('traffic_cone', 31, 13, 'north'), ('sandbag', 36, 3, 'south'),
                       ('oil_drum', 18, 34, 'north'), ('oil_drum', 19, 34, 'north'), ('jerry_can', 20, 34, 'north'), ('ibc_tank', 22, 34, 'north'), ('generator', 40, 35, 'south'), ('portable_floodlight', 17, 15, 'south'), ('portable_floodlight', 43, 23, 'west'),
                       ('portable_floodlight', 16, 32, 'north'), ('loudspeaker_pole', 43, 35, 'west'), ('body_bag', 43, 16, 'north'), ('body_bag', 42, 20, 'north'), ('body_bag', 41, 22, 'north'), ('corpse_soldier', 33, 17, 'north'),
                       ('corpse_soldier', 24, 21, 'north'), ('corpse_bitten', 9, 38, 'north'), ('shell_casings', 31, 5, 'north'), ('shell_casings', 33, 8, 'north'), ('shell_casings', 25, 18, 'north'), ('relief_pallet', 43, 32, 'west'), ('supply_crate_green', 15, 16, 'north'),
                       ('ammo_crate', 16, 17, 'east'), ('duffel_bag', 44, 41, 'north'), ('portable_toilet', 61, 25, 'west'), ('portable_toilet', 61, 27, 'west'), ('trash_bin', 44, 46, 'north'), ('debris', 50, 8, 'north'), ('debris', 44, 10, 'north')):
        p.out(n, x, z, f, ) if n != 'generator' else p.prop(n, x, z, f, lit='false')
    p.mod('camp_tent_olive', 5, 1, 12, 'south')
    for y in range(1, 13):
        p.set(23, y, 36, 'iron_bars')
    p.set(23, 0, 36, 'smooth_stone')
    for dx in (1, 2, 3):
        for y in (10, 11):
            p.set(23 + dx, y, 36, 'green_wool')
    p.collapse(58, 8, 54, 3.5, 4, 3, floor=1)
    p.shatter(0.25)
    p.ivy(0.02, test=lambda x, y, z: y <= 9)
    p.webs(0.04)
    for x in range(1, SX - 1):
        for z in range(1, SZ - 1):
            if p.get(x, 1, z) is None and (x, z) not in p.mask and full(p.get(x, 0, z)):
                g0, r = p.get(x, 0, z), p.R.random()
                if g0 == 'brown_terracotta' and r < 0.22:
                    p.set(x, 1, z, 'dead_bush')
                elif g0 in ('packed_mud', 'tuff') and r < 0.06:
                    p.set(x, 1, z, 'moss_carpet')
    mine = [q_ for q_, d in p.nbt.items() if p.get(*q_) == 'chest' and d['LootTable'] == LOOT]
    p.R.shuffle(mine)
    for q_ in mine[7:]:
        p.set(*q_, None)
        p.nbt.pop(q_)
    p.entry = (32, 1, 12)
    return p


def build_all():
    p = build('military_base', 9400)
    report = p.deliver()
    c = report.pop('count')
    print(p.size, report)
    print({k: c[k] for k in ('ammo_crate', 'weapon_rack', 'keycard_reader', 'emergency_transmitter', 'military_truck', 'military_jeep', 'helicopter_wreck', 'suv_black', 'offroad_tan', 'map_table', 'radio_rack', 'server_rack', 'radio_station', 'bunk_bed', 'military_cot', 'field_bed', 'computer_monitor', 'searchlight', 'locker')},
          [(k, v) for k, v in p.blocks.items() if v[0] == 'iron_door' or v[0] == M + 'keycard_reader'])
    p.render(os.path.join(PREV, 'mil_a.png'), yaw=-30, pitch=36, scale=12, size=(800, 800))
    p.render(os.path.join(PREV, 'mil_b.png'), yaw=150, pitch=36, scale=12, size=(800, 800))
    for lo in (0, 5):
        s = Struct(*p.size)
        s.blocks = {(k[0], k[1] - lo, k[2]): b for k, b in p.blocks.items() if lo <= k[1] <= lo + 3}
        s.render(os.path.join(PREV, 'mil_l%d.png' % (lo // 5)), yaw=0, pitch=68, scale=24, size=(1600, 1500))


if __name__ == '__main__':
    build_all()
