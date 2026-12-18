import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import quarantine as Q
from arch import Grid
from kit import DATA, HORIZ, OPP, PREV, STEP, Struct
from quarantine import G, M, NS, Zone, beds, canopy, fit_out, long_item, reopen, shell, tall_item, tent

N = 96
SY = 26
HOME = NS + 'chests/safe_zone_house'
MED = NS + 'chests/safe_zone_medical'
SUPPLY = NS + 'chests/safe_zone_supply'
ARMORY = NS + 'chests/safe_zone_armory'
COLORS = ['gray', 'blue', 'green', 'red', 'orange', 'gray', 'blue', 'green']
LAB = (30, 8)
Q.SUPPLY = SUPPLY
Q.MEDICAL = MED
Q.POLICE = SUPPLY
Q.STORE = SUPPLY
Q.CITY = HOME
Q.HOUSE = HOME
Q.QUARTERS = HOME
HEIGHTS = {'sample_cabinet': 2, 'stasis_pod_empty': 3, 'patient_monitor': 2, 'privacy_screen': 2}


class Campus(Zone):
    def __init__(self):
        super().__init__('campus', N, N, 13013, sy=SY)
        self.path = 'professor_zone'
        self.entities = {}
        self.tint = 0

    def mess(self, room, papers=0, blood=0, bodies=0):
        return None

    def lamp(self, x, y, z, flicker=None):
        self.mod('ceiling_lamp', x, y, z, 'north')

    def color(self):
        self.tint += 1
        return COLORS[(self.tint * 3 + int(self.n(self.tint, 5, 1, 11) * 3)) % len(COLORS)]


def road(x, z):
    return 46 <= x <= 49 and 35 <= z <= 93 or 54 <= z <= 56 and 8 <= x <= 87


def walk(x, z):
    lanes = 44 <= z <= 46 and (8 <= x <= 41 or 54 <= x <= 87)
    spurs = x in (24, 25, 70, 71) and 8 <= z <= 88
    front = 34 <= z <= 36 and 24 <= x <= 71
    south = 72 <= z <= 73 and 8 <= x <= 87
    return lanes or spurs or front or south


def ground(p):
    def fn(x, z):
        if road(x, z):
            return 'light_gray_concrete' if p.n(x, z, 2, 82) > 0.86 else 'gray_concrete'
        if walk(x, z):
            return 'polished_andesite' if (x + z) % 4 == 0 else 'smooth_stone'
        n = p.n(x, z, 6, 81)
        return 'grass_block' if n < 0.84 else 'coarse_dirt'
    p.ground(fn)


def box(p, x0, z0, length, color, along='x', level=0, width=3, height=3, hollow=False, door=None, floor='gray_concrete'):
    for i in range(length):
        for j in range(width):
            x, z = (x0 + i, z0 + j) if along == 'x' else (x0 + j, z0 + i)
            end = i in (0, length - 1)
            side = j in (0, width - 1)
            if level == 0:
                p.found(x, z)
                p.set(x, G, z, floor)
            for dy in range(height):
                y = G + 1 + level * 3 + dy
                if hollow and not end and not side and dy < height - 1:
                    continue
                rail = 'bottom' if dy == 0 else 'top' if dy == height - 1 else 'none'
                gate = door is not None and i == (0 if door == 'start' else length - 1) and not side and dy < height - 1
                p.set(x, y, z, M + ('container_door' if gate else 'container_' + color), rail=rail, post=str(end and side).lower())
            if not hollow or end or side:
                p.no_furniture.add((x, z))


def perimeter(p):
    north = [9, 9, 10, 9, 9, 9, 9, 10, 9, 9]
    side = [9, 9, 9, 10, 9, 9, 10, 9, 12]
    for level in (0, 1):
        for z in (2, 91):
            x = 2
            order = north if level == 0 else north[::-1]
            for length in order:
                if not (level == 0 and z == 91 and x < 52 and x + length > 44):
                    box(p, x, z, length, p.color(), 'x', level, door='start' if p.chance(0.3) else None)
                x += length
        for x in (2, 91):
            z = 5
            for length in (side if level == 0 else side[::-1]):
                box(p, x, z, length, p.color(), 'z', level, door='end' if p.chance(0.3) else None)
                z += length
    box(p, 39, 91, 5, p.color(), 'x', 0)
    box(p, 52, 91, 5, p.color(), 'x', 0)
    for x in range(44, 52):
        for z in (91, 92, 93):
            p.found(x, z)
            p.set(x, G, z, 'gray_concrete')
            p.no_furniture.add((x, z))
            if x in (44, 45, 50, 51):
                for y in range(1, 4):
                    p.set(x, G + y, z, 'gray_concrete' if y < 3 else 'light_gray_concrete')
    for x in range(46, 50):
        p.door(x, G + 1, 92, 'south', False, 'waxed_copper_door', 'left' if x % 2 == 0 else 'right')
        p.set(x, G + 3, 92, 'iron_bars')
        for z in (91, 93):
            for y in (1, 2, 3):
                p.keep.add((x, G + y, z))
    for k in range(3, 93):
        if k % 2 == 0:
            for x, z, f in ((k, 3, 'north'), (k, 92, 'north'), (3, k, 'east'), (92, k, 'east')):
                p.mod('barbed_wire', x, G + 7, z, f)
    for x in (41, 43, 52, 54):
        p.mod('czech_hedgehog', x, G + 1, 95, 'north')
    for x in list(range(42, 46)) + list(range(50, 54)):
        p.mod('sandbag', x, G + 1, 94, 'south')


def tower(p, x0, z0, facing):
    for dx in (0, 4):
        for dz in (0, 4):
            p.found(x0 + dx, z0 + dz)
            for y in range(1, 9):
                p.set(x0 + dx, G + y, z0 + dz, 'stripped_spruce_log', axis='y')
            p.set(x0 + dx, G + 11, z0 + dz, 'spruce_fence')
    for x in range(x0, x0 + 5):
        for z in range(z0, z0 + 5):
            p.set(x, G + 9, z, 'spruce_planks')
            p.no_furniture.add((x, z))
            if x in (x0, x0 + 4) or z in (z0, z0 + 4):
                p.mod('sandbag', x, G + 10, z, 'north')
    for x in range(x0 - 1, x0 + 6):
        for z in range(z0 - 1, z0 + 6):
            if p.inside(x, z):
                p.slab(x, G + 12, z, 'spruce_slab')
    for y in range(1, 10):
        p.set(x0 + 1, G + y, z0 + 1, 'scaffolding', distance='0', bottom='false', waterlogged='false')
    p.set(x0 + 1, G + 10, z0 + 1, None)
    p.mod('hmg_turret', x0 + 2, G + 10, z0 + 2, facing)
    p.mod('searchlight', x0 + 3, G + 10, z0 + (3 if facing == 'north' else 1), facing, lit='true')


def glaze(p, x, z):
    p.set(x, G + 2, z, 'glass_pane')


def cabin(p, x0, z0, rooms, side, kinds='b', width=5, depth=7, loot=HOME):
    w = rooms * width + 1
    grid = shell(w, depth, ' ')
    for k in range(rooms):
        grid.fill(k * width + 1, 1, k * width + width - 1, depth - 2, kinds[k % len(kinds)])
        if k:
            grid.v(k * width, 0, depth - 1)
    row = depth - 1 if side == 'south' else 0
    for k in range(rooms):
        grid.put('D', (k * width + 2, row))
    made = p.storey(G, 4, x0, z0, grid, wall=M + 'prefab_panel', floor='spruce_planks', door='spruce_door')
    reopen(p, x0, z0, G, grid, 'spruce_door')
    back = z0 if side == 'south' else z0 + depth - 1
    front = z0 + depth - 1 if side == 'south' else z0
    out = 1 if side == 'south' else -1
    for x in range(x0 - 1, x0 + w + 1):
        for z in range(z0, z0 + depth):
            if x0 <= x < x0 + w:
                p.set(x, G + 4, z, M + 'corrugated_panel')
                if x in (x0, x0 + w - 1) or z in (z0, z0 + depth - 1):
                    p.found(x, z)
                    p.no_furniture.add((x, z))
        if x0 <= x < x0 + w:
            p.slab(x, G + 4, front + out, 'smooth_stone_slab')
    for k in range(rooms):
        glaze(p, x0 + k * width + 2, back)
        glaze(p, x0 + k * width + 3, back)
        if width > 4:
            glaze(p, x0 + k * width + 4, front)
    p.base_loot = loot
    for room in made:
        fit(p, room)
    return made


def back_slots(p, room, solid=True):
    return [s for s in p.ring(room, solid_back=solid) if (s[0], s[1]) not in room.clear]


def run(p, room, names, limit=99, rate=1.0):
    placed = 0
    k = p.R.randint(0, len(names) - 1)
    for x, z, f in back_slots(p, room):
        name = names[k % len(names)]
        k += 1
        if name is None or placed >= limit or not p.chance(rate):
            continue
        if name in HEIGHTS:
            ok = tall_item(p, room, name, x, z, f, HEIGHTS[name])
        elif p.fits(room, [(x, z)]) and not (name in ('locker', 'wardrobe', 'fridge', 'server_rack', 'store_shelf', 'bookshelf') and p.get(x, room.y + 2, z) is not None):
            p.item(room, name, x, z, f)
            ok = True
        else:
            ok = False
        placed += 1 if ok else 0
    return placed


def islands(p, room, name, tops, step=(4, 3), margin=2):
    x0, z0, x1, z1 = p.bounds(room)
    for z in range(z0 + margin, z1 - margin + 1, step[1]):
        for x in range(x0 + margin, x1 - margin + 1, step[0]):
            if p.fits(room, [(x, z), (x + 1, z)]):
                for k in (0, 1):
                    p.item(room, name, x + k, z, 'north')
                    top = p.R.choice(tops)
                    if top:
                        p.item(room, top, x + k, z, p.R.choice(HORIZ), dy=2)


def bedroom(p, room):
    x0, z0, x1, z1 = p.bounds(room)
    style = (x0 * 7 + z0 * 3) % 4
    p.loot = HOME
    bed = ['military_cot', 'camp_cot_blue', 'military_cot', 'camp_cot_olive'][style]
    gate = room.gates[0]
    slots = sorted(back_slots(p, room, solid=False), key=lambda s: -(abs(s[0] - gate[0]) + abs(s[1] - gate[1])))
    count = 0
    for x, z, f in slots:
        if count >= (2 if style == 2 else 1):
            break
        if f in ('north', 'south') and long_item(p, room, bed, x, z, OPP[f]):
            count += 1
    sets = [['wardrobe', 'chest', 'backpack', None, 'plant_pots'], ['locker', 'suitcase', 'chest', None, 'water_jugs'],
            ['locker', 'duffel_bag', None, 'chest', 'blanket_pile'], ['wardrobe', 'toy_box', 'chest', None, 'plush_bear']][style]
    slot = next(((x, z, f) for x, z, f in back_slots(p, room) if f in ('east', 'west') and p.fits(room, [(x, z), (x + STEP[f][0], z + STEP[f][1])])), None)
    if slot:
        x, z, f = slot
        p.item(room, 'wooden_table', x, z)
        p.item(room, 'wooden_chair', x + STEP[f][0], z + STEP[f][1], OPP[f])
    run(p, room, sets, limit=3 + style % 2, rate=0.9)
    p.lights(room, step=6)


def fit(p, room):
    kind = room.kind
    x0, z0, x1, z1 = p.bounds(room)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    if kind == 'b':
        bedroom(p, room)
    elif kind == 'r':
        p.loot = SUPPLY
        islands(p, room, 'lab_bench', ['microscope', 'chemical_flasks', 'specimen_jars', None], step=(5, 3))
        run(p, room, ['sample_cabinet', 'research_computer', None, 'lab_console', 'specimen_tank', None, 'filing_cabinet', 'fridge', None, 'sample_cabinet', 'locker'], rate=0.85)
        p.lights(room, step=4)
    elif kind == 'g':
        p.loot = SUPPLY
        for dx in (-1, 0, 1):
            p.item(room, 'wooden_table', cx + dx, z0 + 3)
        p.item(room, 'computer_monitor', cx - 1, z0 + 3, 'north', dy=2, lit='true')
        p.item(room, 'scattered_papers', cx + 1, z0 + 3, 'north', dy=2)
        p.entities[(cx, G + 1, z0 + 2)] = {'id': 'deadmeridian:professor', 'PersistenceRequired': 1}
        for dx in (-1, 0, 1):
            for dz in (1, 2, 4, 5):
                p.no_furniture.add((cx + dx, z0 + dz))
            p.keep.add((cx + dx, G + 1, z0 + 2))
        run(p, room, ['bookshelf', 'bookshelf', 'filing_cabinet', None, 'armchair', 'sofa', 'sofa', None, 'bookshelf', 'sample_cabinet', 'chest', None], rate=0.9)
        p.lights(room, step=4)
    elif kind == 'h':
        p.loot = MED
        beds(p, room, ['field_bed'], ['iv_stand', 'privacy_screen', 'patient_monitor', None, 'medical_cart'], rate=0.7, gap=3)
        run(p, room, ['medical_crate', None, 'locker', 'portable_sink', None, 'chest', 'medical_cart', None, 'wheelchair'], limit=6, rate=0.7)
        p.lights(room, step=4)
    elif kind == 'q':
        p.loot = SUPPLY
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]):
                    p.item(room, 'server_rack', x, z, 'east')
        run(p, room, ['research_computer', None, 'radio_rack', 'control_panel', None, 'filing_cabinet'], limit=6)
        p.lights(room, step=4)
    elif kind == 'i':
        p.loot = SUPPLY
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]):
                    p.item(room, 'bookshelf' if (x - x0) % 2 else 'store_shelf', x, z, 'east')
        run(p, room, ['filing_cabinet', 'filing_cabinet', None, 'chest', None, 'filing_cabinet'], limit=8)
        p.lights(room, step=4)
    elif kind == 'n':
        p.loot = SUPPLY
        for k in range(7):
            x = x0 + 2 + k
            z = cz if k % 2 == 0 else cz + 2
            if x <= x1 - 1 and p.fits(room, [(x, z)]):
                p.item(room, 'specimen_case', x, z, 'south')
        run(p, room, ['stasis_pod_empty', None, 'sample_cabinet', 'lab_console', None, 'specimen_tank', 'sample_cabinet', None, 'research_computer'], rate=0.9)
        p.lights(room, step=4)
    elif kind == 'u':
        p.loot = HOME
        run(p, room, ['locker', 'locker', None, 'kitchen_counter', 'kitchen_sink', 'fridge', None, 'sofa', 'sofa', None, 'vending_machine', 'trash_bin'], rate=0.9)
        if p.fits(room, [(cx, cz), (cx, cz + 1), (cx, cz - 1)]):
            p.item(room, 'wooden_table', cx, cz)
            p.item(room, 'wooden_chair', cx, cz - 1, 'south')
            p.item(room, 'wooden_chair', cx, cz + 1, 'north')
        p.lights(room, step=4)
    else:
        fit_out(p, room)


def lab(p):
    x0, z0 = LAB
    w, d = 36, 26
    lo = shell(w, d)
    lo.fill(1, 1, 22, 10, 'r').v(23, 0, 11).fill(24, 1, 34, 10, 'g').h(11, 0, w - 1)
    lo.fill(1, 12, 34, 14, 'c').h(15, 0, w - 1)
    lo.fill(1, 16, 10, 24, 'h').v(11, 15, 25).fill(12, 16, 23, 24, 'c').v(24, 15, 25).fill(25, 16, 34, 24, 'c')
    lo.put('O', (10, 11), (11, 11), (17, 15), (18, 15), (25, 15), (26, 15)).put('D', (29, 11), (5, 15), (17, 25), (18, 25))
    up = shell(w, d)
    up.fill(1, 1, 11, 10, 'q').v(12, 0, 11).fill(13, 1, 22, 10, 'i').v(23, 0, 11).fill(24, 1, 34, 10, 'n').h(11, 0, w - 1)
    up.fill(1, 12, 34, 14, 'c').h(15, 0, w - 1)
    up.fill(1, 16, 10, 24, 'u').v(11, 15, 25).fill(12, 16, 23, 24, 'L').v(24, 15, 25).fill(25, 16, 34, 24, 'c')
    up.put('D', (6, 11), (17, 11), (29, 11), (5, 15), (17, 15)).put('O', (27, 15), (28, 15))
    for c in range(29, 34):
        for r in range(16, 20):
            up.put('_', (c, r))
    saved = Q.fit_out
    Q.fit_out = fit
    try:
        rooms, top = Q.building(p, x0, z0, [lo, up], 6, 'white_concrete', 'light_gray_concrete', floor='light_gray_concrete', inner='white_concrete',
                                stair=(27, 16, 2, 7), loot=SUPPLY, solid='qin', door='spruce_door')
    finally:
        Q.fit_out = saved
    for x, z in ((x0 + 6, z0 + 5), (x0 + 28, z0 + 6)):
        p.mod('ac_unit', x, top + 1, z, 'south')
    p.mod('satellite_dish', x0 + 18, top + 1, z0 + 8, 'south')
    for x in (x0 + 15, x0 + 20):
        sign(p, x, G + 3, z0 + d, 'south')
    for x in range(x0 + 14, x0 + 22):
        p.slab(x, G + 4, z0 + d, 'smooth_stone_slab')
    p.set(x0 + 14, G + 4, z0 + d, 'light_gray_concrete')
    p.set(x0 + 21, G + 4, z0 + d, 'light_gray_concrete')
    for x in (x0 + 14, x0 + 21):
        for y in (1, 2, 3):
            p.set(x, G + y, z0 + d, 'light_gray_concrete')
        p.no_furniture.add((x, z0 + d))
    return rooms


def sign(p, x, y, z, facing):
    p.set(x, y, z, 'spruce_wall_sign', facing=facing, waterlogged='false')
    text = lambda keys: {'messages': [json.dumps({'translate': k}) for k in keys], 'color': 'black', 'has_glowing_text': False}
    p.nbt[(x, y, z)] = {'id': 'minecraft:sign', 'is_waxed': True, 'front_text': text(['sign.deadmeridian.lab.%d' % i for i in range(1, 5)]),
                        'back_text': {'messages': ['""'] * 4, 'color': 'black', 'has_glowing_text': False}}
    p.keep.add((x, y, z))


def armory(p, x0, z0):
    length, width, height = 13, 7, 4
    box(p, x0, z0, length, 'green', 'x', width=width, height=height, hollow=True, floor='gray_concrete')
    xd = x0 + length // 2
    zs = z0 + width - 1
    for y in (1, 2):
        p.set(xd, G + y, zs, None)
    p.door(xd, G + 1, zs, 'south', False, 'iron_door', 'left')
    p.mod('keycard_reader', xd + 1, G + 2, zs + 1, 'south')
    p.set(xd + 1, G + 2, zs - 1, 'stone_button', face='wall', facing='north', powered='false')
    p.keep |= {(xd + 1, G + 2, zs + 1), (xd + 1, G + 2, zs - 1), (xd, G + 1, zs - 1), (xd, G + 2, zs - 1), (xd, G + 1, zs + 1), (xd, G + 2, zs + 1)}
    cells = {(x, z) for x in range(x0 + 1, x0 + length - 1) for z in range(z0 + 1, zs)}
    room = Q.Room('m', G, height, cells)
    room.doors = 1
    room.gates = [(xd, zs)]
    room.clear = {(xd, zs - 1), (xd, zs - 2), (xd + 1, zs - 1)}
    p.no_furniture |= room.clear
    p.rooms.append(room)
    p.loot = ARMORY
    back = z0 + 1
    for k, name in enumerate(['weapon_rack', 'weapon_rack', 'locker', 'weapon_rack', 'locker', 'weapon_rack', 'weapon_rack']):
        x = x0 + 2 + k * 1 + (k // 2)
        if x < x0 + length - 1:
            p.tall(name, x, G + 1, back, 'south')
            p.keep |= {(x, G + 1, back), (x, G + 2, back)}
            p.no_furniture.add((x, back))
    for x, z, name, f in ((x0 + 1, zs - 1, 'military_workbench', 'north'), (x0 + 1, z0 + 2, 'ammo_crate', 'east'), (x0 + 1, z0 + 3, 'ammo_crate', 'east'),
                          (x0 + length - 2, z0 + 2, 'ammo_crate', 'west'), (x0 + length - 2, z0 + 3, 'supply_crate_green', 'west')):
        p.mod(name, x, G + 1, z, f)
        p.keep.add((x, G + 1, z))
        p.no_furniture.add((x, z))
    p.chest(x0 + length - 2, G + 1, zs - 1, 'north', ARMORY)
    p.chest(x0 + 3, G + 1, zs - 1, 'north', ARMORY)
    p.chest(x0 + length - 4, G + 1, zs - 1, 'north', ARMORY)
    for x in (x0 + 3, x0 + length - 4):
        p.mod('ceiling_lamp', x, G + 3, z0 + 3, 'north')
    p.mount('hazard_sign', xd - 2, G + 2, zs + 1, 'south')


def store(p, x0, z0, color, along='x'):
    box(p, x0, z0, 9, color, along, width=5, height=4, hollow=True)
    if along == 'x':
        gx, gz, facing = x0 + 8, z0 + 2, 'east'
        cells = {(x, z) for x in range(x0 + 1, x0 + 8) for z in range(z0 + 1, z0 + 4)}
    else:
        gx, gz, facing = x0 + 2, z0 + 8, 'south'
        cells = {(x, z) for x in range(x0 + 1, x0 + 4) for z in range(z0 + 1, z0 + 8)}
    for y in (1, 2):
        p.set(gx, G + y, gz, None)
        p.keep.add((gx, G + y, gz))
    room = Q.Room('J', G, 4, cells)
    room.doors = 1
    room.gates = [(gx, gz)]
    dx, dz = STEP[OPP[facing]]
    room.clear = {(gx + dx, gz + dz), (gx + 2 * dx, gz + 2 * dz)}
    p.no_furniture |= room.clear
    p.rooms.append(room)
    p.base_loot = SUPPLY
    fit_out(p, room)
    p.loot = SUPPLY


def pit(p, x0, z0):
    for i in range(5):
        for x, z in ((x0 + i, z0), (x0 + i, z0 + 4), (x0, z0 + i), (x0 + 4, z0 + i)):
            if (x, z) != (x0 + 2, z0 + 4) and p.open(x, z):
                p.mod('sandbag', x, G + 1, z, 'north')
                if i % 2 == 0:
                    p.mod('sandbag', x, G + 2, z, 'north')
                p.no_furniture.add((x, z))
    for x in range(x0 + 1, x0 + 4):
        for z in range(z0 + 1, z0 + 4):
            p.set(x, G, z, 'gray_concrete')
    p.prop('aa_gun', x0 + 2, z0 + 2, 'north')
    p.prop('ammo_crate', x0 + 1, z0 + 3, 'east')


def farm(p, x0, z0, w, d, crops):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.no_furniture.add((x, z))
            if x == x0 + w // 2:
                p.set(x, G, z, 'water')
                continue
            p.set(x, G, z, 'farmland', moisture='7')
            p.set(x, G + 1, z, crops[(x - x0) // 3 % len(crops)], age=str(min(p.R.randint(3, 7), 3 if crops[(x - x0) // 3 % len(crops)] == 'beetroots' else 7)))
    for x in range(x0 - 1, x0 + w + 1):
        for z in range(z0 - 1, z0 + d + 1):
            if x in (x0 - 1, x0 + w) or z in (z0 - 1, z0 + d):
                p.set(x, G + 1, z, 'oak_fence')
                p.no_furniture.add((x, z))
    for gx, gz in ((x0 + w // 2 + 1, z0 + d), (x0 + w // 2 + 2, z0 + d), (x0 + w // 2 + 1, z0 - 1), (x0 + w // 2 + 2, z0 - 1)):
        p.set(gx, G + 1, gz, None)
        p.keep.add((gx, G + 1, gz))
    for z in range(z0, z0 + d):
        p.set(x0 + w // 2 + 1, G, z, 'dirt_path')
        p.set(x0 + w // 2 + 1, G + 1, z, None)


def greenhouse(p, x0, z0, w, d):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            corner = x in (x0, x0 + w - 1) and z in (z0, z0 + d - 1)
            p.set(x, G, z, 'coarse_dirt' if not edge else 'smooth_stone')
            if edge:
                for y in (1, 2, 3):
                    p.set(x, G + y, z, M + ('greenhouse_frame' if corner or y == 3 else 'greenhouse_glass'))
                p.no_furniture.add((x, z))
            p.set(x, G + 4, z, M + ('greenhouse_frame' if edge or x == x0 + w // 2 else 'greenhouse_glass'))
    gx = x0 + w // 2
    for y in (1, 2):
        p.set(gx, G + y, z0 + d - 1, None)
        p.keep.add((gx, G + y, z0 + d - 1))
    for z in range(z0 + 1, z0 + d - 2):
        for x, name in ((x0 + 1, 'grow_bed'), (x0 + w - 2, 'grow_bed')):
            p.mod(name if z % 3 else 'seed_trays', x, G + 1, z, 'east' if x == x0 + 1 else 'west')
            p.keep.add((x, G + 1, z))
    p.mod('watering_cans', gx, G + 1, z0 + 1, 'south')
    p.mod('soil_bags', gx + 1, G + 1, z0 + d - 2, 'north')


def helipad(p, cx, cz):
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            dist = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
            if dist <= 6.4:
                p.set(x, G, z, 'yellow_concrete' if dist > 5.4 else 'gray_concrete')
                p.no_furniture.add((x, z))
    for z in range(cz - 3, cz + 4):
        p.set(cx - 2, G, z, 'white_concrete')
        p.set(cx + 2, G, z, 'white_concrete')
    for x in range(cx - 1, cx + 2):
        p.set(x, G, cz, 'white_concrete')


def props(p, items):
    for name, x, z, f in items:
        p.prop(name, x, z, f)


def lot(p, name, x0, z0, w, d):
    box = (x0, z0, x0 + w - 1, z0 + d - 1)
    for other, (a0, b0, a1, b1) in p.lots:
        if box[0] <= a1 and a0 <= box[2] and box[1] <= b1 and b0 <= box[3]:
            raise ValueError('%s overlaps %s' % (name, other))
    p.lots.append((name, box))


def build():
    p = Campus()
    p.lots = []
    for x0, z0 in ((6, 6), (85, 6), (6, 85), (85, 85), (39, 85), (52, 85)):
        lot(p, 'tower', x0 - 1, z0 - 1, 7, 7)
    for name, x0, z0, w, d in (('lab', 30, 8, 36, 27), ('armory', 9, 13, 13, 8), ('store_w', 9, 23, 9, 5), ('workshop', 9, 30, 9, 5), ('pit', 19, 26, 5, 5),
                               ('medical', 72, 11, 11, 17), ('clinic', 74, 29, 13, 8), ('mess', 8, 59, 15, 12), ('farm_a', 8, 74, 11, 10), ('farm_b', 20, 74, 11, 10),
                               ('greenhouse', 31, 75, 7, 10), ('helipad', 69, 71, 15, 15), ('depot', 54, 59, 15, 11), ('quarters', 73, 59, 11, 9),
                               ('camp_a', 86, 61, 3, 3), ('camp_b', 86, 66, 3, 3), ('store_e', 59, 86, 9, 5)):
        lot(p, name, x0, z0, w, d)
    for x0 in (8, 26, 54, 72):
        lot(p, 'cabin', x0, 37, 16, 8)
        lot(p, 'cabin', x0, 46, 16, 8)
    ground(p)
    perimeter(p)
    for x0, z0, f in ((6, 6, 'north'), (85, 6, 'north'), (6, 85, 'south'), (85, 85, 'south'), (39, 85, 'south'), (52, 85, 'south')):
        tower(p, x0, z0, f)
    lab(p)

    armory(p, 9, 13)
    store(p, 9, 23, 'blue')
    canopy(p, 9, 30, 9, 5, 'olive')
    props(p, [('military_workbench', 10, 31, 'south'), ('generator', 12, 31, 'south'), ('oil_drum', 14, 31, 'north'), ('oil_drum', 15, 31, 'north'),
              ('jerry_can', 16, 31, 'north'), ('supply_crate_green', 10, 33, 'north'), ('hose_reel', 16, 33, 'north')])
    pit(p, 19, 26)
    p.park('military_jeep', 21, 14, 'south')

    room = tent(p, 72, 11, 11, 17, 'white', 'h', door='south', floor='smooth_stone')
    fit(p, room)
    cabin(p, 74, 29, 2, 'south', kinds='XN', width=6, depth=7, loot=MED)
    p.mount('sign_field_hospital', 79, G + 3, 36, 'south')

    for x0 in (8, 26):
        cabin(p, x0, 37, 3, 'south')
        cabin(p, x0, 47, 3, 'north')
    for x0 in (54, 72):
        cabin(p, x0, 37, 3, 'south')
        cabin(p, x0, 47, 3, 'north')
    p.mount('sign_housing', 16, G + 3, 44, 'south')
    p.mount('sign_housing', 62, G + 3, 44, 'south')
    for x in (12, 20, 30, 38, 58, 66, 76, 84):
        p.prop('wooden_bench', x, 45, 'north')
    for x in (16, 34, 62, 80):
        p.set(x, G + 1, 45, 'flowering_azalea')
        p.no_furniture.add((x, 45))

    room = tent(p, 8, 59, 15, 12, 'tan', 'Q', door='east', floor='spruce_planks')
    p.base_loot = SUPPLY
    fit_out(p, room)
    props(p, [('field_kitchen', 9, 72, 'north'), ('food_containers', 11, 72, 'north'), ('water_jugs', 12, 72, 'north'), ('ibc_tank', 14, 72, 'north'),
              ('folding_table', 18, 74, 'north'), ('folding_chair', 18, 75, 'north'), ('folding_table', 21, 74, 'north'), ('folding_chair', 21, 75, 'north'),
              ('wooden_bench', 26, 60, 'south'), ('wooden_bench', 30, 60, 'south'), ('trash_bin', 28, 60, 'south')])
    farm(p, 9, 75, 9, 8, ['wheat', 'carrots', 'potatoes'])
    farm(p, 21, 75, 9, 8, ['potatoes', 'wheat', 'beetroots'])
    greenhouse(p, 31, 75, 7, 10)
    props(p, [('wheelbarrow', 39, 80, 'north'), ('large_planter', 28, 64, 'north'), ('large_planter', 32, 64, 'north'),
              ('portable_toilet', 38, 59, 'south'), ('portable_toilet', 40, 59, 'south'), ('portable_sink', 42, 59, 'south'), ('notice_board', 44, 58, 'east'),
              ('loudspeaker_pole', 51, 58, 'west')])
    p.tree(36, 66, 6)
    p.tree(29, 69, 5)
    p.bush(40, 68, 2)

    helipad(p, 76, 78)
    room = tent(p, 54, 59, 15, 11, 'olive', 'J', door='west', floor='smooth_stone')
    p.base_loot = SUPPLY
    fit_out(p, room)
    room = tent(p, 73, 59, 11, 9, 'olive', 'Y', door='south', floor='spruce_planks')
    p.base_loot = HOME
    fit_out(p, room)
    for x, z, name in ((87, 62, 'camp_tent_olive'), (87, 67, 'camp_tent_blue')):
        p.big(name, x, z, 'west', [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)])
    p.park('military_truck', 55, 77, 'north')
    p.park('military_truck', 59, 77, 'north')
    p.park('military_jeep', 63, 78, 'north')
    p.park('ambulance', 67, 77, 'north')
    store(p, 59, 86, 'orange')
    props(p, [('relief_pallet', 60, 84, 'north'), ('relief_boxes', 61, 84, 'north'), ('supply_crate_blue', 63, 84, 'north'), ('oil_drum', 65, 84, 'north'),
              ('jerry_can', 66, 84, 'north'), ('portable_floodlight', 71, 74, 'east'), ('portable_floodlight', 87, 74, 'west')])

    for z in range(38, 92, 8):
        for x, f in ((45, 'east'), (50, 'west')):
            if not road(x, z) and not (54 <= z <= 56):
                p.prop('street_lamp', x, z, f)
    for x in (14, 32, 60, 78):
        p.prop('street_lamp', x, 53, 'south')
        p.prop('street_lamp', x + 4, 57, 'north')
    for x, z in ((28, 36), (67, 36)):
        p.prop('street_lamp', x, z, 'south')
    p.tree(27, 12, 6)
    p.tree(67, 31, 5)
    p.bush(28, 30, 2)
    p.bush(66, 11, 2)
    return p


def finish(p):
    p.weeds(0.05)
    p.entry = (47, G + 1, 89)
    p.validate(ground_y=G - 2, verbose=False)
    p.finish(verbose=True)
    for pos, (name, props) in list(p.blocks.items()):
        if name.endswith(('lab_console', 'lab_console_broken')) and props.get('facing') in OPP:
            p.blocks[pos] = (name, dict(props, facing=OPP[props['facing']]))
    report = p.check()
    sx, sy, sz = p.size
    for x in range(sx):
        for z in range(sz):
            for y in range(G + 1, sy):
                if (x, y, z) not in p.blocks:
                    p.blocks[(x, y, z)] = ('air', {})
    Struct.save(p, os.path.join(DATA, 'structure', 'professor_zone.nbt'))
    return report


def render(p):
    os.makedirs(PREV, exist_ok=True)
    whole = Struct(N, SY + 2, N)
    for (x, y, z), b in p.blocks.items():
        if b[0] not in ('air', 'jigsaw') and y >= G:
            whole.blocks[(x, y - G, z)] = b
    for yaw, name in ((145, 'a'), (-35, 'b')):
        whole.render(os.path.join(PREV, 'prof_whole_%s.png' % name), yaw=yaw, pitch=40, scale=11, size=(2000, 1500))


if __name__ == '__main__':
    campus = build()
    print(finish(campus))
    render(campus)
