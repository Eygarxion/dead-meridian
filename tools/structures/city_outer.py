import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from city_lib import (HOUSE_LOOT, STORE_LOOT, Box, Plot, blast, car, dwelling, ground, hang, interior_decay, lamps, opening, parapet, partition,
                      pave, planter_tree, punched, rubble_heap, scatter_mess, scorch, shatter, shell, soot, storefront, tree, tufts, vines)
from city_full import playground, remains
from city_mid import checkout, shelves, tall_row

QUAD, FULL = 18, 36
STYLES = {
    'siding_white': dict(shutter='dark_oak_trapdoor', sill='smooth_stone_slab', wall='birch_planks', trim='white_concrete', roof='dark_oak_stairs', ridge='dark_oak_planks', floor='oak_planks',
                         door='oak_door', fence='birch_fence', floors=2),
    'siding_blue': dict(shutter='spruce_trapdoor', sill='smooth_quartz_slab', wall='cyan_terracotta', trim='white_concrete', roof='deepslate_tile_stairs', ridge='deepslate_tiles', floor='spruce_planks',
                        door='spruce_door', fence='spruce_fence', floors=2),
    'brick': dict(shutter='spruce_trapdoor', sill='stone_brick_slab', wall='bricks', trim='stone_bricks', roof='deepslate_tile_stairs', ridge='deepslate_tiles', floor='dark_oak_planks',
                  door='dark_oak_door', fence='stone_brick_wall', floors=2, chimney=True),
    'bungalow': dict(shutter='jungle_trapdoor', sill='cut_sandstone_slab', wall='smooth_sandstone', trim='cut_sandstone', roof='brick_stairs', ridge='bricks', floor='oak_planks', door='birch_door',
                     fence='birch_fence', floors=1),
    'two_story': dict(shutter='dark_oak_trapdoor', sill='spruce_slab', wall='spruce_planks', trim='stripped_spruce_log', roof='dark_oak_stairs', ridge='dark_oak_planks', floor='oak_planks',
                      door='spruce_door', fence='spruce_fence', floors=2, chimney=True),
}


def gable(p, box, stairs, ridge, wall):
    depth = box.z1 - box.z0 + 3
    half = depth // 2
    for i in range(half):
        y = box.top + i
        for x in range(box.x0 - 1, box.x1 + 2):
            p.stairs(x, y, box.z0 - 1 + i, 'south', block=stairs)
            p.stairs(x, y, box.z1 + 1 - i, 'north', block=stairs)
        for x in (box.x0, box.x1):
            for z in range(box.z0 + i, box.z1 - i + 1):
                p.set(x, y, z, wall)
    if depth % 2:
        for x in range(box.x0 - 1, box.x1 + 2):
            p.set(x, box.top + half, box.z0 - 1 + half, ridge)


def house(name, seed, style, damage=None):
    st = STYLES[style]
    p = Plot('city/outer/' + name, QUAD, 16, QUAD, seed)
    pave(p, 0, 0, QUAD - 1, QUAD - 1, 'grass')
    box = Box(3, 4, 13, 12, 0, st['floors'])
    trim = st['trim']
    props = {'axis': 'y'} if trim.endswith('_log') else {}
    shell(p, box, punched(st['wall'], 'glass_pane', corner=trim, bay=4), trim, st['floor'])
    if props:
        for x, z in ((box.x0, box.z0), (box.x0, box.z1), (box.x1, box.z0), (box.x1, box.z1)):
            for y in range(1, box.top):
                p.set(x, y, z, trim, **props)
    gable(p, box, st['roof'], st['ridge'], st['wall'])
    if st.get('chimney'):
        for y in range(1, box.top + 6):
            p.set(box.x1 - 2, y, box.z0, 'bricks')
    opening(p, 8, 1, box.z1, st['door'], 'south')
    porch(p, box, st)
    yard(p, box, st)
    interior(p, box, st)
    dress(p, box, st)
    if damage:
        damage(p, box)
    shatter(p, 0.5)
    interior_decay(p, box.x0, 1, box.z0, box.x1, box.top + 4, box.z1)
    vines(p, 0.06, longest=6)
    tufts(p, 0.55, flowers=True)
    return p


def dress(p, box, st):
    sides = {'north': (box.z0, -1), 'south': (box.z1, 1)}
    for y in range(1, box.top):
        for side, (z, dz) in sides.items():
            for x in range(box.x0 + 1, box.x1):
                if p.get(x, y, z) != 'glass_pane':
                    continue
                for sx in (x - 1, x + 1):
                    if p.get(sx, y, z) not in (None, 'glass_pane') and p.get(sx, y, z + dz) is None and p.get(sx + (1 if sx > x else -1), y, z) != 'glass_pane':
                        p.set(sx, y, z + dz, st['shutter'], facing=side, half='bottom', open='true', powered='false', waterlogged='false')
                if p.get(x, y - 1, z) not in (None, 'glass_pane') and p.get(x, y - 1, z + dz) is None and y - 1 >= 1:
                    p.set(x, y - 1, z + dz, st['sill'], type='top', waterlogged='false')
        for x, dx in ((box.x0, -1), (box.x1, 1)):
            for z in range(box.z0 + 1, box.z1):
                if p.get(x, y, z) != 'glass_pane':
                    continue
                side = 'west' if dx < 0 else 'east'
                for sz in (z - 1, z + 1):
                    if p.get(x, y, sz) not in (None, 'glass_pane') and p.get(x + dx, y, sz) is None and p.get(x, y, sz + (1 if sz > z else -1)) != 'glass_pane':
                        p.set(x + dx, y, sz, st['shutter'], facing=side, half='bottom', open='true', powered='false', waterlogged='false')
                if p.get(x, y - 1, z) not in (None, 'glass_pane') and p.get(x + dx, y - 1, z) is None and y - 1 >= 1:
                    p.set(x + dx, y - 1, z, st['sill'], type='top', waterlogged='false')
    cz = (box.z0 + box.z1) // 2
    for x in (box.x0, box.x1):
        y = box.top + 1
        if p.get(x, y, cz) == st['wall']:
            p.set(x, y, cz, 'glass_pane')
            if p.get(x, y + 1, cz) == st['wall']:
                p.set(x, y + 1, cz, 'glass_pane')
    for x in range(box.x0 - 1, box.x1 + 2):
        for z in (box.z0 - 1, box.z1 + 1):
            if p.get(x, 0, z) not in ('spruce_planks',) and p.chance(0.85):
                ground(p, x, 0, z, p.R.choice(['gravel', 'coarse_dirt', 'cobblestone']))
    for z in range(box.z0, box.z1 + 1):
        for x in (box.x0 - 1, box.x1 + 1):
            if p.chance(0.85):
                ground(p, x, 0, z, p.R.choice(['gravel', 'coarse_dirt', 'cobblestone']))
    if p.get(8, 3, box.z1 + 1) is None:
        p.set(8, 3, box.z1 + 1, 'lantern', hanging='true', waterlogged='false') if p.get(8, 4, box.z1 + 1) not in (None,) else None
    for x in (7, 8, 9):
        if p.get(x, 1, box.z1 + 3) is None:
            p.stairs(x, 0, box.z1 + 3, 'north', block='stone_brick_stairs')
    for x, z in ((box.x0, box.z1), (box.x1, box.z1)):
        for y in range(1, box.top):
            dz = 1
            if p.get(x, y, z + dz) is None and p.chance(0.5):
                p.set(x, y, z + dz, 'chain', axis='y', waterlogged='false')


def porch(p, box, st):
    z0, z1 = box.z1 + 1, box.z1 + 2
    for x in range(5, 12):
        for z in (z0, z1):
            p.set(x, 0, z, 'spruce_planks')
    for x in (5, 11):
        for y in (1, 2, 3):
            p.set(x, y, z1, st['fence'] if not st['fence'].endswith('_wall') else 'oak_fence')
    for x in range(5, 12):
        for z in (z0, z1):
            p.slab(x, 4, z, 'spruce_slab', 'bottom')
    for x in range(6, 11):
        if x != 8:
            p.set(x, 1, z1, 'oak_fence')
    p.place('wooden_chair', 6, 1, z0, 'south')


def yard(p, box, st):
    for z in range(box.z1 + 3, QUAD):
        ground(p, 8, 0, z, 'dirt_path' if p.chance(0.8) else 'coarse_dirt')
    for x in range(14, 17):
        for z in range(3, QUAD):
            ground(p, x, 0, z, 'gravel' if p.chance(0.7) else 'coarse_dirt')
    if p.chance(0.75):
        car(p, p.R.choice(['hatchback_overgrown', 'sedan_blue', 'hatchback_stripped', 'suv_black', 'offroad_tan', 'sedan_crashed']), 15, 6, 'south')
    fence = st['fence']
    for x in range(0, 14):
        if x not in (7, 8, 9) and p.chance(0.8):
            p.set(x, 1, QUAD - 1, fence)
    for z in range(0, QUAD - 1):
        if p.chance(0.7):
            p.set(0, 1, z, 'oak_fence')
    for x in range(0, QUAD):
        if p.chance(0.7):
            p.set(x, 1, 0, 'oak_fence')
    p.place('mailbox', 10, 1, QUAD - 2, 'south')
    pick = p.R.random()
    if pick < 0.35:
        tree(p, 2, 15, p.R.randint(4, 6), leaves=p.R.choice(['oak_leaves', 'birch_leaves']))
    elif pick < 0.6:
        planter_tree(p, 3, 15)
    shed = p.R.random()
    if shed < 0.4:
        for x in range(2, 5):
            for z in range(1, 3):
                for y in (1, 2):
                    p.set(x, y, z, 'spruce_planks' if x in (2, 4) or z == 1 else None)
                p.slab(x, 3, z, 'spruce_slab')
        p.chest(3, 1, 2, 'south', HOUSE_LOOT)
    elif shed < 0.7:
        swing(p, 9, 1)
    remains(p, 1, 13, 16, 16, corpses=1, blood=2, papers=1)


def swing(p, x, z):
    for dy in (1, 2, 3):
        p.set(x, dy, z, 'oak_fence')
        p.set(x + 3, dy, z, 'oak_fence')
    for dx in range(4):
        p.set(x + dx, 4, z, 'stripped_oak_log', axis='x')
    for dx in (1, 2):
        p.set(x + dx, 3, z, 'chain', axis='y', waterlogged='false')
        p.slab(x + dx, 2, z, 'oak_slab')


def interior(p, box, st):
    p.no_furniture |= {(x, z) for x in range(box.x0 + 1, box.x0 + 3) for z in range(box.z0 + 1, box.z1)}
    for k in range(box.floors):
        y = box.level(k)
        if k < box.floors - 1:
            for i in range(4):
                p.stairs(box.x0 + 1, y + 1 + i, box.z0 + 2 + i, 'south', block='spruce_stairs')
            for i in range(3):
                p.set(box.x0 + 1, y + 4, box.z0 + 2 + i, None)
        mid = 8 if k == 0 else 9
        for z in range(box.z0 + 1, box.z1):
            partition(p, mid, y + 1, z, 'white_concrete' if k else st['wall'])
        opening(p, mid, y + 1, box.z0 + 4 if k else box.z1 - 2, 'oak_door' if k else None, 'east')
        dwelling(p, box.x0 + 3, box.z0 + 1, mid - 1, box.z1 - 1, y + 1, bed=p.R.choice(['red_bed', 'blue_bed', 'yellow_bed']))
        dwelling(p, mid + 1, box.z0 + 1, box.x1 - 1, box.z1 - 1, y + 1, bed=p.R.choice(['white_bed', 'green_bed', 'pink_bed']))
        lamps(p, box, y, step=4, off=0.5)
    if box.floors == 1:
        return
    y = box.level(1) + 1
    p.place('toilet', box.x1 - 1, y, box.z0 + 1, 'west')
    p.place('bathtub', box.x1 - 1, y, box.z0 + 3, 'south')


def burn(p, box):
    scorch(p, lambda x, y, z: y >= 1, 0.8)
    soot(p, lambda x, y, z: y >= 1, 0.25)
    for x in range(box.x0 - 1, box.x1 + 2):
        for z in range(box.z0 - 1, box.z1 + 2):
            if p.n(x, z, 4, 13) > 0.45:
                for y in range(box.top, box.top + 8):
                    p.set(x, y, z, None)
    for x in range(box.x0 + 1, box.x1):
        for z in range(box.z0 + 1, box.z1):
            if p.n(x, z, 3, 17) > 0.6 and box.floors > 1:
                p.set(x, box.level(1), z, None)


def cave_in(p, box):
    blast(p, (box.x0 + box.x1) / 2 + 2, box.top + 1, (box.z0 + box.z1) / 2, 4.5, rubble=0.9, squash=1.4)
    rubble_heap(p, (box.x0 + box.x1) / 2 + 2, (box.z0 + box.z1) / 2, 3.5, 3, 3)
    blast(p, box.x1, 2, box.z1 - 2, 2.2)


def house_siding_white():
    return house('house_siding_white', 9501, 'siding_white')


def house_siding_blue():
    return house('house_siding_blue', 9502, 'siding_blue')


def house_brick():
    return house('house_brick', 9503, 'brick')


def house_bungalow():
    return house('house_bungalow', 9504, 'bungalow')


def house_two_story():
    return house('house_two_story', 9505, 'two_story')


def house_burned():
    return house('house_burned', 9506, 'two_story', burn)


def house_collapsed():
    return house('house_collapsed', 9507, 'siding_white', cave_in)


def vacant_lot():
    p = Plot('city/outer/vacant_lot', QUAD, 10, QUAD, 9508)
    pave(p, 0, 0, QUAD - 1, QUAD - 1, 'grass')
    pave(p, 4, 5, 13, 12, 'dirt')
    for x in range(4, 14):
        for z in (5, 12):
            if p.chance(0.7):
                p.set(x, 1, z, 'cobblestone' if p.chance(0.6) else 'mossy_cobblestone')
    tree(p, 14, 3, 5, dead=True)
    tree(p, 3, 14, 6, leaves='birch_leaves')
    car(p, 'hatchback_overgrown', 9, 7, 'east')
    for x in range(QUAD):
        if p.chance(0.55):
            p.set(x, 1, QUAD - 1, 'oak_fence')
    remains(p, 1, 1, 16, 16, corpses=1, blood=1, papers=2)
    tufts(p, 0.8, flowers=True)
    return p


def neighborhood_park():
    p = Plot('city/outer/neighborhood_park', FULL, 14, FULL, 9601)
    pave(p, 0, 0, FULL - 1, FULL - 1, 'grass')
    x0, z0, x1, z1 = 3, 4, 16, 27
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            line = x in (x0, x1) or z in (z0, z1) or z == (z0 + z1) // 2
            p.set(x, 0, z, 'white_concrete' if line else 'orange_terracotta' if p.chance(0.9) else 'brown_terracotta')
    p.mod('basketball_hoop', (x0 + x1) // 2, 1, z0 + 1, 'south')
    p.mod('basketball_hoop', (x0 + x1) // 2, 1, z1 - 1, 'north')
    for x in range(x0 - 1, x1 + 2):
        for z in (z0 - 1, z1 + 1):
            p.set(x, 1, z, 'iron_bars')
            p.set(x, 2, z, 'iron_bars')
    for z in range(z0, z1 + 1):
        for x in (x0 - 1, x1 + 1):
            if z != (z0 + z1) // 2:
                p.set(x, 1, z, 'iron_bars')
                p.set(x, 2, z, 'iron_bars')
    playground(p, 22, 5)
    for x, z in ((22, 22), (27, 22), (22, 27)):
        p.place('wooden_table', x, 1, z)
        p.place('wooden_bench', x, 1, z - 1, 'south')
        p.place('wooden_bench', x, 1, z + 1, 'north')
    for x, z in ((31, 4), (33, 15), (30, 30), (20, 32), (8, 32), (2, 31)):
        tree(p, x, z, p.R.randint(5, 7), leaves=p.R.choice(['oak_leaves', 'birch_leaves', 'dark_oak_leaves']), radius=2)
    for z in range(0, FULL):
        ground(p, 19, 0, z, 'dirt_path' if p.chance(0.8) else 'gravel')
    toilets(p, 26, 12)
    p.place('street_lamp', 18, 1, 10, 'east')
    p.place('street_lamp', 20, 1, 26, 'west')
    p.place('trash_bin', 18, 1, 18, 'east')
    remains(p, 1, 1, 34, 34, corpses=3, blood=3, papers=2)
    tufts(p, 0.5, flowers=True)
    return p


def toilets(p, x0, z0):
    box = Box(x0, z0, x0 + 5, z0 + 4, 0, 1)
    shell(p, box, punched('light_gray_concrete', 'iron_bars', bay=3), 'gray_concrete', 'smooth_stone')
    opening(p, x0 + 2, 1, z0 + 4)
    for x in (x0 + 1, x0 + 4):
        p.place('toilet', x, 1, z0 + 1, 'south')
    p.place('kitchen_sink', x0 + 1, 1, z0 + 3, 'east')
    interior_decay(p, x0, 1, z0, x0 + 5, 3, z0 + 4, moss=0.08, web=0.08)


def gas_station():
    p = Plot('city/outer/gas_station', FULL, 14, FULL, 9602)
    pave(p, 0, 0, FULL - 1, FULL - 1, 'asphalt')
    pave(p, 0, 0, FULL - 1, 1, 'sidewalk')
    pave(p, 0, 0, 1, FULL - 1, 'grass')
    store = Box(3, 3, 14, 13, 0, 1)
    shell(p, store, storefront('white_concrete', 'glass_pane', sides=('south', 'east')), 'red_concrete', 'smooth_stone', roof='gray_concrete')
    parapet(p, store, 'red_concrete', 1, 'smooth_stone_slab')
    hang(p, 'sign_market', 8, 3, 14, 'south', 'white_concrete')
    hang(p, 'poster_cola', 2, 1, 8, 'west', 'white_concrete')
    shelves(p, 5, 5, 11, 9, 1)
    tall_row(p, 'fridge', [(x, 4) for x in range(4, 14)], 1, 'south')
    checkout(p, 11, 11, 1, 3)
    scatter_mess(p, 4, 4, 13, 12, 1, papers=3, blood=3, corpses=1, chest=0.7, loot_table=STORE_LOOT)
    lamps(p, store, 0, step=5)
    canopy(p, 18, 8, 33, 27)
    for x, z in ((19, 30), (30, 33)):
        car(p, p.R.choice(['sedan_burnt', 'suv_black', 'taxi']), x, z, 'east')
    car(p, 'truck_cab', 24, 3, 'east')
    for x, z in ((4, 16), (5, 16), (4, 17)):
        p.place('oil_drum', x, 1, z, 'north')
    for x, z in ((9, 16), (10, 17)):
        p.place('jerry_can', x, 1, z, 'south')
    pylon(p, 33, 2)
    remains(p, 2, 2, 34, 34, corpses=3, blood=4, papers=3)
    shatter(p, 0.6)
    interior_decay(p, 3, 1, 3, 14, 4, 13)
    vines(p, 0.04)
    tufts(p, 0.5)
    return p


def canopy(p, x0, z0, x1, z1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            p.set(x, 6, z, 'red_concrete' if edge else 'white_concrete')
            if edge:
                p.slab(x, 7, z, 'smooth_stone_slab')
    for x in (x0 + 3, x1 - 3):
        for z in (z0 + 3, z1 - 3):
            for y in range(1, 6):
                p.set(x, y, z, 'white_concrete')
    for ix in (x0 + 5, x1 - 6):
        for z in range(z0 + 4, z1 - 3):
            for x in (ix, ix + 1):
                p.slab(x, 1, z, 'smooth_stone_slab')
        for pz in (z0 + 7, z1 - 7):
            for x in (ix, ix + 1):
                p.set(x, 1, pz, 'gray_concrete')
                p.set(x, 2, pz, 'white_concrete')
                p.set(x, 3, pz, 'black_stained_glass')
                p.set(x, 4, pz, 'red_concrete')
    car(p, 'sedan_crashed', x0 + 3, z0 + 9, 'south')
    car(p, 'hatchback_stripped', x1 - 2, z0 + 6, 'north')


def pylon(p, x, z):
    for y in range(1, 9):
        p.set(x, y, z, 'gray_concrete')
    for dx in range(-3, 1):
        for y in range(9, 13):
            p.set(x + dx, y, z, 'white_concrete' if dx in (-3, 0) or y in (9, 12) else 'black_concrete')
        p.set(x + dx, 12, z, 'red_concrete')


OUTER_QUAD = [house_siding_white, house_siding_blue, house_brick, house_bungalow, house_two_story, house_burned, vacant_lot, house_collapsed]
OUTER_FULL = [neighborhood_park, gas_station]
