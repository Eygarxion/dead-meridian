import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))

import mcmesh
import nbt

CITY = os.path.join(mcmesh.ROOT, 'res/data/deadmeridian/structure/city')
OUT = os.environ.get('MENU_OUT', '/home/claude/menu/out')
G = 0
VEHICLES = {'sedan': (2, 2, 3), 'taxi': (2, 2, 3), 'police_car': (2, 2, 3), 'hatchback': (2, 2, 3), 'suv': (2, 2, 4),
            'offroad_tan': (2, 2, 4), 'offroad_flipped': (2, 2, 4), 'ambulance': (2, 3, 5), 'truck_cab': (3, 3, 4),
            'city_bus': (3, 3, 10), 'school_bus': (3, 3, 10)}
import footprints
FOOT = footprints.load()

rng = random.Random(21)
world = mcmesh.World()


def M(name, **props):
    return 'minecraft:' + name, {k: str(v) for k, v in props.items()}


def D(name, **props):
    return 'deadmeridian:' + name, {k: str(v) for k, v in props.items()}


def put(x, y, z, block):
    world.set(x, y, z, block[0], block[1])


def template(name):
    return nbt.plain(nbt.load(os.path.join(CITY, name + '.nbt')))


def lot(name, x, z, rotation=0):
    mcmesh.stamp(world, template(name), x, G, z, rotation)


def asphalt(worn=False):
    r = rng.random()
    if r < 0.05:
        return M('black_concrete')
    if r < (0.12 if worn else 0.09):
        return M('andesite')
    if r < (0.145 if worn else 0.105):
        return M('cobblestone')
    if worn and r < 0.17:
        return M('moss_block')
    return M('gray_concrete')


def sidewalk():
    r = rng.random()
    if r < 0.05:
        return M('moss_block')
    if r < 0.3:
        return M(['stone', 'andesite', 'stone_bricks', 'cracked_stone_bricks'][int(r * 1000) % 4])
    return M('smooth_stone')


def cover(x, z, block):
    put(x, G - 1, z, M('dirt'))
    put(x, G, z, block)
    if block[0] in ('minecraft:moss_block', 'minecraft:grass_block') and rng.random() < 0.35:
        put(x, G + 1, z, M('short_grass'))


def avenue(x0, z0, length, along_z=True):
    for v in range(length):
        for u in range(13):
            if u <= 1 or u >= 11:
                top = M('polished_andesite') if u in (1, 11) else sidewalk()
            elif u == 6 and v % 6 < 3:
                top = M('yellow_concrete') if rng.random() > 0.22 else asphalt()
            else:
                top = asphalt()
            x, z = (x0 + u, z0 + v) if along_z else (x0 + v, z0 + u)
            cover(x, z, top)


def node(x0, z0):
    for i in range(13):
        for j in range(13):
            inside = 2 <= i <= 10 or 2 <= j <= 10
            corner = not (2 <= i <= 10) and not (2 <= j <= 10)
            if corner:
                top = sidewalk()
            elif (i in (2, 10) or j in (2, 10)) and (i + j) % 2 == 0 and inside and not (2 <= i <= 10 and 2 <= j <= 10 and i not in (2, 10) and j not in (2, 10)):
                top = M('white_concrete') if rng.random() > 0.25 else asphalt()
            else:
                top = asphalt()
            cover(x0 + i, z0 + j, top)


def cell(origin, facing, dx, dy, dz):
    x, y, z = origin
    if facing == 'east':
        return x - dz, y + dy, z + dx
    if facing == 'south':
        return x - dx, y + dy, z - dz
    if facing == 'west':
        return x + dz, y + dy, z - dx
    return x + dx, y + dy, z + dz


def vehicle(block, kind, x, z, facing):
    w, h, l = VEHICLES[kind]
    origin = (x, G + 1, z)
    for i in range(w * h * l):
        dx = i % w - (w - 1) // 2
        dy = i // w % h
        dz = i // (w * h)
        px, py, pz = cell(origin, facing, dx, dy, dz)
        put(px, py, pz, D(block, facing=facing, part=i))


def decor(block, x, z, facing='north', y=1):
    name = 'deadmeridian:' + block
    cells = FOOT.get(name)
    if not cells:
        put(x, G + y, z, D(block, facing=facing))
        return
    for part, (dx, dy, dz) in cells.items():
        px, py, pz = cell((x, G + y, z), facing, dx, dy, dz)
        put(px, py, pz, D(block, facing=facing, part=part))


def blast(cx, cy, cz, radius, seed=0):
    r = random.Random(seed)
    fallen = 0
    for (x, y, z) in list(world.blocks):
        d = ((x - cx) ** 2 + ((y - cy) * 1.15) ** 2 + (z - cz) ** 2) ** 0.5
        if d > radius + 1.5 or y <= G:
            continue
        edge = d - radius + r.uniform(-1.4, 1.4)
        if edge < 0:
            world.blocks.pop((x, y, z), None)
            fallen += 1
        elif edge < 1.2:
            name, props = world.blocks[(x, y, z)]
            swap = {'minecraft:stone_bricks': 'minecraft:cracked_stone_bricks', 'minecraft:bricks': 'minecraft:cracked_stone_bricks',
                    'minecraft:light_gray_concrete': 'minecraft:andesite', 'minecraft:white_concrete': 'minecraft:light_gray_concrete',
                    'minecraft:smooth_stone': 'minecraft:cobblestone', 'minecraft:polished_andesite': 'minecraft:andesite'}.get(name)
            if swap and r.random() < 0.5:
                world.blocks[(x, y, z)] = (swap, {})
            if 'glass' in name or name.startswith('deadmeridian:'):
                world.blocks.pop((x, y, z), None)
    return fallen


def pile(cx, cz, radius, height, seed=0, keep=None):
    r = random.Random(seed)
    pool = ['cobblestone', 'andesite', 'light_gray_concrete', 'gravel', 'cobbled_deepslate', 'stone_bricks', 'cracked_stone_bricks', 'bricks',
            'cracked_stone_bricks', 'stone']
    slabs = {'cobblestone': 'cobblestone_slab', 'andesite': 'andesite_slab', 'stone_bricks': 'stone_brick_slab',
             'cobbled_deepslate': 'cobbled_deepslate_slab', 'stone': 'stone_slab'}
    for x in range(int(cx - radius) - 1, int(cx + radius) + 2):
        for z in range(int(cz - radius) - 1, int(cz + radius) + 2):
            if keep and not keep(x, z):
                continue
            d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5 / radius
            h = height * max(0.0, 1 - d ** 1.3) + r.uniform(-0.6, 0.7)
            top = int(round(h))
            for y in range(1, top + 1):
                if world.get(x, G + y, z) is None or world.get(x, G + y, z)[0].startswith('deadmeridian:'):
                    name = r.choice(pool)
                    if y == top and name in slabs and r.random() < 0.5:
                        put(x, G + y, z, M(slabs[name], type='bottom', waterlogged='false'))
                    else:
                        put(x, G + y, z, M(name))


def rubble(x0, z0, x1, z1, amount, high=2):
    pool = ['cobblestone', 'andesite', 'light_gray_concrete', 'gravel', 'polished_deepslate', 'cobbled_deepslate', 'stone_bricks',
            'cracked_stone_bricks', 'bricks']
    for _ in range(amount):
        x = rng.randint(x0, x1)
        z = rng.randint(z0, z1)
        h = 1 if rng.random() < 0.7 else rng.randint(1, high)
        for y in range(1, h + 1):
            if world.get(x, G + y, z) is None:
                name = rng.choice(pool)
                if y == h and rng.random() < 0.45:
                    slab = {'cobblestone': 'cobblestone_slab', 'andesite': 'andesite_slab', 'stone_bricks': 'stone_brick_slab',
                            'cobbled_deepslate': 'cobbled_deepslate_slab'}.get(name)
                    if slab:
                        put(x, G + y, z, M(slab, type='bottom', waterlogged='false'))
                        continue
                put(x, G + y, z, M(name))


def tree(x, z, height):
    put(x, G, z, M('dirt'))
    for y in range(1, height + 1):
        put(x, G + y, z, M('oak_log', axis='y'))
    for dy in range(-2, 2):
        r = 2 if dy < 0 else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) == r and abs(dz) == r and rng.random() < 0.6:
                    continue
                if (dx or dz or dy >= 0) and world.get(x + dx, G + height + dy + 1, z + dz) is None and rng.random() < 0.8:
                    put(x + dx, G + height + dy + 1, z + dz, M('oak_leaves', persistent='true', distance='1', waterlogged='false'))


def build():
    for z0 in (0, 49, 98, 147):
        avenue(0, z0, 36)
        avenue(-36, z0 - 13, 36, False)
        avenue(13, z0 - 13, 36, False)
        avenue(-85, z0 - 13, 36, False)
        avenue(62, z0 - 13, 36, False)
        node(0, z0 - 13)
        for x0 in (-49, 49):
            avenue(x0, z0, 36)
            node(x0, z0 - 13)
    avenue(0, -49, 36)

    lot('core/collapsed_tower', -36, 0, 1)
    lot('core/gutted_tower', -36, 49, 1)
    lot('core/insurance_tower', -36, 98, 0)
    lot('core/finance_tower', -36, 147, 0)

    lot('mid/brick_apartments', 13, 0, 0)
    lot('mid/burned_building', 13, 49, 0)
    lot('mid/shops_diner', 31, 49, 0)
    lot('core/media_tower', 13, 98, 0)
    lot('core/civic_tower', 13, 147, 0)

    lot('mid/concrete_apartments', 62, 0, 0)
    lot('core/construction_tower', 62, 49, 0)
    lot('core/finance_tower', 62, 98, 2)
    lot('mid/plaster_apartments', -85, 0, 0)
    lot('core/media_tower', -85, 49, 2)
    lot('core/civic_tower', -85, 98, 1)

    for x in range(13, 16):
        for z in range(0, 4):
            for y in range(1, 4):
                world.set(x, G + y, z, 'minecraft:air')
    vehicle('sedan_burnt', 'sedan', 8, 9, 'south')
    vehicle('taxi', 'sedan', 3, 24, 'north')
    vehicle('police_car', 'sedan', 9, 27, 'east')
    vehicle('city_bus_wrecked', 'city_bus', 2, 43, 'west')
    vehicle('suv_black_burnt', 'suv', 3, 56, 'north')
    vehicle('sedan_crashed', 'sedan', 9, 60, 'west')
    vehicle('ambulance', 'ambulance', 4, 74, 'north')
    vehicle('truck_cab', 'truck_cab', 8, 84, 'south')
    vehicle('sedan_blue', 'sedan', 3, 96, 'north')
    vehicle('suv_black', 'suv', 9, 106, 'south')
    vehicle('military_jeep', 'offroad_tan', 4, 35, 'east')

    for x in (2, 3, 4, 8, 9, 10):
        decor('concrete_barrier', x, 31, 'south')
    for x, z in ((5, 30), (6, 30), (7, 30), (5, 31), (7, 31), (10, 30), (2, 30)):
        decor('sandbag', x, z, 'south')
    decor('sandbag', 6, 30, 'south', 2)
    decor('barbed_wire', 1, 31, 'south')
    decor('barbed_wire', 11, 31, 'south')
    decor('portable_floodlight', 10, 29, 'north')
    decor('hazard_barrel', 3, 29, 'north')
    decor('hazard_barrel', 4, 29, 'east')
    decor('stop_sign', 1, 28, 'north')
    decor('corpse_soldier', 6, 28, 'east')

    for z in (8, 57, 106):
        decor('street_lamp', 0, z, 'east')
        decor('street_lamp', 12, z + 18, 'west')
    decor('fire_hydrant', 0, 3, 'east')
    decor('trash_bin', 12, 15, 'west')
    decor('dumpster', 13, 12, 'west')
    decor('mailbox', 12, 10, 'west')
    decor('newspaper_box', 11, 19, 'west')
    decor('shopping_cart', 1, 17, 'south')
    decor('traffic_cone', 5, 14, 'north')
    decor('traffic_cone', 7, 20, 'east')
    decor('traffic_cone', 4, 12, 'north')
    decor('duffel_bag', 12, 7, 'north')
    decor('corpse_sitting', 14, 9, 'west')
    decor('poster_evacuate', 14, 14, 'west', 2)
    decor('banner_quarantine', 14, 23, 'west', 4)
    decor('blood_writing_run', 14, 8, 'west', 2)

    litter = ['scattered_papers', 'scattered_papers', 'debris', 'debris', 'broken_glass', 'dead_leaves', 'dead_leaves', 'blood_splatter',
              'shell_casings', 'scattered_papers']
    for _ in range(70):
        x = rng.randint(0, 14)
        z = rng.randint(2, 60)
        if 6 <= x <= 11 and 11 <= z <= 18 and False:
            continue
        if world.get(x, G + 1, z) is None and world.get(x, G, z) is not None:
            decor(rng.choice(litter), x, z, rng.choice(['north', 'east', 'south', 'west']))
    for x, z in ((6, 16), (7, 17), (5, 19), (6, 21), (8, 23)):
        if world.get(x, G + 1, z) is None:
            decor('blood_pool', x, z, 'north')
    for x in range(15, 20):
        if world.get(x - 1, G + 1, 6 + (x % 3) * 5) is None:
            decor('broken_glass', 13, 6 + (x % 3) * 5, 'north')

    blast(-1, 16, 18, 7.5, 1)
    blast(-2, 6, 30, 5.0, 2)
    blast(14, 22, 30, 6.0, 3)
    blast(15, 30, 12, 5.0, 4)
    blast(13, 14, 66, 7.0, 5)
    blast(-1, 30, 70, 9.0, 6)
    pile(-1, 20, 4.5, 3.2, 1, lambda x, z: x <= 2)
    pile(-1, 31, 3.5, 2.6, 2, lambda x, z: x <= 1)
    pile(13, 31, 3.0, 2.2, 3, lambda x, z: 11 <= x <= 14)
    pile(1, 68, 6.0, 4.0, 4, lambda x, z: x <= 5)
    pile(12, 66, 4.0, 3.0, 5, lambda x, z: 9 <= x <= 14)
    rubble(0, 14, 3, 36, 30, 1)
    rubble(9, 28, 14, 36, 14, 1)
    rubble(0, 60, 12, 84, 60, 2)

    tree(0, 39, 5)
    return world


def export():
    build()
    atlas = mcmesh.Atlas()
    verts, raw, colors = world.mesh(atlas, lambda p: p[2] > -30)
    sheet = atlas.pack()
    sheet.save(os.path.join(OUT, 'atlas.png'))
    uv = np.zeros((len(raw), 4, 2), dtype=np.float32)
    for i, (tex, uvs) in enumerate(raw):
        for j, (u, v) in enumerate(uvs):
            uv[i, j] = atlas.map(tex, u, v)
    np.savez(os.path.join(OUT, 'city.npz'), verts=np.array(verts, dtype=np.float32), uv=uv, colors=np.array(colors, dtype=np.float32))
    print('quads', len(verts), 'atlas', sheet.size, 'textures', len(atlas.images))


if __name__ == '__main__':
    export()
