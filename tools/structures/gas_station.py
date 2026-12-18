import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lib import Struct, SOLID

SX, SY, SZ = 46, 14, 36
S = Struct(SX, SY, SZ, seed=7)
R = S.rng

STORE = (2, 16, 8, 28)
CANOPY = (23, 40, 5, 30)
ISLANDS = (26, 34)
COLUMNS = [(26, 11), (26, 24), (34, 11), (34, 24)]
PUMPS_Z = (15, 20)


def noise2(x, z, cell, seed):
    def h(ix, iz):
        n = (ix * 73856093) ^ (iz * 19349663) ^ (seed * 83492791)
        n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    fx, fz = x / cell, z / cell
    ix, iz = math.floor(fx), math.floor(fz)
    tx, tz = fx - ix, fz - iz
    tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
    a = h(ix, iz) * (1 - tx) + h(ix + 1, iz) * tx
    b = h(ix, iz + 1) * (1 - tx) + h(ix + 1, iz + 1) * tx
    return a * (1 - tz) + b * tz


def ground():
    for x in range(SX):
        for z in range(SZ):
            n = noise2(x, z, 5, 1)
            block = 'black_concrete' if n > 0.68 else 'gray_concrete'
            if noise2(x, z, 3, 2) > 0.8:
                block = 'gray_concrete_powder'
            S.set(x, 0, z, block)
    for z in range(STORE[2] - 1, STORE[3] + 2):
        for x in range(STORE[1] + 1, STORE[1] + 3):
            S.set(x, 0, z, 'smooth_stone')
    for z in range(STORE[2], STORE[3] + 1, 3):
        for x in range(STORE[1] + 4, STORE[1] + 9):
            if R.random() > 0.25:
                S.set(x, 0, z, 'white_concrete')
    for x in range(CANOPY[0] - 2, CANOPY[1] + 3):
        for z in (CANOPY[2] - 3, CANOPY[3] + 3):
            if R.random() > 0.3 and z < SZ:
                S.set(x, 0, z, 'yellow_concrete')


def store():
    x0, x1, z0, z1 = STORE
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            S.set(x, 0, z, 'white_concrete' if (x + z) % 2 == 0 else 'light_gray_concrete')
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(1, 6):
                if edge:
                    S.set(x, y, z, 'stone_bricks' if y == 1 else 'white_terracotta')
            S.set(x, 6, z, 'gray_concrete')
            if edge:
                S.set(x, 7, z, 'smooth_stone_slab', type='bottom')
    for z in range(z0 + 1, z1):
        if (z - z0) % 5 == 0:
            for y in range(1, 6):
                S.set(x1, y, z, 'white_concrete')
            continue
        for y in range(1, 5):
            S.set(x1, y, z, 'glass_pane')
        S.set(x1, 1, z, 'stone_bricks')
    for z in (18, 19):
        S.set(x1, 1, z, 'iron_door', facing='east', half='lower', hinge='left' if z == 18 else 'right', open='false', powered='false')
        S.set(x1, 2, z, 'iron_door', facing='east', half='upper', hinge='left' if z == 18 else 'right', open='false', powered='false')
        S.set(x1, 3, z, 'glass_pane')
        S.set(x1, 4, z, 'glass_pane')
    for z in range(z0, z1 + 1):
        S.set(x1 + 1, 5, z, 'red_concrete')
        S.set(x1 + 1, 6, z, 'white_concrete')
    for x in (x0, x1):
        pass
    for z in (12, 24):
        for y in (3, 4):
            S.set(x0, y, z, 'glass_pane')
    for x in range(5, 13, 4):
        for y in (3, 4):
            S.set(x, y, z0, 'glass_pane')
            S.set(x, y, z1, 'glass_pane')
    S.set(x0, 1, 12, 'iron_door', facing='west', half='lower', hinge='left', open='false', powered='false')
    S.set(x0, 2, 12, 'iron_door', facing='west', half='upper', hinge='left', open='false', powered='false')
    S.set(x0, 3, 12, 'white_terracotta')
    for z in range(z0 + 1, z1):
        S.set(x0 + 1, 1, z, 'white_concrete')
        S.set(x0 + 1, 2, z, 'white_concrete')
        S.set(x0 + 1, 3, z, 'white_concrete')
        S.set(x0 + 2, 1, z, 'light_blue_stained_glass_pane')
        S.set(x0 + 2, 2, z, 'light_blue_stained_glass_pane')
        S.set(x0 + 2, 3, z, 'white_concrete' if z % 4 == 0 else 'light_blue_stained_glass_pane')
    for z in (12, 13):
        for y in (1, 2, 3):
            S.set(x0 + 1, y, z, None)
            S.set(x0 + 2, y, z, None)
    for zr in (12, 16, 20):
        for x in range(6, 12):
            S.set(x, 1, zr, 'spruce_planks')
            S.set(x, 2, zr, 'spruce_slab', type='top')
            if R.random() < 0.35:
                S.set(x, 3, zr, R.choice(['flower_pot', 'candle', 'brown_mushroom']), **({'candles': 1, 'lit': 'false', 'waterlogged': 'false'} if False else {}))
    for x in range(12, 15):
        S.set(x, 1, 24, 'smooth_quartz')
        S.set(x, 2, 24, 'quartz_slab', type='bottom')
    for z in range(25, 28):
        S.set(12, 1, z, 'smooth_quartz')
        S.set(12, 2, z, 'quartz_slab', type='bottom')
    S.set(13, 2, 24, 'smoker', facing='north', lit='false')
    for x in range(x0 + 3, x1):
        for z in range(z0 + 1, z1):
            if (x - x0) % 4 == 2 and (z - z0) % 5 == 2:
                S.set(x, 6, z, 'white_stained_glass')
    for x, y, z in ((x0 + 3, 2, 8), (3, 3, 9)):
        pass
    for dx in (0, 1):
        for dz in (0, 1):
            S.set(5 + dx, 7, 12 + dz, 'light_gray_concrete')
            S.set(10 + dx, 7, 20 + dz, 'light_gray_concrete')
    S.set(5, 8, 12, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
    S.set(10, 8, 20, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')


def canopy():
    x0, x1, z0, z1 = CANOPY
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            S.set(x, 6, z, 'white_concrete')
            S.set(x, 7, z, 'red_concrete' if edge else 'light_gray_concrete')
            if edge:
                S.set(x, 8, z, 'smooth_stone_slab', type='bottom')
    for x in range(x0 + 3, x1 - 1, 4):
        for z in range(z0 + 3, z1 - 1, 4):
            S.set(x, 6, z, 'white_stained_glass')
    for x, z in COLUMNS:
        S.set(x, 1, z, 'polished_andesite')
        for y in range(2, 6):
            S.set(x, y, z, 'white_concrete')
    for ix in ISLANDS:
        for z in range(9, 27):
            for x in (ix, ix + 1):
                if S.get(x, 1, z) is None:
                    S.set(x, 1, z, 'smooth_stone_slab', type='bottom')
        for pz in PUMPS_Z:
            for x in (ix, ix + 1):
                S.set(x, 1, pz, 'gray_concrete')
                S.set(x, 2, pz, 'white_concrete')
                S.set(x, 3, pz, 'black_stained_glass')
                S.set(x, 4, pz, 'red_concrete')
            S.set(ix - 1, 2, pz, 'lever', face='wall', facing='west', powered='false')
            S.set(ix + 2, 2, pz, 'lever', face='wall', facing='east', powered='false')
        S.set(ix, 2, 26, 'cauldron')


def pylon():
    x, z = 42, 2
    for y in range(1, 8):
        S.set(x, y, z, 'gray_concrete')
        S.set(x + 1, y, z, 'gray_concrete')
    for xx in range(40, 46):
        for y in range(8, 12):
            border = xx in (40, 45) or y in (8, 11)
            S.set(xx, y, z, 'white_concrete' if border else 'black_concrete')
        S.set(xx, 11, z, 'red_concrete')
        S.set(xx, 12, z, 'white_concrete')


def car():
    x0, z0 = 19, 30
    for x in range(x0, x0 + 6):
        for z in (z0, z0 + 1):
            S.set(x, 1, z, 'smooth_sandstone')
    for x in (x0 + 1, x0 + 4):
        for z in (z0, z0 + 1):
            S.set(x, 1, z, 'black_concrete')
    for x in range(x0 + 1, x0 + 5):
        for z in (z0, z0 + 1):
            S.set(x, 2, z, 'black_stained_glass' if x in (x0 + 2, x0 + 3) else 'smooth_sandstone')
            S.set(x, 3, z, 'smooth_sandstone_slab', type='bottom')
    for x in (x0, x0 + 5):
        for z in (z0, z0 + 1):
            S.set(x, 2, z, 'smooth_sandstone_slab', type='bottom')
    for x, y, z in ((x0 + 2, 1, z0), (x0 + 5, 1, z0 + 1), (x0 + 3, 3, z0)):
        S.set(x, y, z, 'orange_terracotta' if y == 1 else 'smooth_sandstone_slab', **({'type': 'bottom'} if y == 3 else {}))


def dumpster():
    for z in (3, 4, 5):
        S.set(1, 1, z, 'green_terracotta')
        S.set(0, 1, z, 'green_terracotta')
        S.set(1, 2, z, 'dark_oak_trapdoor', facing='east', half='bottom', open='false', powered='false', waterlogged='false')
        S.set(0, 2, z, 'dark_oak_trapdoor', facing='east', half='bottom', open='false', powered='false', waterlogged='false')


def tree(x, z, height=5):
    S.set(x, 0, z, 'dirt')
    for y in range(1, height + 1):
        S.set(x, y, z, 'oak_log', axis='y')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(height - 1, height + 2):
                if abs(dx) + abs(dz) + max(0, dy - height) * 2 <= 3 and S.get(x + dx, dy, z + dz) is None and R.random() > 0.15:
                    S.set(x + dx, dy, z + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1)):
        S.set(x + dx, 0, z + dz, 'grass_block', snowy='false')


def weather():
    x0, x1, z0, z1 = STORE
    for (x, y, z), (name, props) in list(S.blocks.items()):
        r = R.random()
        if name == 'stone_bricks':
            if r < 0.3:
                S.set(x, y, z, 'mossy_stone_bricks')
            elif r < 0.5:
                S.set(x, y, z, 'cracked_stone_bricks')
        elif name == 'white_terracotta':
            n = noise2(x + z, y * 3, 3, 5)
            if n > 0.72:
                S.set(x, y, z, 'light_gray_terracotta')
        elif name in ('glass_pane', 'light_blue_stained_glass_pane') and r < 0.45:
            S.set(x, y, z, None)
        elif name == 'white_stained_glass' and r < 0.5:
            S.set(x, y, z, None)
        elif name == 'iron_door' and z == 19 and x == x1:
            S.set(x, y, z, None)
    for x in range(SX):
        for z in range(SZ):
            if S.get(x, 0, z) not in ('gray_concrete', 'black_concrete', 'gray_concrete_powder', 'white_concrete', 'yellow_concrete', 'smooth_stone'):
                continue
            border = min(x, z, SX - 1 - x, SZ - 1 - z)
            n = noise2(x, z, 4, 9)
            crack = noise2(x * 2.3, z * 0.7, 2, 11) > 0.84 or noise2(x * 0.6, z * 2.1, 2, 12) > 0.86
            grass_chance = max(0.0, 0.75 - border * 0.18) + (0.25 if n > 0.72 else 0.0)
            covered = S.get(x, 1, z) is not None
            if R.random() < grass_chance and not covered:
                S.set(x, 0, z, 'grass_block', snowy='false')
            elif crack and not covered:
                S.set(x, 0, z, R.choice(['gravel', 'coarse_dirt', 'grass_block', 'grass_block', 'moss_block']), **({'snowy': 'false'} if False else {}))
                if S.get(x, 0, z) == 'grass_block':
                    S.set(x, 0, z, 'grass_block', snowy='false')
    for (x, y, z), (name, props) in list(S.blocks.items()):
        if y == 0 and name in ('grass_block', 'moss_block') and S.get(x, 1, z) is None:
            r = R.random()
            if r < 0.35:
                S.set(x, 1, z, 'short_grass')
            elif r < 0.42:
                S.set(x, 1, z, 'fern')
            elif r < 0.46:
                S.set(x, 1, z, R.choice(['poppy', 'dandelion']))
            elif r < 0.52:
                S.set(x, 1, z, 'tall_grass', half='lower')
                S.set(x, 2, z, 'tall_grass', half='upper')
        elif y == 0 and name == 'coarse_dirt' and S.get(x, 1, z) is None and R.random() < 0.3:
            S.set(x, 1, z, 'dead_bush')
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if S.get(x, 0, z) in ('white_concrete', 'light_gray_concrete') and noise2(x, z, 3, 21) > 0.7:
                S.set(x, 0, z, R.choice(['coarse_dirt', 'gravel', 'moss_block']))
                if S.get(x, 1, z) is None and R.random() < 0.4:
                    S.set(x, 1, z, 'moss_carpet')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if S.get(x, 6, z) == 'gray_concrete' and noise2(x, z, 4, 31) > 0.62:
                S.set(x, 7, z, 'moss_carpet') if S.get(x, 7, z) is None else None
    holes = [(6, 20), (7, 20), (6, 21), (13, 11)]
    for x, z in holes:
        S.set(x, 6, z, None)
        S.set(x, 1, z, R.choice(['gravel', 'cobblestone'])) if S.get(x, 1, z) is None else None
    cx0, cx1, cz0, cz1 = CANOPY
    for x in range(cx1 - 6, cx1 + 1):
        for z in range(cz1 - 6, cz1 + 1):
            for y in (6, 7, 8):
                S.set(x, y, z, None)
    for z in range(cz1 - 6, cz1 + 1):
        for k in range(6):
            x = cx1 - 6 + k
            y = 6 - k
            if y < 1:
                break
            edge = z == cz1 or k == 5
            S.set(x, y, z, 'red_concrete' if edge and R.random() < 0.8 else 'light_gray_concrete')
            if S.get(x, y - 1, z) is None and y > 1 and R.random() < 0.6:
                S.set(x, y - 1, z, 'white_concrete')
    for z in range(cz1 - 6, cz1 + 1, 3):
        S.set(cx1 - 7, 5, z, 'iron_bars')
    debris = ['light_gray_concrete', 'red_concrete', 'white_concrete', 'gravel', 'white_concrete']
    for _ in range(26):
        x = R.randint(cx1 - 5, cx1 + 1)
        z = R.randint(cz1 - 5, cz1 + 1)
        y = 1
        while S.get(x, y, z) is not None and y < 4:
            y += 1
        if y < 4 and S.get(x, y - 1, z) in SOLID | {None} and (y == 1 or S.solid(x, y - 1, z)):
            S.set(x, y, z, R.choice(debris))
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if S.get(x, 6, z) == 'white_concrete' and R.random() < 0.05 and (x, z) not in COLUMNS:
                S.set(x, 6, z, None)
            if S.get(x, 6, z) is not None and S.get(x, 5, z) is None and R.random() < 0.025:
                for y in range(5, 5 - R.randint(1, 3), -1):
                    if S.get(x, y, z) is None:
                        S.set(x, y, z, 'chain', axis='y', waterlogged='false')
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            if S.get(x, 7, z) == 'light_gray_concrete' and noise2(x, z, 3, 41) > 0.66:
                if S.get(x, 8, z) is None:
                    S.set(x, 8, z, R.choice(['moss_carpet', 'oak_leaves']), **({} if False else {}))
                    if S.get(x, 8, z) == 'oak_leaves':
                        S.set(x, 8, z, 'oak_leaves', persistent='true', distance='1', waterlogged='false')
    vines()
    cobwebs()


def vines():
    dirs = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}
    candidates = []
    for (x, y, z), (name, _) in list(S.blocks.items()):
        if name in ('white_terracotta', 'light_gray_terracotta', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'white_concrete', 'red_concrete') and y >= 2:
            candidates.append((x, y, z))
    R.shuffle(candidates)
    placed = 0
    for x, y, z in candidates:
        if placed > 70:
            break
        if noise2(x + y, z, 3, 51) < 0.6:
            continue
        for face, (dx, dy, dz) in dirs.items():
            px, py, pz = x - dx, y, z - dz
            if S.get(px, py, pz) is None and 0 <= px < SX and 0 <= pz < SZ:
                length = R.randint(1, 4)
                for k in range(length):
                    yy = py - k
                    if yy < 1 or S.get(px, yy, pz) is not None or not S.solid(px + dx, yy, pz + dz):
                        break
                    S.set(px, yy, pz, 'vine', **{f: str(f == face).lower() for f in dirs}, up='false')
                    placed += 1
                break
    for x in range(CANOPY[0], CANOPY[1] + 1):
        for z in range(CANOPY[2], CANOPY[3] + 1):
            if S.get(x, 6, z) is not None and S.get(x, 5, z) is None and noise2(x, z, 3, 61) > 0.72:
                for k in range(R.randint(1, 3)):
                    if S.get(x, 5 - k, z) is None:
                        S.set(x, 5 - k, z, 'vine', north='false', south='false', east='false', west='false', up=str(k == 0).lower())
                        if k > 0:
                            S.set(x, 5 - k, z, None)
                            break


def cobwebs():
    x0, x1, z0, z1 = STORE
    spots = [(x0 + 1, 5, z0 + 1), (x0 + 1, 5, z1 - 1), (x1 - 1, 5, z0 + 1), (x1 - 1, 5, z1 - 1), (8, 3, 16), (10, 3, 12), (x0 + 3, 4, z0 + 1)]
    for x, y, z in spots:
        if S.get(x, y, z) is None:
            S.set(x, y, z, 'cobweb')


ground()
store()
canopy()
pylon()
car()
dumpster()
tree(19, 3, 6)
tree(44, 33, 5)
weather()

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/prev/gas_station.nbt'
    n, p = S.save(out)
    print('blocks', n, 'palette', p)
    S.render('/home/claude/prev/gas_station_a.png', yaw=-30, pitch=32)
    S.render('/home/claude/prev/gas_station_b.png', yaw=150, pitch=32)
