import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from arch import Site
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full
from school2 import Campus, Draft

M = 'deadmeridian:'
LOOT, ARMS = M + 'chests/prison', M + 'chests/prison_armory'
COLORS.update({M + 'prison_bus': (220, 216, 200), M + 'bunk_bed': (110, 116, 120), M + 'steel_toilet': (190, 194, 196), M + 'searchlight': (60, 64, 60), M + 'barbed_wire': (120, 110, 100), 'iron_door': (200, 200, 200), 'water': (60, 110, 120),
               'smooth_quartz': (236, 230, 224), M + 'corpse_inmate': (220, 110, 40), 'cyan_terracotta': (86, 91, 91), 'mud_bricks': (137, 103, 79), 'granite': (149, 103, 86)})


class Jail(Campus):
    def __init__(self, name, sx, sy, sz, seed):
        Site.__init__(self, name, sx, sy, sz, seed)
        self.loot = LOOT
        self.mask, self.outer, self.windows, self.boards, self.chests, self.climb = set(), [], [], [], 0, []

    def fix_doors(self):
        for pos, (n, pr) in list(self.blocks.items()):
            if n == 'iron_door':
                self.blocks[pos] = (n, dict(pr, open='true'))
        return 'hucre kapilari demir ve acik'

    def stash(self, room, table):
        return super().stash(room, LOOT if table.endswith('school') else table)

    def floor_fill(self, paved):
        sx, _, sz = self.size
        for x in range(sx):
            for z in range(sz):
                if self.get(x, 0, z) is None:
                    v, b = self.n(x, z, 4, 5), paved(x, z)
                    if b:
                        self.set(x, 0, z, 'gravel' if v > 0.85 else b)
                    else:
                        self.set(x, 0, z, 'gravel' if v > 0.7 else 'packed_mud' if v > 0.5 else 'tuff' if v < 0.16 else 'light_gray_concrete')

    def ring_wall(self, box, gate, block, trim, breach, h=6):
        x0, z0, x1, z1 = box
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x not in (x0, x1) and z not in (z0, z1) or gate(x, z):
                    continue
                top = h if not breach(x, z) else self.R.randint(1, 2)
                for y in range(0, top + 1):
                    if y == 0 or self.get(x, y, z) is None:
                        self.set(x, y, z, trim if y in (0, 1, h) else block)
                self.mask.add((x, z))
                if top == h:
                    self.mod('barbed_wire', x, h + 1, z, 'north')

    def tower(self, x0, z0, door, block, trim, lit=True):
        x1, z1 = x0 + 4, z0 + 4
        cx, cz = x0 + 2, z0 + 2
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                corner = x in (x0, x1) and z in (z0, z1)
                self.mask.add((x, z))
                for y in range(0, 14):
                    self.set(x, y, z, None)
                self.set(x, 0, z, 'smooth_stone')
                for y in range(1, 9):
                    if edge:
                        self.set(x, y, z, trim if corner or y == 1 else block)
                self.set(x, 8, z, 'smooth_stone')
                if edge:
                    self.set(x, 9, z, trim)
                    for y in (10, 11):
                        if corner:
                            self.set(x, y, z, trim)
                        elif self.chance(0.75):
                            self.set(x, y, z, 'glass_pane')
                            self.windows.append((x, y, z, 'north', '%'))
                self.set(x, 12, z, trim)
                if edge:
                    self.slab(x, 13, z, 'smooth_stone_slab')
        dx, dz = STEP[door]
        bx, bz = cx - dx, cz - dz
        for y in range(1, 9):
            self.set(bx, y, bz, 'ladder', facing=door, waterlogged='false')
        for y in (1, 2):
            self.set(cx + 2 * dx, y, cz + 2 * dz, None)
        sx, sz = cx + dz, cz + dx
        self.mod('searchlight', sx, 9, sz, door, lit='true' if lit else 'false')
        self.mod('corpse_guard', cx, 9, cz, 'north')
        self.mod('flickering_lamp', cx, 11, cz, 'north', lit='true')

    def pool(self, x0, z0, x1, z1):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                rim = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                self.mask.add((x, z))
                if rim:
                    self.set(x, 0, z, 'smooth_stone')
                    edge = (x in (x0 - 1, x1 + 1)) != (z in (z0 - 1, z1 + 1))
                    f = 'south' if z == z0 - 1 else 'north' if z == z1 + 1 else 'east' if x == x0 - 1 else 'west'
                    if edge:
                        self.stairs(x, 1, z, f, 'smooth_quartz_stairs')
                    else:
                        self.set(x, 1, z, 'smooth_quartz')
                elif x in (x0, x1) or z in (z0, z1):
                    self.set(x, 0, z, 'smooth_stone')
                    self.set(x, 1, z, 'smooth_quartz')
                else:
                    self.set(x, 0, z, 'cyan_concrete' if (x - x0) % 4 == 0 else 'light_blue_concrete')
                    self.set(x, 1, z, 'water', level='0')
        for x, z in ((x0, (z0 + z1) // 2), (x1, (z0 + z1) // 2)):
            self.set(x, 2, z, 'iron_bars')
        for _ in range(7):
            x, z = self.R.randint(x0 + 1, x1 - 1), self.R.randint(z0 + 1, z1 - 1)
            self.set(x, 2, z, 'lily_pad')

    def cell(self, room, style):
        y = room.y
        slots = self.lines(room, 2, False)
        for cells, f, d in slots:
            if self.fits(room, cells) and not any(c in room.clear for c in cells):
                self.cot('bunk_bed', cells[0][0], y + 1, cells[0][1], d)
                self.keep |= {(x, y + 1, z) for x, z in cells}
                self.no_furniture |= set(cells)
                break
        self.run(room, ['steel_toilet']) or self.run(room, ['steel_toilet'], False)
        if style == 'tally':
            self.hang(room, 'tally_marks', 2)
        elif style == 'dead':
            for x, z, f in self.ring(room, solid_back=True):
                if self.multi(room, 'corpse_inmate', x, z, f):
                    break
            self.litter(room, ['blood_pool'], 2)
        elif style == 'wild':
            for x, z in sorted(room.cells):
                if self.get(x, y + 1, z) is None and self.chance(0.6):
                    self.set(x, y + 1, z, 'moss_carpet')
        elif style == 'books':
            self.run(room, ['bookcase'])
            self.run(room, ['stool'], False)
        self.litter(room, ['scattered_papers', 'debris', 'dead_leaves'], 1)

    def fronts(self, y, cells, doors):
        for x, z in cells:
            if (x, z) in doors:
                for dy in (1, 2):
                    n, pr = self.blocks[(x, y + dy, z)]
                    self.blocks[(x, y + dy, z)] = ('iron_door', dict(pr, open='true'))
            else:
                for dy in (1, 2, 3):
                    self.set(x, y + dy, z, 'iron_bars')

    def r_V(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        along = x1 - x0 >= z1 - z0
        a0, a1 = (x0, x1) if along else (z0, z1)
        mid = (z0 + z1) // 2 if along else (x0 + x1) // 2
        for a in range(a0, a1 - 1):
            x, z = (a, mid) if along else (mid, a)
            if (x, z) in room.clear:
                continue
            self.set(x, room.y + 1, z, 'smooth_quartz')
            self.set(x, room.y + 2, z, 'glass_pane')
            self.set(x, room.y + 3, z, 'glass_pane')
            self.no_furniture.add((x, z))
            if a % 2 == 0:
                for s, f in ((-1, 'south' if along else 'east'), (1, 'north' if along else 'west')):
                    c = (x, z + s) if along else (x + s, z)
                    self.one(room, 'stool', c[0], c[1], f)
        self.hang(room, 'notice_board')
        self.litter(room, ['scattered_papers', 'blood_pool'], 4)

    def r_L(self, room):
        self.run(room, ['metal_bench', 'metal_bench', 'metal_bench'], False)
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        if self.fits(room, [(cx + i, cz) for i in range(3)]):
            for i in range(3):
                self.item(room, 'metal_table', cx + i, cz)
            self.top(room, ['computer_monitor'], cx, cz, 'south')
        self.hang(room, 'security_camera', 1, 3)
        self.hang(room, 'notice_board')
        self.some(room, ['trash_bin', 'potted_dead_bush'], 2, False)
        self.litter(room, ['scattered_papers', 'shell_casings', 'blood_pool'], 5)

    def r_G(self, room):
        self.study(room)
        self.run(room, ['locker', 'locker'])
        self.some(room, ['filing_cabinet', 'trash_bin'], 2)
        self.hang(room, 'security_camera', 1, 3)

    def r_K(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 1, x1):
            if self.fits(room, [(x, z0)]):
                self.item(room, 'metal_table', x, z0)
                self.item(room, 'computer_monitor', x, z0, 'south', dy=2, lit='true' if self.chance(0.35) else 'false')
                if x % 2:
                    self.one(room, 'office_chair', x, z0 + 1, 'north')
        self.run(room, ['server_rack', 'server_rack']) or self.run(room, ['server_rack'])
        self.run(room, ['control_panel'], False)
        self.hang(room, 'security_camera', 1, 3)
        self.litter(room, ['scattered_papers', 'blood_pool'], 3)

    def r_W(self, room):
        self.arms = getattr(self, 'arms', 0)
        keep, self.loot = self.loot, ARMS
        while self.arms < self.arms_want and (self.run(room, ['chest']) or self.run(room, ['chest'], False)):
            self.arms += 1
        self.loot = keep
        self.run(room, ['locker', 'locker'])
        self.hang(room, 'blood_writing_do_not_open')
        self.litter(room, ['shell_casings', 'shell_casings', 'blood_pool'], 4)

    def r_P(self, room):
        self.principal(room)

    def r_T(self, room):
        self.staff(room)

    def r_M(self, room):
        self.canteen(room)

    def r_I(self, room):
        self.infirmary(room)

    def r_s(self, room):
        self.store(room)

    def r_H(self, room):
        for _ in range(3):
            self.run(room, ['steel_toilet'])
        self.run(room, ['kitchen_sink', 'kitchen_sink']) or self.run(room, ['kitchen_sink'])
        self.run(room, ['locker', 'locker'])
        self.litter(room, ['blood_pool', 'debris'], 3)

    def r_B(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        for x in range(x0 + 2, x1 - 1, 6):
            for z in range(z0 + 3, z1 - 2):
                if room.y == 0 and self.fits(room, [(x, z), (x + 1, z), (x - 1, z)]) and self.chance(0.4):
                    self.item(room, 'metal_table', x, z)
                    self.item(room, 'metal_bench', x - 1, z, 'east')
                    self.item(room, 'metal_bench', x + 1, z, 'west')
        self.hang(room, 'security_camera', 2, 3)
        self.litter(room, ['scattered_papers', 'debris', 'blood_pool', 'dead_leaves', 'shell_casings'], 22 if room.y == 0 else 9)

    def r_C(self, room):
        self.hang(room, 'notice_board')
        self.run(room, ['metal_bench', 'metal_bench'], False)
        self.litter(room, ['scattered_papers', 'blood_pool', 'debris'], 5)

    def fit(self):
        styles = ['plain', 'tally', 'dead', 'plain', 'wild', 'books', 'tally', 'plain']
        k = 0
        for room in self.rooms:
            if room.kind == 'c':
                self.cell(room, styles[(k * 5 + room.y) % 8])
                k += 1
            else:
                fn = getattr(self, 'r_' + room.kind, None)
                if fn:
                    fn(room)
            self.lights(room, step=4 if room.kind in 'BC' else 5) if room.kind != 'c' or k % 3 == 0 else None

    def trim(self, limit):
        mine = sorted(k for k, d in self.nbt.items() if self.get(*k) == 'chest' and d['LootTable'] != ARMS)
        self.R.shuffle(mine)
        for k in mine[limit:]:
            if self.nbt[k]['LootTable'] == LOOT:
                self.set(*k, None)
                self.nbt.pop(k)

    def deck(self, cells, y, block, trim, slab='smooth_stone_slab'):
        for x, z in cells:
            self.set(x, y, z, block)
            if any((x + dx, z + dz) not in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                self.set(x, y + 1, z, trim)
                self.slab(x, y + 2, z, slab)

    def out(self, name, x, z, f='north'):
        return self.prop(name, x, z, f)


def slits(p, cells):
    for x, y, z, side, ch in list(p.windows):
        if ch == '-' and (x, z) in cells:
            p.set(x, y, z, 'iron_bars')


def big(name, seed):
    p = Jail(name, 60, 24, 50, seed)
    p.arms_want = 3
    ext = lambda x, dy, z: 'gray_concrete' if dy == 0 or x % 5 == 2 and z in (3, 21) else 'light_gray_concrete'
    cols = [(8 + 5 * i, 11 + 5 * i) for i in range(8)]
    for lv in range(3):
        y = lv * 5
        d = Draft().room('B', 8, 8, 51, 16)
        doors, front = set(), []
        for i, (a, b) in enumerate(cols):
            if lv == 0 and i == 4:
                continue
            for z0, z1, fz in ((4, 6, 7), (18, 20, 17)):
                d.room('c', a, z0, b, z1)
                for x in range(a, b + 1):
                    front.append((x, fz))
                d.put('D', a + 1 + (i + lv) % 2, fz)
                doors.add((a + 1 + (i + lv) % 2, fz))
        d.room('G' if lv == 0 else 's', 48, 4, 51, 6).put('D', 49, 7)
        d.room('H' if lv == 0 else 'T' if lv == 1 else 'G', 48, 18, 51, 20).put('D', 49, 17)
        if lv == 0:
            for x in range(28, 32):
                for z in (4, 5, 6, 18, 19, 20):
                    d.cells[(x, z)] = 'B'
                for z in (7, 17):
                    d.cells[(x, z)] = 'B'
            for x in (27, 32):
                for z in (4, 5, 6, 7, 17, 18, 19, 20):
                    d.cells[(x, z)] = '#'
            for x in range(27, 33):
                d.cells.setdefault((x, 3), '#')
                d.cells.setdefault((x, 21), '#')
            d.put('O', 29, 21, 30, 21)
        if lv:
            lo, hi = (18, 42) if lv == 1 else (9, 46)
            d.put('_', lo, 11, hi, 13)
            for x in range(lo - 1 if lv == 1 else lo, hi + 2):
                for z in (10, 14):
                    d.put('=', x, z)
            for z in (11, 12, 13):
                if lv == 1:
                    d.put('=', lo - 1, z)
                else:
                    d.put('=', hi + 1, z)
        d.glaze(private='c')
        p.raise_up(y, 5, d, ext, inner='light_gray_concrete', floor='smooth_stone', floors={'c': 'polished_andesite', 'B': 'smooth_stone'}, door='iron_door', front='iron_door', rail='iron_bars')
        p.fronts(y, front, doors)
        slits(p, set(d.cells))
        block = dict(d.cells)
    p.flight(38, 11, 0, 5, 'east', width=3, tread='stone_brick_stairs', deck='smooth_stone')
    p.flight(13, 11, 5, 5, 'west', width=3, tread='stone_brick_stairs', deck='smooth_stone')
    p.deck(set(block), 15, 'gray_concrete', 'light_gray_concrete')
    for x in range(12, 48, 6):
        for dx in (0, 1):
            for z in (11, 12, 13):
                p.set(x + dx, 15, z, 'glass')
    adm = lambda x, dy, z: 'gray_concrete' if dy in (0, 1) else 'cyan_terracotta' if dy == 4 else 'white_concrete'
    g = Draft().room('C', 5, 37, 23, 39).room('s', 5, 32, 9, 35).room('W', 11, 32, 15, 35).room('G', 17, 32, 23, 35).room('V', 5, 41, 14, 45).room('L', 16, 41, 23, 45)
    g.put('D', 7, 36).put('D', 14, 36).put('D', 20, 36).put('D', 13, 40).put('O', 18, 40, 20, 40).put('O', 24, 43, 24, 44).put('O', 24, 38)
    g.cells = {(x + 2, z): ch for (x, z), ch in g.cells.items()}
    g.glaze(lambda x, z: x < 19 and z == 31)
    fl = {'P': 'spruce_planks', 'T': 'spruce_planks', 'L': 'polished_andesite', 'C': 'smooth_stone', 'H': 'polished_diorite', 'I': 'white_concrete'}
    p.raise_up(0, 5, g, adm, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    u = Draft().room('C', 5, 37, 23, 39).room('P', 5, 32, 11, 35).room('K', 13, 32, 23, 35).room('T', 5, 41, 14, 45).room('P', 16, 41, 23, 45)
    u.put('D', 6, 36).put('D', 18, 36).put('D', 13, 40).put('D', 19, 40).put('_', 8, 37, 12, 38)
    u.cells = {(x + 2, z): ch for (x, z), ch in u.cells.items()}
    u.glaze()
    p.raise_up(5, 5, u, adm, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    p.flight(14, 37, 0, 5, 'west', width=2, tread='stone_brick_stairs', deck='smooth_stone')
    p.deck(set(u.cells), 10, 'gray_concrete', 'white_concrete')
    m = Draft().room('M', 39, 26, 52, 34).room('I', 39, 36, 46, 45).room('H', 48, 36, 52, 40).room('s', 48, 42, 52, 45)
    m.put('O', 38, 30, 38, 31).put('O', 38, 41).put('D', 42, 35).put('D', 47, 38).put('D', 47, 44)
    m.glaze()
    p.raise_up(0, 5, m, adm, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    p.deck(set(m.cells), 5, 'gray_concrete', 'white_concrete')
    p.pool(5, 24, 20, 29)
    p.floor_fill(lambda x, z: 'gray_concrete' if 27 <= x <= 37 and z >= 30 else 'light_gray_concrete' if 23 <= x <= 37 and 22 <= z <= 30 else None)
    for x in range(24, 37):
        for z in (23, 29):
            p.set(x, 0, z, 'white_concrete')
    for z in range(23, 30):
        for x in (24, 36):
            p.set(x, 0, z, 'white_concrete')
    for z in range(33, 48, 4):
        for k in (0, 1):
            p.set(31, 0, z + k, 'yellow_concrete')
    p.ring_wall((1, 1, 58, 48), lambda x, z: z == 48 and 28 <= x <= 33, 'light_gray_concrete', 'gray_concrete', lambda x, z: x == 58 and 20 <= z <= 23)
    for x in (27, 34):
        for y in range(1, 9):
            p.set(x, y, 48, 'gray_concrete' if y % 3 else 'yellow_concrete')
    for x in range(28, 34):
        p.set(x, 7, 48, 'gray_concrete')
        p.set(x, 8, 48, 'iron_bars')
    for x, z, f in ((1, 1, 'south'), (54, 1, 'south'), (1, 44, 'north'), (54, 44, 'north')):
        p.tower(x, z, f, 'light_gray_concrete', 'gray_concrete', p.chance(0.7))
    p.fit()
    p.trim(9)
    p.collapse(43, 15, 20, 4.5, 3.4, 3, floor=10)
    p.collapse(13, 15, 5, 3, 2.6, 2.6, floor=10)
    p.park('prison_bus', 34, 35, 'north')
    p.park('police_car', 29, 40, 'north')
    p.mod('basketball_hoop', 30, 1, 23, 'south')
    for n, x, z, f in (('metal_bench', 25, 26, 'east'), ('metal_bench', 25, 27, 'east'), ('corpse_legless', 28, 33, 'north'), ('corpse_bitten', 33, 27, 'north'), ('concrete_barrier', 29, 46, 'south'), ('concrete_barrier', 30, 46, 'south'),
                       ('sandbag', 28, 46, 'south'), ('traffic_cone', 33, 46, 'north'), ('spiked_barrel', 32, 33, 'north'), ('trash_bin', 37, 33, 'west'), ('wheelbarrow', 50, 23, 'north'), ('oil_drum', 54, 23, 'north'), ('duffel_bag', 29, 31, 'north')):
        p.out(n, x, z, f)
    p.entry = (31, 1, 44)
    return p


def small(name, seed):
    p = Jail(name, 46, 22, 40, seed)
    p.arms_want = 2
    ext = lambda x, dy, z: 'stone_bricks' if dy in (0, 1) else 'smooth_stone' if dy == 4 else 'bricks'
    rows = [(4 + 5 * i, 7 + 5 * i) for i in range(4)]
    for lv in (0, 1):
        y = lv * 5
        d = Draft().room('B', 8, 4, 10, 23)
        d.room('B', 4, 24, 14, 28)
        for x in (4, 5, 6, 7, 11, 12, 13, 14):
            d.put('#', x, 23)
        doors, front = set(), []
        for i, (a, b) in enumerate(rows):
            if i == 3:
                b = 22
            for x0, x1, fx in ((4, 6, 7), (12, 14, 11)):
                d.room('c', x0, a, x1, b)
                for z in range(a, b + 1):
                    front.append((fx, z))
                dz = a + 1 + (i + lv) % 2
                d.put('D', fx, dz)
                doors.add((fx, dz))
        for x in range(8, 11):
            d.put('B', x, 23)
        if lv == 0:
            d.put('O', 15, 25, 15, 26)
        else:
            d.put('_', 9, 27, 13, 28)
        d.glaze(private='c')
        p.raise_up(y, 5, d, ext, inner='stone_bricks', floor='smooth_stone', floors={'c': 'cobblestone'}, door='iron_door', front='iron_door', rail='iron_bars')
        p.fronts(y, front, doors)
        slits(p, set(d.cells))
        block = dict(d.cells)
    p.flight(13, 27, 0, 5, 'west', width=2, tread='stone_brick_stairs', deck='stone_bricks')
    p.deck(set(block), 10, 'stone_bricks', 'bricks', 'stone_brick_slab')
    fl = {'P': 'spruce_planks', 'T': 'spruce_planks', 'L': 'polished_andesite', 'C': 'smooth_stone', 'I': 'white_concrete'}
    g = Draft().room('C', 33, 23, 35, 35).room('L', 27, 30, 31, 35).room('V', 27, 23, 31, 28).room('G', 37, 31, 41, 35).room('K', 37, 27, 41, 29).room('W', 37, 23, 41, 25)
    g.put('O', 26, 32, 26, 33).put('O', 32, 35).put('D', 32, 26).put('D', 36, 33).put('D', 36, 28).put('D', 36, 24)
    g.glaze(lambda x, z: z in range(22, 27) and x > 35)
    p.raise_up(0, 5, g, ext, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    u = Draft().room('C', 33, 23, 35, 35).room('P', 27, 30, 31, 35).room('T', 27, 23, 31, 28).room('s', 37, 30, 41, 35).room('G', 37, 23, 41, 28)
    u.put('D', 32, 35).put('D', 32, 26).put('D', 36, 33).put('D', 36, 26).put('_', 33, 30, 34, 34)
    u.glaze()
    p.raise_up(5, 5, u, ext, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    p.flight(33, 34, 0, 5, 'north', width=2, tread='stone_brick_stairs', deck='stone_bricks')
    p.gable([(26, 22, 42, 36, 'z')], 10, 'deepslate_tile_stairs', 'deepslate_tile_slab', 'deepslate_tiles', 'bricks')
    for x, z in u.cells:
        p.set(x, 10, z, 'smooth_stone') if p.get(x, 10, z) is None else None
    m = Draft().room('M', 20, 4, 29, 12).room('I', 31, 4, 36, 12)
    m.put('O', 24, 13, 25, 13).put('D', 30, 8)
    m.glaze()
    p.raise_up(0, 5, m, ext, inner='white_concrete', floor='smooth_stone', floors=fl, door='spruce_door', front='spruce_door')
    p.deck(set(m.cells), 5, 'stone_bricks', 'bricks', 'stone_brick_slab')
    p.pool(29, 15, 39, 19)
    p.floor_fill(lambda x, z: 'gray_concrete' if 17 <= x <= 25 and z >= 28 else 'light_gray_concrete' if 17 <= x <= 26 and 14 <= z <= 28 else None)
    for x in range(18, 26):
        for z in (15, 27):
            p.set(x, 0, z, 'white_concrete')
    for z in range(15, 28):
        for x in (18, 25):
            p.set(x, 0, z, 'white_concrete')
    p.ring_wall((1, 1, 44, 38), lambda x, z: z == 38 and 21 <= x <= 24, 'bricks', 'stone_bricks', lambda x, z: x == 1 and 31 <= z <= 33, h=5)
    for x in (20, 25):
        for y in range(1, 8):
            p.set(x, y, 38, 'stone_bricks')
    for x in range(20, 26):
        p.set(x, 7, 38, 'stone_bricks')
    for x, z, f in ((40, 1, 'south'), (1, 34, 'north')):
        p.tower(x, z, f, 'bricks', 'stone_bricks', p.chance(0.7))
    p.fit()
    p.trim(6)
    p.collapse(13, 10, 6, 3, 3, 3.4, floor=5)
    p.park('prison_bus', 18, 28, 'north')
    p.mod('basketball_hoop', 22, 1, 15, 'south')
    for n, x, z, f in (('metal_bench', 17, 20, 'east'), ('metal_bench', 17, 21, 'east'), ('corpse_legless', 24, 22, 'north'), ('concrete_barrier', 22, 36, 'south'), ('sandbag', 24, 36, 'south'), ('traffic_cone', 23, 34, 'north'),
                       ('trash_bin', 19, 13, 'south'), ('oil_drum', 38, 8, 'north'), ('jerry_can', 38, 9, 'north'), ('corpse_torso', 27, 20, 'north'), ('spiked_barrel', 21, 30, 'north')):
        p.out(n, x, z, f)
    p.entry = (23, 1, 33)
    return p


def build_all():
    elements = []
    for name, fn, seed in (('prison', big, 9100), ('prison_small', small, 9111)):
        p = fn(name, seed)
        p.shatter(0.25)
        p.wear({'bricks': ['granite', 'mossy_cobblestone'], 'light_gray_concrete': ['andesite', 'light_gray_concrete', M + 'concrete_panel_stained']}, 0.025)
        p.ivy(0.025, test=lambda x, y, z: y <= 9)
        p.webs(0.04)
        for x in range(1, p.size[0] - 1):
            for z in range(1, p.size[2] - 1):
                if p.get(x, 1, z) is None and (x, z) not in p.mask and full(p.get(x, 0, z)):
                    r = p.R.random()
                    if p.get(x, 0, z) == 'packed_mud' and r < 0.18:
                        p.set(x, 1, z, 'moss_carpet')
                    elif r < 0.02:
                        p.mod('dead_leaves', x, 1, z, p.R.choice(HORIZ))
        report = p.deliver()
        c = report.pop('count')
        print(name, p.size, report)
        print('   ', {k: c[k] for k in ('prison_bus', 'bunk_bed', 'steel_toilet', 'searchlight', 'security_camera', 'barbed_wire', 'corpse_inmate', 'corpse_guard', 'computer_monitor', 'tally_marks', 'locker', 'field_bed', 'basketball_hoop', 'flickering_lamp', 'ceiling_lamp')},
              'su', sum(1 for n, _ in p.blocks.values() if n == 'water'), 'hucre', sum(1 for r in p.rooms if r.kind == 'c'))
        elements.append({'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:' + name, 'processors': 'deadmeridian:storage_barrels', 'projection': 'rigid'}})
        p.render(os.path.join(PREV, name + '_a.png'), yaw=-30, pitch=34, scale=13, size=(800, 800))
        p.render(os.path.join(PREV, name + '_b.png'), yaw=150, pitch=34, scale=13, size=(800, 800))
        for lo in (0, 5, 10):
            s = Struct(*p.size)
            s.blocks = {(k[0], k[1] - lo, k[2]): b for k, b in p.blocks.items() if lo <= k[1] <= lo + 3}
            if s.blocks:
                s.render(os.path.join(PREV, '%s_l%d.png' % (name, lo // 5)), yaw=0, pitch=68, scale=13, size=(800, 800))
    json.dump({'fallback': 'minecraft:empty', 'elements': elements}, open(os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/prison/start.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_all()
