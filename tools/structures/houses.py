import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, DATA, HORIZ, PREV, STEP, write_single, worldgen, loot

LOOT = 'deadmeridian:chests/house'
SX, SY, SZ = 34, 20, 34

STYLES = {
    'brick_house': dict(wall='bricks', crack='mud_bricks', base='stone_bricks', post='dark_oak_log', band='dark_oak_planks', floor='spruce_planks',
                        floor2='dark_oak_planks', inner='white_terracotta', roof='deepslate_tile', door='dark_oak_door', fence='dark_oak_fence',
                        rug='red_carpet', kid_rug='light_blue_carpet', bed='red_bed', kid_bed='light_blue_bed', gable=True),
    'wooden_house': dict(wall='spruce_planks', crack='stripped_spruce_wood', base='cobblestone', post='stripped_dark_oak_log', band='dark_oak_planks',
                         floor='oak_planks', floor2='oak_planks', inner='birch_planks', roof='dark_oak', door='spruce_door', fence='spruce_fence',
                         rug='brown_carpet', kid_rug='lime_carpet', bed='green_bed', kid_bed='yellow_bed', gable=True, porch=True),
    'plaster_house': dict(wall='white_concrete', crack='light_gray_concrete', base='polished_andesite', post='light_gray_concrete', band='terracotta',
                          floor='smooth_stone', floor2='birch_planks', inner='white_terracotta', roof=None, door='birch_door', fence='andesite_wall',
                          rug='gray_carpet', kid_rug='pink_carpet', bed='white_bed', kid_bed='pink_bed', gable=False, balcony=True),
}
RUBBLE = ['cobblestone', 'gravel', 'andesite', 'tuff', 'mossy_cobblestone', 'coarse_dirt']


class House:
    def __init__(self, name, seed, hx0, hz0, width=18, depth=14):
        self.name = name
        self.st = STYLES[name]
        self.S = B(SX, SY, SZ, seed)
        self.R = self.S.R
        self.hx0, self.hz0 = hx0, hz0
        self.hx1, self.hz1 = hx0 + width - 1, hz0 + depth - 1
        self.X0, self.Z0 = hx0 + 1, hz0 + 1
        self.X1, self.Z1 = self.hx1 - 1, self.hz1 - 1
        self.door_x = self.X0 + 5

    def yard(self):
        S, R = self.S, self.R

        def ground(x, z):
            n = noise2(x, z, 4, self.S.seed)
            if n > 0.72:
                return 'coarse_dirt'
            if n < 0.2:
                return 'moss_block'
            return 'podzol' if noise2(x, z, 3, 9) > 0.82 else 'grass_block'
        S.ground(ground)
        for z in range(self.hz1 + 1, SZ):
            for x in (self.door_x - 1, self.door_x):
                if R.random() < 0.8:
                    S.set(x, 0, z, 'dirt_path')
        drive = self.hx1 + 2
        for z in range(self.hz1 - 4, SZ):
            for x in range(drive, drive + 3):
                if x < SX and R.random() < 0.85:
                    S.set(x, 0, z, 'gravel' if R.random() < 0.6 else 'coarse_dirt')
        car = R.choice(['hatchback_overgrown', 'sedan_crashed', 'hatchback_stripped', 'sedan_blue'])
        if drive + 1 < SX - 1:
            S.vehicle(car, drive, 1, self.hz1 - 3, 'north')
        fence = self.st['fence']
        for x in range(1, SX - 1):
            if abs(x - self.door_x) > 1 and not drive <= x <= drive + 2 and R.random() < 0.7:
                S.set(x, 1, SZ - 2, fence)
        for z in range(2, SZ - 2):
            for x in (1, SX - 2):
                if R.random() < 0.55:
                    S.set(x, 1, z, fence)
        for x, z, h in ((4, 3, 7), (SX - 5, 4, 6), (3, SZ - 6, 5)):
            S.tree(x, z, h + R.randint(0, 2), leaves=R.choice(['oak_leaves', 'birch_leaves']), log='oak_log')
        for _ in range(14):
            x, z = R.randint(2, SX - 3), R.randint(2, SZ - 3)
            if self.hx0 - 1 <= x <= self.hx1 + 1 and self.hz0 - 1 <= z <= self.hz1 + 4:
                continue
            self.bush(x, z)

    def bush(self, x, z):
        S, R = self.S, self.R
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                for dy in (1, 2):
                    if S.get(x + dx, dy, z + dz) is None and R.random() < (0.8 if dy == 1 else 0.35) and abs(dx) + abs(dz) < 2 + (dy == 1):
                        S.set(x + dx, dy, z + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')

    def shell(self):
        S, st = self.S, self.st
        hx0, hz0, hx1, hz1 = self.hx0, self.hz0, self.hx1, self.hz1
        for x in range(hx0, hx1 + 1):
            for z in range(hz0, hz1 + 1):
                edge = x in (hx0, hx1) or z in (hz0, hz1)
                S.set(x, 0, z, st['base'] if edge else st['floor'])
                S.set(x, 5, z, st['band'] if edge else st['floor2'])
                S.set(x, 10, z, st['band'] if st['gable'] else 'gray_concrete')
                if not edge:
                    continue
                corner = x in (hx0, hx1) and z in (hz0, hz1)
                for y in list(range(1, 5)) + list(range(6, 10)):
                    if corner:
                        S.set(x, y, z, st['post'], axis='y')
                    else:
                        S.set(x, y, z, st['wall'])

    def roof(self):
        S, st = self.S, self.st
        hx0, hz0, hx1, hz1 = self.hx0, self.hz0, self.hx1, self.hz1
        if not st['gable']:
            for x in range(hx0, hx1 + 1):
                for z in range(hz0, hz1 + 1):
                    if x in (hx0, hx1) or z in (hz0, hz1):
                        S.set(x, 11, z, st['wall'])
                        if self.R.random() < 0.5:
                            S.slab(x, 12, z, 'smooth_stone_slab')
            return
        stairs = st['roof'] + '_stairs'
        slab = st['roof'] + '_slab'
        k = 0
        while True:
            zn, zs = hz0 - 1 + k, hz1 + 1 - k
            if zn > zs:
                break
            y = 10 + k
            for x in range(hx0 - 1, hx1 + 2):
                if zn == zs:
                    S.slab(x, y, zn, slab)
                    continue
                S.stairs(x, y, zn, 'south', block=stairs)
                S.stairs(x, y, zs, 'north', block=stairs)
            if k >= 1:
                for z in range(zn + 1, zs):
                    for x in (hx0, hx1):
                        S.set(x, y, z, st['wall'])
            k += 1
        self.ridge_top = 10 + k

    def windows(self):
        S = self.S
        X0, Z0, X1, Z1 = self.X0, self.Z0, self.X1, self.Z1
        south = [(X0 + 2, (2, 3)), (X0 + 7, (2, 3)), (X0 + 13, (3,)), (X0 + 2, (7, 8)), (X0 + 5, (7, 8)), (X0 + 11, (7, 8)), (X0 + 14, (7, 8))]
        north = [(X0 + 12, (2, 3)), (X0 + 6, (7, 8)), (X0 + 11, (7, 8))]
        west = [(Z0 + 2, (2, 3)), (Z0 + 9, (2, 3)), (Z0 + 7, (7, 8)), (Z0 + 10, (7, 8))]
        east = [(Z0 + 4, (2, 3)), (Z0 + 9, (2, 3)), (Z0 + 7, (7, 8))]
        for x, ys in south:
            for y in ys:
                S.set(x, y, self.hz1, 'glass_pane')
        for x, ys in north:
            for y in ys:
                S.set(x, y, self.hz0, 'glass_pane')
        for z, ys in west:
            for y in ys:
                S.set(self.hx0, y, z, 'glass_pane')
        for z, ys in east:
            for y in ys:
                S.set(self.hx1, y, z, 'glass_pane')

    def door(self, x, y, z, facing):
        self.S.door(x, y, z, facing, open_=self.R.random() < 0.4, block=self.st['door'], hinge=self.R.choice(['left', 'right']))

    def partitions(self):
        S, st = self.S, self.st
        X0, Z0, X1, Z1 = self.X0, self.Z0, self.X1, self.Z1
        inner = st['inner']
        for z in range(Z0, Z1 + 1):
            for y in range(1, 5):
                S.set(X0 + 9, y, z, inner)
        for x in range(X0 + 10, X1 + 1):
            for y in range(1, 5):
                S.set(x, y, Z0 + 6, inner)
        for y in (1, 2):
            S.set(X0 + 9, y, Z0 + 3, 'air')
        self.door(X0 + 11, 1, Z0 + 6, 'north')
        self.door(self.door_x, 1, self.hz1, 'north')
        self.door(self.hx1, 1, Z0 + 2, 'west')
        for x in range(X0, X1 + 1):
            for y in range(6, 10):
                S.set(x, y, Z0 + 2, inner)
        for z in range(Z0 + 3, Z1 + 1):
            for y in range(6, 10):
                S.set(X0 + 8, y, z, inner)
        self.door(X0 + 3, 6, Z0 + 2, 'north')
        self.door(X0 + 12, 6, Z0 + 2, 'north')

    def staircase(self):
        S, st = self.S, self.st
        X0, Z0 = self.X0, self.Z0
        step = st['floor'].replace('_planks', '') + '_stairs' if st['floor'].endswith('_planks') else 'stone_brick_stairs'
        if st['floor'] == 'smooth_stone':
            step = 'polished_andesite_stairs'
        for k in range(1, 5):
            S.stairs(X0 + k, k, Z0, 'east', block=step)
            for y in range(1, k):
                S.set(X0 + k, y, Z0, st['inner'])
        for x in range(X0 + 2, X0 + 5):
            S.set(x, 5, Z0, 'air')
            S.set(x, 6, Z0 + 1, st['fence'] if st['fence'].endswith('fence') else 'oak_fence')

    def living_room(self):
        S, R, st = self.S, self.R, self.st
        X0, Z0, Z1 = self.X0, self.Z0, self.Z1
        for x in range(X0 + 1, X0 + 5):
            for z in range(Z0 + 4, Z0 + 10):
                S.set(x, 1, z, st['rug'])
        for z in (Z0 + 5, Z0 + 6, Z0 + 7):
            S.mod('sofa', X0, 1, z, 'east')
        for x in (X0 + 2, X0 + 3):
            S.mod('sofa', x, 1, Z1, 'north')
        S.mod('armchair', X0 + 5, 1, Z0 + 6, 'west')
        S.mod('wooden_table', X0 + 2, 1, Z0 + 6)
        S.mod('wooden_table', X0 + 3, 1, Z0 + 6)
        S.set(X0 + 8, 1, Z0 + 6, 'barrel', facing='up', open='false')
        S.mod(R.choice(['broken_lcd_tv', 'lcd_tv']), X0 + 8, 2, Z0 + 6, 'west')
        for z in (Z0 + 8, Z0 + 9):
            for y in (1, 2):
                S.set(X0 + 8, y, z, 'bookshelf')
        S.chest(X0 + 7, 1, Z1, 'north', LOOT)
        S.set(X0 + 8, 1, Z0 + 2, 'potted_fern')
        S.mod('scattered_papers', X0 + 4, 1, Z0 + 2, R.choice(HORIZ))
        self.S.keep.update({(X0, 1, z) for z in (Z0 + 5, Z0 + 6, Z0 + 7)} | {(x, 1, Z1) for x in (X0 + 2, X0 + 3)})

    def kitchen(self):
        S, R = self.S, self.R
        X0, Z0, X1 = self.X0, self.Z0, self.X1
        S.tall('fridge', X0 + 10, 1, Z0, 'south')
        line = ['kitchen_counter', 'kitchen_sink', 'stove', 'kitchen_counter', 'kitchen_counter']
        for i, name in enumerate(line):
            if X0 + 11 + i <= X1:
                S.mod(name, X0 + 11 + i, 1, Z0, 'south')
        for x in (X0 + 12, X0 + 13):
            S.mod('wooden_table', x, 1, Z0 + 3)
            S.mod('wooden_chair', x, 1, Z0 + 2, 'south')
            if R.random() < 0.7:
                S.mod('wooden_chair', x, 1, Z0 + 4, R.choice(['north', 'east', 'west']))
        S.set(X1, 1, Z0 + 5, 'barrel', facing='up', open='false')
        S.chest(X1, 1, Z0 + 4, 'west', LOOT)

    def bathroom(self):
        S = self.S
        X0, Z0, X1, Z1 = self.X0, self.Z0, self.X1, self.Z1
        S.mod('bathtub', X1, 1, Z1, 'north')
        S.mod('toilet', X0 + 10, 1, Z1, 'north')
        S.set(X0 + 12, 1, Z1, 'cauldron')
        S.mod('blood_pool', X0 + 12, 1, Z0 + 8, 'north')

    def bedrooms(self):
        S, R, st = self.S, self.R, self.st
        X0, Z0, X1, Z1 = self.X0, self.Z0, self.X1, self.Z1
        for x in range(X0 + 2, X0 + 6):
            S.set(x, 6, Z1 - 2, st['rug'])
        for x in (X0 + 3, X0 + 4):
            S.set(x, 6, Z1, st['bed'], facing='south', part='head', occupied='false')
            S.set(x, 6, Z1 - 1, st['bed'], facing='south', part='foot', occupied='false')
        S.set(X0 + 2, 6, Z1, 'barrel', facing='up', open='false')
        S.chest(X0 + 5, 6, Z1, 'north', LOOT)
        S.tall('wardrobe', X0, 6, Z0 + 4, 'east')
        S.tall('wardrobe', X0, 6, Z0 + 5, 'east')
        S.mod('armchair', X0 + 7, 6, Z0 + 3, 'south')
        S.set(X1, 6, Z1, st['kid_bed'], facing='east', part='head', occupied='false')
        S.set(X1 - 1, 6, Z1, st['kid_bed'], facing='east', part='foot', occupied='false')
        for x in range(X0 + 10, X0 + 14):
            for z in range(Z0 + 5, Z0 + 8):
                S.set(x, 6, z, st['kid_rug'])
        S.mod('school_desk', X0 + 10, 6, Z0 + 3, 'south')
        S.mod('wooden_chair', X0 + 10, 6, Z0 + 4, 'north')
        S.chest(X0 + 9, 6, Z1, 'north', LOOT)
        for y in (6, 7):
            S.set(X1, y, Z0 + 3, 'bookshelf')
        S.mod('backpack', X0 + 13, 6, Z0 + 9, R.choice(HORIZ))
        S.tall('wardrobe', X1, 6, Z0 + 5, 'west')
        S.mod('scattered_papers', X0 + 7, 6, Z0, R.choice(HORIZ))
        S.mod(R.choice(['corpse_bitten', 'corpse_skeleton', 'corpse_legless']), X0 + 10, 6, Z0 + 1, R.choice(['east', 'west']))
        S.blood(X0 + 9, 6, Z0)

    def collapse(self, cx, cy, cz, rx, ry, rz, floor=1):
        S, R = self.S, self.R
        hit = []
        for x in range(cx - rx - 1, cx + rx + 2):
            for y in range(max(cy - ry - 1, 1), cy + ry + 2):
                for z in range(cz - rz - 1, cz + rz + 2):
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                    if d + (noise2(x * 3 + y, z * 3 - y, 2, S.seed) - 0.5) * 0.6 < 1 and S.get(x, y, z) not in (None, 'air'):
                        S.set(x, y, z, 'air')
                        S.keep.discard((x, y, z))
                        hit.append((x, z))
        for x, z in hit:
            if R.random() < 0.35:
                y = floor
                while S.get(x, y, z) not in (None, 'air') and y < SY - 1:
                    y += 1
                S.set(x, y, z, R.choice(RUBBLE + [self.st['wall'], self.st['wall']]))

    def open_sky(self):
        S, R = self.S, self.R
        for x in range(self.hx0, self.hx1 + 1):
            for z in range(self.hz0, self.hz1 + 1):
                top = None
                for y in range(SY - 1, -1, -1):
                    if S.get(x, y, z) not in (None, 'air'):
                        top = y
                        break
                if top is None or (x, top + 1, z) in S.keep:
                    continue
                name = S.get(x, top, z)
                if name in (self.st['floor'], self.st['floor2'], 'coarse_dirt', 'gravel', 'cobblestone') and R.random() < 0.55:
                    S.set(x, top, z, 'moss_block')
                    if R.random() < 0.6:
                        S.set(x, top + 1, z, R.choice(['short_grass', 'short_grass', 'fern']))

    def overgrow(self):
        S, R = self.S, self.R
        for (x, y, z), (name, props) in list(S.blocks.items()):
            if name not in (self.st['wall'], self.st['post'], self.st['base']) or y < 1:
                continue
            outside = not (self.hx0 < x < self.hx1 and self.hz0 < z < self.hz1)
            if outside and R.random() < 0.05:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if S.get(x + dx, y, z + dz) is None and not (self.hx0 <= x + dx <= self.hx1 and self.hz0 <= z + dz <= self.hz1):
                        for dy in range(0, R.randint(1, 2)):
                            if S.get(x + dx, y + dy, z + dz) is None:
                                S.set(x + dx, y + dy, z + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')
                        break
        for x in range(self.hx0 - 1, self.hx1 + 2):
            for z in (self.hz0 - 1, self.hz1 + 1):
                if R.random() < 0.3 and S.get(x, 1, z) is None:
                    self.bush(x, z)

    def roof_top(self, x, z):
        for y in range(SY - 1, 9, -1):
            if self.S.get(x, y, z) not in (None, 'air'):
                return y
        return None

    def decay(self):
        S, R = self.S, self.R
        for _ in range(3):
            x, z = R.randint(self.hx0 + 2, self.hx1 - 2), R.randint(self.hz0 + 2, self.hz1 - 2)
            r = R.choice([1, 1.5, 2])
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if dx * dx + dz * dz <= r * r + R.random():
                        top = self.roof_top(x + dx, z + dz)
                        if top is None:
                            continue
                        for y in range(10, top + 1):
                            S.set(x + dx, y, z + dz, 'air')
                        if (x + dx, 6, z + dz) not in S.keep and S.get(x + dx, 6, z + dz) in (None, 'air') and R.random() < 0.5:
                            S.set(x + dx, 6, z + dz, R.choice(RUBBLE[:3] + [self.st['band']]))
        for _ in range(R.randint(2, 4)):
            x, z = R.randint(self.X0 + 1, self.X1 - 1), R.randint(self.Z0 + 3, self.Z1 - 1)
            if any((x + dx, 6, z) in S.keep for dx in (0, 1)):
                continue
            for dx in (0, 1):
                S.set(x + dx, 5, z, 'air')
                if (x + dx, 1, z) not in S.keep and S.get(x + dx, 1, z) in (None, 'air', self.st['rug']):
                    S.set(x + dx, 1, z, R.choice(RUBBLE))
        for x in range(self.X0, self.X1 + 1):
            for z in range(self.Z0, self.Z1 + 1):
                if S.get(x, 0, z) == self.st['floor'] and S.get(x, 1, z) in (None, 'air') and R.random() < 0.14:
                    S.set(x, 0, z, R.choice(['moss_block', 'moss_block', 'coarse_dirt', 'rooted_dirt']))
                    if R.random() < 0.6:
                        S.set(x, 1, z, R.choice(['short_grass', 'fern', 'moss_carpet']))
        walls = [('x', self.hz1, x) for x in range(self.X0 + 8, self.X1 - 1)] + [('z', self.hx0, z) for z in range(self.Z0 + 3, self.Z1 - 2)]
        side, fixed, start = R.choice(walls)
        for k in range(R.randint(2, 3)):
            for y in range(R.randint(1, 2), R.randint(4, 8)):
                x, z = (start + k, fixed) if side == 'x' else (fixed, start + k)
                if (x, y, z) not in S.keep:
                    S.set(x, y, z, 'air')
        for _ in range(R.randint(7, 11)):
            x, z = R.randint(self.hx0 - 1, self.hx1 + 1), R.randint(self.hz0 - 1, self.hz1 + 1)
            top = self.roof_top(x, z)
            if top is None:
                continue
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    t = self.roof_top(x + dx, z + dz)
                    if t is not None and R.random() < 0.7 and S.get(x + dx, t + 1, z + dz) in (None, 'air'):
                        S.set(x + dx, t + 1, z + dz, R.choice(['oak_leaves', 'oak_leaves', 'azalea_leaves']), persistent='true', distance='1', waterlogged='false')
                        if R.random() < 0.25 and S.get(x + dx, t + 2, z + dz) in (None, 'air'):
                            S.set(x + dx, t + 2, z + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')

    def ruin(self):
        S = self.S
        self.decay()
        S.weather(glass=0.65, crack=0.08, floor_moss=0.12, cobweb=0.06, vine=0.2,
                  walls=(self.st['wall'], self.st['inner'], self.st['base'], self.st['post']))
        for (x, y, z), (name, props) in list(S.blocks.items()):
            if name == self.st['wall'] and self.R.random() < 0.07:
                S.set(x, y, z, self.st['crack'])
        self.open_sky()
        self.overgrow()

    def build(self, damage):
        self.yard()
        self.shell()
        self.roof()
        self.windows()
        self.partitions()
        self.staircase()
        if self.st.get('porch'):
            self.porch()
        if self.st.get('balcony'):
            self.balcony()
        self.living_room()
        self.kitchen()
        self.bathroom()
        self.bedrooms()
        damage(self)
        self.ruin()
        self.S.fill_air()
        self.S.validate(verbose=False)
        return self.S

    def porch(self):
        S, st = self.S, self.st
        z0, z1 = self.hz1 + 1, self.hz1 + 3
        for x in range(self.X0 + 1, self.X0 + 10):
            for z in range(z0, z1 + 1):
                S.set(x, 0, z, 'spruce_planks')
                S.slab(x, 4, z, 'spruce_slab')
        for x in (self.X0 + 1, self.X0 + 9):
            for y in range(1, 4):
                S.set(x, y, z1, 'spruce_fence')
        for x in range(self.X0 + 2, self.X0 + 9):
            if abs(x - self.door_x) > 0:
                S.set(x, 1, z1, 'spruce_fence')
        S.mod('wooden_chair', self.X0 + 2, 1, z0, 'south')
        S.mod('wooden_bench', self.X0 + 7, 1, z0, 'south')

    def balcony(self):
        S = self.S
        z0, z1 = self.hz1 + 1, self.hz1 + 2
        for x in range(self.X0 + 1, self.X0 + 8):
            for z in range(z0, z1 + 1):
                S.set(x, 5, z, 'polished_andesite')
            S.set(x, 6, z1, 'andesite_wall')
        for z in range(z0, z1 + 1):
            S.set(self.X0 + 1, 6, z, 'andesite_wall')
            S.set(self.X0 + 7, 6, z, 'andesite_wall')
        for y in (7, 8):
            S.set(self.X0 + 5, y, self.hz1, self.st['wall'])
        self.door(self.X0 + 5, 6, self.hz1, 'north')
        S.mod('wooden_chair', self.X0 + 3, 6, z0, 'south')
        S.set(self.X0 + 6, 6, z0, 'potted_dead_bush')


def brick_damage(h):
    h.collapse(h.hx1 - 1, 10, h.hz0 + 1, 5, 4, 4, floor=1)
    h.collapse(h.X0 + 4, 13, h.Z1 - 1, 3, 2, 2, floor=6)
    h.S.mod('corpse_sitting', h.X0 + 6, 1, h.Z0 + 3, 'south')


def wooden_damage(h):
    tx, tz = h.X0 + 6, h.Z0 + 9
    for y in range(1, SY - 4):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if y >= 5 and abs(dx) + abs(dz) <= 3 and h.S.get(tx + dx, y, tz + dz) not in (None, 'air'):
                    h.S.set(tx + dx, y, tz + dz, 'air')
                    h.S.keep.discard((tx + dx, y, tz + dz))
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            h.S.set(tx + dx, 0, tz + dz, 'rooted_dirt' if dx or dz else 'dirt')
            if (dx or dz) and h.S.get(tx + dx, 1, tz + dz) not in (None, 'air') and (tx + dx, 1, tz + dz) not in h.S.keep:
                h.S.set(tx + dx, 1, tz + dz, 'air')
    h.S.tree(tx, tz, 14, leaves='oak_leaves', log='oak_log')
    h.collapse(h.hx1 - 2, 9, h.hz1 - 2, 3, 3, 3, floor=1)
    h.S.mod('dead_fox', h.X0 + 2, 1, h.Z0 + 2, 'east')


def plaster_damage(h):
    h.collapse(h.hx0 + 3, 9, h.hz0 + 4, 5, 5, 5, floor=1)
    h.collapse(h.hx1, 4, h.hz1 - 3, 2, 3, 3, floor=1)
    h.S.mod('corpse_rubble', h.X0 + 6, 1, h.Z0 + 4, 'west')


HOUSES = [
    ('brick_house', 501, 7, 6, 18, 14, brick_damage),
    ('wooden_house', 502, 6, 5, 18, 14, wooden_damage),
    ('plaster_house', 503, 6, 6, 18, 14, plaster_damage),
]


def build_all():
    elements = []
    for name, seed, hx0, hz0, w, d, damage in HOUSES:
        S = House(name, seed, hx0, hz0, w, d).build(damage)
        p = os.path.join(DATA, 'structure', 'house', name + '.nbt')
        print(name, S.save(p))
        S.preview(name, cut=(4, 9))
        elements.append({'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:house/' + name,
                                                  'processors': 'minecraft:empty', 'projection': 'rigid'}})
    pp = os.path.join(DATA, 'worldgen/template_pool/house/start.json')
    os.makedirs(os.path.dirname(pp), exist_ok=True)
    json.dump({'fallback': 'minecraft:empty', 'elements': elements}, open(pp, 'w'), indent=2)
    worldgen('house', 1, 48, 3)
    loot('house')


if __name__ == '__main__':
    build_all()
