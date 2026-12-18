import collections
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import arch
import houses2
import kit
from arch import Site
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, footprint, full
from radio2 import Tower

SX, SY, SZ = 64, 18, 56
SCHOOL = 'deadmeridian:chests/school'
MEDICAL = 'deadmeridian:containers/medical_barrel'
RELIEF = 'deadmeridian:containers/relief'
arch.TALL.add('vending_machine')
houses2.TALLS.add('vending_machine')
COLORS.update({'deadmeridian:school_bus': (226, 170, 30), 'deadmeridian:school_bus_burnt': (70, 58, 48), 'deadmeridian:school_desk': (170, 130, 80), 'deadmeridian:chalkboard': (36, 66, 50),
               'deadmeridian:military_cot': (84, 92, 60), 'deadmeridian:field_bed': (200, 204, 206), 'deadmeridian:field_bed_bloody': (170, 90, 86), 'deadmeridian:privacy_screen': (120, 180, 176),
               'deadmeridian:camp_tent_olive': (84, 92, 60), 'deadmeridian:locker': (70, 110, 150), 'deadmeridian:basketball_hoop': (230, 120, 60), 'deadmeridian:lab_bench': (210, 214, 216),
               'yellow_terracotta': (186, 133, 35), 'cyan_terracotta': (86, 91, 91), 'orange_terracotta': (161, 83, 37), 'light_blue_terracotta': (113, 108, 137), 'quartz_pillar': (235, 230, 222), 'granite': (149, 103, 86), 'terracotta': (152, 94, 68), 'diorite': (189, 188, 189), 'mossy_cobblestone': (110, 118, 95)})


class Draft:
    def __init__(self):
        self.cells = {}
        self.piers = []

    def room(self, ch, x0, z0, x1, z1):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x0 <= x <= x1 and z0 <= z <= z1:
                    self.cells[(x, z)] = ch
                else:
                    self.cells.setdefault((x, z), '#')
        return self

    def put(self, ch, x0, z0, x1=None, z1=None):
        for x in range(x0, (x0 if x1 is None else x1) + 1):
            for z in range(z0, (z0 if z1 is None else z1) + 1):
                self.cells[(x, z)] = ch
        return self

    def glaze(self, blank=lambda x, z: False, private='H', tall=''):
        runs = collections.defaultdict(list)
        for (x, z), ch in self.cells.items():
            if ch != '#' or blank(x, z):
                continue
            for side, (dx, dz) in STEP.items():
                inner = self.cells.get((x - dx, z - dz), ' ')
                if (x + dx, z + dz) not in self.cells and inner.isalpha() and inner not in 'DO':
                    runs[(side, z if dx == 0 else x, inner)].append(x if dx == 0 else z)
        for (side, line, inner), vals in runs.items():
            vals.sort()
            groups = []
            for v in vals:
                if groups and v == groups[-1][-1] + 1:
                    groups[-1].append(v)
                else:
                    groups.append([v])
            for g in groups:
                if len(g) < 3:
                    continue
                for i, v in enumerate(g):
                    at = (v, line) if side in ('north', 'south') else (line, v)
                    if inner in private:
                        if i % 2:
                            self.cells[at] = '-'
                    elif i % 4 != 0 and i != len(g) - 1:
                        self.cells[at] = '!' if inner in tall else '%'
                    elif 0 < i < len(g) - 1:
                        self.piers.append((at[0], at[1], side))
        return self

    def rows(self):
        xs, zs = [c[0] for c in self.cells], [c[1] for c in self.cells]
        return min(xs), min(zs), [''.join(self.cells.get((x, z), ' ') for x in range(min(xs), max(xs) + 1)) for z in range(min(zs), max(zs) + 1)]


class Campus(Tower):
    def __init__(self, name, seed):
        Site.__init__(self, name, SX, SY, SZ, seed)
        self.loot = SCHOOL
        self.mask, self.outer, self.windows, self.boards, self.chests, self.climb = set(), [], [], [], 0, []

    def raise_up(self, y, h, draft, ext, **kw):
        x0, z0, rows = draft.rows()
        return self.plan(y, h, x0, z0, rows, ext, **kw)

    def deliver(self):
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check()
        report['count'] = collections.Counter(n[13:] for n, _ in self.blocks.values() if n.startswith('deadmeridian:'))
        report['chests'] = collections.Counter(self.nbt[k]['LootTable'].split(':')[1] for k in self.nbt if self.get(*k) == 'chest')
        report['value'] = sum(1 for n, _ in self.blocks.values() if n in ('bookshelf', 'iron_block', 'quartz_block'))
        report['top'] = max(k[1] for k, b in self.blocks.items() if b[0] != 'air')
        self.nbt = {k: v for k, v in self.nbt.items() if self.get(*k) in ('chest', 'barrel')}
        self.fill_air()
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report

    def wear(self, swaps, rate):
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if y and name in swaps and self.chance(rate):
                self.blocks[(x, y, z)] = (self.R.choice(swaps[name]), {})

    def stash(self, room, table):
        keep, self.loot = self.loot, table
        ok = self.run(room, ['chest']) or self.run(room, ['chest'], False)
        self.loot = keep
        return ok

    def multi(self, room, name, x, z, f):
        cells = self.cells(x, room.y + 1, z, f, footprint(name) or [(0, 0, 0)])
        if any(self.get(*c) is not None for c in cells) or not self.fits(room, list({(c[0], c[2]) for c in cells})):
            return False
        self.mod(name, x, room.y + 1, z, f)
        self.keep |= set(cells)
        self.no_furniture |= {(c[0], c[2]) for c in cells}
        return True

    def hang(self, room, name, count=1, dy=2):
        done = 0
        spots = self.ring(room, solid_back=True)
        self.R.shuffle(spots)
        for x, z, f in spots:
            if done < count and (x, z) not in room.clear and self.mount(name, x, room.y + dy, z, f):
                done += 1
        return done

    def one(self, room, name, x, z, f='north', rate=1.0):
        if self.chance(rate) and self.fits(room, [(x, z)]):
            self.item(room, name, x, z, f)
            return True
        return False

    def top(self, room, names, x, z, f='north'):
        name = self.R.choice(names)
        if name:
            self.item(room, name, x, z, f, dy=2, **({'lit': 'false'} if name in ('computer_monitor', 'lcd_tv') else {}))

    def litter(self, room, names, count):
        cells = sorted(room.cells)
        for _ in range(count):
            x, z = self.R.choice(cells)
            if not self.taken(room, x, z) and full(self.get(x, room.y, z)) and (x, z) not in self.spare:
                self.mod(self.R.choice(names), x, room.y + 1, z, self.R.choice(HORIZ))

    def teacher(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.mount('chalkboard', x0, room.y + 2, (z0 + z1) // 2, 'east')
        if self.fits(room, [(x0 + 1, z0), (x0, z0)]):
            self.item(room, 'wooden_table', x0 + 1, z0)
            self.item(room, 'office_chair', x0, z0, 'east')
            self.top(room, ['scattered_papers', 'computer_monitor', None], x0 + 1, z0, 'west')

    def lesson(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.teacher(room)
        for x in range(x0 + 3, x1 + 1, 2):
            for z in range(z0, z1 + 1, 2):
                self.one(room, 'school_desk', x, z, 'west' if self.chance(0.88) else self.R.choice(HORIZ), 0.9)
        self.run(room, ['bookcase', 'bookcase'])
        self.hang(room, 'notice_board')
        self.litter(room, ['scattered_papers', 'scattered_papers', 'dead_leaves'], 7)
        self.one(room, 'backpack', x0 + 4, z0 + 2)

    def circle(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.teacher(room)
        for x in range(x0 + 3, x1):
            self.one(room, 'school_desk', x, z0 + 1, 'south', 0.9)
            self.one(room, 'school_desk', x, z1 - 1, 'north', 0.9)
        for z in range(z0 + 2, z1 - 1):
            self.one(room, 'school_desk', x1 - 1, z, 'west', 0.9)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        self.rug(room, [(cx + i, cz + j) for i in (-1, 0, 1) for j in (-1, 0, 1)], 'light_blue_carpet')
        self.some(room, ['toy_box', 'plush_bear', 'bookcase', 'plush_rabbit'], 3, False)
        self.litter(room, ['scattered_papers', 'dead_leaves'], 5)

    def lab(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.teacher(room)
        for x in range(x0 + 3, x1, 3):
            for z in range(z0 + 1, z1):
                if (z - z0) % 4 == 3 or not self.fits(room, [(x, z)]):
                    continue
                self.item(room, 'lab_bench', x, z, 'east')
                self.top(room, ['microscope', 'chemical_flasks', 'scattered_papers', 'specimen_jars', None, None], x, z, 'east')
                self.one(room, 'stool', x + 1, z, 'west', 0.6)
        self.run(room, ['kitchen_sink', 'kitchen_counter'], False)
        self.some(room, ['filing_cabinet', 'trash_bin'], 2)
        self.litter(room, ['broken_glass', 'scattered_papers'], 6)

    def computers(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.teacher(room)
        for x in range(x0 + 3, x1, 3):
            for z in range(z0 + 1, z1):
                if self.fits(room, [(x, z), (x + 1, z)]) and self.chance(0.92):
                    self.item(room, 'metal_table', x, z)
                    if self.chance(0.8):
                        self.item(room, 'computer_monitor', x, z, 'east', dy=2, lit='false')
                    if self.chance(0.75):
                        self.item(room, 'office_chair', x + 1, z, 'west')
        self.run(room, ['server_rack'])
        self.litter(room, ['debris', 'scattered_papers', 'broken_glass'], 5)

    def siege(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.mount('chalkboard', x0, room.y + 2, (z0 + z1) // 2, 'east')
        self.hang(room, 'blood_writing_no_way_out')
        for x in range(x0 + 1, x1 + 1):
            if self.chance(0.85) and self.one(room, 'school_desk', x, z0, self.R.choice(HORIZ)) and self.chance(0.5):
                self.mod('school_desk', x, room.y + 2, z0, self.R.choice(HORIZ))
        for z in range(z0 + 1, z1 + 1):
            if self.chance(0.7) and self.one(room, 'school_desk', x1, z, self.R.choice(HORIZ)) and self.chance(0.4):
                self.mod('wooden_chair', x1, room.y + 2, z, self.R.choice(HORIZ))
        self.multi(room, 'corpse_sitting', x0, z1, 'east')
        self.multi(room, 'corpse_bitten', x0 + 3, z0 + 3, 'north')
        self.litter(room, ['blood_pool', 'blood_pool', 'shell_casings', 'scattered_papers'], 8)

    def shelter(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.mount('chalkboard', x0, room.y + 2, (z0 + z1) // 2, 'east')
        for x in range(x0 + 1, x1, 2):
            if self.multi(room, self.R.choice(['camp_cot_blue', 'camp_cot_olive']), x, z0, 'north'):
                self.one(room, self.R.choice(['suitcase', 'duffel_bag', 'backpack']), x + 1, z0, 'south', 0.45)
        for x in range(x0 + 1, x1 + 1, 2):
            self.one(room, 'blanket_pile', x, z1 - 1, self.R.choice(HORIZ), 0.6)
        self.some(room, ['relief_boxes', 'water_jugs', 'plush_bear', 'school_desk'], 3)
        self.one(room, 'folding_table', x0 + 3, (z0 + z1) // 2 + 1)
        self.litter(room, ['food_containers', 'scattered_papers', 'dead_leaves'], 4)

    def library(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        across = x1 - x0 > z1 - z0
        empty = ['slot_%d_occupied' % i for i in range(6)]
        for a in range((x0 if across else z0) + 2, (x1 if across else z1), 3):
            for b in range((z0 if across else x0) + 1, (z1 if across else x1) - 2):
                x, z = (a, b) if across else (b, a)
                if self.fits(room, [(x, z)]) and not self.chance(0.08):
                    for dy in (1, 2, 3):
                        if dy < 3 or self.chance(0.75):
                            self.set(x, room.y + dy, z, 'chiseled_bookshelf', facing='east' if across else 'south', **{k: 'true' if self.chance(0.55) else 'false' for k in empty})
                            self.keep.add((x, room.y + dy, z))
        for a in range((x0 if across else z0) + 1, (x1 if across else z1), 4):
            x, z = (a, z1 - 1) if across else (x1 - 1, a)
            if self.fits(room, [(x, z), (x + (1 if across else 0), z + (0 if across else 1))]):
                self.item(room, 'wooden_table', x, z)
                self.top(room, ['scattered_papers', None, 'computer_monitor'], x, z, 'east' if across else 'south')
                self.item(room, 'wooden_chair', x + (1 if across else 0), z + (0 if across else 1), 'west' if across else 'north')
        self.run(room, ['bookcase'] * 3)
        self.stash(room, SCHOOL)
        self.some(room, ['armchair', 'potted_fern', 'sofa'], 2, False)
        self.litter(room, ['scattered_papers', 'scattered_papers', 'debris'], 10)

    def canteen(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.run(room, ['fridge', 'stove', 'kitchen_sink', 'kitchen_counter'])
        self.run(room, ['food_counter', 'food_counter', 'food_counter'], False)
        self.run(room, ['vending_machine', 'vending_machine'])
        for z in range(z0 + 2, z1, 4):
            for x in range(x0 + 2, x1 - 1, 4):
                t = [(x, z), (x + 1, z)]
                if self.fits(room, [(c[0], c[1] + d) for c in t for d in (-1, 0, 1)]):
                    for c in t:
                        self.item(room, 'metal_table', *c)
                        self.top(room, ['food_containers', None, None, None], *c)
                        self.one(room, 'metal_bench', c[0], z - 1, 'south', 0.85)
                        self.one(room, 'metal_bench', c[0], z + 1, 'north', 0.85)
        self.stash(room, RELIEF)
        self.some(room, ['trash_bin', 'trash_bin'], 2, False)
        self.litter(room, ['debris', 'blood_pool', 'scattered_papers'], 6)

    def infirmary(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        n = 0
        for x in range(x0 + 1, x1, 3):
            if n < 3 and self.multi(room, 'exam_table' if n == 0 else 'field_bed', x, z0, 'north'):
                self.one(room, 'iv_stand', x + 1, z0, 'south')
                n += 1
        self.run(room, ['medical_cart']) or self.run(room, ['medical_cart'], False)
        self.stash(room, MEDICAL)
        self.study(room)
        self.some(room, ['kitchen_sink', 'wheelchair'], 2)
        self.litter(room, ['blood_pool', 'scattered_papers', 'broken_glass'], 5)

    def staff(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        cz = (z0 + z1) // 2
        for x in range(x0 + 2, x1 - 1):
            if self.fits(room, [(x, cz)]):
                self.item(room, 'wooden_table', x, cz)
                self.top(room, ['scattered_papers', None, None], x, cz)
                self.one(room, 'office_chair', x, cz - 1, 'south', 0.8)
                self.one(room, 'office_chair', x, cz + 1, 'north', 0.8)
        self.run(room, ['fridge', 'kitchen_counter'])
        self.run(room, ['filing_cabinet', 'bookcase', 'filing_cabinet']) or self.run(room, ['filing_cabinet'])
        self.stash(room, SCHOOL)
        self.hang(room, 'notice_board')
        self.some(room, ['sofa', 'potted_dead_bush', 'trash_bin'], 2, False)
        self.litter(room, ['scattered_papers', 'dead_leaves'], 5)

    def principal(self, room):
        self.study(room)
        self.run(room, ['filing_cabinet', 'filing_cabinet'])
        self.run(room, ['sofa', 'sofa'], False)
        self.stash(room, SCHOOL)
        self.hang(room, 'notice_board')
        self.litter(room, ['scattered_papers'], 5)

    def toilets(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        long_z = z1 - z0 >= x1 - x0
        for k, v in enumerate(range(z0, z1 - 1) if long_z else range(z1, z0 - 1, -1)):
            x, z, f = x1, v, 'west'
            if k % 2 == 0:
                self.one(room, 'toilet', x, z, f)
            elif self.fits(room, [(x, z)]):
                for dy in (1, 2):
                    self.set(x, room.y + dy, z, 'white_terracotta')
        self.run(room, ['kitchen_sink', 'kitchen_sink']) or self.run(room, ['kitchen_sink'])
        self.litter(room, ['blood_pool', 'debris'], 2)

    def corridor(self, room):
        for names in (['locker'] * 4, ['locker'] * 3, ['locker'] * 4, ['locker'] * 2):
            self.run(room, names)
        self.run(room, ['wooden_bench', 'wooden_bench'], False)
        self.hang(room, 'notice_board', 2)
        self.hang(room, 'poster_evacuate')
        self.some(room, ['trash_bin', 'potted_dead_bush', 'backpack'], 3)
        self.litter(room, ['scattered_papers', 'scattered_papers', 'dead_leaves', 'debris', 'blood_pool'], 14)

    def lobby(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        self.hang(room, 'blood_writing_evacuated')
        self.hang(room, 'notice_board')
        self.run(room, ['wooden_bench', 'wooden_bench', 'wooden_bench'], False)
        cx, cz = x0 + 4, (z0 + z1) // 2
        if self.fits(room, [(cx + i, cz) for i in range(3)] + [(cx + 1, cz - 1)]):
            for i in range(3):
                self.item(room, 'folding_table', cx + i, cz)
            self.item(room, 'scattered_papers', cx, cz, 'south', dy=2)
            self.item(room, 'folding_chair', cx + 1, cz - 1, 'south')
        self.some(room, ['suitcase', 'duffel_bag', 'trash_bin', 'potted_dead_bush'], 4, False)
        self.litter(room, ['scattered_papers', 'dead_leaves', 'shell_casings', 'blood_pool'], 9)

    def gym(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        mid = (x0 + x1) // 2
        doors = room.gates
        for x in range(x0, x1 - 2):
            for z in range(z0, z1 + 1):
                edge = x in (x0 + 1, x1 - 4) or z in (z0 + 1, z1 - 1, (z0 + z1) // 2)
                if x0 < x < x1 - 3 and z0 < z < z1 and edge:
                    self.set(x, 0, z, 'white_concrete')
        for i, x in enumerate(range(x1 - 2, x1 + 1)):
            for z in range(z0 + 2, z1 - 1):
                for yy in range(1, 1 + i):
                    self.set(x, yy, z, 'oak_planks')
                self.stairs(x, 1 + i, z, 'east', 'oak_stairs')
                self.no_furniture.add((x, z))
        self.mod('basketball_hoop', mid, 1, z0, 'south')
        self.mod('basketball_hoop', mid, 1, z1, 'north')
        self.no_furniture |= {(mid, z0), (mid, z1)}
        k = 0
        for z in range(z0 + 2, z1 - 4, 2):
            for a, b in ((x0, x0 + 1), (x0 + 6, x0 + 5), (x0 + 7, x0 + 8)):
                near = any(abs(gz - z) <= 2 and abs(gx - a) <= 3 for gx, gz in doors)
                if near or not self.fits(room, [(a, z), (b, z)]):
                    continue
                f = 'west' if b > a else 'east'
                kind = self.R.choice(['military_cot', 'military_cot', 'military_cot', 'field_bed', 'field_bed_bloody', 'stretcher'])
                if kind.startswith('field'):
                    self.mod(kind, a, 1, z, f)
                else:
                    self.cot(kind, b, 1, z, f)
                self.keep |= {(a, 1, z), (b, 1, z)}
                self.no_furniture |= {(a, z), (b, z)}
                k += 1
                if self.chance(0.45) and self.fits(room, [(a, z + 1)]):
                    self.item(room, 'iv_stand', a, z + 1, 'north')
                elif a != x0 and self.chance(0.5):
                    for c in (a, b):
                        self.multi(room, self.R.choice(['privacy_screen', 'privacy_screen', 'privacy_screen_stained']), c, z + 1, 'south')
                elif self.chance(0.3) and self.fits(room, [(a, z + 1)]):
                    self.item(room, 'medical_cart', a, z + 1, f)
        z = z1 - 2
        for i, x in enumerate(range(x0 + 5, x0 + 10)):
            if self.fits(room, [(x, z)]):
                self.item(room, 'folding_table', x, z)
                name = ['radio_station', 'scattered_papers', 'chemical_flasks', 'computer_monitor', 'scattered_papers'][i]
                self.item(room, name, x, z, 'north', dy=2, **({'lit': 'false'} if name == 'computer_monitor' else {}))
                if i % 2 == 0:
                    self.one(room, 'folding_chair', x, z - 1, 'south')
        for name, x, zz, f in (('medical_crate', x1 - 3, z0, 'south'), ('medical_crate', x1 - 4, z0, 'south'), ('supply_crate_green', x1 - 2, z0, 'south'), ('relief_pallet', x0, z0, 'south'),
                               ('relief_boxes', x0 + 1, z0, 'south'), ('portable_floodlight', x1 - 3, z1 - 1, 'north'), ('portable_floodlight', x0, z0 + 1, 'east'), ('wheelchair', x0 + 3, z1 - 4, 'east'),
                               ('generator', x1 - 1, z1, 'north'), ('portable_sink', x0, z1, 'north'), ('supply_crate_blue', x1, z0, 'south')):
            if self.get(x, 1, zz) is None and not any((x, zz) == g for g in doors) and (x, zz) not in room.clear:
                self.mod(name, x, 1, zz, f, **({'lit': 'false'} if name == 'generator' else {}))
                self.keep.add((x, 1, zz))
        for table, x, zz, f in ((MEDICAL, x1 - 5, z0, 'south'), (RELIEF, x0 + 2, z0, 'south')):
            if self.get(x, 1, zz) is None:
                self.chest(x, 1, zz, f, table)
        bodies = ['corpse_patient', 'corpse_soldier', 'body_bag', 'body_bag', 'corpse_doctor']
        spots = sorted(room.cells)
        self.R.shuffle(spots)
        for x, zz in spots:
            if bodies and x < x1 - 3 and self.multi(room, bodies[0], x, zz, 'north'):
                bodies.pop(0)
        for x, f, name in ((x0 + 3, 'south', 'banner_quarantine'), (x1 - 4, 'south', 'sign_triage')):
            self.mount(name, x, 3 if name.startswith('ban') else 4, z0, f)
        self.mount('blood_writing_run', mid - 4, 3, z1, 'north')
        self.litter(room, ['blood_pool', 'scattered_papers', 'shell_casings', 'dead_leaves', 'debris'], 26)
        for x in range(x0 + 2, x1 - 2, 4):
            for zz in range(z0 + 2, z1, 5):
                y = 9
                while y < SY - 1 and self.get(x, y + 1, zz) is None:
                    y += 1
                if full(self.get(x, y + 1, zz)):
                    self.lamp(x, y, zz, flicker=self.chance(0.6))
        return k

    def fit(self, lessons):
        kinds = {'K': self.canteen, 'M': self.infirmary, 'T': self.staff, 'P': self.principal, 'B': self.library, 'C': self.corridor, 'L': self.lobby, 'H': self.toilets}
        order = sorted((r for r in self.rooms if r.kind == 'R'), key=lambda r: (r.y, self.bounds(r)[0]))
        for room, what in zip(order, lessons):
            getattr(self, what)(room)
        assert len(order) == len(lessons), (len(order), len(lessons))
        for room in self.rooms:
            if room.kind in kinds:
                kinds[room.kind](room)
            elif room.kind == 'G':
                self.beds = self.gym(room)
            if room.kind != 'G':
                self.lights(room, step=4 if room.kind in 'CLS' else 5)

    def curve(self, x0, z0, x1, z1, y0, block, slab, wall, halves):
        w = x1 - x0
        for x in range(x0, x1 + 1):
            d = min(x - x0, x1 - x)
            v, low = halves(d), halves(d - 1) if d else 0
            for z in range(z0, z1 + 1):
                for yy in range(y0 + max(0, (low - 1) // 2), y0 + v // 2):
                    self.set(x, yy, z, block)
                if v % 2:
                    self.slab(x, y0 + v // 2, z, slab)
                if z in (z0 + 1, z1 - 1) and x0 < x < x1:
                    for yy in range(y0, y0 + v // 2):
                        if self.get(x, yy, z) is None:
                            self.set(x, yy, z, wall)
                if v % 2 and v // 2 and self.get(x, y0 + v // 2 - 1, z) is None:
                    self.set(x, y0 + v // 2 - 1, z, block)

    def court(self, x0, z0, x1, z1, along):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, 0, z, 'gravel' if self.n(x, z, 3, 52) > 0.82 else 'green_concrete')
        a0, a1, b0, b1 = (z0, z1, x0, x1) if along == 'z' else (x0, x1, z0, z1)
        mid, half = (b0 + b1) // 2, (a0 + a1) // 2
        marks = {(a, b) for a in range(a0, a1 + 1) for b in (b0, b1)} | {(a, b) for b in range(b0, b1 + 1) for a in (a0, a1, half)}
        marks |= {(a, b) for a in range(half - 3, half + 4) for b in range(mid - 3, mid + 4) if max(abs(a - half), abs(b - mid)) == 3}
        for s, e in ((a0, 1), (a1, -1)):
            marks |= {(s + e * i, mid + j) for i in range(5) for j in (-4, 4)} | {(s + e * 4, mid + j) for j in range(-4, 5)}
        for a, b in marks:
            x, z = (b, a) if along == 'z' else (a, b)
            if not self.chance(0.06):
                self.set(x, 0, z, 'white_concrete')
        for a, f in ((a0 + 1, 1), (a1 - 1, -1)):
            x, z = (mid, a) if along == 'z' else (a, mid)
            self.mod('basketball_hoop', x, 1, z, ('south' if f > 0 else 'north') if along == 'z' else ('east' if f > 0 else 'west'))

    def soil(self, paved):
        for x in range(SX):
            for z in range(SZ):
                if self.get(x, 0, z) is not None:
                    continue
                v, kind = self.n(x, z, 4, 51), paved(x, z)
                if kind == 'road':
                    b = 'gravel' if v > 0.84 else 'gray_concrete'
                elif kind:
                    b = 'gravel' if v > 0.86 else kind
                else:
                    b = 'coarse_dirt' if v > 0.74 else 'grass_block'
                self.set(x, 0, z, b, **({'snowy': 'false'} if b == 'grass_block' else {}))

    def railing(self, gate, broken, wall):
        for x in range(SX):
            for z in range(SZ):
                if x not in (0, SX - 1) and z not in (0, SZ - 1) or gate(x, z):
                    continue
                if broken(x, z):
                    if self.chance(0.5):
                        self.slab(x, 1, z, 'stone_brick_slab')
                    continue
                self.set(x, 1, z, wall)
                if (x if z in (0, SZ - 1) else z) % 6 == 0:
                    self.set(x, 2, z, wall)
                    self.slab(x, 3, z, 'stone_brick_slab')
                else:
                    self.set(x, 2, z, 'iron_bars')

    def meadow(self, wild):
        for x in range(1, SX - 1):
            for z in range(1, SZ - 1):
                if self.get(x, 1, z) is not None or (x, z) in self.mask:
                    continue
                ground, r = self.get(x, 0, z), self.R.random()
                if ground in ('grass_block', 'coarse_dirt'):
                    near = any((x + dx, z + dz) in self.mask for dx in range(-2, 3) for dz in range(-2, 3))
                    if near and r < 0.3:
                        self.set(x, 1, z, 'moss_carpet')
                    elif near and r < 0.5:
                        self.mod('dead_leaves', x, 1, z, self.R.choice(HORIZ))
                    elif not near and r < wild:
                        self.set(x, 1, z, self.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'dandelion' if r < 0.04 else 'short_grass']))
                elif r < 0.025:
                    self.mod('dead_leaves', x, 1, z, self.R.choice(HORIZ))

    def relief_yard(self, x, z):
        self.mod('camp_tent_olive', x + 1, 1, z + 1, 'south')
        self.mod('camp_tent_olive', x + 6, 1, z + 1, 'south')
        for name, dx, dz, f in (('supply_crate_green', 3, 0, 'south'), ('relief_pallet', 4, 1, 'south'), ('water_jugs', 4, 3, 'south'), ('portable_floodlight', 9, 2, 'south'), ('body_bag', 10, 4, 'north'),
                                ('body_bag', 8, 5, 'north'), ('sandbag', 1, 5, 'south'), ('sandbag', 2, 5, 'south'), ('sandbag', 3, 5, 'south')):
            self.prop(name, x + dx, z + dz, f)


def gym_walls(p, box, ext, trim, skip=lambda x, z: False):
    x0, z0, x1, z1 = box
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            p.set(x, 10, z, trim)
            corner = x in (x0, x1) and z in (z0, z1)
            i = z - z0 if x in (x0, x1) else x - x0
            end = (z1 - z0) if x in (x0, x1) else (x1 - x0)
            if not corner and 1 < i < end - 1 and i % 4 != 0 and not skip(x, z):
                side = 'west' if x == x0 else 'east' if x == x1 else 'north' if z == z0 else 'south'
                for y in (7, 8):
                    p.set(x, y, z, 'glass_pane')
                    p.windows.append((x, y, z, side, '%'))


def brick_school(name, seed):
    p = Campus(name, seed)

    def ext(x, dy, z):
        corner = (x, z) in {(3, 3), (3, 41), (19, 41), (45, 17), (19, 17), (45, 3), (61, 3), (61, 27)}
        return 'stone_bricks' if dy == 0 or corner else 'white_concrete' if dy == 4 else 'bricks'
    g = Draft()
    for ch, x0, x1 in (('R', 4, 12), ('R', 14, 22), ('R', 24, 32), ('H', 34, 36), ('S', 38, 44)):
        g.room(ch, x0, 4, x1, 10)
    g.room('C', 4, 12, 44, 16).room('K', 4, 18, 13, 26).room('M', 4, 28, 13, 32).room('C', 15, 18, 18, 33).room('L', 4, 34, 18, 40)
    g.put('#', 4, 33, 14, 33).put('C', 15, 17, 18, 17).put('C', 15, 33, 18, 33)
    up = Draft()
    for ch, x0, x1 in (('R', 4, 12), ('R', 14, 22), ('R', 24, 32), ('H', 34, 36), ('S', 38, 44)):
        up.room(ch, x0, 4, x1, 10)
    up.room('C', 4, 12, 44, 16).room('B', 4, 18, 13, 26).room('P', 4, 28, 13, 32).room('C', 15, 18, 18, 40).room('T', 4, 34, 13, 40)
    up.put('C', 15, 17, 18, 17)
    for d in (g, up):
        for x in (9, 19, 29, 35):
            d.put('D', x, 11)
        d.put('O', 38, 11, 40, 11)
        d.put('D', 14, 30).put('D', 14, 24)
    g.put('O', 14, 20, 14, 21).put('O', 45, 13, 45, 15).put('O', 10, 41, 12, 41).put('D', 41, 17)
    up.put('D', 14, 37)
    up.put('_', 41, 5, 42, 9).put('=', 40, 5, 40, 10).put('=', 43, 5, 43, 10).put('=', 41, 10, 42, 10)
    up.put('_', 17, 35, 18, 39).put('=', 16, 35, 16, 40).put('=', 17, 40, 18, 40)
    g.glaze(lambda x, z: x == 45)
    up.glaze(lambda x, z: x == 45)
    floors = {'C': 'light_gray_concrete', 'R': 'oak_planks', 'H': 'polished_diorite', 'K': 'white_concrete', 'M': 'polished_diorite', 'L': 'polished_andesite', 'B': 'spruce_planks', 'P': 'spruce_planks', 'T': 'oak_planks', 'S': 'light_gray_concrete'}
    p.raise_up(0, 5, g, ext, inner='white_concrete', floor='light_gray_concrete', floors=floors, front='spruce_door', door='birch_door')
    gym = Draft().room('G', 46, 4, 60, 26).put('O', 45, 13, 45, 15).put('O', 48, 27, 50, 27)
    gext = lambda x, dy, z: 'stone_bricks' if dy <= 1 or (x, z) in {(45, 3), (61, 3), (45, 27), (61, 27)} else 'bricks'
    p.raise_up(0, 11, gym, gext, inner='bricks', floor='oak_planks', floors={'G': 'oak_planks'})
    p.raise_up(5, 5, up, ext, inner='white_concrete', floor='light_gray_concrete', floors=floors, door='birch_door', rail='iron_bars')
    gym_walls(p, (45, 3, 61, 27), gext, 'white_concrete', lambda x, z: x == 45 and z <= 18)
    p.curve(44, 2, 62, 28, 11, 'deepslate_tiles', 'deepslate_tile_slab', 'bricks', lambda d: d + 1)
    p.flight(41, 9, 0, 5, 'north')
    p.flight(17, 39, 0, 5, 'north')
    for (x, z), ch in up.cells.items():
        p.set(x, 10, z, 'light_gray_concrete')
        if any((x + dx, z + dz) not in up.cells for dx in (-1, 0, 1) for dz in (-1, 0, 1)) and x < 45:
            p.set(x, 11, z, 'bricks')
            p.slab(x, 12, z, 'stone_brick_slab') if (x + z) % 4 else p.set(x, 12, z, 'stone_bricks')
    for x, z, side in g.piers:
        dx, dz = STEP[side]
        if not (z in range(40, 43)):
            for y in range(0, 10):
                p.set(x + dx, y, z + dz, 'stone_bricks' if y < 2 else 'bricks')
            p.slab(x + dx, 10, z + dz, 'stone_brick_slab')
            p.mask.add((x + dx, z + dz))
    for k, y in enumerate(range(11, 16)):
        for x in range(6 + k, 17 - k):
            p.set(x, y, 41, 'white_concrete' if x in (6 + k, 16 - k) or y == 15 else 'bricks')
    for x in (10, 11, 12):
        for y in (11, 12, 13):
            p.set(x, y, 41, 'black_concrete' if (x, y) in ((11, 12), (11, 13), (12, 12)) else 'smooth_quartz')
    for x in range(7, 16):
        for z in range(42, 46):
            p.set(x, 0, z, 'stone_bricks')
            p.set(x, 5, z, 'white_concrete') if z in (42, 45) or x in (7, 15) else p.slab(x, 5, z, 'smooth_stone_slab')
    for x in (7, 9, 13, 15):
        for y in range(1, 5):
            p.set(x, y, 45, 'quartz_pillar', axis='y')
        p.mask.add((x, 45))
    p.court(22, 23, 44, 43, 'z')
    p.soil(lambda x, z: 'road' if 46 <= x <= 62 and z >= 33 or 24 <= x <= 46 and z >= 47 else 'light_gray_concrete' if 8 <= x <= 14 and 46 <= z <= 50 or 8 <= x <= 24 and 48 <= z <= 50 else
           'gray_concrete' if 20 <= x <= 46 and 18 <= z <= 45 or 46 <= x <= 62 and 28 <= z <= 33 else None)
    for x in (47, 51, 55, 59):
        for z in range(38, 49):
            p.set(x, 0, z, 'yellow_concrete')
    p.fit(['lesson', 'shelter', 'lab', 'siege', 'circle', 'computers'])
    p.collapse(28, 10.5, 6, 4.2, 2.6, 4, floor=5)
    p.collapse(7, 10.5, 22, 3, 2.2, 3, floor=5)
    p.park('school_bus', 49, 38, 'north')
    p.park('school_bus', 53, 39, 'north')
    p.park('school_bus_burnt', 61, 51, 'west') or p.park('school_bus_burnt', 57, 38, 'north')
    p.park('police_car', 33, 49, 'south')
    p.park('sedan_crashed', 41, 49, 'east')
    p.park('military_truck', 54, 52, 'west')
    p.relief_yard(50, 29)
    p.mount('sign_field_hospital', 49, 5, 28, 'south')
    for z in (27, 30, 33, 36, 39):
        p.prop('wooden_bench', 21, z, 'east')
    for y in range(1, 11):
        p.set(19, y, 46, 'iron_bars')
    p.set(19, 0, 46, 'stone_bricks')
    for dx in range(1, 4):
        for y in (8, 9):
            p.set(19 + dx, y, 46, 'red_wool' if y == 9 else 'white_wool')
    for name_, x, z in (('backpack', 34, 30), ('backpack', 26, 40), ('corpse_legless', 31, 36), ('corpse_bitten', 12, 49), ('traffic_cone', 29, 52), ('traffic_cone', 35, 52), ('suitcase', 10, 47), ('concrete_barrier', 31, 53),
                        ('concrete_barrier', 32, 53), ('sandbag', 28, 53), ('sandbag', 36, 53), ('dead_fox_torn', 44, 46)):
        p.prop(name_, x, z)
    for x, z in ((23, 46), (40, 46)):
        p.prop('street_lamp', x, z, 'south')
    for x, z, h in ((4, 48, 5), (20, 51, 5), (2, 52, 4), (23, 20, 5), (42, 20, 5), (8, 53, 5)):
        p.tree(x, z, h)
    p.railing(lambda x, z: z == SZ - 1 and 26 <= x <= 37, lambda x, z: x == 0 and 22 <= z <= 27 or z == 0 and 50 <= x <= 54, 'bricks')
    for x in (25, 38):
        for y in range(1, 5):
            p.set(x, y, SZ - 1, 'bricks')
        p.slab(x, 5, SZ - 1, 'stone_brick_slab')
    p.prop('ac_unit', 30, 14, 'south', y=11)
    p.prop('ac_unit', 10, 14, 'south', y=11)
    p.prop('ac_unit', 10, 29, 'south', y=11)
    p.wear({'bricks': ['granite', 'mossy_cobblestone', 'terracotta']}, 0.025)
    p.shatter(0.35)
    p.ivy(0.03, test=lambda x, y, z: y <= 9)
    p.webs(0.04)
    p.meadow(0.35)
    p.entry = (31, 1, 51)
    return p


def modern_school(name, seed):
    p = Campus(name, seed)
    paint = ['yellow_terracotta', 'white_concrete', 'cyan_terracotta', 'orange_terracotta']

    def ext(x, dy, z):
        if dy == 0:
            return 'gray_concrete'
        return paint[(x // 4) % 4] if dy == 1 and z == 45 else 'light_gray_concrete' if dy == 4 else 'white_concrete'
    g, up = Draft(), Draft()
    for ch, x0, x1 in (('M', 4, 13), ('P', 15, 22), ('L', 24, 33), ('R', 35, 42), ('R', 44, 50)):
        g.room(ch, x0, 37, x1, 44)
    for ch, x0, x1 in (('B', 4, 13), ('R', 15, 22), ('L', 24, 33), ('R', 35, 42), ('T', 44, 50)):
        up.room(ch, x0, 37, x1, 44)
    for d in (g, up):
        d.room('C', 4, 32, 45, 35).room('H', 47, 32, 50, 35).put('D', 46, 33)
        d.put('D', 8, 36).put('D', 18, 36).put('D', 38, 36).put('D', 45, 36)
    g.room('K', 4, 24, 17, 30).put('O', 10, 31, 12, 31).put('O', 7, 23, 9, 23).put('D', 18, 27).put('L', 24, 36, 33, 36).put('O', 27, 45, 30, 45).put('O', 28, 31, 29, 31)
    up.put('L', 24, 36, 33, 36).put('_', 24, 38, 33, 44).put('=', 26, 37, 33, 37)
    g.glaze(lambda x, z: z == 23 or z == 31 and x <= 18, tall='LC')
    up.glaze(tall='L')
    for x in range(25, 33):
        up.put('!' if x % 4 else '#', x, 45)
    floors = {'C': 'polished_andesite', 'R': 'birch_planks', 'H': 'polished_diorite', 'K': 'white_concrete', 'M': 'polished_diorite', 'L': 'polished_andesite', 'B': 'spruce_planks', 'P': 'oak_planks', 'T': 'oak_planks'}
    p.raise_up(0, 5, g, ext, inner='white_concrete', floor='polished_andesite', floors=floors, front='dark_oak_door', door='birch_door')
    for x in range(3, 19):
        for z in range(24, 32):
            p.set(x, 5, z, 'light_gray_concrete')
            if x in (3, 18):
                p.slab(x, 6, z, 'smooth_stone_slab')
    gym = Draft().room('G', 4, 4, 22, 22).put('O', 7, 23, 9, 23).put('O', 23, 12, 23, 14)
    gext = lambda x, dy, z: 'gray_concrete' if dy <= 1 else 'orange_terracotta' if dy in (5, 6) else 'white_concrete'
    p.raise_up(0, 11, gym, gext, inner='white_concrete', floor='oak_planks', floors={'G': 'oak_planks'})
    p.raise_up(5, 5, up, ext, inner='white_concrete', floor='polished_andesite', floors=floors, door='birch_door', rail='iron_bars')
    gym_walls(p, (3, 3, 23, 23), gext, 'light_gray_concrete')
    p.curve(2, 2, 24, 24, 11, 'cyan_terracotta', 'smooth_stone_slab', 'white_concrete', lambda d: max(1, round(10 * math.sqrt(max(0.0, 1 - ((11 - d) / 12) ** 2)))))
    p.flight(24, 42, 0, 5, 'north')
    for (x, z) in up.cells:
        p.set(x, 10, z, 'light_gray_concrete')
    for x in range(2, 53):
        for z in range(30, 47):
            if (x, z) not in up.cells:
                p.slab(x, 10, z, 'smooth_stone_slab', 'top')
            elif x in (3, 51) or z in (31, 45):
                p.set(x, 11, z, 'white_concrete')
    for x, z, side in g.piers:
        if side == 'south' and not 24 <= x <= 33:
            for y in range(0, 10):
                p.set(x, y, z + 1, 'light_gray_concrete')
            p.mask.add((x, z + 1))
    for x in range(23, 35):
        for y in range(11, 14):
            p.set(x, y, 45, 'orange_terracotta' if y < 13 else 'white_concrete')
            for z in range(40, 45):
                if y == 13 or x in (23, 34):
                    p.set(x, y, z, 'light_gray_concrete' if y == 13 else 'white_concrete')
                elif y == 11:
                    p.set(x, y, z, None)
            if y < 13:
                p.set(x, y, 39, 'white_concrete')
        p.set(x, 13, 39, 'light_gray_concrete')
    for x in range(24, 34):
        for z in range(46, 49):
            p.set(x, 0, z, 'smooth_stone')
            p.slab(x, 5, z, 'smooth_stone_slab', 'bottom')
    for x in (24, 33):
        for y in range(1, 5):
            p.set(x, y, 48, 'orange_terracotta')
        p.mask.add((x, 48))
    p.court(27, 7, 51, 25, 'x')
    p.soil(lambda x, z: 'road' if z >= 49 and 1 <= x or 54 <= x <= 62 and z >= 22 else 'light_gray_concrete' if 24 <= x <= 33 and z >= 46 or 1 <= x <= 53 and 47 <= z <= 48 else
           'gray_concrete' if 20 <= x <= 53 and 4 <= z <= 30 else None)
    for x in range(2, 62):
        if x % 3:
            p.set(x, 0, 52, 'yellow_concrete')
    for z in range(24, 46, 4):
        for x in range(58, 63):
            p.set(x, 0, z, 'white_concrete')
    p.fit(['lesson', 'lab', 'circle', 'computers'])
    p.collapse(39, 10.5, 41, 3.4, 2.6, 3.4, floor=5)
    p.park('school_bus', 5, 50, 'west')
    p.park('school_bus', 48, 50, 'west')
    p.park('school_bus_burnt', 34, 53, 'west')
    p.park('ambulance', 55, 24, 'north')
    p.park('military_jeep', 59, 25, 'west')
    p.park('sedan_burnt', 59, 34, 'west')
    p.park('hatchback_overgrown', 59, 42, 'west')
    p.relief_yard(40, 1)
    p.prop('sandbag', 25, 12, 'east')
    p.prop('sandbag', 25, 14, 'east')
    p.prop('portable_floodlight', 25, 16, 'east')
    p.mount('sign_field_hospital', 24, 5, 13, 'east')
    for x in range(30, 50, 4):
        p.prop('wooden_bench', x, 27, 'north')
    for name_, x, z in (('backpack', 36, 12), ('backpack', 45, 22), ('corpse_legless', 40, 17), ('corpse_bitten', 27, 49), ('suitcase', 31, 48), ('duffel_bag', 26, 47), ('traffic_cone', 20, 50), ('traffic_cone', 22, 53), ('dead_fox_torn', 22, 28)):
        p.prop(name_, x, z)
    for x, z in ((18, 48), (40, 48), (53, 28)):
        p.prop('street_lamp', x, z, 'south')
    for x, z, h in ((7, 47, 4), (13, 47, 4), (45, 47, 4), (57, 5, 6), (58, 14, 5), (22, 29, 5), (26, 4, 5)):
        if p.get(x, 1, z) is None:
            p.tree(x, z, h, leaves=p.R.choice(['birch_leaves', 'oak_leaves']))
    for x in range(55, 62):
        for y in (1, 2, 3):
            if x in (55, 61):
                p.set(x, y, 18, 'spruce_fence')
            elif x in (57, 59) and y > 1:
                p.set(x, y, 18, 'chain', axis='y', waterlogged='false')
        p.set(x, 4, 18, 'stripped_spruce_log', axis='x')
        if x in (57, 59):
            p.slab(x, 1, 18, 'spruce_slab', 'top')
    p.mod('statue', 29, 1, 40, 'south')
    p.railing(lambda x, z: z == SZ - 1 and 24 <= x <= 37, lambda x, z: x == SX - 1 and 8 <= z <= 13 or z == 0 and 28 <= x <= 32, 'light_gray_concrete')
    p.prop('ac_unit', 10, 34, 'south', y=11)
    p.prop('ac_unit', 44, 34, 'south', y=11)
    p.prop('ac_unit', 12, 27, 'south', y=6)
    p.wear({'white_concrete': ['light_gray_concrete', 'diorite', 'deadmeridian:concrete_panel_stained']}, 0.02)
    p.shatter(0.3)
    p.ivy(0.025, test=lambda x, y, z: y <= 9)
    p.webs(0.04)
    p.meadow(0.35)
    p.entry = (30, 1, 49)
    return p


def build_all():
    elements = []
    os.makedirs(PREV, exist_ok=True)
    for name, fn, seed in (('school', brick_school, 8500), ('school_1', modern_school, 8511)):
        p = fn(name, seed)
        report = p.deliver()
        c = report.pop('count')
        print(name, report, 'yatak', p.beds)
        print('   ', {k: c[k] for k in ('school_bus', 'school_bus_burnt', 'basketball_hoop', 'school_desk', 'locker', 'chalkboard', 'military_cot', 'field_bed', 'stretcher', 'iv_stand', 'privacy_screen', 'medical_crate', 'medical_cart', 'lab_bench', 'computer_monitor', 'notice_board', 'ceiling_lamp', 'flickering_lamp', 'camp_tent_olive', 'sign_field_hospital', 'toilet', 'vending_machine', 'military_truck', 'ambulance')})
        elements.append({'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:' + name, 'processors': 'minecraft:empty', 'projection': 'rigid'}})
        p.render(os.path.join(PREV, name + '_a.png'), yaw=-30, pitch=32, scale=13, size=(800, 800))
        p.render(os.path.join(PREV, name + '_b.png'), yaw=150, pitch=32, scale=13, size=(800, 800))
        for tag, lo, hi in (('_in0', 0, 3), ('_in1', 5, 8)):
            s = Struct(SX, SY, SZ)
            s.blocks = {(k[0], k[1] - lo, k[2]): b for k, b in p.blocks.items() if lo <= k[1] <= hi}
            s.render(os.path.join(PREV, name + tag + '.png'), yaw=0, pitch=68, scale=24, size=(1600, 1500))
    json.dump({'fallback': 'minecraft:empty', 'elements': elements}, open(os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/school/start.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_all()
