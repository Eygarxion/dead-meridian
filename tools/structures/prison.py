import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from lib import Struct

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SX, SY, SZ = 60, 17, 50
S = Struct(SX, SY, SZ, seed=31)
R = random.Random(31)
LOOT = 'deadmeridian:chests/prison'
ARMORY = 'deadmeridian:chests/prison_armory'
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
STEP = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}

ADMIN = (4, 22, 5, 16)
MESS = (37, 55, 5, 16)
CELLS = (6, 53, 24, 45)
ATRIUM = (32, 37)
CELL_WALLS = list(range(7, 53, 5))
ENTRY_CELL = 28
KEEP = set()


def stairs(facing, half='bottom'):
    return dict(facing=facing, half=half, shape='straight', waterlogged='false')


def chest(x, y, z, facing, loot=LOOT):
    S.set(x, y, z, 'chest', facing=facing, type='single', waterlogged='false')
    S.nbt[(x, y, z)] = {'id': 'minecraft:chest', 'LootTable': loot}


def mod(name, x, y, z, facing='north', **props):
    S.set(x, y, z, 'deadmeridian:' + name, facing=facing, **props)


def door(x, z, facing, open_=True, y=1):
    S.set(x, y, z, 'iron_door', facing=facing, half='lower', hinge='left', open='true' if open_ else 'false', powered='false')
    S.set(x, y + 1, z, 'iron_door', facing=facing, half='upper', hinge='left', open='true' if open_ else 'false', powered='false')
    KEEP.update({(x, y, z), (x, y + 1, z)})


def lamp(x, y, z, flicker=None):
    flick = R.random() < 0.55 if flicker is None else flicker
    if flick:
        mod('flickering_lamp', x, y, z, R.choice(['north', 'east']), lit='true')
    else:
        mod('ceiling_lamp', x, y, z, R.choice(['north', 'east']))


def ground():
    for x in range(SX):
        for z in range(SZ):
            inside = 3 <= x <= 56 and 3 <= z <= 46
            n = noise2(x, z, 4, 3)
            if inside:
                block = 'gray_concrete' if n > 0.35 else 'gravel'
                if noise2(x, z, 6, 4) > 0.7:
                    block = 'coarse_dirt'
            else:
                block = 'grass_block' if n > 0.4 else ('coarse_dirt' if n > 0.25 else 'gravel')
            S.set(x, 0, z, block, **({'snowy': 'false'} if block == 'grass_block' else {}))
    for x in range(26, 34):
        for z in range(0, 24):
            S.set(x, 0, z, 'black_concrete' if (x in (26, 33) or noise2(x, z, 3, 5) > 0.75) else 'gray_concrete')
    for z in range(3, 23, 3):
        S.set(29, 0, z, 'yellow_concrete')
        S.set(30, 0, z, 'yellow_concrete')


def perimeter():
    for x in range(2, 58):
        for z in (2, 47):
            wall_column(x, z)
    for z in range(2, 48):
        for x in (2, 57):
            wall_column(x, z)
    for x in range(27, 33):
        for y in range(1, 7):
            S.set(x, y, 2, 'air')
    for x in range(27, 33):
        for y in range(1, 5):
            if x < 30 and not (x == 29 and y > 2):
                S.set(x, y, 2, 'iron_bars')
    S.set(27, 5, 2, 'gray_concrete')
    S.set(32, 5, 2, 'gray_concrete')
    for x in range(26, 34):
        S.set(x, 6, 2, 'gray_concrete' if x in (26, 33) else 'smooth_stone_slab', type='bottom') if x not in (26, 33) else S.set(x, 6, 2, 'gray_concrete')
    for y in range(1, 7):
        for z in range(19, 24):
            S.set(57, y, z, 'air')
    for y in range(5, 7):
        for z in (18, 24):
            S.set(57, y, z, 'air')


def wall_column(x, z):
    for y in range(1, 6):
        S.set(x, y, z, 'light_gray_concrete' if y > 1 else 'gray_concrete')
    S.set(x, 6, z, 'gray_concrete')
    if R.random() < 0.85:
        mod('barbed_wire', x, 7, z, 'north' if z in (2, 47) else 'east')


def tower(x0, z0, collapsed=False):
    top = 12
    for dx in range(5):
        for dz in range(5):
            x, z = x0 + dx, z0 + dz
            edge = dx in (0, 4) or dz in (0, 4)
            corner = dx in (0, 4) and dz in (0, 4)
            for y in range(1, top + 2):
                if collapsed and y > 6 + (dx + dz) % 3:
                    continue
                if y <= 7:
                    S.set(x, y, z, 'stone_bricks' if corner or y == 7 else ('light_gray_concrete' if edge else 'air'))
                elif y == 8:
                    S.set(x, y, z, 'stone_brick_slab', type='top', waterlogged='false') if not edge else S.set(x, y, z, 'stone_bricks')
                elif y <= 11:
                    if corner:
                        S.set(x, y, z, 'stone_bricks')
                    elif edge:
                        S.set(x, y, z, 'glass_pane' if y in (10, 11) else 'light_gray_concrete')
                    else:
                        S.set(x, y, z, 'air')
                elif y == top:
                    S.set(x, y, z, 'dark_oak_planks')
                else:
                    S.set(x, y, z, 'dark_oak_slab', type='bottom', waterlogged='false') if edge else None
    if collapsed:
        for _ in range(26):
            x = x0 + R.randint(-3, 6)
            z = z0 + R.randint(-3, 6)
            if 3 <= x <= 56 and 3 <= z <= 46 and S.get(x, 1, z) in (None, 'air'):
                S.set(x, 1, z, R.choice(['cobblestone', 'stone_bricks', 'cracked_stone_bricks', 'gravel', 'stone_brick_slab']), **({'type': 'bottom', 'waterlogged': 'false'} if R.random() < 0.3 else {}))
        return
    for y in range(1, 8):
        S.set(x0 + 2, y, z0 + 2, 'ladder', facing='south', waterlogged='false')
        S.set(x0 + 2, y, z0 + 1, 'stone_bricks')
    S.set(x0 + 2, 8, z0 + 2, 'air')
    mod('searchlight', x0 + 1, 9, z0 + 3, 'south')
    mod('searchlight', x0 + 3, 9, z0 + 1, 'east')
    mod('corpse_guard', x0 + 3, 9, z0 + 3, 'west')
    chest(x0 + 1, 9, z0 + 1, 'south', ARMORY)


def box(x0, x1, z0, z1, floors=1, height=5, wall='light_gray_concrete', floor=('white_concrete', 'light_gray_concrete')):
    for k in range(floors + 1):
        y0 = k * height
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                if k < floors:
                    S.set(x, y0, z, wall if edge and y0 > 0 else floor[(x + z) % 2])
                    for y in range(1, height):
                        S.set(x, y0 + y, z, (wall if y > 1 else 'gray_concrete') if edge else 'air')
                else:
                    S.set(x, y0, z, 'gray_concrete')
                    S.set(x, y0 + 1, z, 'smooth_stone_slab', type='bottom', waterlogged='false') if edge else None


def window_row(x0, x1, z, ys, step=3, pane='glass_pane'):
    for x in range(x0 + 2, x1 - 1, step):
        for y in ys:
            S.set(x, y, z, pane)


def window_col(z0, z1, x, ys, step=3, pane='glass_pane'):
    for z in range(z0 + 2, z1 - 1, step):
        for y in ys:
            S.set(x, y, z, pane)


def admin():
    x0, x1, z0, z1 = ADMIN
    box(x0, x1, z0, z1)
    window_row(x0, x1, z0, (2, 3))
    window_col(z0, z1, x0, (2, 3))
    for z in range(z0 + 1, z1):
        S.set(13, 1, z, 'light_gray_concrete')
        for y in range(2, 5):
            S.set(13, y, z, 'light_gray_concrete')
    for x in range(x0 + 1, x1):
        for y in range(1, 5):
            S.set(x, y, 11, 'light_gray_concrete')
    for z in range(z0 + 1, 11):
        S.set(9, 1, z, 'smooth_quartz')
        S.set(9, 2, z, 'glass_pane')
        S.set(9, 3, z, 'glass_pane')
        S.set(8, 1, z, 'polished_andesite_stairs', **stairs('west')) if z % 2 == 0 else None
        S.set(10, 1, z, 'polished_andesite_stairs', **stairs('east')) if z % 2 == 0 else None
    for y in (1, 2):
        S.set(13, y, z0, 'air')
        S.set(13, y, 8, 'air')
        S.set(18, y, 11, 'air')
        S.set(7, y, 11, 'air')
        S.set(13, y, z1, 'air')
    door(13, z0, 'north')
    door(7, 11, 'south', open_=False)
    door(13, z1, 'south')
    for x in (15, 19):
        S.set(x, 1, 7, 'spruce_planks')
        S.set(x + 1, 1, 7, 'spruce_planks')
        mod('computer_monitor', x, 2, 7, 'south', lit='false')
        S.set(x, 1, 8, 'spruce_stairs', **stairs('north'))
    for z in (6, 7, 8, 9):
        S.set(21, 1, z, 'smooth_stone')
        S.set(21, 2, z, 'iron_trapdoor', facing='west', half='bottom', open='true', powered='false', waterlogged='false')
    mod('security_camera', 21, 4, 10, 'west')
    mod('corpse_guard', 17, 1, 9, 'west')
    mod('blood_pool', 16, 1, 10)
    chest(14, 1, 6, 'south')
    for z in range(12, 16):
        chest(5, 1, z, 'east', ARMORY) if z in (12, 14) else S.set(5, 1, z, 'barrel', facing='up', open='false')
        S.set(5, 2, z, 'iron_bars')
    for x in (8, 10):
        S.set(x, 1, 15, 'barrel', facing='north', open='false')
    mod('wooden_barricade', 6, 2, 12, 'east')
    for x in range(15, 22):
        S.set(x, 1, 15, 'spruce_planks')
        mod('broken_lcd_tv', x, 2, 15, 'north') if x % 2 else mod('computer_monitor', x, 2, 15, 'north', lit='false')
        S.set(x, 3, 15, 'black_concrete') if x in (16, 20) else None
    mod('security_camera', 14, 4, 12, 'east')
    mod('scattered_papers', 16, 1, 13)
    mod('scattered_papers', 6, 1, 8)
    mod('corpse_sitting', 6, 1, 6, 'south')
    mod('blood_splatter', 6, 2, z0 + 1, 'south')
    for x, z in ((8, 8), (17, 8), (7, 13), (17, 13)):
        lamp(x, 4, z)


def mess():
    x0, x1, z0, z1 = MESS
    box(x0, x1, z0, z1)
    window_row(x0, x1, z0, (2, 3))
    window_row(x0, x1, z1, (2, 3))
    window_col(z0, z1, x1, (2, 3))
    for z in range(z0 + 1, z1):
        for y in range(1, 5):
            S.set(49, y, z, 'light_gray_concrete')
    for y in (1, 2):
        S.set(49, y, 13, 'air')
        S.set(42, y, z1, 'air')
        S.set(x0, y, 10, 'air')
    door(42, z1, 'south')
    door(x0, 10, 'west')
    for row in (7, 10, 13):
        for x in range(39, 47):
            if x in (39, 46):
                continue
            S.set(x, 1, row, 'smooth_stone_slab', type='top', waterlogged='false')
            S.set(x, 1, row - 1, 'polished_andesite_slab', type='bottom', waterlogged='false') if R.random() < 0.8 else None
            S.set(x, 1, row + 1, 'polished_andesite_slab', type='bottom', waterlogged='false') if R.random() < 0.8 else None
            if R.random() < 0.3:
                mod('scattered_papers', x, 2, row)
    for z in range(z0 + 1, z1):
        S.set(48, 1, z, 'smooth_stone')
        if z % 3 == 0:
            S.set(48, 2, z, 'cauldron')
    S.set(47, 1, 15, 'smoker', facing='west', lit='false')
    S.set(47, 1, 14, 'smoker', facing='west', lit='false')
    chest(47, 1, 6, 'west')
    mod('corpse_inmate', 44, 1, 15, 'north')
    mod('corpse_patient', 41, 1, 12, 'east')
    mod('blood_pool', 42, 1, 9)
    for x in (51, 53):
        mod('stretcher', x, 1, 7, 'north', part='head')
        mod('stretcher', x, 1, 8, 'north', part='foot')
    mod('iv_stand', 52, 1, 9, 'north')
    mod('iv_stand', 54, 1, 6, 'north')
    chest(54, 1, 14, 'west')
    S.set(51, 1, 15, 'white_concrete')
    S.set(52, 1, 15, 'white_concrete')
    S.set(51, 2, 15, 'brewing_stand', has_bottle_0='false', has_bottle_1='false', has_bottle_2='false')
    mod('blood_writing_infected', 50, 2, 11, 'east')
    for x, z in ((41, 8), (45, 12), (52, 11)):
        lamp(x, 4, z)


def cell_block():
    x0, x1, z0, z1 = CELLS
    box(x0, x1, z0, z1, floors=2)
    a0, a1 = ATRIUM
    for x in range(x0 + 1, x1):
        for z in range(a0 + 2, a1 - 1):
            S.set(x, 5, z, 'air')
        for z in (a0 + 1, a1 - 1):
            S.set(x, 6, z, 'iron_bars')
    for x in range(x0 + 1, x1):
        for z in range(a0, a1 + 1):
            S.set(x, 0, z, 'polished_andesite' if (x + z) % 4 else 'andesite')
    for k in range(2):
        y0 = k * 5
        for wx in CELL_WALLS:
            for z in list(range(z0 + 1, a0)) + list(range(a1 + 1, z1)):
                for y in range(1, 5):
                    S.set(wx, y0 + y, z, 'light_gray_concrete')
        for x in range(x0 + 1, x1):
            for z in (a0 - 1, a1 + 1):
                for y in range(1, 5):
                    S.set(x, y0 + y, z, 'iron_bars' if y < 4 else 'gray_concrete')
                if x in CELL_WALLS:
                    for y in range(1, 5):
                        S.set(x, y0 + y, z, 'gray_concrete')
        for cx in CELL_WALLS[:-1]:
            c = cx + 1
            if k == 0 and c == ENTRY_CELL:
                continue
            for z, row in ((a0 - 1, 'A'), (a1 + 1, 'B')):
                if R.random() < 0.8:
                    S.set(c + 1, y0 + 1, z, 'air')
                    S.set(c + 1, y0 + 2, z, 'air')
                    if R.random() < 0.4:
                        S.set(c + 1, y0 + 1, z, 'iron_door', facing='north' if row == 'A' else 'south', half='lower', hinge='left', open='true', powered='false')
                        S.set(c + 1, y0 + 2, z, 'iron_door', facing='north' if row == 'A' else 'south', half='upper', hinge='left', open='true', powered='false')
                cell(c, y0, row)
        for x in range(x0 + 2, x1 - 1, 5):
            S.set(x, y0 + 3, z0, 'iron_bars')
            S.set(x, y0 + 3, z1, 'iron_bars')
    c = ENTRY_CELL
    for x in range(c, c + 4):
        for z in range(z0 + 1, a0):
            S.set(x, 0, z, 'polished_andesite')
            for y in range(1, 5):
                S.set(x, y, z, 'air')
        for y in range(1, 5):
            S.set(x, y, a0 - 1, 'air' if y < 4 else 'gray_concrete')
    for x in (c + 1, c + 2):
        for y in (1, 2, 3):
            S.set(x, y, z0, 'air')
            KEEP.add((x, y, z0))
    door(c + 1, z0, 'north')
    door(c + 2, z0, 'north')
    S.set(c + 2, 1, z0, 'iron_door', facing='north', half='lower', hinge='right', open='true', powered='false')
    S.set(c + 2, 2, z0, 'iron_door', facing='north', half='upper', hinge='right', open='true', powered='false')
    mod('blood_writing_do_not_open', c + 1, 3, z0 - 1, 'north')
    mod('security_camera', c, 4, z0 + 1, 'south')
    mod('wooden_barricade', c + 3, 2, z0 + 2, 'south')
    for x0s, d in ((x0 + 2, 'east'), (x1 - 6, 'west')):
        for i in range(5):
            x = x0s + i if d == 'east' else x0s + 4 - i
            for z in (a0 + 2, a0 + 3):
                S.set(x, 1 + i, z, 'stone_brick_stairs', **stairs(d))
                KEEP.update({(x, 1 + i + dy, z) for dy in range(3)})
        bridge = x0s + 5 if d == 'east' else x0s - 1
        for z in range(a0 + 2, a1 - 1):
            S.set(bridge, 5, z, 'polished_andesite')
            S.set(bridge + (1 if d == 'east' else -1), 5, z, 'polished_andesite')
    for z in range(a0 + 2, a1 - 1):
        S.set(29, 5, z, 'polished_andesite')
        S.set(30, 5, z, 'polished_andesite')
    for x in range(x0 + 2, x1 - 1):
        if x % 4 == 0:
            S.set(x, 10, 34, 'glass')
            S.set(x, 10, 35, 'glass')
    for x, z, y in ((12, 34, 9), (22, 35, 9), (37, 34, 9), (47, 35, 9), (17, 34, 4), (42, 35, 4)):
        lamp(x, y, z)
    for x, z, f in ((x0 + 1, 33, 'east'), (x1 - 1, 36, 'west')):
        mod('security_camera', x, 4, z, f)
        mod('security_camera', x, 9, z, f)
    mod('corpse_guard', 33, 1, 35, 'east')
    mod('blood_pool', 34, 1, 34)
    mod('corpse_inmate', 21, 1, 33, 'south')
    mod('corpse_bitten', 44, 6, 32, 'west')
    mod('blood_pool', 15, 6, 37)
    mod('scattered_papers', 25, 1, 36)
    mod('scattered_papers', 39, 6, 33)


def cell(c, y0, row):
    a0, a1 = ATRIUM
    if row == 'A':
        back, front, inward, toward_back = CELLS[2] + 1, a0 - 2, 'south', 'north'
    else:
        back, front, inward, toward_back = CELLS[3] - 1, a1 + 2, 'north', 'south'
    step = 1 if row == 'A' else -1
    if R.random() < 0.85:
        mod('bunk_bed', c, y0 + 1, back, toward_back, part='head')
        mod('bunk_bed', c, y0 + 1, back + step, toward_back, part='foot')
    mod('steel_toilet', c + 3, y0 + 1, back, inward)
    roll = R.random()
    if roll < 0.18:
        mod('corpse_inmate', c + 2, y0 + 1, back + step * 2, toward_back)
        mod('blood_pool', c + 2, y0 + 1, back + step * 3) if R.random() < 0.6 else None
    elif roll < 0.25:
        mod('corpse_skeleton', c + 2, y0 + 1, back + step, inward)
    if R.random() < 0.45:
        mod('tally_marks', c + 3, y0 + 2 + R.randint(0, 1), back + step * 2, 'west')
    if R.random() < 0.3:
        mod('scattered_papers', c + 1, y0 + 1, front - step)
    if R.random() < 0.15:
        chest(c + 1, y0 + 1, back, inward)
    if R.random() < 0.2:
        mod('blood_splatter', c, y0 + 2, back + step * 3, 'east')


def yard():
    for x in range(44, 47):
        S.set(x, 1, 21, 'polished_andesite_stairs', **stairs('north')) if x != 45 else None
    for z in (19, 20):
        S.set(8, 1, z, 'polished_andesite_slab', type='bottom', waterlogged='false')
        S.set(10, 1, z, 'polished_andesite_slab', type='bottom', waterlogged='false')
    for y in range(1, 6):
        S.set(5, y, 20, 'iron_bars' if y < 4 else 'light_gray_concrete')
    S.set(6, 4, 20, 'white_concrete')
    S.set(6, 5, 20, 'white_concrete')
    S.set(7, 4, 20, 'iron_trapdoor', facing='east', half='top', open='false', powered='false', waterlogged='false')
    for x in (16, 17, 18):
        S.set(x, 1, 20, 'smooth_stone_slab', type='bottom', waterlogged='false')
    S.set(16, 2, 20, 'iron_bars')
    S.set(18, 2, 20, 'iron_bars')
    S.set(17, 3, 20, 'chain', axis='x', waterlogged='false')
    bus()
    for z in range(18, 25):
        mod('sandbag', 55, 1, z, 'east') if z in (18, 24) else None
    mod('spiked_barrel', 55, 1, 20, 'west')
    mod('spiked_barrel', 55, 1, 22, 'west')
    mod('barbed_wire', 54, 1, 21, 'east')
    for _ in range(18):
        x, z = 51 + R.randint(0, 7), 18 + R.randint(0, 7)
        if 0 <= x < SX and S.get(x, 1, z) in (None, 'air'):
            S.set(x, 1, z, R.choice(['cobblestone', 'light_gray_concrete', 'gravel', 'andesite']))
    mod('corpse_rubble', 53, 1, 21, 'east')


def bus():
    x0, z0 = 36, 18
    body, stripe = 'white_concrete', 'blue_terracotta'
    for x in range(x0, x0 + 12):
        for z in range(z0, z0 + 4):
            edge_x = x in (x0, x0 + 11)
            edge_z = z in (z0, z0 + 3)
            S.set(x, 1, z, 'black_concrete' if (x in (x0 + 2, x0 + 9) and edge_z) else body)
            for y in (2, 3):
                if edge_z or edge_x:
                    S.set(x, y, z, stripe if y == 2 else ('iron_bars' if not edge_x and x % 2 else body))
                else:
                    S.set(x, y, z, 'air')
            S.set(x, 4, z, body if (x + z) % 5 else 'black_concrete')
    S.set(x0, 3, z0 + 1, 'black_stained_glass')
    S.set(x0, 3, z0 + 2, 'black_stained_glass')
    for z in (z0 + 1, z0 + 2):
        S.set(x0 + 6, 2, z0, 'air')
    for x in range(x0 + 1, x0 + 11, 2):
        S.set(x, 2, z0 + 1, 'polished_andesite_stairs', **stairs('west'))
    mod('corpse_inmate', x0 + 4, 2, z0 + 2, 'east')
    for x, z in ((x0 + 3, z0 + 3), (x0 + 8, z0), (x0 + 10, z0 + 2)):
        S.set(x, 4, z, 'coal_block')


def gate_area():
    for x, z, name, f in ((24, 0, 'concrete_barrier', 'north'), (25, 1, 'traffic_cone', 'north'), (34, 0, 'concrete_barrier', 'north'),
                          (35, 1, 'traffic_cone', 'north'), (28, 1, 'sandbag', 'north'), (31, 0, 'sandbag', 'north'), (33, 1, 'spiked_barrel', 'north')):
        mod(name, x, 1, z, f)
    mod('blood_writing_stay_away', 19, 3, 1, 'north')
    mod('blood_splatter', 37, 2, 1, 'north')
    mod('barbed_wire', 30, 1, 1, 'north')
    mod('corpse_guard', 31, 1, 6, 'north')
    mod('blood_pool', 30, 1, 5)


def weather():
    roof_ys = {5, 10}
    holes = [(30, 38, 33, 38, 10), (9, 13, 6, 9, 5), (50, 54, 7, 10, 5), (40, 44, 26, 30, 10)]
    for hx0, hx1, hz0, hz1, hy in holes:
        for x in range(hx0, hx1 + 1):
            for z in range(hz0, hz1 + 1):
                if (x in (hx0, hx1) and z in (hz0, hz1)) and R.random() < 0.6:
                    continue
                S.set(x, hy, z, 'air')
                S.set(x, hy + 1, z, 'air') if S.get(x, hy + 1, z) == 'smooth_stone_slab' else None
                floor_y = hy - 5
                for y in range(floor_y + 1, hy):
                    if S.get(x, y, z) in ('air', None):
                        if y == floor_y + 1 and R.random() < 0.55:
                            S.set(x, y, z, R.choice(['gravel', 'cobblestone', 'andesite', 'moss_block', 'light_gray_concrete']))
                        break
    for (x, y, z), (name, props) in list(S.blocks.items()):
        if (x, y, z) in KEEP:
            continue
        r = R.random()
        if name in ('glass_pane', 'glass') and r < 0.5:
            S.set(x, y, z, 'air')
        elif name == 'light_gray_concrete' and r < 0.07:
            S.set(x, y, z, R.choice(['light_gray_concrete_powder', 'andesite', 'tuff', 'mossy_cobblestone']))
        elif name == 'stone_bricks' and r < 0.35:
            S.set(x, y, z, 'mossy_stone_bricks' if r < 0.18 else 'cracked_stone_bricks')
        elif name in ('white_concrete', 'light_gray_concrete', 'polished_andesite', 'andesite') and y in (0, 5) and r < 0.1:
            S.set(x, y, z, R.choice(['moss_block', 'coarse_dirt', 'gravel']))
        elif name == 'iron_bars' and r < 0.06:
            S.set(x, y, z, 'air')
    for (x, y, z), (name, props) in list(S.blocks.items()):
        if name != 'air' or (x, y, z) in KEEP:
            continue
        below = S.get(x, y - 1, z)
        r = R.random()
        if below in ('moss_block', 'coarse_dirt', 'grass_block') and r < 0.4:
            S.set(x, y, z, R.choice(['short_grass', 'short_grass', 'fern', 'moss_carpet']))
        elif below in ('gravel', 'gray_concrete', 'polished_andesite', 'white_concrete', 'light_gray_concrete') and r < 0.05:
            S.set(x, y, z, 'moss_carpet')
    for x in range(SX):
        for z in range(SZ):
            if S.get(x, 0, z) in ('gravel', 'gray_concrete', 'coarse_dirt') and S.get(x, 1, z) in (None, 'air'):
                n = noise2(x, z, 5, 11)
                road = 26 <= x <= 33 and z < 24
                if n > (0.8 if road else 0.62):
                    S.set(x, 0, z, 'grass_block', snowy='false')
                    if R.random() < 0.55:
                        S.set(x, 1, z, R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'dandelion']))
    for x, z, h in ((12, 21, 5), (49, 44, 4), (3, 40, 5)):
        if S.get(x, 1, z) in (None, 'air', 'short_grass', 'fern'):
            small_tree(x, z, h)
    vines()


def small_tree(x, z, h):
    S.set(x, 0, z, 'dirt')
    for y in range(1, h + 1):
        S.set(x, y, z, 'oak_log', axis='y')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(h - 1, h + 2):
                if abs(dx) + abs(dz) + max(0, dy - h) * 2 <= 3 and S.get(x + dx, dy, z + dz) in (None, 'air') and R.random() > 0.15:
                    S.set(x + dx, dy, z + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')


def vines():
    walls = ('light_gray_concrete', 'gray_concrete', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks')
    for (x, y, z), (name, props) in list(S.blocks.items()):
        if name not in walls or R.random() > 0.035:
            continue
        for d, (dx, dz) in STEP.items():
            vx, vz = x + dx, z + dz
            if not (0 <= vx < SX and 0 <= vz < SZ):
                continue
            length = R.randint(2, 6)
            for i in range(length):
                yy = y - i
                if yy < 1 or S.get(vx, yy, vz) not in (None, 'air') or (vx, yy, vz) in KEEP:
                    break
                S.set(vx, yy, vz, 'vine', **{f: 'true' if f == OPP[d] else 'false' for f in ('north', 'south', 'east', 'west', 'up')})
            break
    for (x, y, z), (name, props) in list(S.blocks.items()):
        if name == 'air' and S.get(x, y + 1, z) in ('gray_concrete', 'white_concrete', 'light_gray_concrete', 'polished_andesite') and R.random() < 0.05:
            S.set(x, y, z, 'cobweb')


def fill_air():
    for x in range(SX):
        for z in range(SZ):
            for y in range(1, SY):
                if S.get(x, y, z) is None:
                    S.set(x, y, z, 'air')


def build():
    ground()
    perimeter()
    tower(2, 2)
    tower(53, 43, collapsed=True)
    admin()
    mess()
    cell_block()
    yard()
    gate_area()
    weather()
    fill_air()
    return S


if __name__ == '__main__':
    build()
    path = os.path.join(ROOT, 'res/data/deadmeridian/structure/prison.nbt')
    S.save(path)
    S.render('/home/claude/prev/prison_a.png', yaw=-30, pitch=34)
    S.render('/home/claude/prev/prison_b.png', yaw=150, pitch=34)
    cut = Struct(SX, SY, SZ)
    cut.blocks = {k: v for k, v in S.blocks.items() if k[1] < 5 or (k[1] < 10 and not (CELLS[0] <= k[0] <= CELLS[1] and CELLS[2] <= k[2] <= CELLS[3]))}
    cut.blocks = {k: v for k, v in cut.blocks.items() if k[1] < 5}
    cut.render('/home/claude/prev/prison_cut.png', yaw=-30, pitch=62)
    names = {}
    for n, _ in S.blocks.values():
        names[n] = names.get(n, 0) + 1
    print(len(S.blocks), sorted(((v, k) for k, v in names.items() if k.startswith('deadmeridian:')), reverse=True))
