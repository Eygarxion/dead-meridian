import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from city_lib import (CORPSES, STORE_LOOT, Box, Core, Plot, car, dwelling, hang, interior_decay, lamps, opening, parapet, partition, pave, pile,
                      planter_tree, punched, roof_moss, rubble_heap, scatter_mess, scorch, shatter, shell, soot, stair_core, storefront, tufts, vines)
from city_core import entrance
from kit import HORIZ, full

FULL, HALF = 36, 18


def awning(p, x0, x1, z, y, colors=('red_wool', 'white_wool')):
    for x in range(x0, x1 + 1):
        for dz in (1, 2):
            p.set(x, y, z + dz, colors[x % 2])


def fire_escape(p, box, x0, x1):
    z = box.z0 - 1
    for k in range(1, box.floors):
        y = box.level(k)
        for x in range(x0, x1 + 1):
            p.slab(x, y, z, 'smooth_stone_slab', 'top')
            p.set(x, y + 1, z - 1, 'iron_bars')
        p.set(x0 - 1, y + 1, z, 'iron_bars')
        for ly in range(box.level(k - 1) + 1, y + 2):
            p.set(x1 + 1, ly, z, 'ladder', facing='north', waterlogged='false')
        opening(p, x0 + 1, y + 1, box.z0)


def back_alley(p, box, width):
    pave(p, 0, 0, width - 1, box.z0 - 1, 'asphalt')
    p.place('dumpster', 1, 1, 1, 'south')
    for _ in range(3):
        p.item(p.R.choice(['black_wool', 'black_wool', 'gray_wool']), p.R.randint(4, width - 6), 1, 1)
    opening(p, width - 4, 1, box.z0, 'iron_door', 'north')


def shelves(p, x0, z0, x1, z1, y, every=3):
    for x in range(x0, x1 + 1, every):
        for z in range(z0, z1 + 1):
            if p.chance(0.88) and p.free(x, y, z) and p.get(x, y + 1, z) is None:
                p.tall('store_shelf', x, y, z, 'east' if (x - x0) % (every * 2) else 'west')
                p.keep |= {(x, y, z), (x, y + 1, z)}


def tall_row(p, name, cells, y, facing):
    for x, z in cells:
        if p.free(x, y, z) and p.get(x, y + 1, z) is None:
            p.tall(name, x, y, z, facing)
            p.keep |= {(x, y, z), (x, y + 1, z)}


def checkout(p, x0, z, y, length=4):
    for x in range(x0, x0 + length):
        p.place('kitchen_counter', x, y, z, 'south')
    p.mod('cash_register', x0 + 1, y + 1, z, 'south')


def shop_interior(p, box, z0, kind):
    y = 1
    x0, x1, z1 = box.x0 + 1, box.x1 - 1, box.z1 - 1
    if kind in ('pharmacy', 'market', 'hardware'):
        shelves(p, x0 + 3, z0 + 2, x1 - 2, z1 - 5, y)
        checkout(p, x0 + 1, z1 - 2, y)
    if kind == 'pharmacy':
        for z in range(z0, z1 - 3):
            p.place('filing_cabinet', x1, y, z, 'west')
        p.place('stretcher', x0, y, z0 + 1, 'east')
    elif kind == 'market':
        tall_row(p, 'fridge', [(x0, z) for z in range(z0 + 1, z0 + 7)], y, 'east')
        for _ in range(3):
            p.place('shopping_cart', p.R.randint(x0, x1), y, p.R.randint(z0, z1), p.R.choice(HORIZ))
    elif kind == 'hardware':
        for z in range(z0, z1 - 3, 2):
            p.item('barrel', x1, y, z)
        p.item('anvil', x0, y, z0 + 2)
        p.item('grindstone', x0, y, z0 + 4)
        for z in range(z0 + 1, z1 - 4, 3):
            for dy in (1, 2):
                p.put(x0 + 4, box.level(1) - dy, z, 'chain', axis='y', waterlogged='false')
    elif kind == 'diner':
        for z in range(z0 + 1, z1 - 1, 3):
            p.place('sofa', x0, y, z, 'east')
            p.place('wooden_table', x0 + 1, y, z)
            p.place('sofa', x0 + 2, y, z, 'west')
        for z in range(z0 + 1, z1 - 1):
            p.place('kitchen_counter', x1 - 3, y, z, 'west')
            if z % 2:
                p.place('stool', x1 - 4, y, z, 'east')
        for z in range(z0 + 1, z0 + 5):
            p.place('stove' if z % 2 else 'kitchen_sink', x1, y, z, 'west')
        tall_row(p, 'fridge', [(x1, z0 + 6)], y, 'west')
    scatter_mess(p, x0, z0, x1, z1, y, papers=3, blood=3, corpses=2, debris=2, chest=0.5, loot_table=STORE_LOOT)
    lamps(p, box, box.y0, step=5)


def upper_floors(p, box, z0):
    mid = (z0 + box.z1) // 2
    for k in range(1, box.floors):
        y = box.level(k) + 1
        for x in range(box.x0 + 1, box.x1):
            partition(p, x, y, mid, 'white_concrete')
        opening(p, (box.x0 + box.x1) // 2, y, mid, 'oak_door', 'south')
        dwelling(p, box.x0 + 1, z0, box.x1 - 1, mid - 1, y)
        dwelling(p, box.x0 + 1, mid + 1, box.x1 - 1, box.z1 - 1, y)
        lamps(p, box, box.level(k), step=6, off=0.4)


def roof_clutter(p, box):
    y = box.top + 1
    for _ in range(2):
        p.place('ac_unit', p.R.randint(box.x0 + 1, box.x1 - 1), y, p.R.randint(box.z0 + 1, box.z1 - 1), p.R.choice(HORIZ))
    roof_moss(p, box, 0.25)


def age(p, box, glass=0.55):
    shatter(p, glass)
    interior_decay(p, box.x0, 1, box.z0, box.x1, box.top, box.z1)
    vines(p, 0.05, longest=7)


def sidewalk_props(p, z, count=2):
    for _ in range(count):
        p.place(p.R.choice(['trash_bin', 'newspaper_box', 'fire_hydrant', 'mailbox']), p.R.randint(1, HALF - 2), 1, z, 'south')


def shops(name, seed, kind, sign, wall, frame, colors, floors=3):
    p = Plot('city/mid/' + name, HALF, floors * 4 + 6, FULL, seed)
    pave(p, 0, 0, HALF - 1, FULL - 1, 'sidewalk')
    box = Box(1, 3, 16, 32, 0, floors)
    shell(p, box, punched(wall, 'glass_pane', corner=frame, bay=4), frame, 'smooth_stone', lobby=storefront(frame, 'glass_pane'))
    core = Core(5, 5)
    stair_core(p, core, box, wall=wall, penthouse=False, lift=False)
    parapet(p, box, frame, 1, 'smooth_stone_slab')
    hang(p, sign, 8, 3, 33, 'south', frame)
    awning(p, 2, 15, 32, 4, colors)
    shop_interior(p, box, core.sz + 5, kind)
    upper_floors(p, box, core.sz + 5)
    back_alley(p, box, HALF)
    fire_escape(p, box, 9, 13)
    roof_clutter(p, box)
    sidewalk_props(p, 34)
    age(p, box)
    return p


def shops_pharmacy():
    return shops('shops_pharmacy', 9301, 'pharmacy', 'sign_pharmacy', 'bricks', 'stone_bricks', ('green_wool', 'white_wool'))


def shops_market():
    return shops('shops_market', 9302, 'market', 'sign_market', 'light_gray_concrete', 'gray_concrete', ('red_wool', 'white_wool'), floors=2)


def shops_diner():
    p = shops('shops_diner', 9303, 'diner', 'sign_diner', 'white_terracotta', 'light_blue_terracotta', ('light_blue_wool', 'white_wool'), floors=2)
    car(p, 'police_car', 4, 34, 'east')
    return p


def shops_hardware():
    return shops('shops_hardware', 9304, 'hardware', 'sign_hardware', 'terracotta', 'brown_terracotta', ('orange_wool', 'white_wool'))


def walkup(name, seed, wall, trim, floors):
    p = Plot('city/mid/' + name, HALF, floors * 4 + 8, FULL, seed)
    pave(p, 0, 0, HALF - 1, FULL - 1, 'sidewalk')
    box = Box(1, 3, 16, 30, 0, floors)
    shell(p, box, punched(wall, 'glass_pane', corner=trim, bay=4), trim, 'smooth_stone')
    core = Core(5, 5)
    stair_core(p, core, box, wall=wall, penthouse=True, lift=False)
    parapet(p, box, trim, 1, 'stone_brick_slab')
    entrance(p, box, trim, canopy='stone_brick_slab')
    mid = (core.sz + 5 + box.z1) // 2
    for k in range(box.floors):
        y = box.level(k) + 1
        for x in range(box.x0 + 1, box.x1):
            partition(p, x, y, mid, 'white_concrete')
        opening(p, 3, y, mid, 'spruce_door', 'south')
        dwelling(p, box.x0 + 1, core.sz + 5, box.x1 - 1, mid - 1, y)
        if k:
            dwelling(p, box.x0 + 1, mid + 1, box.x1 - 1, box.z1 - 1, y)
        lamps(p, box, box.level(k), step=6, off=0.45)
    back_alley(p, box, HALF)
    fire_escape(p, box, 9, 13)
    roof_clutter(p, box)
    for x in (2, 15):
        planter_tree(p, x, 33)
    age(p, box)
    return p


def apartments_brick():
    return walkup('apartments_brick', 9311, 'bricks', 'stone_bricks', 5)


def apartments_concrete():
    p = walkup('apartments_concrete', 9312, 'light_gray_concrete', 'gray_concrete', 4)
    hang(p, 'poster_insurance', 8, 9, 31, 'south', 'light_gray_concrete')
    return p


def burned_building():
    p = Plot('city/mid/burned_building', HALF, 20, FULL, 9313)
    pave(p, 0, 0, HALF - 1, FULL - 1, 'sidewalk')
    box = Box(1, 3, 16, 32, 0, 3)
    shell(p, box, punched('bricks', 'glass_pane', corner='stone_bricks'), 'stone_bricks', 'smooth_stone', lobby=storefront('stone_bricks', 'glass_pane'))
    core = Core(5, 5)
    stair_core(p, core, box, wall='bricks', penthouse=False, lift=False)
    upper_floors(p, box, core.sz + 5)
    shop_interior(p, box, core.sz + 5, 'diner')
    for x in range(HALF):
        for z in range(FULL):
            cut = max(box.top - 1 - int(p.n(x, z, 9, 4) ** 1.5 * 10), 3)
            for y in range(cut, box.top + 3):
                p.set(x, y, z, None)
                p.keep.discard((x, y, z))
    p.spare = set()
    for k in (1, 2):
        y = box.level(k)
        for x in range(2, 16):
            for z in range(4, 32):
                if p.n(x, z, 4, 11 + k) > 0.55 and (x, z) not in core.area(False):
                    p.set(x, y, z, None)
                    if p.chance(0.5) and p.get(x, 1, z) is None and full(p.get(x, 0, z)):
                        pile(p, x, 1, z)
    scorch(p, lambda x, y, z: y >= 1, 0.6)
    soot(p, lambda x, y, z: y >= 1, 0.18)
    rubble_heap(p, 9, 20, 5, 7, 3)
    shatter(p, 1.0)
    interior_decay(p, 1, 1, 1, HALF - 2, 14, FULL - 2, moss=0.04, web=0.03)
    car(p, 'sedan_burnt', 9, 34, 'east')
    back_alley(p, box, HALF)
    return p


def corner_store():
    p = Plot('city/mid/corner_store', HALF, 12, HALF, 9321)
    pave(p, 0, 0, HALF - 1, HALF - 1, 'sidewalk')
    box = Box(2, 2, 14, 13, 0, 1)
    shell(p, box, storefront('gray_concrete', 'glass_pane', sides=('south', 'east')), 'gray_concrete', 'smooth_stone')
    parapet(p, box, 'gray_concrete', 1, 'smooth_stone_slab')
    hang(p, p.R.choice(['sign_liquor', 'sign_market']), 8, 3, 14, 'south', 'gray_concrete')
    awning(p, 3, 13, 13, 4, ('green_wool', 'white_wool'))
    shelves(p, 4, 5, 12, 9, 1)
    tall_row(p, 'fridge', [(x, 3) for x in range(3, 14) if p.chance(0.6)], 1, 'south')
    checkout(p, 3, 11, 1, 2)
    tall_row(p, 'vending_machine', [(16, 15)], 1, 'west')
    p.place('newspaper_box', 1, 1, 15, 'south')
    p.place('trash_bin', 2, 1, 16, 'south')
    scatter_mess(p, 3, 3, 13, 12, 1, papers=2, blood=2, corpses=1, debris=2, chest=0.6, loot_table=STORE_LOOT)
    lamps(p, box, 0, step=5)
    age(p, box, glass=0.7)
    car(p, 'sedan_crashed', 16, 2, 'south')
    return p


def parasol(p, x, z, color):
    for y in (2, 3):
        p.set(x, y, z, 'oak_fence')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            p.set(x + dx, 4, z + dz, color if (dx, dz) == (0, 0) or p.chance(0.85) else None)


def cafe():
    p = Plot('city/mid/cafe', HALF, 12, HALF, 9322)
    pave(p, 0, 0, HALF - 1, HALF - 1, 'sidewalk')
    box = Box(2, 2, 15, 11, 0, 1)
    shell(p, box, storefront('dark_oak_planks', 'glass_pane'), 'dark_oak_planks', 'spruce_planks', roof='gray_concrete')
    parapet(p, box, 'dark_oak_planks', 1, 'dark_oak_slab')
    hang(p, 'sign_cafe', 8, 3, 12, 'south', 'dark_oak_planks')
    awning(p, 3, 14, 11, 4, ('brown_wool', 'white_wool'))
    for x in range(4, 14):
        p.place('kitchen_counter', x, 1, 4, 'south')
        if x % 3 == 0:
            p.place('stool', x, 1, 5, 'north')
    p.mod('cash_register', 5, 2, 4, 'south')
    for x in range(4, 14, 4):
        p.place('wooden_table', x, 1, 8)
        p.place('wooden_chair', x - 1, 1, 8, 'east')
        p.place('wooden_chair', x + 1, 1, 8, 'west')
    for x, color in ((3, 'red_wool'), (8, 'white_wool'), (13, 'red_wool')):
        p.place('wooden_table', x, 1, 15)
        p.place('wooden_chair', x - 1, 1, 15, 'east')
        if p.chance(0.7):
            p.place('wooden_chair', x + 1, 1, 15, 'west')
        if p.chance(0.7):
            parasol(p, x, 15, color)
    scatter_mess(p, 3, 3, 14, 10, 1, papers=2, blood=2, corpses=1, debris=2, chest=0.3)
    lamps(p, box, 0, step=5)
    age(p, box, glass=0.6)
    return p


def townhouse(name, seed, wall, trim, door):
    p = Plot('city/mid/' + name, HALF, 18, HALF, seed)
    pave(p, 0, 0, HALF - 1, HALF - 1, 'sidewalk')
    pave(p, 0, 0, HALF - 1, 2, 'grass')
    for x0, x1 in ((1, 8), (9, 16)):
        box = Box(x0, 3, x1, 13, 0, 3)
        shell(p, box, punched(wall, 'glass_pane', corner=trim, bay=3), trim, 'spruce_planks', roof='gray_concrete')
        parapet(p, box, trim, 1, 'stone_brick_slab')
        p.no_furniture |= {(x, z) for x in range(x0, x1 + 1) for z in (4, 5)}
        for k in range(box.floors):
            y = box.level(k)
            if k < box.floors - 1:
                lane = 4 + k % 2
                for i in range(4):
                    x = x0 + 2 + i if k % 2 == 0 else x0 + 5 - i
                    p.stairs(x, y + 1 + i, lane, 'east' if k % 2 == 0 else 'west', block='spruce_stairs')
                for i in range(3):
                    p.set(x0 + 2 + i if k % 2 == 0 else x0 + 5 - i, y + 4, lane, None)
            dwelling(p, x0 + 1, 6, x1 - 1, 12, y + 1, bed=p.R.choice(['red_bed', 'blue_bed', 'white_bed']))
            lamps(p, box, y, step=4, off=0.5)
        mid = (x0 + x1) // 2
        opening(p, mid, 1, 13, door, 'south')
        p.slab(mid, 4, 14, 'stone_brick_slab', 'top')
        for x in range(x0, x1 + 1):
            if x != mid and p.chance(0.75):
                p.set(x, 1, 17, 'iron_bars')
        if p.chance(0.6):
            planter_tree(p, x0 + 2, 15)
        p.place('trash_bin', x1 - 1, 1, 16, 'south')
    age(p, Box(1, 3, 16, 13, 0, 3))
    return p


def townhouse_brick():
    return townhouse('townhouse_brick', 9331, 'bricks', 'stone_bricks', 'dark_oak_door')


def townhouse_stone():
    return townhouse('townhouse_stone', 9332, 'stone_bricks', 'polished_andesite', 'spruce_door')


def rubble_lot():
    p = Plot('city/mid/rubble_lot', HALF, 10, HALF, 9341)
    pave(p, 0, 0, HALF - 1, HALF - 1, 'dirt')
    rubble_heap(p, 6, 7, 5, 4, 4)
    rubble_heap(p, 12, 11, 4, 4, 3)
    for x in range(1, 11):
        for y in range(1, 1 + int(p.n(x, 1, 3) * 6)):
            p.set(x, y, 1, 'bricks' if p.chance(0.8) else 'cracked_stone_bricks')
    for x in range(HALF):
        if p.chance(0.75) and p.get(x, 1, 17) is None:
            p.set(x, 1, 17, 'iron_bars')
    car(p, 'sedan_burnt', 14, 3, 'south')
    if p.free(4, 1, 14):
        p.mod(p.R.choice(CORPSES), 4, 1, 14, 'east')
    tufts(p, 0.5)
    vines(p, 0.15, longest=4)
    return p


MID_HALF = [shops_pharmacy, shops_market, shops_diner, shops_hardware, apartments_brick, apartments_concrete, burned_building]
MID_QUAD = [corner_store, cafe, townhouse_brick, townhouse_stone, rubble_lot]
