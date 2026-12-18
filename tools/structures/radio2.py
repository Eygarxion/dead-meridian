import collections
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kit
import houses2
from arch import Site
from city_lib import car
from gas2 import Station
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full

SX, SY, SZ = 50, 58, 44
houses2.TALLS |= {'radio_rack', 'server_rack'}
LOOT = 'deadmeridian:chests/radio_tower'
COLORS.update({'deadmeridian:ride_beam_red': (170, 40, 36), 'deadmeridian:ride_beam_white': (214, 212, 204), 'deadmeridian:steel_truss': (120, 124, 130), 'deadmeridian:emergency_transmitter': (40, 200, 80),
               'deadmeridian:concrete_panel': (150, 150, 146), 'deadmeridian:concrete_panel_stained': (130, 128, 120), 'deadmeridian:concrete_panel_cracked': (140, 138, 134),
               'deadmeridian:metal_panel': (104, 110, 116), 'deadmeridian:satellite_dish': (222, 222, 216)})
HALL = ["##%%##%%##%%####", "#VVVVVVVVV#EEEE#", "#VVVVVVVVV#EEEE#", "#VVVVVVVVVDEEEE%", "#VVVVVVVVV#EEEE#", "###OO###########", "#RRRRRRRRR#ssss#", "%RRRRRRRRR#ssss#", "%RRRRRRRRRDssss%",
        "%RRRRRRRRR#ssss#", "#RRRRRRRRR#ssss#", "#RRRRRRRRR#ssss#", "##%%%#D#%%######"]
CREW = ["##%%%##-##%%%###", "#KKKKK#HHH#MMMM#", "%KKKKK#HHH#MMMM%", "%KKKKK#HHH#MMMM%", "#KKKKK##D##MMMM#", "#KKKKKCCCCDMMMM#", "#KKKKKCCCC######", "#LLLLLCCCC#NNNN#", "%LLLLLCCCCDNNNN%", "%LLLLLCCCC#NNNN%",
        "%LLLLLCCCC#NNNN#", "#LLLLLCCCC#NNNN#", "##%%%##D##%%%###"]
BUNKER = ["##%%%%###%%%%####", "#RRRRRRRR#LLLLLL#", "%RRRRRRRR#LLLLLL%", "%RRRRRRRROLLLLLL%", "#RRRRRRRROLLLLLL#", "#RRRRRRRR#LLLLLL#", "####D######O#####", "#VVVVVVV#CCCCCCC#", "#VVVVVVV#CCCCCCC%", "#VVVVVVVDCCCCCCC%",
          "#VVVVVVV#CCCCCCC#", "#########CCC#####", "#EEEEEEE#CCC#HHH#", "#EEEEEEEDCCCDHHH#", "#EEEEEEE#CCC#HHH#", "##%%%%####D######"]


class Tower(Station):
    def __init__(self, name, seed):
        Site.__init__(self, name, SX, SY, SZ, seed)
        self.loot = LOOT
        self.mask, self.outer, self.windows, self.boards, self.chests = set(), [], [], [], 0
        self.climb = []

    def deliver(self):
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check()
        report['count'] = collections.Counter(n[13:] for n, _ in self.blocks.values() if n.startswith('deadmeridian:'))
        report['chests'] = sum(1 for n, _ in self.blocks.values() if n == 'chest')
        report['bars'] = sum(1 for n, _ in self.blocks.values() if n in ('iron_bars', 'iron_trapdoor'))
        report['climb'] = self.climbable()
        report['top'] = max(k[1] for k, b in self.blocks.items() if b[0] != 'air')
        self.fill_air()
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report

    def climbable(self):
        import player
        blocks = {k: v for k, v in self.blocks.items() if v[0] != 'air'}
        goal = next(k for k, v in blocks.items() if v[0] == 'deadmeridian:emergency_transmitter')
        first = player.surface(blocks, self.entry[0], self.entry[2], self.entry[1])
        seen = {(self.entry[0], self.entry[2], first[1])}
        queue = collections.deque(seen)
        while queue:
            x, z, h = queue.popleft()
            for dx, dz in STEP.values():
                for reach in (1, 2):
                    nx, nz = x + dx * reach, z + dz * reach
                    t = player.surface(blocks, nx, nz, h + 1.0)
                    if t is None or t == 'solid':
                        continue
                    top = t[1]
                    rise = top - h
                    if rise > 1.01 or rise < -3.01 or not player.clear(blocks, nx, nz, top) or rise > 0.6 and not player.clear(blocks, x, z, top):
                        continue
                    if reach == 2 and not (player.clear(blocks, x + dx, z + dz, max(h, top)) and player.clear(blocks, x, z, h + 0.5)):
                        continue
                    key = (nx, nz, top)
                    if key not in seen:
                        seen.add(key)
                        queue.append(key)
        ok = any(abs(x - goal[0]) + abs(z - goal[2]) == 1 and abs(h - goal[1]) < 0.6 for x, z, h in seen)
        return 'verici erisilir' if ok else ('ERISILEMEZ', max(h for _, _, h in seen))

    def headroom(self):
        for x, z, t in self.climb:
            for yy in range(math.ceil(t - 0.01), math.ceil(t - 0.01) + 3):
                if (self.get(x, yy, z) or '').startswith(('deadmeridian:steel_truss', 'deadmeridian:ride_beam')):
                    self.set(x, yy, z, None)

    def ground(self, road):
        for x in range(SX):
            for z in range(SZ):
                if self.get(x, 0, z) is not None:
                    continue
                v = self.n(x, z, 5, 71)
                if road(x, z):
                    b = 'gravel' if v > 0.8 else 'gray_concrete'
                else:
                    b = 'gravel' if v > 0.74 else 'coarse_dirt' if v > 0.62 else 'grass_block'
                self.set(x, 0, z, b, **({'snowy': 'false'} if b == 'grass_block' else {}))

    def spiral(self, cx, cz, r, y0, deck, gaps, start=0):
        ring = [(d, -r) for d in range(-r, r)] + [(r, d) for d in range(-r, r)] + [(-d, r) for d in range(-r, r)] + [(-r, -d) for d in range(-r, r)]
        steps = 2 * (deck + 1 - y0)
        gaps = {g if (start + g) % (2 * r) else g + 1 for g in gaps}
        for i in range(steps):
            dx, dz = ring[(start + i) % len(ring)]
            x, z = cx + dx, cz + dz
            y = y0 + i // 2
            top = y + (0.5 if i % 2 == 0 else 1.0)
            self.spare.add((x, z))
            self.no_furniture.add((x, z))
            if i in gaps:
                continue
            self.slab(x, y, z, 'smooth_stone_slab', 'bottom' if i % 2 == 0 else 'top')
            self.climb.append((x, z, top))
            if i % 2 == 0 and y > y0 and self.get(x, y - 1, z) is None:
                self.slab(x, y - 1, z, 'smooth_stone_slab', 'top')
            if i - 1 in gaps:
                ox, oz = (dx // r, 0) if abs(dx) == r else (0, dz // r)
                if self.get(x + ox, y, z + oz) is None:
                    self.set(x + ox, y, z + oz, 'deadmeridian:steel_truss')
        for i in range(max(0, steps - 7), steps - 1):
            dx, dz = ring[(start + i) % len(ring)]
            if self.get(cx + dx, deck, cz + dz) is not None and y0 + i // 2 != deck:
                self.set(cx + dx, deck, cz + dz, None)
        return ring[(start + steps - 1) % len(ring)]

    def rail(self, cells, y, block='iron_bars', skip=0.1):
        for x, z in cells:
            if self.get(x, y, z) is None and not self.chance(skip):
                self.set(x, y, z, block)

    def perimeter(self, gate, broken, post=4):
        for x in range(SX):
            for z in range(SZ):
                if x not in (0, SX - 1) and z not in (0, SZ - 1):
                    continue
                if gate(x, z) or self.get(x, 1, z) is not None:
                    continue
                at = (x if z in (0, SZ - 1) else z) % post == 0
                if broken(x, z):
                    if at:
                        self.set(x, 1, z, 'andesite_wall')
                    continue
                for y in (1, 2, 3):
                    self.set(x, y, z, 'andesite_wall' if at else 'iron_bars')
                if at and self.chance(0.7):
                    self.mod('barbed_wire', x, 4, z, 'north')

    def racks(self, room):
        for names in (['radio_rack'] * 4, ['server_rack'] * 3, ['radio_rack', 'server_rack', 'radio_rack'], ['server_rack'] * 2):
            self.run(room, names)
        self.run(room, ['control_panel', 'control_panel'], False)
        self.some(room, ['filing_cabinet', 'control_panel', 'chest'], 2)

    def control(self, room):
        x0, z0, x1, z1 = self.bounds(room)
        z = (z0 + z1) // 2
        row = [x for x in range(x0 + 2, x1 - 1)]
        if self.fits(room, [(x, z) for x in row] + [(x, z + 1) for x in row[::2]]):
            for k, x in enumerate(row):
                self.item(room, 'metal_table', x, z)
                name = ('radio_station', 'computer_monitor', 'computer_monitor', 'scattered_papers')[k % 4]
                props = {'lit': 'false' if self.chance(0.6) else 'true'} if name == 'computer_monitor' else {}
                self.item(room, name, x, z, 'south', dy=2, **props)
                if k % 2 == 0:
                    self.item(room, 'office_chair', x, z + 1, 'north')
        self.run(room, ['radio_rack', 'radio_rack'])
        self.run(room, ['map_table']) or self.run(room, ['map_table'], False)
        self.some(room, ['filing_cabinet', 'chest', 'trash_bin', 'control_panel'], 3)

    def engine(self, room):
        for _ in range(2):
            hit = self.run(room, ['generator'], False)
        self.some(room, ['oil_drum', 'jerry_can', 'control_panel', 'locker', 'oil_drum'], 4, False)

    def bunks(self, room):
        n = 0
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if n < 2 and self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.cot('bunk_bed', x + dx, room.y + 1, z + dz, OPP[f])
                self.keep |= {(x, room.y + 1, z), (x + dx, room.y + 1, z + dz)}
                n += 1
        self.run(room, ['locker', 'locker']) or self.run(room, ['locker'])
        self.some(room, ['duffel_bag', 'chest'], 1)

    def fit_out(self, mood):
        kinds = {'V': self.racks, 'R': self.control, 'E': self.engine, 'M': self.bunks, 's': self.store, 'K': self.kitchen, 'L': self.living, 'H': self.bath, 'N': self.study, 'C': self.hall}
        for room in sorted(self.rooms, key=lambda r: -len(r.cells)):
            if room.kind in kinds:
                kinds[room.kind](room)
            self.lights(room, step=4)
            self.mood(room, mood)

    def flat_roof(self, box, y, deck='gray_concrete', trim='smooth_stone_slab'):
        x0, z0, x1, z1 = box
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.set(x, y, z, deck)
                if x in (x0, x1) or z in (z0, z1):
                    self.slab(x, y + 1, z, trim)

    def hut(self, x0, z0, x1, z1, wall, gap):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                self.set(x, 0, z, 'smooth_stone')
                self.set(x, 4, z, wall)
                self.mask.add((x, z))
                if edge and (x, z) != gap:
                    for y in (1, 2, 3):
                        self.set(x, y, z, wall)
                elif (x, z) == gap:
                    self.set(x, 3, z, wall)

    def finish_yard(self, wild):
        for x in range(SX):
            for z in range(SZ):
                if self.get(x, 1, z) is not None or (x, z) in self.mask or self.get(x, 0, z) not in ('grass_block', 'coarse_dirt', 'moss_block'):
                    continue
                r = self.R.random()
                near = min((max(abs(x - a), abs(z - b)) for a, b in self.mask), default=9)
                if near <= 3:
                    if r < 0.4:
                        self.set(x, 1, z, 'moss_carpet')
                    elif r < 0.6:
                        self.mod('dead_leaves', x, 1, z, self.R.choice(HORIZ))
                elif r < wild:
                    self.set(x, 1, z, self.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern']))


def kit_pass(name):
    return name.split(':')[-1] in ('cobweb', 'vine', 'moss_carpet', 'dead_leaves', 'flickering_lamp', 'ceiling_lamp')


def lattice_tower(p, cx, cz):
    segs = [(4, 1, 16), (3, 17, 30), (2, 31, 44)]
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            p.set(x, 0, z, 'smooth_stone')
            p.mask.add((x, z))
    for h, y0, y1 in segs:
        for y in range(y0, y1 + 1):
            leg = 'deadmeridian:ride_beam_red' if (y // 6) % 2 == 0 else 'deadmeridian:ride_beam_white'
            for sx in (-h, h):
                for sz in (-h, h):
                    p.set(cx + sx, y, cz + sz, leg)
            w = 2 * h
            t = (y - y0) % w
            for i in range(1, w):
                brace = i in (t, w - t) or t == 0
                entry = y <= 3 and abs(i - h) <= 1 and h == 4
                if brace and not entry and p.chance(0.96):
                    for side in (-h, h):
                        if not (entry and side == h):
                            p.put(cx - h + i, y, cz + side, 'deadmeridian:steel_truss')
                            p.put(cx + side, y, cz - h + i, 'deadmeridian:steel_truss')
                elif i in (t - 1, w - t + 1) and 0 < i < w and not entry:
                    for side in (-h, h):
                        p.put(cx - h + i, y, cz + side, 'deadmeridian:steel_truss')
                        p.put(cx + side, y, cz - h + i, 'deadmeridian:steel_truss')

    def deck(y, r, hole=()):
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                if (x, z) not in hole and p.get(x, y, z) not in ('deadmeridian:ride_beam_red', 'deadmeridian:ride_beam_white'):
                    p.set(x, y, z, 'deadmeridian:metal_grate')
        p.rail([(x, z) for x in range(cx - r, cx + r + 1) for z in range(cz - r, cz + r + 1) if max(abs(x - cx), abs(z - cz)) == r], y + 1)
    deck(16, 6)
    deck(30, 6)
    ladder = (cx, cz + 1)
    deck(44, 4, {ladder})
    p.spiral(cx, cz, 3, 1, 16, {8, 17, 24}, start=16)
    p.spiral(cx, cz, 2, 17, 30, {7, 13, 19}, start=0)
    p.headroom()
    for y in range(31, 46):
        p.set(cx, y, cz, 'polished_andesite')
        if not (y in (37, 38)):
            p.set(cx, y, cz + 1, 'ladder', facing='south', waterlogged='false')
    p.slab(cx + 1, 36, cz + 1, 'smooth_stone_slab', 'top')
    p.set(cx, 37, cz + 1, 'ladder', facing='south', waterlogged='false')
    p.set(cx, 38, cz + 1, 'ladder', facing='south', waterlogged='false')
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            x, z = cx + dx, cz + dz
            if max(abs(dx), abs(dz)) == 4:
                for y in range(31, 35):
                    glass = y in (32, 33) and abs(dx) != 4 or y in (32, 33) and abs(dz) != 4
                    if dz == 4 and dx == 2 and y <= 32:
                        continue
                    corner = abs(dx) == 4 and abs(dz) == 4
                    if glass and not corner and (dx + dz) % 4 != 0:
                        p.set(x, y, z, 'glass_pane')
                        p.windows.append((x, y, z, 'south' if dz == 4 else 'north' if dz == -4 else 'east' if dx == 4 else 'west', '%'))
                    else:
                        p.set(x, y, z, 'deadmeridian:metal_panel')
            if (x, z) != ladder and p.get(x, 35, z) not in ('deadmeridian:ride_beam_red', 'deadmeridian:ride_beam_white', 'polished_andesite'):
                p.set(x, 35, z, 'deadmeridian:metal_panel')
    p.set(*(ladder[0], 35, ladder[1]), 'ladder', facing='south', waterlogged='false')
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            if dx and dz:
                for y in range(45, 51):
                    p.set(cx + dx, y, cz + dz, 'deadmeridian:ride_beam_red' if y % 4 < 2 else 'deadmeridian:ride_beam_white')
            elif (dx or dz) and (dx, dz) != (0, 1):
                for y in (46, 48, 50):
                    p.set(cx + dx, y, cz + dz, 'deadmeridian:steel_truss')
    for y in range(45, 56):
        p.set(cx, y, cz, 'polished_andesite' if y < 52 else 'deadmeridian:ride_beam_red')
    p.set(cx, 56, cz, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    for x, z, f in ((cx - 5, cz - 3, 'west'), (cx + 5, cz - 3, 'east'), (cx - 3, cz - 5, 'north')):
        p.mod('satellite_dish', x, 17, z, f)
    for x, z, f in ((cx - 5, cz - 5, 'west'), (cx + 5, cz - 5, 'east'), (cx + 5, cz + 5, 'east')):
        p.mod('satellite_dish', x, 31, z, f)
    for x, z, f in ((cx - 3, cz, 'west'), (cx + 3, cz, 'east')):
        p.mod('satellite_dish', x, 45, z, f)
    p.mod('emergency_transmitter', cx + 3, 31, cz - 3, 'south')
    p.tall('radio_rack', cx - 3, 31, cz - 3, 'south')
    p.mod('metal_table', cx - 3, 31, cz + 3)
    p.mod('radio_station', cx - 3, 32, cz + 3, 'north')
    p.chest(cx + 3, 31, cz + 3, 'west', LOOT)
    p.mod('corpse_bitten', cx + 5, 17, cz + 4, 'north')
    p.mod('blood_pool', cx + 4, 17, cz + 4, 'north')
    p.mod('flickering_lamp', cx - 3, 34, cz, 'north', lit='true')
    p.mod('flickering_lamp', cx + 3, 34, cz - 1, 'north', lit='true')
    p.shatter(0.3)


def concrete_tower(p, cx, cz):
    def shaft(dx, dz):
        return abs(dx) <= 3 and abs(dz) <= 3 and abs(dx) + abs(dz) <= 5
    walls = [(dx, dz) for dx in range(-3, 4) for dz in range(-3, 4) if shaft(dx, dz) and (max(abs(dx), abs(dz)) == 3 or abs(dx) + abs(dz) == 5)]
    walls = [w for w in walls if max(abs(w[0]), abs(w[1])) == 3 or (abs(w[0]), abs(w[1])) == (2, 3)] + []
    ring = {(dx, dz) for dx in range(-3, 4) for dz in range(-3, 4) if max(abs(dx), abs(dz)) == 3}
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            p.set(cx + dx, 0, cz + dz, 'smooth_stone')
            p.mask.add((cx + dx, cz + dz))
    for y in range(1, 40):
        for dx, dz in ring:
            corner = abs(dx) == 3 and abs(dz) == 3
            if y <= 2 and dz == 3 and dx in (0, -1):
                continue
            if y < 33 and not corner and (dx == 0 or dz == 0) and y % 7 in (4, 5):
                p.set(cx + dx, y, cz + dz, 'glass_pane')
                continue
            if y >= 33 and y <= 38 and dz == 3 and abs(dx) <= 1 and y <= 35 and y > 33:
                continue
            p.set(cx + dx, y, cz + dz, 'gray_concrete' if corner else p.R.choice(['light_gray_concrete'] * 8 + ['deadmeridian:concrete_panel_stained', 'andesite']))
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                if y < 33:
                    p.set(cx + dx, y, cz + dz, 'gray_concrete')
    for y in range(1, 20):
        for s in (-4, 4):
            if y < 14 - (abs(s) - 4) * 4:
                p.set(cx + s, y, cz, 'gray_concrete')
                if s < 0 or True:
                    p.set(cx, y, cz - 4, 'gray_concrete')
    for y, r in ((29, 4.2), (30, 5.3), (31, 6.4), (32, 7.4), (33, 8.3), (39, 8.3)):
        for dx in range(-9, 10):
            for dz in range(-9, 10):
                d = math.hypot(dx, dz)
                if d <= r and (y >= 33 or max(abs(dx), abs(dz)) > 3):
                    p.set(cx + dx, y, cz + dz, 'smooth_stone' if y == 33 else 'white_concrete' if y < 33 else 'light_gray_concrete')
    for y in range(34, 39):
        for dx in range(-9, 10):
            for dz in range(-9, 10):
                d = math.hypot(dx, dz)
                if 7.3 < d <= 8.3:
                    rib = (dx * 2 + dz) % 5 == 0 or abs(dx) == abs(dz)
                    if y in (35, 36) and not rib:
                        p.set(cx + dx, y, cz + dz, 'glass_pane')
                        p.windows.append((cx + dx, y, cz + dz, 'south', '%'))
                    else:
                        p.set(cx + dx, y, cz + dz, 'red_concrete' if y in (34, 38) else 'white_concrete')
                elif d <= 7.3 and not (max(abs(dx), abs(dz)) <= 3):
                    p.set(cx + dx, y, cz + dz, None)
    for y in range(34, 39):
        for dx, dz in ring:
            corner = abs(dx) == 3 and abs(dz) == 3
            p.set(cx + dx, y, cz + dz, 'gray_concrete' if corner else None)
    p.spiral(cx, cz, 2, 1, 33, {9, 18, 31, 40, 53}, start=11)
    for y in range(34, 41):
        p.set(cx, y, cz, 'polished_andesite')
        p.set(cx, y, cz + 1, 'ladder', facing='south', waterlogged='false') if y < 40 else None
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            p.set(cx + dx, 33, cz + dz, 'smooth_stone')
    p.set(cx, 39, cz + 1, 'ladder', facing='south', waterlogged='false')
    p.rail([(cx + dx, cz + dz) for dx in range(-9, 10) for dz in range(-9, 10) if 7.3 < math.hypot(dx, dz) <= 8.3], 40, 'iron_bars', 0.15)
    for y in range(40, 57):
        r = 1 if y < 49 else 0
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if r and (dx == 0 or dz == 0) and (dx or dz):
                    continue
                p.set(cx + dx, y, cz + dz - 3, 'deadmeridian:ride_beam_red' if (y // 4) % 2 else 'deadmeridian:ride_beam_white')
    p.set(cx, 57, cz - 3, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    for dx, dz, f in ((-5, 0, 'west'), (5, 1, 'east'), (0, 5, 'south'), (4, -4, 'east'), (-4, -4, 'west')):
        p.mod('satellite_dish', cx + dx, 40, cz + dz, f)
    desk = [(-2, -6), (-1, -6), (0, -6), (1, -6), (2, -6)]
    for k, (dx, dz) in enumerate(desk):
        p.mod('metal_table', cx + dx, 34, cz + dz)
        p.mod(('radio_station', 'computer_monitor', 'radio_station', 'computer_monitor', 'scattered_papers')[k], cx + dx, 35, cz + dz, 'south', **({'lit': 'false'} if k in (1, 3) else {}))
        if k % 2:
            p.mod('office_chair', cx + dx, 34, cz + dz + 1, 'north')
    p.mod('emergency_transmitter', cx + 6, 34, cz, 'west')
    for dz in (-2, -1):
        p.tall('radio_rack', cx - 6, 34, cz + dz, 'east')
    p.tall('server_rack', cx - 6, 34, cz + 1, 'east')
    p.chest(cx - 5, 34, cz + 4, 'north', LOOT)
    p.mod('corpse_legless', cx + 4, 34, cz + 4, 'north')
    p.mod('blood_pool', cx + 5, 34, cz + 3, 'north')
    for dx, dz in ((5, -4), (-5, -4), (0, 6), (5, 3)):
        p.mod('flickering_lamp', cx + dx, 38, cz + dz, 'north', lit='true')
    p.shatter(0.35)


def dish(p, cx, cz, r, fallen=False):
    for y in range(1, 4 if not fallen else 1):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if y < 3 or not (dx or dz):
                    p.set(cx + dx, y, cz + dz, 'gray_concrete')
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = math.hypot(dx, dz)
            if d > r + 0.3 or fallen and dx + dz > 1 and p.chance(0.7):
                continue
            y = (4 if not fallen else 1) + int(d * d / (r * 1.6) + (0.45 * dz if not fallen else 0) + (r * 0.45 if not fallen else 0))
            p.mask.add((cx + dx, cz + dz))
            for yy in (y, y - 1):
                if yy >= 1 and d > 0.5:
                    p.put(cx + dx, yy, cz + dz, 'white_concrete' if not p.chance(0.12) else 'light_gray_concrete')
    if not fallen:
        base = 4 + int(r * 0.45)
        for y in range(3, base + 5):
            p.set(cx, y, cz, 'gray_concrete' if y <= base else 'iron_bars')


def tower_a(name, seed):
    p = Tower(name, seed)
    cx, cz = 25, 9
    ext = lambda x, dy, z: 'gray_concrete' if dy <= 1 else 'light_gray_concrete'
    p.plan(0, 5, 3, 18, HALL, ext, inner='white_concrete', floor='smooth_stone', floors={'V': 'polished_andesite', 'E': 'stone', 'R': 'gray_concrete'}, front='spruce_door', door='birch_door')
    p.flat_roof((3, 18, 18, 30), 5)
    p.plan(0, 5, 31, 18, CREW, ext, inner='white_concrete', floor='oak_planks', floors={'K': 'smooth_stone', 'H': 'polished_diorite', 'C': 'smooth_stone'}, front='spruce_door', door='birch_door')
    p.flat_roof((31, 18, 46, 30), 5)
    lattice_tower(p, cx, cz)
    p.ground(lambda x, z: 21 <= x <= 28 and z >= 16 or 18 <= x <= 31 and 31 <= z <= 33)
    sos = {'S': ['111', '100', '111', '001', '111'], 'O': ['111', '101', '101', '101', '111']}
    for i, ch in enumerate('SOS'):
        for r, row in enumerate(sos[ch]):
            for c, v in enumerate(row):
                if v == '1':
                    p.set(5 + i * 4 + c, 5, 22 + r, 'white_concrete')
    p.fit_out('siege')
    p.prop('satellite_dish', 33, 20, 'north', y=6)
    p.prop('ac_unit', 42, 24, 'south', y=6)
    p.prop('ac_unit', 8, 20, 'south', y=6)
    for y in range(1, 6):
        for dx in range(5):
            for dz in range(5):
                if not (dx in (0, 4) and dz in (0, 4)):
                    p.set(38 + dx, y, 5 + dz, 'white_concrete' if y < 5 else 'light_gray_concrete')
                    p.mask.add((38 + dx, 5 + dz))
    for x, z in ((44, 6), (45, 6), (44, 8)):
        p.prop('oil_drum', x, z)
    p.prop('generator', 36, 7, 'west', lit='false')
    for x, z in ((20, 17), (20, 31), (30, 31)):
        for y in range(1, 7):
            p.set(x, y, z, 'spruce_fence')
    p.prop('satellite_dish', 33, 8, 'east')
    p.prop('corpse_torso', 35, 11, 'north')
    p.park('offroad_tan', 24, 35, 'north')
    p.park('suv_black_burnt', 40, 35, 'south')
    p.park('truck_cab', 8, 34, 'north')
    for x, z in ((12, 35), (13, 35), (12, 36)):
        p.prop('oil_drum', x, z)
    for x, z in ((23, 41), (27, 42)):
        p.prop('traffic_cone', x, z)
    p.prop('concrete_barrier', 25, 41)
    p.perimeter(lambda x, z: z == SZ - 1 and 21 <= x <= 28, lambda x, z: z == 0 and 38 <= x < 44)
    for x, z, h in ((4, 38, 5), (45, 14, 5), (4, 8, 6), (13, 10, 5)):
        p.tree(x, z, h)
    p.shatter(0.2)
    p.ivy(0.03)
    p.webs(0.04)
    p.finish_yard(0.4)
    p.entry = (25, 1, 40)
    return p


def tower_b(name, seed):
    p = Tower(name, seed)
    cx, cz = 35, 15
    ext = lambda x, dy, z: 'deadmeridian:concrete_panel' if dy > 1 else 'cobbled_deepslate'
    p.plan(0, 5, 4, 24, BUNKER, ext, inner='white_concrete', floor='polished_andesite', floors={'L': 'oak_planks', 'E': 'stone', 'R': 'gray_concrete', 'H': 'polished_diorite'}, front='dark_oak_door', door='birch_door')
    for (x, z), ch in p.outer[-1][3].items():
        if ch != ' ':
            p.set(x, 5, z, 'cobbled_deepslate')
    concrete_tower(p, cx, cz)
    p.ground(lambda x, z: 33 <= x <= 37 and z >= 21 or 21 <= x <= 33 and 39 <= z <= 41)
    p.fit_out('looted')
    for x, z in p.outer[-1][2]:
        p.slab(x, 6, z, 'cobbled_deepslate_slab')
    p.prop('ac_unit', 9, 28, 'south', y=6)
    p.prop('satellite_dish', 16, 28, 'east', y=6)
    p.prop('satellite_dish', 16, 34, 'east', y=6)
    dish(p, 10, 9, 5)
    dish(p, 22, 17, 4, fallen=True)
    p.hut(40, 30, 46, 34, 'deadmeridian:corrugated_panel', (40, 32))
    for x, z, n, f in ((45, 31, 'generator', 'west'), (45, 33, 'generator', 'west'), (43, 33, 'oil_drum', 'north'), (42, 31, 'jerry_can', 'north')):
        p.prop(n, x, z, f, **({'lit': 'false'} if n == 'generator' else {}))
    p.chest(44, 1, 31, 'south', LOOT)
    p.prop('portable_floodlight', 30, 24, 'south')
    for x, z in ((31, 22), (31, 23), (39, 22)):
        p.prop('sandbag', x, z, 'south')
    p.park('military_jeep', 28, 33, 'north')
    p.park('sedan_crashed', 42, 38, 'east')
    p.prop('corpse_soldier', 30, 29, 'north')
    p.perimeter(lambda x, z: z == SZ - 1 and 31 <= x <= 38, lambda x, z: x == 0 and 10 <= z <= 18 or z == 0 and 18 <= x <= 24, post=5)
    for x, z, h in ((4, 19, 6), (24, 5, 6), (28, 40, 5), (46, 6, 5), (46, 24, 5), (19, 9, 5)):
        p.tree(x, z, h, leaves=p.R.choice(['birch_leaves', 'oak_leaves']))
    p.shatter(0.2)
    p.ivy(0.025)
    p.webs(0.04)
    p.finish_yard(0.45)
    p.entry = (35, 1, 40)
    return p


def build_all():
    elements = []
    for name, fn, seed in (('radio_tower', tower_a, 7400), ('radio_tower_1', tower_b, 7411)):
        p = fn(name, seed)
        report = p.deliver()
        c = report.pop('count')
        print(name, report)
        print('   ', {k: c[k] for k in ('emergency_transmitter', 'satellite_dish', 'radio_rack', 'server_rack', 'radio_station', 'generator', 'bunk_bed', 'control_panel', 'sofa', 'fridge', 'offroad_tan', 'truck_cab', 'suv_black_burnt', 'military_jeep', 'sedan_crashed', 'flickering_lamp', 'ceiling_lamp')})
        elements.append({'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:' + name, 'processors': 'minecraft:empty', 'projection': 'rigid'}})
        os.makedirs(PREV, exist_ok=True)
        p.render(os.path.join(PREV, name + '_a.png'), yaw=-30, pitch=22, scale=10, size=(800, 800))
        p.render(os.path.join(PREV, name + '_b.png'), yaw=150, pitch=22, scale=10, size=(800, 800))
        s = Struct(SX, SY, SZ)
        s.blocks = {k: b for k, b in p.blocks.items() if k[1] <= 3}
        s.render(os.path.join(PREV, name + '_in.png'), yaw=0, pitch=65, scale=15, size=(800, 800))
        s.blocks = {(k[0], k[1] - 28, k[2]): b for k, b in p.blocks.items() if 28 <= k[1] <= (34 if name == 'radio_tower' else 36) and k[0] > 15 and k[2] < 26}
        s.render(os.path.join(PREV, name + '_pod.png'), yaw=20, pitch=45, scale=26, size=(800, 800))
    json.dump({'fallback': 'minecraft:empty', 'elements': elements}, open(os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/radio_tower/start.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_all()
