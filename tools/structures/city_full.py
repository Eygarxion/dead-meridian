import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from city_lib import (CORPSES, POLICE_LOOT, STORE_LOOT, Box, Core, Plot, apartment_floor, car, desk, ground, hang, lamps, parapet, partition,
                      pave, perimeter, planter_tree, punched, roof_moss, scatter_mess, shell, stair_core, tree, tufts, units, vines)
from city_core import balconies, entrance, tent
from city_mid import age, checkout, shelves, tall_row
from kit import HORIZ, STEP

FULL = 36
CARS = ['sedan_blue', 'sedan_burnt', 'sedan_crashed', 'taxi', 'hatchback_stripped', 'hatchback_overgrown', 'suv_black', 'suv_black_burnt',
        'offroad_tan', 'police_car', 'sedan_blue', 'hatchback_stripped']
STAINED = ['red_stained_glass_pane', 'blue_stained_glass_pane', 'yellow_stained_glass_pane', 'purple_stained_glass_pane']


def lot(name, height, seed, kind='sidewalk'):
    p = Plot('city/mid/' + name, FULL, height, FULL, seed)
    pave(p, 0, 0, FULL - 1, FULL - 1, kind)
    return p


def stalls(p, x0, x1, z0, depth, facing, fill=0.5, names=CARS):
    for x in range(x0, x1 + 1, 3):
        for z in range(z0, z0 + depth):
            p.set(x, 0, z, 'white_concrete' if p.chance(0.8) else 'gray_concrete')
    front = z0 if facing == 'north' else z0 + depth - 1
    for x in range(x0 + 1, x1 - 1, 3):
        if p.chance(fill):
            car(p, p.R.choice(names), x if facing == 'north' else x + 1, front, facing)


def remains(p, x0, z0, x1, z1, corpses=3, blood=5, papers=4):
    for _ in range(corpses):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.free(x, 1, z):
            p.mod(p.R.choice(CORPSES), x, 1, z, p.R.choice(HORIZ))
            p.keep.add((x, 1, z))
    for _ in range(blood):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.free(x, 1, z):
            p.blood(x, 1, z)
    p.scatter(x0, z0, x1, z1, 1, ['scattered_papers'], papers)


def billboard_tower(p, x, z, facing, poster, height=6):
    lx, lz = STEP[{'north': 'east', 'south': 'west', 'east': 'south', 'west': 'north'}[facing]]
    bx, bz = STEP[{'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[facing]]
    for i in (-2, 2):
        for y in range(1, height + 1):
            p.set(x + lx * i + bx, y, z + lz * i + bz, 'gray_concrete')
    for i in range(-3, 4):
        for y in range(height + 1, height + 5):
            p.set(x + lx * i + bx, y, z + lz * i + bz, 'spruce_planks' if abs(i) < 3 else 'gray_concrete')
        p.slab(x + lx * i, height + 1, z + lz * i, 'smooth_stone_slab', 'top')
    hang(p, poster, x, height + 2, z, facing, 'spruce_planks')


def apartment_block():
    p = lot('apartment_block', 34, 9401)
    pave(p, 2, 26, 33, 34, 'asphalt')
    pave(p, 0, 0, FULL - 1, 3, 'grass')
    box = Box(2, 5, 33, 24, 0, 6)
    shell(p, box, punched('white_concrete', 'glass_pane', corner='light_gray_concrete', bay=4), 'light_gray_concrete', 'smooth_stone',
          roof='gray_concrete')
    core = Core(14, 10)
    stair_core(p, core, box, wall='light_gray_concrete')
    entrance(p, box, 'light_gray_concrete')
    parapet(p, box, 'light_gray_concrete', 1, 'smooth_stone_slab')
    for k in range(box.floors):
        apartment_floor(p, box, box.level(k), k, core, floor=p.R.choice(['oak_planks', 'spruce_planks', 'birch_planks']),
                        bed=p.R.choice(['red_bed', 'blue_bed', 'white_bed']), rug=p.R.choice(['gray_carpet', 'brown_carpet', 'cyan_carpet']))
    balconies(p, box)
    stalls(p, 2, 33, 27, 5, 'north', 0.55)
    for x in range(4, 33, 6):
        planter_tree(p, x, 1)
    for _ in range(3):
        p.place('ac_unit', p.R.randint(3, 32), box.top + 1, p.R.randint(6, 23), p.R.choice(HORIZ))
    roof_moss(p, box)
    remains(p, 1, 25, 34, 34)
    age(p, box, glass=0.5)
    return p


def courtyard_shell(p, outer, inner, face, band, slab, roof):
    shell(p, outer, face, band, slab, roof=roof)
    ring = [cell for cells in perimeter(inner.x0, inner.z0, inner.x1, inner.z1).values() for cell in cells]
    for k in range(outer.floors + 1):
        y = outer.level(k)
        for x in range(inner.x0 + 1, inner.x1):
            for z in range(inner.z0 + 1, inner.z1):
                for dy in range(1 if k == 0 else 0, outer.h if k < outer.floors else 1):
                    p.set(x, y + dy, z, None)
        for x, z in ring:
            p.set(x, y, z, band)
        if k == outer.floors:
            break
        for side, cells in perimeter(inner.x0, inner.z0, inner.x1, inner.z1).items():
            for u, (x, z) in enumerate(cells):
                for dy in range(1, outer.h):
                    p.set(x, y + dy, z, face(u, len(cells), dy, k, side))


def apartment_courtyard():
    p = lot('apartment_courtyard', 28, 9402)
    outer = Box(2, 2, 33, 33, 0, 5)
    inner = Box(12, 12, 23, 23, 0, 5)
    courtyard_shell(p, outer, inner, punched('bricks', 'glass_pane', corner='stone_bricks', bay=4), 'stone_bricks', 'spruce_planks', 'gray_concrete')
    pave(p, 13, 13, 22, 22, 'grass')
    core = Core(14, 9)
    stair_core(p, core, outer, wall='stone_bricks', lift=False)
    wings = ((3, 3, 32, 8, 'south', 9), (3, 27, 32, 32, 'north', 26), (3, 10, 8, 25, 'east', 9), (27, 10, 32, 25, 'west', 26))
    for k in range(outer.floors):
        y = outer.level(k) + 1
        for x in range(9, 27):
            if not 14 <= x <= 21:
                partition(p, x, y, 9, 'white_concrete')
            partition(p, x, y, 26, 'white_concrete')
        for z in range(10, 26):
            partition(p, 9, y, z, 'white_concrete')
            partition(p, 26, y, z, 'white_concrete')
        for x0, z0, x1, z1, inner_side, ring in wings:
            if k == 0 and inner_side == 'north':
                continue
            units(p, x0, z0, x1, z1, y, inner_side, ring, 'white_concrete', 'spruce_door', p.R.choice(['red_bed', 'white_bed']), 'brown_carpet')
        lamps(p, outer, outer.level(k), step=6, off=0.5)
    for z in range(24, 34):
        for x in range(16, 20):
            for y in (1, 2, 3):
                p.set(x, y, z, None)
        for x in (15, 20):
            for y in (1, 2, 3):
                p.set(x, y, z, 'stone_bricks')
        for x in range(16, 20):
            ground(p, x, 0, z, 'stone_bricks' if x in (16, 19) else 'smooth_stone')
    playground(p, 14, 14)
    tree(p, 20, 20, 6, radius=2)
    p.place('metal_bench', 13, 1, 21, 'east')
    p.place('metal_bench', 22, 1, 15, 'west')
    tufts(p, 0.5, flowers=True)
    remains(p, 13, 13, 22, 22, corpses=2)
    roof_moss(p, outer)
    age(p, outer, glass=0.5)
    return p


def playground(p, x, z):
    for dy in (1, 2, 3):
        p.set(x, dy, z, 'oak_fence')
        p.set(x + 3, dy, z, 'oak_fence')
    for dx in range(4):
        p.set(x + dx, 4, z, 'stripped_oak_log', axis='x')
    for dx in (1, 2):
        p.set(x + dx, 3, z, 'chain', axis='y', waterlogged='false')
        p.slab(x + dx, 2, z, 'oak_slab')
    sx, sz = x, z + 3
    for dy in (1, 2):
        p.set(sx, dy, sz, 'oak_fence')
    p.set(sx, 3, sz, 'yellow_concrete')
    for dy in (1, 2, 3):
        p.set(sx - 1, dy, sz, 'ladder', facing='west', waterlogged='false')
    for i in range(3):
        p.stairs(sx + 1 + i, 3 - i, sz, 'west', block='smooth_quartz_stairs')
    for dx in range(-1, 4):
        for dz in range(-1, 4):
            edge = dx in (-1, 3) or dz in (-1, 3)
            if edge:
                p.set(x + 5 + dx, 0, z + 5 + dz, 'oak_log', axis='x')
            else:
                p.set(x + 5 + dx, 0, z + 5 + dz, 'sand')


def police_station():
    p = lot('police_station', 26, 9403)
    pave(p, 1, 25, 34, 34, 'asphalt')
    box = Box(5, 5, 30, 22, 0, 3)
    shell(p, box, punched('polished_andesite', 'glass_pane', corner='blue_terracotta', bay=3), 'blue_terracotta', 'smooth_stone', roof='gray_concrete')
    core = Core(14, 6)
    stair_core(p, core, box, wall='polished_andesite', lift=False)
    entrance(p, box, 'polished_andesite')
    hang(p, 'sign_police', 17, 5, 23, 'south', 'polished_andesite')
    parapet(p, box, 'blue_terracotta', 1, 'smooth_stone_slab')
    y = 1
    for x in range(14, 21):
        p.set(x, y, 17, 'polished_andesite')
        p.slab(x, y + 1, 17, 'smooth_stone_slab')
    for x in (15, 19):
        p.mod('computer_monitor', x, y + 2, 17, 'south', lit='false')
    for cx in (6, 9, 12):
        for z in range(13, 17):
            p.set(cx + 2, y, z, 'polished_andesite')
            p.set(cx + 2, y + 1, z, 'polished_andesite')
        for dx in (0, 1):
            p.set(cx + dx, y, 13, 'iron_bars')
            p.set(cx + dx, y + 1, 13, 'iron_bars')
        p.door(cx, y, 13, 'north', open_=p.chance(0.5))
        p.place('steel_toilet', cx + 1, y, 16, 'north')
        if p.chance(0.6):
            p.place(p.R.choice(CORPSES), cx, y, 15, 'east')
    for x in range(23, 29, 2):
        desk(p, x, y, 14, 'south')
    scatter_mess(p, 6, 6, 29, 21, y, papers=6, blood=4, corpses=2, chest=0.0)
    lamps(p, box, 0, step=5)
    y = box.level(1) + 1
    tall_row(p, 'weapon_rack', [(29, z) for z in range(6, 12)], y, 'west')
    for z in (13, 15):
        p.place('ammo_crate', 28, y, z, 'west')
    tall_row(p, 'locker', [(x, 21) for x in range(23, 29)], y, 'north')
    p.chest(26, y, 12, 'south', POLICE_LOOT)
    for x in range(7, 13):
        p.place('wooden_table', x, y, 16)
        p.place('office_chair', x, y, 17, 'north')
        p.place('office_chair', x, y, 15, 'south')
    p.wall_writing('chalkboard', 9, y + 1, 21, 'north')
    scatter_mess(p, 6, 6, 29, 21, y, papers=5, blood=3, corpses=1, chest=0.0)
    lamps(p, box, box.level(1), step=5)
    y = box.level(2) + 1
    for x in range(6, 13, 2):
        for z in (14, 18):
            if p.free(x, y, z) and p.free(x, y, z + 1):
                p.cot('bunk_bed', x, y, z, 'south')
                p.keep |= {(x, y, z), (x, y, z + 1)}
    p.place('radio_station', 25, y, 14, 'south')
    tall_row(p, 'radio_rack', [(27, 13), (28, 13)], y, 'south')
    for x in range(20, 30):
        if p.chance(0.4):
            p.place('sandbag', x, y, 19, 'north')
    scatter_mess(p, 6, 6, 29, 21, y, papers=3, blood=4, corpses=2, chest=0.4, loot_table=POLICE_LOOT)
    lamps(p, box, box.level(2), step=5, off=0.5)
    nest(p, box)
    for x in range(2, 34):
        if not 14 <= x <= 20 and p.chance(0.8):
            p.place('concrete_barrier' if x % 3 else 'sandbag', x, 1, 24, 'north')
    for x in range(1, 35):
        for z in (0, 35):
            if p.chance(0.5):
                p.place('barbed_wire', x, 1, z, 'north')
    stalls(p, 3, 33, 28, 5, 'north', 0.6, ['police_car', 'police_car', 'suv_black', 'police_car', 'offroad_tan'])
    flag(p, 32, 26)
    remains(p, 1, 23, 34, 34, corpses=4)
    age(p, box, glass=0.5)
    return p


def nest(p, box):
    y = box.top + 1
    x0, z0 = box.x1 - 6, box.z1 - 6
    for x in range(x0, x0 + 5):
        for z in range(z0, z0 + 5):
            if x in (x0, x0 + 4) or z in (z0, z0 + 4):
                p.place('sandbag', x, y, z, 'north')
    p.place('searchlight', x0 + 2, y, z0 + 2, 'south', lit='false')
    p.place('corpse_soldier', x0 + 1, y, z0 + 3, 'east')
    p.place('ammo_crate', x0 + 3, y, z0 + 1, 'west')
    roof_moss(p, box, 0.15)


def flag(p, x, z, color='blue_wool'):
    for y in range(1, 9):
        p.set(x, y, z, 'iron_bars')
    for dx in (1, 2, 3):
        for y in (7, 8):
            p.set(x + dx, y, z, color if dx < 3 or y == 8 else None)


def market_face(u, w, dy, k, side):
    if u in (0, w - 1):
        return 'gray_concrete'
    if side == 'south':
        if dy <= 3:
            if 13 <= u <= 16 and dy < 3:
                return None
            return 'gray_concrete' if u % 3 == 0 or dy == 3 else 'glass_pane'
        return 'white_concrete' if dy == 4 else 'red_concrete'
    return 'red_concrete' if dy == 5 else 'light_gray_concrete'


def supermarket():
    p = lot('supermarket', 14, 9404)
    pave(p, 1, 23, 34, 34, 'asphalt')
    box = Box(3, 3, 32, 20, 0, 1, h=6)
    shell(p, box, market_face, 'gray_concrete', 'smooth_stone', roof='gray_concrete')
    parapet(p, box, 'red_concrete', 1, 'smooth_stone_slab')
    hang(p, 'sign_market', 17, 4, 21, 'south', 'white_concrete')
    hang(p, 'poster_cola', 2, 2, 11, 'west', 'light_gray_concrete')
    y = 1
    shelves(p, 6, 7, 29, 14, y)
    for x in (6, 11, 20, 25):
        checkout(p, x, 17, y, 3)
    tall_row(p, 'fridge', [(x, 4) for x in range(5, 31)], y, 'south')
    for z in range(6, 15, 2):
        p.item(p.R.choice(['barrel', 'hay_block', 'melon', 'pumpkin']), 4, y, z)
    for _ in range(6):
        p.place('shopping_cart', p.R.randint(5, 30), y, p.R.randint(5, 19), p.R.choice(HORIZ))
    scatter_mess(p, 4, 4, 31, 19, y, papers=8, blood=5, corpses=3, debris=4, chest=0.8, loot_table=STORE_LOOT)
    for x in range(14, 20):
        if p.chance(0.5):
            p.place('wooden_barricade', x, y, 21, 'south')
    lamps(p, box, 0, step=5, off=0.35)
    stalls(p, 2, 33, 24, 5, 'north', 0.4)
    stalls(p, 2, 33, 30, 5, 'south', 0.4)
    for _ in range(5):
        p.place('shopping_cart', p.R.randint(2, 33), 1, p.R.randint(23, 34), p.R.choice(HORIZ))
    for x in (1, 34):
        p.place('street_lamp', x, 1, 29, 'east' if x == 1 else 'west')
    roof_moss(p, box, 0.2)
    for _ in range(4):
        p.place('ac_unit', p.R.randint(4, 31), box.top + 1, p.R.randint(4, 19), p.R.choice(HORIZ))
    remains(p, 1, 22, 34, 34)
    age(p, box, glass=0.6)
    return p


def parking_lot():
    p = lot('parking_lot', 16, 9405, 'asphalt')
    pave(p, 0, 0, FULL - 1, 0, 'sidewalk')
    pave(p, 0, FULL - 1, FULL - 1, FULL - 1, 'sidewalk')
    for z0, facing in ((2, 'north'), (13, 'south'), (18, 'north'), (29, 'south')):
        stalls(p, 2, 32, z0, 5, facing, 0.5)
    for z in (9, 25):
        p.place('street_lamp', 1, 1, z, 'east')
        p.place('street_lamp', 34, 1, z, 'west')
    for x in range(32, 35):
        for z in range(8, 11):
            for y in (1, 2):
                if x in (32, 34) or z in (8, 10):
                    p.set(x, y, z, 'glass_pane' if y == 2 else 'white_concrete')
            p.slab(x, 3, z, 'smooth_stone_slab')
    p.place('office_chair', 33, 1, 9, 'west')
    billboard_tower(p, 17, 34, 'south', 'poster_helcar', height=5)
    remains(p, 1, 1, 34, 34, corpses=4, blood=6)
    vines(p, 0.02)
    tufts(p, 0.4)
    return p


def park():
    p = lot('park', 16, 9406, 'grass')
    cx = cz = 17.5
    for x in range(FULL):
        for z in range(FULL):
            d = math.hypot(x - cx, z - cz)
            if 10.5 <= d <= 12.3 or (16 <= x <= 19 or 16 <= z <= 19) and d > 12.3:
                ground(p, x, 0, z, 'dirt_path' if p.chance(0.8) else 'gravel')
    for x in range(FULL):
        for z in range(FULL):
            if ((x - 27) / 5.0) ** 2 + ((z - 7) / 4.0) ** 2 <= 1:
                p.set(x, 0, z, 'water')
                if p.chance(0.08):
                    p.set(x, 1, z, 'lily_pad')
    gazebo(p, 17, 17)
    for x, z in ((5, 5), (9, 28), (27, 27), (30, 18), (5, 18), (22, 30), (12, 9), (24, 14)):
        tree(p, x, z, p.R.randint(5, 7), leaves=p.R.choice(['oak_leaves', 'birch_leaves', 'dark_oak_leaves']), radius=p.R.choice([2, 3]))
    playground(p, 3, 23)
    for a in range(0, 360, 45):
        x = int(round(cx + 9.5 * math.cos(math.radians(a + 22))))
        z = int(round(cz + 9.5 * math.sin(math.radians(a + 22))))
        f = min(HORIZ, key=lambda h: (STEP[h][0] - (cx - x)) ** 2 + (STEP[h][1] - (cz - z)) ** 2)
        p.place('metal_bench', x, 1, z, f)
    for x, z in ((15, 2), (20, 33), (2, 15), (33, 20)):
        p.place('street_lamp', x, 1, z, 'south' if z < 10 else 'north' if z > 25 else 'east' if x < 10 else 'west')
        p.place('trash_bin', x + 1, 1, z, 'south')
    tent(p, 23, 22, 29, 26)
    tent(p, 23, 28, 28, 32, 'white_wool')
    p.set(21, 1, 27, 'campfire', lit='false', signal_fire='false', facing='north', waterlogged='false')
    remains(p, 1, 1, 34, 34, corpses=3, blood=3, papers=2)
    tufts(p, 0.55, flowers=True)
    return p


def gazebo(p, x, z):
    for a in range(8):
        px = x + int(round(3 * math.cos(a * math.pi / 4)))
        pz = z + int(round(3 * math.sin(a * math.pi / 4)))
        for y in (1, 2, 3):
            p.set(px, y, pz, 'oak_fence')
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            d = math.hypot(dx, dz)
            if d <= 4.2:
                ground(p, x + dx, 0, z + dz, 'spruce_planks' if d <= 3.4 else 'stone_bricks')
                p.slab(x + dx, 4, z + dz, 'spruce_slab', 'bottom' if d > 2.5 else 'top')
            if d <= 1.5:
                p.slab(x + dx, 5, z + dz, 'spruce_slab')


def church():
    p = lot('church', 40, 9407)
    pave(p, 0, 0, 8, FULL - 1, 'grass')
    nave = Box(10, 4, 25, 26, 0, 1, h=9)

    def face(u, w, dy, k, side):
        if u in (0, w - 1):
            return 'stone_bricks'
        if side in ('east', 'west') and u % 4 == 2 and 2 <= dy <= 6:
            return p.R.choice(STAINED)
        if side == 'north' and abs(u - w // 2) <= 1 and 2 <= dy <= 7:
            return p.R.choice(STAINED)
        return 'mossy_stone_bricks' if p.chance(0.12) else 'stone_bricks'
    shell(p, nave, face, 'stone_bricks', 'polished_andesite', roof='stone_bricks')
    for i in range(9):
        yy = nave.top + i
        for z in range(nave.z0 - 1, nave.z1 + 2):
            p.stairs(nave.x0 - 1 + i, yy, z, 'east', block='deepslate_tile_stairs')
            p.stairs(nave.x1 + 1 - i, yy, z, 'west', block='deepslate_tile_stairs')
        for x in range(nave.x0 + i, nave.x1 - i + 1):
            for z in (nave.z0, nave.z1):
                p.set(x, yy, z, 'stone_bricks')
    tower = Box(15, 25, 20, 31, 0, 1, h=26)
    belfry = range(20, 23)
    for y in range(1, tower.top + 1):
        for x in range(tower.x0, tower.x1 + 1):
            for z in range(tower.z0, tower.z1 + 1):
                edge = x in (tower.x0, tower.x1) or z in (tower.z0, tower.z1)
                arch = y in belfry and (tower.x0 < x < tower.x1 or tower.z0 < z < tower.z1)
                if edge:
                    p.set(x, y, z, None if arch else 'stone_bricks')
                elif y in (4, 8, 12, 16):
                    p.set(x, y, z, 'spruce_planks')
                elif y in (19, tower.top):
                    p.set(x, y, z, 'polished_andesite')
                else:
                    p.set(x, y, z, None)
    p.set(17, 20, 28, 'bell', attachment='floor', facing='north', powered='false')
    for i in range(6):
        y = tower.top + 1 + i
        for x in range(tower.x0 + i // 2, tower.x1 - i // 2 + 1):
            for z in range(tower.z0 + i // 2, tower.z1 - i // 2 + 1):
                if x in (tower.x0 + i // 2, tower.x1 - i // 2) or z in (tower.z0 + i // 2, tower.z1 - i // 2):
                    p.set(x, y, z, 'deepslate_tiles')
    p.set(17, tower.top + 7, 28, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    for x in (17, 18):
        for y in (1, 2, 3):
            p.set(x, y, tower.z1, None)
            p.set(x, y, tower.z0, None)
            p.set(x, y, nave.z1, None)
    for y in range(1, 20):
        p.set(tower.x0 + 1, y, tower.z0 + 1, 'ladder', facing='east', waterlogged='false')
    y = 1
    for z in range(8, 23, 2):
        for x in list(range(11, 16)) + list(range(20, 25)):
            p.place('wooden_bench', x, y, z, 'north')
    for x in range(16, 20):
        p.set(x, y, 6, 'quartz_block')
    for x in (16, 19):
        p.set(x, y + 1, 6, 'candle', candles='3', lit='false', waterlogged='false')
    for x in (17, 18):
        for z in range(7, 26):
            p.put(x, y, z, 'red_carpet')
    for x, z in ((14, 10), (21, 10), (14, 18), (21, 18)):
        for yy in (7, 8):
            p.set(x, yy, z, 'chain', axis='y', waterlogged='false')
        p.set(x, 6, z, 'lantern', hanging='true', waterlogged='false')
    graveyard(p)
    for x, z in ((30, 3), (31, 32)):
        tree(p, x, z, 6, dead=True)
    remains(p, 10, 4, 25, 26, corpses=4, blood=4, papers=3)
    for z in range(4, 26, 3):
        if p.chance(0.5):
            p.place('body_bag', 27, 1, z, 'south')
    age(p, nave, glass=0.3)
    tufts(p, 0.4)
    return p


def graveyard(p):
    for x in range(1, 8, 3):
        for z in range(3, FULL - 3, 4):
            if p.chance(0.85):
                p.set(x, 1, z, p.R.choice(['stone_brick_wall', 'cobblestone_wall', 'mossy_cobblestone_wall']))
                for dz in (1, 2):
                    ground(p, x, 0, z + dz, 'coarse_dirt' if p.chance(0.7) else 'podzol')
    for z in range(FULL):
        if p.chance(0.8):
            p.set(0, 1, z, 'iron_bars')
        if p.chance(0.8) and z not in (15, 16):
            p.set(9, 1, z, 'iron_bars')


MID_FULL = [apartment_block, apartment_courtyard, police_station, supermarket, parking_lot, park, church]


import city_church
MID_FULL[MID_FULL.index(church)] = city_church.church
