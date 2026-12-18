import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import quarantine as Q

Q.G = 0
import professor_zone2 as P
from kit import BUILDINGS_DATA, HORIZ, OPP, PREV, STEP, Struct, full

N, SY, M = 80, 22, 'deadmeridian:'
PALETTE = {'plains': dict(colors=['green', 'blue', 'red', 'gray', 'orange', 'gray'], base=('packed_mud', 'gravel', 'brown_terracotta'), road='gray_concrete', worn='gravel', walk='smooth_stone', big='olive', small='tan'),
           'desert': dict(colors=['orange', 'red', 'gray', 'orange', 'blue', 'gray'], base=('sand', 'smooth_sandstone', 'red_sand'), road='smooth_sandstone', worn='packed_mud', walk='cut_sandstone', big='tan', small='white')}


class Camp(P.Campus):
    def __init__(self, name, kind, seed):
        Q.Zone.__init__(self, name, N, N, seed, sy=SY)
        self.path, self.kind, self.pal = name, kind, PALETTE[kind]
        self.entities, self.tint, self.lots, self.ways = {}, seed % 7, [], []

    def color(self):
        self.tint += 1
        return self.pal['colors'][(self.tint * 3 + int(self.n(self.tint, 5, 1, 11) * 3)) % len(self.pal['colors'])]

    def lane(self, x0, z0, x1, z1, kind='road'):
        self.ways.append((x0, z0, x1, z1, kind))

    def floor(self):
        a, b, c = self.pal['base']

        def fn(x, z):
            for x0, z0, x1, z1, kind in self.ways:
                if x0 <= x <= x1 and z0 <= z <= z1:
                    return self.pal['worn'] if self.n(x, z, 2, 82) > 0.84 else self.pal[kind]
            n = self.n(x, z, 6, 81)
            return a if n < 0.56 else b if n < 0.76 else c
        self.ground(fn)

    def lot(self, name, x0, z0, w, d):
        try:
            P.lot(self, name, x0, z0, w, d)
        except ValueError as e:
            print('CAKISMA', self.path, e, (x0, z0, w, d))
        if x0 < 5 or z0 < 5 or x0 + w > 75 or z0 + d > 75:
            print('TASMA', self.path, name, (x0, z0, w, d))

    def tower(self, x0, z0, f, gun):
        self.lot('tower', x0 - 1, z0 - 1, 7, 7)
        P.tower(self, x0, z0, f)
        if not gun:
            self.set(x0 + 2, 10, z0 + 2, None)
            self.mod('ammo_crate' if self.chance(0.5) else 'stool', x0 + 3, 10, z0 + (1 if f == 'north' else 3), 'north')

    def cabin(self, x0, z0, rooms, side, kinds='b', width=5, loot=P.HOME):
        w = rooms * width + 1
        self.lot('cabin', x0, z0 - (side == 'north'), w, 8)
        P.cabin(self, x0, z0, rooms, side, kinds, width, 7, loot)
        z, f = (z0 + 7, 'south') if side == 'south' else (z0 - 1, 'north')
        for k in range(rooms):
            x = x0 + k * width + 4
            name = self.R.choice(['large_planter', 'wooden_bench', 'water_jugs', 'trash_bin', None, 'plant_pots'])
            if name:
                self.prop(name, x, z, f)

    def tent(self, x0, z0, w, d, color, kind, door, loot):
        self.lot('tent', x0, z0, w, d)
        room = Q.tent(self, x0, z0, w, d, color, kind, door=door, floor='smooth_stone' if kind in 'hJ' else 'spruce_planks')
        self.base_loot = loot
        P.fit(self, room) if kind == 'h' else Q.fit_out(self, room)
        return room

    def container(self, x0, z0, kind, along='x', end=True):
        self.lot('container', x0, z0, *((9, 5) if along == 'x' else (5, 9)))
        P.box(self, x0, z0, 9, self.color(), along, width=5, height=4, hollow=True, floor='spruce_planks' if kind == 'b' else 'gray_concrete')
        last = 8 if end else 0
        gx, gz = (x0 + last, z0 + 2) if along == 'x' else (x0 + 2, z0 + last)
        f = ('east' if end else 'west') if along == 'x' else ('south' if end else 'north')
        for y in (1, 2):
            self.set(gx, y, gz, None)
            self.keep.add((gx, y, gz))
        if kind == 'b':
            self.door(gx, 1, gz, f, False, 'spruce_door', 'left')
        cells = {(x, z) for x in range(x0 + 1, x0 + (8 if along == 'x' else 4)) for z in range(z0 + 1, z0 + (4 if along == 'x' else 8))}
        room = Q.Room(kind, 0, 4, cells)
        room.doors, room.gates = 1, [(gx, gz)]
        dx, dz = STEP[OPP[f]]
        room.clear = {(gx + dx, gz + dz), (gx + 2 * dx, gz + 2 * dz)}
        self.no_furniture |= room.clear
        self.rooms.append(room)
        self.base_loot = P.SUPPLY
        P.fit(self, room) if kind == 'b' else Q.fit_out(self, room)

    def alcove(self, x0, z0, along, inward, items):
        mid = 4
        cells = [(x0 + i, z0 + 1) if along == 'x' else (x0 + 1, z0 + i) for i in range(1, 8)]
        for x, z in cells:
            self.set(x, 0, z, 'gray_concrete')
            for y in (1, 2):
                self.set(x, y, z, None)
        x, z = (x0 + mid, z0 + (2 if inward == 'south' else 0)) if along == 'x' else (x0 + (2 if inward == 'east' else 0), z0 + mid)
        dx, dz = STEP[inward]
        for y in (1, 2):
            self.set(x, y, z, None)
            self.keep |= {(x, y, z), (x + dx, y, z + dz), (x - dx, y, z - dz)}
        for (a, b), name in zip([cells[0], cells[1], cells[-1], cells[-2]], items):
            if name:
                self.mod(name, a, 1, b, inward)
                self.keep.add((a, 1, b))

    def walls(self):
        def chunks(total):
            out = []
            while total > 0:
                n = total if total <= 13 else 9
                out.append(n)
                total -= n
            return out
        placed = []
        for level in (0, 1):
            x = 2
            for n in (chunks(76) if level == 0 else chunks(76)[::-1]):
                P.box(self, x, 2, n, self.color(), 'x', level)
                placed.append((x, 2, n, 'x', 'south', level))
                x += n
            if level:
                x = 2
                for n in chunks(76)[::-1]:
                    P.box(self, x, 75, n, self.color(), 'x', 1)
                    x += n
            else:
                for start in (2, 44):
                    x = start
                    for n in chunks(34):
                        P.box(self, x, 75, n, self.color(), 'x', 0)
                        placed.append((x, 75, n, 'x', 'north', 0))
                        x += n
            for wx, inward in ((2, 'east'), (75, 'west')):
                z = 5
                for n in (chunks(70) if level == 0 else chunks(70)[::-1]):
                    P.box(self, wx, z, n, self.color(), 'z', level)
                    placed.append((wx, z, n, 'z', inward, level))
                    z += n
        for x in range(36, 44):
            for z in (75, 76, 77):
                self.set(x, 0, z, 'gray_concrete')
                self.no_furniture.add((x, z))
                if x in (36, 37, 42, 43):
                    for y in (1, 2, 3):
                        self.set(x, y, z, 'gray_concrete' if y < 3 else 'light_gray_concrete')
        for x in range(38, 42):
            self.door(x, 1, 76, 'south', False, 'waxed_copper_door', 'left' if x % 2 == 0 else 'right')
            self.set(x, 3, 76, 'iron_bars')
            for z in (74, 75, 77, 78):
                for y in (1, 2, 3):
                    self.keep.add((x, y, z))
        for k in range(3, 77, 2):
            for x, z, f in ((k, 3, 'north'), (k, 76, 'north'), (3, k, 'east'), (76, k, 'east')):
                self.mod('barbed_wire', x, 7, z, f)
        for x in (33, 35, 44, 46):
            self.mod('czech_hedgehog', x, 1, 79, 'north')
        for x in (34, 35, 36, 43, 44, 45):
            self.mod('sandbag', x, 1, 78, 'south')
        self.base = [q for q in placed if q[5] == 0 and q[2] == 9]

    def sign(self, x, y, z, f, prefix):
        self.set(x, y, z, 'spruce_wall_sign', facing=f, waterlogged='false')
        text = lambda keys: {'messages': [json.dumps({'translate': k}) for k in keys], 'color': 'black', 'has_glowing_text': False}
        self.nbt[(x, y, z)] = {'id': 'minecraft:sign', 'is_waxed': True, 'front_text': text(['sign.deadmeridian.zone.%s%d' % (prefix, i) for i in range(1, 5)]),
                               'back_text': {'messages': ['""'] * 4, 'color': 'black', 'has_glowing_text': False}}
        self.keep.add((x, y, z))

    def armory(self, x0, z0):
        self.lot('armory', x0, z0, 13, 8)
        P.armory(self, x0, z0)
        self.set(x0 + 3, 1, z0 + 5, None)
        self.nbt.pop((x0 + 3, 1, z0 + 5), None)
        self.mod('ammo_crate', x0 + 3, 1, z0 + 5, 'north')
        self.sign(x0 + 8, 2, z0 + 7, 'south', 'm')

    def farm(self, x0, z0, w, d, crops):
        self.lot('farm', x0 - 1, z0 - 1, w + 2, d + 2)
        P.farm(self, x0, z0, w, d, crops)

    def pad(self, cx, cz):
        self.lot('pad', cx - 7, cz - 7, 15, 15)
        P.helipad(self, cx, cz)

    def pit(self, x0, z0):
        self.lot('pit', x0, z0, 5, 5)
        P.pit(self, x0, z0)

    def shade(self, x0, z0, w, d, color, items):
        self.lot('canopy', x0, z0, w, d)
        Q.canopy(self, x0, z0, w, d, color)
        for x in range(x0, x0 + w):
            for z in range(z0, z0 + d):
                self.set(x, 4, z, Q.CANVAS[color])
        for name, dx, dz, f in items:
            self.prop(name, x0 + dx, z0 + dz, f)

    def cars(self, *spots):
        for s in spots:
            if not self.park(*s):
                print('arac sigmadi', self.path, s)

    def lamps(self, *spots):
        for x, z, f in spots:
            if not self.prop('street_lamp', x, z, f):
                print('lamba sigmadi', self.path, x, z)

    def props(self, *items):
        for name, x, z, f in items:
            if not self.prop(name, x, z, f):
                print('esya sigmadi', self.path, name, x, z)


WORK = [('military_workbench', 1, 1, 'south'), ('oil_drum', 3, 1, 'north'), ('oil_drum', 4, 1, 'north'), ('jerry_can', 5, 1, 'north'), ('supply_crate_green', 1, 3, 'north'), ('hose_reel', 6, 3, 'north')]
REST = [('folding_table', 2, 1, 'north'), ('folding_chair', 2, 2, 'north'), ('folding_table', 5, 1, 'north'), ('folding_chair', 5, 2, 'north'), ('wooden_bench', 2, 4, 'north'), ('wooden_bench', 5, 4, 'north'), ('water_jugs', 7, 1, 'south')]


def street(p):
    c = p.pal
    p.lane(38, 24, 41, 76)
    p.lane(8, 42, 71, 44)
    p.lane(8, 23, 32, 24, 'walk')
    p.floor()
    p.walls()
    for x, z, f, gun in ((6, 6, 'north', True), (69, 6, 'north', False), (6, 69, 'south', False), (69, 69, 'south', True), (30, 69, 'south', False), (45, 69, 'south', True)):
        p.tower(x, z, f, gun)
    p.cabin(8, 15, 2, 'south')
    p.cabin(21, 15, 2, 'south', 'bu')
    p.cabin(8, 26, 2, 'north')
    p.cabin(21, 26, 2, 'north')
    p.container(10, 35, 'b')
    p.container(22, 35, 'b')
    p.tent(34, 9, 11, 13, c['big'], 'Y', 'south', P.HOME)
    p.cabin(47, 10, 1, 'south', 'N', 6, P.SUPPLY)
    p.armory(55, 13)
    p.pit(48, 24)
    p.container(58, 27, 'J')
    p.shade(47, 34, 8, 5, c['big'], WORK)
    p.tent(8, 47, 15, 12, c['small'], 'Q', 'east', P.SUPPLY)
    p.farm(10, 61, 9, 6, ['wheat', 'carrots', 'potatoes'])
    p.farm(22, 62, 5, 10, ['potatoes', 'beetroots'])
    p.shade(25, 48, 9, 6, 'blue', REST)
    p.tent(46, 47, 9, 13, 'white', 'h', 'south', P.MED)
    p.pad(64, 54)
    p.cars(('military_jeep', 58, 22, 'west'), ('military_truck', 60, 65, 'north'), ('ambulance', 54, 63, 'north'))
    p.props(('generator', 70, 32, 'west'), ('ibc_tank', 24, 57, 'north'), ('field_kitchen', 24, 47, 'east'), ('notice_board', 36, 46, 'east'), ('loudspeaker_pole', 43, 46, 'west'), ('portable_toilet', 34, 32, 'south'), ('portable_toilet', 34, 34, 'east'), ('portable_sink', 34, 36, 'east'),
            ('portable_floodlight', 56, 46, 'south'), ('relief_pallet', 45, 62, 'north'), ('relief_boxes', 46, 62, 'north'), ('wheelbarrow', 20, 60, 'north'))
    p.lamps(*[(x, z, f) for z in (28, 36, 50, 58, 66) for x, f in ((37, 'east'), (42, 'west'))], (14, 41, 'south'), (28, 45, 'north'), (52, 41, 'south'), (68, 41, 'south'), (19, 13, 'south'))
    p.sign(47 + 4, 2, 17, 'south', 'm')
    return p


def plaza(p):
    c = p.pal
    p.lane(38, 54, 41, 76)
    for a in ((24, 24, 55, 26), (24, 52, 55, 54), (24, 24, 26, 54), (53, 24, 55, 54)):
        p.lane(*a, 'road')
    p.lane(10, 38, 24, 39, 'walk')
    p.lane(55, 38, 70, 39, 'walk')
    p.lane(38, 20, 41, 24, 'walk')
    p.floor()
    p.walls()
    for x, z, f, gun in ((6, 6, 'north', False), (69, 6, 'north', True), (6, 69, 'south', True), (69, 69, 'south', False), (45, 69, 'south', True)):
        p.tower(x, z, f, gun)
    p.pad(39, 35)
    p.tent(32, 8, 15, 13, c['small'], 'Q', 'south', P.SUPPLY)
    p.tent(13, 11, 11, 11, 'white', 'h', 'east', P.MED)
    p.cabin(8, 27, 2, 'south')
    p.cabin(8, 42, 2, 'north', 'bu')
    p.cabin(8, 53, 2, 'south')
    p.cabin(59, 27, 2, 'south')
    p.cabin(59, 42, 2, 'north')
    p.armory(52, 12)
    p.tent(58, 53, 13, 11, c['big'], 'Y', 'west', P.HOME)
    p.cabin(47, 58, 1, 'north', 'N', 6, P.SUPPLY)
    p.container(26, 8, 'J', 'z')
    p.container(22, 58, 'b')
    p.farm(13, 65, 9, 7, ['carrots', 'wheat', 'beetroots'])
    p.lot('greenhouse', 25, 65, 7, 9)
    P.greenhouse(p, 25, 65, 7, 9)
    p.pit(62, 21)
    p.shade(28, 46, 9, 6, 'blue', REST)
    p.shade(45, 46, 8, 5, c['big'], WORK)
    p.cars(('military_truck', 57, 66, 'north'), ('military_jeep', 52, 22, 'west'), ('ambulance', 24, 29, 'south'))
    p.props(('generator', 70, 25, 'west'), ('ibc_tank', 48, 10, 'north'), ('field_kitchen', 48, 14, 'west'), ('notice_board', 36, 56, 'east'), ('loudspeaker_pole', 43, 56, 'west'), ('portable_toilet', 11, 63, 'south'), ('portable_toilet', 13, 62, 'south'), ('portable_sink', 15, 62, 'south'),
            ('portable_floodlight', 31, 28, 'south'), ('portable_floodlight', 47, 28, 'south'), ('wheelbarrow', 23, 66, 'north'), ('relief_pallet', 33, 22, 'north'), ('relief_boxes', 34, 22, 'north'))
    p.lamps((23, 30, 'east'), (56, 25, 'west'), (23, 51, 'east'), (56, 52, 'west'), (37, 60, 'east'), (42, 61, 'west'), (37, 67, 'east'), (42, 67, 'west'), (36, 23, 'south'), (43, 23, 'south'), (21, 37, 'south'), (58, 37, 'south'))
    p.sign(48, 2, 57, 'north', 'm')
    return p


def fields(p):
    c = p.pal
    p.lane(38, 58, 41, 76)
    p.lane(8, 56, 71, 58)
    p.lane(26, 22, 28, 56, 'walk')
    p.lane(8, 33, 28, 34, 'walk')
    p.lane(26, 22, 70, 23, 'walk')
    p.floor()
    p.walls()
    for x, z, f, gun in ((6, 6, 'north', True), (69, 6, 'north', False), (6, 69, 'south', False), (69, 69, 'south', True), (37, 6, 'north', False), (30, 69, 'south', True)):
        p.tower(x, z, f, gun)
    p.pad(18, 23)
    p.tent(45, 8, 13, 13, c['big'], 'Y', 'south', P.HOME)
    p.cabin(60, 13, 1, 'south', 'N', 6, P.SUPPLY)
    p.armory(21, 8)
    p.pit(36, 15)
    p.farm(31, 26, 9, 10, ['wheat', 'potatoes', 'carrots'])
    p.farm(43, 26, 9, 10, ['beetroots', 'wheat', 'carrots'])
    p.farm(31, 41, 9, 7, ['potatoes', 'carrots'])
    p.shade(43, 41, 9, 6, 'blue', REST)
    p.tent(56, 27, 15, 12, c['small'], 'Q', 'west', P.SUPPLY)
    p.tent(9, 37, 13, 11, 'white', 'h', 'east', P.MED)
    for x, side in ((8, 'north'), (20, 'north'), (47, 'north'), (59, 'north')):
        p.cabin(x, 60, 2, side, 'ub' if x == 59 else 'b')
    p.container(56, 42, 'b', 'x', False)
    p.container(56, 49, 'b', 'x', False)
    p.container(67, 45, 'J', 'z')
    p.container(45, 49, 'b')
    p.shade(8, 50, 8, 5, c['big'], WORK)
    p.cars(('military_jeep', 34, 52, 'west'), ('ambulance', 22, 51, 'north'))
    p.props(('generator', 70, 42, 'west'), ('ibc_tank', 54, 25, 'north'), ('field_kitchen', 61, 25, 'north'), ('notice_board', 36, 60, 'east'), ('loudspeaker_pole', 43, 60, 'west'), ('portable_toilet', 60, 70, 'south'), ('portable_toilet', 62, 70, 'south'), ('portable_sink', 64, 70, 'south'),
            ('portable_floodlight', 24, 31, 'west'), ('wheelbarrow', 41, 38, 'north'), ('relief_pallet', 54, 36, 'north'), ('soil_bags', 42, 49, 'north'), ('watering_cans', 41, 26, 'north'))
    p.lamps((25, 26, 'east'), (25, 36, 'east'), (25, 46, 'east'), (18, 55, 'south'), (34, 59, 'north'), (45, 59, 'north'), (66, 55, 'south'), (41, 24, 'south'), (56, 24, 'south'), (37, 66, 'east'), (42, 66, 'west'))
    p.sign(64, 2, 20, 'south', 'm')
    return p


ITEMS = [['supply_crate_blue', None, 'relief_boxes', None], ['camp_cot_olive', None, 'duffel_bag', None], ['oil_drum', 'jerry_can', 'supply_crate_green', None], ['blanket_pile', None, 'water_jugs', 'food_containers']]


def build(name, kind, layout, seed):
    p = Camp(name, kind, seed)
    p.mask = set()
    layout(p)
    free = []
    for x0, z0, n, along, inward, _ in p.base:
        dx, dz = STEP[inward]
        cx, cz = (x0 + 4, z0 + 1) if along == 'x' else (x0 + 1, z0 + 4)
        front = [(cx + dx * k, cz + dz * k) for k in (2, 3, 4)]
        if all(p.open(x, z) for x, z in front[:2]):
            free.append((x0, z0, along, inward))
    p.R.shuffle(free)
    for i, (x0, z0, along, inward) in enumerate(free[:7]):
        items = ITEMS[i % 4] if i % 4 != 1 else [None, 'backpack', 'duffel_bag', None]
        p.alcove(x0, z0, along, inward, items)
    for x in (37, 42):
        p.sign(x, 2, 78, 'south', 'l')
        p.sign(x, 2, 74, 'north', 'l' if x == 37 else 'm')
    if kind == 'plains':
        for _ in range(60):
            x, z = p.R.randint(8, 71), p.R.randint(8, 68)
            if all(p.open(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) and not any(a <= x <= b2 and b <= z <= d2 for a, b, b2, d2, _ in p.ways) and p.chance(0.3):
                p.bush(x, z, 1)
    for x in range(6, 74):
        for z in range(6, 74):
            g = p.get(x, 0, z)
            if p.get(x, 1, z) is None and p.open(x, z):
                if kind == 'plains' and g in ('packed_mud', 'brown_terracotta') and p.chance(0.1):
                    p.set(x, 1, z, 'moss_carpet' if g == 'packed_mud' else 'dead_bush')
                elif kind == 'desert' and g in ('sand', 'red_sand') and p.chance(0.03):
                    p.set(x, 1, z, 'dead_bush')
    p.entry = (39, 1, 72)
    level_loot(p)
    p.validate(ground_y=0, verbose=False)
    p.finish(verbose=False)
    rep = p.check()
    tables = collections.Counter(d['LootTable'].split('/')[-1] for k, d in p.nbt.items() if p.get(*k) == 'chest')
    c = collections.Counter(b[0].replace(M, '') for b in p.blocks.values())
    print(name, layout.__name__, rep, dict(tables), {k: c[k] for k in ('aa_gun', 'hmg_turret', 'barrel', 'ammo_crate', 'iron_door', 'keycard_reader', 'waxed_copper_door', 'weapon_rack', 'field_bed', 'military_cot', 'camp_cot_olive', 'camp_cot_blue', 'grass_block', 'professor', 'keycard_lock')},
          [k for k, b in p.blocks.items() if b[0] == 'deadmeridian:lab_console'])
    for x in range(N):
        for z in range(N):
            for y in range(1, SY):
                p.blocks.setdefault((x, y, z), ('air', {}))
    Struct.save(p, os.path.join(BUILDINGS_DATA, 'structure', p.path + '.nbt'))
    return p


def level_loot(p):
    have = collections.defaultdict(list)
    for k, d in p.nbt.items():
        if p.get(*k) == 'chest':
            have[d['LootTable']].append(k)
    for k in have[P.HOME][10:]:
        p.set(*k, None)
        p.nbt.pop(k)
    for table, kinds, count in ((P.MED, 'h', 2), (P.SUPPLY, 'JQN', 3)):
        rooms = [r for r in p.rooms if r.kind in kinds]
        for room in sorted(rooms, key=lambda r: kinds.index(r.kind)) * 2:
            if len(have[table]) >= count:
                break
            slot = next(((x, z, f) for x, z, f in p.ring(room) if p.fits(room, [(x, z)])), None)
            if slot:
                x, z, f = slot
                p.chest(x, 1, z, f, table)
                p.no_furniture.add((x, z))
                have[table].append((x, 1, z))


LAYOUTS = [street, plaza, fields]


def build_all():
    for kind in ('plains', 'desert'):
        names = []
        for i, layout in enumerate(LAYOUTS):
            name = 'safe_zone_%s%s' % (kind, '_%d' % i if i else '')
            names.append(name)
            p = build(name, kind, layout, 9903 + i * 10 + (kind == 'desert'))
            if kind == 'plains' or i == 0:
                s = Struct(*p.size)
                s.blocks = {k: b for k, b in p.blocks.items() if b[0] != 'air'}
                s.render(os.path.join(PREV, name + '_a.png'), yaw=-25, pitch=48, scale=11, size=(1000, 1000))
                s.blocks = {k: b for k, b in s.blocks.items() if k[1] <= 2}
                s.render(os.path.join(PREV, name + '_b.png'), yaw=0, pitch=74, scale=12, size=(1000, 1000))
        f = os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/safe_zone_%s/start.json' % kind)
        json.dump({'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': M + n, 'processors': 'minecraft:empty', 'projection': 'rigid'}} for n in names]}, open(f, 'w'), indent=2)


if __name__ == '__main__':
    build_all()
