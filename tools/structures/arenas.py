import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, DATA, HORIZ, STEP, write_single, worldgen, loot

N = 35
C = 17


def ring(x, z):
    return math.hypot(x - C, z - C)


def chain_fence(S, x0, z0, x1, z1, gaps=(), y=1, h=3):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            if (x, z) in gaps:
                continue
            post = (x + z) % 4 == 0
            for dy in range(h):
                if post:
                    S.set(x, y + dy, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
                else:
                    S.set(x, y + dy, z, 'iron_bars')
            S.mod('barbed_wire', x, y + h, z, 'north')


def clear_center(S, y):
    for x in range(C - 2, C + 3):
        for z in range(C - 2, C + 3):
            S.keep.add((x, y, z))


def burn_pit():
    G = 3
    S = B(N, 14, N, seed=8101)
    R = S.R
    for x in range(N):
        for z in range(N):
            d = ring(x, z)
            n = noise2(x, z, 4, 11)
            if d <= 9:
                S.fill(x, 0, z, x, 0, z, 'stone')
                top = 'coal_block' if n > 0.8 else ('gray_concrete_powder' if n > 0.45 else ('bone_block' if n > 0.38 else 'coarse_dirt'))
                S.set(x, 1, z, top, axis='y') if top == 'bone_block' else S.set(x, 1, z, top)
            elif d <= 11:
                S.fill(x, 0, z, x, G - 1, z, 'dirt')
                step = int(d - 9)
                S.set(x, 1 + step, z, 'coarse_dirt' if n > 0.4 else 'gravel')
            else:
                S.fill(x, 0, z, x, G - 1, z, 'dirt')
                S.set(x, G, z, 'coarse_dirt' if n > 0.66 else ('gravel' if n > 0.55 else 'grass_block'), **({'snowy': 'false'} if n <= 0.55 else {}))
    for z in range(C + 9, N):
        for x in range(C - 1, C + 2):
            depth = max(1, min(G, 1 + (z - (C + 8)) // 2))
            for y in range(0, depth):
                S.set(x, y, z, 'dirt')
            S.set(x, depth, z, 'gravel')
            for y in range(depth + 1, G + 1):
                S.set(x, y, z, 'air')
    for _ in range(26):
        a = R.random() * math.tau
        r = 3.5 + R.random() * 5
        x, z = int(C + math.cos(a) * r), int(C + math.sin(a) * r)
        if S.get(x, 2, z) in (None, 'air'):
            S.mod(R.choice(['body_bag', 'corpse_skeleton', 'corpse_torso', 'corpse_bitten', 'corpse_legless']), x, 2, z, R.choice(HORIZ))
    for x, z in ((C - 5, C - 3), (C + 4, C + 5), (C + 6, C - 4), (C - 3, C + 6)):
        S.set(x, 2, z, 'campfire', lit='true', signal_fire='false', facing='north', waterlogged='false')
    for _ in range(10):
        x, z = C + R.randint(-8, 8), C + R.randint(-8, 8)
        if ring(x, z) < 8 and abs(x - C) + abs(z - C) > 3:
            S.set(x, 1, z, 'magma_block')
    chain_fence(S, 2, 2, N - 3, N - 3, gaps={(x, N - 3) for x in range(C - 2, C + 3)}, y=G + 1)
    for x, z, f in ((4, 5, 'east'), (29, 8, 'west'), (6, 28, 'east')):
        for dz in range(3):
            S.mod('hazard_barrel', x, G + 1, z + dz, f)
    S.vehicle('military_truck', 27, G + 1, 20, 'north')
    tower(S, 4, 22, G + 1)
    for x in (C - 3, C + 3):
        S.mod('concrete_barrier', x, G + 1, N - 2, 'north')
    S.mod('biohazard_sign', 3, G + 3, 22, 'west')
    S.mod('biohazard_sign', 8, G + 3, 25, 'east')
    S.chest(29, G + 1, 27, 'west', 'deadmeridian:chests/boss_arena')
    for x, z in ((26, 26), (9, 9)):
        S.blood(x, G + 1, z)
    for x, z, h in ((1, 1, 5), (33, 32, 4), (32, 3, 5)):
        S.tree(x, z, h, y=G, log='spruce_log', leaves='spruce_leaves')
    burn_extras(S, G)
    S.fill_air()
    S.grow(0.25)
    S.validate(ground_y=0)
    return S, 1 - G


def tower(S, x, z, y):
    for dx in (0, 3):
        for dz in (0, 3):
            for dy in range(6):
                S.set(x + dx, y + dy, z + dz, 'spruce_log', axis='y')
    S.fill(x, y + 6, z, x + 3, y + 6, z + 3, 'spruce_planks')
    for dx in range(4):
        for dz in range(4):
            if dx in (0, 3) or dz in (0, 3):
                S.set(x + dx, y + 7, z + dz, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
    for dy in range(6):
        S.set(x + 1, y + dy, z, 'ladder', facing='east', waterlogged='false')
    S.set(x + 1, y + 6, z, 'spruce_trapdoor', facing='east', half='top', open='false', powered='false', waterlogged='false')
    S.mod('sandbag', x + 2, y + 7, z + 1, 'north')
    S.set(x + 2, y + 7, z + 2, 'lantern', hanging='false', waterlogged='false')


def fairground():
    S = B(N, 22, N, seed=8202)
    clear_center(S, 1)
    R = S.R
    S.ground(lambda x, z: 'gravel' if noise2(x, z, 3, 22) > 0.72 else ('dirt_path' if abs(x - C) <= 2 or abs(z - C) <= 2 else ('coarse_dirt' if noise2(x, z, 5, 23) > 0.6 else 'grass_block')))
    for x in range(N):
        for z in range(N):
            if x in (0, N - 1) or z in (0, N - 1):
                if (x + z) % 3 != 0 and not (abs(x - C) <= 2 and z == N - 1):
                    S.set(x, 1, z, 'oak_fence', north='false', south='false', east='false', west='false', waterlogged='false')
    cx, cz = C, 8
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            d = math.hypot(x - cx, z - cz)
            if d <= 4.4:
                S.set(x, 1, z, 'spruce_slab', type='bottom', waterlogged='false')
            if 3.6 <= d <= 4.4:
                S.set(x, 6, z, 'red_wool' if (x + z) % 2 else 'white_wool')
                S.set(x, 7, z, 'red_wool' if (x + z) % 2 else 'white_wool')
            elif d < 3.6:
                S.set(x, 7, z, 'red_wool' if (x * 3 + z) % 2 else 'white_wool')
    for y in range(2, 8):
        S.set(cx, y, cz, 'stripped_oak_log', axis='y')
    for a in range(6):
        ang = a * math.tau / 6
        px, pz = int(round(cx + math.cos(ang) * 3)), int(round(cz + math.sin(ang) * 3))
        for y in range(2, 6):
            S.set(px, y, pz, 'iron_bars' if y != 3 else 'polished_andesite')
    S.set(cx + 2, 2, cz + 3, 'red_wool')
    wx, wz = 4, 23
    for y in range(1, 20):
        for z in range(wz - 9, wz + 10):
            r = math.hypot(z - wz, y - 10)
            if 7.0 <= r <= 8.6 and 0 < z < N - 1:
                S.set(wx - 1, y, z, 'iron_bars')
                S.set(wx + 1, y, z, 'iron_bars')
    for k in range(8):
        ang = k * math.tau / 8
        for t in range(9):
            z, y = int(round(wz + math.cos(ang) * t)), int(round(10 + math.sin(ang) * t))
            if 0 < z < N - 1 and y >= 1:
                S.set(wx, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    for y in range(1, 11):
        for z in (wz - 3, wz + 3):
            S.set(wx, y, z, 'polished_andesite')
    for z, y in ((wz + 7, 13), (wz - 7, 7), (wz, 2), (wz - 5, 15)):
        if 0 < z < N - 1:
            S.fill(wx - 1, y, z, wx + 1, y, z, 'spruce_slab', type='bottom', waterlogged='false')
    for i, (x, z, f, col) in enumerate(((28, 22, 'west', 'yellow_wool'), (28, 28, 'west', 'blue_wool'), (24, 31, 'north', 'red_wool'))):
        stall(S, x, z, f, col)
    for x in range(8, 27, 3):
        S.set(x, 5, 15, 'chain', axis='x', waterlogged='false')
    for x in range(8, 27):
        if S.get(x, 5, 15) in (None, 'air'):
            S.set(x, 5, 15, 'chain', axis='x', waterlogged='false')
    for x in (7, 27):
        for y in range(1, 6):
            S.set(x, y, 15, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
        S.set(x, 6, 15, 'lantern', hanging='false', waterlogged='false')
    booth(S, C - 2, N - 5)
    S.scatter(6, 6, 30, 30, 1, ['corpse_bitten', 'corpse_skeleton', 'trash_bin', 'shopping_cart'], 8)
    for x, z in ((14, 20), (22, 24), (10, 12)):
        S.blood(x, 1, z)
    S.chest(30, 1, 25, 'west', 'deadmeridian:chests/boss_arena')
    for x, z, h in ((32, 4, 5), (2, 33, 4)):
        S.tree(x, z, h)
    S.weather(glass=0.6, crack=0.0, floor_moss=0.05, cobweb=0.02, vine=0.05, walls=('white_wool',))
    fair_extras(S)
    S.fill_air()
    S.grow(0.4)
    S.validate()
    return S, 1


def stall(S, x, z, f, col):
    dx, dz = STEP[f]
    lx, lz = -dz, dx
    for i in range(-1, 2):
        bx, bz = x + lx * i, z + lz * i
        S.set(bx, 1, bz, 'spruce_planks')
        for y in range(1, 4):
            S.set(bx - dx, y, bz - dz, 'spruce_planks')
        S.set(bx, 4, bz, col)
        S.set(bx + dx, 4, bz + dz, 'white_wool' if i % 2 else col)
    for i in (-2, 2):
        for y in range(1, 4):
            S.set(x + lx * i, y, z + lz * i, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
        S.set(x + lx * i, 4, z + lz * i, col)


def booth(S, x, z):
    S.walls(x, z, x + 4, z + 3, 1, 3, 'white_concrete')
    S.fill(x, 4, z, x + 4, 4, z + 3, 'red_concrete')
    S.carve(x + 1, 2, z, x + 3, 2, z)
    S.set(x + 2, 2, z, 'glass_pane', north='false', south='false', east='true', west='true', waterlogged='false')
    S.door(x + 2, 1, z + 3, 'south', open_=True, block='spruce_door')
    S.mod('cash_register', x + 2, 1, z + 1, 'north')


def outpost():
    S = B(N, 18, N, seed=8303)
    clear_center(S, 1)
    R = S.R
    S.ground(lambda x, z: 'gray_concrete' if z <= 8 else ('gravel' if noise2(x, z, 3, 33) > 0.66 else ('coarse_dirt' if noise2(x, z, 4, 34) > 0.6 else 'grass_block')))
    for x in range(N):
        gate = C - 2 <= x <= C + 2
        for y in range(1, 14):
            for z in (3, 4):
                if gate and y <= 6:
                    continue
                S.set(x, y, z, 'light_gray_concrete' if y % 5 else 'gray_concrete')
        if not gate:
            S.mod('barbed_wire', x, 14, 4, 'north')
    for x in range(C - 2, C + 3):
        S.set(x, 6, 4, 'iron_bars')
    for x in (3, 31):
        for y in range(1, 13):
            for z in (5, 6, 7):
                S.set(x, y, z, 'gray_concrete')
        S.fill(x - 1, 13, 5, x + 1, 13, 7, 'smooth_stone')
    for x in range(6, 29, 4):
        S.mod('banner_quarantine', x, 9, 5, 'south')
    S.hole(22, 3, 26, 4, 13, debris=False)
    for x in range(21, 28):
        for y in range(7, 14):
            if abs(x - 24) + max(0, 13 - y) // 2 <= 3:
                S.set(x, y, 3, 'air')
                S.set(x, y, 4, 'air')
    for x, y in ((23, 6), (25, 7), (24, 5)):
        S.set(x, y + 1, 5, 'cobblestone')
    S.blood(24, 1, 6)
    for z in range(9, 14):
        S.mod('sandbag', C - 4, 1, z, 'east')
        S.mod('sandbag', C + 4, 1, z, 'west')
    for x in range(C - 3, C + 4, 2):
        S.mod('concrete_barrier', x, 1, 6, 'north')
    checkpoint(S, 26, 10)
    tent(S, 4, 16, 'green_wool')
    tent(S, 4, 25, 'green_wool')
    S.vehicle('military_truck', 27, 1, 20, 'north')
    S.vehicle('military_jeep', 13, 1, 32, 'east')
    for x, z in ((12, 10), (22, 28), (14, 22)):
        S.mod('czech_hedgehog', x, 1, z, 'north')
    S.scatter(6, 8, 28, 32, 1, ['corpse_soldier', 'corpse_soldier', 'ammo_crate', 'jerry_can', 'traffic_cone'], 9)
    S.chest(30, 1, 13, 'west', 'deadmeridian:chests/boss_arena')
    for x, z, h in ((33, 31, 5), (1, 33, 4)):
        S.tree(x, z, h)
    S.weather(glass=0.5, crack=0.08, floor_moss=0.05, cobweb=0.0, vine=0.05, walls=('light_gray_concrete', 'gray_concrete'))
    outpost_extras(S)
    S.fill_air()
    S.grow(0.3)
    S.validate()
    return S, 1


def checkpoint(S, x, z):
    S.walls(x, z, x + 5, z + 4, 1, 3, 'white_concrete')
    S.fill(x, 4, z, x + 5, 4, z + 4, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for xx in range(x + 1, x + 5):
        S.set(xx, 2, z, 'glass_pane', north='false', south='false', east='true', west='true', waterlogged='false')
    S.door(x, 1, z + 2, 'west', open_=True, block='iron_door')
    S.mod('metal_table', x + 2, 1, z + 1)
    S.mod('office_chair', x + 2, 1, z + 2, 'north')
    S.mod('radio_station', x + 4, 1, z + 1, 'south')
    S.mod('filing_cabinet', x + 4, 1, z + 3, 'west')
    S.lamp(x + 3, 3, z + 2)


def tent(S, x, z, col, y=1, cots=True):
    for dz in range(6):
        for dx in range(5):
            h = 3 - abs(dx - 2)
            S.set(x + dx, y + h, z + dz, col)
            if dx != 2:
                S.set(x + dx, y + h + 1, z + dz, col)
            if dz in (0, 5) and dx != 2 and h > 1:
                for yy in range(y, y + h):
                    S.set(x + dx, yy, z + dz, col)
            if dx in (0, 4):
                for yy in range(y, y + h):
                    S.set(x + dx, yy, z + dz, col)
    if cots:
        S.cot('military_cot', x + 1, y, z + 1, 'south')
        S.cot('military_cot', x + 3, y, z + 1, 'south')
        S.mod('ammo_crate', x + 1, y, z + 4, 'east')


def hatchery():
    S = B(N, 16, N, seed=8404)
    clear_center(S, 1)
    R = S.R

    def ground(x, z):
        d = ring(x, z)
        n = noise2(x, z, 3, 44)
        if d < 13 + n * 3:
            return 'mud' if n > 0.6 else ('rooted_dirt' if n > 0.4 else ('podzol' if n > 0.25 else 'mycelium'))
        return 'coarse_dirt' if n > 0.6 else 'grass_block'
    S.ground(ground)
    for x in range(N):
        for z in range(N):
            if S.get(x, 0, z) in ('mud', 'mycelium') and R.random() < 0.1:
                S.set(x, 1, z, 'red_carpet' if R.random() < 0.5 else 'brown_carpet')
    for i in range(9):
        a = i * math.tau / 9 + R.random() * 0.3
        r = 8 + R.random() * 5
        sac(S, int(C + math.cos(a) * r), int(C + math.sin(a) * r), R.choice([1, 2, 2, 3]))
    bx, bz = 22, 21
    for x in range(bx, bx + 10):
        for z in range(bz, bz + 9):
            if x in (bx, bx + 9) or z in (bz, bz + 8):
                h = 5 if (x + z) % 5 else 2
                for y in range(1, h):
                    S.set(x, y, z, 'dark_oak_planks' if y < 4 else 'stripped_dark_oak_log', axis='y')
    S.carve(bx, 1, bz + 3, bx, 3, bz + 5)
    for x in range(bx + 2, bx + 8):
        S.set(x, 1, bz + 2, 'dark_oak_log', axis='x')
    sac(S, bx + 5, bz + 4, 2)
    for x, z in ((6, 6), (28, 7), (7, 27)):
        dead_tree(S, x, z, R)
    for _ in range(18):
        x, z = R.randint(4, 30), R.randint(4, 30)
        if S.get(x, 1, z) in (None, 'air') and ring(x, z) > 3:
            S.set(x, 1, z, R.choice(['brown_mushroom', 'red_mushroom']))
    S.scatter(4, 4, 30, 30, 1, ['corpse_bitten', 'corpse_torso', 'dead_cow_torn', 'dead_sheep_torn', 'corpse_skeleton'], 8)
    for x, z in ((14, 9), (24, 15), (10, 22), (19, 26)):
        S.blood(x, 1, z, 'blood_pool')
    S.chest(29, 1, 29, 'north', 'deadmeridian:chests/boss_arena')
    hatch_extras(S)
    S.fill_air()
    S.grow(0.15)
    S.validate()
    return S, 1


def sac(S, x, z, r):
    R = S.R
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            for dy in range(0, r + 2):
                d = math.sqrt(dx * dx + dz * dz + (dy - r * 0.6) ** 2)
                if d <= r + 0.3 and 0 < x + dx < N - 1 and 0 < z + dz < N - 1:
                    edge = d > r - 0.7
                    S.set(x + dx, 1 + dy, z + dz, ('red_mushroom_block' if R.random() < 0.7 else 'brown_mushroom_block') if edge else 'shroomlight',
                          **({'up': 'true', 'down': 'true', 'north': 'true', 'south': 'true', 'east': 'true', 'west': 'true'} if edge else {}))
    S.set(x, 1, z, 'mushroom_stem', up='true', down='true', north='true', south='true', east='true', west='true')


def dead_tree(S, x, z, R):
    h = R.randint(4, 6)
    for y in range(1, h + 1):
        S.set(x, y, z, 'dark_oak_log', axis='y')
    for dx, dz in ((1, 0), (-1, 0), (0, 1)):
        S.set(x + dx, h - 1, z + dz, 'dark_oak_log', axis='x' if dx else 'z')
        S.set(x + dx * 2, h - 1, z + dz * 2, 'dark_oak_fence', north='false', south='false', east='false', west='false', waterlogged='false')


def black_site():
    D = 11
    S = B(N, D + 9, N, seed=8505)
    clear_center(S, 1)
    S.fill(0, 0, 0, N - 1, D - 2, N - 1, 'stone')
    S.fill(0, D - 1, 0, N - 1, D - 1, N - 1, 'dirt')
    for x in range(N):
        for z in range(N):
            n = noise2(x, z, 4, 55)
            if 24 <= x <= 32 and 20 <= z <= 33:
                S.set(x, D, z, 'gray_concrete')
            elif n > 0.65:
                S.set(x, D, z, 'gravel')
            else:
                S.set(x, D, z, 'grass_block', snowy='false')
    chain_fence(S, 2, 2, N - 3, N - 3, gaps={(x, N - 3) for x in range(27, 30)}, y=D + 1, h=3)
    S.walls(25, 22, 31, 32, D + 1, D + 4, 'polished_andesite')
    S.fill(25, D + 5, 22, 31, D + 5, 32, 'polished_andesite')
    S.carve(26, D + 1, 23, 30, D + 4, 31)
    S.door(28, D + 1, 32, 'south', block='iron_door')
    S.mod('keycard_reader', 29, D + 2, 33, 'south')
    S.mod('biohazard_sign', 26, D + 3, 33, 'south')
    S.mod('security_camera', 30, D + 4, 33, 'south')
    S.lamp(29, D + 4, 25, flicker=True)
    S.mod('locker', 30, D + 1, 30, 'west')
    S.mod('locker', 30, D + 1, 29, 'west')
    for i in range(10):
        y, z = D - 1 - i, 31 - i
        for x in (27, 28):
            S.stairs(x, y, z, 'south', block='stone_brick_stairs')
            S.carve(x, y + 1, z, x, y + 4, z)
    S.carve(26, 1, 19, 28, 3, 21)
    S.fill(26, 0, 19, 28, 0, 21, 'polished_deepslate')
    S.lamp(27, 3, 20, flicker=True)
    x0, z0, x1, z1 = 10, 10, 24, 24
    S.fill(x0 - 1, 0, z0 - 1, x1 + 1, 0, z1 + 1, 'polished_deepslate')
    S.walls(x0 - 1, z0 - 1, x1 + 1, z1 + 1, 1, 6, 'deepslate_tiles')
    S.fill(x0 - 1, 7, z0 - 1, x1 + 1, 7, z1 + 1, 'polished_deepslate')
    S.carve(x0, 1, z0, x1, 6, z1)
    S.door(25, 1, 20, 'west', open_=True, block='iron_door')
    for x in range(x0 + 2, x1, 4):
        for z in range(z0 + 2, z1, 4):
            S.lamp(x, 6, z, flicker=S.R.random() < 0.6)
    S.walls(15, 10, 19, 14, 1, 4, 'iron_bars')
    S.fill(15, 5, 10, 19, 5, 14, 'polished_deepslate')
    S.carve(16, 1, 14, 18, 3, 14)
    S.mod('corpse_scientist', 17, 1, 11, 'south')
    S.blood(16, 1, 12, 'blood_pool')
    for z in range(z0 + 1, z1, 3):
        S.mod('specimen_tank_broken' if S.R.random() < 0.6 else 'specimen_tank', x0, 1, z, 'east')
    for z in (z0 + 1, z0 + 4, z1 - 4, z1 - 1):
        S.mod('server_rack', x1, 1, z, 'west')
    for x in range(x0 + 2, x1 - 2, 3):
        S.mod('lab_bench', x, 1, z1, 'north')
    S.mod('control_panel', x1 - 1, 1, z0 + 7, 'west')
    S.mod('office_chair', x1 - 2, 1, z0 + 7, 'east')
    S.scatter(x0 + 1, z0 + 5, x1 - 1, z1 - 1, 1, ['corpse_scientist', 'corpse_hazmat', 'corpse_guard', 'scattered_papers', 'body_bag'], 9)
    for x, z in ((13, 18), (21, 16), (19, 21)):
        S.blood(x, 1, z)
    S.chest(x0 + 1, 1, z1 - 1, 'east', 'deadmeridian:chests/boss_arena')
    S.mod('generator', 6, D + 1, 6, 'east')
    S.vehicle('suv_black', 8, D + 1, 26, 'north')
    black_extras(S, D)
    S.fill_air()
    S.grow(0.3)
    S.validate()
    return S, 1 - D


def pole(S, x, z, y0, h, a='red_concrete', b='white_concrete'):
    for y in range(y0, y0 + h):
        S.set(x, y, z, a if (y // 2) % 2 else b)


def gantry(S, x0, x1, z, y0, top):
    for x in (x0, x1):
        for y in range(y0, top + 1):
            S.set(x, y, z, 'stripped_spruce_log', axis='y')
        S.set(x, y0, z - 1, 'spruce_stairs', facing='south', half='bottom', shape='straight', waterlogged='false')
        S.set(x, y0, z + 1, 'spruce_stairs', facing='north', half='bottom', shape='straight', waterlogged='false')
    for x in range(x0, x1 + 1):
        S.set(x, top + 1, z, 'spruce_log', axis='x')


def burn_extras(S, G):
    R = S.R
    gantry(S, C - 7, C + 7, C + 3, 2, 8)
    for x in (C - 3, C + 2):
        for y in range(5, 9):
            S.set(x, y, C + 3, 'chain', axis='y', waterlogged='false')
    for x, z in ((C - 7, C - 5), (C + 6, C - 1), (C - 2, C - 7), (C + 1, C + 7)):
        for dy in range(R.randint(1, 2)):
            S.set(x, 2 + dy, z, 'gray_concrete_powder')
            S.set(x + 1, 2, z, 'gray_concrete_powder')
    for x, z in ((C - 6, C + 1), (C + 5, C + 4), (C, C - 6)):
        S.set(x, 2, z, 'bone_block', axis='x')
        S.set(x, 3, z, 'bone_block', axis='z')
    for x, z in ((C - 5, C - 3), (C + 4, C + 5), (C + 6, C - 4), (C - 3, C + 6)):
        S.set(x, 2, z, 'campfire', lit='true', signal_fire='true', facing='north', waterlogged='false')
        S.set(x, 1, z, 'hay_block', axis='y')
    tx, tz = 24, 4
    tent(S, tx, tz, 'white_wool', y=G + 1, cots=False)
    S.mod('stretcher', tx + 1, G + 1, tz + 2, 'south')
    S.mod('iv_stand', tx + 2, G + 1, tz + 2, 'south')
    S.mod('corpse_hazmat', tx + 4, G + 1, tz + 3, 'west')
    S.mod('chemical_flasks', tx + 4, G + 1, tz + 1, 'west')
    S.mod('searchlight', 5, G + 8, 23, 'east', lit='true')
    S.mod('street_lamp', C - 3, G + 1, N - 2, 'north')
    S.mod('street_lamp', C + 3, G + 1, N - 2, 'north')
    for x, z in ((25, 27), (26, 28), (24, 29), (27, 30)):
        S.mod('body_bag', x, G + 1, z, 'east')
    S.scatter(4, 25, 30, 32, G + 1, ['shell_casings', 'debris', 'wooden_barricade', 'traffic_cone', 'jerry_can'], 7)
    S.mod('spiked_barrel', C - 2, G + 1, N - 4, 'north')
    S.mod('spiked_barrel', C + 2, G + 1, N - 4, 'north')


def fair_extras(S):
    R = S.R
    gx = C
    for x in (gx - 3, gx + 3):
        pole(S, x, N - 1, 1, 7)
    for x in range(gx - 3, gx + 4):
        S.set(x, 8, N - 1, 'yellow_concrete' if x % 2 else 'red_concrete')
        S.set(x, 9, N - 1, 'red_concrete' if x % 2 else 'yellow_concrete')
    for x in (gx - 2, gx, gx + 2):
        S.set(x, 10, N - 1, 'lantern', hanging='false', waterlogged='false')
    for a in range(6):
        ang = a * math.tau / 6
        px, pz = int(round(C + math.cos(ang) * 3)), int(round(8 + math.sin(ang) * 3))
        S.set(px, 3, pz, ['white_wool', 'brown_wool', 'black_wool'][a % 3])
    bx0, bz0 = 9, 20
    S.fill(bx0, 0, bz0, bx0 + 7, 0, bz0 + 6, 'polished_andesite')
    for x in range(bx0, bx0 + 8):
        for z in range(bz0, bz0 + 7):
            if x in (bx0, bx0 + 7) or z in (bz0, bz0 + 6):
                S.set(x, 1, z, 'stripped_oak_log' if (x + z) % 3 == 0 else 'oak_slab', **({'axis': 'y'} if (x + z) % 3 == 0 else {'type': 'bottom', 'waterlogged': 'false'}))
    for x, z, col in ((bx0 + 2, bz0 + 2, 'red_concrete'), (bx0 + 5, bz0 + 4, 'blue_concrete'), (bx0 + 3, bz0 + 4, 'lime_concrete')):
        S.set(x, 1, z, col)
        S.set(x, 2, z, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
        for y in range(3, 6):
            S.set(x, y, z, 'chain', axis='y', waterlogged='false')
    S.fill(bx0, 6, bz0, bx0 + 7, 6, bz0 + 6, 'black_concrete')
    for x in range(bx0 + 1, bx0 + 7):
        for z in range(bz0 + 1, bz0 + 6):
            S.set(x, 6, z, 'iron_bars' if (x + z) % 2 else 'black_concrete')
    for x, z in ((bx0, bz0), (bx0 + 7, bz0), (bx0, bz0 + 6), (bx0 + 7, bz0 + 6)):
        for y in range(1, 6):
            S.set(x, y, z, 'stripped_oak_log', axis='y')
    cart_x, cart_z = 24, 12
    S.set(cart_x, 1, cart_z, 'white_concrete')
    S.set(cart_x, 2, cart_z, 'glass')
    S.set(cart_x, 3, cart_z, 'red_wool')
    S.set(cart_x + 1, 1, cart_z, 'white_concrete')
    S.set(cart_x + 1, 2, cart_z, 'glass')
    S.set(cart_x + 1, 3, cart_z, 'red_wool')
    for x, z, f in ((12, 13, 'south'), (22, 17, 'west'), (20, 4, 'south')):
        S.mod('wooden_bench', x, 1, z, f)
    S.mod('vending_machine', 31, 1, 16, 'west')
    S.mod('street_lamp', 8, 1, 30, 'east')
    S.mod('street_lamp', 26, 1, 4, 'west')
    S.scatter(5, 5, 30, 30, 1, ['dead_leaves', 'dead_leaves', 'debris', 'broken_glass', 'scattered_papers'], 12)


def outpost_extras(S):
    R = S.R
    for x in range(1, N - 1):
        if C - 3 <= x <= C + 3:
            continue
        for z in (5, 6, 7):
            if S.get(x, 13, z) not in ('smooth_stone',):
                S.set(x, 12, z, 'polished_andesite')
        if S.get(x, 13, 7) in (None, 'air'):
            S.set(x, 13, 7, 'iron_bars')
    for x in (1, N - 2, 10, 24):
        for y in range(1, 12):
            for z in (5, 6, 7):
                S.set(x, y, z, 'gray_concrete')
    for x in (3, 31):
        S.mod('hmg_turret', x, 14, 6, 'south')
        S.mod('searchlight', x + (1 if x == 3 else -1), 14, 5, 'south', lit='true')
        S.mod('shell_casings', x - 1 if x == 3 else x + 1, 14, 7, 'south')
    for x in range(C - 2, C + 3):
        S.set(x, 1, 2, 'yellow_concrete' if x % 2 else 'black_concrete')
    for x, z in ((21, 6), (22, 7), (23, 6), (25, 7), (26, 6), (27, 7)):
        S.mod('debris', x, 1, z, 'north')
    for x, z in ((22, 8), (26, 8)):
        S.mod('wooden_barricade', x, 1, z, 'north')
    S.mod('spiked_barrel', 24, 1, 8, 'north')
    for i, z in enumerate(range(17, 30, 2)):
        S.mod('body_bag', 14, 1, z, 'east')
        if i % 2:
            S.mod('body_bag', 17, 1, z, 'east')
    S.mod('stretcher', 20, 1, 24, 'north')
    S.mod('iv_stand', 21, 1, 24, 'north')
    for x, z in ((8, 7), (C, 8), (28, 7)):
        S.mod('street_lamp', x, 1, z, 'south')
    for y in range(1, 4):
        S.set(23, y, 30, 'iron_bars')
        S.set(25, y, 30, 'iron_bars')
    S.fill(23, 4, 30, 25, 4, 30, 'iron_trapdoor', facing='north', half='top', open='false', powered='false', waterlogged='false')
    S.set(24, 1, 30, 'water_cauldron', level='3')
    S.mod('biohazard_sign', 32, 2, 12, 'east')
    S.scatter(6, 8, 30, 32, 1, ['shell_casings', 'scattered_papers', 'debris'], 10)


def hatch_extras(S):
    R = S.R
    for i in range(14):
        a = R.random() * math.tau
        r = 4 + R.random() * 11
        x, z = int(C + math.cos(a) * r), int(C + math.sin(a) * r)
        if 1 < x < N - 2 and 1 < z < N - 2 and S.get(x, 1, z) in (None, 'air', 'red_carpet', 'brown_carpet'):
            S.set(x, 1, z, 'red_mushroom_block', up='true', down='true', north='true', south='true', east='true', west='true')
            if R.random() < 0.5 and S.get(x + 1, 1, z) in (None, 'air', 'red_carpet', 'brown_carpet'):
                S.set(x + 1, 1, z, 'shroomlight')
    for a in range(48):
        ang = a * math.tau / 48
        for r in (4, 5):
            x, z = int(round(C + math.cos(ang) * r)), int(round(C + math.sin(ang) * r))
            S.set(x, 0, z, 'mud' if (a + r) % 3 else 'rooted_dirt')
            if r == 5 and a % 3 == 0:
                S.set(x, 1, z, 'bone_block', axis='y')
    for k in range(6):
        ang = k * math.tau / 6 + 0.3
        for t in range(6, 15):
            x, z = int(round(C + math.cos(ang) * t + math.sin(t * 0.7) * 0.8)), int(round(C + math.sin(ang) * t))
            if 0 <= x < N and 0 <= z < N and S.get(x, 1, z) in (None, 'air'):
                S.set(x, 1, z, 'red_carpet')
    bx, bz = 22, 21
    for x in range(bx, bx + 4):
        S.set(x, 5, bz, 'dark_oak_slab', type='bottom', waterlogged='false')
        S.set(x, 5, bz + 8, 'dark_oak_slab', type='bottom', waterlogged='false')
    for z in range(bz + 1, bz + 4):
        S.set(bx + 9, 4, z, 'dark_oak_stairs', facing='west', half='bottom', shape='straight', waterlogged='false')
    for x, z in ((bx + 2, bz + 6), (bx + 7, bz + 2), (bx + 3, bz + 1)):
        S.set(x, 1, z, 'hay_block', axis='y')
    S.mod('banner_quarantine', bx - 1, 1, bz + 2, 'west')
    S.vehicle('offroad_flipped', 8, 1, 4, 'east')
    for x in range(1, N - 1):
        for z in (1, N - 2):
            if (x * 7 + z) % 5 > 1:
                S.set(x, 1, z, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
    S.scatter(3, 3, 31, 31, 1, ['dead_leaves', 'dead_leaves', 'dead_chicken_torn', 'dead_pig_torn'], 10)
    for x, z in ((6, 6), (28, 7), (7, 27)):
        if S.get(x, 0, z - 1) in ('coarse_dirt', 'podzol'):
            S.set(x, 1, z - 1, 'dead_bush')


def black_extras(S, D):
    R = S.R
    for x, z in ((10, 10), (24, 10), (10, 24), (24, 24), (10, 17), (24, 17)):
        for y in range(1, 7):
            S.set(x, y, z, 'polished_deepslate')
    for a in range(36):
        ang = a * math.tau / 36
        x, z = int(round(C + math.cos(ang) * 3.5)), int(round(C + math.sin(ang) * 3.5))
        S.set(x, 0, z, 'yellow_concrete' if a % 2 else 'black_concrete')
    for x in range(11, 24):
        S.set(x, 6, 12, 'waxed_oxidized_copper_grate')
        S.set(x, 6, 22, 'waxed_oxidized_copper_grate')
    S.fill(15, 2, 14, 19, 3, 14, 'glass_pane', north='false', south='false', east='true', west='true', waterlogged='false')
    S.carve(16, 1, 14, 18, 3, 14)
    S.set(16, 1, 14, 'air')
    S.mod('blood_writing_do_not_open', 13, 2, 10, 'south')
    S.mod('broken_glass', 17, 1, 15, 'north')
    S.mod('broken_glass', 16, 1, 16, 'north')
    S.mod('shell_casings', 20, 1, 19, 'north')
    S.mod('shell_casings', 14, 1, 20, 'north')
    S.mod('corpse_guard', 21, 1, 19, 'west')
    S.mod('satellite_dish', 6, D + 1, 28, 'north')
    for y in range(D + 1, D + 9):
        S.set(30, y, 6, 'iron_bars')
    S.set(30, D + 9, 6, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    S.mod('searchlight', 28, D + 6, 27, 'south', lit='true')
    for x in (20, 21, 22):
        S.mod('concrete_barrier', x, D + 1, 30, 'east')
    for x, z in ((12, 12), (12, 13), (13, 12)):
        S.set(x, D + 1, z, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
    S.vehicle('military_jeep', 18, D + 1, 22, 'west')
    S.scatter(4, 4, 23, 30, D + 1, ['shell_casings', 'traffic_cone', 'jerry_can', 'debris'], 6)


BUILDS = {'burn_pit': burn_pit, 'fairground': fairground, 'quarantine_outpost': outpost, 'hatchery': hatchery, 'black_site': black_site}

if __name__ == '__main__':
    names = sys.argv[1:] or list(BUILDS)
    for name in names:
        S, offset = BUILDS[name]()
        print(name, write_single(name, struct=S))
        worldgen(name, 1, 40, 2, adaptation='none' if name == 'black_site' else 'beard_thin')
        p = os.path.join(DATA, "worldgen/structure", name + ".json")
        s = json.load(open(p))
        s['floor_offset'] = offset
        json.dump(s, open(p, 'w'), indent=2)
        S.preview(name, cut=(8,) if name == 'black_site' else None)
    loot('boss_arena')
