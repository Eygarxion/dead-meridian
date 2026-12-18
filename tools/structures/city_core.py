import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from city_lib import (CITY_LOOT, CORPSES, PLANTS, Box, Core, Plot, apartment_floor, blast, car, curtain, ground, hang, interior_decay,
                      lamps, office, parapet, pave, perimeter, pile, planter_tree, punched, roof_moss, rubble_heap, scatter_mess, scorch, shatter,
                      shell, soot, stair_core, strips, survivors, tree, tufts, vines)
from kit import CW, HORIZ, OPP, STEP

LOT = 36


def lot(name, height, seed):
    p = Plot('city/core/' + name, LOT, height, LOT, seed)
    pave(p, 0, 0, LOT - 1, LOT - 1, 'sidewalk')
    return p


def entrance(p, box, frame, canopy='smooth_stone_slab', width=3):
    x = (box.x0 + box.x1) // 2
    z = box.z1
    for dx in range(-(width // 2), width // 2 + 1):
        p.set(x + dx, 1, z, None)
        p.set(x + dx, 2, z, None)
        p.set(x + dx, 3, z, frame)
    for dx in range(-(width // 2) - 1, width // 2 + 2):
        for dz in (1, 2):
            p.slab(x + dx, 4, z + dz, canopy, 'top')
    for dx in (-(width // 2) - 1, width // 2 + 1):
        p.set(x + dx, 1, z + 2, 'andesite_wall')
        p.set(x + dx, 2, z + 2, 'andesite_wall')
        p.set(x + dx, 3, z + 2, 'andesite_wall')
    for dx in range(-(width // 2), width // 2 + 1):
        if p.chance(0.5):
            p.mod('wooden_barricade', x + dx, 1, z, 'south')


def lobby(p, box, core, wall='polished_andesite'):
    y = box.y0 + 1
    x0, z0, x1, z1 = box.x0 + 1, box.z0 + 1, box.x1 - 1, box.z1 - 1
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) not in p.no_furniture and p.get(x, box.y0, z) is not None:
                p.set(x, box.y0, z, 'polished_diorite' if (x + z) % 2 else 'smooth_quartz')
    cx = (x0 + x1) // 2
    rz = z1 - 6
    for x in range(cx - 3, cx + 4):
        p.set(x, y, rz, wall)
        p.slab(x, y + 1, rz, 'smooth_quartz_slab')
    for x in (cx - 2, cx + 2):
        p.mod('computer_monitor', x, y + 2, rz, 'south', lit='false')
    p.place('office_chair', cx, y, rz - 1, 'south')
    for x, z in ((x0 + 2, z1 - 3), (x1 - 4, z1 - 3)):
        p.place('sofa', x, y, z, 'north')
        p.place('sofa', x + 1, y, z, 'north')
        p.place('armchair', x - 1 if x == x0 + 2 else x + 2, y, z - 1, 'east' if x == x0 + 2 else 'west')
        p.place('wooden_table', x, y, z - 2)
    for x, z in ((x0, z1), (x1, z1), (x0, z0), (x1, z0)):
        p.item(p.R.choice(PLANTS), x, y, z)
    for x in range(cx - 4, cx + 5, 2):
        p.place('sandbag', x, y, z1 - 2, 'south')
    scatter_mess(p, x0, z0, x1, z1, y, papers=5, blood=3, corpses=2, debris=4, chest=0.0)
    lamps(p, box, box.y0, step=5, off=0.2)


def residential(p, box, y, g, core):
    apartment_floor(p, box, y, g, core, wall='white_concrete', floor=p.R.choice(['spruce_planks', 'oak_planks', 'birch_planks']),
                    door=p.R.choice(['spruce_door', 'oak_door', 'birch_door']), bed=p.R.choice(['red_bed', 'blue_bed', 'white_bed', 'green_bed']),
                    rug=p.R.choice(['gray_carpet', 'brown_carpet', 'red_carpet', 'light_gray_carpet']))


def hotel_floor(p, box, y, g, core):
    apartment_floor(p, box, y, g, core, wall='white_terracotta', floor='red_wool', door='dark_oak_door', bed='white_bed', rug='white_carpet')


def floors(p, tiers, core, kind):
    g = 0
    for box in tiers:
        for k in range(box.floors):
            y = box.level(k)
            if g == 0:
                lobby(p, box, core)
            elif kind == 'office':
                office(p, box, y, rooms=p.chance(0.7))
            elif kind == 'home':
                residential(p, box, y, g, core)
            else:
                hotel_floor(p, box, y, g, core)
            g += 1


def terraces(p, tiers, block, cap=None):
    for lower, upper in zip(tiers, tiers[1:]):
        y = lower.top + 1
        for cells in perimeter(lower.x0, lower.z0, lower.x1, lower.z1).values():
            for x, z in cells:
                if not upper.contains(x, z):
                    p.set(x, y, z, block)
                    if cap:
                        p.slab(x, y + 1, z, cap)
        for _ in range(3):
            x, z = p.R.randint(lower.x0 + 1, lower.x1 - 1), p.R.randint(lower.z0 + 1, lower.z1 - 1)
            if not upper.contains(x, z):
                p.place('ac_unit', x, y, z, p.R.choice(HORIZ))


def rooftop(p, box, kind):
    y = box.top + 1
    x0, z0, x1, z1 = box.x0 + 1, box.z0 + 1, box.x1 - 1, box.z1 - 1
    if kind == 'helipad':
        cx, cz = (x0 + x1) // 2, z1 - 6
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                if (x - cx) ** 2 + (z - cz) ** 2 <= 20 and (x, z) not in p.no_furniture:
                    h = abs(x - cx) == 2 and abs(z - cz) <= 2 or z == cz and abs(x - cx) <= 2
                    p.set(x, box.top, z, 'yellow_concrete' if h else 'gray_concrete' if (x - cx) ** 2 + (z - cz) ** 2 > 12 else 'white_concrete')
    if kind == 'tank':
        tx, tz = x0 + 2, z0 + 2
        for dx in (0, 3):
            for dz in (0, 3):
                for dy in range(2):
                    p.set(tx + dx, y + dy, tz + dz, 'spruce_fence')
        for dx in range(4):
            for dz in range(4):
                for dy in range(2, 6):
                    edge = dx in (0, 3) or dz in (0, 3)
                    p.set(tx + dx, y + dy, tz + dz, 'spruce_planks' if edge else 'water' if dy < 5 else 'spruce_planks')
                p.slab(tx + dx, y + 6, tz + dz, 'spruce_slab')
    if kind == 'antenna':
        ax, az = x1 - 3, z0 + 3
        for dy in range(14):
            p.set(ax, y + dy, az, 'iron_bars' if dy % 4 else 'polished_andesite')
        p.set(ax, y + 14, az, 'lightning_rod', facing='up', powered='false', waterlogged='false')
        for d in HORIZ:
            dx, dz = STEP[d]
            p.set(ax + dx, y + 8, az + dz, 'iron_bars')
            if p.chance(0.4):
                p.place('satellite_dish', ax + dx * 2, y, az + dz * 2, d)
    for _ in range(4):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        p.place('ac_unit', x, y, z, p.R.choice(HORIZ))
    for _ in range(2):
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.free(x, y, z):
            p.mod(p.R.choice(CORPSES), x, y, z, p.R.choice(HORIZ))
    roof_moss(p, box, 0.22)


def damage(p, tiers, bursts, glass=0.45, spare=None):
    top = tiers[-1]
    for _ in range(bursts):
        t = p.R.choice(tiers[1:] or tiers)
        side = p.R.choice(HORIZ)
        cells = perimeter(t.x0, t.z0, t.x1, t.z1)[side]
        x, z = p.R.choice(cells[2:-2])
        y = p.R.randint(t.y0 + 3, t.top - 2)
        blast(p, x, y, z, p.R.uniform(2.5, 4.2))
    shatter(p, glass)
    interior_decay(p, 1, 1, 1, LOT - 2, top.top, LOT - 2)
    vines(p, 0.03, longest=10)


def street_level(p, box, trees=True):
    for x in range(3, LOT - 3, 7):
        if trees and not box.contains(x, LOT - 2) and p.chance(0.75):
            planter_tree(p, x, LOT - 2)
    for _ in range(3):
        x, z = p.R.randint(1, LOT - 2), p.R.randint(1, LOT - 2)
        if not box.contains(x, z) and p.free(x, 1, z):
            p.mod(p.R.choice(CORPSES), x, 1, z, p.R.choice(HORIZ))
    for _ in range(4):
        x, z = p.R.randint(1, LOT - 2), p.R.randint(1, LOT - 2)
        if not box.contains(x, z) and p.free(x, 1, z):
            p.blood(x, 1, z)


def glass_tower_blue():
    p = lot('glass_tower_blue', 84, 9101)
    tiers = [Box(2, 2, 33, 33, 0, 3), Box(5, 5, 30, 30, 12, 11), Box(8, 8, 27, 27, 56, 4)]
    core = Core(14, 14)
    face = curtain('light_blue_stained_glass_pane', 'light_gray_concrete', 4)
    for i, box in enumerate(tiers):
        shell(p, box, face, 'light_gray_concrete' if i else 'polished_andesite', 'light_gray_concrete',
              lobby=curtain('glass_pane', 'polished_andesite', 3) if i == 0 else None)
    stair_core(p, core, Box(5, 5, 30, 30, 0, 18))
    entrance(p, tiers[0], 'polished_andesite')
    terraces(p, tiers, 'light_gray_concrete', 'smooth_stone_slab')
    parapet(p, tiers[-1], 'light_gray_concrete', 1, 'smooth_stone_slab')
    floors(p, tiers, core, 'office')
    hang(p, 'banner_biohazard', 17, 6, 34, 'south', 'light_gray_concrete')
    hang(p, 'poster_evacuate', 7, 5, 34, 'south', 'light_gray_concrete')
    rooftop(p, tiers[-1], 'helipad')
    damage(p, tiers, 5, glass=0.4)
    blast(p, 27, 66, 9, 5.5)
    street_level(p, tiers[0])
    return p


def glass_tower_gray():
    p = lot('glass_tower_gray', 82, 9102)
    tiers = [Box(4, 4, 31, 31, 0, 16)]
    core = Core(14, 14)
    face = curtain('gray_stained_glass_pane', 'polished_deepslate', 3)
    shell(p, tiers[0], face, 'polished_deepslate', 'light_gray_concrete', lobby=curtain('glass_pane', 'polished_deepslate', 3))
    stair_core(p, core, tiers[0], wall='gray_concrete')
    entrance(p, tiers[0], 'polished_deepslate', canopy='polished_deepslate_slab')
    parapet(p, tiers[0], 'polished_deepslate', 2)
    floors(p, tiers, core, 'office')
    rooftop(p, tiers[0], 'antenna')
    billboard(p, 6, tiers[0].top + 1, 26, 'poster_cola', 'south')
    damage(p, tiers, 6, glass=0.5)
    for x in range(4, 32):
        for z in range(4, 32):
            if p.n(x, z, 6, 5) > 0.7:
                for y in range(36, 44):
                    if p.get(x, y, z) not in (None, 'air') and (x, z) not in p.spare:
                        p.set(x, y, z, None)
    scorch(p, lambda x, y, z: 32 <= y <= 48 and p.n(x, z, 8, 9) > 0.45, 0.7)
    soot(p, lambda x, y, z: 44 <= y <= 56 and x in (4, 31) or 44 <= y <= 56 and z in (4, 31), 0.3)
    street_level(p, tiers[0])
    return p


def billboard(p, x, y, z, poster, facing='south'):
    lx, lz = STEP[CW[facing]]
    bx, bz = STEP[OPP[facing]]
    for i in range(-3, 4):
        for dy in range(3, 7):
            p.set(x + lx * i + bx, y + dy, z + lz * i + bz, 'spruce_planks' if abs(i) < 3 else 'polished_andesite')
    for i in (-2, 2):
        for dy in range(3):
            p.set(x + lx * i + bx, y + dy, z + lz * i + bz, 'andesite_wall')
    for i in range(-3, 4):
        p.slab(x + lx * i + bx * 2, y + 2, z + lz * i + bz * 2, 'smooth_stone_slab', 'top')
    p.mod(poster, x, y + 4, z, facing)


def office_tower():
    p = lot('office_tower', 62, 9103)
    tiers = [Box(2, 2, 33, 33, 0, 2), Box(4, 6, 31, 29, 8, 11)]
    core = Core(14, 14)
    face = strips('white_concrete', 'glass_pane', 3)
    for i, box in enumerate(tiers):
        shell(p, box, face, 'light_gray_concrete', 'light_gray_concrete',
              lobby=curtain('glass_pane', 'white_concrete', 4) if i == 0 else None)
    stair_core(p, core, Box(4, 6, 31, 29, 0, 13))
    entrance(p, tiers[0], 'white_concrete')
    terraces(p, tiers, 'white_concrete', 'smooth_quartz_slab')
    parapet(p, tiers[-1], 'white_concrete', 1, 'smooth_quartz_slab')
    floors(p, tiers, core, 'office')
    hang(p, 'sign_bank', 10, 5, 1, 'north', 'white_concrete')
    hang(p, 'sign_bank', 25, 5, 34, 'south', 'white_concrete')
    rooftop(p, tiers[-1], 'tank')
    damage(p, tiers, 4, glass=0.5)
    burn = lambda x, y, z: 20 <= y <= 31 and (x < 16 or p.n(x, z, 7, 3) > 0.5)
    scorch(p, burn, 0.8)
    soot(p, lambda x, y, z: 28 <= y <= 40 and x <= 5, 0.35)
    street_level(p, tiers[0])
    survivors(p, 18, 7, 27, 12, tiers[-1].level(9) + 1)
    return p


def balconies(p, box, every=2, rail='iron_bars', floor='smooth_stone_slab'):
    for k in range(1, box.floors):
        if k % every:
            continue
        y = box.level(k)
        for side, cells in perimeter(box.x0, box.z0, box.x1, box.z1).items():
            dx, dz = STEP[side]
            for u, (x, z) in enumerate(cells):
                if u % 8 not in (2, 3, 4) or u in (0, len(cells) - 1):
                    continue
                bx, bz = x + dx, z + dz
                if not p.inside(bx, bz):
                    continue
                p.slab(bx, y, bz, floor, 'top')
                p.set(bx, y + 1, bz, rail)
                if u % 8 == 3:
                    p.set(x, y + 1, z, None)
                    p.set(x, y + 2, z, None)
                    if p.chance(0.3):
                        p.item(p.R.choice(PLANTS), bx, y + 1, bz)


def residential_tower():
    p = lot('residential_tower', 66, 9104)
    tiers = [Box(5, 5, 30, 30, 0, 14)]
    core = Core(14, 14)
    face = punched('light_gray_concrete', 'glass_pane', corner='cyan_terracotta', bay=4)
    shell(p, tiers[0], face, 'cyan_terracotta', 'light_gray_concrete', lobby=curtain('glass_pane', 'cyan_terracotta', 3))
    stair_core(p, core, tiers[0], wall='white_concrete')
    entrance(p, tiers[0], 'cyan_terracotta')
    parapet(p, tiers[0], 'cyan_terracotta', 1, 'smooth_stone_slab')
    floors(p, tiers, core, 'home')
    balconies(p, tiers[0])
    rooftop(p, tiers[0], 'tank')
    for k in (5, 6):
        y = tiers[0].level(k)
        for x in range(6, 30):
            for z in range(6, 30):
                if p.n(x, z, 5, 21) > 0.75 and (x, z) not in p.spare:
                    p.set(x, y, z, None)
    damage(p, tiers, 4, glass=0.5)
    scorch(p, lambda x, y, z: 40 <= y <= 51 and z > 18, 0.75)
    soot(p, lambda x, y, z: 44 <= y <= 60 and z >= 29, 0.3)
    hang(p, 'banner_quarantine', 17, 10, 31, 'south', 'cyan_terracotta')
    street_level(p, tiers[0])
    return p


def hotel_tower():
    p = lot('hotel_tower', 60, 9105)
    tiers = [Box(3, 6, 32, 29, 0, 2), Box(4, 9, 31, 26, 8, 10)]
    core = Core(14, 13)
    face = punched('white_terracotta', 'glass_pane', corner='red_terracotta', bay=3)
    for i, box in enumerate(tiers):
        shell(p, box, face, 'red_terracotta', 'smooth_stone', lobby=curtain('glass_pane', 'red_terracotta', 3) if i == 0 else None)
    stair_core(p, core, Box(4, 9, 31, 26, 0, 12), wall='white_terracotta')
    entrance(p, tiers[0], 'red_terracotta', canopy='red_sandstone_slab', width=5)
    for x in range(15, 20):
        for z in range(30, 35):
            if p.chance(0.8):
                p.put(x, 1, z, 'red_carpet')
    hang(p, 'sign_hotel', 17, 5, 30, 'south', 'red_terracotta')
    terraces(p, tiers, 'red_terracotta', 'red_sandstone_slab')
    parapet(p, tiers[-1], 'red_terracotta', 1, 'red_sandstone_slab')
    floors(p, tiers, core, 'hotel')
    pool(p, tiers[-1])
    damage(p, tiers, 3, glass=0.55)
    street_level(p, tiers[0])
    car(p, 'taxi', 8, 31, 'east')
    car(p, 'sedan_crashed', 28, 33, 'west')
    return p


def pool(p, box):
    y = box.top
    x0, z0, x1, z1 = box.x0 + 3, box.z0 + 2, box.x0 + 11, box.z1 - 3
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            p.set(x, y, z, 'white_concrete' if edge else 'light_blue_concrete')
            if not edge and p.n(x, z, 3, 41) < 0.4:
                p.set(x, y + 1, z, 'moss_carpet')
    for z in range(z0 + 1, z1, 3):
        p.place('metal_bench', x1 + 2, y + 1, z, 'west')
    p.item('potted_dead_bush', x1 + 2, y + 1, z0)


def construction_tower():
    p = lot('construction_tower', 70, 9106)
    frame = Box(5, 5, 30, 30, 0, 9)
    core = Core(14, 14)
    for k in range(frame.floors + 1):
        y = frame.level(k)
        if k > 6:
            continue
        for x in range(frame.x0, frame.x1 + 1):
            for z in range(frame.z0, frame.z1 + 1):
                if k == 0 or p.n(x, z, 6, k) > 0.18 or (x, z) in core.area():
                    p.set(x, y, z, 'light_gray_concrete' if k else 'smooth_stone')
    top = frame.level(6)
    for x in range(frame.x0, frame.x1 + 1, 5):
        for z in range(frame.z0, frame.z1 + 1, 5):
            for y in range(1, top + 1):
                p.set(x, y, z, 'light_gray_concrete')
            if p.chance(0.6):
                p.set(x, top + 1, z, 'iron_bars')
                p.set(x, top + 2, z, 'iron_bars')
    stair_core(p, core, Box(5, 5, 30, 30, 0, 6), wall='light_gray_concrete', penthouse=False)
    for k in range(1, 7):
        y = frame.level(k)
        for x in range(frame.x0, frame.x1 + 1):
            for z in (frame.z0, frame.z1):
                if p.get(x, y, z) and p.chance(0.85):
                    p.set(x, y + 1, z, 'iron_bars' if k < 5 else 'oak_fence')
        for z in range(frame.z0, frame.z1 + 1):
            for x in (frame.x0, frame.x1):
                if p.get(x, y, z) and p.chance(0.85):
                    p.set(x, y + 1, z, 'iron_bars' if k < 5 else 'oak_fence')
    for k in range(1, 3):
        y = frame.level(k)
        for x in range(frame.x0 + 1, frame.x1):
            for z in range(frame.z0 + 1, frame.z1):
                if (x - frame.x0) % 5 == 0 and (z - frame.z0) % 5 in (2, 3) and (x, z) not in core.area() and p.get(x, y, z):
                    for dy in range(1, 4):
                        p.set(x, y + dy, z, 'bricks' if k == 1 else 'stone_bricks')
    crane(p, 32, 3, 58)
    scaffold(p, frame)
    hoarding(p)
    materials(p)
    for k in range(1, 7):
        y = frame.level(k) + 1
        scatter_mess(p, frame.x0 + 1, frame.z0 + 1, frame.x1 - 1, frame.z1 - 1, y, papers=1, blood=1, corpses=1, debris=4, chest=0.1)
    interior_decay(p, 1, 1, 1, LOT - 2, 40, LOT - 2, moss=0.02, web=0.01)
    vines(p, 0.02)
    return p


def crane(p, mx, mz, height):
    for y in range(1, height):
        for dx in (0, 1):
            for dz in (0, 1):
                p.set(mx + dx, y, mz + dz, 'yellow_concrete' if (dx + dz) % 2 == 0 or y % 3 == 0 else 'iron_bars')
    for dx in range(-1, 3):
        for dz in range(-1, 3):
            p.set(mx + dx, 0, mz + dz, 'gray_concrete')
    y = height
    for x in range(mx - 2, mx + 4):
        for z in range(mz - 1, mz + 3):
            p.set(x, y, z, 'yellow_concrete')
    p.set(mx + 2, y + 1, mz, 'black_stained_glass')
    p.set(mx + 2, y + 1, mz + 1, 'black_stained_glass')
    for z in range(mz + 2, LOT - 2):
        p.set(mx, y + 2, z, 'yellow_concrete')
        p.set(mx + 1, y + 2, z, 'iron_bars' if z % 2 else 'yellow_concrete')
    for z in range(mz - 1, mz - 4, -1):
        if z >= 0:
            p.set(mx, y + 2, z, 'yellow_concrete')
            p.set(mx + 1, y + 2, z, 'yellow_concrete')
            p.set(mx, y + 1, z, 'gray_concrete')
            p.set(mx + 1, y + 1, z, 'gray_concrete')
    for dy in range(3, 7):
        p.set(mx, y + dy, mz, 'iron_bars')
    hz = 24
    for dy in range(1, 22):
        p.set(mx, y + 2 - dy, hz, 'chain', axis='y', waterlogged='false')
    p.set(mx, y - 20, hz, 'iron_block')


def scaffold(p, frame):
    z = frame.z1 + 1
    for x in range(frame.x0, frame.x1 + 1):
        for y in range(1, frame.level(5)):
            if x % 3 == 0 and z + 1 < LOT:
                p.set(x, y, z + 1, 'oak_fence')
            if y % 4 == 0:
                p.slab(x, y, z, 'spruce_slab', 'top')
                p.slab(x, y, z + 1, 'spruce_slab', 'top')
    for y in range(4, frame.level(5), 4):
        for x in (frame.x0 + 2,):
            p.set(x, y, z, None)
            for dy in range(1, 4):
                p.set(x, y - 4 + dy, z, 'ladder', facing='south', waterlogged='false')


def hoarding(p):
    for x in range(0, LOT):
        for z in (0, LOT - 1):
            if 14 <= x <= 20 and z == LOT - 1:
                continue
            for y in (1, 2):
                p.set(x, y, z, 'white_concrete')
            p.slab(x, 3, z, 'smooth_quartz_slab')
    for z in range(1, LOT - 1):
        for x in (0, LOT - 1):
            for y in (1, 2):
                p.set(x, y, z, 'white_concrete')
            p.slab(x, 3, z, 'smooth_quartz_slab')
    for x in (14, 20):
        p.set(x, 1, LOT - 1, 'polished_andesite')
        p.set(x, 2, LOT - 1, 'polished_andesite')
    p.set(17, 1, LOT - 1, 'iron_bars')


def materials(p):
    for x, z, block in ((3, 3, 'oak_planks'), (3, 6, 'cobblestone'), (31, 32, 'bricks'), (7, 32, 'gravel')):
        for dx in range(2):
            for dz in range(2):
                for dy in range(1, 1 + p.R.randint(1, 3)):
                    p.set(x + dx, dy, z + dz, block if block != 'gravel' else 'coarse_dirt')
    for x in range(3, 12):
        p.set(x, 1, 30, 'andesite_wall' if x % 2 else 'stone_brick_wall')
    p.place('jerry_can', 10, 1, 3, 'south')
    p.place('oil_drum', 11, 1, 3, 'south')
    p.place('traffic_cone', 14, 1, 33, 'north')
    p.place('traffic_cone', 20, 1, 33, 'north')
    for _ in range(3):
        x, z = p.R.randint(2, 33), p.R.randint(31, 33)
        p.place('traffic_cone', x, 1, z, 'north')
    car(p, 'truck_cab', 25, 31, 'west')


def collapsed_tower():
    p = lot('collapsed_tower', 52, 9107)
    tiers = [Box(5, 5, 30, 30, 0, 12)]
    core = Core(14, 14)
    face = curtain('gray_stained_glass_pane', 'light_gray_concrete', 4)
    shell(p, tiers[0], face, 'light_gray_concrete', 'light_gray_concrete', lobby=curtain('glass_pane', 'light_gray_concrete', 3))
    stair_core(p, core, tiers[0], wall='gray_concrete', penthouse=False)
    floors(p, tiers, core, 'office')
    for x in range(LOT):
        for z in range(LOT):
            cut = 8 + int(34 * (1 - (x + z) / 70.0) + p.n(x, z, 5, 3) * 8 - 4)
            if x >= 20 and z >= 20:
                cut = min(cut, 4 + int(p.n(x, z, 3, 5) * 5))
            for y in range(max(cut, 1), 50):
                p.set(x, y, z, None)
            p.keep -= {(x, y, z) for y in range(max(cut, 1), 50)}
    p.spare = set()
    rubble_heap(p, 27, 27, 9.5, 9.5, 8, test=lambda x, z: True)
    rubble_heap(p, 22, 32, 7, 3.5, 4)
    rubble_heap(p, 32, 20, 3.5, 7, 4)
    for _ in range(6):
        x, z = p.R.randint(18, 34), p.R.randint(18, 34)
        top = max([y for y in range(1, 20) if p.get(x, y, z) is not None] or [0])
        for dy in range(1, p.R.randint(2, 4)):
            p.put(x, top + dy, z, 'iron_bars')
    for k in range(1, 9):
        y = tiers[0].level(k)
        for x in range(6, 30):
            for z in range(6, 30):
                if p.get(x, y, z) == 'light_gray_concrete' and p.n(x, z, 4, 30 + k) > 0.78:
                    p.set(x, y, z, None)
                    below = tiers[0].level(k - 1) + 1
                    if p.get(x, below, z) is None and p.chance(0.4):
                        pile(p, x, below, z)
    shatter(p, 0.75)
    interior_decay(p, 1, 1, 1, LOT - 2, 40, LOT - 2, moss=0.05, web=0.02)
    vines(p, 0.05, longest=12)
    car(p, 'sedan_burnt', 6, 33, 'east')
    car(p, 'city_bus_wrecked', 2, 3, 'south')
    tufts(p, 0.15)
    return p


def statue_square():
    p = Plot('city/plaza/statue_square', LOT, 24, LOT, 9201)
    pave(p, 0, 0, LOT - 1, LOT - 1, 'plaza')
    cx = cz = 17
    for x in range(LOT):
        for z in range(LOT):
            d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
            if 8.5 <= d < 9.5:
                p.set(x, 0, z, 'polished_andesite')
            elif 13.5 <= d < 15.5 and p.n(x, z, 3) < 0.85:
                ground(p, x, 0, z, 'grass_block' if p.n(x, z, 4, 2) > 0.2 else 'moss_block')
    fountain(p, cx, cz)
    for a in range(8):
        x = int(round(cx + 14.5 * math.cos(a * math.pi / 4 + 0.39)))
        z = int(round(cz + 14.5 * math.sin(a * math.pi / 4 + 0.39)))
        if p.chance(0.85):
            tree(p, x, z, p.R.randint(5, 7), leaves=p.R.choice(['oak_leaves', 'dark_oak_leaves', 'birch_leaves']), dead=p.chance(0.2))
    for f, (x, z) in (('south', (cx, cz - 11)), ('north', (cx, cz + 11)), ('east', (cx - 11, cz)), ('west', (cx + 11, cz))):
        lx, lz = STEP[CW[f]]
        for i in (-3, -2, 2, 3):
            p.place('metal_bench', x + lx * i, 1, z + lz * i, f)
    for x, z, f in ((cx - 7, cz - 7, 'south'), (cx + 7, cz - 7, 'west'), (cx - 7, cz + 7, 'east'), (cx + 7, cz + 7, 'north')):
        p.place('street_lamp', x, 1, z, f)
    checkpoint(p)
    for x, z in ((cx - 6, cz - 3), (cx + 6, cz + 3), (cx - 3, cz + 6), (cx + 3, cz - 6)):
        flowerbed(p, x, z)
    memorial(p, cx, cz + 6)
    kiosk(p, 3, 4)
    for x, z, color in ((cx - 2, cz - 7, 'blue_wool'), (cx + 2, cz - 7, 'white_wool')):
        for y in range(1, 9):
            p.set(x, y, z, 'iron_bars')
        for dx in (1, 2):
            p.set(x + dx, 8, z, color)
            if p.chance(0.7):
                p.set(x + dx, 7, z, color)
    p.place('bus_stop', 13, 1, 34, 'south')
    for x in range(4, 13):
        if p.chance(0.6):
            p.place('concrete_barrier' if x % 2 else 'traffic_cone', x, 1, 20, 'east')
    car(p, 'city_bus_wrecked', 30, 2, 'south')
    car(p, 'police_car', 2, 28, 'north')
    car(p, 'ambulance', 8, 30, 'east')
    for _ in range(6):
        x, z = p.R.randint(1, LOT - 2), p.R.randint(1, LOT - 2)
        if p.free(x, 1, z):
            p.mod(p.R.choice(CORPSES), x, 1, z, p.R.choice(HORIZ))
    for _ in range(8):
        x, z = p.R.randint(1, LOT - 2), p.R.randint(1, LOT - 2)
        if p.free(x, 1, z):
            p.blood(x, 1, z)
    p.scatter(1, 1, LOT - 2, LOT - 2, 1, ['scattered_papers'], 10)
    tufts(p, 0.45, flowers=True)
    return p


def flowerbed(p, x, z):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            ground(p, x + dx, 0, z + dz, 'grass_block')
            if (dx, dz) != (0, 0) and p.chance(0.75):
                p.set(x + dx, 1, z + dz, p.R.choice(['poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'short_grass']))
    p.set(x, 1, z, 'oak_leaves', persistent='true', distance='1', waterlogged='false')
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        p.slab(x + dx, 1, z + dz, 'stone_brick_slab')


def memorial(p, x, z):
    for dx in range(-1, 2):
        p.set(x + dx, 1, z, 'candle', candles=str(p.R.randint(1, 4)), lit='false', waterlogged='false')
        if p.chance(0.6):
            p.set(x + dx, 1, z + 1, p.R.choice(['poppy', 'azure_bluet', 'oxeye_daisy']))
            ground(p, x + dx, 0, z + 1, 'moss_block')


def kiosk(p, x0, z0):
    for x in range(x0, x0 + 3):
        for z in range(z0, z0 + 3):
            edge = x in (x0, x0 + 2) or z in (z0, z0 + 2)
            for y in (1, 2):
                if edge:
                    p.set(x, y, z, 'green_terracotta' if y == 1 else 'glass_pane')
            p.set(x, 3, z, 'green_terracotta')
            p.slab(x, 4, z, 'dark_oak_slab')
    p.set(x0 + 1, 1, z0 + 2, None)
    p.set(x0 + 1, 2, z0 + 2, None)
    p.place('newspaper_box', x0 + 3, 1, z0 + 1, 'east')
    p.place('scattered_papers', x0 + 1, 1, z0 + 1, 'north')


def fountain(p, cx, cz):
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
            if d <= 5.2:
                p.set(x, 0, z, 'stone_bricks')
                if d > 4.2:
                    p.set(x, 1, z, 'polished_andesite')
                    p.slab(x, 2, z, 'polished_andesite_slab')
                elif d > 2.2:
                    p.set(x, 1, z, 'water' if p.n(x, z, 2, 8) > 0.25 else 'moss_block')
                    if p.get(x, 1, z) == 'water':
                        p.set(x, 0, z, 'mossy_stone_bricks')
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            p.set(x, 1, z, 'polished_andesite')
            p.set(x, 2, z, 'chiseled_stone_bricks')
            p.slab(x, 3, z, 'polished_andesite_slab')
    p.set(cx, 3, cz, 'polished_andesite')
    p.mod('statue', cx, 4, cz, 'south')
    p.keep.add((cx, 4, cz))
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            if p.get(x, 1, z) == 'water':
                for dx, dz in STEP.values():
                    n = p.get(x + dx, 1, z + dz)
                    if n is None:
                        p.set(x + dx, 1, z + dz, 'stone_bricks')


def checkpoint(p):
    x0, z0 = 26, 22
    for x in range(x0, x0 + 9):
        for z in range(z0, z0 + 12):
            if p.get(x, 1, z) is None and (x in (x0, x0 + 8) or z in (z0, z0 + 11)) and not (z == z0 and 30 <= x <= 31):
                p.mod('sandbag', x, 1, z, 'north')
    for x in range(x0 + 2, x0 + 7):
        for y in range(1, 6):
            p.set(x, y, z0 + 4, 'gray_concrete')
    p.mod('banner_quarantine', x0 + 4, 1, z0 + 3, 'north')
    p.mod('banner_biohazard', x0 + 4, 1, z0 + 5, 'south')
    for x in (x0 + 2, x0 + 5):
        p.cot('military_cot', x, 1, z0 + 7, 'south')
        p.keep |= {(x, 1, z0 + 7), (x, 1, z0 + 8)}
    tent(p, x0 + 1, z0 + 6, x0 + 7, z0 + 10)
    p.place('ammo_crate', x0 + 6, 1, z0 + 9, 'west')
    p.place('radio_station', x0 + 1, 1, z0 + 9, 'east')
    p.chest(x0 + 6, 1, z0 + 7, 'west', CITY_LOOT)
    p.place('corpse_soldier', x0 + 3, 1, z0 + 2, 'west')
    car(p, 'military_truck', 22, 34, 'north')
    for x in range(20, 26, 2):
        p.place('concrete_barrier', x, 1, 20, 'north')


def tent(p, x0, z0, x1, z1, cloth='green_wool'):
    cz = (z0 + z1) // 2
    half = (z1 - z0) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            p.set(x, 1 + half - abs(z - cz), z, cloth)
            if x == x1:
                for y in range(1, 1 + half - abs(z - cz)):
                    p.set(x, y, z, cloth)


CORE = [glass_tower_blue, glass_tower_gray, office_tower, residential_tower, hotel_tower, construction_tower, collapsed_tower]
PLAZA = [statue_square]
