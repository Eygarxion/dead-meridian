import collections
import json
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
from arch import Room, Site
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full
from school2 import Campus, Draft

FH, K = 6, 6
LX, WD, RD = 14, 7, 13
M = 'deadmeridian:'
CORR, DOOR, ROOF = M + 'hospital_corridor', M + 'hospital_door', M + 'hospital_roof'
CHEST, RARE = M + 'chests/hospital', M + 'chests/hospital_rare'
GLASS = 'light_blue_stained_glass_pane'
SETS = [(n, b) for n in (2, 3, 4) for b in (0, 1)]
PLANS = {'bar': 'we', 'tee': 'wen', 'ell': 'en'}
COLORS.update({'light_blue_stained_glass_pane': (130, 180, 210), 'cyan_concrete': (21, 119, 136), 'light_blue_concrete': (36, 137, 199), M + 'exam_table': (120, 170, 180), M + 'patient_monitor': (60, 70, 80),
               M + 'medical_cart': (200, 60, 60), M + 'medical_crate': (230, 230, 230), M + 'iv_stand': (200, 200, 210), M + 'filing_cabinet': (110, 116, 120), M + 'ambulance': (236, 236, 230), M + 'helicopter_wreck': (90, 96, 80),
               'red_concrete': (142, 33, 33), 'cyan_terracotta': (86, 91, 91), M + 'wheelchair': (40, 60, 90), M + 'body_bag': (26, 26, 28), M + 'stretcher': (210, 140, 60)})


def sid(n, b):
    return '%d%s' % (n, 'b' if b else '')


def inner(x, dy, z):
    return 'light_gray_concrete' if dy in (1, 2) else 'cyan_concrete' if dy == 3 else 'white_concrete'


class Wing(Campus):
    def __init__(self, name, sx, sy, sz, seed):
        Site.__init__(self, 'hospital/' + name, sx, sy, sz, seed)
        self.loot = CHEST
        self.mask, self.outer, self.windows, self.boards, self.chests, self.climb = set(), [], [], [], 0, []
        self.jigs, self.void = [], lambda x, y, z: False

    def jig(self, x, y, z, front, name, pool, select=0, place=0):
        self.jigs.append((x, y, z, front, name, pool, select, place))

    def space(self, kind, y, cells, clear):
        r = Room(kind, y, FH, set(cells))
        r.clear, r.doors = set(clear), 1
        self.no_furniture |= r.clear
        self.rooms.append(r)
        return r

    def solid(self, x0, z0, x1, z1, y0, y1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(y0, y1 + 1):
                    self.set(x, y, z, 'stone' if y < y1 else 'smooth_stone')

    def deliver(self):
        sx, sy, sz = self.size
        self.validate(verbose=False)
        self.finish(verbose=False)
        count = collections.Counter(n for n, _ in self.blocks.values())
        report = {'chest': count['chest'], 'kasa': sum(count[M + k] for k in ('medical_cart', 'medical_crate', 'locker', 'filing_cabinet', 'wardrobe', 'fridge', 'suitcase')) , 'deger': sum(count[k] for k in ('iron_block', 'bookshelf', 'cauldron', 'anvil'))}
        self.nbt = {k: v for k, v in self.nbt.items() if self.get(*k) == 'chest'}
        for x in range(sx):
            for y in range(sy):
                for z in range(sz):
                    if self.get(x, y, z) is None and not self.void(x, y, z):
                        self.set(x, y, z, 'air')
                    elif self.get(x, y, z) == 'air' and self.void(x, y, z):
                        self.set(x, y, z, None)
        for x, y, z, front, name, pool, select, place in self.jigs:
            final = 'minecraft:stone' if pool.endswith('foundation') or self.path.endswith('foundation') else 'minecraft:air'
            self.set(x, y, z, 'jigsaw', orientation=front + '_up')
            self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': name, 'target': name, 'pool': pool, 'joint': 'rollable', 'final_state': final, 'selection_priority': select, 'placement_priority': place}
        self.blocks = {k: v for k, v in self.blocks.items() if 0 <= k[0] < sx and 0 <= k[1] < sy and 0 <= k[2] < sz}
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report

    def floor(self, x0, z0, x1, z1, y, line=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, y, z, 'cyan_concrete' if line and line(x, z) else 'white_concrete' if (x + z) % 2 else 'light_gray_concrete')

    def hall_mess(self, room, count=5):
        pool = ['stretcher', 'wheelchair', 'medical_cart', 'trash_bin', 'bench', 'plant']
        for name in self.R.sample(pool, 3):
            if name == 'bench':
                self.run(room, ['metal_bench', 'metal_bench'], False)
            elif name == 'plant':
                self.run(room, ['potted_dead_bush'], False)
            elif name == 'stretcher':
                for cells, f, d in self.lines(room, 2, False):
                    if self.fits(room, cells):
                        self.cot('stretcher', cells[0][0], room.y + 1, cells[0][1], d)
                        self.keep |= {(x, room.y + 1, z) for x, z in cells}
                        break
            else:
                self.run(room, [name], False)
        self.litter(room, ['scattered_papers', 'scattered_papers', 'blood_pool', 'debris', 'dead_leaves', 'broken_glass'], count)

    def beds(self, room, kinds, limit, gap=3):
        used, n = [], 0
        spots = self.ring(room)
        self.R.shuffle(spots)
        spots.sort(key=lambda s: s[2] in ('north', 'south'))
        for x, z, f in spots:
            dx, dz = STEP[f]
            cells = [(x, z), (x + dx, z + dz)]
            if n >= limit or any(abs(x - a) + abs(z - b) < gap for a, b in used) or not self.fits(room, cells):
                continue
            self.mod(self.R.choice(kinds), x, room.y + 1, z, OPP[f])
            self.keep |= {(c[0], room.y + 1, c[1]) for c in cells}
            self.no_furniture |= set(cells)
            used.append((x, z))
            n += 1
            for sx, sz in ((dz, dx), (-dz, -dx)):
                side = (x + sx, z + sz)
                if side in room.cells and self.fits(room, [side]):
                    if self.chance(0.4):
                        self.multi(room, 'patient_monitor', side[0], side[1], f)
                    else:
                        self.one(room, self.R.choice(['iv_stand', 'iv_stand', 'filing_cabinet']), side[0], side[1], f)
                    break
        return n

    def grow_in(self, room, rate):
        for x, z in sorted(room.cells):
            edge = any((x + dx, z + dz) not in room.cells for dx, dz in STEP.values())
            if self.get(x, room.y + 1, z) is None and full(self.get(x, room.y, z)) and (x, z) not in room.clear and self.chance(rate * (2 if edge else 0.6)):
                self.set(x, room.y + 1, z, 'moss_carpet')

    def swab(self, room, rate=0.6, table=CHEST):
        if self.chance(rate):
            self.stash(room, table)

    def k_W(self, room):
        self.beds(room, ['field_bed', 'field_bed', 'field_bed_bloody'], 8 if len(room.cells) > 60 else 2 if len(room.cells) > 24 else 1)
        x0, z0, x1, z1 = self.bounds(room)
        if len(room.cells) > 60:
            for x in (4, 9):
                for z in (z0 + 4, z0 + 7):
                    self.multi(room, self.R.choice(['privacy_screen', 'privacy_screen_stained']), x, z, 'south')
        self.some(room, ['medical_cart', 'wardrobe', 'trash_bin'], 2 if len(room.cells) > 60 else 1)
        self.swab(room, 0.5 if len(room.cells) > 60 else 0.15)

    def k_I(self, room):
        self.beds(room, ['field_bed', 'field_bed_bloody'], 4, 4)
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        if self.fits(room, [(cx, cz), (cx + 1, cz), (cx, cz + 1)]):
            for c in ((cx, cz), (cx + 1, cz)):
                self.item(room, 'metal_table', *c)
            self.top(room, ['computer_monitor'], cx, cz, 'south')
            self.item(room, 'office_chair', cx, cz + 1, 'north')
        self.some(room, ['medical_cart', 'medical_crate'], 2)
        self.swab(room, 0.6)

    def k_U(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        self.multi(room, 'exam_table', cx, cz, 'north')
        for dx, f in ((-1, 'east'), (1, 'west')):
            self.one(room, 'medical_cart' if dx < 0 else 'iv_stand', cx + dx, cz, f)
        self.multi(room, 'patient_monitor', cx + 1, cz + 1, 'west')
        for dx in (-1, 0, 1):
            for dz in (0, 1):
                if (cx + dx, cz + dz) in room.cells:
                    self.mod('ceiling_lamp' if not dx else 'flickering_lamp', cx + dx, room.y + room.h - 1, cz + dz, 'north', **({'lit': 'true'} if dx else {}))
        self.run(room, ['kitchen_sink', 'kitchen_sink'], False)
        self.some(room, ['medical_crate', 'trash_bin', 'stool'], 2)
        self.litter(room, ['blood_pool', 'blood_pool', 'broken_glass'], 4)
        self.swab(room, 0.6)

    def k_X(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 2, x1, 3):
            for z in range(z0 + 2, z1 - 1):
                if self.fits(room, [(x, z)]):
                    self.item(room, 'lab_bench', x, z, 'east')
                    self.top(room, ['microscope', 'chemical_flasks', 'specimen_jars', 'computer_monitor', 'scattered_papers', None], x, z, 'east')
                    self.one(room, 'stool', x + 1, z, 'west', 0.3)
        self.some(room, ['filing_cabinet', 'kitchen_sink', 'fridge'], 3)
        self.litter(room, ['broken_glass', 'scattered_papers'], 5)
        self.swab(room, 0.8)

    def k_Y(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cx, z = (x0 + x1) // 2, z1 - 1
        ring = [(cx + dx, room.y + 1 + dy, zz) for dx in (-1, 0, 1) for dy in (0, 1, 2) for zz in (z, z1) if dx or dy == 2]
        if self.fits(room, [(cx + dx, zz) for dx in (-1, 0, 1) for zz in (z, z1)]):
            for c in ring:
                self.set(*c, 'white_concrete' if c[1] < room.y + 3 else 'light_gray_concrete')
                self.keep.add(c)
            for zz in (z, z1):
                self.no_furniture |= {(cx + dx, zz) for dx in (-1, 0, 1)}
            self.mod('exam_table', cx, room.y + 1, z - 1, 'north')
        self.some(room, ['medical_cart', 'trash_bin'], 2)
        self.hang(room, 'radiation_sign')
        self.litter(room, ['scattered_papers', 'debris'], 4)

    def k_V(self, room):
        self.run(room, ['control_panel', 'control_panel'], False) or self.run(room, ['control_panel'], False)
        self.run(room, ['filing_cabinet'])
        self.run(room, ['medical_cart'], False)
        self.swab(room, 0.5)

    def k_P(self, room):
        self.study(room)
        self.some(room, ['filing_cabinet', 'potted_dead_bush', 'trash_bin'], 2)
        self.litter(room, ['scattered_papers'], 4)

    def k_T(self, room):
        self.staff(room)
        self.run(room, ['locker', 'locker'])

    def k_F(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 2, x1, 3):
            for z in range(z0 + 2, z1):
                if self.fits(room, [(x, z)]) and not self.chance(0.1):
                    self.tall('store_shelf', x, room.y + 1, z, 'east')
                    self.keep |= {(x, room.y + 1, z), (x, room.y + 2, z)}
        self.some(room, ['medical_crate', 'medical_crate', 'fridge'], 3)
        self.stash(room, CHEST)
        self.stash(room, CHEST)

    def k_E(self, room):
        self.beds(room, ['exam_table'], 1)
        self.run(room, ['kitchen_sink'], False)
        self.study(room) if len(room.cells) > 20 else self.run(room, ['stool'], False)
        self.run(room, ['medical_cart'], False)
        self.swab(room, 0.1)

    def k_Z(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in (x0, x1):
            f = 'west' if x == x0 else 'east'
            d = 1 if x == x0 else -1
            for z in range(z0 + 2, z1, 3):
                if self.fits(room, [(x, z), (x + d, z)]):
                    self.cot('stretcher', x + d, room.y + 1, z, f)
                    self.keep |= {(x, room.y + 1, z), (x + d, room.y + 1, z)}
                    self.no_furniture |= {(x, z), (x + d, z)}
                    for c in (x, x + d):
                        self.multi(room, self.R.choice(['privacy_screen', 'privacy_screen_stained']), c, z + 1, 'south')
        cx = (x0 + x1) // 2
        for x in range(cx - 1, cx + 2):
            if self.fits(room, [(x, z1 - 3)]):
                self.item(room, 'folding_table', x, z1 - 3)
                self.top(room, ['scattered_papers', 'chemical_flasks', None], x, z1 - 3)
        self.multi(room, 'body_bag', cx, z1 - 1, 'north')
        self.some(room, ['medical_crate', 'medical_cart'], 2)
        self.litter(room, ['blood_pool', 'blood_pool', 'scattered_papers', 'shell_casings'], 9)
        self.swab(room, 0.7)

    def k_L(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for z in range(z0 + 2, z1, 3):
            for x in range(x0 + 2, x1 - 2, 5):
                cells = [(x + i, z) for i in range(3)]
                if self.fits(room, cells):
                    for c in cells:
                        self.item(room, 'metal_bench', c[0], c[1], 'south')
        self.run(room, ['vending_machine'])
        self.some(room, ['potted_dead_bush', 'trash_bin', 'wheelchair', 'potted_fern'], 3, False)
        self.hang(room, 'notice_board')
        self.litter(room, ['scattered_papers', 'dead_leaves', 'blood_pool'], 8)

    def k_K(self, room):
        self.canteen_plain(room)

    def canteen_plain(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.run(room, ['fridge', 'kitchen_counter', 'stove', 'kitchen_sink']) or self.run(room, ['fridge', 'stove'])
        for z in range(z0 + 2, z1, 3):
            for x in range(x0 + 2, x1 - 1, 4):
                if self.fits(room, [(x, z), (x - 1, z), (x + 1, z)]):
                    self.item(room, 'wooden_table', x, z)
                    self.top(room, ['food_containers', None, None], x, z)
                    self.item(room, 'wooden_chair', x - 1, z, 'east')
                    self.item(room, 'wooden_chair', x + 1, z, 'west')
        self.run(room, ['vending_machine', 'vending_machine'])
        self.some(room, ['trash_bin', 'potted_dead_bush'], 2, False)
        self.litter(room, ['debris', 'scattered_papers'], 5)

    def k_Q(self, room):
        self.k_W(room)
        self.some(room, ['toy_box', 'plush_bear', 'plush_rabbit', 'bookcase'], 3, False)
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        self.rug(room, [(cx + i, cz + j) for i in range(-2, 3) for j in (-1, 0, 1)], self.R.choice(['lime_carpet', 'light_blue_carpet', 'orange_carpet']))

    def k_s(self, room):
        for names in (['store_shelf'] * 3, ['store_shelf'] * 3, ['locker', 'locker'], ['medical_crate', 'medical_crate']):
            self.run(room, names)
        x0, z0, x1, z1 = self.bounds(room)
        if len(room.cells) > 60:
            for x in range(x0 + 3, x1 - 1, 3):
                for z in range(z0 + 3, z1 - 1):
                    if self.fits(room, [(x, z)]) and self.chance(0.85):
                        self.tall('store_shelf', x, room.y + 1, z, 'east')
                        self.keep |= {(x, room.y + 1, z), (x, room.y + 2, z)}
        self.some(room, ['water_jugs', 'trash_bin', 'wheelchair'], 2)
        self.swab(room, 0.8)

    def k_H(self, room):
        for _ in range(3):
            self.run(room, ['toilet'])
        self.run(room, ['kitchen_sink', 'kitchen_sink']) or self.run(room, ['kitchen_sink'])
        self.litter(room, ['blood_pool', 'debris'], 2)

    def k_G(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0, x1 + 1):
            if all((x, z) in room.cells and (x, z) not in room.clear for z in (z1,)) and self.fits(room, [(x, z1)]):
                for dy in (1, 2, 3):
                    self.set(x, room.y + dy, z1, 'polished_andesite')
                    if self.get(x, room.y + dy, z1 - 1) is None and dy < 3:
                        self.set(x, room.y + dy, z1 - 1, 'iron_trapdoor', facing='north', half='bottom', open='true', powered='false', waterlogged='false')
                self.no_furniture |= {(x, z1), (x, z1 - 1)}
        for x in range(x0 + 2, x1 - 1, 4):
            z = (z0 + z1) // 2
            if self.multi(room, 'exam_table', x, z, 'north') and self.chance(0.6):
                self.multi(room, 'body_bag', x + 2, z + 1, 'north')
        self.some(room, ['medical_cart', 'filing_cabinet', 'kitchen_sink'], 3)
        self.litter(room, ['blood_pool', 'scattered_papers'], 6)
        self.swab(room, 0.7)

    def k_B(self, room):
        for _ in range(3):
            self.run(room, ['generator'], False)
        x0, z0, x1, z1 = self.bounds(room)
        for x in (x0 + 4, x0 + 7):
            for z in (z0 + 4, z0 + 5):
                if self.fits(room, [(x, z)]):
                    for dy in (1, 2, 3):
                        self.set(x, room.y + dy, z, 'deadmeridian:rusted_panel' if dy < 3 else 'deadmeridian:vent_duct')
                    self.no_furniture.add((x, z))
        self.some(room, ['control_panel', 'oil_drum', 'locker', 'jerry_can'], 4, False)
        self.litter(room, ['debris', 'broken_glass'], 5)
        self.swab(room, 0.4)

    def k_a(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 2, x1, 2):
            for z in range(z0 + 3, z1 - 1):
                if self.fits(room, [(x, z)]) and not self.chance(0.12):
                    for dy in (1, 2, 3):
                        self.set(x, room.y + dy, z, 'chiseled_bookshelf', facing='east', **{'slot_%d_occupied' % i: 'true' if self.chance(0.4) else 'false' for i in range(6)})
                    self.no_furniture.add((x, z))
        self.run(room, ['filing_cabinet'] * 3)
        self.study(room)
        self.litter(room, ['scattered_papers'], 10)

    def k_J(self, room):
        y = room.y
        x0, z0, x1, z1 = self.bounds(room)
        z = z0 + 3
        for x in range(x0, x1 + 1):
            self.no_furniture.add((x, z))
            if x in (6, 7):
                self.set(x, y + 3, z, 'yellow_concrete')
                continue
            for dy in (1, 2):
                self.set(x, y + dy, z, 'iron_bars')
            self.set(x, y + 3, z, 'yellow_concrete' if x % 2 else 'black_concrete')
        for x in (x0 + 1, x1 - 1):
            for zz, b in ((z + 2, 'glass'), (z + 3, 'lime_stained_glass'), (z + 4, 'glass')):
                for dy in (1, 2, 3):
                    self.set(x, y + dy, zz, b)
                self.no_furniture.add((x, zz))
        self.loot = RARE
        for x, f in ((4, 'north'), (6, 'north'), (9, 'north')):
            self.chest(x, y + 1, z1, f, RARE)
        self.chest(x0, y + 1, z1, 'north', CHEST)
        self.loot = CHEST
        self.multi(room, 'exam_table', 6, z + 2, 'north')
        self.multi(room, 'corpse_hazmat', x1, z1 - 1, 'west')
        self.one(room, 'waste_drum', x0, z0)
        self.hang(room, 'biohazard_sign', 2)
        self.litter(room, ['blood_pool', 'scattered_papers', 'broken_glass'], 8)

    def k_C(self, room):
        self.hall_mess(room, 4)

    def outfit(self, wild=0.0):
        for room in list(self.rooms):
            fn = getattr(self, 'k_' + room.kind, None)
            if fn:
                fn(room)
            self.lights(room, step=4)
            if wild:
                self.grow_in(room, wild)


def facade(x, dy, z):
    if z != 11:
        return 'light_gray_concrete' if dy == 0 or x in (0, 13) and (z in (0, 4, 8) or dy == 5) else 'white_concrete'
    return 'light_gray_concrete' if dy in (0, 5) else 'white_concrete'


LAYOUTS = {
    'ward': lambda d: d.room('W', 1, 1, 12, 10),
    'ward_pair': lambda d: d.room('C', 1, 1, 12, 3).room('W', 1, 5, 6, 10).room('W', 8, 5, 12, 10).put('D', 3, 4).put('D', 10, 4),
    'private': lambda d: d.room('C', 1, 1, 12, 3).room('W', 1, 5, 3, 10).room('W', 5, 5, 8, 10).room('W', 10, 5, 12, 10).put('D', 2, 4).put('D', 6, 4).put('D', 11, 4),
    'icu': lambda d: d.room('C', 1, 1, 12, 2).room('I', 1, 4, 12, 10).put('O', 6, 3, 7, 3),
    'surgery': lambda d: d.room('C', 1, 1, 12, 3).room('U', 1, 5, 8, 10).room('V', 10, 5, 12, 10).put('O', 4, 4, 5, 4).put('D', 11, 4),
    'surgery_twin': lambda d: d.room('C', 1, 1, 12, 3).room('U', 1, 5, 6, 10).room('U', 8, 5, 12, 10).put('D', 3, 4).put('D', 10, 4),
    'lab': lambda d: d.room('X', 1, 1, 8, 10).room('P', 10, 1, 12, 10).put('D', 9, 5),
    'radiology': lambda d: d.room('C', 1, 1, 12, 3).room('V', 1, 5, 3, 10).room('Y', 5, 5, 12, 10).put('D', 2, 4).put('D', 8, 4),
    'offices': lambda d: d.room('C', 1, 1, 12, 3).room('P', 1, 5, 6, 10).room('P', 8, 5, 12, 10).put('D', 3, 4).put('D', 10, 4),
    'staff': lambda d: d.room('T', 1, 1, 8, 10).room('H', 10, 1, 12, 4).room('s', 10, 6, 12, 10).put('D', 9, 3).put('D', 9, 8),
    'pediatrics': lambda d: d.room('Q', 1, 1, 12, 10),
    'pharmacy': lambda d: d.room('C', 1, 1, 12, 3).room('F', 1, 5, 12, 10).put('O', 10, 4, 11, 4),
    'dayroom': lambda d: d.room('K', 1, 1, 12, 10),
    'exam': lambda d: d.room('C', 1, 1, 12, 3).room('E', 1, 5, 3, 10).room('E', 5, 5, 8, 10).room('E', 10, 5, 12, 10).put('D', 2, 4).put('D', 6, 4).put('D', 11, 4),
    'triage': lambda d: d.room('Z', 1, 1, 12, 10),
    'waiting': lambda d: d.room('L', 1, 1, 12, 10),
    'storage': lambda d: d.room('s', 1, 1, 12, 10),
    'quarantine': lambda d: d.room('J', 1, 1, 12, 10),
    'morgue': lambda d: d.room('G', 1, 1, 12, 10),
    'boiler': lambda d: d.room('B', 1, 1, 12, 10),
    'archive': lambda d: d.room('a', 1, 1, 12, 10),
}
ROOMS = [('ward', 'ward', 0), ('ward_2', 'ward', 1), ('ward_ruin', 'ward', 2), ('ward_pair', 'ward_pair', 0), ('private', 'private', 0), ('icu', 'icu', 0), ('surgery', 'surgery', 0), ('surgery_twin', 'surgery_twin', 0),
         ('lab', 'lab', 0), ('radiology', 'radiology', 0), ('offices', 'offices', 0), ('offices_ruin', 'offices', 2), ('staff', 'staff', 0), ('pediatrics', 'pediatrics', 1), ('pharmacy', 'pharmacy', 0), ('dayroom', 'dayroom', 0),
         ('exam', 'exam', 0), ('triage', 'triage', 0), ('waiting', 'waiting', 1), ('storage', 'storage', 0), ('quarantine', 'quarantine', 0), ('b_morgue', 'morgue', 0), ('b_boiler', 'boiler', 0), ('b_archive', 'archive', 0),
         ('b_storage', 'storage', 0), ('ward_pair_2', 'ward_pair', 1), ('private_2', 'private', 1), ('offices_2', 'offices', 1), ('surgery_2', 'surgery', 1), ('staff_2', 'staff', 0), ('exam_2', 'exam', 1), ('lab_2', 'lab', 1), ('triage_2', 'triage', 0),
         ('pharmacy_2', 'pharmacy', 1), ('b_morgue_2', 'morgue', 1), ('b_archive_2', 'archive', 1)]
POOLS = {'ground': [('triage', 2), ('triage_2', 2), ('exam', 2), ('exam_2', 2), ('pharmacy', 2), ('pharmacy_2', 1), ('dayroom', 3), ('radiology', 4), ('offices', 2), ('offices_2', 2), ('waiting', 3), ('storage', 2), ('lab', 2), ('lab_2', 1), ('offices_ruin', 2), ('ward', 2),
                    ('staff', 2), ('quarantine', 1)],
         'upper': [('ward', 3), ('ward_2', 3), ('ward_ruin', 3), ('ward_pair', 2), ('ward_pair_2', 2), ('private', 2), ('private_2', 2), ('icu', 3), ('surgery', 2), ('surgery_2', 2), ('surgery_twin', 2), ('lab', 1), ('lab_2', 1), ('offices', 1), ('offices_2', 1),
                   ('staff', 2), ('staff_2', 2), ('pediatrics', 3), ('dayroom', 1), ('exam_2', 1), ('storage', 1), ('pharmacy', 1)],
         'basement': [('b_morgue', 2), ('b_morgue_2', 2), ('b_boiler', 3), ('b_archive', 2), ('b_archive_2', 1), ('b_storage', 3)]}


def room(name, layout, mood, seed):
    under = name.startswith('b_')
    p = Wing(name, LX, FH, RD, seed)
    d = LAYOUTS[layout](Draft())
    d.put('O', 6, 0, 7, 0)
    if not under:
        d.glaze(lambda x, z: z != 11)
    theme = {'W': 'white_concrete', 'K': 'birch_planks', 'T': 'birch_planks', 'P': 'oak_planks', 'L': 'polished_andesite', 'H': 'polished_diorite', 'U': 'white_concrete', 'G': 'polished_andesite', 'B': 'stone',
             's': 'smooth_stone', 'a': 'smooth_stone', 'J': 'gray_concrete', 'Y': 'light_gray_concrete', 'Q': 'birch_planks', 'F': 'white_concrete'}
    ext = (lambda x, dy, z: 'gray_concrete') if under else facade
    p.raise_up(0, FH, d, ext, inner='white_concrete', floor='light_gray_concrete', floors=theme, glass=GLASS, front='birch_door', door='birch_door')
    if layout == 'icu':
        for x in range(1, 13):
            if x not in (6, 7):
                for y in (2, 3):
                    p.set(x, y, 3, 'glass_pane')
    if layout == 'radiology':
        for z in (6, 7, 8):
            p.set(4, 2, z, 'glass_pane')
    if layout == 'pharmacy':
        for x in range(3, 9):
            for y in (2, 3):
                p.set(x, y, 4, None)
            p.set(x, 1, 4, 'smooth_quartz')
        p.mount('sign_pharmacy', 5, 4, 3, 'north')
    for x in range(1, 13):
        for z in range(1, 11):
            p.set(x, 5, z, 'white_concrete')
    for r in p.rooms:
        r.h = 5
        for x, z in r.cells:
            if r.kind not in theme or theme[r.kind] in ('white_concrete', 'light_gray_concrete'):
                p.set(x, 0, z, 'white_concrete' if (x + z) % 2 else 'light_gray_concrete')
    if not under:
        for x in (0, 4, 9, 13):
            for y in range(FH):
                p.set(x, y, 12, 'light_gray_concrete')
        for x in range(LX):
            if x not in (0, 4, 9, 13):
                p.slab(x, 4, 12, 'smooth_stone_slab', 'top')
                p.slab(x, 0, 12, 'smooth_stone_slab', 'top')
    else:
        p.void = lambda x, y, z: z == 12
    p.outfit({0: 0.02, 1: 0.07, 2: 0.2}[mood])
    if mood == 2:
        p.collapse(9, 3, 10.5, 2.6, 2.4, 1.8, floor=0)
    p.shatter(0.3 if mood else 0.18)
    p.webs(0.05)
    p.jig(6, 1, 0, 'north', DOOR, 'minecraft:empty')
    return p


def foundation():
    p = Wing('foundation', LX, K, RD, 1)
    p.solid(0, 0, LX - 1, 12, 0, K - 1)
    p.jig(6, 1, 0, 'north', DOOR, 'minecraft:empty')
    return p


def roof():
    out = []
    for k in (0, 1):
        p = Wing('roof_%d' % k, LX, 4, RD, 40 + k)
        for x in range(LX):
            for z in range(12):
                p.set(x, 0, z, 'light_gray_concrete')
            p.set(x, 1, 11, 'white_concrete')
            p.slab(x, 2, 11, 'smooth_stone_slab')
            p.slab(x, 0, 12, 'smooth_stone_slab', 'top')
        for z in range(1, 11):
            for x in (0, 13):
                p.slab(x, 1, z, 'smooth_stone_slab')
        if k == 0:
            for x, z in ((4, 5), (8, 5)):
                p.mod('ac_unit', x, 1, z, 'south')
        else:
            p.mod('satellite_dish', 4, 1, 6, 'south')
            for x in range(8, 11):
                for z in range(4, 7):
                    p.set(x, 1, z, M + 'vent_duct')
        for x in range(2, 12):
            for z in range(1, 10):
                if p.get(x, 1, z) is None and p.chance(0.08):
                    p.set(x, 1, z, 'moss_carpet')
        p.jig(6, 1, 0, 'north', ROOF, 'minecraft:empty')
        out.append(p)
    return out


def blank():
    p = Wing('blank', LX, FH, 1, 3)
    for x in range(LX):
        for y in range(FH):
            p.set(x, y, 0, GLASS if y in (2, 3) and x % 4 not in (0, 3) and 1 < x < 12 else 'light_gray_concrete' if y in (0, 5) else 'white_concrete')
    p.jig(6, 1, 0, 'north', DOOR, 'minecraft:empty')
    return p


def levels(n, b):
    return [(k, K + FH * k) for k in range(-1 if b else 0, n)]


def slots(p, n, b, z_south, x_off=0, sides='ns', z_north=0):
    for k in range(-1, n):
        y = K + FH * k + 1
        pool = 'deadmeridian:hospital/' + ('upper' if k > 0 else 'ground' if k == 0 else 'basement' if b else 'foundation')
        for side, x, z, f in (('n', 7, z_north, 'north'), ('s', 6, z_south, 'south')):
            if side in sides:
                p.jig(x_off + x, y, z, f, DOOR, pool)
    R = K + FH * n
    for side, x, z, f in (('n', 7, z_north, 'north'), ('s', 6, z_south, 'south')):
        if side in sides:
            p.jig(x_off + x, R + 1, z, f, ROOF, 'deadmeridian:hospital/roofs')


def passage(p, n, b, z0, length, doors='ns', windows=''):
    R = K + FH * n
    if not b:
        p.solid(0, z0, length - 1, z0 + WD - 1, 0, K - 1)
    for k, y in levels(n, b):
        p.floor(0, z0, length - 1, z0 + WD - 1, y, lambda x, z: z == z0 + 3)
        cells, clear = set(), set()
        for x in range(length):
            for z in (z0, z0 + WD - 1):
                side = 'n' if z == z0 else 's'
                gap = side in doors and x in (6, 7)
                for dy in range(1, FH):
                    if gap and dy <= 3:
                        continue
                    if side in windows and dy in (2, 3) and x % 4 in (1, 2) and k >= 0:
                        p.set(x, y + dy, z, GLASS)
                        p.windows.append((x, y + dy, z, 'north' if side == 'n' else 'south', '%'))
                    else:
                        p.set(x, y + dy, z, inner(x, dy, z) if side not in windows else 'light_gray_concrete' if dy == 5 else 'white_concrete')
                if gap:
                    clear |= {(x, z + (1 if side == 'n' else -1)), (x, z + (2 if side == 'n' else -2))}
            for z in range(z0 + 1, z0 + WD - 1):
                cells.add((x, z))
                if x in (0, length - 1):
                    clear.add((x, z))
        clear |= {(x, z0 + 3) for x in range(length)}
        p.space('C', y, cells, clear)
    for x in range(length):
        for z in range(z0, z0 + WD):
            p.set(x, R, z, 'light_gray_concrete')


def seg(n, b, tail):
    p = Wing('%s/seg%s' % (sid(n, b), '' if tail else '_end'), LX, K + FH * n + 3, WD, 100 + n * 10 + b + (5 if tail else 0))
    passage(p, n, b, 0, LX)
    p.outfit(0.03)
    p.webs(0.05)
    p.shatter(0.2)
    slots(p, n, b, WD - 1)
    pool = 'deadmeridian:hospital/%s/%s' % (sid(n, b), 'tail' if tail else 'caps')
    for x, f in ((0, 'west'), (LX - 1, 'east')):
        p.jig(x, K + 1, 3, f, CORR, pool, 10)
    return p


def seg_stairs(n, b):
    p = Wing('%s/stairs' % sid(n, b), LX, K + FH * n + 5, WD + 10, 200 + n * 10 + b)
    z0, R = 10, K + FH * n
    passage(p, n, b, z0, LX, doors='s', windows='')
    if not b:
        p.solid(0, 0, LX - 1, 9, 0, K - 1)
    for k, y in levels(n, b):
        d = Draft()
        d.room('S', 1, 2, 7, 8)
        d.room('H', 9, 2, 12, 8)
        for x in range(0, 14):
            d.cells.setdefault((x, 1), '#')
        if k >= 0:
            d.glaze(lambda x, z: z != 1)
        d.put('O', 2, 9, 3, 9).put('D', 10, 9)
        p.raise_up(y, FH, d, lambda x, dy, z: 'white_concrete' if dy not in (0, 5) else 'light_gray_concrete', inner='white_concrete', floor='smooth_stone', glass=GLASS, door='birch_door', front='birch_door')
        for x, w in ((2, 2), (3, 2), (10, 1)):
            for dy in (1, 2, 3):
                if dy < 3 or x < 4:
                    p.set(x, y + dy, z0, None)
        p.no_furniture |= {(2, 11), (3, 11), (10, 11)}
    for x in range(LX):
        for z in range(1, 10):
            p.set(x, R, z, 'light_gray_concrete')
            if z == 1 or x in (0, 13):
                p.slab(x, R + 1, z, 'smooth_stone_slab')
    lv = [(y, FH) for _, y in levels(n, b)][:-1]
    p.ustair(1, 4, lv, 2, 7) if lv else None
    for k, y in levels(n, b)[1:]:
        for x in range(3, 8):
            for z in range(4, 8):
                if k == n - 1 and p.get(x, y, z) is not None and x >= 3:
                    p.set(x, y, z, None)
    p.outfit(0.03)
    p.shatter(0.2)
    p.void = lambda x, y, z: z == 0 and y < K
    for x in range(LX):
        p.set(x, K, 0, 'smooth_stone')
    slots(p, n, b, z0 + WD - 1, sides='s')
    for x, f in ((0, 'west'), (LX - 1, 'east')):
        p.jig(x, K + 1, z0 + 3, f, CORR, 'deadmeridian:hospital/%s/tail' % sid(n, b), 10)
    return p


def neck(n, b):
    p = Wing('%s/neck' % sid(n, b), 8, K + FH * n + 3, WD, 300 + n * 10 + b)
    passage(p, n, b, 0, 8, doors='', windows='ns')
    R = K + FH * n
    for x in range(8):
        for z in (0, WD - 1):
            p.set(x, R + 1, z, 'white_concrete')
    p.outfit(0.06)
    p.shatter(0.3)
    for x, f in ((0, 'west'), (7, 'east')):
        p.jig(x, K + 1, 3, f, CORR, 'deadmeridian:hospital/%s/wing' % sid(n, b), 10)
    return p


def cap(n, b):
    R = K + FH * n
    p = Wing('%s/cap' % sid(n, b), WD, R + 3, 1, 5)
    for x in range(WD):
        for y in range(R + 2):
            lvl = (y - K) % FH
            if y < K:
                p.set(x, y, 0, 'gray_concrete')
            elif y >= R:
                p.set(x, y, 0, 'light_gray_concrete' if y == R else 'white_concrete')
            else:
                p.set(x, y, 0, GLASS if lvl in (1, 2, 3, 4) and 1 <= x <= 5 and x != 3 else 'light_gray_concrete' if lvl in (0, 5) else 'white_concrete')
        p.slab(x, R + 2, 0, 'smooth_stone_slab')
    p.jig(3, K + 1, 0, 'north', CORR, 'minecraft:empty')
    return p


def core(plan, n, b):
    exits = PLANS[plan]
    R = K + FH * n
    p = Wing('%s/core_%s' % (sid(n, b), plan), 23, R + 7, 30, 400 + 40 * n + 10 * b + list(PLANS).index(plan))

    def ext(x, dy, z):
        return 'cyan_concrete' if dy == 5 and z == 20 else 'light_gray_concrete' if dy in (0, 5) else 'white_concrete'
    if not b:
        p.solid(0, 0, 22, 20, 0, K - 1)
    for k, y in levels(n, b):
        d = Draft()
        d.room('C', 1, 8, 21, 12).room('C', 9, 1, 13, 7).room('S', 15, 1, 21, 6)
        for x in range(9, 14):
            d.put('C', x, 7)
        d.room('T' if k == 0 else 's' if k < 0 else 'H' if k % 2 else 'P', 1, 1, 7, 6)
        d.put('D', 8, 4).put('O', 14, 3, 14, 4)
        if k < 0:
            d.room('G', 1, 14, 21, 19).put('D', 11, 13)
        elif k == 0:
            d.room('L', 1, 13, 21, 19)
            d.put('O', 10, 20, 12, 20)
        else:
            d.room('L', 1, 13, 13, 19).room('T' if k % 2 else 'W', 15, 13, 21, 19).put('D', 14, 16)
            for x in range(15, 22):
                d.put('#', x, 13)
            d.put('#', 14, 13)
            d.cells.update({(x, 13): '#' for x in range(14, 22)})
        for x in range(1, 14 if k > 0 else 22):
            if k >= 0:
                d.put('L', x, 13)
        if k >= 0:
            d.glaze(lambda x, z: x in (0, 22) and 3 <= z <= 17 and ('w' if x == 0 else 'e') in exits, tall='L')
        for e, cells in (('w', [(0, z) for z in range(8, 13)]), ('e', [(22, z) for z in range(8, 13)]), ('n', [(x, 0) for x in range(9, 14)])):
            if e in exits:
                for c in cells:
                    d.put('O', *c)
        fl = {'C': 'light_gray_concrete', 'L': 'polished_andesite', 'T': 'birch_planks', 'P': 'oak_planks', 'H': 'polished_diorite', 's': 'smooth_stone', 'S': 'smooth_stone', 'G': 'polished_andesite', 'W': 'white_concrete'}
        p.raise_up(y, FH, d, ext if k >= 0 else (lambda x, dy, z: 'gray_concrete'), inner='white_concrete', floor='light_gray_concrete', floors=fl, glass=GLASS, front='birch_door', door='birch_door')
        for r in p.rooms:
            if r.y == y and r.kind == 'C':
                for x, z in r.cells:
                    p.set(x, y, z, 'cyan_concrete' if z == 10 or x == 11 and z < 10 else 'white_concrete' if (x + z) % 2 else 'light_gray_concrete')
                r.clear |= {(x, z) for x, z in r.cells if z == 10 or x == 11 or x in (1, 21) or z == 1}
                p.no_furniture |= r.clear
    for x in range(23):
        for z in range(21):
            p.set(x, R, z, 'light_gray_concrete')
            edge = z == 20 or z == 0 and not ('n' in exits and 8 <= x <= 14) or x == 0 and not ('w' in exits and 7 <= z <= 13) or x == 22 and not ('e' in exits and 7 <= z <= 13)
            if edge:
                p.set(x, R + 1, z, 'white_concrete')
                p.slab(x, R + 2, z, 'smooth_stone_slab')
    p.ustair(15, 2, [(y, FH) for _, y in levels(n, b)], 2, 7)
    for x in range(17, 22):
        for z in range(2, 6):
            p.set(x, R, z, None)
    for x in range(14, 23):
        for z in range(0, 8):
            edge = x in (14, 22) or z in (0, 7)
            for dy in range(1, 5):
                if edge and not (x == 14 and z in (3, 4) and dy <= 2):
                    p.set(x, R + dy, z, 'white_concrete')
                elif edge or dy < 5:
                    p.set(x, R + dy, z, None)
            p.set(x, R + 5, z, 'light_gray_concrete')
    for y in (R + 2, R + 3):
        for z in (3, 4):
            p.set(22, y, z, GLASS)
    for dx in range(-6, 7):
        for dz in range(-5, 6):
            d2 = dx * dx + dz * dz
            if d2 <= 30:
                p.set(11 + dx, R, 14 + dz, 'yellow_concrete' if d2 >= 22 else 'gray_concrete')
            if abs(dx) == 2 and abs(dz) <= 2 or dz == 0 and abs(dx) <= 2:
                p.set(11 + dx, R, 14 + dz, 'white_concrete')
    if n >= 3 and plan != 'bar':
        p.wreck = p.vehicle('helicopter_wreck', 11, R + 1, 10, 'north')
    for x in range(23):
        for z in range(21, 30):
            p.set(x, K, z, 'gray_concrete' if 4 <= x <= 18 and z > 22 else 'light_gray_concrete' if p.chance(0.9) else 'gravel')
            for y in range(K - 3, K):
                p.set(x, y, z, 'dirt')
            p.mask.add((x, z))
    for x in range(6, 17):
        for z in range(21, 26):
            p.set(x, K + 5, z, 'cyan_concrete' if z == 25 or x in (6, 16) else 'white_concrete')
    for x in (6, 16):
        for y in range(K + 1, K + 5):
            p.set(x, y, 25, 'white_concrete')
    cy = K + FH * (n - 1) + 1
    for dx in range(-3, 4):
        for dy in range(5):
            p.set(11 + dx, cy + dy, 20, 'white_concrete')
            if dx == 0 or dy == 2 and abs(dx) <= 2:
                p.set(11 + dx, cy + dy, 21, 'red_concrete')
    g = next(r for r in p.rooms if r.y == K and r.kind == 'L')
    for x in range(8, 15):
        if x not in (11,):
            p.set(x, K + 1, 14, 'smooth_quartz') if x in (8, 9, 13, 14) else None
    p.no_furniture |= {(x, z) for x in range(9, 14) for z in range(13, 20)}
    for x, f in ((8, 'south'), (14, 'south')):
        p.mod('computer_monitor', x, K + 2, 14, f, lit='false')
        p.no_furniture.add((x, 14))
    p.outfit(0.03)
    p.vehicle('ambulance', 19, K + 1, 22, 'north')
    for name, x, z, f in (('concrete_barrier', 5, 28, 'south'), ('concrete_barrier', 6, 28, 'south'), ('traffic_cone', 9, 27, 'north'), ('traffic_cone', 14, 28, 'north'), ('body_bag', 3, 24, 'north'), ('body_bag', 1, 24, 'north'),
                          ('wheelchair', 8, 23, 'east'), ('medical_crate', 14, 22, 'south'), ('portable_floodlight', 2, 27, 'south')):
        p.prop(name, x, z, f, y=K + 1)
    p.shatter(0.25)
    p.webs(0.05)
    p.ivy(0.02, test=lambda x, y, z: K < y < R and z == 20)
    p.void = lambda x, y, z: z > 20 and y < K - 3
    for e, x, z, f in (('w', 0, 10, 'west'), ('e', 22, 10, 'east'), ('n', 11, 0, 'north')):
        if e in exits:
            p.jig(x, K + 1, z, f, CORR, 'deadmeridian:hospital/%s/%s' % (sid(n, b), 'neck' if e == 'n' else 'wing'), 10)
    p.entry = (11, K + 1, 27)
    return p


def rot(x, z, r):
    return [(x, z), (-z, x), (-x, -z), (z, -x)][r]


DIRS = ['north', 'east', 'south', 'west']


class Simulator:
    def __init__(self, pieces, pools, start):
        self.pieces, self.pools, self.start = pieces, pools, start

    def bag(self, R, key):
        out = []
        for n, w in self.pools[key][1]:
            out += [n] * w
        R.shuffle(out)
        seen = []
        return [n for n in out if not (n in seen or seen.append(n))]

    def build(self, seed, depth=5, reach=56):
        R = random.Random(seed)
        first = R.choice([n for n, w in self.start for _ in range(w)])
        placed, boxes, lost = [], [], []

        def box(p, o, r):
            xs, zs = zip(*[rot(x, z, r) for x in (0, p.size[0] - 1) for z in (0, p.size[2] - 1)])
            return (min(xs) + o[0], o[1], min(zs) + o[2], max(xs) + o[0], o[1] + p.size[1] - 1, max(zs) + o[2])

        def clash(a):
            return any(not (a[3] < c[0] or a[0] > c[3] or a[4] < c[1] or a[1] > c[4] or a[5] < c[2] or a[2] > c[5]) for c in boxes)
        queue = [(first, (0, 0, 0), 0, 0, None)]
        boxes.append(box(self.pieces[first], (0, 0, 0), 0))
        c = ((boxes[0][0] + boxes[0][3]) // 2, (boxes[0][2] + boxes[0][5]) // 2)
        while queue:
            name, o, r, d, used = queue.pop(0)
            p = self.pieces[name]
            placed.append((name, o, r))
            jigs = list(p.jigs)
            R.shuffle(jigs)
            jigs.sort(key=lambda j: -j[6])
            for j in jigs:
                x, y, z, f, jn, pool = j[:6]
                if pool == 'minecraft:empty' or j is used:
                    continue
                key = pool.split('/', 1)[1]
                fb = self.pools[key][0]
                names = (self.bag(R, key) if d < depth else []) + (self.bag(R, fb) if fb else [])
                wx, wz = rot(x, z, r)
                wf = DIRS[(DIRS.index(f) + r) % 4]
                t = (wx + o[0] + STEP[wf][0], y + o[1], wz + o[2] + STEP[wf][1])
                ok = False
                for cn in names:
                    cp = self.pieces[cn]
                    for cj in R.sample(cp.jigs, len(cp.jigs)):
                        if cj[4] != jn:
                            continue
                        cr = (DIRS.index(OPP[wf]) - DIRS.index(cj[3])) % 4
                        kx, kz = rot(cj[0], cj[2], cr)
                        co = (t[0] - kx, t[1] - cj[1], t[2] - kz)
                        bb = box(cp, co, cr)
                        if clash(bb) or max(abs(bb[0] - c[0]), abs(bb[3] - c[0]), abs(bb[2] - c[1]), abs(bb[5] - c[1])) > reach:
                            continue
                        boxes.append(bb)
                        queue.append((cn, co, cr, d + 1, cj))
                        ok = True
                        break
                    if ok:
                        break
                if not ok:
                    lost.append((name, key))
        return placed, boxes, lost

    def blocks(self, placed):
        out, cells = {}, []
        for name, o, r in placed:
            p = self.pieces[name]
            for (x, y, z), (b, props) in p.blocks.items():
                if b in ('jigsaw', 'air'):
                    continue
                rx, rz = rot(x, z, r)
                pr = dict(props)
                if pr.get('facing') in DIRS:
                    pr['facing'] = DIRS[(DIRS.index(pr['facing']) + r) % 4]
                out[(rx + o[0], y + o[1], rz + o[2])] = (b, pr)
            for room_ in p.rooms:
                cells.append((name, room_.kind, {(rot(x, z, r)[0] + o[0], rot(x, z, r)[1] + o[2]) for x, z in room_.cells}, room_.y + o[1]))
        return out, cells


def build_all():
    base = os.path.join(BUILDINGS_DATA, 'structure/hospital')
    pdir = os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/hospital')
    for old in ('structure/hospital/f2', 'structure/hospital/f3', 'worldgen/template_pool/hospital/f2', 'worldgen/template_pool/hospital/f3'):
        shutil.rmtree(os.path.join(BUILDINGS_DATA, old), ignore_errors=True)
    pieces = {}

    def add(p):
        rep = p.deliver()
        pieces[p.path.split('hospital/')[1]] = p
        return rep
    for i, (name, layout, mood) in enumerate(ROOMS):
        print(name, add(room(name, layout, mood, 900 + i)))
    for p in [foundation(), blank()] + roof():
        add(p)
    pools = {k: ('blank' if k != 'basement' else 'found', v) for k, v in POOLS.items()}
    pools['blank'] = (None, [('blank', 1)])
    pools['found'] = (None, [('foundation', 1)])
    pools['foundation'] = (None, [('foundation', 1)])
    pools['roofs'] = (None, [('roof_0', 1), ('roof_1', 1)])
    start = []
    for n, b in SETS:
        s = sid(n, b)
        for p in (seg(n, b, True), seg(n, b, False), seg_stairs(n, b), neck(n, b), cap(n, b)):
            add(p)
        for plan in PLANS:
            add(core(plan, n, b))
            start.append(('%s/core_%s' % (s, plan), {2: 2, 3: 3, 4: 2}[n]))
        pools[s + '/caps'] = (None, [(s + '/cap', 1)])
        pools[s + '/wing'] = (s + '/caps', [(s + '/seg', 4), (s + '/stairs', 2)])
        pools[s + '/tail'] = (s + '/caps', [(s + '/cap', 5), (s + '/seg_end', 4)])
        pools[s + '/neck'] = (s + '/caps', [(s + '/neck', 1)])

    def write(path, fallback, elements):
        f = os.path.join(pdir, path + '.json')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump({'fallback': 'deadmeridian:hospital/' + fallback if fallback else 'minecraft:empty', 'elements': [{'weight': w, 'element': {'element_type': 'minecraft:single_pool_element',
                  'location': 'deadmeridian:hospital/' + e, 'processors': 'minecraft:empty', 'projection': 'rigid'}} for e, w in elements]}, open(f, 'w'), indent=2)
    for k, (fb, el) in pools.items():
        write(k, fb, el)
    write('start', None, start)
    return Simulator(pieces, pools, start)


def audit(sim, count=60):
    import decor
    import player
    import shapes
    stats, problems, sigs = [], collections.Counter(), set()
    for s in range(count):
        placed, boxes, lost = sim.build(s)
        blocks, cells = sim.blocks(placed)
        seen, _ = player.explore(blocks, (11, K + 1, 27))
        reach = collections.defaultdict(set)
        for x, z, h in seen:
            reach[(x, z)].add(h)
        for name, kind, cs, y in cells:
            if not any(any(y + 1 <= h <= y + 1.5 for h in reach.get(c, ())) for c in cs):
                problems[(name, kind, 'erisilmez')] += 1
        for l in lost:
            problems[('bos', l)] += 1
        xs = [b[0] for b in boxes] + [b[3] for b in boxes]
        zs = [b[2] for b in boxes] + [b[5] for b in boxes]
        names = [p[0] for p in placed]
        rooms = [n for n in names if n in dict((r[0], 1) for r in ROOMS)]
        if s < 6:
            for _, n_, w_, _, _ in decor.problems(blocks):
                problems[('dekor', n_, w_)] += 1
            problems['baglanti'] += len(shapes.audit(blocks))
        chests = sum(1 for n in names for b in sim.pieces[n].blocks.values() if b[0] == 'chest')
        stats.append((placed[0][0], max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, len(rooms), chests, 'quarantine' in names))
        sigs.add(tuple(sorted(placed)))
    return stats, problems, len(sigs)


if __name__ == '__main__':
    sim = build_all()
    stats, problems, unique = audit(sim)
    for s in stats[:14]:
        print(s)
    area = sorted(a * b for _, a, b, *_ in stats)
    print('alan orta %d max %d' % (area[len(area) // 2], area[-1]), 'oda', sum(s[3] for s in stats) / len(stats), 'sandik', sum(s[4] for s in stats) / len(stats), 'karantina', sum(s[5] for s in stats), 'farkli', unique)
    print('sorun', problems.most_common(20))
    for s in (0, 3, 5, 8):
        placed, boxes, _ = sim.build(s)
        blocks, _ = sim.blocks(placed)
        x0, z0 = min(k[0] for k in blocks), min(k[2] for k in blocks)
        st = Struct(120, 40, 120)
        st.blocks = {(x - x0, y - K, z - z0): b for (x, y, z), b in blocks.items() if y >= K - 1}
        st.render(os.path.join(PREV, 'hosp_%d_a.png' % s), yaw=-30, pitch=28, scale=10, size=(800, 800))
        for lv, tag in ((0, 'g'), (1, 'u')):
            st.blocks = {(x - x0, y - K - lv * FH, z - z0): b for (x, y, z), b in blocks.items() if K + lv * FH <= y <= K + lv * FH + 3}
            st.render(os.path.join(PREV, 'hosp_%d_%s.png' % (s, tag)), yaw=0, pitch=68, scale=16, size=(1300, 1100))
