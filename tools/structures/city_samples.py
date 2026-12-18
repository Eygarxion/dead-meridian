import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from arch import Grid, Site, furnish, ruin
from city_lib import PLANTS, car, hang, pave, perimeter, planter_tree, roof_moss
from kit import HORIZ, full

FRAME = 'light_gray_concrete'


def core(g, off, lifts=True, door='west'):
    a = off
    g.fill(a + 1, 0, a + 10, 5, '_').v(a, 0, 6).v(a + 11, 0, 6).h(6, a, a + 11)
    if door == 'west':
        g.put('O', (a, 2), (a, 3))
    else:
        g.put('O', (a + 11, 2), (a + 11, 3))
    if lifts:
        g.fill(a, 7, a + 11, 10, '#').fill(a + 1, 7, a + 3, 9, '_').fill(a + 5, 7, a + 7, 9, '_').put('A', (a + 2, 10), (a + 6, 10))
    return g


def restroom(g, c, wide=8):
    for k in range(0, 6 if wide == 8 else 4, 2):
        g.put('t', (c + k, 0), (c + k, 1)).put('D', (c + k, 2)).v(c + k + 1, 0, 2)
    g.fill(c + (6 if wide == 8 else 4), 0, c + wide - 1, 2, 'w').fill(c, 3, c + wide - 1, 4 if wide == 8 else 3, 'w')
    r = 5 if wide == 8 else 4
    g.h(r, c, c + wide - 1).put('D', (c + wide - 2, r))
    return g


def body(kind):
    g = Grid(28, 28, 'o')
    core(g, 8)
    restroom(g, 20)
    g.fill(8, 11, 19, 12, 'c')
    if kind == 'trading':
        g.fill(0, 0, 7, 10, 'l')
    elif kind == 'departments':
        g.fill(5, 0, 7, 10, 'c').fill(0, 0, 3, 10, 'm').v(4, 0, 10).put('D', (4, 6))
        g.h(20, 0, 27, '+').put('D', (3, 20), (10, 20), (17, 20), (24, 20))
        for c in (6, 13, 20):
            g.v(c, 20, 27)
        g.fill(0, 21, 5, 27, 'p').fill(7, 21, 12, 27, 'p').fill(14, 21, 19, 27, 'p').fill(21, 21, 27, 27, 'e')
    elif kind == 'archive':
        g.fill(5, 0, 7, 10, 'c').fill(0, 0, 3, 10, 'v').v(4, 0, 10).put('D', (4, 8))
        g.h(18, 0, 27).put('D', (6, 18), (21, 18)).fill(0, 19, 27, 27, 'a')
    elif kind == 'conference':
        g.fill(0, 0, 7, 10, 'l').fill(0, 11, 27, 12, 'c')
        g.h(13, 0, 16).v(16, 13, 27).put('D', (8, 13), (16, 20)).fill(0, 14, 15, 27, 'm').fill(17, 13, 27, 27, 'k')
    elif kind == 'islands':
        g.fill(0, 0, 7, 10, 'l')
        g.h(21, 0, 6, '+').v(6, 21, 27, '+').put('D', (6, 24)).fill(0, 22, 5, 27, 'm')
        g.h(21, 21, 27, '+').v(21, 21, 27, '+').put('D', (21, 24)).fill(22, 22, 27, 27, 'm')
    elif kind == 'directors':
        g.fill(5, 0, 7, 10, 'c').fill(0, 0, 3, 10, 'm').v(4, 0, 10).put('D', (4, 4))
        g.v(7, 12, 27).put('D', (7, 15), (7, 20), (7, 25))
        for r in (12, 18, 23):
            g.h(r, 0, 7)
        g.fill(0, 13, 6, 17, 'p').fill(0, 19, 6, 22, 'p').fill(0, 24, 6, 27, 'p')
        g.h(20, 14, 27).v(14, 20, 27).put('D', (18, 20)).fill(15, 21, 27, 27, 'e')
    elif kind == 'wellness':
        g.fill(5, 0, 7, 10, 'c').fill(0, 0, 3, 10, 's').v(4, 0, 10).put('D', (4, 7))
        g.fill(0, 11, 27, 18, 'l').fill(11, 19, 27, 27, 'k')
        g.h(19, 0, 10).v(10, 19, 27).put('D', (5, 19)).fill(0, 20, 9, 27, 's')
    return g


def crown(kind):
    g = Grid(22, 22, 'c')
    core(g, 5, lifts=False)
    if kind != 'roof':
        restroom(g, 17, wide=5)
    if kind == 'executive':
        g.fill(0, 7, 21, 12, 'o').fill(0, 0, 4, 12, 'c')
        g.h(13, 0, 21, '+').put('D', (3, 13), (11, 13), (18, 13)).v(7, 13, 21).v(14, 13, 21)
        g.fill(0, 14, 6, 21, 'e').fill(8, 14, 13, 21, 'e').fill(15, 14, 21, 21, 'e')
    elif kind == 'board':
        g.fill(0, 7, 21, 10, 'l')
        g.h(11, 0, 21).put('D', (6, 11), (15, 11)).fill(0, 12, 21, 21, 'm')
    elif kind == 'roof':
        g.fill(0, 0, 21, 21, 'R')
        core(g, 5, lifts=False)
        g.fill(5, 7, 16, 13, '#').fill(6, 7, 15, 12, 'x').put('D', (10, 13))
    return g


def roof_plan(w, off):
    g = Grid(w, w, 'R')
    core(g, off, lifts=False)
    g.fill(off, 7, off + 11, 13, '#').fill(off + 1, 7, off + 10, 12, 'x').put('D', (off + 5, 13))
    return g


def tower(name, seed, stepped, plans, crowns, frame, glass, band, style, bursts, shatter_rate, lobby_wall='polished_andesite'):
    p = Site('city/core/' + name, 36, 16 + 12 + 6 * len(plans) + 6 * len(crowns) + (0 if 'conference' not in plans else 2), 36, seed)
    pave(p, 0, 0, 35, 35, 'sidewalk')
    podium, mid, top = (1, 2, 34, 34), (3, 2, 32, 31), (6, 2, 29, 25)
    heights = [12] + [8 if k == 'conference' else 6 for k in plans] + [6] * len(crowns)
    levels = []
    y = 0
    for h in heights:
        levels.append((y, h))
        y += h
    roof = y
    body_top = levels[len(plans)][0] + levels[len(plans)][1]
    ground = Grid(32, 31, 'r')
    core(ground, 10)
    ground.fill(0, 0, 5, 9, 's').v(6, 0, 10).h(10, 0, 6).put('D', (6, 5)).fill(7, 0, 9, 10, 'c').fill(22, 0, 31, 10, 'k')
    p.storey(0, 6, 2, 3, ground, wall=lobby_wall, floor='polished_diorite', door='dark_oak_door', floors={'s': 'gray_concrete', 'k': 'smooth_quartz'})
    for x in range(1, 35):
        for z in range(2, 35):
            p.set(x, 12, z, frame)
    mezz = Grid(32, 31, '_')
    mezz.fill(0, 0, 31, 12, 'c').h(13, 0, 31, '=')
    core(mezz, 10, door='east')
    mezz.fill(0, 0, 9, 10, 'a').fill(22, 0, 31, 10, 'm').put('#', (10, 2), (10, 3))
    p.storey(6, 6, 2, 3, mezz, wall=lobby_wall, floor='smooth_stone', rail='glass_pane')
    looks = {'trading': ('white_concrete', 'gray_concrete'), 'departments': ('white_concrete', 'light_gray_concrete'), 'archive': ('gray_concrete', 'stone_bricks'),
             'conference': ('white_terracotta', 'spruce_planks'), 'islands': ('white_concrete', 'cyan_terracotta'), 'directors': ('white_terracotta', 'dark_oak_planks'),
             'wellness': ('white_concrete', 'birch_planks')}
    for (y, h), kind in zip(levels[1:], plans):
        wall, floor = looks[kind]
        p.storey(y, h, 4, 3, body(kind), wall=wall, floor=floor, door='birch_door', floors={'w': 'white_concrete', 't': 'white_concrete', 'c': 'polished_andesite'})
    if stepped:
        for x in range(3, 33):
            for z in range(2, 32):
                p.set(x, body_top, z, frame)
        for (y, h), kind in zip(levels[1 + len(plans):], crowns):
            p.storey(y, h, 7, 3, crown(kind), wall='dark_oak_planks' if kind == 'executive' else 'white_terracotta', floor='dark_oak_planks', door='dark_oak_door',
                     floors={'w': 'white_concrete', 't': 'white_concrete', 'c': 'polished_andesite', 'm': 'polished_blackstone'})
        p.storey(roof, 4, 7, 3, roof_plan(22, 5), wall=frame, floor='smooth_stone', door='spruce_door')
        last = top
    else:
        p.storey(roof, 4, 4, 3, roof_plan(28, 8), wall=frame, floor='smooth_stone', door='spruce_door')
        last = mid
    p.skin(podium, 0, 12, lobby_wall, 'glass_pane', lobby_wall, style='curtain', solid='s')
    for y, h in levels[1:1 + len(plans)]:
        p.skin(mid, y, h, frame, glass, band, style=style, solid='v')
    for y, h in levels[1 + len(plans):]:
        p.skin(top, y, h, frame, 'gray_stained_glass_pane', band, style='curtain')
    rims = [(podium, 12), (last, roof)] + ([(mid, body_top)] if stepped else [])
    for box, y in rims:
        for cells in perimeter(*box).values():
            for x, z in cells:
                p.set(x, y, z, band)
                if p.get(x, y + 1, z) is None:
                    p.set(x, y + 1, z, frame)
    p.ustair(13, 3, levels, 3, 10)
    for x in range(12, 24):
        for dy in range(1, 4):
            p.set(x, roof + dy, 2, frame)
        for z in range(2, 17):
            p.set(x, roof + 4, z, frame)
    for x in (15, 16, 17, 19, 20, 21):
        for z in (10, 11, 12):
            p.set(x, 0, z, 'smooth_stone')
            p.set(x, 12, z, None)
            if not stepped:
                p.set(x, roof, z, frame)
    stops = [levels[k] for k in (2, min(5, len(plans)))]
    for x, (y, h) in zip((16, 20), stops):
        for cx in (x - 1, x, x + 1):
            for cz in (10, 11, 12):
                p.set(cx, y, cz, 'polished_andesite')
                p.set(cx, y + 4, cz, 'smooth_stone')
        p.set(x, y + 1, 13, None)
        p.set(x, y + 2, 13, None)
    for x in range(16, 20):
        for dy in range(1, 5):
            p.set(x, dy, 34, None)
    for x in range(15, 21):
        p.slab(x, 5, 35, 'smooth_stone_slab', 'top')
    for x in range(14, 22):
        p.set(x, 1, 25, lobby_wall)
        p.keep.add((x, 1, 25))
        p.no_furniture.add((x, 25))
    lobby = next(r for r in p.rooms if r.kind == 'r')
    for x in (15, 18, 20):
        p.mod('computer_monitor', x, 2, 25, 'north', lit='false')
        if p.fits(lobby, [(x, 24)]):
            p.item(lobby, 'office_chair', x, 24, 'south')
    for x in (17, 18):
        p.set(x, 13, 31, None)
        p.set(x, 14, 31, None)
        if stepped:
            p.set(x, body_top + 1, 25, None)
            p.set(x, body_top + 2, 25, None)
    for room in p.rooms:
        if room.kind == 'r':
            p.wall_run(room, ['sofa', 'sofa', None, PLANTS[0], None, None, 'armchair', None, None, None, 'vending_machine', None, None, None], rate=0.8)
            p.mess(room, papers=6, blood=3, bodies=1)
            for x in range(6, 31, 6):
                for z in range(20, 33, 6):
                    p.lamp(x, 11, z, flicker=p.chance(0.3))
        elif room.kind != 'R':
            furnish(p, room)
    for x, z in ((9, 14), (26, 14), (11, 14), (24, 14)):
        if p.mount(p.R.choice(['poster_evacuate', 'poster_helcar', 'poster_insurance']), x, 2, z, 'south'):
            break
    for dy in range(1, 9):
        p.set(last[2] - 2, roof + dy, 4, 'andesite_wall')
    boxes = [(3, 2, 32, 31, 12, body_top)] + ([(6, 2, 29, 25, body_top, roof)] if stepped else [])
    ruin(p, roof, boxes, bursts, glass=shatter_rate)
    roof_moss(p, type('B', (), {'top': roof, 'x0': last[0], 'z0': last[1], 'x1': last[2], 'z1': last[3]})(), 0.2)
    p.entry = (17, 1, 35)
    return p


TOWERS = {
    'finance_tower': dict(seed=70101, stepped=True, plans=['trading', 'departments', 'archive', 'conference', 'islands', 'directors', 'wellness'], crowns=['executive', 'board'],
                          frame='light_gray_concrete', glass='light_blue_stained_glass_pane', band='gray_concrete', style='curtain', bursts=4, shatter_rate=0.4),
    'media_tower': dict(seed=70111, stepped=False, plans=['islands', 'wellness', 'trading', 'directors', 'departments', 'archive', 'islands', 'trading'], crowns=[],
                        frame='gray_concrete', glass='black_stained_glass_pane', band='light_gray_concrete', style='punched', bursts=3, shatter_rate=0.35, lobby_wall='smooth_quartz'),
    'insurance_tower': dict(seed=70121, stepped=True, plans=['departments', 'directors', 'conference', 'archive', 'wellness'], crowns=['board', 'executive', 'board', 'executive'],
                            frame='white_concrete', glass='gray_stained_glass_pane', band='cyan_terracotta', style='curtain', bursts=5, shatter_rate=0.5, lobby_wall='stone_bricks'),
    'civic_tower': dict(seed=70131, stepped=False, plans=['archive', 'departments', 'conference', 'directors', 'wellness'], crowns=[],
                        frame='stone_bricks', glass='glass_pane', band='polished_andesite', style='punched', bursts=2, shatter_rate=0.3, lobby_wall='polished_andesite'),
    'gutted_tower': dict(seed=70141, stepped=False, plans=['trading', 'islands', 'departments', 'trading', 'wellness', 'islands'], crowns=[],
                         frame='light_gray_concrete', glass='light_blue_stained_glass_pane', band='gray_concrete', style='curtain', bursts=14, shatter_rate=0.85),
}

def flat_floor(ground):
    g = Grid(30, 24, 'C')
    g.fill(12, 0, 18, 3, '_').v(11, 0, 9).v(19, 0, 9).h(4, 11, 19).put('O', (12, 4), (13, 4))
    g.h(9, 0, 10).put('D', (3, 9)).fill(0, 0, 5, 8, 'L').v(6, 0, 8).put('D', (6, 2), (6, 7)).fill(7, 0, 10, 4, 'B').h(5, 7, 10).fill(7, 6, 10, 8, 'H')
    g.h(9, 20, 29).put('D', (27, 9)).v(24, 0, 8).put('D', (24, 2), (24, 7)).fill(20, 0, 23, 4, 'B').h(5, 20, 23).fill(20, 6, 23, 8, 'H').fill(25, 0, 29, 8, 'L')
    g.h(13, 0, 29)
    if ground:
        g.fill(13, 13, 16, 23, 'C').v(12, 13, 23).v(17, 13, 23)
        g.put('D', (3, 13)).fill(0, 14, 6, 23, 'L').v(7, 14, 23).put('D', (7, 14), (7, 20)).fill(8, 14, 11, 15, 'H').h(16, 8, 11).fill(8, 17, 11, 23, 'B')
        g.put('D', (26, 13)).fill(23, 14, 29, 23, 'L').v(22, 14, 23).put('D', (22, 14), (22, 20)).fill(18, 14, 21, 15, 'H').h(16, 18, 21).fill(18, 17, 21, 23, 'B')
    else:
        g.v(14, 13, 23)
        g.put('D', (5, 13)).fill(0, 14, 8, 23, 'L').v(9, 14, 23).put('D', (9, 14), (9, 20)).fill(10, 14, 13, 15, 'H').h(16, 10, 13).fill(10, 17, 13, 23, 'B')
        g.put('D', (24, 13)).fill(20, 14, 29, 23, 'L').v(19, 14, 23).put('D', (19, 14), (19, 20)).fill(15, 14, 18, 15, 'H').h(16, 15, 18).fill(15, 17, 18, 23, 'B')
    return g


def home_extras(p, room):
    if room.kind == 'L':
        p.wall_run(room, ['fridge', 'kitchen_counter', 'stove', 'kitchen_sink', None, None, None, None, None, None, None, None], rate=1.0, limit=4)


def apartments(name, seed, wall, trim, balconies, floors_count=5):
    p = Site('city/mid/' + name, 36, 6 * floors_count + 6, 36, seed)
    p.loot = 'deadmeridian:chests/house'
    pave(p, 0, 0, 35, 35, 'sidewalk')
    pave(p, 0, 0, 35, 3, 'asphalt')
    pave(p, 1, 32, 34, 34, 'grass')
    pave(p, 16, 31, 19, 35, 'sidewalk')
    box = (2, 5, 33, 30)
    levels = [(k * 6, 6) for k in range(floors_count)]
    top = 6 * floors_count
    woods = ['oak_planks', 'spruce_planks', 'birch_planks', 'oak_planks', 'dark_oak_planks']
    for k, (y, h) in enumerate(levels):
        p.storey(y, h, 3, 6, flat_floor(k == 0), wall='white_terracotta', floor=woods[k % 5], door=('spruce_door', 'oak_door', 'birch_door')[k % 3],
                 floors={'C': 'polished_andesite', 'H': 'white_concrete'})
    roof = Grid(30, 24, 'R')
    roof.fill(12, 0, 18, 3, '_').v(11, 0, 4).v(19, 0, 4).h(4, 11, 19).put('O', (12, 4), (13, 4))
    p.storey(top, 4, 3, 6, roof, wall=wall, floor='smooth_stone')
    for y, h in levels:
        p.skin(box, y, h, wall, 'glass_pane', trim)
    for cells in perimeter(*box).values():
        for x, z in cells:
            p.set(x, top, z, trim)
            p.set(x, top + 1, z, wall)
    p.ustair(15, 6, levels, 2, 7)
    for x in range(14, 23):
        for z in range(5, 11):
            p.set(x, top + 4, z, 'smooth_stone')
    for x in (17, 18):
        for dy in (1, 2, 3):
            p.set(x, dy, 30, None)
    for x in range(16, 20):
        p.slab(x, 4, 31, 'smooth_stone_slab', 'top')
    for room in p.rooms:
        if balconies and room.kind == 'L' and room.y > 0 and any(z == 29 for _, z in room.cells):
            xs = [x for x, z in room.cells if z == 29]
            cx = (min(xs) + max(xs)) // 2
            for dy in (1, 2):
                p.set(cx, room.y + dy, 30, None)
            p.set(cx, room.y + 3, 30, wall)
            for x in range(cx - 2, cx + 3):
                for z in (31, 32):
                    p.slab(x, room.y, z, 'smooth_stone_slab', 'top')
                    if z == 32 or x in (cx - 2, cx + 2):
                        p.set(x, room.y + 1, z, 'andesite_wall')
            room.clear.add((cx, 29))
            p.no_furniture.add((cx, 29))
    for room in p.rooms:
        if room.kind != 'R':
            furnish(p, room)
            home_extras(p, room)
    for dx in range(4):
        for dz in range(4):
            for dy in range(1, 5):
                p.set(26 + dx, top + dy, 22 + dz, 'spruce_planks' if dx in (0, 3) or dz in (0, 3) or dy in (1, 4) else 'water')
    car(p, 'sedan_blue', 6, 1, 'east')
    car(p, 'hatchback_overgrown', 24, 1, 'west')
    ruin(p, top, [(2, 5, 33, 30, 6, top)], 3, glass=0.45)
    for x in (4, 11, 25, 31):
        planter_tree(p, x, 33)
    p.entry = (17, 1, 31)
    return p


def yard(p, house_z0, house_z1, drive):
    pave(p, 0, 0, 17, 35, 'grass')
    pave(p, drive[0], house_z1 + 1, drive[1], 35, 'asphalt')
    for x in range(18):
        for z in range(36):
            edge = x in (0, 17) or z in (0, 35)
            if edge and p.get(x, 1, z) is None and not (z == 35 and (drive[0] <= x <= drive[1] or 5 <= x <= 6)):
                p.set(x, 1, z, 'oak_fence')
    pave(p, 5, house_z1 + 1, 6, 35, 'sidewalk')
    planter_tree(p, 3, house_z1 + 5)
    planter_tree(p, 13, house_z0 - 5)
    for _ in range(10):
        x, z = p.R.randint(1, 16), p.R.randint(1, 34)
        if p.get(x, 1, z) is None and p.get(x, 0, z) in ('grass_block', 'moss_block'):
            p.set(x, 1, z, p.R.choice(['short_grass', 'fern', 'dandelion', 'poppy', 'short_grass']))


def modern_house(name='modern_house', seed=70303, wall='white_concrete', band='gray_concrete'):
    p = Site('city/outer/' + name, 18, 16, 36, seed)
    p.loot = 'deadmeridian:chests/house'
    yard(p, 9, 26, (10, 14))
    box = (2, 9, 15, 26)
    g = Grid(12, 16, 'L')
    g.fill(6, 0, 11, 7, 'K').h(8, 6, 11).v(6, 8, 15).put('D', (6, 11)).fill(7, 9, 11, 15, 'G').fill(2, 10, 5, 15, 'C').fill(0, 15, 1, 15, 'C').fill(0, 10, 1, 14, '_')
    p.storey(0, 5, 3, 10, g, wall='white_concrete', floor='oak_planks', door='dark_oak_door', floors={'G': 'gray_concrete', 'K': 'smooth_quartz', 'C': 'polished_andesite'})
    u = Grid(12, 16, 'C')
    u.fill(0, 10, 1, 14, '_').v(2, 10, 14, '=').fill(0, 0, 5, 4, 'B').h(5, 0, 5).put('D', (3, 5))
    u.v(6, 0, 15).put('D', (6, 3), (6, 8), (6, 13)).fill(7, 0, 11, 5, 'B').h(6, 7, 11).fill(7, 7, 11, 9, 'H').h(10, 7, 11).fill(7, 11, 11, 15, 'B')
    p.storey(5, 5, 3, 10, u, wall='white_concrete', floor='birch_planks', door='birch_door', floors={'H': 'white_concrete'})
    for x in range(1, 17):
        for z in range(8, 28):
            edge = x in (1, 16) or z in (8, 27)
            if edge:
                p.slab(x, 10, z, 'smooth_stone_slab', 'top')
            else:
                p.set(x, 10, z, 'gray_concrete')
    p.skin(box, 0, 5, wall, 'glass_pane', band, solid='G_')
    p.skin(box, 5, 5, wall, 'glass_pane', band)
    p.flight(3, 20, 0, 5, 'south')
    for dy in (1, 2):
        p.set(6, dy, 26, None)
    p.door(6, 1, 26, 'south', open_=True, block='dark_oak_door')
    for x in (11, 12, 13):
        for dy in (1, 2, 3):
            p.set(x, dy, 26, None)
    for x in range(4, 9):
        p.slab(x, 3, 27, 'smooth_stone_slab', 'top')
    car(p, 'suv_black', 12, 24, 'south')
    for room in p.rooms:
        if room.kind == 'C' and room.y == 0:
            room.clear.add((6, 25))
            p.no_furniture.add((6, 25))
        furnish(p, room)
    p.mod('mailbox', 7, 1, 34, 'south')
    ruin(p, 10, [(2, 9, 15, 26, 1, 9)], 0, glass=0.35)
    p.entry = (6, 1, 27)
    return p


def ranch_house(name='ranch_house', seed=70404, wall='bricks', roofing='dark_oak_stairs'):
    p = Site('city/outer/' + name, 18, 14, 36, seed)
    p.loot = 'deadmeridian:chests/house'
    yard(p, 8, 27, (10, 13))
    box = (2, 8, 15, 27)
    g = Grid(12, 18, 'L')
    g.fill(7, 9, 11, 17, 'K').h(8, 0, 11).put('O', (5, 8), (6, 8)).fill(5, 0, 6, 7, 'C').v(4, 0, 7).v(7, 0, 7).put('D', (4, 2), (4, 6), (7, 1), (7, 5))
    g.fill(0, 0, 3, 3, 'B').h(4, 0, 3).fill(0, 5, 3, 7, 'B').fill(8, 0, 11, 2, 'H').h(3, 8, 11).fill(8, 4, 11, 7, 'B')
    p.storey(0, 5, 3, 9, g, wall='white_terracotta', floor='spruce_planks', door='spruce_door', floors={'H': 'white_concrete', 'K': 'smooth_stone', 'C': 'oak_planks'})
    for x in range(2, 16):
        for z in range(8, 28):
            p.set(x, 5, z, 'spruce_planks')
    p.skin(box, 0, 5, wall, 'glass_pane', 'stone_bricks')
    for i in range(8):
        for z in range(7, 29):
            p.stairs(1 + i, 5 + i, z, 'east', block=roofing)
            p.stairs(16 - i, 5 + i, z, 'west', block=roofing)
        for z in (8, 27):
            for x in range(2 + i, 16 - i):
                if i:
                    p.set(x, 5 + i, z, wall)
    for dy in (1, 2):
        p.set(6, dy, 27, None)
    p.door(6, 1, 27, 'south', open_=p.chance(0.5), block='spruce_door')
    for x in (5, 6, 7):
        p.slab(x, 3, 28, 'spruce_slab', 'top')
    car(p, 'sedan_blue', 11, 32, 'south')
    for room in p.rooms:
        if room.kind == 'L':
            room.clear.add((6, 26))
            p.no_furniture.add((6, 26))
        furnish(p, room)
    p.mod('mailbox', 7, 1, 34, 'south')
    ruin(p, 5, [(2, 8, 15, 27, 1, 4)], 0, glass=0.4)
    p.entry = (6, 1, 28)
    return p


def empty_lot():
    p = Site('city/outer/empty_lot', 18, 8, 36, 70505)
    yard(p, 12, 22, (10, 13))
    for x in range(3, 15):
        for z in range(12, 23):
            edge = x in (3, 14) or z in (12, 22)
            p.set(x, 0, z, 'stone_bricks' if edge else 'coarse_dirt')
            if edge and p.chance(0.5):
                p.set(x, 1, z, p.R.choice(['stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks']))
    car(p, 'sedan_burnt', 11, 32, 'south')
    p.entry = (6, 1, 30)
    return p


def counter(p, room, cells, staff):
    for x, z in cells:
        if p.fits(room, [(x, z)]):
            p.item(room, 'kitchen_counter', x, z, staff)
    x, z = cells[len(cells) // 2]
    if p.get(x, room.y + 1, z) == 'deadmeridian:kitchen_counter':
        p.mod('cash_register', x, room.y + 2, z, staff)


def cap(p, box, y, wall, trim):
    for x in range(box[0], box[2] + 1):
        for z in range(box[1], box[3] + 1):
            edge = x in (box[0], box[2]) or z in (box[1], box[3])
            p.set(x, y, z, trim if edge else 'smooth_stone')
            if edge:
                p.set(x, y + 1, z, wall)


def shop(name, seed, kind, wall, sign):
    p = Site('city/mid/' + name, 18, 12, 36, seed)
    p.loot = 'deadmeridian:chests/city_store'
    pave(p, 0, 0, 17, 35, 'sidewalk')
    pave(p, 0, 0, 17, 4, 'asphalt')
    box = (1, 5, 16, 32)
    g = Grid(14, 26, 'd' if kind == 'diner' else 'S')
    g.h(6, 0, 13).put('D', (3, 6)).fill(0, 0, 8, 5, 'k' if kind == 'diner' else 's').v(9, 0, 5).put('D', (9, 4))
    g.fill(10, 0, 13, 2, 'H').h(3, 10, 13).put('D', (11, 3)).fill(10, 4, 13, 5, 'c')
    p.storey(0, 7, 2, 6, g, wall='white_concrete', floor={'pharmacy': 'white_concrete', 'market': 'smooth_stone', 'diner': 'polished_andesite', 'hardware': 'stone_bricks'}[kind],
             door='spruce_door', floors={'H': 'white_concrete', 's': 'gray_concrete'})
    p.skin(box, 0, 7, wall, 'glass_pane', 'smooth_stone', style='curtain', solid='sk', blind=('east', 'west', 'north'))
    cap(p, box, 7, wall, 'smooth_stone')
    for x in (8, 9):
        for dy in (1, 2, 3):
            p.set(x, dy, 32, None)
    main = next(r for r in p.rooms if r.kind in 'Sd')
    main.clear |= {(8, 31), (9, 31), (8, 30), (9, 30)}
    p.no_furniture |= main.clear
    counter(p, main, [(3, 26), (3, 27), (3, 28)] if kind != 'diner' else [(4, z) for z in range(14, 19)], 'west')
    for room in p.rooms:
        furnish(p, room)
    p.mount(sign, 12, 6, 33, 'south')
    for _ in range(3):
        p.place('ac_unit', p.R.randint(3, 14), 8, p.R.randint(8, 28), p.R.choice(HORIZ))
    car(p, p.R.choice(['sedan_blue', 'hatchback_stripped', 'taxi']), 6, 2, 'east')
    ruin(p, 7, [(1, 5, 16, 32, 1, 7)], 0, glass=0.5)
    p.entry = (8, 1, 33)
    return p


def walkup(name, seed, wall, trim, floors_count, burned=False):
    p = Site('city/mid/' + name, 18, 6 * floors_count + 6, 36, seed)
    p.loot = 'deadmeridian:chests/house'
    pave(p, 0, 0, 17, 35, 'sidewalk')
    pave(p, 0, 0, 17, 4, 'asphalt')
    box = (1, 5, 16, 32)
    levels = [(k * 6, 6) for k in range(floors_count)]
    top = 6 * floors_count
    for k, (y, h) in enumerate(levels):
        g = Grid(14, 26, 'C')
        g.fill(0, 0, 6, 3, '_').v(7, 0, 4).h(4, 0, 7).put('O', (0, 4), (1, 4)).h(8, 0, 13)
        if k == 0:
            g.fill(5, 9, 8, 25, 'C').v(4, 8, 25).v(9, 8, 25).put('O', (6, 8), (7, 8)).put('D', (4, 12), (9, 14))
            g.fill(0, 9, 3, 25, 's').fill(10, 9, 13, 25, 'L')
        else:
            g.put('D', (10, 8)).fill(0, 9, 13, 16, 'L').h(17, 0, 13).put('D', (3, 17), (10, 17)).v(7, 17, 25).fill(0, 18, 6, 25, 'B').fill(8, 18, 13, 25, 'H')
        p.storey(y, h, 2, 6, g, wall='white_terracotta', floor=('oak_planks', 'spruce_planks', 'birch_planks')[k % 3], door='spruce_door',
                 floors={'C': 'polished_andesite', 'H': 'white_concrete', 's': 'gray_concrete'})
        p.skin(box, y, h, wall, 'glass_pane', trim, blind=('east', 'west'))
    roof = Grid(14, 26, 'R')
    roof.fill(0, 0, 6, 3, '_').v(7, 0, 4).h(4, 0, 7).put('O', (0, 4), (1, 4))
    p.storey(top, 4, 2, 6, roof, wall=wall, floor='smooth_stone')
    for cells in perimeter(*box).values():
        for x, z in cells:
            p.set(x, top, z, trim)
            p.set(x, top + 1, z, wall)
    p.ustair(2, 6, levels, 2, 7)
    for x in range(1, 11):
        for z in range(5, 12):
            p.set(x, top + 4, z, 'smooth_stone')
        for dy in (1, 2, 3):
            p.set(x, top + dy, 5, wall)
    for x in (8, 9):
        for dy in (1, 2, 3):
            p.set(x, dy, 32, None)
    for room in p.rooms:
        if room.kind != 'R':
            furnish(p, room)
            home_extras(p, room)
    ruin(p, top, [(1, 5, 16, 32, 6, top)], 4 if burned else 2, glass=0.9 if burned else 0.45)
    if burned:
        from city_lib import scorch, soot
        scorch(p, lambda x, y, z: y >= 7 and (x, z) not in p.spare and p.n(x, z, 6, y // 6) > 0.35, rate=0.8)
        soot(p, lambda x, y, z: y >= 5 and (x, z) not in p.spare, rate=0.3)
        for pos, (block, props) in list(p.blocks.items()):
            if block == 'coal_block':
                p.blocks[pos] = ('blackstone', {})
        p.rooms = [r for r in p.rooms if r.y < 12]
    p.entry = (8, 1, 33)
    return p


def townhouse(name, seed, wall, trim, pitched):
    p = Site('city/mid/' + name, 18, 18, 18, seed)
    p.loot = 'deadmeridian:chests/house'
    pave(p, 0, 0, 17, 17, 'sidewalk')
    pave(p, 1, 1, 16, 2, 'grass')
    box = (2, 3, 15, 15)
    g = Grid(12, 11, 'L')
    g.fill(7, 0, 11, 4, 'K').fill(0, 1, 1, 5, '_')
    p.storey(0, 5, 3, 4, g, wall='white_terracotta', floor='oak_planks', door='spruce_door', floors={'K': 'smooth_stone'})
    u = Grid(12, 11, 'C')
    u.fill(0, 1, 1, 5, '_').v(2, 1, 5, '=').v(5, 0, 10).put('D', (5, 2), (5, 8)).fill(6, 0, 11, 4, 'B').h(5, 6, 11).fill(6, 6, 11, 10, 'B')
    u.h(7, 0, 4).put('D', (3, 7)).fill(0, 8, 4, 10, 'H')
    p.storey(5, 5, 3, 4, u, wall='white_terracotta', floor='spruce_planks', door='birch_door', floors={'H': 'white_concrete'})
    p.skin(box, 0, 5, wall, 'glass_pane', trim, blind=('east', 'west'))
    p.skin(box, 5, 5, wall, 'glass_pane', trim, blind=('east', 'west'))
    p.flight(3, 5, 0, 5, 'south')
    for x in range(1, 17):
        for z in range(2, 17):
            p.set(x, 10, z, trim) if 2 <= x <= 15 and 3 <= z <= 15 else None
    if pitched:
        for i in range(7):
            for z in range(2, 17):
                p.stairs(2 + i, 11 + i, z, 'east', block='dark_oak_stairs')
                p.stairs(15 - i, 11 + i, z, 'west', block='dark_oak_stairs')
            for z in (3, 15):
                for x in range(3 + i, 15 - i):
                    p.set(x, 11 + i, z, wall)
    else:
        for cells in perimeter(*box).values():
            for x, z in cells:
                p.set(x, 11, z, wall)
    for dy in (1, 2):
        p.set(6, dy, 15, None)
    p.door(6, 1, 15, 'south', open_=p.chance(0.5), block='spruce_door')
    for room in p.rooms:
        if room.kind == 'L':
            room.clear.add((6, 14))
            p.no_furniture.add((6, 14))
        furnish(p, room)
    ruin(p, 10, [(2, 3, 15, 15, 1, 9)], 0, glass=0.4)
    p.entry = (6, 1, 16)
    return p


def small_shop(name, seed, kind, wall, sign):
    p = Site('city/mid/' + name, 18, 10, 18, seed)
    p.loot = 'deadmeridian:chests/city_store'
    pave(p, 0, 0, 17, 17, 'sidewalk')
    box = (2, 2, 15, 15)
    g = Grid(12, 12, 'd' if kind == 'cafe' else 'S')
    g.h(3, 0, 11).put('D', (2, 3)).fill(0, 0, 6, 2, 'k' if kind == 'cafe' else 's').v(7, 0, 2).put('D', (7, 1)).fill(8, 0, 11, 2, 'H')
    p.storey(0, 6, 3, 3, g, wall='white_concrete', floor='polished_andesite' if kind == 'cafe' else 'smooth_stone', door='spruce_door', floors={'H': 'white_concrete'})
    p.skin(box, 0, 6, wall, 'glass_pane', 'smooth_stone', style='curtain', solid='sk', blind=('north',))
    cap(p, box, 6, wall, 'smooth_stone')
    for dy in (1, 2, 3):
        p.set(8, dy, 15, None)
        p.set(9, dy, 15, None)
    main = next(r for r in p.rooms if r.kind in 'Sd')
    main.clear |= {(8, 14), (9, 14), (8, 13), (9, 13)}
    p.no_furniture |= main.clear
    counter(p, main, [(4, 8), (4, 9), (4, 10)], 'west')
    for room in p.rooms:
        furnish(p, room)
    p.mount(sign, 11, 5, 16, 'south')
    ruin(p, 6, [(2, 2, 15, 15, 1, 6)], 0, glass=0.5)
    p.entry = (8, 1, 16)
    return p


def police_station():
    p = Site('city/mid/police_station', 36, 20, 36, 70601)
    p.loot = 'deadmeridian:chests/city_police'
    pave(p, 0, 0, 35, 35, 'sidewalk')
    pave(p, 0, 0, 35, 4, 'asphalt')
    box = (2, 5, 33, 30)
    levels = [(0, 6), (6, 6)]
    g = Grid(30, 24, 'r')
    g.fill(12, 0, 18, 3, '_').v(11, 0, 4).v(19, 0, 4).h(4, 11, 19).put('O', (12, 4), (13, 4)).fill(11, 5, 19, 9, 'c')
    g.h(10, 0, 29).put('D', (5, 10), (15, 10), (24, 10)).fill(0, 11, 29, 23, 'r')
    g.v(10, 0, 9).fill(0, 0, 9, 9, 'c').h(4, 0, 9, '+').put('D', (1, 4), (5, 4), (8, 4))
    g.fill(0, 0, 2, 3, 'j').v(3, 0, 3, '+').fill(4, 0, 6, 3, 'j').v(7, 0, 3, '+').fill(8, 0, 9, 3, 'j')
    g.v(20, 0, 9).fill(21, 0, 29, 4, 's').h(5, 20, 29).put('D', (25, 5)).fill(21, 6, 29, 9, 'p').put('D', (20, 7))
    p.storey(0, 6, 3, 6, g, wall='light_gray_concrete', floor='polished_andesite', door='dark_oak_door', floors={'j': 'stone', 's': 'gray_concrete'})
    u = Grid(30, 24, 'o')
    u.fill(12, 0, 18, 3, '_').v(11, 0, 4).v(19, 0, 4).h(4, 11, 19).put('O', (12, 4), (13, 4)).fill(11, 5, 19, 9, 'c').fill(0, 10, 29, 12, 'c')
    u.h(9, 0, 10).v(10, 0, 9).put('D', (5, 9)).fill(0, 0, 9, 8, 'm')
    u.h(9, 20, 29).v(20, 0, 9).put('D', (27, 9)).fill(21, 0, 29, 8, 'k')
    u.h(13, 0, 29).put('D', (4, 13), (12, 13), (20, 13)).v(8, 13, 23).v(16, 13, 23).fill(0, 14, 7, 23, 'p').fill(9, 14, 15, 23, 'p').fill(17, 14, 23, 23, 'e')
    u.v(24, 13, 23).h(13, 24, 29).put('D', (27, 13))
    for c in (25, 27):
        u.put('t', (c, 22), (c, 23)).put('D', (c, 21)).v(c + 1, 21, 23)
    u.fill(25, 14, 29, 20, 'w').put('w', (29, 21), (29, 22), (29, 23))
    u.put('#', (26, 21), (28, 21))
    p.storey(6, 6, 3, 6, u, wall='white_concrete', floor='light_gray_concrete', door='birch_door', floors={'w': 'white_concrete', 't': 'white_concrete', 'c': 'polished_andesite'})
    roof = Grid(30, 24, 'R')
    roof.fill(12, 0, 18, 3, '_').v(11, 0, 4).v(19, 0, 4).h(4, 11, 19).put('O', (12, 4), (13, 4))
    p.storey(12, 4, 3, 6, roof, wall='light_gray_concrete', floor='smooth_stone')
    for y, h in levels:
        p.skin(box, y, h, 'light_gray_concrete', 'light_blue_stained_glass_pane', 'blue_terracotta', solid='js')
    for cells in perimeter(*box).values():
        for x, z in cells:
            p.set(x, 12, z, 'blue_terracotta')
            p.set(x, 13, z, 'light_gray_concrete')
    p.ustair(15, 6, levels, 2, 7)
    for x in range(14, 23):
        for z in range(5, 11):
            p.set(x, 16, z, 'smooth_stone')
        for dy in (1, 2, 3):
            p.set(x, 12 + dy, 5, 'light_gray_concrete')
    for x in (17, 18):
        for dy in (1, 2, 3):
            p.set(x, dy, 30, None)
    hall = max((r for r in p.rooms if r.kind == 'r'), key=lambda r: len(r.cells))
    for x in range(14, 22):
        p.set(x, 1, 24, 'light_gray_concrete')
        p.keep.add((x, 1, 24))
        p.no_furniture.add((x, 24))
    for x in (15, 19):
        p.mod('computer_monitor', x, 2, 24, 'north', lit='false')
        if p.fits(hall, [(x, 23)]):
            p.item(hall, 'office_chair', x, 23, 'south')
    for room in p.rooms:
        if room.kind == 'r':
            p.wall_run(room, ['metal_bench', 'metal_bench', None, None, PLANTS[1], None, None, 'vending_machine', None, None], rate=0.7)
            p.mess(room, papers=4, blood=2, bodies=1)
            p.lights(room)
        elif room.kind == 's':
            p.wall_run(room, ['weapon_rack', 'locker', 'locker', None, 'chest', 'ammo_crate', None], rate=0.9)
            p.lights(room)
        elif room.kind != 'R':
            furnish(p, room)
    p.mount('sign_police', 21, 5, 31, 'south')
    car(p, 'police_car', 6, 2, 'east')
    car(p, 'police_car', 24, 2, 'west')
    ruin(p, 12, [(2, 5, 33, 30, 3, 12)], 2, glass=0.4)
    p.entry = (17, 1, 31)
    return p


def supermarket():
    p = Site('city/mid/supermarket', 36, 14, 36, 70611)
    p.loot = 'deadmeridian:chests/city_store'
    pave(p, 0, 0, 35, 35, 'asphalt')
    box = (2, 2, 33, 26)
    g = Grid(30, 23, 'S')
    g.h(5, 0, 29).put('D', (6, 5), (20, 5)).fill(0, 0, 15, 4, 's').v(16, 0, 4).fill(17, 0, 22, 4, 'p').v(23, 0, 4).put('D', (23, 2))
    g.fill(24, 0, 29, 4, 'c').put('t', (25, 0), (25, 1), (27, 0), (27, 1)).put('D', (25, 2), (27, 2)).v(24, 0, 2).v(26, 0, 2).v(28, 0, 2).put('w', (29, 0), (29, 1), (29, 2))
    g.fill(24, 3, 29, 4, 'w').put('D', (26, 5))
    p.storey(0, 8, 3, 3, g, wall='white_concrete', floor='smooth_stone', door='spruce_door', floors={'s': 'gray_concrete', 'w': 'white_concrete', 't': 'white_concrete'})
    p.skin(box, 0, 8, 'white_concrete', 'glass_pane', 'red_terracotta', style='curtain', solid='sp', blind=('north', 'east', 'west'))
    cap(p, box, 8, 'white_concrete', 'red_terracotta')
    for x in (16, 17, 18, 19):
        for dy in (1, 2, 3):
            p.set(x, dy, 26, None)
    main = max(p.rooms, key=lambda r: len(r.cells))
    main.clear |= {(x, z) for x in (16, 17, 18, 19) for z in (24, 25)}
    p.no_furniture |= main.clear
    for cx in (7, 11, 24, 28):
        counter(p, main, [(cx, 21), (cx, 22)], 'west')
    for room in p.rooms:
        furnish(p, room)
    p.mount('sign_market', 10, 6, 27, 'south')
    for x, f in ((5, 'south'), (12, 'north'), (22, 'south'), (29, 'south')):
        car(p, p.R.choice(['sedan_blue', 'sedan_burnt', 'hatchback_overgrown', 'suv_black', 'taxi']), x, 32, f)
    for _ in range(5):
        p.place('shopping_cart', p.R.randint(3, 32), 1, p.R.randint(28, 34), p.R.choice(HORIZ))
    ruin(p, 8, [(2, 2, 33, 26, 1, 8)], 1, glass=0.55)
    p.entry = (17, 1, 27)
    return p


def collapsed_tower():
    spec = dict(TOWERS['gutted_tower'], seed=70151, bursts=8, shatter_rate=0.9, plans=['trading', 'islands', 'departments', 'wellness', 'trading'])
    p = tower('collapsed_tower', **spec)
    top = 12 + 6 * 5
    for (x, y, z) in list(p.blocks):
        if y > 12 and (x, z) not in p.spare and y - 12 > (36 - z) * 1.1 + (x - 3) * 0.45 + p.n(x, z, 5, 9) * 4:
            del p.blocks[(x, y, z)]
            p.keep.discard((x, y, z))
    from city_lib import rubble_heap
    rubble_heap(p, 18, 33, 12, 2, 3, y0=13)
    p.rooms = [r for r in p.rooms if r.y <= 12]
    return p


def builders():
    out = [(lambda n=n, spec=spec: tower(n, **spec)) for n, spec in TOWERS.items()]
    out += [lambda: apartments('brick_apartments', 70202, 'bricks', 'smooth_stone', True),
            lambda: apartments('concrete_apartments', 70212, 'light_gray_concrete', 'gray_concrete', False, floors_count=4),
            lambda: apartments('plaster_apartments', 70222, 'white_terracotta', 'stone_bricks', True, floors_count=3),
            lambda: modern_house(), lambda: modern_house('modern_house_dark', 70313, 'gray_concrete', 'black_concrete'),
            lambda: ranch_house(), lambda: ranch_house('ranch_house_siding', 70414, 'white_concrete', 'spruce_stairs'),
            empty_lot,
            lambda: shop('shops_pharmacy', 70701, 'pharmacy', 'white_concrete', 'sign_pharmacy'), lambda: shop('shops_market', 70702, 'market', 'bricks', 'sign_market'),
            lambda: shop('shops_diner', 70703, 'diner', 'red_terracotta', 'sign_diner'), lambda: shop('shops_hardware', 70704, 'hardware', 'stone_bricks', 'sign_hardware'),
            lambda: walkup('apartments_brick', 70711, 'bricks', 'smooth_stone', 4), lambda: walkup('apartments_concrete', 70712, 'light_gray_concrete', 'gray_concrete', 3),
            lambda: walkup('burned_building', 70713, 'bricks', 'stone_bricks', 3, burned=True),
            lambda: townhouse('townhouse_brick', 70721, 'bricks', 'stone_bricks', True), lambda: townhouse('townhouse_stone', 70722, 'stone_bricks', 'polished_andesite', False),
            lambda: small_shop('corner_store', 70731, 'store', 'bricks', 'sign_market'), lambda: small_shop('cafe', 70732, 'cafe', 'white_terracotta', 'sign_cafe'),
            police_station, supermarket, collapsed_tower]
    return out


if __name__ == '__main__':
    only = sys.argv[1:]
    for build in builders():
        p = build()
        if only and not any(o in p.path for o in only):
            continue
        report = p.deliver()
        print(p.path, p.size, 'rooms', report['rooms'], 'connections', report['connections'], 'decor', report['decor'])
        for item in report['bad']:
            print('   ', item)
