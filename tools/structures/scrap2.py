import collections
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kit
from arch import Site
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, VEHICLE_SIZES, Struct, footprint, full
from radio2 import Tower

HUB, SW, SD = 35, 60, 25
JX = SW - HUB + HUB // 2
M = 'deadmeridian:'
JIG = 'deadmeridian:scrapyard_sector'
LOOT = 'deadmeridian:chests/scrapyard'
OFFICE = 'deadmeridian:chests/scrapyard_office'
RUST = [M + 'rusted_panel', 'brown_terracotta', M + 'scrap_bale', M + 'rusted_panel', 'orange_terracotta', M + 'corrugated_panel']
STEEL = ['polished_basalt', M + 'scrap_bale', 'tuff', 'cyan_terracotta', M + 'steel_truss', 'gray_terracotta']
TIRE = ['black_concrete', 'black_terracotta', 'blackstone', 'polished_blackstone', 'black_concrete']
BOXES = ['red', 'blue', 'green', 'orange', 'gray']
SMALL = ['sedan_crashed', 'sedan_burnt', 'hatchback_stripped', 'hatchback_overgrown', 'sedan_blue', 'taxi']
JUNK = ['debris', 'debris', 'broken_glass', 'oil_drum', 'jerry_can', 'trash_bin', 'shopping_cart', 'dead_leaves', 'dead_leaves']
COLORS.update({M + 'container_red': (150, 46, 36), M + 'container_blue': (38, 78, 128), M + 'container_green': (62, 100, 64), M + 'container_orange': (196, 104, 36), M + 'container_gray': (112, 116, 118),
               M + 'container_door': (100, 104, 106), M + 'rusted_panel': (128, 76, 48), M + 'corrugated_panel': (134, 112, 96), M + 'scrap_bale': (104, 98, 94), M + 'steel_truss': (150, 120, 60),
               M + 'conveyor_belt': (40, 40, 42), M + 'city_bus_wrecked': (130, 60, 50), M + 'garbage_truck': (60, 110, 60), M + 'wheel_loader': (230, 180, 40), M + 'sedan_blue': (60, 90, 160),
               M + 'sedan_crashed': (150, 40, 40), M + 'sedan_burnt': (60, 52, 48), M + 'hatchback_stripped': (160, 160, 158), M + 'hatchback_overgrown': (70, 110, 60), M + 'taxi': (230, 190, 40),
               M + 'offroad_flipped': (120, 110, 80), M + 'suv_black_burnt': (40, 36, 34), M + 'city_bus': (190, 190, 200), M + 'ibc_tank': (220, 224, 228), M + 'waste_drum': (200, 180, 30),
               M + 'barbed_wire': (120, 110, 100), 'dead_bush': (120, 90, 50), 'packed_mud': (142, 106, 79), 'blackstone': (42, 36, 41)})


class Yard(Tower):
    def __init__(self, name, sx, sy, sz, seed, v):
        Site.__init__(self, 'scrapyard/' + name, sx, sy, sz, seed)
        self.loot, self.v = LOOT, v
        self.mask, self.outer, self.windows, self.boards, self.chests, self.climb = set(), [], [], [], 0, []
        self.jigs = []
        for x in range(sx):
            for z in range(sz):
                n, m = self.n(x, z, 5, 3), self.n(x, z, 2, 12)
                b = 'brown_terracotta' if n < 0.16 else 'gravel' if n > 0.6 else 'tuff' if m > 0.86 else 'packed_mud'
                self.set(x, 0, z, b)

    def m(self, x, w=1):
        return x if self.v == 0 else 59 - x - (w - 1)

    def lane(self, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, 0, z, 'gravel' if self.chance(0.86) else 'packed_mud')
                self.no_furniture.add((x, z))

    def pave(self, x0, z0, x1, z1, block='smooth_stone'):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, 0, z, block if self.chance(0.88) else 'cracked_stone_bricks')

    def fence(self, gap):
        sx, _, sz = self.size
        for x, z in [(x, 0) for x in range(sx)] + [(0, z) for z in range(1, sz)]:
            i = x if z == 0 else z
            if z == 0 and gap[0] <= x <= gap[1]:
                continue
            post = i % 4 == 0 or z == 0 and x in (gap[0] - 1, gap[1] + 1)
            for y in (1, 2, 3):
                self.set(x, y, z, 'andesite_wall' if post else 'iron_bars')
            if post:
                self.mod('barbed_wire', x, 4, z, 'north')

    def warn(self, x, z=0):
        for y in (1, 2, 3):
            self.set(x, y, z, None)
            self.set(x, y, z + 1, 'polished_basalt', axis='y')
        self.set(x, 4, z, None)
        self.mod('radiation_sign', x, 2, z, 'north')
        self.keep.add((x, 2, z))

    def banner(self, x, z, f):
        bx, bz = STEP[OPP[f]]
        for cx, cy, cz in self.cells(x, 2, z, f, footprint('banner_quarantine')):
            self.set(cx + bx, cy, cz + bz, 'polished_basalt', axis='y')
            self.set(cx + bx, 1, cz + bz, 'polished_basalt', axis='y')
            for y in (1, cy):
                self.set(cx, y, cz, None)
            self.no_furniture |= {(cx, cz), (cx + bx, cz + bz)}
        self.mod('banner_quarantine', x, 2, z, f)

    def pole(self, x, z, f, lit=True):
        if all(self.get(x, y, z) is None for y in range(1, 6)):
            self.mod('street_lamp', x, 1, z, f, lit='true' if lit else 'false')
            self.no_furniture.add((x, z))

    def pile(self, cx, cz, rx, rz, h, mats, salt=0):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                if not (1 <= x < self.size[0] and 1 <= z < self.size[2]):
                    continue
                d = math.hypot((x - cx) / rx, (z - cz) / rz)
                top = int(round(h * (1 - d * d) + (self.n(x, z, 2, 17 + salt) - 0.5) * 2))
                if d > 1 or top < 1 or (x, z) in self.no_furniture:
                    continue
                for y in range(1, top + 1):
                    if self.get(x, y, z) is None:
                        k = self.n(x + y * 3, z - y * 2, 2, 23 + salt)
                        self.set(x, y, z, mats[int(k * 0.999 * len(mats))] if not self.chance(0.15) else self.R.choice(mats))
                if self.get(x, top + 1, z) is None and (self.get(x, top, z) or '') and full(self.get(x, top, z)):
                    r = self.R.random()
                    if r < 0.12:
                        self.set(x, top + 1, z, 'iron_bars')
                    elif r < 0.2:
                        self.set(x, top + 1, z, 'iron_trapdoor', facing=self.R.choice(HORIZ), half='bottom', open='false', powered='false', waterlogged='false')
                    elif r < 0.25:
                        self.set(x, top + 1, z, M + 'industrial_pipe', axis=self.R.choice('xz'))
                    elif r < 0.3:
                        self.mod('debris', x, top + 1, z, self.R.choice(HORIZ))

    def bales(self, x0, z0, w, d, h):
        for x in range(x0, x0 + w):
            for z in range(z0, z0 + d):
                top = h - (1 if self.chance(0.25) else 0)
                for y in range(1, top + 1):
                    if self.get(x, y, z) is None:
                        self.set(x, y, z, M + 'scrap_bale' if not self.chance(0.1) else M + 'rusted_panel')

    def wreck(self, name, x, z, f, y=1):
        W, H, L = VEHICLE_SIZES[name]
        cells = [(x + o[0], z + o[1]) for k in range(L) for i in range(W) for o in [kit.turn(f, i - (W - 1) // 2, k)]]
        for cx, cz in cells:
            below = self.get(cx, y - 1, cz)
            if not (1 <= cx < self.size[0] and 1 <= cz < self.size[2]) or below is None or any(self.get(cx, y + j, cz) is not None for j in range(H)):
                return False
        self.vehicle(name, x, y, z, f)
        self.no_furniture |= set(cells)
        return True

    def tower_of(self, x, z, f, levels):
        last = None
        for lv in range(levels):
            name = self.R.choice([n for n in SMALL if n != last])
            if not self.wreck(name, x, z, f, 1 + 2 * lv):
                break
            last = name

    def crate(self, x0, z0, length, color, along='x', level=0, hollow=False, door=None):
        for i in range(length):
            for j in range(3):
                x, z = (x0 + i, z0 + j) if along == 'x' else (x0 + j, z0 + i)
                end, side = i in (0, length - 1), j in (0, 2)
                if level == 0:
                    self.no_furniture.add((x, z))
                    self.mask.add((x, z))
                for dy in range(3):
                    y = 1 + level * 3 + dy
                    mouth = door is not None and i == (0 if door == 'start' else length - 1) and not side
                    if hollow and dy < 2 and (not end and not side or mouth):
                        self.set(x, y, z, None)
                        continue
                    rail = ('none', 'none', 'top')[dy] if hollow and dy else ('bottom', 'none', 'top')[dy]
                    gate = end and not side and dy < 2
                    self.set(x, y, z, M + ('container_door' if gate else 'container_' + color), rail=rail, post=str(end and side).lower())

    def shed(self, x0, z0, x1, z1, h, back='north'):
        self.pave(x0, z0, x1, z1)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.mask.add((x, z))
                frame = x in (x0, x1) and z in (z0, z1) or z in (z0, z1) and (x - x0) % 5 == 0
                wall = z == (z0 if back == 'north' else z1) or x == x0
                for y in range(1, h):
                    if frame:
                        self.set(x, y, z, M + 'steel_truss')
                    elif wall and y < h and not (y > 1 and self.chance(0.04)):
                        self.set(x, y, z, M + ('corrugated_panel' if (x + z) % 5 else 'rusted_panel'))
        for x in range(x0 - 1, x1 + 2):
            for z in range(max(1, z0 - 1), z1 + 2):
                if not self.chance(0.05) or x in (x0, x1):
                    self.set(x, h, z, M + ('corrugated_panel' if x % 4 else 'rusted_panel'))

    def goods(self, items):
        for name, x, z, f in items:
            if self.get(x, 1, z) is None and full(self.get(x, 0, z)):
                if name in ('locker', 'store_shelf', 'server_rack', 'vending_machine'):
                    self.tall(name, x, 1, z, f)
                else:
                    self.mod(name, x, 1, z, f, **({'lit': 'false'} if name in ('generator', 'lcd_tv') else {}))
                self.keep.add((x, 1, z))
                self.no_furniture.add((x, z))

    def heaps(self, count, box):
        x0, z0, x1, z1 = box
        made = []
        for _ in range(400):
            if len(made) >= count:
                break
            x, z = self.R.randint(x0 + 3, x1 - 3), self.R.randint(z0 + 3, z1 - 2)
            area = [(x + dx, z + dz) for dx in range(-3, 4) for dz in range(-3, 4)]
            if any((c in self.no_furniture or c in self.mask or self.get(c[0], 1, c[1]) is not None) for c in area):
                continue
            kind = ['pile', 'bales', 'drums', 'steel', 'tires', 'pipes'][len(made) % 6]
            if kind in ('pile', 'steel', 'tires'):
                self.pile(x, z, 2.8, 2.4, self.R.randint(2, 4), {'pile': RUST, 'steel': STEEL, 'tires': TIRE}[kind], len(made))
            elif kind == 'bales':
                self.bales(x - 1, z - 1, 3, 2, self.R.randint(2, 3))
            elif kind == 'pipes':
                for dz, dy in ((-1, 1), (0, 1), (1, 1), (0, 2)):
                    for dx in range(-2, 3):
                        self.set(x + dx, dy, z + dz, M + 'industrial_pipe', axis='x')
            else:
                self.goods([('oil_drum', x - 1, z, 'north'), ('oil_drum', x, z, 'north'), ('ibc_tank', x + 1, z, 'north'), ('oil_drum', x, z - 1, 'north'), ('jerry_can', x + 1, z + 1, 'north')])
            made.append((x, z))
            self.no_furniture |= set(area)

    def loose(self, count, box):
        x0, z0, x1, z1 = box
        for _ in range(count):
            x, z = self.R.randint(x0, x1), self.R.randint(z0, z1)
            if self.get(x, 1, z) is None and (x, z) not in self.mask and (x, z) not in self.no_furniture:
                self.mod(self.R.choice(JUNK), x, 1, z, self.R.choice(HORIZ))

    def weeds(self):
        for x in range(1, self.size[0]):
            for z in range(1, self.size[2]):
                if self.get(x, 1, z) is not None or (x, z) in self.mask:
                    continue
                g, r = self.get(x, 0, z), self.R.random()
                if g == 'brown_terracotta' and r < 0.22:
                    self.set(x, 1, z, 'dead_bush')
                elif g in ('packed_mud', 'tuff') and r < 0.035:
                    self.set(x, 1, z, 'moss_carpet')
                elif r < 0.012:
                    self.mod('dead_leaves', x, 1, z, self.R.choice(HORIZ))

    def socket(self, x, z, front, pool):
        self.jigs.append((x, z, front, pool))
        for y in (1, 2, 3):
            self.set(x, y, z, None)

    def deliver(self):
        for x, z, *_ in self.jigs:
            self.set(x, 1, z, None)
        self.weeds()
        for x, z, *_ in self.jigs:
            self.set(x, 1, z, None)
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check()
        report['car'] = sum(1 for n, _ in self.blocks.values() if n[13:] in VEHICLE_SIZES) // 12
        report['chests'] = [self.nbt[k]['LootTable'].split('/')[1] for k in self.nbt if self.get(*k) == 'chest']
        report['value'] = {n: c for n, c in collections.Counter(n for n, _ in self.blocks.values()).items() if 'copper' in n or n in ('iron_block', 'anvil', 'damaged_anvil', 'hopper', 'lightning_rod', 'cauldron', 'rail')}
        report['soil'] = sum(1 for n, _ in self.blocks.values() if n in ('grass_block', 'dirt', 'coarse_dirt', 'mud', 'moss_block', 'podzol', 'rooted_dirt'))
        report['warn'] = sum(1 for n, _ in self.blocks.values() if n in (M + 'radiation_sign', M + 'banner_quarantine'))
        self.nbt = {k: d for k, d in self.nbt.items() if self.get(*k) == 'chest'}
        self.fill_air()
        for x, z, front, pool in self.jigs:
            self.set(x, 1, z, 'jigsaw', orientation=front + '_up')
            self.nbt[(x, 1, z)] = {'id': 'minecraft:jigsaw', 'name': JIG, 'target': JIG, 'pool': pool, 'joint': 'rollable', 'final_state': 'minecraft:air', 'selection_priority': 0, 'placement_priority': 0}
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report


def sector(name, v, seed, gap):
    p = Yard('%s_%d' % (name, v), SW, 14, SD, seed, v)
    p.lane(1, 19, SW - 1, SD - 1)
    p.lane(gap[0], 0, gap[1], 18)
    p.fence(gap)
    p.warn(gap[0] - 2)
    p.warn(gap[1] + 2)
    p.banner(gap[1] + 3, 18, 'south')
    p.gap = gap
    p.entry = (30, 1, 21)
    p.socket(JX, SD - 1, 'south', 'minecraft:empty')
    return p


def done(p, junk=26):
    for x, z in ((13, 18), (SW - 14, 18)):
        p.pole(x, z, 'south', p.chance(0.6))
    p.heaps(8, (1, 1, SW - 1, 19))
    p.loose(junk, (2, 2, SW - 3, 18))
    return p


def car_stacks(v, seed):
    p = sector('car_stacks', v, seed, (27, 29) if v == 0 else (36, 38))
    if v == 0:
        for x0 in (3, 14, 34, 45):
            for k, levels in enumerate(p.R.choice([(3, 2, 3), (2, 3, 2), (3, 3, 1)])):
                p.tower_of(x0 + 3 * k, 3, 'north', levels)
        for x0 in (6, 40):
            for k, levels in enumerate((1, 2, 1, 1)):
                p.tower_of(x0 + 3 * k, 11, 'north', levels)
        p.pile(21, 12, 3.4, 3, 3, RUST, 4)
        p.wreck('wheel_loader', 53, 10, 'north')
        p.bales(34, 11, 4, 2, 2)
        p.goods([('corpse_bitten', 20, 8, 'north'), ('blood_pool', 21, 8, 'north'), ('oil_drum', 25, 5, 'north'), ('oil_drum', 25, 6, 'north'), ('traffic_cone', 31, 14, 'north')])
        p.chest(24, 1, 4, 'south', LOOT)
    else:
        p.wreck('city_bus_wrecked', 3, 4, 'west')
        p.wreck('school_bus_burnt', 15, 4, 'west')
        p.wreck('city_bus', 40, 4, 'west')
        p.wreck('garbage_truck', 4, 10, 'west')
        p.wreck('truck_cab', 15, 11, 'west')
        p.wreck('truck_cab', 21, 10, 'west')
        for k, levels in enumerate((2, 3, 2)):
            p.tower_of(41 + 3 * k, 9, 'north', levels)
        for k, levels in enumerate((3, 2)):
            p.tower_of(53 + 3 * k, 3, 'north', levels)
        for k in range(2):
            p.tower_of(53 + 3 * k, 10, 'north', 1 + k)
        p.pile(30, 5, 3.4, 3, 3, STEEL, 9)
        p.pile(10, 15, 5, 2.2, 2, TIRE, 2)
        p.goods([('corpse_torso', 28, 11, 'north'), ('blood_pool', 29, 11, 'north'), ('jerry_can', 33, 13, 'north'), ('oil_drum', 50, 13, 'north')])
        p.chest(51, 1, 5, 'south', LOOT)
    return done(p)


def crusher(v, seed):
    p = sector('crusher', v, seed, (4, 6) if v == 0 else (53, 55))
    x0 = 26
    p.pave(x0 - 12, 5, x0 + 10, 12)
    for x in range(x0, x0 + 9):
        for z in range(5, 13):
            p.mask.add((x, z))
            p.no_furniture.add((x, z))
            rim = z in (5, 12)
            for y in range(1, 8):
                if x in (x0, x0 + 4, x0 + 8) and rim:
                    p.set(x, y, z, 'yellow_concrete' if y % 3 else 'black_concrete')
                elif rim and y in (1, 2):
                    p.set(x, y, z, M + 'rusted_panel')
            p.set(x, 8, z, M + 'corrugated_panel' if not rim else 'yellow_concrete')
    for x in range(x0 + 2, x0 + 7):
        for z in range(7, 11):
            p.set(x, 5, z, 'black_concrete' if (x + z) % 2 else 'yellow_concrete')
            if x in (x0 + 2, x0 + 6) and z in (7, 10):
                for y in (6, 7):
                    p.set(x, y, z, 'polished_basalt', axis='y')
    p.wreck('sedan_crashed', x0 + 4, 8, 'north')
    for x in range(x0 - 12, x0 + 1):
        if not x0 - 8 <= x <= x0 - 7:
            for z in (8, 9):
                p.mod('conveyor_belt', x, 1, z, 'east')
                p.no_furniture.add((x, z))
                p.keep.add((x, 1, z))
    p.bales(x0 + 12, 4, 3, 3, 4)
    p.bales(x0 + 17, 4, 3, 3, 3)
    if v == 0:
        p.bales(x0 + 12, 10, 8, 2, 3)
        p.pile(52, 8, 5, 5, 5, RUST, 5)
        p.tower_of(x0 - 12, 13, 'north', 2)
        p.tower_of(x0 - 15, 13, 'north', 1)
        p.wreck('wheel_loader', x0 - 10, 3, 'west') or p.wreck('wheel_loader', 12, 2, 'north')
    else:
        p.pile(8, 8, 5.5, 5, 5, STEEL, 5)
        p.bales(x0 + 22, 4, 3, 9, 2)
        for k in range(3):
            p.tower_of(x0 - 14 + 3 * k, 13, 'north', (1, 2, 2)[k])
        p.wreck('wheel_loader', x0 + 13, 11, 'west')
    bx, bz = x0 + 1, 14
    for x in range(bx, bx + 6):
        for z in range(bz, bz + 4):
            edge = x in (bx, bx + 5) or z in (bz, bz + 3)
            p.mask.add((x, z))
            p.no_furniture.add((x, z))
            p.set(x, 0, z, 'smooth_stone')
            p.set(x, 4, z, M + 'corrugated_panel')
            for y in (1, 2, 3):
                if edge and not (z == bz + 3 and x == bx + 3 and y < 3):
                    p.set(x, y, z, 'glass_pane' if y == 2 and bx < x < bx + 5 and z == bz else 'white_terracotta')
    p.goods([('control_panel', bx + 1, bz + 1, 'south'), ('control_panel', bx + 2, bz + 1, 'south')])
    p.chest(bx + 4, 1, bz + 1, 'west', LOOT)
    p.mod('flickering_lamp', bx + 2, 3, bz + 2, 'north', lit='true')
    p.goods([('corpse_axe', x0 - 3, 14, 'north'), ('blood_pool', x0 - 4, 13, 'north'), ('oil_drum', x0 + 9, 14, 'north'), ('oil_drum', x0 + 10, 14, 'north'), ('jerry_can', x0 + 9, 15, 'north')])
    return done(p)


CABIN = ["##%%##%%##-##", "#NNNNN#KK#HH#", "%NNNNN#KK#HH#", "%NNNNNDKK#HH#", "#NNNNN#KKDHH#", "#NNNNN#KK####", "##D%%##%%#   "]


def office(v, seed):
    p = sector('office', v, seed, (26, 33))
    for x in (25, 34):
        for y in range(1, 6):
            p.set(x, y, 0, 'gray_concrete' if y < 5 else 'yellow_concrete')
    p.goods([('concrete_barrier', 27, 3, 'north'), ('traffic_cone', 31, 4, 'north'), ('traffic_cone', 29, 6, 'north')])
    ox = 4 if v == 0 else 41
    p.plan(0, 5, ox, 4, CABIN, lambda x, dy, z: 'gray_concrete' if dy <= 1 else 'white_terracotta', inner='white_concrete', floor='smooth_stone', floors={'N': 'oak_planks', 'H': 'polished_diorite'}, front='spruce_door', door='birch_door')
    for (x, z), ch in p.outer[-1][3].items():
        if ch != ' ':
            p.set(x, 5, z, M + 'corrugated_panel')
    p.loot = OFFICE
    for room in p.rooms:
        if room.kind == 'N':
            p.study(room)
            if not any(d['LootTable'] == OFFICE for d in p.nbt.values()):
                p.run(room, ['chest']) or p.run(room, ['chest'], False)
            p.some(room, ['locker', 'trash_bin'], 2)
        elif room.kind == 'K':
            p.run(room, ['fridge', 'kitchen_counter']) or p.run(room, ['fridge'])
            p.loot = LOOT
            p.run(room, ['chest']) or p.run(room, ['chest'], False)
            p.loot = OFFICE
        else:
            p.run(room, ['toilet'])
            p.run(room, ['kitchen_sink'])
        p.lights(room, step=3)
        p.mood(room, 'looted')
    p.loot = LOOT
    sx = 38 if v == 0 else 8
    p.pave(sx, 10, sx + 11, 14, 'polished_andesite')
    p.wreck('truck_cab', sx + 4, 12, 'west')
    for x in (sx, sx + 11):
        for y in (1, 2, 3):
            p.set(x, y, 9, 'yellow_concrete' if y % 2 else 'black_concrete')
    bx = 36 if v == 0 else 21
    for x in range(bx, bx + 4):
        for z in range(2, 6):
            p.mask.add((x, z))
            p.no_furniture.add((x, z))
            p.set(x, 0, z, 'smooth_stone')
            p.set(x, 4, z, M + 'corrugated_panel')
            for y in (1, 2, 3):
                if (x in (bx, bx + 3) or z in (2, 5)) and not (z == 5 and x == bx + 1 and y < 3):
                    p.set(x, y, z, 'glass_pane' if y == 2 and z == 2 and bx < x < bx + 3 else 'white_concrete')
    p.goods([('metal_table', bx + 2, 3, 'north'), ('trash_bin', bx + 2, 4, 'north')])
    if v == 0:
        p.pile(50, 5, 5, 3.6, 4, RUST, 2)
        p.bales(53, 12, 4, 4, 3)
        p.crate(5, 13, 8, 'blue')
        p.wreck('sedan_blue', 18, 13, 'north')
        p.wreck('hatchback_stripped', 21, 13, 'north')
    else:
        p.pile(11, 5, 6, 3.6, 4, STEEL, 2)
        p.bales(3, 12, 3, 5, 3)
        p.crate(44, 13, 8, 'orange')
        p.wreck('taxi', 37, 13, 'north')
        p.wreck('sedan_burnt', 55, 13, 'north')
    p.pole(24, 3, 'east', True)
    return done(p, 18)


def tires(v, seed):
    p = sector('tires', v, seed, (29, 31) if v == 0 else (21, 23))
    if v == 0:
        p.pile(14, 9, 9, 6.5, 7, TIRE, 1)
        p.pile(24, 5, 2.6, 2.6, 2, TIRE, 3)
        tx, bx = 41, 36
    else:
        p.pile(47, 8, 6.5, 5.5, 6, TIRE, 1)
        p.pile(34, 7, 5, 4.5, 4, TIRE, 3)
        p.pile(53, 15, 4, 2.4, 2, TIRE, 6)
        tx, bx = 5, 12
    for x in range(tx, tx + 12):
        for y in range(1, 6):
            for z in range(3, 8):
                d = (y - 3.0) ** 2 + (z - 5) ** 2
                if d <= 5.2:
                    p.set(x, y, z, M + 'rusted_panel' if p.chance(0.12) else 'red_concrete' if x in (tx + 3, tx + 8) else 'white_concrete')
                    p.mask.add((x, z))
                    p.no_furniture.add((x, z))
    for x in (tx + 1, tx + 5, tx + 10):
        for z in (3, 7):
            p.set(x, 1, z, 'gray_concrete')
            p.set(x, 2, z, 'gray_concrete')
    p.set(tx + 4, 6, 5, M + 'industrial_pipe', axis='y')
    for x in range(tx - 1, tx + 13):
        p.set(x, 0, 9, 'yellow_concrete' if x % 2 else 'black_concrete')
    drums = [('oil_drum', tx + k, 11 + k % 2, 'north') for k in range(0, 10, 2)] + [('ibc_tank', tx + 1, 13, 'north'), ('ibc_tank', tx + 2, 13, 'north'), ('ibc_tank', tx + 5, 13, 'north'), ('jerry_can', tx + 8, 13, 'north')]
    p.goods(drums)
    p.chest(tx + 11, 1, 11, 'south', LOOT)
    for dx in range(-4, 5):
        for dz in range(-2, 3):
            if math.hypot(dx, dz * 1.5) < 4.2 and (bx + dx, 14 + dz) not in p.mask:
                p.set(bx + dx, 0, 15 + dz, 'blackstone' if p.chance(0.6) else 'black_terracotta')
    if v == 0:
        p.wreck('sedan_burnt', 33, 13, 'north')
        p.goods([('corpse_skeleton', 37, 15, 'north')])
        p.crate(47, 14, 9, 'red')
    else:
        p.wreck('suv_black_burnt', 15, 13, 'north')
        p.goods([('corpse_skeleton', 19, 15, 'north')])
        p.crate(26, 12, 8, 'green')
    return done(p, 22)


def containers(v, seed):
    p = sector('containers', v, seed, (28, 30) if v == 0 else (25, 27))
    c = p.R.sample(BOXES, 5) + p.R.sample(BOXES, 5)
    if v == 0:
        for k, (z, levels) in enumerate(((3, 3), (7, 2), (14, 1))):
            for lv in range(levels):
                p.crate(3 + (k % 2) * 2, z, 9, c[k * 2 + lv], level=lv)
        p.crate(15, 3, 9, c[6], hollow=True, door='end')
        p.crate(15, 3, 9, c[7], level=1)
        p.chest(17, 1, 4, 'east', LOOT)
        p.crate(16, 10, 8, c[8])
        sx = 35
    else:
        for k, z in enumerate((4, 8, 13)):
            p.crate(37, z, 9, c[k])
            if k != 1:
                p.crate(48, z, 9, c[k + 3])
            if k == 0:
                p.crate(42, z, 9, c[6], level=1)
        p.crate(48, 8, 9, c[7], hollow=True, door='start')
        p.chest(55, 1, 9, 'west', LOOT)
        for x in (34, 58):
            for z in (3, 17):
                for y in range(1, 11):
                    p.set(x, y, z, 'yellow_concrete' if y % 4 else 'black_concrete')
            for z in range(3, 18):
                p.set(x, 11, z, 'yellow_concrete')
        for x in range(34, 59):
            p.set(x, 12, 9, 'yellow_concrete')
            p.set(x, 12, 10, M + 'steel_truss')
        for y in (9, 10, 11):
            p.set(46, y, 9, 'chain', axis='y', waterlogged='false')
        p.mod('crane_hook', 46, 8, 9, 'north')
        sx = 4
    p.shed(sx, 4, sx + 15, 12, 6)
    p.wreck('hatchback_stripped', sx + 9, 7, 'north')
    p.goods([('metal_table', sx + 2, 5, 'south'), ('metal_table', sx + 3, 5, 'south'), ('metal_table', sx + 4, 5, 'south'), ('store_shelf', sx + 6, 5, 'south'), ('store_shelf', sx + 7, 5, 'south'), ('locker', sx + 11, 5, 'south'),
             ('generator', sx + 13, 5, 'south'), ('oil_drum', sx + 1, 10, 'east'), ('jerry_can', sx + 1, 9, 'east'), ('oil_drum', sx + 1, 11, 'east'), ('corpse_hazmat', sx + 1, 7, 'east')])
    p.chest(sx + 14, 1, 11, 'west', LOOT)
    for x in (sx + 4, sx + 11):
        p.mod('flickering_lamp', x, 5, 8, 'north', lit='true')
    p.bales(sx + 3, 15, 5, 2, 2)
    p.bales(sx + 10, 15, 3, 2, 3)
    return done(p, 20)


def bays(v, seed):
    p = sector('bays', v, seed, (28, 31))
    kinds = ['hot', 'beams', 'rust', 'white', 'screens', 'bales'] if v == 0 else ['tires', 'white', 'steel', 'bales', 'hot', 'beams']
    for i, x0 in enumerate((2, 11, 20, 33, 42, 51)):
        x1 = x0 + 7
        p.pave(x0, 3, x1, 13)
        for z in range(3, 12):
            for x in (x0, x1):
                for y in range(1, 4 if z < 9 else 3):
                    p.set(x, y, z, M + p.R.choice(['concrete_panel', 'concrete_panel', 'concrete_panel_stained', 'concrete_panel_cracked']))
        for x in range(x0, x1 + 1):
            for y in (1, 2, 3):
                p.set(x, y, 3, M + p.R.choice(['concrete_panel', 'concrete_panel', 'concrete_panel_mossy']))
        for x in range(x0, x1 + 1):
            p.set(x, 0, 13, 'yellow_concrete' if x % 2 else 'black_concrete')
        kind, cx = kinds[i], x0 + 3.5
        if kind in ('rust', 'steel', 'tires'):
            p.pile(cx, 6, 3.3, 4, 4, {'rust': RUST, 'steel': STEEL, 'tires': TIRE}[kind], i)
        elif kind == 'beams':
            for lv, rows in enumerate(((4, 6, 8), (4, 6), (5,))):
                for z in rows:
                    for x in range(x0 + 1, x1):
                        p.set(x, 1 + lv, z, 'polished_basalt', axis='x') if lv < 2 else p.set(x, 3, z, M + 'industrial_pipe', axis='x')
            for x in range(x0 + 1, x1):
                p.set(x, 2, 5, 'polished_basalt', axis='x')
        elif kind == 'white':
            p.pile(cx, 5, 3, 2.4, 2, ['white_concrete', 'light_gray_concrete', 'white_terracotta'], i)
            for x, z in ((x0 + 1, 8), (x0 + 3, 8), (x0 + 2, 10), (x0 + 5, 9), (x0 + 6, 8)):
                if p.get(x, 1, z) is None:
                    p.mod(p.R.choice(['ac_unit', 'stove', 'ac_unit']), x, 1, z, 'south')
        elif kind == 'screens':
            for x in range(x0 + 1, x1):
                for z in (4, 5, 6):
                    if p.chance(0.75):
                        p.set(x, 1, z, M + 'scrap_bale')
                        if p.chance(0.5):
                            p.mod(p.R.choice(['broken_lcd_tv', 'computer_monitor']), x, 2, z, 'south', lit='false')
            p.goods([('server_rack', x0 + 2, 8, 'south'), ('server_rack', x0 + 5, 8, 'south')])
        elif kind == 'bales':
            p.bales(x0 + 1, 4, 3, 3, 3)
            p.bales(x0 + 4, 4, 3, 5, 2)
        else:
            spot(p, x0 + 4, 7)
            p.pile(x0 + 2.5, 5, 2, 2, 2, RUST, i)
            p.mod('blood_writing_do_not_open', x0 + 4, 2, 4, 'south')
            p.goods([('waste_drum', x0 + 6, 5, 'west'), ('waste_drum', x0 + 6, 6, 'west'), ('corpse_irradiated', x0 + 2, 10, 'north')])
            for x in range(x0 + 1, x1, 2):
                p.mod('traffic_cone', x, 1, 14, 'north')
    p.chest(22 if v == 0 else 43, 1, 10, 'south', LOOT)
    p.wreck('wheel_loader', 24, 14, 'west') if v == 0 else p.wreck('garbage_truck', 46, 16, 'west')
    p.goods([('oil_drum', 15, 16, 'north'), ('shopping_cart', 38, 16, 'north')])
    return done(p, 16)


def spot(p, cx, cz):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            d = math.hypot(dx, dz)
            if d < 0.8:
                p.set(cx + dx, 0, cz + dz, 'verdant_froglight', axis='y')
                p.set(cx + dx, 1, cz + dz, 'lime_stained_glass')
            elif d < 2.3 and p.chance(0.7):
                p.set(cx + dx, 0, cz + dz, p.R.choice(['lime_terracotta', 'green_terracotta']))
            p.no_furniture.add((cx + dx, cz + dz))


def crane(p, bx, bz, reach):
    for y in range(0, 21):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                corner = dx and dz
                if y == 0:
                    p.set(bx + dx, 0, bz + dz, 'smooth_stone')
                elif corner:
                    p.set(bx + dx, y, bz + dz, 'yellow_concrete' if y % 6 else 'black_concrete')
                elif (dx or dz) and y % 2 == 0 or y == 20:
                    p.set(bx + dx, y, bz + dz, M + 'steel_truss' if y < 20 else 'yellow_concrete')
                p.mask.add((bx + dx, bz + dz))
                p.no_furniture.add((bx + dx, bz + dz))
    for x in range(bx - 5, bx + reach + 1):
        p.set(x, 21, bz, 'yellow_concrete')
        if x >= bx:
            p.set(x, 22, bz, M + 'steel_truss')
    for dz in (-1, 0, 1):
        for y in (18, 19, 20):
            p.set(bx - 5, y, bz + dz, 'gray_concrete')
            p.set(bx - 4, y, bz + dz, 'gray_concrete')
    for dx, dz, y in [(a, b, c) for a in (1, 2) for b in (1, 2) for c in (21, 22, 23)]:
        p.set(bx + dx, y, bz + dz, 'glass' if y == 22 else 'yellow_concrete')
    for y in range(23, 27):
        p.set(bx, y, bz, 'yellow_concrete')
    ex = bx + reach
    for y in range(12, 21):
        p.set(ex, y, bz, 'chain', axis='y', waterlogged='false')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            p.slab(ex + dx, 11, bz + dz, 'polished_blackstone_slab', 'top')
    p.set(ex, 11, bz, 'polished_blackstone')
    p.vehicle('sedan_crashed', ex, 9, bz - 1, 'north')


def hub(v, seed):
    p = Yard('hub_%d' % v, HUB, 28, HUB, seed, v)
    c = HUB // 2
    p.lane(c - 2, 0, c + 2, HUB - 1)
    p.lane(0, c - 2, HUB - 1, c + 2)
    spot(p, c, c)
    p.set(c + 1, 1, c, 'polished_deepslate')
    p.set(c - 1, 1, c + 1, 'polished_deepslate')
    for dx, dz in ((-4, -2), (-4, 2), (4, -2), (4, 2), (-2, -4), (2, -4), (-2, 4), (2, 4)):
        p.mod('traffic_cone', c + dx, 1, c + dz, 'north')
    p.goods([('corpse_irradiated', c - 2, c - 1, 'north'), ('waste_drum', c + 2, c + 2, 'north'), ('hazard_barrel', c + 1, c + 2, 'north')])
    for x, z, f in ((12, 12, 'north'), (22, 12, 'east'), (22, 22, 'south'), (12, 22, 'west')):
        for y in (1, 2, 3):
            p.set(x, y, z, 'polished_basalt', axis='y')
        dx, dz = STEP[f]
        p.mod('radiation_sign', x + dx, 2, z + dz, f)
        p.no_furniture |= {(x, z), (x + dx, z + dz)}
    p.banner(10, 14, 'south')
    p.banner(24, 20, 'north')
    if v == 0:
        p.wreck('hatchback_overgrown', 7, 6, 'north')
        p.pile(6, 6, 5.5, 5.5, 6, RUST, 1)
        p.crate(21, 3, 9, 'blue')
        p.crate(23, 3, 9, 'red', level=1)
        p.crate(24, 7, 8, 'gray')
        crane(p, 7, 26, 12)
        p.bales(2, 22, 2, 3, 3)
        p.bales(2, 29, 4, 3, 2)
        p.pile(28, 28, 5, 5, 5, STEEL, 7)
        p.wreck('truck_cab', 22, 30, 'north')
    else:
        p.pile(28, 6, 5.5, 5.5, 6, STEEL, 1)
        p.wreck('offroad_flipped', 3, 3, 'north')
        p.tower_of(7, 3, 'north', 2)
        p.tower_of(10, 3, 'north', 1)
        p.crate(2, 9, 8, 'orange')
        crane(p, 7, 26, 12)
        p.pile(3, 31, 2.6, 2.6, 3, TIRE, 4)
        p.pile(28, 29, 5, 4.4, 5, RUST, 7)
        p.wreck('sedan_burnt', 24, 24, 'north')
        p.bales(30, 22, 3, 3, 3)
    p.goods([('metal_table', 22, 25, 'north'), ('metal_table', 23, 25, 'north'), ('oil_drum', 11, 30, 'north'), ('jerry_can', 12, 30, 'north'), ('scattered_papers', c + 3, c + 1, 'north')])
    p.chest(21, 1, 24, 'south', LOOT)
    p.pole(13, 10, 'south', True)
    p.pole(21, 27, 'north', p.chance(0.5))
    for x, z, f in ((c, 0, 'north'), (HUB - 1, c, 'east'), (c, HUB - 1, 'south'), (0, c, 'west')):
        p.socket(x, z, f, 'deadmeridian:scrapyard/sectors')
    p.heaps(4, (0, 0, HUB - 1, HUB - 1))
    p.loose(22, (1, 1, HUB - 2, HUB - 2))
    p.entry = (c + 2, 1, 4)
    return p


ROT = ['north', 'east', 'south', 'west']


def turn(x, z, r):
    return [(x, z), (-z, x), (-x, -z), (z, -x)][r]


def assemble(center, parts):
    out = {}
    for (x, y, z), b in center.blocks.items():
        if b[0] not in ('jigsaw', 'air'):
            out[(x + SD, y, z + SD)] = b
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
            key = (rx - jx + tx + SD, y, rz - jz + tz + SD)
            assert key not in out, key
            out[key] = (b[0], props)
    return out


def combos(hubs, sectors):
    import player
    R = random.Random(9)
    sets = [[s] * 4 for s in sectors] + [R.sample(sectors, 4) for _ in range(24)]
    size, worst, bad = HUB + 2 * SD, 9e9, []
    for i, parts in enumerate(sets):
        h = hubs[i % 2]
        blocks = assemble(h, parts)
        seen, _ = player.explore(blocks, (SD + HUB // 2 + 2, 1, SD + 4))
        cells = {(x, z) for x, z, t in seen if t < 1.6}
        for r, part in enumerate(parts):
            tx, tz = [(HUB // 2, -1), (HUB, HUB // 2), (HUB // 2, HUB), (-1, HUB // 2)][r]
            jx, jz = turn(JX, SD - 1, r)
            gx, gz = turn(part.gap[0] + 1, 0, r)
            if (gx - jx + tx + SD, gz - jz + tz + SD) not in cells:
                bad.append((part.path, r, 'giris kapali'))
            lx, lz = turn(3, 21, r)
            if (lx - jx + tx + SD, lz - jz + tz + SD) not in cells:
                bad.append((part.path, r, 'yol kapali'))
        worst = min(worst, len(cells))
    return len(sets), bad, worst


def build_all():
    hubs = [hub(v, 61000 + v) for v in (0, 1)]
    sectors = [fn(v, 61100 + 10 * k + v) for k, fn in enumerate((car_stacks, crusher, office, tires, containers, bays)) for v in (0, 1)]
    for p in hubs + sectors:
        print(p.path, p.deliver())
    print('birlesimler', combos(hubs, sectors))
    os.makedirs(PREV, exist_ok=True)
    for p in hubs + sectors:
        p.render(os.path.join(PREV, 'scrap_%s.png' % p.path.split('/')[1]), yaw=-25, pitch=38, scale=12, size=(800, 800))
    for k in (0, 1):
        s = Struct(85, 28, 85)
        s.blocks = assemble(hubs[k], sectors[k::2][:4] if k == 0 else [sectors[9], sectors[11], sectors[4], sectors[1]])
        s.render(os.path.join(PREV, 'scrap_all_%d.png' % k), yaw=-35, pitch=42, scale=11, size=(1500, 1200))


if __name__ == '__main__':
    build_all()
