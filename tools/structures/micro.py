import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import safe2
from safe2 import P, Q
from kit import BUILDINGS_DATA, HORIZ, OPP, PREV, STEP, Struct, full

N, SY, M, ID = 22, 12, 'deadmeridian:', 'deadmeridian:'
PLANE = json.load(open(os.path.join(os.path.dirname(__file__), 'base/plane.json')))
SOIL = {'road': ('gray_concrete', 'gravel', 'cyan_terracotta'), 'mud': ('packed_mud', 'gravel', 'brown_terracotta'), 'burn': (M + 'sooty_concrete', 'tuff', 'gravel'), 'yard': ('gravel', 'light_gray_concrete', 'packed_mud')}
Q.lib.COLORS.update({M + 'plane_wreck': (204, 202, 194), M + 'plane_wing': (204, 202, 194), M + 'sooty_concrete': (46, 44, 42), M + 'traffic_cone': (220, 100, 30), M + 'wheel_loader': (220, 170, 40), M + 'garbage_truck': (80, 120, 80), M + 'school_bus': (220, 170, 40),
                     M + 'truck_cab': (150, 50, 40), M + 'ambulance': (230, 230, 230), M + 'helicopter_wreck': (70, 80, 56)})


class Spot(safe2.Camp):
    def __init__(self, name, seed, soil):
        Q.Zone.__init__(self, name, N, N, seed, sy=SY)
        self.path, self.kind, self.pal = 'micro/' + name, 'plains', safe2.PALETTE['plains']
        self.entities, self.tint, self.lots, self.ways, self.mask = {}, seed % 7, [], [], set()
        self.soil, self.paint, self.poor = soil, {}, []
        self.loot = P.HOME
        for x in range(N):
            for z in range(N):
                self.set(x, 0, z, 'stone')

    def lot(self, *a):
        return None

    def mess(self, *a, **k):
        return None

    def road(self, axis, lo, hi):
        for a in range(N):
            for b in range(lo, hi + 1):
                x, z = (a, b) if axis == 'x' else (b, a)
                if self.n(x, z, 2, 12) < min(0.92, 0.25 + 0.16 * min(a, N - 1 - a)):
                    self.paint[(x, z)] = 'white_concrete' if b == (lo + hi) // 2 and a % 5 < 2 else 'gravel' if self.n(x, z, 2, 13) > 0.82 else 'gray_concrete'

    def blob(self, cx, cz, r, soil=None):
        for x in range(N):
            for z in range(N):
                d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
                if d < r + self.n(x, z, 3, 14) * 2 - 1 and (x, z) not in self.paint:
                    a, b, c = SOIL[soil or self.soil]
                    v = self.n(x, z, 3, 15)
                    self.paint[(x, z)] = a if v < 0.5 else b if v < 0.78 else c

    def car(self, name, x, z, f, empty=False):
        if not self.park(name, x, z, f):
            print('ARAC SIGMADI', self.path, name, x, z, f)
        elif empty:
            self.nbt[(x, 1, z)] = {'id': 'deadmeridian:vehicle_storage', 'Placed': True}

    def wreck(self, name, x, z, f):
        for i, (dx, dy, dz) in enumerate(PLANE[name]['cells']):
            ox, oz = {'north': (dx, dz), 'east': (-dz, dx), 'south': (-dx, -dz), 'west': (dz, -dx)}[f]
            at = (x + ox, 1 + dy, z + oz)
            if not self.inside(at[0], at[2]) or self.get(*at) is not None:
                print('ENKAZ SIGMADI', self.path, name, at)
            self.mod(name, *at, f, part=i)
            self.keep.add(at)
            self.no_furniture.add((at[0], at[2]))

    def put(self, *items):
        for name, x, z, f in items:
            if name.startswith('camp_tent'):
                self.big(name, x, z, f, [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]) or print('CADIR', self.path, x, z)
            elif not self.prop(name, x, z, f):
                print('SIGMADI', self.path, name, x, z)

    def fire(self, x, z, seats=()):
        self.set(x, 1, z, 'campfire', facing='north', lit='false', signal_fire='false', waterlogged='false')
        self.no_furniture.add((x, z))
        for dx, dz, f in seats:
            self.prop('stool' if (dx + dz) % 2 else 'folding_chair', x + dx, z + dz, f)

    def fallen(self, x, z, length, axis='x', wood='oak'):
        for i in range(length):
            a, b = (x + i, z) if axis == 'x' else (x, z + i)
            if self.open(a, b):
                self.set(a, 1, b, wood + '_log', axis=axis)
                self.no_furniture.add((a, b))

    def stump(self, x, z, h=2):
        for y in range(1, h + 1):
            if self.get(x, y, z) is None:
                self.set(x, y, z, 'oak_log', axis='y')
        self.no_furniture.add((x, z))

    def scorched(self, cx, cz, r):
        for x in range(N):
            for z in range(N):
                if (x - cx) ** 2 + (z - cz) ** 2 < r * r * (0.7 + 0.6 * self.n(x, z, 2, 33)):
                    self.paint[(x, z)] = M + 'sooty_concrete' if self.n(x, z, 2, 34) < 0.6 else 'tuff'

    def wall_line(self, name, x0, z0, count, axis, f, step=1):
        for i in range(0, count, step):
            x, z = (x0 + i, z0) if axis == 'x' else (x0, z0 + i)
            self.prop(name, x, z, f)

    def hut(self, x0, z0, w, d, wall, roof, side, floor='spruce_planks', h=3, glass=True, kind='b'):
        cells = set()
        gx, gz = {'south': (x0 + w // 2, z0 + d - 1), 'north': (x0 + w // 2, z0), 'east': (x0 + w - 1, z0 + d // 2), 'west': (x0, z0 + d // 2)}[side]
        for x in range(x0, x0 + w):
            for z in range(z0, z0 + d):
                edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
                self.paint[(x, z)] = floor
                if edge:
                    for y in range(1, h + 1):
                        self.set(x, y, z, wall(x, y, z) if callable(wall) else wall)
                    self.no_furniture.add((x, z))
                else:
                    cells.add((x, z))
                self.set(x, h + 1, z, roof(x, z) if callable(roof) else roof)
        for y in (1, 2):
            self.set(gx, y, gz, None)
        dx, dz = STEP[OPP[side]]
        self.no_furniture |= {(gx + dx, gz + dz), (gx - dx, gz - dz)}
        self.keep |= {(gx, 1, gz), (gx, 2, gz)}
        if glass:
            for x, z in ((x0 + w // 2, z0), (x0 + w // 2, z0 + d - 1), (x0, z0 + d // 2), (x0 + w - 1, z0 + d // 2)):
                if (x, z) != (gx, gz):
                    self.set(x, 2, z, 'iron_bars')
        room = Q.Room(kind, 0, h + 1, cells)
        room.doors, room.gates = 1, [(gx, gz)]
        room.clear = {(gx + dx, gz + dz)}
        self.rooms.append(room)
        return room

    def close(self, entry=None):
        used = {(x, z) for (x, y, z), b in self.blocks.items() if y > 0 and b[0] != 'air'}
        near = {(x + a, z + b) for x, z in used for a in (-1, 0, 1) for b in (-1, 0, 1) if self.inside(x + a, z + b)}
        for c in near:
            if c not in self.paint:
                a, b, d = SOIL[self.soil]
                v = self.n(c[0], c[1], 3, 15)
                self.paint[c] = a if v < 0.5 else b if v < 0.78 else d
        for (x, z), name in self.paint.items():
            self.set(x, 0, z, name)
        for x, z in self.paint:
            if self.get(x, 1, z) is None and self.open(x, z) and (x, z) not in used:
                g, r = self.get(x, 0, z), self.R.random()
                if g == 'brown_terracotta' and r < 0.25:
                    self.set(x, 1, z, 'dead_bush')
                elif g == 'packed_mud' and r < 0.14:
                    self.set(x, 1, z, 'moss_carpet')
        for d in self.nbt.values():
            if d.get('LootTable', '').startswith(M + 'chests/safe_zone'):
                d['LootTable'] = M + ('chests/house' if d['LootTable'].endswith('house') else 'containers/relief')
        self.validate(ground_y=0, verbose=False)
        self.finish(verbose=False)
        self.entry = entry
        report = {}
        if entry:
            report = self.check()
        import decor
        import shapes
        live = {k: v for k, v in self.blocks.items() if v[0] != 'air'}
        bad = [len(shapes.audit(live)), len(decor.problems(live)), report.get('bad', [])]
        out = Struct(N, SY, N)
        for (x, y, z), b in self.blocks.items():
            if (x, z) in self.paint and b[0] != 'air':
                out.blocks[(x, y, z)] = b
        for x, z in self.paint:
            for y in range(1, SY):
                out.blocks.setdefault((x, y, z), ('air', {}))
        out.nbt = {k: d for k, d in self.nbt.items() if k in out.blocks and out.blocks[k][0] != 'air'}
        os.makedirs(os.path.join(BUILDINGS_DATA, 'structure/micro'), exist_ok=True)
        Struct.save(out, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        c = collections.Counter(b[0].replace(M, '') for b in out.blocks.values())
        boxes = sum(c[k] for k in ('chest', 'duffel_bag', 'suitcase', 'backpack', 'medical_crate', 'supply_crate_green', 'supply_crate_blue', 'relief_boxes', 'ammo_crate', 'locker', 'dumpster', 'trash_bin', 'fridge', 'medical_cart', 'barrel'))
        flag = [k for k in self.paint if k[0] in (0, N - 1) or k[1] in (0, N - 1)]
        print('%-18s alan %3d denetim %s kap %d %s' % (self.path, len(self.paint), bad, boxes, dict(collections.Counter(d.get('LootTable', d['id']) for d in out.nbt.values()))))
        s = Struct(N, SY, N)
        s.blocks = {k: b for k, b in out.blocks.items() if b[0] != 'air'}
        s.render(os.path.join(PREV, self.path.replace('/', '_') + '.png'), yaw=-32, pitch=38, scale=17, size=(520, 420))


def car_0(p):
    p.road('x', 9, 13)
    p.car('sedan_crashed', 10, 10, 'west', True)
    p.put(('concrete_barrier', 8, 10, 'east'), ('concrete_barrier', 8, 11, 'east'), ('traffic_cone', 7, 12, 'north'), ('suitcase', 14, 13, 'north'), ('debris', 9, 12, 'north'), ('corpse_bitten', 13, 14, 'east'), ('blood_pool', 12, 13, 'north'), ('broken_glass', 9, 9, 'north'))
    p.fallen(6, 7, 4)


def car_1(p):
    p.road('x', 8, 13)
    for c in (('taxi', 4, 9, 'west', True), ('sedan_blue', 8, 11, 'north', False), ('suv_black_burnt', 12, 9, 'west', True), ('hatchback_overgrown', 13, 12, 'west', False)):
        p.car(*c)
    p.scorched(13, 9, 3.5)
    p.put(('corpse_skeleton', 7, 7, 'north'), ('debris', 11, 8, 'north'), ('duffel_bag', 10, 13, 'north'), ('traffic_cone', 3, 12, 'north'), ('traffic_cone', 3, 8, 'north'), ('stop_sign', 17, 7, 'west'), ('broken_glass', 7, 9, 'north'), ('blood_pool', 6, 12, 'north'))


def car_2(p):
    p.road('z', 8, 13)
    p.car('ambulance', 10, 6, 'north')
    p.car('sedan_crashed', 12, 3, 'west', True)
    p.put(('stretcher', 10, 13, 'north'), ('body_bag', 12, 13, 'north'), ('body_bag', 7, 12, 'east'), ('medical_crate', 8, 10, 'east'), ('corpse_doctor', 13, 9, 'north'), ('wheelchair', 12, 15, 'south'), ('iv_stand', 8, 14, 'north'), ('blood_pool', 10, 16, 'north'), ('scattered_papers', 9, 15, 'north'))


def car_3(p):
    p.blob(11, 11, 8, 'mud')
    p.car('military_jeep', 8, 8, 'west')
    p.car('offroad_flipped', 13, 12, 'north', True)
    p.scorched(14, 13, 3)
    p.put(('sandbag', 6, 11, 'south'), ('sandbag', 7, 11, 'south'), ('sandbag', 8, 11, 'south'), ('corpse_soldier', 8, 13, 'north'), ('shell_casings', 7, 12, 'north'), ('shell_casings', 9, 12, 'north'), ('ammo_crate', 10, 11, 'south'), ('corpse_legless', 12, 7, 'east'), ('barbed_wire', 5, 10, 'north'))


def car_4(p):
    p.road('x', 9, 13)
    p.car('police_car', 6, 8, 'north')
    p.car('police_car', 14, 8, 'north', True)
    p.car('offroad_tan', 9, 12, 'west', True)
    p.put(('concrete_barrier', 9, 10, 'south'), ('concrete_barrier', 10, 10, 'south'), ('concrete_barrier', 12, 10, 'south'), ('traffic_cone', 8, 13, 'north'), ('corpse_torso', 5, 11, 'west'), ('shell_casings', 8, 10, 'north'), ('shell_casings', 12, 9, 'north'), ('blood_pool', 16, 12, 'north'), ('duffel_bag', 14, 13, 'north'))


def trailer(p, x0, z0, length, along='x', color='blue', hollow=True):
    P.box(p, x0, z0, length, color, along, height=3, hollow=hollow, floor='gray_concrete')
    for i in range(length):
        for j in range(3):
            x, z = (x0 + i, z0 + j) if along == 'x' else (x0 + j, z0 + i)
            p.paint[(x, z)] = 'gray_concrete'
    if hollow:
        for i in range(1, length):
            x, z = (x0 + i, z0 + 1) if along == 'x' else (x0 + 1, z0 + i)
            for y in (1, 2):
                p.set(x, y, z, None)


def truck_0(p):
    p.road('x', 8, 14)
    p.car('truck_cab', 4, 10, 'west', True)
    trailer(p, 8, 9, 9, 'x', 'blue')
    p.put(('relief_pallet', 18, 10, 'north'), ('supply_crate_blue', 10, 10, 'east'), ('traffic_cone', 5, 13, 'north'), ('traffic_cone', 3, 13, 'north'), ('debris', 18, 12, 'north'), ('corpse_torso', 6, 13, 'east'), ('oil_drum', 19, 8, 'north'))


def truck_1(p):
    p.road('z', 8, 14)
    p.car('truck_cab', 6, 5, 'north')
    trailer(p, 9, 6, 9, 'z', 'red', False)
    p.scorched(8, 7, 4)
    p.put(('debris', 6, 10, 'north'), ('debris', 13, 10, 'north'), ('waste_drum', 13, 13, 'north'), ('oil_drum', 14, 15, 'north'), ('oil_drum', 8, 16, 'north'), ('corpse_skeleton', 5, 11, 'north'))
    p.car('hatchback_stripped', 13, 5, 'north', True)


def truck_2(p):
    p.blob(11, 11, 9, 'mud')
    p.car('military_truck', 7, 9, 'west')
    p.fallen(5, 12, 1)
    p.stump(5, 8, 3)
    p.fallen(4, 6, 6)
    p.put(('supply_crate_green', 15, 9, 'west'), ('ammo_crate', 15, 11, 'west'), ('corpse_soldier', 12, 13, 'east'), ('shell_casings', 11, 13, 'north'), ('sandbag', 9, 14, 'north'), ('sandbag', 10, 14, 'north'), ('czech_hedgehog', 17, 13, 'north'), ('blood_pool', 13, 12, 'north'))


def truck_3(p):
    p.road('x', 8, 13)
    p.car('garbage_truck', 6, 10, 'west')
    p.car('sedan_burnt', 15, 12, 'west', True)
    p.put(('dumpster', 8, 14, 'south'), ('trash_bin', 12, 13, 'north'), ('trash_bin', 14, 8, 'north'), ('debris', 5, 12, 'north'), ('debris', 13, 9, 'north'), ('scattered_papers', 14, 10, 'north'), ('corpse_bitten', 4, 13, 'north'), ('street_lamp', 3, 8, 'east'))


def heli_0(p):
    p.scorched(11, 11, 8)
    p.blob(11, 11, 8, 'burn')
    p.car('helicopter_wreck', 11, 6, 'north')
    p.put(('debris', 7, 8, 'north'), ('debris', 15, 10, 'north'), ('corpse_soldier', 7, 11, 'east'), ('corpse_soldier', 14, 8, 'east'), ('ammo_crate', 14, 13, 'west'), ('shell_casings', 8, 14, 'north'), ('debris', 11, 16, 'north'))


def heli_1(p):
    p.blob(11, 11, 8, 'mud')
    p.car('helicopter_wreck', 8, 10, 'west', True)
    for x, z, h in ((5, 6, 4), (14, 14, 3), (17, 8, 5), (4, 13, 2)):
        p.stump(x, z, h)
    p.fallen(9, 14, 5)
    p.fallen(18, 10, 5, 'z')
    p.bush(6, 5, 2)
    p.bush(16, 15, 1)
    p.put(('dead_leaves', 8, 13, 'north'), ('dead_leaves', 12, 7, 'north'), ('corpse_skeleton', 7, 7, 'north'), ('backpack', 12, 13, 'west'), ('debris', 14, 8, 'north'))


def heli_2(p):
    p.blob(11, 11, 8, 'mud')
    p.car('helicopter_wreck', 6, 8, 'north')
    p.put(('camp_tent_olive', 13, 8, 'west'), ('supply_crate_green', 13, 12, 'north'), ('jerry_can', 9, 14, 'north'), ('military_cot', 16, 12, 'north'), ('radio_station', 11, 14, 'north'), ('corpse_soldier', 15, 15, 'north'))
    p.fire(11, 11, ((1, 0, 'west'), (0, -1, 'south')))


def plane_0(p):
    for z in range(4, 21):
        p.blob(11, z, 2.5, 'burn')
    p.wreck('plane_wreck', 11, 5, 'north')
    p.wreck('plane_wing', 15, 14, 'east')
    p.put(('suitcase', 7, 13, 'north'), ('suitcase', 8, 16, 'east'), ('corpse_torso', 13, 12, 'south'), ('debris', 8, 3, 'north'), ('debris', 11, 17, 'north'), ('debris', 13, 18, 'north'), ('scattered_papers', 9, 15, 'north'))


def plane_1(p):
    p.blob(10, 11, 8, 'mud')
    p.scorched(7, 11, 4.5)
    p.wreck('plane_wreck', 6, 11, 'west')
    p.wreck('plane_wing', 9, 18, 'north')
    for x, z, h in ((3, 7, 3), (4, 16, 4), (2, 12, 2)):
        p.stump(x, z, h)
    p.put(('duffel_bag', 13, 8, 'north'), ('corpse_skeleton', 13, 14, 'east'), ('debris', 8, 13, 'north'), ('debris', 15, 14, 'north'))


def plane_2(p):
    p.blob(11, 11, 9, 'mud')
    p.wreck('plane_wreck', 8, 7, 'north')
    p.put(('camp_tent_orange', 15, 9, 'west'), ('camp_tent_blue', 16, 13, 'west'), ('backpack', 13, 13, 'south'), ('suitcase', 11, 10, 'east'), ('water_jugs', 12, 7, 'south'), ('blanket_pile', 14, 16, 'north'))
    p.fire(12, 16, ((-1, 0, 'east'), (0, 1, 'north')))
    p.wreck('plane_wing', 4, 17, 'north')


def camp_0(p):
    p.blob(11, 11, 6, 'mud')
    p.fire(11, 11, ((-2, 0, 'east'), (0, 2, 'north'), (2, 0, 'west')))
    p.put(('camp_tent_orange', 7, 8, 'south'), ('camp_tent_blue', 14, 7, 'south'), ('backpack', 9, 8, 'south'), ('water_jugs', 16, 9, 'west'), ('blanket_pile', 8, 13, 'north'))
    p.fallen(9, 15, 4)


def camp_1(p):
    p.blob(11, 11, 6, 'mud')
    Q.canopy(p, 8, 7, 6, 5, 'tan')
    p.put(('camp_cot_olive', 9, 9, 'north'), ('camp_cot_blue', 11, 9, 'north'), ('folding_table', 9, 13, 'north'), ('folding_chair', 9, 14, 'north'), ('food_containers', 12, 14, 'north'), ('corpse_bitten', 14, 13, 'east'), ('blood_pool', 13, 12, 'north'), ('duffel_bag', 12, 8, 'south'))
    p.fire(11, 16)


def camp_2(p):
    p.blob(11, 11, 7, 'mud')
    p.car('suv_black', 6, 9, 'north', True)
    p.put(('camp_tent_olive', 11, 8, 'south'), ('suitcase', 9, 12, 'east'), ('jerry_can', 8, 14, 'north'), ('folding_table', 14, 11, 'north'), ('folding_chair', 14, 12, 'north'), ('trash_bin', 16, 10, 'west'))
    p.fire(11, 13, ((1, 1, 'north'),))


def camp_3(p):
    p.blob(11, 11, 6, 'burn')
    p.scorched(11, 11, 4)
    p.put(('camp_tent_orange', 8, 10, 'east'), ('corpse_torso', 12, 9, 'north'), ('corpse_legless', 14, 13, 'east'), ('debris', 10, 14, 'north'), ('backpack', 13, 11, 'west'), ('blood_pool', 12, 11, 'north'), ('blood_pool', 11, 13, 'north'))
    p.fire(11, 12)


def camp_4(p):
    p.blob(11, 11, 7, 'mud')
    for x, z in ((5, 9), (6, 8), (16, 8), (17, 9), (5, 14), (17, 14), (8, 17), (14, 17)):
        p.put(('sandbag', x, z, 'north' if 8 < x < 14 or z == 17 else 'east'))
    p.put(('camp_tent_olive', 8, 10, 'east'), ('camp_tent_olive', 14, 10, 'west'), ('camp_tent_blue', 11, 7, 'south'), ('supply_crate_green', 10, 15, 'north'), ('bear_trap', 11, 18, 'north'), ('water_jugs', 13, 15, 'north'))
    p.fire(11, 12, ((-1, 1, 'east'), (1, 1, 'west')))


def aid_0(p):
    p.blob(11, 11, 8, 'yard')
    Q.tent(p, 7, 6, 8, 7, 'white', 'h', door='south', floor='smooth_stone')
    for x in range(7, 15):
        for z in range(6, 13):
            p.paint[(x, z)] = 'smooth_stone'
    p.put(('field_bed', 8, 8, 'south'), ('field_bed_bloody', 12, 8, 'south'), ('medical_crate', 8, 11, 'north'), ('folding_table', 8, 15, 'north'), ('folding_chair', 8, 14, 'south'), ('queue_barrier', 11, 15, 'north'), ('queue_barrier', 12, 15, 'north'), ('body_bag', 16, 13, 'north'), ('scattered_papers', 10, 16, 'north'))


def aid_1(p):
    p.blob(11, 11, 7, 'yard')
    Q.canopy(p, 7, 7, 8, 5, 'blue')
    p.put(('folding_table', 8, 10, 'south'), ('folding_table', 9, 10, 'south'), ('folding_table', 12, 10, 'south'), ('folding_chair', 9, 9, 'south'), ('relief_pallet', 8, 8, 'north'), ('relief_boxes', 10, 8, 'north'), ('relief_pallet', 13, 8, 'north'), ('notice_board', 16, 12, 'west'), ('queue_barrier', 8, 13, 'north'), ('queue_barrier', 10, 13, 'north'), ('queue_barrier', 12, 13, 'north'), ('water_jugs', 12, 8, 'south'), ('scattered_papers', 11, 14, 'north'))


def aid_2(p):
    p.road('x', 12, 16)
    p.blob(11, 9, 6, 'yard')
    p.car('ambulance', 5, 13, 'west')
    Q.canopy(p, 8, 6, 6, 5, 'white')
    p.put(('stretcher', 9, 8, 'north'), ('medical_cart', 12, 8, 'south'), ('iv_stand', 10, 8, 'south'), ('body_bag', 15, 8, 'north'), ('body_bag', 17, 8, 'north'), ('privacy_screen', 8, 11, 'north'), ('blood_pool', 10, 11, 'north'))


def aid_3(p):
    p.blob(11, 11, 7, 'yard')
    for a in range(7, 15):
        p.prop('sandbag', a, 6, 'north')
    p.put(('relief_pallet', 9, 9, 'north'), ('relief_pallet', 13, 9, 'north'), ('supply_crate_blue', 11, 9, 'north'), ('portable_floodlight', 7, 8, 'south'), ('portable_toilet', 16, 8, 'west'), ('portable_sink', 16, 10, 'west'), ('camp_tent_blue', 8, 13, 'east'), ('corpse_patient', 12, 13, 'north'), ('folding_table', 11, 12, 'north'), ('debris', 14, 14, 'north'))


def evac_0(p):
    p.road('x', 8, 13)
    p.car('school_bus', 5, 10, 'west')
    for x in (5, 8, 11, 14):
        p.put(('queue_barrier', x, 14, 'north'))
    p.put(('suitcase', 7, 15, 'north'), ('duffel_bag', 10, 16, 'east'), ('plush_bear', 12, 15, 'north'), ('loudspeaker_pole', 16, 14, 'west'), ('concrete_barrier', 3, 9, 'east'), ('concrete_barrier', 3, 12, 'east'), ('wheelchair', 14, 16, 'south'), ('scattered_id_cards', 9, 15, 'north'))


def evac_1(p):
    P.helipad(p, 11, 11)
    for (x, y, z), b in list(p.blocks.items()):
        if y == 0 and b[0] != 'stone':
            p.paint[(x, z)] = b[0]
    p.blob(11, 11, 8, 'yard')
    p.no_furniture = {c for c in p.no_furniture if (c[0] - 11) ** 2 + (c[1] - 11) ** 2 < 16}
    p.put(('portable_floodlight', 6, 5, 'south'), ('portable_floodlight', 16, 5, 'south'), ('suitcase', 8, 16, 'north'), ('suitcase', 5, 11, 'east'), ('corpse_soldier', 15, 14, 'north'), ('sandbag', 10, 18, 'north'), ('sandbag', 11, 18, 'north'), ('sandbag', 12, 18, 'north'), ('shell_casings', 12, 16, 'north'), ('blood_pool', 9, 15, 'north'))


def evac_2(p):
    p.road('z', 9, 14)
    p.blob(8, 11, 6, 'yard')
    Q.canopy(p, 3, 8, 5, 6, 'olive')
    p.car('city_bus_wrecked', 12, 5, 'north')
    p.put(('folding_table', 6, 10, 'east'), ('folding_chair', 5, 10, 'east'), ('scattered_id_cards', 8, 10, 'north'), ('notice_board', 8, 6, 'south'), ('backpack', 8, 14, 'north'), ('concrete_barrier', 10, 3, 'south'), ('concrete_barrier', 13, 3, 'south'), ('corpse_bitten', 8, 16, 'north'), ('stool', 4, 12, 'north'))


def evac_3(p):
    p.road('x', 9, 13)
    for z in (8, 14):
        p.wall_line('concrete_barrier', 5, z, 12, 'x', 'south')
    p.car('military_truck', 7, 11, 'west', True)
    p.put(('barbed_wire', 4, 8, 'north'), ('barbed_wire', 17, 14, 'north'), ('portable_toilet', 8, 6, 'south'), ('portable_toilet', 10, 6, 'south'), ('duffel_bag', 14, 16, 'north'), ('suitcase', 11, 16, 'north'), ('loudspeaker_pole', 4, 15, 'east'), ('traffic_cone', 17, 10, 'north'), ('traffic_cone', 17, 12, 'north'))


def works_0(p):
    p.road('x', 7, 14)
    for x in range(8, 14):
        for z in range(8, 11):
            p.paint[(x, z)] = 'packed_mud' if (x + z) % 3 else 'gravel'
    p.car('wheel_loader', 3, 12, 'west')
    p.wall_line('traffic_cone', 7, 7, 8, 'x', 'north', 2)
    p.wall_line('concrete_barrier', 8, 11, 6, 'x', 'south')
    p.put(('wheelbarrow', 15, 9, 'west'), ('oil_drum', 16, 13, 'north'), ('portable_toilet', 17, 8, 'west'), ('soil_bags', 11, 9, 'north'), ('portable_floodlight', 14, 13, 'north'))
    for x, z, h in ((10, 9, 1), (12, 9, 1), (12, 8, 1)):
        p.set(x, 1, z, 'cobblestone')


def works_1(p):
    p.road('z', 7, 14)
    p.car('truck_cab', 10, 4, 'north')
    for x in range(8, 12):
        for z in range(10, 13):
            if p.open(x, z):
                p.set(x, 1, z, 'andesite' if (x * z) % 3 else 'cobblestone')
                if 8 < x < 11 and z == 11:
                    p.set(x, 2, z, 'andesite')
                p.no_furniture.add((x, z))
    p.wall_line('traffic_cone', 7, 4, 12, 'z', 'north', 3)
    p.put(('wheelbarrow', 13, 11, 'south'), ('locker', 5, 9, 'east'), ('generator', 5, 12, 'east'), ('concrete_barrier', 13, 5, 'south'), ('concrete_barrier', 14, 5, 'south'), ('corpse_bitten', 13, 14, 'north'))


def works_2(p):
    p.road('x', 9, 14)
    p.blob(11, 7, 6, 'mud')
    for x0, z in ((6, 6), (6, 7)):
        for i in range(6):
            p.set(x0 + i, 1, z, M + 'industrial_pipe', axis='x')
            if z == 6:
                p.no_furniture.add((x0 + i, z))
            p.no_furniture.add((x0 + i, z))
    Q.canopy(p, 14, 4, 5, 4, 'olive')
    p.car('wheel_loader', 6, 11, 'west')
    p.put(('oil_drum', 15, 5, 'north'), ('locker', 16, 5, 'south'), ('jerry_can', 17, 6, 'north'), ('traffic_cone', 5, 14, 'north'), ('traffic_cone', 8, 14, 'north'), ('traffic_cone', 13, 14, 'north'), ('wheelbarrow', 13, 10, 'west'), ('portable_floodlight', 4, 8, 'south'))


def cargo_0(p):
    p.blob(11, 11, 8, 'yard')
    p.container(5, 5, 'J')
    P.box(p, 7, 13, 8, 'green', 'x')
    p.put(('supply_crate_green', 15, 9, 'west'), ('relief_pallet', 16, 11, 'north'), ('oil_drum', 5, 12, 'north'), ('debris', 11, 11, 'north'))


def cargo_1(p):
    p.blob(11, 11, 8, 'yard')
    P.box(p, 5, 5, 9, 'red', 'x')
    P.box(p, 5, 5, 9, 'gray', 'x', 1)
    P.box(p, 5, 10, 8, 'blue', 'z')
    p.car('truck_cab', 13, 11, 'north', True)
    p.put(('supply_crate_blue', 10, 12, 'north'), ('relief_pallet', 10, 14, 'north'), ('waste_drum', 16, 9, 'north'), ('corpse_skeleton', 10, 17, 'east'))


def cargo_2(p):
    p.road('x', 10, 14)
    p.blob(11, 8, 6, 'yard')
    trailer(p, 6, 5, 9, 'x', 'orange')
    p.car('truck_cab', 7, 12, 'west')
    p.put(('supply_crate_green', 12, 6, 'west'), ('relief_boxes', 17, 7, 'west'), ('traffic_cone', 13, 13, 'north'), ('jerry_can', 12, 10, 'north'), ('scattered_papers', 16, 9, 'north'))


def cargo_3(p):
    p.blob(11, 11, 7, 'mud')
    for i, (x, z) in enumerate(((7, 8), (9, 8), (11, 8), (13, 8), (7, 10), (13, 10), (9, 12), (11, 12))):
        p.put((['relief_pallet', 'supply_crate_blue', 'oil_drum', 'relief_pallet', 'ibc_tank', 'waste_drum', 'relief_pallet', 'oil_drum'][i], x, z, 'north'))
    Q.canopy(p, 6, 7, 9, 4, 'olive')
    p.car('offroad_tan', 8, 15, 'west', True)
    p.put(('corpse_torso', 11, 10, 'north'), ('blood_pool', 10, 10, 'north'))


def shelter_0(p):
    p.blob(11, 11, 6, 'mud')
    room = p.hut(8, 7, 7, 6, M + 'corrugated_panel', M + 'corrugated_panel', 'south')
    p.put(('camp_cot_olive', 9, 8, 'south'), ('locker', 13, 8, 'south'), ('wooden_table', 13, 10, 'west'), ('water_jugs', 12, 8, 'south'), ('oil_drum', 6, 11, 'north'))
    p.chest(9, 1, 11, 'east', M + 'chests/house')
    p.fire(11, 16)


def shelter_1(p):
    p.blob(11, 11, 7, 'mud')
    stone = lambda x, y, z: M + ('concrete_panel_mossy' if y == 1 else 'concrete_panel_stained' if p.n(x + y, z, 2, 40) > 0.5 else 'concrete_panel')
    p.hut(7, 7, 8, 7, stone, 'smooth_stone', 'east', floor='smooth_stone')
    for a in range(6, 15):
        p.prop('sandbag', a, 6, 'north')
    p.put(('military_cot', 8, 8, 'south'), ('military_cot', 10, 8, 'south'), ('ammo_crate', 13, 12, 'north'), ('folding_table', 11, 12, 'north'), ('corpse_soldier', 8, 12, 'east'), ('supply_crate_green', 16, 12, 'west'))
    for x in range(7, 15):
        for z in range(7, 14):
            if p.n(x, z, 3, 41) > 0.45:
                p.set(x, 5, z, 'moss_carpet')


def shelter_2(p):
    p.blob(11, 11, 6, 'mud')
    p.container(6, 8, 'b')
    for x, z in ((8, 13), (9, 13), (10, 13), (12, 13)):
        p.put(('sandbag', x, z, 'north'))
    p.put(('oil_drum', 16, 8, 'north'), ('trash_bin', 16, 13, 'north'))
    p.fire(17, 10)


def shelter_3(p):
    p.blob(11, 11, 6, 'mud')
    plank = lambda x, y, z: 'spruce_planks' if p.n(x + y, z, 2, 42) < 0.55 else 'oak_planks'
    p.hut(8, 8, 6, 6, plank, lambda x, z: 'spruce_planks', 'north')
    for x, y, z in ((13, 4, 12), (13, 4, 13), (12, 4, 13), (13, 3, 13), (13, 2, 13)):
        p.set(x, y, z, None)
    p.put(('blanket_pile', 9, 12, 'north'), ('corpse_torso', 12, 11, 'west'), ('backpack', 12, 9, 'west'), ('blood_pool', 11, 10, 'north'), ('debris', 14, 14, 'north'), ('bear_trap', 11, 6, 'north'))
    p.fallen(15, 10, 3, 'z')


KINDS = {
    'car_crash': (['car_%d' % i for i in range(5)], 'road', (0, 2), 5, None),
    'truck_crash': (['truck_%d' % i for i in range(4)], 'road', (0, 3), 4, None),
    'heli_crash': (['heli_%d' % i for i in range(3)], 'burn', (0, 3), 2, 1400),
    'plane_crash': (['plane_%d' % i for i in range(3)], 'burn', (0, 2), 2, 1400),
    'small_camp': (['camp_%d' % i for i in range(5)], 'mud', (0, 2), 4, None),
    'aid_point': (['aid_%d' % i for i in range(4)], 'yard', (0, 3), 3, None),
    'evac_point': (['evac_%d' % i for i in range(4)], 'yard', (1, 4), 3, None),
    'road_works': (['works_%d' % i for i in range(3)], 'mud', (0, 2), 3, None),
    'cargo_spot': (['cargo_%d' % i for i in range(4)], 'yard', (0, 2), 3, None),
    'small_shelter': (['shelter_%d' % i for i in range(4)], 'mud', (0, 2), 3, None),
}


def build_all():
    entries = []
    for k, (kind, (names, soil, mobs, weight, spacing)) in enumerate(KINDS.items()):
        for i, n in enumerate(names):
            p = Spot(n, 12000 + k * 100 + i, soil)
            globals()[n](p)
            p.close((11, 1, 19) if p.rooms else None)
        w = os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/micro', kind + '.json')
        os.makedirs(os.path.dirname(w), exist_ok=True)
        json.dump({'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': M + 'micro/' + n, 'processors': 'minecraft:empty', 'projection': 'rigid'}} for n in names]}, open(w, 'w'), indent=2)
        s = {'type': 'deadmeridian:flat_jigsaw', 'biomes': '#deadmeridian:has_structure/surface_ruins', 'step': 'surface_structures', 'spawn_overrides': {}, 'terrain_adaptation': 'beard_thin', 'start_pool': M + 'micro/' + kind,
             'size': 1, 'max_distance_from_center': 32, 'max_slope': 4, 'floor_offset': 1,
             'distribution': {'family': kind, 'category': 'micro', 'rarity': 'common', 'extent': 11, 'family_spacing': spacing or 550, 'variants': len(names), 'terrain': 'rolling', 'exempt': ['budget']},
             'population': {'min': mobs[0], 'max': mobs[1], 'specials': 0.0}}
        root = os.path.join(BUILDINGS_DATA, '..', 'deadmeridian/worldgen')
        json.dump(s, open(os.path.join(root, 'structure', kind + '.json'), 'w'), indent=2)
        entries.append({'structure': ID + kind, 'weight': weight})
    json.dump({'structures': entries, 'placement': {'type': 'deadmeridian:distributed', 'spacing': 11, 'separation': 3, 'salt': 61840277}}, open(os.path.join(root, 'structure_set/micro_sites.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_all()
