import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import lib
from arch import Grid, Room, Site, furnish
from city_lib import shatter, vines
from kit import DATA, HORIZ, OPP, PREV, STEP, VEHICLE_SIZES, Struct, full, turn

M = 'deadmeridian:'
NS = M
ROOT = 'quarantine/'
G = 8
WALL_H = 20
CLEAR = 10
HOUSE = NS + 'chests/house'
CITY = NS + 'chests/city'
STORE = NS + 'chests/city_store'
MEDICAL = NS + 'chests/nuclear_medical'
QUARTERS = NS + 'chests/nuclear_quarters'
SUPPLY = NS + 'chests/nuclear_storage'
POLICE = NS + 'chests/city_police'
RARE = NS + 'chests/boss_arena'
PANEL = M + 'concrete_panel'
STAINED = M + 'concrete_panel_stained'
CRACKED = M + 'concrete_panel_cracked'
HAZARD = M + 'concrete_panel_hazard'
MOSSY = M + 'concrete_panel_mossy'
CANVAS = {c: M + 'tent_canvas_' + c for c in ('olive', 'white', 'tan', 'blue')}
TORN = {'olive': M + 'torn_tent_canvas_olive', 'white': M + 'torn_tent_canvas_white', 'tan': M + 'torn_tent_canvas_olive', 'blue': M + 'torn_tent_canvas_white'}
LITTER = ['debris', 'dead_leaves', 'dead_leaves', 'scattered_papers', 'broken_glass', 'blood_pool', 'scattered_id_cards', 'shell_casings']
WRECKS = ['sedan_crashed', 'sedan_burnt', 'hatchback_stripped', 'hatchback_overgrown', 'taxi', 'sedan_blue', 'suv_black', 'police_car']
BODIES = ['corpse_bitten', 'corpse_legless', 'corpse_torso', 'corpse_skeleton', 'body_bag', 'corpse_patient', 'corpse_soldier']
BUILT = {}

lib.COLORS.update({
    PANEL: (119, 121, 113), STAINED: (104, 104, 96), CRACKED: (110, 111, 104), HAZARD: (150, 136, 84), MOSSY: (98, 110, 82),
    CANVAS['olive']: (98, 107, 80), CANVAS['white']: (208, 206, 194), CANVAS['tan']: (168, 150, 116), CANVAS['blue']: (74, 106, 140),
    M + 'torn_tent_canvas_olive': (84, 92, 70), M + 'torn_tent_canvas_white': (186, 184, 172), M + 'prefab_panel': (196, 198, 190), M + 'corrugated_panel': (122, 96, 80),
    M + 'camp_tent_olive': (98, 107, 80), M + 'camp_tent_blue': (74, 106, 140), M + 'camp_tent_orange': (188, 106, 52), M + 'portable_toilet': (58, 104, 142),
    M + 'field_bed': (214, 214, 206), M + 'field_bed_bloody': (170, 110, 100), M + 'camp_cot_olive': (98, 107, 80), M + 'camp_cot_blue': (74, 106, 140),
    M + 'ibc_tank': (214, 216, 208), M + 'supply_crate_green': (120, 112, 78), M + 'supply_crate_blue': (100, 110, 120), M + 'relief_pallet': (200, 200, 194),
    M + 'relief_boxes': (172, 138, 96), M + 'medical_crate': (208, 206, 194), M + 'privacy_screen': (168, 196, 180), M + 'privacy_screen_stained': (150, 150, 140),
    M + 'folding_table': (168, 150, 116), M + 'folding_chair': (98, 107, 80), M + 'portable_floodlight': (193, 163, 79), M + 'notice_board': (150, 116, 78),
    M + 'exam_table': (92, 118, 116), M + 'field_kitchen': (150, 152, 150), M + 'food_containers': (98, 107, 80), M + 'sandbag': (150, 136, 100),
    M + 'barbed_wire': (90, 90, 92), M + 'concrete_barrier': (168, 166, 160), M + 'claw_marks': (40, 40, 40), 'white_terracotta': (210, 178, 161),
    'yellow_terracotta': (186, 133, 35), 'light_gray_terracotta': (135, 107, 98), 'spruce_planks': (114, 84, 48), 'cyan_terracotta': (87, 91, 91),
    'smooth_stone': (158, 158, 158), 'andesite': (136, 136, 136), 'stone_bricks': (122, 121, 122), 'terracotta': (152, 94, 67), 'red_terracotta': (143, 61, 47),
})


class Zone(Site):
    def __init__(self, name, sx, sz, seed, sy=34):
        super().__init__(ROOT + name, sx, G + sy, sz, seed)
        self.name = name
        self.loot = HOUSE
        self.jigs = []

    def ground(self, fn):
        sx, _, sz = self.size
        for x in range(sx):
            for z in range(sz):
                self.set(x, G - 2, z, 'stone')
                self.set(x, G - 1, z, 'dirt')
                self.set(x, G, z, fn(x, z))

    def found(self, x, z):
        for y in range(G - 2):
            self.set(x, y, z, 'stone' if self.n(x + y, z, 3, 5) < 0.72 else 'cobblestone')
        self.set(x, G - 1, z, 'stone')

    def field(self, x, z):
        n = self.n(x, z, 6, 41)
        return 'grass_block' if n < 0.6 else 'coarse_dirt' if n < 0.8 else 'podzol' if n < 0.9 else 'moss_block'

    def pave(self, x, z, kind='road'):
        n = self.n(x, z, 4, 31)
        m = self.n(x, z, 1.5, 32)
        if kind == 'road':
            b = 'coarse_dirt' if n > 0.9 else 'gravel' if n > 0.85 else 'cyan_terracotta' if m > 0.7 else 'gray_concrete'
        elif kind == 'slab':
            b = 'grass_block' if n > 0.9 else 'andesite' if m > 0.78 else 'smooth_stone' if (x // 4 + z // 4) % 2 else 'light_gray_concrete'
        elif kind == 'walk':
            b = 'mossy_stone_bricks' if n > 0.74 else 'cracked_stone_bricks' if m > 0.74 else 'stone_bricks'
        else:
            b = 'gravel' if n < 0.45 else 'coarse_dirt' if n < 0.8 else 'dirt'
        self.set(x, G, z, 'cobblestone' if b == 'gravel' and self.get(x, G - 1, z) is None else b)

    def area(self, x0, z0, x1, z1, kind):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if self.inside(x, z):
                    self.pave(x, z, kind)

    def open(self, x, z, y=None):
        y = G + 1 if y is None else y
        return self.inside(x, z) and self.get(x, y, z) is None and (x, y, z) not in self.keep and (x, z) not in self.no_furniture and full(self.get(x, y - 1, z))

    def park(self, name, x, z, facing):
        y = G + 1
        w, h, length = VEHICLE_SIZES[name]
        cells = []
        for k in range(length):
            for i in range(w):
                ox, oz = turn(facing, i - (w - 1) // 2, k)
                cells.append((x + ox, z + oz))
        if any(not self.open(cx, cz, y) for cx, cz in cells):
            return False
        self.vehicle(name, x, y, z, facing)
        self.no_furniture |= set(cells)
        return True

    def prop(self, name, x, z, facing=None, y=None):
        y = G + 1 if y is None else y
        if not self.open(x, z, y):
            return False
        self.mod(name, x, y, z, facing or self.R.choice(HORIZ))
        self.keep.add((x, y, z))
        self.no_furniture.add((x, z))
        return True

    def big(self, name, x, z, facing, cells):
        spots = [(x + turn(facing, dx, dz)[0], z + turn(facing, dx, dz)[1]) for dx, dz in cells]
        if any(not self.open(cx, cz) for cx, cz in spots):
            return False
        self.mod(name, x, G + 1, z, facing)
        self.keep.add((x, G + 1, z))
        self.no_furniture |= set(spots)
        return True

    def litter(self, count, box=None, items=LITTER):
        sx, _, sz = self.size
        x0, z0, x1, z1 = box or (1, 1, sx - 2, sz - 2)
        for _ in range(count):
            x, z = self.R.randint(x0, x1), self.R.randint(z0, z1)
            if self.open(x, z):
                self.mod(self.R.choice(items), x, G + 1, z, self.R.choice(HORIZ))

    def weeds(self, rate=0.2):
        sx, sy, sz = self.size
        for x in range(sx):
            for z in range(sz):
                if self.get(x, G, z) in ('grass_block', 'moss_block', 'podzol') and self.get(x, G + 1, z) is None and (x, G + 1, z) not in self.keep and self.chance(rate):
                    self.set(x, G + 1, z, self.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'dandelion', 'dead_bush']))

    def bush(self, x, z, r=2):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                for dy in range(0, r + 1):
                    if dx * dx + dz * dz + dy * dy * 2 <= r * r + self.R.random() and self.get(x + dx, G + 1 + dy, z + dz) is None and self.inside(x + dx, z + dz):
                        self.set(x + dx, G + 1 + dy, z + dz, 'azalea_leaves' if self.chance(0.4) else 'oak_leaves', persistent='true', distance='7', waterlogged='false')
                        self.no_furniture.add((x + dx, z + dz))

    def tree(self, x, z, h=6):
        if not self.open(x, z):
            return
        for y in range(G + 1, G + 1 + h):
            self.set(x, y, z, 'oak_log', axis='y')
        self.no_furniture.add((x, z))
        top = G + h
        for dy in range(-2, 2):
            r = 2 if dy < 0 else 1
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if (abs(dx) == r and abs(dz) == r and self.chance(0.6)) or not self.inside(x + dx, z + dz):
                        continue
                    if self.get(x + dx, top + dy, z + dz) is None:
                        self.set(x + dx, top + dy, z + dz, 'oak_leaves', persistent='true', distance='7', waterlogged='false')

    def wrap(self, entry, tufts=0.2):
        self.weeds(tufts)
        self.entry = entry
        self.validate(ground_y=G - 2, verbose=False)
        self.finish(verbose=False)
        report = self.check() if entry else {'rooms': 0, 'bad': [], 'connections': '-', 'decor': '-'}
        sx, sy, sz = self.size
        tops = {}
        for (x, y, z), b in self.blocks.items():
            if b[0] != 'air':
                tops[(x, z)] = max(tops.get((x, z), 0), y)
        for x in range(sx):
            for z in range(sz):
                for y in range(G + 1, sy):
                    if (x, y, z) not in self.blocks:
                        self.blocks[(x, y, z)] = ('air', {})
        for x, y, z, front, name, pool in self.jigs:
            self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': NS + 'quar_' + name, 'target': NS + 'quar_' + name,
                                   'pool': NS + ROOT + pool if pool else 'minecraft:empty', 'joint': 'aligned', 'final_state': 'minecraft:air',
                                   'selection_priority': 0, 'placement_priority': 0}
            self.set(x, y, z, 'jigsaw', orientation=front + '_up')
        os.makedirs(os.path.join(DATA, 'structure', ROOT), exist_ok=True)
        Struct.save(self, os.path.join(DATA, 'structure', self.path + '.nbt'))
        BUILT[self.name] = self
        bad = report.get('bad') or []
        print('%-10s %3dx%2dx%3d rooms %2d bad %d conn %s decor %s' % (self.name, sx, sy, sz, report.get('rooms', 0), len(bad), report.get('connections'), report.get('decor')),
              bad if bad else '')
        return report


def skin_block(p, k, y, h):
    if k % 8 == 0:
        return 'gray_concrete'
    tone = p.n(k // 8 * 13, 3, 1, 77)
    n = p.n(k, y, 3, 78)
    if y <= 2:
        return MOSSY if n > 0.42 else STAINED
    if y >= h - 1:
        return STAINED
    if n > 0.9:
        return CRACKED
    if tone < 0.28:
        return 'light_gray_concrete'
    if tone > 0.74:
        return STAINED if n > 0.35 else PANEL
    return PANEL


def wall(p, a, b, inward, h=WALL_H, thick=3, wire=True, gaps=(), piers=True):
    (x0, z0), (x1, z1) = a, b
    ix, iz = inward
    n = max(abs(x1 - x0), abs(z1 - z0)) + 1
    sx, sz = ((x1 > x0) - (x1 < x0)), ((z1 > z0) - (z1 < z0))
    for k in range(n):
        x, z = x0 + sx * k, z0 + sz * k
        key = x if sx else z
        if any(lo <= key <= hi for lo, hi in gaps):
            continue
        notch = p.n(key, 9, 5, 91)
        top = h - (2 if notch > 0.9 else 1 if notch > 0.82 else 0)
        for t in range(thick):
            cx, cz = x + ix * t, z + iz * t
            if not p.inside(cx, cz):
                continue
            p.found(cx, cz)
            for y in range(1, top + 1):
                p.set(cx, G + y, cz, skin_block(p, key, y, h) if t in (0, thick - 1) else 'stone')
            p.no_furniture.add((cx, cz))
        if piers and key % 8 == 0:
            cx, cz = x + ix * thick, z + iz * thick
            if p.inside(cx, cz):
                p.found(cx, cz)
                for y in range(1, h - 4):
                    p.set(cx, G + y, cz, 'gray_concrete' if y > 2 else MOSSY)
                p.slab(cx, G + h - 4, cz, 'smooth_stone_slab')
                p.no_furniture.add((cx, cz))
        if wire and top == h:
            cx, cz = x + ix * (thick // 2), z + iz * (thick // 2)
            if key % 6 == 3:
                p.set(x, G + h + 1, z, 'andesite_wall')
            if p.n(key, 2, 4, 93) < 0.8:
                p.mod('barbed_wire', cx, G + h + 1, cz, 'north' if sx else 'east')


def clear(p, x0, z0, x1, z1, y0, y1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                p.set(x, y, z, None)


def tower(p, x0, z0, door, h=WALL_H, loot=POLICE):
    for x in range(x0, x0 + 7):
        for z in range(z0, z0 + 7):
            p.found(x, z)
            p.no_furniture.add((x, z))
            ring = x in (x0 + 1, x0 + 5) or z in (z0 + 1, z0 + 5)
            inner = x0 + 1 <= x <= x0 + 5 and z0 + 1 <= z <= z0 + 5
            p.set(x, G, z, 'gray_concrete')
            if inner:
                for y in range(1, h + 1):
                    if ring:
                        p.set(x, G + y, z, skin_block(p, x + z, y, h))
                    else:
                        p.set(x, G + y, z, None)
                        p.keep.add((x, G + y, z))
            p.set(x, G + h + 1, z, 'smooth_stone')
            edge = x in (x0, x0 + 6) or z in (z0, z0 + 6)
            if edge:
                corner = x in (x0, x0 + 6) and z in (z0, z0 + 6)
                p.set(x, G + h + 2, z, 'gray_concrete')
                for y in (3, 4):
                    p.set(x, G + h + y, z, 'gray_concrete' if corner else 'glass_pane')
            p.set(x, G + h + 5, z, 'gray_concrete' if edge else 'smooth_stone')
    cx, cz = x0 + 3, z0 + 3
    dx, dz = STEP[door]
    for y in (1, 2):
        p.set(cx + dx * 2, G + y, cz + dz * 2, None)
        p.keep.add((cx + dx * 2, G + y, cz + dz * 2))
    lx, lz = cx - dx, cz - dz
    for y in range(1, h + 2):
        p.set(lx, G + y, lz, 'ladder', facing=door, waterlogged='false')
        p.keep.add((lx, G + y, lz))
    p.set(lx, G + h + 1, lz, 'ladder', facing=door, waterlogged='false')
    for ox, oz in ((0, 0), (dx, dz)):
        if (ox, oz) != (0, 0):
            p.set(cx + ox, G + h + 1, cz + oz, 'smooth_stone')
    p.set(cx, G + h + 1, cz, None)
    p.keep.add((cx, G + h + 1, cz))
    p.set(cx, G + h + 1, cz, 'smooth_stone')
    p.mod('searchlight', cx, G + h + 6, cz, door)
    p.chest(x0 + 1 if lx != x0 + 1 else x0 + 5, G + h + 2, z0 + 1 if lz != z0 + 1 else z0 + 5, door, loot)
    p.mod('corpse_soldier', cx + dz * 1, G + h + 2, cz + dx * 1, door)
    p.keep.add((cx + dz, G + h + 2, cz + dx))


def tent(p, x0, z0, w, d, color, kind, door='south', torn=0.0, collapsed=False, floor='coarse_dirt'):
    along_z = door in ('north', 'south')
    span, run = (w, d) if along_z else (d, w)
    ridge = min(3 + (span - 1) // 2, 8)
    canvas, rag = CANVAS[color], TORN[color]

    def height(i):
        return min(3 + min(i, span - 1 - i), ridge)
    cells = set()
    for i in range(span):
        for j in range(run):
            x, z = (x0 + i, z0 + j) if along_z else (x0 + j, z0 + i)
            p.set(x, G, z, floor if p.n(x, z, 3, 55) < 0.8 else 'coarse_dirt')
            hh = height(i)
            if collapsed and j > run * 0.45:
                hh = max(1, hh - int((j - run * 0.45) * 0.9))
            low = min(height(max(0, i - 1)), height(min(span - 1, i + 1)))
            side = i in (0, span - 1)
            end = j in (0, run - 1)
            gone = p.n(x, z, 2.5, 57) < torn
            start = 1 if side or end else min(hh, low + 1)
            if collapsed and j > run * 0.45:
                start = hh if not side else 1
            for y in range(start, hh + 1):
                roof = y >= min(hh, low + 1) and not side
                if gone and roof and not end:
                    if p.chance(0.5):
                        p.set(x, G + y, z, rag)
                    continue
                p.set(x, G + y, z, canvas)
            if not side and not end and not (collapsed and j > run * 0.45):
                cells.add((x, z))
            else:
                p.no_furniture.add((x, z))
    mid = span // 2
    ends = {'south': run - 1, 'north': 0, 'east': run - 1, 'west': 0}[door]
    gates = []
    for i in (mid - 1, mid, mid + 1):
        x, z = (x0 + i, z0 + ends) if along_z else (x0 + ends, z0 + i)
        for y in (1, 2, 3):
            p.set(x, G + y, z, None)
            p.keep.add((x, G + y, z))
        gates.append((x, z))
    for j in (1, run // 2, run - 2):
        if collapsed and j > run * 0.45:
            continue
        x, z = (x0 + mid, z0 + j) if along_z else (x0 + j, z0 + mid)
        if j != run // 2:
            continue
        for y in range(1, ridge):
            p.set(x, G + y, z, 'spruce_fence')
        p.no_furniture.add((x, z))
        cells.discard((x, z))
    room = Room(kind, G, ridge, cells)
    room.doors = 1
    room.gates = gates
    dx, dz = STEP[OPP[door]]
    for gx, gz in gates:
        for k in (1, 2):
            c = (gx + dx * k, gz + dz * k)
            if c in cells:
                room.clear.add(c)
    p.no_furniture |= room.clear
    p.rooms.append(room)
    return room


def long_item(p, room, name, x, z, facing):
    ox, oz = turn(facing, 0, 1)
    if not p.fits(room, [(x, z), (x + ox, z + oz)]):
        return False
    p.item(room, name, x, z, facing)
    p.no_furniture.add((x + ox, z + oz))
    p.keep.add((x + ox, room.y + 1, z + oz))
    return True


def tall_item(p, room, name, x, z, facing, height=2):
    if not p.fits(room, [(x, z)]) or any(p.get(x, room.y + 1 + k, z) is not None for k in range(1, height)):
        return False
    p.item(room, name, x, z, facing)
    for k in range(1, height):
        p.keep.add((x, room.y + 1 + k, z))
    return True


def beds(p, room, names, extras, rate=0.85, gap=2):
    last = {}
    count = 0
    for x, z, f in p.ring(room):
        key = (f, x if f in ('north', 'south') else z)
        line = (f, z if f in ('north', 'south') else x)
        if abs(last.get(line, -99) - key[1]) < gap or not p.chance(rate):
            continue
        if long_item(p, room, p.R.choice(names), x, z, OPP[f]):
            last[line] = key[1]
            count += 1
            sx, sz = (1, 0) if f in ('north', 'south') else (0, 1)
            extra = p.R.choice(extras)
            if extra and p.fits(room, [(x + sx, z + sz)]):
                if extra in ('privacy_screen', 'privacy_screen_stained', 'patient_monitor'):
                    tall_item(p, room, extra, x + sx, z + sz, 'east' if f in ('north', 'south') and extra.startswith('privacy') else f)
                else:
                    p.item(room, extra, x + sx, z + sz, f)
    return count


def fit_out(p, room):
    kind = room.kind
    x0, z0, x1, z1 = p.bounds(room)
    if kind == 'W':
        p.loot = MEDICAL
        beds(p, room, ['field_bed', 'field_bed', 'field_bed_bloody'], ['iv_stand', 'privacy_screen', 'patient_monitor', None, 'iv_stand', 'privacy_screen_stained', 'medical_cart'], gap=3)
        p.wall_run(room, ['medical_crate', None, 'wheelchair', None, 'chest', None, 'trash_bin', None], rate=0.5, limit=5)
        p.mess(room, papers=2, blood=4, bodies=1)
    elif kind == 'X':
        p.loot = MEDICAL
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        long_item(p, room, 'exam_table', cx, cz - 1, 'north')
        tall_item(p, room, 'privacy_screen', cx + 2, cz, 'east')
        p.wall_run(room, ['medical_cart', 'locker', None, 'kitchen_sink', 'filing_cabinet', None, 'chest', 'iv_stand', None], rate=0.85, limit=6)
        p.lights(room)
        p.mess(room, papers=2, blood=2, bodies=1)
    elif kind == 'P':
        p.loot = MEDICAL
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]) and p.chance(0.85):
                    p.item(room, 'store_shelf', x, z, 'east')
        p.wall_run(room, ['medical_crate', 'medical_crate', None, 'fridge', 'chest', None, 'locker', None], rate=0.8)
        p.lights(room)
        p.mess(room, papers=2, blood=1, bodies=0)
    elif kind == 'Y':
        p.loot = HOUSE
        beds(p, room, ['camp_cot_olive', 'camp_cot_blue'], ['duffel_bag', 'suitcase', 'blanket_pile', None, 'water_jugs', None, 'backpack'], gap=2)
        p.mess(room, papers=1, blood=1, bodies=1)
        if p.chance(0.5):
            p.wall_run(room, ['chest'], rate=1.0, limit=1)
    elif kind == 'Q':
        p.loot = STORE
        for z in range(z0 + 3, z1 - 1, 4):
            for x in range(x0 + 2, x1 - 1, 4):
                if p.fits(room, [(x, z), (x, z - 1), (x, z + 1)]) and p.chance(0.85):
                    p.item(room, 'folding_table', x, z)
                    p.item(room, 'folding_chair', x, z - 1, 'south')
                    if p.chance(0.7):
                        p.item(room, 'folding_chair', x, z + 1, 'north')
        p.wall_run(room, ['field_kitchen', 'food_containers', 'food_containers', None, 'water_jugs', 'trash_bin', None, 'chest', None, 'relief_boxes'], rate=0.8, limit=9)
        p.mess(room, papers=1, blood=1, bodies=1)
    elif kind in 'TR':
        p.loot = MEDICAL if kind == 'T' else CITY
        along_z = z1 - z0 >= x1 - x0
        for k in range((z0 if along_z else x0) + 3, (z1 if along_z else x1) - 1, 4):
            x, z = ((x0 + x1) // 2, k) if along_z else (k, (z0 + z1) // 2)
            sx, sz = (1, 0) if along_z else (0, 1)
            if p.fits(room, [(x, z), (x + sx, z + sz), (x - sx, z - sz)]):
                p.item(room, 'folding_table', x, z)
                p.item(room, 'folding_chair', x + sx, z + sz, 'west' if along_z else 'north')
                p.item(room, 'scattered_papers' if kind == 'R' else 'scattered_papers', x, z, 'north', dy=2)
        extras = ['medical_crate', 'medical_cart', None, 'wheelchair', 'iv_stand', None, 'chest', 'trash_bin', None] if kind == 'T' else \
            ['filing_cabinet', 'suitcase', None, 'duffel_bag', 'filing_cabinet', None, 'chest', 'suitcase', None, 'relief_boxes']
        p.wall_run(room, extras, rate=0.75, limit=10)
        cells = sorted(room.cells)
        for _ in range(8 if kind == 'R' else 3):
            x, z = p.R.choice(cells)
            if p.fits(room, [(x, z)]) and kind == 'R':
                p.item(room, 'scattered_id_cards', x, z, p.R.choice(HORIZ))
        p.mess(room, papers=3, blood=2, bodies=1)
    elif kind == 'J':
        p.loot = SUPPLY
        for x in range(x0 + 1, x1, 2):
            for z in range(z0 + 2, z1 - 1, 3):
                if p.fits(room, [(x, z)]) and p.chance(0.7):
                    name = p.R.choice(['supply_crate_green', 'supply_crate_blue', 'relief_pallet', 'relief_pallet', 'relief_boxes', 'ibc_tank', 'medical_crate'])
                    p.item(room, name, x, z, p.R.choice(HORIZ))
                    if name.startswith('supply_crate') and p.chance(0.35):
                        p.mod(name, x, room.y + 2, z, p.R.choice(HORIZ))
        p.wall_run(room, ['chest', None, 'blanket_pile', None, 'water_jugs', None, 'food_containers', None], rate=0.7, limit=6)
        p.lights(room, step=6)
        p.mess(room, papers=1, blood=1, bodies=0)
    elif kind == 'N':
        p.loot = POLICE
        p.wall_run(room, ['radio_station', 'radio_rack', 'control_panel', None, 'filing_cabinet', 'locker', None, 'chest'], rate=0.9, limit=7)
        p.station(room, (x0 + x1) // 2, (z0 + z1) // 2, 'south')
        p.lights(room)
        p.mess(room, papers=3, blood=1, bodies=1)
    elif kind == 'Z':
        p.loot = MEDICAL
        p.wall_run(room, ['locker', 'portable_sink', 'hazard_barrel', None, 'locker', 'portable_sink', 'chest', None, 'body_bag'], rate=0.9, limit=8)
        p.lights(room)
        p.mess(room, papers=1, blood=3, bodies=1)
    else:
        p.loot = QUARTERS if kind in 'UkKG' else p.base_loot
        furnish(p, room)


def reopen(p, x0, z0, y, grid, door='spruce_door'):
    w, d = grid.w, grid.d
    for r, row in enumerate(grid.rows):
        for c, ch in enumerate(row):
            if ch not in 'DO' or not (r in (0, d - 1) or c in (0, w - 1)):
                continue
            x, z = x0 + c, z0 + r
            for dy in range(1, 4 if ch == 'O' else 3):
                p.set(x, y + dy, z, None)
                p.keep.add((x, y + dy, z))
            if ch == 'D':
                facing = 'north' if r == 0 else 'south' if r == d - 1 else 'west' if c == 0 else 'east'
                p.door(x, y + 1, z, facing, open_=p.chance(0.5), block=door)


def building(p, x0, z0, plans, h, wall, band, floor='spruce_planks', inner='white_terracotta', door='spruce_door', roof='flat', roofing='dark_oak_stairs',
             stair=None, loot=HOUSE, solid='', floors=None, glass='glass_pane', style='punched'):
    p.base_loot = loot
    w, d = plans[0].w, plans[0].d
    box = (x0, z0, x0 + w - 1, z0 + d - 1)
    rooms = []
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.found(x, z) if x in (box[0], box[2]) or z in (box[1], box[3]) else None
    for k, grid in enumerate(plans):
        y = G + k * h
        rooms += p.storey(y, h, x0, z0, grid, wall=inner, floor=floor, door=door, floors=floors)
        p.skin(box, y, h, wall, glass, band, solid=solid, style=style)
        reopen(p, x0, z0, y, grid, door)
    top = G + len(plans) * h
    if stair:
        c, r, lane, length = stair
        p.ustair(x0 + c, z0 + r, [(G + k * h, h) for k in range(len(plans) - 1)], lane, length)
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (box[0], box[2]) or z in (box[1], box[3])
            p.set(x, top, z, band if edge else 'smooth_stone')
            p.no_furniture.add((x, z)) if edge else None
            if roof == 'flat' and edge:
                p.set(x, top + 1, z, wall)
    if roof == 'gable':
        along_z = d >= w
        span = w if along_z else d
        for i in range(span // 2 + 1):
            for j in range(-1, (d if along_z else w) + 1):
                a = (x0 - 1 + i, z0 + j) if along_z else (x0 + j, z0 - 1 + i)
                b = (x0 + w - i, z0 + j) if along_z else (x0 + j, z0 + d - i)
                p.stairs(a[0], top + i, a[1], 'east' if along_z else 'south', block=roofing)
                p.stairs(b[0], top + i, b[1], 'west' if along_z else 'north', block=roofing)
            if i:
                for j in (0, (d if along_z else w) - 1):
                    for t in range(i, span - i):
                        x, z = (x0 + t, z0 + j) if along_z else (x0 + j, z0 + t)
                        p.set(x, top + i, z, wall)
    for room in rooms:
        fit_out(p, room)
    return rooms, top


def shell(w, d, fill='c'):
    g = Grid(w, d, fill)
    g.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    return g


def prefab(p, x0, z0, w, d, kind, door, loot=HOUSE, h=4):
    grid = shell(w, d, kind)
    grid.put('D', door)
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.set(x, G, z, 'smooth_stone')
    rooms = p.storey(G, h, x0, z0, grid, wall=M + 'prefab_panel', floor='smooth_stone', door='iron_door')
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.set(x, G + h, z, M + 'corrugated_panel')
            p.no_furniture.add((x, z)) if x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1) else None
    for c in range(2, w - 2, 3):
        for z in (z0, z0 + d - 1):
            if grid.rows[z - z0][c] == '#':
                p.set(x0 + c, G + 2, z, 'glass_pane')
    p.base_loot = loot
    for room in rooms:
        fit_out(p, room)
    return rooms


def scatter(p, items, box, count):
    x0, z0, x1, z1 = box
    done = 0
    for _ in range(count * 6):
        if done >= count:
            break
        x, z = p.R.randint(x0, x1), p.R.randint(z0, z1)
        if p.prop(p.R.choice(items), x, z):
            done += 1


def barricade(p, x0, z0, x1, z1, gap=None, wire=True):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            key = x if x1 > x0 else z
            if gap and gap[0] <= key <= gap[1]:
                continue
            if p.open(x, z):
                p.mod('concrete_barrier', x, G + 1, z, 'north' if x1 > x0 else 'east')
                p.keep.add((x, G + 1, z))
                p.no_furniture.add((x, z))
                if wire and p.chance(0.7):
                    p.mod('barbed_wire', x, G + 2, z, 'north' if x1 > x0 else 'east')
                    p.keep.add((x, G + 2, z))


def arena(v=0):
    W, D = 71, 72
    p = Zone('arena', W, D, 10100)
    p.base_loot = RARE

    def ground(x, z):
        n = p.n(x, z, 5, 11)
        return 'grass_block' if n > 0.86 else 'coarse_dirt' if n > 0.8 else 'andesite' if p.n(x, z, 2, 12) > 0.8 else 'light_gray_concrete' if (x // 6 + z // 6) % 2 else 'smooth_stone'
    p.ground(ground)
    cx, cz = W // 2, D // 2
    p.found(cx, cz)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            p.no_furniture.add((cx + dx, cz + dz))
    wall(p, (0, 0), (W - 1, 0), (0, 1), h=22)
    wall(p, (0, 3), (0, 65), (1, 0), h=14, thick=2, gaps=[(40, 45)], piers=False)
    wall(p, (W - 1, 3), (W - 1, 65), (-1, 0), h=14, thick=2, gaps=[(20, 22)], piers=False)
    wall(p, (0, 65), (W - 1, 65), (0, -1), h=14, thick=2, gaps=[(31, 39)], piers=False)
    for z in range(38, 48):
        for t in (0, 1, 2):
            hgt = max(0, 3 - abs(z - 42.5) + 4 * (abs(z - 42.5) > 3) + p.R.random())
            if abs(z - 42.5) <= 2:
                continue
            for y in range(1, int(min(hgt, 5)) + 1):
                if 40 <= z <= 45 or t == 2:
                    if p.get(t, G + y, z) is None and p.chance(0.75):
                        p.set(t, G + y, z, p.R.choice(['cobblestone', CRACKED, 'andesite']))
    for z in (20, 21, 22):
        for y in (4, 5):
            for t in (0, 1):
                p.set(W - 1 - t, G + y, z, HAZARD)
    for x in range(29, 42):
        for y in (9, 10, 11):
            for z in (64, 65):
                p.set(x, G + y, z, HAZARD if y == 9 else 'gray_concrete')
    for x in (30, 40):
        for y in range(1, 9):
            for z in (64, 65):
                p.set(x, G + y, z, 'gray_concrete')
    for x in (31, 32, 38, 39):
        for y in range(1, 7):
            p.set(x, G + y, 62 if x in (31, 39) else 61, M + 'metal_grate') if x in (31, 39) else None
    for z in (61, 62, 63):
        for y in range(1, 7):
            p.set(31, G + y, z, M + 'metal_grate')
            if z != 61 or y < 4:
                p.set(39, G + y, z, M + 'metal_grate')
    p.area(30, 66, 40, D - 1, 'road')
    for x in (43, 44, 45):
        for y in range(2, 22):
            if p.n(x, y, 2, 21) < 0.62:
                p.mod('claw_marks', x, G + y, 3, 'south')
                p.keep.add((x, G + y, 3))
    for x in range(41, 48):
        p.set(x, G + 23, 1, None)
        p.set(x, G + 23, 0, None)
    for x in (44, 45):
        p.set(x, G + 22, 0, None)
        p.set(x, G + 22, 1, None)
    for px in (14, 56):
        for pz in (18, 50):
            for x in (px, px + 1):
                for z in (pz, pz + 1):
                    p.found(x, z)
                    for y in range(1, 10):
                        p.set(x, G + y, z, 'gray_concrete' if y not in (1, 2) else HAZARD)
                    p.no_furniture.add((x, z))
    for pz in (18, 50):
        for x in range(16, 56):
            if p.n(x, pz, 6, 31) < (0.62 if pz == 18 else 0.4):
                for z in (pz, pz + 1):
                    p.set(x, G + 9, z, 'light_gray_concrete')
                if x % 5 == 0:
                    p.mod('flickering_lamp' if x % 10 == 0 else 'ceiling_lamp', x, G + 8, pz)
    rooms = prefab(p, 5, 6, 12, 9, 'Z', (11, 4), loot=MEDICAL)
    p.mount('sign_decon', 17, G + 3, 10, 'east')
    for x in range(50, 66):
        for z in range(5, 10):
            p.found(x, z)
            for y in (1, 2, 3):
                p.set(x, G + y, z, 'gray_concrete' if y < 3 else 'smooth_stone')
            p.no_furniture.add((x, z))
    p.flight(48, 6, G, 3, 'east', width=2, tread='stone_brick_stairs', deck='gray_concrete')
    for x in range(50, 66):
        if x % 5 != 2:
            p.mod('sandbag', x, G + 4, 9, 'south')
            p.keep.add((x, G + 4, 9))
    for x, f in ((54, 'south'), (62, 'south')):
        p.mod('hmg_turret', x, G + 4, 8, f)
        p.keep.add((x, G + 4, 8))
    p.mod('searchlight', 58, G + 4, 8, 'south')
    p.mod('ammo_crate', 52, G + 4, 6, 'south')
    p.mod('corpse_soldier', 60, G + 4, 6, 'north')
    p.chest(64, G + 4, 6, 'south', RARE)
    for bx, bz in ((46, 30), (46, 46)):
        barricade(p, bx, bz, bx + 18, bz, gap=(bx + 8, bx + 10))
        barricade(p, bx, bz + 12, bx + 18, bz + 12)
        barricade(p, bx, bz + 1, bx, bz + 11)
        barricade(p, bx + 18, bz + 1, bx + 18, bz + 11, wire=False)
        for k, x in enumerate(range(bx + 2, bx + 17, 3)):
            if p.open(x, bz + 9) and p.open(x, bz + 10):
                p.mod(p.R.choice(['camp_cot_olive', 'camp_cot_blue']), x, G + 1, bz + 9, 'north')
                p.keep |= {(x, G + 1, bz + 9), (x, G + 1, bz + 10)}
                p.no_furniture |= {(x, bz + 9), (x, bz + 10)}
        scatter(p, ['blanket_pile', 'suitcase', 'duffel_bag', 'water_jugs', 'corpse_bitten', 'corpse_torso', 'blood_pool', 'backpack', 'corpse_legless'], (bx + 1, bz + 2, bx + 17, bz + 7), 9)
    t1 = tent(p, 6, 20, 9, 15, 'white', 'T', door='east')
    fit_out(p, t1)
    p.mount('sign_triage', 15, G + 4, 26, 'east')
    p.park('military_truck', 24, 52, 'north')
    p.park('city_bus_wrecked', 30, 8, 'east')
    p.park('ambulance', 22, 30, 'west')
    for x in range(20, 34, 2):
        if x not in (26,):
            p.prop('body_bag', x, 61, 'north')
    for x, z in ((20, 14), (44, 14), (20, 58), (62, 60), (44, 44)):
        if p.open(x, z):
            p.mod('portable_floodlight', x, G + 1, z, 'south' if z < 30 else 'north')
            p.keep |= {(x, G + 1 + k, z) for k in range(3)}
            p.no_furniture.add((x, z))
    for x, z in ((27, 62), (43, 62)):
        if p.open(x, z):
            p.mod('loudspeaker_pole', x, G + 1, z, 'north')
            p.keep |= {(x, G + 1 + k, z) for k in range(3)}
            p.no_furniture.add((x, z))
    for x, z in ((28, 68), (42, 69), (33, 70), (37, 67)):
        p.prop('czech_hedgehog', x, z)
    p.mount('sign_quarantine', 35, G + 10, 66, 'south')
    p.mount('banner_quarantine', 20, G + 8, 3, 'south')
    p.mount('banner_biohazard', 60, G + 12, 3, 'south')
    p.mount('poster_curfew', 24, G + 3, 63, 'north')
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'shell_casings', 'shell_casings', 'debris'], (4, 4, 66, 62), 46)
    scatter(p, ['hazard_barrel', 'oil_drum', 'traffic_cone', 'supply_crate_green', 'relief_boxes'], (4, 12, 44, 60), 12)
    p.litter(120, (3, 4, 67, 63))
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete'}, longest=9)
    p.jigs = [(cx, G + 1, D - 1, 'south', 'arena', None), (0, G + 1, 30, 'west', 'hood_n', 'hood_n'), (W - 1, G + 1, 30, 'east', 'camp', 'camp')]
    p.wrap((cx, G + 1, D - 2), tufts=0.3)
    return p


def gate(v=0):
    W, D = 71, 72
    p = Zone('gate_%d' % v, W, D, 10200 + v)
    road = lambda x, z: 31 <= x <= 39

    def ground(x, z):
        return p.field(x, z)
    p.ground(ground)
    p.area(31, 0, 39, D - 1, 'road')
    p.area(3, 44, 67, 62, 'road')
    p.area(40, 2, 68, 37, 'yard')
    p.area(2, 2, 30, 37, 'slab')
    wall(p, (0, 42), (W - 1, 42), (0, -1), gaps=[(31, 39)])
    for x in range(30, 41):
        for z in (40, 41, 42):
            for y in range(9, 13):
                p.set(x, G + y, z, HAZARD if y == 9 else skin_block(p, x, y + 6, 20))
    tower(p, 24, 33, 'north')
    tower(p, 40, 33, 'north')
    lo = shell(26, 26)
    lo.v(10, 0, 25).v(14, 0, 25).fill(11, 1, 13, 24, 'c')
    lo.fill(1, 1, 9, 8, 'R').h(9, 0, 10).fill(1, 10, 9, 15, 'a').h(16, 0, 10).fill(1, 17, 9, 24, 'N').put('D', (10, 4), (10, 12), (10, 20))
    lo.fill(15, 1, 24, 9, 'o').h(10, 14, 25).fill(15, 11, 24, 13, 'c').h(14, 14, 25).fill(15, 15, 24, 18, 'c').h(19, 14, 25).fill(15, 20, 24, 24, 'G')
    lo.put('D', (14, 5), (14, 22), (25, 12)).put('O', (14, 12), (14, 16), (14, 17))
    up = shell(26, 26)
    up.v(10, 0, 25).v(14, 0, 25).fill(11, 1, 13, 24, 'c')
    kinds = ('e', 'm', 'U') if v == 0 else ('m', 'e', 'U')
    up.fill(1, 1, 9, 8, kinds[0]).h(9, 0, 10).fill(1, 10, 9, 15, kinds[1]).h(16, 0, 10).fill(1, 17, 9, 24, kinds[2]).put('D', (10, 4), (10, 12), (10, 20))
    up.fill(15, 1, 24, 9, 'k').h(10, 14, 25).fill(15, 11, 24, 18, 'c').h(19, 14, 25).fill(15, 20, 24, 24, 'L' if v == 0 else 'o')
    up.put('D', (14, 5), (14, 22)).put('O', (14, 12), (14, 16), (14, 17))
    for c in range(17, 22):
        for r in range(15, 19):
            up.put('_', (c, r))
    rooms, top = building(p, 3, 5, [lo, up], 6, 'light_gray_concrete', 'gray_concrete', floor='polished_andesite', inner='white_concrete', door='spruce_door',
                          stair=(15, 15, 2, 7), loot=CITY, solid='aG')
    for x, z in ((8, 10), (18, 22), (22, 8)):
        p.mod('ac_unit', x, top + 1, z, 'south')
    p.mod('satellite_dish', 12, top + 1, 16, 'south')
    p.mount('sign_registration', 29, G + 5, 20, 'east')
    p.mount('poster_zone_map', 12, G + 2, 39, 'north')
    p.mount('poster_curfew', 20, G + 2, 39, 'north')
    reg = tent(p, 46, 6, 11, 23, 'tan', 'R', door='west', torn=0.12 * v)
    fit_out(p, reg)
    p.mount('sign_registration', 45, G + 4, 17, 'west') if False else None
    for z in range(9, 27, 3):
        p.prop('queue_barrier', 42, z, 'east')
        p.prop('queue_barrier', 44, z + 1, 'east')
    for x in range(58, 67):
        for z in range(8, 16):
            if p.n(x, z, 3, 44) < 0.62 and p.open(x, z):
                p.prop(p.R.choice(['suitcase', 'suitcase', 'duffel_bag', 'backpack', 'blanket_pile', 'relief_boxes']), x, z)
    p.big('notice_board', 50, 32, 'north', [(-1, 0), (0, 0), (1, 0)])
    p.keep |= {(50 + dx, G + 2, 32) for dx in (-1, 0, 1)}
    prefab(p, 58, 22, 9, 11, 'Z', (0, 5), loot=MEDICAL)
    p.mount('sign_decon', 57, G + 3, 27, 'west')
    for x, z, f in ((29, 30, 'east'), (41, 4, 'west'), (29, 2, 'east')):
        p.prop('street_lamp', x, z, f)
    prefab(p, 22, 46, 7, 7, 'G', (6, 3), loot=POLICE)
    prefab(p, 42, 46, 7, 7, 'G', (0, 3), loot=POLICE)
    p.mount('sign_checkpoint', 25, G + 3, 53, 'south')
    barricade(p, 31, 47, 39, 47, gap=(34, 36))
    barricade(p, 31, 58, 39, 58, gap=(32, 34))
    for x, z in ((30, 56), (40, 60), (35, 64), (29, 66), (41, 67), (33, 45), (38, 52)):
        p.prop('czech_hedgehog', x, z)
    cars = list(WRECKS)
    p.R.shuffle(cars)
    k = 0
    for z in (62, 67):
        for x in range(4, 66, 5):
            if 28 <= x <= 42:
                continue
            if p.chance(0.62):
                p.park(cars[k % len(cars)], x, z - 1, p.R.choice(['north', 'south']))
                k += 1
    p.park('city_bus' if v == 0 else 'school_bus', 35, 60 if v == 0 else 61, 'north')
    p.park('military_jeep', 28, 48, 'south') if False else None
    p.park('military_truck', 10, 46, 'east')
    p.park('ambulance', 52, 50, 'west')
    p.mount('sign_quarantine', 35, G + 10, 43, 'south')
    for x in (12, 22, 48, 58):
        p.mount('banner_quarantine' if x in (12, 58) else 'banner_biohazard', x, G + 8, 43, 'south')
    for x in (16, 54):
        p.mount('poster_curfew', x, G + 2, 43, 'south')
    for x, z in ((6, 55), (64, 56), (20, 58), (50, 58)):
        if p.open(x, z):
            p.mod('portable_floodlight', x, G + 1, z, 'south')
            p.keep |= {(x, G + 1 + k2, z) for k2 in range(3)}
            p.no_furniture.add((x, z))
    scatter(p, BODIES + ['blood_pool', 'shell_casings', 'traffic_cone', 'traffic_cone', 'sandbag', 'suitcase', 'duffel_bag'], (3, 44, 67, 70), 40)
    scatter(p, ['supply_crate_green', 'relief_pallet', 'oil_drum', 'water_jugs', 'trash_bin', 'wooden_bench', 'folding_chair'], (41, 3, 67, 36), 16)
    for x, z, r in ((6, 34, 2), (66, 34, 2), (4, 68, 2), (62, 3, 2)):
        p.bush(x, z, r)
    for x, z, h in ((8, 69, 6), (60, 69, 7), (20, 70, 6), (48, 70, 6)):
        p.tree(x, z, h)
    p.litter(150)
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete'}, longest=9)
    p.jigs = [(35, G + 1, 0, 'north', 'gate', None), (0, G + 1, 20, 'west', 'staff', 'staff'), (W - 1, G + 1, 20, 'east', 'intake', 'intake')]
    p.wrap((35, G + 1, D - 2))
    return p


def hospital(v=0):
    W, D = 72, 71
    p = Zone('hospital_%d' % v, W, D, 10300 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(0, 31, 44, 39, 'road')
    p.area(38, 3, 46, 67, 'slab')
    p.area(4, 4, 37, 30, 'yard')
    p.area(4, 40, 37, 66, 'yard')
    wall(p, (W - 1, 0), (W - 1, D - 1), (-1, 0))
    g = shell(19, 61)
    g.fill(1, 1, 3, 59, 'c').v(4, 0, 60)
    spans = [('s', 1, 8), ('P', 10, 17), ('X', 19, 26), ('X', 28, 35), ('L', 37, 45), ('p', 47, 52)] if v == 0 else \
        [('P', 1, 8), ('X', 10, 17), ('s', 19, 26), ('X', 28, 35), ('p', 37, 42), ('L', 44, 52)]
    for kind, r0, r1 in spans:
        g.fill(5, r0, 17, r1, kind)
        g.h(r1 + 1, 4, 18)
        g.put('D', (4, (r0 + r1) // 2))
    g.fill(5, 54, 10, 59, 'w').v(11, 53, 60).fill(12, 54, 14, 59, 't').v(15, 53, 60).fill(16, 54, 17, 59, 't')
    g.put('D', (4, 56), (11, 55), (15, 57))
    g.put('O', (0, 12), (0, 13), (0, 30), (0, 31), (0, 48), (0, 49))
    rooms, top = building(p, 48, 5, [g], 5, 'white_concrete', 'light_gray_concrete', floor='smooth_stone', inner='white_concrete', door='birch_door',
                          loot=MEDICAL, solid='sP', floors={'c': 'light_gray_concrete', 'w': 'white_concrete', 't': 'white_concrete'})
    for z in range(8, 64, 7):
        for x in (39, 45):
            p.found(x, z)
            for y in range(1, 5):
                p.set(x, G + y, z, 'gray_concrete')
            p.no_furniture.add((x, z))
    for x in range(38, 48):
        for z in range(6, 66):
            if p.n(x, z, 5, 71) < 0.86:
                p.set(x, G + 5, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for z in range(10, 62, 9):
        p.mod('ac_unit', 58, top + 1, z, 'south')
        for x in (52, 53):
            for zz in (z + 3, z + 4):
                p.set(x, top, zz, 'glass')
    p.mod('satellite_dish', 62, top + 1, 34, 'west')
    p.mount('sign_field_hospital', 47, G + 4, 25, 'west')
    tri = tent(p, 6, 5, 13, 25, 'white', 'T', door='south')
    ward = tent(p, 23, 5, 11, 23, 'white', 'W', door='south', torn=0.1)
    ward2 = tent(p, 6, 42, 11, 23, 'white', 'W', door='north', torn=0.28, collapsed=(v == 1))
    for room in (tri, ward, ward2):
        fit_out(p, room)
    p.mount('sign_triage', 12, G + 5, 30, 'south')
    p.park('ambulance', 20, 33, 'east')
    p.park('ambulance' if v == 0 else 'military_truck', 8, 36, 'west')
    for x in range(28, 37, 2):
        p.prop('body_bag', x, 62, 'north')
        p.prop('body_bag', x, 65, 'north') if x % 4 == 0 else None
    for x, z, f in ((36, 30, 'north'), (4, 40, 'south'), (36, 40, 'south')):
        if p.open(x, z):
            p.mod('portable_floodlight', x, G + 1, z, f)
            p.keep |= {(x, G + 1 + k, z) for k in range(3)}
            p.no_furniture.add((x, z))
    for x, z in ((40, 20), (40, 44), (44, 58)):
        p.cot('stretcher', x, G + 1, z, 'south') if p.open(x, z) and p.open(x, z + 1) else None
        p.keep |= {(x, G + 1, z), (x, G + 1, z + 1)}
        p.no_furniture |= {(x, z), (x, z + 1)}
    scatter(p, ['medical_crate', 'medical_cart', 'wheelchair', 'iv_stand', 'ibc_tank', 'generator', 'oil_drum', 'hazard_barrel', 'relief_boxes', 'water_jugs', 'trash_bin', 'folding_chair'],
            (3, 3, 46, 67), 34)
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'debris'], (3, 3, 46, 67), 26)
    for x, z, r in ((3, 2, 2), (36, 2, 2), (3, 68, 2), (40, 68, 2)):
        p.bush(x, z, r)
    p.litter(130, (1, 1, 47, 69))
    shatter(p, 0.4)
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete', 'white_concrete'}, longest=8)
    p.jigs = [(0, G + 1, 35, 'west', 'hospital', None)]
    p.wrap((1, G + 1, 35))
    return p


def camp(v=0):
    W, D = 72, 72
    p = Zone('camp_%d' % v, W, D, 10400 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(0, 27, 66, 30, 'yard')
    p.area(40, 4, 43, 68, 'yard')
    p.area(4, 46, 40, 48, 'yard')
    wall(p, (0, 0), (W - 1, 0), (0, 1))
    wall(p, (W - 1, 0), (W - 1, D - 1), (-1, 0))
    tower(p, 62, 3, 'south')
    colors = ['olive', 'tan', 'blue']
    p.R.shuffle(colors)
    spots = [(5, 7), (27, 32)] if v == 0 else [(27, 7), (5, 32)]
    for k, (x, z) in enumerate(spots):
        fallen = False
        room = tent(p, x, z, 9, 13 if z > 20 else 15, colors[k], 'Y', door='south' if z < 20 else 'north', torn=0.08 + 0.1 * (k % 3), collapsed=fallen)
        fit_out(p, room)
    mess = tent(p, 46, 9, 13, 17, 'tan', 'Q', door='south', torn=0.1)
    fit_out(p, mess)
    p.mount('sign_distribution', 52, G + 5, 26, 'south')
    p.mount('sign_housing', 9, G + 4, 22, 'south')
    for k, x in enumerate((5, 14, 23, 32)):
        prefab(p, x, 51, 8, 10, 'Y' if k != 2 - v else 'U', (3 + k % 2, 0), loot=HOUSE)
    p.area(45, 33, 66, 43, 'slab')
    for k, x in enumerate(range(46, 64, 3)):
        if p.open(x, 34):
            p.mod('portable_toilet', x, G + 1, 34, 'south')
            p.keep |= {(x, G + 1, 34), (x, G + 2, 34)}
            p.no_furniture.add((x, 34))
    for x in (47, 50, 53):
        p.prop('portable_sink', x, 42, 'north')
    for x in (58, 60, 62):
        p.prop('ibc_tank', x, 42, 'north')
    p.prop('water_jugs', 56, 42, 'north')
    small = ['camp_tent_olive', 'camp_tent_blue', 'camp_tent_orange']
    cells = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    for x in range(47, 66, 6):
        for z in range(49, 68, 6):
            if p.chance(0.82):
                f = p.R.choice(['south', 'west', 'north'])
                if p.big(p.R.choice(small), x + p.R.randint(0, 1), z + p.R.randint(0, 1), f, cells):
                    pass
    for x, z in ((43, 30), (20, 28), (43, 56)):
        if p.open(x, z):
            p.mod('portable_floodlight', x, G + 1, z, 'south')
            p.keep |= {(x, G + 1 + k, z) for k in range(3)}
            p.no_furniture.add((x, z))
    if p.open(38, 29):
        p.mod('loudspeaker_pole', 38, G + 1, 29, 'south')
        p.keep |= {(38, G + 1 + k, 29) for k in range(3)}
        p.no_furniture.add((38, 29))
    p.big('notice_board', 34, 26, 'south', [(-1, 0), (0, 0), (1, 0)])
    p.keep |= {(34 + dx, G + 2, 26) for dx in (-1, 0, 1)}
    for x, z in ((12, 28), (30, 29), (52, 30), (42, 46), (56, 46)):
        if p.prop('oil_drum', x, z):
            for dx, dz, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, 1, 'north')):
                if p.chance(0.75):
                    p.prop('folding_chair', x + dx, z + dz, f)
    scatter(p, ['suitcase', 'duffel_bag', 'blanket_pile', 'water_jugs', 'relief_boxes', 'backpack', 'folding_chair', 'trash_bin', 'shopping_cart', 'supply_crate_blue', 'toy_box'],
            (3, 3, 68, 69), 44)
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'debris'], (3, 3, 68, 69), 26)
    for x, z, h in ((40, 62, 6), (3, 26, 6), (44, 3, 5)):
        p.tree(x, z, h)
    for x, z, r in ((3, 48, 2), (38, 4, 2), (66, 46, 2), (36, 68, 2)):
        p.bush(x, z, r)
    p.litter(170, (1, 3, 68, 70))
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete'}, longest=9)
    p.jigs = [(0, G + 1, 30, 'west', 'camp', None)]
    p.wrap((1, G + 1, 29))
    return p


def house_plans(kind, v=0):
    if kind == 0:
        g = shell(13, 16, 'L')
        g.fill(1, 1, 6, 6, 'K').h(7, 0, 7).put('O', (3, 7), (4, 7)).v(7, 0, 7).fill(8, 1, 11, 3, 'H').h(4, 7, 12).fill(8, 5, 11, 6, 'C').put('D', (9, 4))
        g.h(7, 7, 12).put('O', (9, 7)).h(11, 6, 12).v(6, 11, 15).fill(7, 12, 11, 14, 'B').put('D', (6, 13), (4, 15))
        return [g], None
    lo = shell(14, 16, 'L')
    lo.fill(1, 1, 4, 6, 'K').h(7, 0, 5).v(5, 0, 7).put('O', (5, 5), (5, 6)).put('D', (9, 15))
    up = shell(14, 16, 'C')
    up.fill(1, 1, 4, 7, 'B').v(5, 0, 8).h(8, 0, 5).put('D', (5, 6))
    up.h(9, 0, 6).h(9, 8, 13).fill(1, 10, 5, 14, 'B' if v == 0 else 'p').v(6, 9, 15).v(8, 9, 15).fill(9, 10, 12, 14, 'H').put('D', (6, 12), (8, 12))
    for c in range(8, 13):
        for r in range(1, 5):
            up.put('_', (c, r))
    return [lo, up], (6, 1, 2, 7)


def flats(v, level):
    g = shell(24, 17)
    g.fill(1, 6, 22, 10, 'c').h(5, 0, 23).h(11, 0, 23)
    a, b = ('L', 'B') if (level + v) % 2 == 0 else ('B', 'L')
    g.fill(1, 1, 7, 4, a).v(8, 0, 5).fill(9, 1, 11, 4, 'H').v(12, 0, 5).fill(13, 1, 22, 4, b).put('D', (8, 3), (4, 5), (21, 5))
    g.fill(1, 12, 6, 15, 'K').v(7, 11, 16).fill(8, 12, 11, 15, 'L').v(12, 11, 16).fill(13, 12, 17, 15, 'B').v(18, 11, 16).fill(19, 12, 22, 15, 'H')
    g.put('O', (7, 13)).put('D', (9, 11), (15, 11), (18, 13))
    if level == 0:
        g.put('D', (0, 8))
    else:
        for c in range(16, 21):
            for r in range(6, 10):
                g.put('_', (c, r))
    return g


def hood_w(v=0):
    W, D = 72, 71
    p = Zone('hood_w_%d' % v, W, D, 10500 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(6, 31, W - 1, 39, 'road')
    p.area(34, 0, 41, 31, 'road')
    p.area(4, 30, W - 1, 30, 'walk')
    p.area(4, 40, W - 1, 40, 'walk')
    p.area(33, 0, 33, 29, 'walk')
    p.area(42, 0, 42, 29, 'walk')
    p.area(34, 30, 41, 30, 'road')
    wall(p, (0, 0), (0, D - 1), (1, 0))
    palettes = [('bricks', 'stone_bricks', 'dark_oak_stairs'), ('white_terracotta', 'stone_bricks', 'spruce_stairs'), ('yellow_terracotta', 'stone_bricks', 'brick_stairs'),
                ('light_gray_terracotta', 'andesite', 'deepslate_tile_stairs')]
    p.R.shuffle(palettes)
    plans, stair = house_plans(0)
    building(p, 5, 7, plans, 5, palettes[0][0], palettes[0][1], roof='gable', roofing=palettes[0][2], loot=HOUSE, floors={'H': 'white_concrete', 'K': 'smooth_stone'})
    p.area(9, 23, 10, 29, 'walk')
    plans, stair = house_plans(1, v)
    building(p, 19, 7, plans, 6, palettes[1][0], palettes[1][1], roof='flat', stair=stair, loot=HOUSE, floors={'H': 'white_concrete', 'K': 'smooth_stone'}, door='dark_oak_door')
    p.area(28, 23, 29, 29, 'walk')
    building(p, 45, 8, [flats(v, 0), flats(v, 1), flats(v, 2)], 6, palettes[2][0], 'gray_concrete', floor='oak_planks', stair=(14, 6, 2, 7), loot=HOUSE,
             floors={'H': 'white_concrete', 'K': 'smooth_stone', 'c': 'polished_andesite'}, door='oak_door')
    p.area(43, 15, 44, 17, 'walk')
    shop = shell(16, 13, 'S')
    shop.h(8, 0, 15).fill(1, 9, 8, 11, 's').v(9, 8, 12).fill(10, 9, 14, 11, 'e').put('D', (4, 8), (12, 8)).put('O', (7, 0), (8, 0))
    building(p, 8, 43, [shop], 6, palettes[3][0], 'gray_concrete', floor='smooth_stone', loot=STORE, solid='s')
    p.mount('sign_market', 16, G + 5, 42, 'north')
    cafe = shell(13, 12, 'd')
    cafe.h(7, 0, 12).fill(1, 8, 11, 10, 'k').put('D', (6, 7), (6, 0))
    building(p, 27, 43, [cafe], 5, 'bricks' if palettes[3][0] != 'bricks' else 'white_terracotta', 'stone_bricks', floor='oak_planks', loot=STORE)
    p.mount('sign_cafe', 33, G + 4, 42, 'north')
    p.area(46, 44, 68, 45, 'walk')
    p.area(56, 46, 57, 66, 'walk')
    for x in range(48, 54):
        for z in range(50, 56):
            edge = x in (48, 53) or z in (50, 55)
            p.set(x, G, z, 'sand' if not edge else 'smooth_sandstone')
            if edge:
                p.slab(x, G + 1, z, 'oak_slab')
                p.no_furniture.add((x, z))
    for x in (61, 66):
        for y in range(1, 5):
            p.set(x, G + y, 52, 'oak_fence')
        p.no_furniture.add((x, 52))
    for x in range(61, 67):
        p.set(x, G + 4, 52, 'oak_fence')
    for x in (63, 64):
        p.mod('swing_seat', x, G + 3, 52, 'south')
        p.keep.add((x, G + 3, 52))
    for x, z, f in ((55, 48, 'east'), (58, 60, 'west'), (50, 46, 'south'), (64, 46, 'south')):
        p.prop('wooden_bench', x, z, f)
    cells = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    p.big('camp_tent_blue', 50, 62, 'north', cells)
    p.big('camp_tent_orange', 64, 62, 'west', cells)
    for name, x, z in (('toy_box', 51, 52), ('plush_bear', 50, 53), ('oil_drum', 57, 63), ('folding_chair', 58, 64), ('blanket_pile', 55, 62), ('suitcase', 61, 60)):
        p.prop(name, x, z)
    for x, z, h in ((47, 47, 6), (67, 48, 7), (60, 56, 6), (47, 66, 6), (68, 66, 5), (24, 62, 6), (6, 62, 6)):
        p.tree(x, z, h)
    for x, z, r in ((44, 4, 2), (30, 3, 2), (5, 27, 2), (42, 62, 2), (20, 66, 2)):
        p.bush(x, z, r)
    barricade(p, 34, 2, 41, 2, gap=(37, 38))
    barricade(p, 69, 31, 69, 39, gap=(34, 36))
    for x, z, f in ((12, 30, 'south'), (30, 40, 'north'), (50, 30, 'south'), (66, 40, 'north'), (33, 12, 'east'), (42, 22, 'west')):
        p.prop('street_lamp', x, z, f)
    for name, x, z, f in (('bus_stop', 20, 40, 'north'), ('mailbox', 8, 30, 'south'), ('mailbox', 27, 30, 'south'), ('fire_hydrant', 43, 30, 'south'), ('newspaper_box', 25, 40, 'north'),
                          ('dumpster', 44, 26, 'west'), ('trash_bin', 36, 40, 'north'), ('trash_bin', 60, 30, 'south')):
        p.prop(name, x, z, f)
    cars = list(WRECKS)
    p.R.shuffle(cars)
    for k, (x, z, f) in enumerate(((14, 33, 'east'), (30, 37, 'west'), (48, 33, 'east'), (60, 37, 'east'), (36, 10, 'south'), (39, 22, 'north'))):
        if p.chance(0.8):
            p.park(cars[k], x, z, f)
    p.park('ambulance', 22, 35, 'east')
    for x in (52, 54, 56, 58):
        p.prop('body_bag', x, 39, 'north')
    p.mount('banner_quarantine', 3, G + 10, 45, 'east')
    p.mount('poster_curfew', 3, G + 2, 20, 'east')
    p.mount('poster_curfew', 21, G + 2, 42, 'north') if False else None
    p.wall_writing('infected', 10, G + 2, 23, 'south')
    p.wall_writing('do_not_open', 25, G + 2, 23, 'south')
    p.wall_writing('help', 55, G + 8, 25, 'south')
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'suitcase', 'duffel_bag', 'shopping_cart', 'traffic_cone', 'debris', 'backpack'], (4, 2, 68, 68), 46)
    for x in range(5, 31, 2):
        if p.open(x, 5) and p.chance(0.8):
            p.set(x, G + 1, 5, 'oak_fence')
            p.set(x + 1, G + 1, 5, 'oak_fence') if p.open(x + 1, 5) and p.chance(0.8) else None
    p.litter(170)
    shatter(p, 0.4)
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete', 'bricks', 'white_terracotta'}, longest=8)
    p.jigs = [(W - 1, G + 1, 35, 'east', 'hood_w', None)]
    p.wrap((W - 2, G + 1, 35))
    return p


def flipped(g):
    g.rows = g.rows[::-1]
    return g


def container(p, x0, z0, length, color, along='x', stack=1):
    cells = [(x0 + (i if along == 'x' else j), z0 + (j if along == 'x' else i), i, j) for i in range(length) for j in range(3)]
    if any(not p.open(x, z) for x, z, _, _ in cells):
        return False
    for x, z, i, j in cells:
        for dy in range(3 * stack):
            end = i in (0, length - 1)
            p.set(x, G + 1 + dy, z, M + ('container_door' if end and j == 1 and dy % 3 < 2 and i == 0 else 'container_' + color))
        p.no_furniture.add((x, z))
    return True


def post(p, name, x, z, facing, height=3):
    if p.open(x, z):
        p.mod(name, x, G + 1, z, facing)
        p.keep |= {(x, G + 1 + k, z) for k in range(height)}
        p.no_furniture.add((x, z))


def canopy(p, x0, z0, w, d, color='blue'):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            corner = x in (x0, x0 + w - 1) and z in (z0, z0 + d - 1)
            if corner:
                for y in (1, 2, 3):
                    p.set(x, G + y, z, 'spruce_fence')
                p.no_furniture.add((x, z))
            if p.n(x, z, 2.5, 66) > 0.14:
                p.set(x, G + 4, z, CANVAS[color])


def cars(p, spots, rate=0.7):
    pool = list(WRECKS)
    p.R.shuffle(pool)
    for k, (x, z, f) in enumerate(spots):
        if p.chance(rate):
            p.park(pool[k % len(pool)], x, z, f)


def ruin_house(p, x0, z0, w, d):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1) or x == x0 + w // 2 and z < z0 + d - 4
            p.set(x, G, z, 'blackstone' if p.n(x, z, 2, 81) > 0.5 else M + 'sooty_concrete')
            if edge:
                hgt = int(p.n(x, z, 3, 82) * 5.5)
                for y in range(1, hgt + 1):
                    p.set(x, G + y, z, M + 'sooty_concrete' if p.n(x + y, z, 2, 83) > 0.4 else 'bricks')
                p.no_furniture.add((x, z))
            elif p.chance(0.16):
                p.prop(p.R.choice(['debris', 'debris', 'corpse_skeleton', 'broken_glass', 'corpse_rubble']), x, z)


def plaza(v=0):
    W = D = 71
    p = Zone('plaza_%d' % v, W, D, 10600 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(20, 20, 50, 50, 'slab')
    p.area(31, 0, 39, D - 1, 'road')
    p.area(0, 31, W - 1, 39, 'road')
    p.found(35, 35)
    g = shell(26, 24)
    g.fill(1, 1, 16, 22, 'J').v(17, 0, 23).fill(18, 1, 24, 7, 'p').h(8, 17, 25).fill(18, 9, 24, 15, 's').h(16, 17, 25).fill(18, 17, 24, 22, 'L')
    g.put('D', (17, 4), (17, 12), (17, 19), (25, 4)).put('O', (7, 23), (8, 23), (9, 23), (10, 23))
    rooms, top = building(p, 3, 4, [g], 6, 'light_gray_concrete', 'gray_concrete', floor='smooth_stone', inner='white_concrete', loot=SUPPLY, solid='Js')
    for x, z in ((9, 9), (17, 20), (24, 12)):
        p.mod('ac_unit', x, top + 1, z, 'south')
    p.mount('sign_distribution', 16, G + 5, 28, 'south')
    p.area(29, 6, 30, 9, 'walk')
    for k, x0 in enumerate((4, 13, 22)):
        canopy(p, x0, 44, 7, 5)
        for x in range(x0 + 1, x0 + 6):
            name = ['folding_table', 'food_containers', 'folding_table', 'field_kitchen', 'folding_table', 'relief_boxes'][(x + k + v) % 6]
            p.prop(name, x, 46, 'north')
        for z in range(50, 62, 3):
            p.prop('queue_barrier', x0 + 1, z, 'east')
            p.prop('queue_barrier', x0 + 5, z + 1, 'east')
    p.mount('poster_curfew', 0, 0, 0, 'south') if False else None
    p.area(44, 44, 66, 56, 'slab')
    for x in range(46, 58, 2):
        p.prop('ibc_tank', x, 45, 'south')
        p.prop('ibc_tank' if x % 4 else 'water_jugs', x, 47, 'south')
    for x in (60, 62, 64):
        p.prop('portable_sink', x, 46, 'south')
    container(p, 46, 59, 7, 'blue' if v == 0 else 'green')
    container(p, 46, 63, 7, 'gray', stack=2)
    container(p, 56, 60, 6, 'orange' if v == 0 else 'red', along='z')
    p.park('military_truck', 62, 58, 'north')
    p.park('truck_cab', 26, 34, 'east') if v == 0 else p.park('military_truck', 22, 36, 'west')
    p.park('ambulance', 36, 50, 'north')
    p.big('notice_board', 28, 29, 'south', [(-1, 0), (0, 0), (1, 0)])
    p.keep |= {(28 + dx, G + 2, 29) for dx in (-1, 0, 1)}
    p.big('notice_board', 43, 41, 'north', [(-1, 0), (0, 0), (1, 0)])
    p.keep |= {(43 + dx, G + 2, 41) for dx in (-1, 0, 1)}
    post(p, 'loudspeaker_pole', 41, 29, 'south')
    for x, z, f in ((29, 41, 'north'), (41, 22, 'south'), (22, 41, 'north'), (58, 41, 'north')):
        post(p, 'portable_floodlight', x, z, f)
    barricade(p, 31, 4, 39, 4, gap=(34, 36))
    for x in range(4, 30, 3):
        for z in (64, 66):
            if p.chance(0.75):
                p.prop(p.R.choice(['relief_pallet', 'supply_crate_green', 'supply_crate_blue', 'relief_boxes', 'relief_pallet']), x, z)
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'suitcase', 'duffel_bag', 'shopping_cart', 'water_jugs', 'blanket_pile', 'relief_boxes', 'traffic_cone', 'trash_bin'], (2, 2, 68, 68), 60)
    for x, z, h in ((42, 66, 6), (67, 30, 6), (2, 30, 6), (42, 2, 5)):
        p.tree(x, z, h)
    for x, z, r in ((68, 68, 2), (2, 68, 2), (66, 2, 2), (40, 42, 1)):
        p.bush(x, z, r)
    p.litter(180)
    shatter(p, 0.4)
    p.jigs = [(35, G + 1, 0, 'north', 'arena', 'arena'), (35, G + 1, D - 1, 'south', 'gate', 'gate'), (0, G + 1, 35, 'west', 'hood_w', 'hood_w'),
              (W - 1, G + 1, 35, 'east', 'hospital', 'hospital')]
    p.wrap((35, G + 1, D - 2))
    return p


def hood_n(v=0):
    W, D = 72, 72
    p = Zone('hood_n_%d' % v, W, D, 10700 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(34, 37, 41, D - 1, 'road')
    p.area(8, 37, W - 1, 45, 'road')
    p.area(4, 36, W - 1, 36, 'walk')
    p.area(4, 46, 33, 46, 'walk')
    p.area(42, 46, W - 1, 46, 'walk')
    p.area(33, 47, 33, D - 1, 'walk')
    p.area(42, 47, 42, D - 1, 'walk')
    wall(p, (0, 0), (W - 1, 0), (0, 1))
    wall(p, (0, 0), (0, D - 1), (1, 0))
    tower(p, 3, 3, 'south')
    pal = [('bricks', 'stone_bricks', 'dark_oak_stairs'), ('white_terracotta', 'stone_bricks', 'spruce_stairs'), ('yellow_terracotta', 'stone_bricks', 'brick_stairs'),
           ('light_gray_terracotta', 'andesite', 'deepslate_tile_stairs'), ('terracotta', 'stone_bricks', 'dark_oak_stairs')]
    p.R.shuffle(pal)
    fl = {'H': 'white_concrete', 'K': 'smooth_stone'}
    plans, _ = house_plans(0)
    building(p, 12, 13, plans, 5, pal[0][0], pal[0][1], roof='gable', roofing=pal[0][2], loot=HOUSE, floors=fl)
    p.area(16, 29, 17, 35, 'walk')
    plans, stair = house_plans(1, v)
    building(p, 27, 14, plans, 6, pal[1][0], pal[1][1], roof='flat', stair=stair, loot=HOUSE, floors=fl, door='dark_oak_door')
    p.area(36, 30, 37, 35, 'walk')
    hall = shell(24, 20, 'Y')
    hall.fill(1, 1, 8, 6, 'k').h(7, 0, 9).v(9, 0, 7).put('D', (5, 7)).fill(17, 1, 22, 4, 'w').h(5, 16, 23).v(16, 0, 5).put('D', (19, 5)).put('O', (11, 19), (12, 19))
    rooms, top = building(p, 45, 12, [hall], 6, pal[2][0], 'gray_concrete', floor='oak_planks', loot=HOUSE, solid='')
    p.mount('sign_housing', 52, G + 5, 32, 'south')
    p.area(56, 32, 57, 35, 'walk')
    plans, _ = house_plans(0)
    flipped(plans[0])
    building(p, 6, 49, plans, 5, pal[3][0], pal[3][1], roof='gable', roofing=pal[3][2], loot=HOUSE, floors=fl)
    p.area(10, 47, 11, 48, 'walk')
    ruin_house(p, 20, 52, 11, 12)
    plans, _ = house_plans(0)
    flipped(plans[0])
    building(p, 46, 49, plans, 5, pal[4][0], pal[4][1], roof='gable', roofing=pal[4][2], loot=HOUSE, floors=fl)
    p.area(50, 47, 51, 48, 'walk')
    cells = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    p.big('camp_tent_olive', 64, 54, 'west', cells)
    p.big('camp_tent_blue' if v == 0 else 'camp_tent_orange', 64, 62, 'west', cells)
    p.prop('oil_drum', 61, 58)
    barricade(p, 66, 37, 66, 45, gap=(40, 42))
    barricade(p, 34, 68, 41, 68, gap=(37, 38))
    barricade(p, 5, 49, 19, 48) if False else None
    for x, z, f in ((14, 36, 'south'), (30, 46, 'north'), (50, 36, 'south'), (62, 46, 'north'), (33, 56, 'east'), (42, 64, 'west')):
        p.prop('street_lamp', x, z, f)
    for name, x, z, f in (('mailbox', 15, 36, 'south'), ('mailbox', 35, 36, 'south'), ('fire_hydrant', 43, 46, 'north'), ('dumpster', 43, 52, 'west'), ('trash_bin', 24, 46, 'north'),
                          ('bus_stop', 54, 46, 'north'), ('newspaper_box', 28, 36, 'south')):
        p.prop(name, x, z, f)
    cars(p, ((14, 39, 'east'), (26, 43, 'west'), (46, 39, 'east'), (58, 43, 'west'), (36, 52, 'south'), (39, 62, 'north')))
    p.park('police_car', 60, 40, 'east')
    for x in (20, 22, 24, 26):
        p.prop('body_bag', x, 45, 'north')
    p.mount('banner_quarantine', 3, G + 10, 28, 'east')
    p.mount('banner_biohazard', 20, G + 9, 3, 'south')
    p.mount('poster_curfew', 28, G + 2, 3, 'south')
    p.wall_writing('infected', 16, G + 2, 29, 'south')
    p.wall_writing('stay_away', 33, G + 2, 30, 'south')
    p.wall_writing('do_not_open', 10, G + 2, 48, 'north')
    for x in range(5, 31, 2):
        for z in (11, 67):
            if p.open(x, z) and p.chance(0.8):
                p.set(x, G + 1, z, 'oak_fence')
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'suitcase', 'duffel_bag', 'shopping_cart', 'traffic_cone', 'debris', 'backpack', 'toy_box'], (4, 4, 68, 69), 50)
    for x, z, h in ((8, 31, 6), (42, 8, 6), (68, 8, 6), (38, 30, 5), (30, 66, 6), (68, 68, 6), (58, 68, 6)):
        p.tree(x, z, h)
    for x, z, r in ((24, 8, 2), (60, 6, 2), (4, 44, 2), (44, 68, 2), (20, 68, 2)):
        p.bush(x, z, r)
    p.litter(170)
    shatter(p, 0.4)
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete', 'bricks', 'white_terracotta'}, longest=8)
    p.jigs = [(W - 1, G + 1, 30, 'east', 'hood_n', None)]
    p.wrap((W - 2, G + 1, 41))
    return p


def forecourt(p, x0, x1):
    p.area(x0, 44, x1, 62, 'road')
    spots = [(x, z, p.R.choice(['north', 'south'])) for z in (48, 55, 61) for x in range(x0 + 3, x1 - 2, 5)]
    cars(p, spots, rate=0.5)
    for x in range(x0 + 4, x1 - 3, 9):
        p.prop('czech_hedgehog', x, 45)
    for x, z, h in ((x0 + 6, 68, 6), (x0 + 24, 69, 7), (x0 + 44, 68, 6), (x0 + 60, 69, 6)):
        p.tree(x, z, h)
    for x in (x0 + 14, x0 + 36, x0 + 54):
        p.bush(x, 67, 2)


def staff(v=0):
    W, D = 72, 72
    p = Zone('staff_%d' % v, W, D, 10800 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(3, 3, W - 1, 39, 'slab')
    p.area(36, 18, W - 1, 24, 'road')
    p.area(36, 25, 70, 39, 'yard')
    wall(p, (0, 0), (0, 42), (1, 0))
    wall(p, (0, 42), (W - 1, 42), (0, -1))
    tower(p, 3, 33, 'north')
    lo = shell(30, 14)
    lo.fill(1, 6, 28, 7, 'c').h(5, 0, 29).h(8, 0, 29)
    lo.fill(1, 1, 9, 4, 'U').v(10, 0, 5).fill(11, 1, 19, 4, 'U').v(20, 0, 5).fill(21, 1, 28, 4, 'G').put('D', (5, 5), (15, 5), (24, 5))
    lo.fill(1, 9, 12, 12, 'k').v(13, 8, 13).fill(14, 9, 20, 12, 'c').v(21, 8, 13).fill(22, 9, 25, 12, 'w').v(26, 8, 13).fill(27, 9, 28, 12, 't')
    lo.put('D', (6, 8), (23, 8), (26, 10), (29, 6)).put('O', (16, 8), (17, 8))
    up = shell(30, 14)
    up.fill(1, 6, 28, 7, 'c').h(5, 0, 29).h(8, 0, 29)
    north = ('U', 'e', 'm') if v == 0 else ('m', 'U', 'e')
    up.fill(1, 1, 9, 4, north[0]).v(10, 0, 5).fill(11, 1, 19, 4, north[1]).v(20, 0, 5).fill(21, 1, 28, 4, north[2]).put('D', (5, 5), (15, 5), (24, 5))
    up.fill(1, 9, 12, 12, 'L').v(13, 8, 13).fill(14, 9, 20, 12, 'c').v(21, 8, 13).fill(22, 9, 28, 12, 'a').put('D', (6, 8), (24, 8)).put('O', (14, 8), (15, 8))
    for c in range(16, 21):
        for r in range(9, 13):
            up.put('_', (c, r))
    rooms, top = building(p, 4, 3, [lo, up], 6, 'light_gray_concrete', 'gray_concrete', floor='polished_andesite', inner='white_concrete', stair=(14, 9, 2, 7), loot=QUARTERS, solid='aG')
    for x, z in ((10, 8), (24, 9)):
        p.mod('ac_unit', x, top + 1, z, 'south')
    shop = shell(30, 13, 'x')
    shop.v(19, 0, 12).fill(20, 1, 28, 11, 's').put('D', (19, 6)).put('O', (4, 12), (5, 12), (6, 12), (11, 12), (12, 12), (13, 12))
    rooms, top = building(p, 38, 3, [shop], 6, M + 'corrugated_panel', 'gray_concrete', floor='gray_concrete', inner='light_gray_concrete', loot=SUPPLY, solid='xs', door='iron_door')
    p.mount('hazard_sign', 47, G + 5, 16, 'south')
    prefab(p, 4, 21, 13, 9, 'J', (12, 4), loot=SUPPLY)
    prefab(p, 20, 21, 9, 9, 'N', (4, 0), loot=POLICE)
    p.mod('satellite_dish', 24, G + 5, 25, 'south')
    for x in range(22, 32, 2):
        for z in (33, 35):
            if p.chance(0.8):
                p.prop(p.R.choice(['oil_drum', 'oil_drum', 'hazard_barrel', 'jerry_can']), x, z)
    p.park('military_truck', 42, 27, 'north')
    p.park('military_truck' if v == 0 else 'truck_cab', 49, 27, 'north')
    p.park('military_jeep', 56, 28, 'north')
    p.park('wheel_loader' if v == 0 else 'military_jeep', 62, 27, 'north')
    p.park('military_jeep', 44, 20, 'east')
    container(p, 60, 36, 8, 'green')
    for x, z, f in ((36, 16, 'south'), (36, 38, 'north'), (68, 38, 'north')):
        post(p, 'portable_floodlight', x, z, f)
    p.mount('banner_quarantine', 20, G + 8, 43, 'south')
    p.mount('poster_curfew', 44, G + 2, 43, 'south')
    forecourt(p, 3, W - 1)
    p.prop('bus_stop', 30, 63, 'north')
    scatter(p, BODIES + ['blood_pool', 'shell_casings', 'traffic_cone', 'sandbag', 'supply_crate_green', 'ammo_crate', 'trash_bin', 'debris'], (4, 3, 69, 70), 46)
    p.litter(150)
    shatter(p, 0.4)
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete'}, longest=9)
    p.jigs = [(W - 1, G + 1, 20, 'east', 'staff', None)]
    p.wrap((W - 2, G + 1, 21))
    return p


def intake(v=0):
    W, D = 72, 72
    p = Zone('intake_%d' % v, W, D, 10900 + v)
    p.ground(lambda x, z: p.field(x, z))
    p.area(0, 2, 68, 39, 'yard')
    p.area(0, 18, 42, 24, 'road')
    wall(p, (W - 1, 0), (W - 1, 42), (-1, 0))
    wall(p, (0, 42), (W - 1, 42), (0, -1))
    tower(p, 62, 33, 'north')
    reg = tent(p, 46, 3, 13, 25, 'tan' if v == 0 else 'olive', 'R', door='west', torn=0.1)
    fit_out(p, reg)
    p.mount('sign_registration', 45, G + 5, 15, 'west')
    barricade(p, 4, 3, 22, 3)
    barricade(p, 4, 15, 22, 15, gap=(12, 14))
    barricade(p, 4, 4, 4, 14)
    barricade(p, 22, 4, 22, 14, wire=False)
    for x in range(6, 21, 3):
        if p.open(x, 5) and p.open(x, 6):
            p.mod(p.R.choice(['camp_cot_olive', 'camp_cot_blue']), x, G + 1, 5, 'north')
            p.keep |= {(x, G + 1, 5), (x, G + 1, 6)}
            p.no_furniture |= {(x, 5), (x, 6)}
    scatter(p, ['blanket_pile', 'suitcase', 'duffel_bag', 'water_jugs', 'corpse_bitten', 'backpack', 'blood_pool', 'corpse_torso'], (5, 8, 21, 14), 9)
    p.park('school_bus' if v == 0 else 'city_bus', 8, 27, 'east')
    p.park('city_bus_wrecked' if v == 0 else 'school_bus_burnt', 24, 32, 'east')
    p.park('ambulance', 30, 20, 'east')
    for x in range(4, 22):
        for z in range(34, 40):
            if p.n(x, z, 3, 44) < 0.6 and p.open(x, z):
                name = p.R.choice(['suitcase', 'suitcase', 'duffel_bag', 'backpack', 'blanket_pile', 'relief_boxes'])
                p.prop(name, x, z)
    prefab(p, 44, 30, 13, 9, 'J', (0, 4), loot=SUPPLY)
    prefab(p, 26, 27, 9, 11, 'Z', (4, 0), loot=MEDICAL) if v == 1 else prefab(p, 34, 27, 9, 11, 'Z', (0, 5), loot=MEDICAL)
    p.big('notice_board', 40, 16, 'south', [(-1, 0), (0, 0), (1, 0)])
    p.keep |= {(40 + dx, G + 2, 16) for dx in (-1, 0, 1)}
    for z in range(6, 26, 3):
        p.prop('queue_barrier', 43, z, 'east')
    for x, z, f in ((24, 17, 'south'), (2, 26, 'south'), (42, 38, 'north'), (60, 30, 'south')):
        post(p, 'portable_floodlight', x, z, f)
    post(p, 'loudspeaker_pole', 23, 25, 'south')
    p.mount('banner_biohazard', 20, G + 8, 43, 'south')
    p.mount('sign_quarantine', 44, G + 6, 43, 'south')
    forecourt(p, 0, 68)
    cells = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    for x, z, name in ((8, 67, 'camp_tent_orange'), (20, 66, 'camp_tent_blue'), (32, 67, 'camp_tent_olive'), (50, 66, 'camp_tent_blue')):
        if p.chance(0.85):
            p.big(name, x, z, 'north', cells)
    for x in (14, 26, 42):
        if p.prop('oil_drum', x, 65):
            p.prop('folding_chair', x + 1, 65, 'west')
    scatter(p, BODIES + ['blood_pool', 'blood_pool', 'shell_casings', 'traffic_cone', 'suitcase', 'duffel_bag', 'trash_bin', 'debris', 'water_jugs'], (2, 3, 68, 70), 52)
    p.litter(160)
    vines(p, 0.012, walls={PANEL, STAINED, MOSSY, CRACKED, 'gray_concrete', 'light_gray_concrete'}, longest=9)
    p.jigs = [(0, G + 1, 20, 'west', 'intake', None)]
    p.wrap((1, G + 1, 21))
    return p


VARIANTS = 2
PIECES = {'plaza': plaza, 'arena': arena, 'gate': gate, 'hood_w': hood_w, 'hospital': hospital, 'hood_n': hood_n, 'camp': camp, 'staff': staff, 'intake': intake}
SINGLE = {'arena'}
OFFSETS = {'hood_n': (0, 0), 'arena': (72, 0), 'camp': (143, 0), 'hood_w': (0, 72), 'plaza': (72, 72), 'hospital': (143, 72), 'staff': (0, 143), 'gate': (72, 143),
           'intake': (143, 143)}
POPULATION = {'min': 36, 'max': 50, 'active_cap': 22, 'specials': 1.3, 'respawn_days': 5.0}


def assemble():
    import shutil
    base = os.path.join(DATA, 'worldgen/template_pool', ROOT.rstrip('/'))
    shutil.rmtree(base, ignore_errors=True)
    shutil.rmtree(os.path.join(DATA, 'structure', ROOT.rstrip('/')), ignore_errors=True)
    shutil.rmtree(os.path.join(DATA, 'worldgen/template_pool/quarantine_outpost'), ignore_errors=True)
    old = os.path.join(DATA, 'structure/quarantine_outpost.nbt')
    if os.path.exists(old):
        os.remove(old)
    os.makedirs(base, exist_ok=True)
    built = {}
    for key, fn in PIECES.items():
        names = []
        for v in range(1 if key in SINGLE else VARIANTS):
            piece = fn(v)
            built.setdefault(key, []).append(piece)
            names.append(piece.name)
        pool = 'start' if key == 'plaza' else key
        json.dump({'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': NS + ROOT + n,
                   'processors': 'minecraft:empty', 'projection': 'rigid'}} for n in names]}, open(os.path.join(base, pool + '.json'), 'w'), indent=2)
    path = os.path.join(DATA, 'worldgen/structure/quarantine_outpost.json')
    s = json.load(open(path))
    s.update({'terrain_adaptation': 'none', 'start_pool': NS + 'quarantine/start', 'size': 3, 'max_distance_from_center': 112, 'max_slope': 5, 'floor_offset': 1 - G})
    s['distribution'].update({'extent': 113, 'surface_extent': 108, 'terrain': 'normal'})
    s['population'] = POPULATION
    json.dump(s, open(path, 'w'), indent=2)
    for v in range(VARIANTS):
        whole = Struct(215, 50, 215)
        for key, (ox, oz) in OFFSETS.items():
            piece = built[key][min(v, len(built[key]) - 1)]
            for (x, y, z), b in piece.blocks.items():
                if b[0] not in ('air', 'jigsaw') and y >= G:
                    whole.blocks[(x + ox, y - G, z + oz)] = b
        os.makedirs(PREV, exist_ok=True)
        whole.render(os.path.join(PREV, 'quar_whole_%d.png' % v), yaw=145, pitch=38, scale=5, size=(1900, 1400))
    return built


SAMPLES = PIECES


def render(p, name, yaw=-35, pitch=34, scale=10, cut=None, size=(1700, 1250)):
    os.makedirs(PREV, exist_ok=True)
    s = Struct(*p.size)
    s.blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw') and k[1] >= G and (cut is None or k[1] <= cut)}
    s.render(os.path.join(PREV, name + '.png'), yaw=yaw, pitch=pitch, scale=scale, size=size)


if __name__ == '__main__':
    if sys.argv[1:2] == ['piece']:
        piece = PIECES[sys.argv[2]](int(sys.argv[3]) if len(sys.argv) > 3 else 0)
        render(piece, 'quar_' + sys.argv[2], yaw=145, pitch=40)
    else:
        assemble()
