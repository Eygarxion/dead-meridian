import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import burnpit as bp
import burnsite as bs
import lib
from arch import Grid, Site, furnish
from city_lib import shatter
from kit import DATA, HORIZ, OPP, PREV, STEP, Struct, full, turn

M = 'deadmeridian:'
NS = 'deadmeridian:'
ROOT = 'fairground/'
g = bs.SUB
LOOT = NS + 'chests/city'
STORE = NS + 'chests/city_store'
QUARTERS = NS + 'chests/nuclear_quarters'
RARE = NS + 'chests/boss_arena'
CANVAS = {'red': M + 'striped_canvas_red', 'teal': M + 'striped_canvas_teal', 'purple': M + 'striped_canvas_purple'}
TORN = {'red': M + 'torn_canvas_red', 'teal': M + 'torn_canvas_teal', 'purple': M + 'torn_canvas_red'}
PLANK = {c: M + 'painted_planks_' + c for c in ('red', 'teal', 'yellow', 'cream', 'purple')}
BEAM = {c: M + 'ride_beam_' + c for c in ('white', 'red', 'teal')}
TRUSS = M + 'steel_truss'
LEFT = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
RIGHT = {v: k for k, v in LEFT.items()}
LITTER = ['scattered_tickets', 'scattered_tickets', 'dead_leaves', 'dead_leaves', 'debris', 'scattered_papers', 'broken_glass', 'blood_pool']
WRECKS = bs.WRECKS + ['taxi', 'sedan_blue', 'suv_black', 'hatchback_overgrown']

lib.COLORS.update({
    M + 'striped_canvas_red': (150, 96, 92), M + 'striped_canvas_teal': (120, 148, 138), M + 'striped_canvas_purple': (140, 118, 112),
    M + 'torn_canvas_red': (132, 84, 82), M + 'torn_canvas_teal': (104, 130, 122), M + 'painted_planks_red': (160, 62, 58),
    M + 'painted_planks_teal': (72, 124, 118), M + 'painted_planks_yellow': (204, 172, 98), M + 'painted_planks_cream': (200, 188, 164),
    M + 'painted_planks_purple': (104, 82, 122), M + 'steel_truss': (140, 112, 96), M + 'ride_beam_white': (204, 198, 186), M + 'ride_beam_red': (156, 60, 56),
    M + 'ride_beam_teal': (72, 118, 114), M + 'velvet_curtain': (122, 38, 46), M + 'coaster_track': (132, 84, 70), M + 'coaster_track_slope': (132, 84, 70),
    M + 'ferris_gondola_red': (160, 62, 58), M + 'ferris_gondola_yellow': (204, 172, 98), M + 'ferris_gondola_teal': (72, 124, 118),
    M + 'ferris_gondola_purple': (104, 82, 122), M + 'ferris_gondola_wrecked': (200, 188, 164), M + 'coaster_car_red': (160, 62, 58), M + 'coaster_car_teal': (72, 124, 118),
    M + 'bumper_car_red': (160, 62, 58), M + 'bumper_car_teal': (72, 124, 118), M + 'bumper_car_yellow': (204, 172, 98), M + 'bumper_car_purple': (104, 82, 122),
    M + 'teacup_red': (160, 62, 58), M + 'teacup_teal': (72, 124, 118), M + 'teacup_yellow': (204, 172, 98), M + 'carousel_horse_white': (220, 214, 200),
    M + 'carousel_horse_black': (54, 50, 52), M + 'carousel_horse_brown': (138, 98, 66), M + 'popcorn_cart': (176, 70, 62), M + 'ice_cream_cart': (150, 190, 180),
    M + 'cotton_candy_machine': (206, 150, 162), M + 'mascot_statue': (208, 172, 100), M + 'balloon_cluster': (204, 100, 90), M + 'mirror_panel': (150, 170, 174),
    M + 'mirror_panel_broken': (110, 126, 130), M + 'food_counter': (200, 188, 164), M + 'queue_barrier': (166, 168, 166), M + 'turnstile': (150, 152, 150),
    'red_sand': (190, 102, 33), 'red_terracotta': (143, 61, 47), 'white_terracotta': (210, 178, 161), 'yellow_terracotta': (186, 133, 35), 'cyan_terracotta': (87, 91, 91),
    'purple_terracotta': (118, 70, 86), 'smooth_sandstone': (223, 214, 170), 'sand': (219, 207, 163), 'spruce_planks': (114, 84, 48), 'dark_oak_planks': (66, 43, 20),
    'stripped_spruce_log': (116, 90, 52), 'spruce_log': (58, 37, 16), 'mossy_stone_bricks': (115, 121, 105), 'cracked_stone_bricks': (118, 117, 118),
    'stone_bricks': (122, 121, 122), 'smooth_stone': (158, 158, 158), 'andesite': (136, 136, 136), 'polished_andesite': (132, 134, 133), 'red_wool': (160, 39, 34),
    'chain': (60, 64, 74), 'ladder': (124, 96, 54), 'white_concrete': (207, 213, 214), 'black_wool': (20, 21, 25), 'purple_wool': (121, 42, 172),
    'blackstone': (42, 36, 41), 'deepslate_tiles': (54, 54, 55), 'bone_block': (229, 225, 207), 'quartz_block': (235, 229, 222), 'green_terracotta': (76, 83, 42),
    'lime_terracotta': (103, 117, 52), 'moss_block': (89, 109, 45), 'mud_bricks': (137, 104, 79), 'packed_mud': (142, 106, 79), 'calcite': (223, 224, 220),
    'dripstone_block': (134, 107, 92), 'pointed_dripstone': (134, 107, 92), 'crimson_planks': (101, 48, 70), 'warped_planks': (43, 104, 99),
    'black_stained_glass': (25, 25, 25), 'tinted_glass': (44, 38, 46), 'oak_log': (109, 85, 50), 'oak_leaves': (60, 110, 40), 'azalea_leaves': (90, 118, 44),
})
for _n in ('sign_tickets', 'sign_snacks', 'sign_prizes', 'sign_arcade', 'sign_ferris', 'sign_coaster', 'sign_carousel', 'sign_bumper', 'sign_haunted',
           'sign_mirrors', 'sign_staff', 'sign_circus', 'sign_gifts', 'sign_ice_cream', 'poster_funfair', 'poster_circus'):
    lib.COLORS[M + _n] = (124, 56, 64)


class Lot(bs.Yard):
    def __init__(self, name, sx, sz, seed, sy=18):
        super().__init__(name, sx, sz, seed, sy=sy)
        self.path = ROOT + name
        self.loot = LOOT

    def pave(self, x, z, kind='walk'):
        n = self.n(x, z, 4, 31)
        m = self.n(x, z, 1.5, 32)
        if kind == 'walk':
            b = 'mossy_stone_bricks' if n > 0.7 else 'cracked_stone_bricks' if m > 0.72 else 'stone_bricks'
            if n > 0.88:
                b = 'grass_block'
        elif kind == 'plaza':
            b = 'polished_andesite' if (x // 3 + z // 3) % 2 else 'smooth_stone'
            if m > 0.8:
                b = 'andesite'
        else:
            b = 'gray_concrete' if n < 0.8 else 'cobblestone'
        self.set(x, g, z, b)

    def field(self, x, z):
        n = self.n(x, z, 6, 41)
        return 'grass_block' if n < 0.62 else 'coarse_dirt' if n < 0.8 else 'podzol' if n < 0.9 else 'moss_block'

    def weeds(self, rate=0.22):
        sx, sy, sz = self.size
        for x in range(sx):
            for z in range(sz):
                if self.get(x, g, z) in ('grass_block', 'moss_block', 'podzol') and self.get(x, g + 1, z) is None and (x, g + 1, z) not in self.keep and self.chance(rate):
                    self.set(x, g + 1, z, self.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'dandelion', 'poppy', 'dead_bush']))

    def bush(self, x, z, r=2):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                for dy in range(0, r + 1):
                    if dx * dx + dz * dz + dy * dy * 2 <= r * r + self.R.random() and self.get(x + dx, g + 1 + dy, z + dz) is None and self.inside(x + dx, z + dz):
                        self.set(x + dx, g + 1 + dy, z + dz, 'azalea_leaves' if self.chance(0.4) else 'oak_leaves', persistent='true', distance='7', waterlogged='false')
                        self.no_furniture.add((x + dx, z + dz))

    def tree(self, x, z, h=6):
        for y in range(g + 1, g + 1 + h):
            self.set(x, y, z, 'oak_log', axis='y')
        self.no_furniture.add((x, z))
        top = g + h
        for dy in range(-2, 2):
            r = 2 if dy < 0 else 1
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if (abs(dx) == r and abs(dz) == r and self.chance(0.6)) or not self.inside(x + dx, z + dz):
                        continue
                    if self.get(x + dx, top + dy, z + dz) is None:
                        self.set(x + dx, top + dy, z + dz, 'oak_leaves', persistent='true', distance='7', waterlogged='false')

    def litter(self, count, box=None):
        sx, _, sz = self.size
        x0, z0, x1, z1 = box or (1, 1, sx - 2, sz - 2)
        for _ in range(count):
            x, z = self.R.randint(x0, x1), self.R.randint(z0, z1)
            if self.open(x, z):
                self.mod(self.R.choice(LITTER), x, g + 1, z, self.R.choice(HORIZ))

    def hang(self, name, x, y, z, facing='north'):
        if self.get(x, y, z) is not None:
            return False
        self.mod(name, x, y, z, facing)
        self.keep.add((x, y, z))
        return True

    def lamp_post(self, x, z, facing):
        return self.prop('street_lamp', x, z, facing)

    jigs = ()

    def done(self, entry, tufts=0.2):
        self.weeds(tufts)
        self.entry = entry
        return self.wrap()

    def wrap(self):
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check() if self.entry else {'rooms': 0, 'bad': [], 'connections': '-', 'decor': '-'}
        self.seal()
        bad = report.get('bad') or []
        sx, sy, sz = self.size
        print('%-14s %3dx%2dx%3d rooms %2d bad %d conn %s decor %s' % (self.name, sx, sy, sz, report.get('rooms', 0), len(bad), report.get('connections'), report.get('decor')),
              bad if bad else '')
        return report

    def seal(self):
        sx, sy, sz = self.size
        tops = {}
        for (x, y, z), b in self.blocks.items():
            if b[0] != 'air':
                tops[(x, z)] = max(tops.get((x, z), 0), y)
        for x in range(sx):
            for z in range(sz):
                for y in range(g + 1, sy):
                    if (x, y, z) not in self.blocks:
                        self.blocks[(x, y, z)] = ('air', {})
        for x, y, z, front, name, pool in self.jigs:
            self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': NS + 'fair_' + name, 'target': NS + 'fair_' + name,
                                   'pool': NS + ROOT + pool if pool else 'minecraft:empty', 'joint': 'aligned', 'final_state': 'minecraft:air',
                                   'selection_priority': 0, 'placement_priority': 0}
            self.set(x, y, z, 'jigsaw', orientation=front + '_up')
        Struct.save(self, os.path.join(DATA, 'structure', self.path + '.nbt'))


class Frame:
    def __init__(self, p, x, z, facing):
        self.p, self.x, self.z, self.facing = p, x, z, facing

    def at(self, u, v):
        dx, dz = turn(self.facing, u, v)
        return self.x + dx, self.z + dz

    def set(self, u, y, v, name, **props):
        x, z = self.at(u, v)
        self.p.set(x, y, z, name, **props)

    def get(self, u, y, v):
        x, z = self.at(u, v)
        return self.p.get(x, y, z)

    def mod(self, name, u, y, v, rel='front', **props):
        x, z = self.at(u, v)
        f = {'front': self.facing, 'back': OPP[self.facing], 'left': LEFT[self.facing], 'right': RIGHT[self.facing]}[rel]
        if self.p.get(x, y, z) is None:
            self.p.mod(name, x, y, z, f, **props)
            self.p.keep.add((x, y, z))
            self.p.no_furniture.add((x, z))
            return True
        return False

    def block(self, u, v):
        x, z = self.at(u, v)
        self.p.no_furniture.add((x, z))


def stall(p, x, z, facing, w, d, color, kind, sign=None, h=4, wrecked=False):
    f = Frame(p, x, z, facing)
    plank = PLANK[color]
    tone = {'red': 'red', 'teal': 'teal', 'yellow': 'red', 'cream': 'teal', 'purple': 'purple'}[color]
    canvas = CANVAS[tone]
    for u in range(w):
        for v in range(d):
            f.set(u, g, v, 'spruce_planks')
            f.block(u, v)
            side = u in (0, w - 1)
            back = v == d - 1
            post = side and v == 0
            for y in range(g + 1, g + h + 1):
                if post:
                    f.set(u, y, v, 'stripped_spruce_log', axis='y')
                elif back or side:
                    if wrecked and p.n(u * 3 + y, v + x, 2, 77) > 0.72 and y > g + 1:
                        continue
                    f.set(u, y, v, plank)
                elif v == 0 and y == g + h:
                    f.set(u, y, v, plank)
    for u in range(-1, w + 1):
        for v in range(-1, d + 1):
            if wrecked and p.n(u + x, v + z, 3, 78) > 0.6:
                continue
            ridge = 1 if 1 <= v <= d - 2 else 0
            block = TORN[tone] if p.n(u + x * 3, v + z * 3, 2, 79) > 0.86 else canvas
            f.set(u, g + h + 1 + ridge, v, block)
            if ridge and v in (1, d - 2):
                f.set(u, g + h + 1, v, canvas)
    for u in range(1, w - 1):
        if kind in ('popcorn', 'snack', 'ice'):
            f.mod('food_counter', u, g + 1, 0, 'front')
        else:
            f.set(u, g + 1, 0, plank)
            f.block(u, 0)
    back_items = {
        'popcorn': ['popcorn_cart', None, 'fridge', 'trash_bin', 'cotton_candy_machine'], 'snack': ['stove', 'kitchen_counter', 'fridge', 'kitchen_sink', None, 'vending_machine'],
        'ice': ['fridge', 'ice_cream_cart', None, 'fridge', 'kitchen_counter'], 'prize': ['prize_shelf'] * 5 + [None],
        'ring': ['prize_shelf', None, 'toy_box', 'prize_shelf', None, 'prize_shelf'], 'cans': ['prize_shelf', 'gift_boxes', None, 'prize_shelf', 'toy_box'],
        'gift': ['store_shelf', 'store_shelf', 'prize_shelf', 'store_shelf', 'prize_shelf', 'store_shelf'],
    }[kind]
    for u in range(1, w - 1):
        name = back_items[(u + x + z) % len(back_items)]
        if not name or not p.chance(0.85):
            continue
        ux, uz = f.at(u, d - 2)
        if p.get(ux, g + 1, uz) is not None:
            continue
        if name in ('fridge', 'store_shelf', 'vending_machine'):
            p.tall(name, ux, g + 1, uz, facing)
            p.keep |= {(ux, g + 1, uz), (ux, g + 2, uz)}
        else:
            f.mod(name, u, g + 1, d - 2, 'front')
    mid = d - 3 if d > 4 else 1
    if kind == 'ring':
        for u in range(2, w - 2, 2):
            f.mod('ring_toss', u, g + 1, mid, 'front')
    if kind == 'cans':
        for u in range(1, w - 1, 2):
            f.mod('can_pyramid', u, g + 1, mid, 'front')
    if kind in ('prize', 'ring', 'cans', 'gift') and p.chance(0.8):
        f.mod(p.R.choice(['plush_bear', 'plush_rabbit', 'gift_boxes']), 1 + p.R.randint(0, w - 3), g + 2, 0, 'front')
    if kind in ('snack', 'ice', 'gift', 'popcorn') and p.chance(0.6):
        f.mod('cash_register', w - 2, g + 2, 0, 'back') if kind == 'gift' else None
    if sign:
        sx, sz = f.at(w // 2, -1)
        if p.get(sx, g + h, sz) is None:
            p.mod(sign, sx, g + h, sz, facing)
            p.keep.add((sx, g + h, sz))
    if p.chance(0.5):
        cx, cz = f.at(1 + p.R.randint(0, w - 3), d - 2)
        if p.get(cx, g + 1, cz) is None:
            p.chest(cx, g + 1, cz, facing, STORE)
    return f


def line(p, a, b, block, **props):
    x, y, z = a
    cells = [(x, y, z)]
    while (x, y, z) != tuple(b):
        best = None
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            nx, ny, nz = x + dx, y + dy, z + dz
            t = max(0.0, min(1.0, ((nx - a[0]) * (b[0] - a[0]) + (ny - a[1]) * (b[1] - a[1]) + (nz - a[2]) * (b[2] - a[2])) /
                             max(1e-9, (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)))
            off = math.dist((nx, ny, nz), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t))
            score = (math.dist((nx, ny, nz), b), off)
            if math.dist((nx, ny, nz), b) < math.dist((x, y, z), b) and (best is None or (off, score[0]) < best[0]):
                best = ((off, score[0]), (nx, ny, nz))
        x, y, z = best[1]
        cells.append((x, y, z))
    for c in cells:
        p.set(*c, block, **props)
        p.no_furniture.add((c[0], c[2]))
    return cells


def ell(x, z, cx, cz, a, b):
    return math.hypot((x - cx) / a, (z - cz) / b)


def backstage_room(p, room):
    kind = room.kind
    x0, z0, x1, z1 = p.bounds(room)
    if kind == 'Q':
        p.wall_run(room, ['costume_rack', 'mirror_panel', 'costume_rack', None, 'mannequin', 'mirror_panel', 'show_trunk', None, 'wardrobe'], rate=0.9)
        for x in range(x0 + 2, x1 - 1, 3):
            z = (z0 + z1) // 2
            if p.fits(room, [(x, z)]):
                p.item(room, p.R.choice(['mannequin', 'show_trunk', 'costume_rack']), x, z, p.R.choice(HORIZ))
        p.lights(room)
        p.mess(room, papers=2, blood=1, bodies=1)
    elif kind == 'R':
        p.wall_run(room, ['show_trunk', 'scare_figure_clown', None, 'show_trunk', 'store_shelf', None, 'gift_boxes', 'toy_box', 'chest', None, 'balloon_cluster'], rate=0.85)
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1, 3):
                if p.fits(room, [(x, z)]) and p.chance(0.6):
                    p.item(room, p.R.choice(['show_trunk', 'show_trunk', 'gift_boxes', 'oil_drum', 'teacup_red', 'carousel_horse_brown']), x, z, p.R.choice(HORIZ))
        p.lights(room, step=6)
        p.mess(room, papers=1, blood=1, bodies=0)
    elif kind == 'M':
        slots = p.ring(room, solid_back=True)
        k = 0
        for x, z, f in slots:
            dx, dz = STEP[f]
            if k % 3 == 0 and p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z), (x + dx, z + dz)]):
                p.item(room, 'mirror_panel' if p.chance(0.7) else 'mirror_panel_broken', x, z, f)
                p.item(room, 'stool', x + dx, z + dz, OPP[f])
            k += 1
        p.wall_run(room, ['costume_rack', None, 'show_trunk', None], rate=0.5)
        p.lights(room, step=4)
        p.mess(room, papers=2, blood=2, bodies=1)
    else:
        furnish(p, room)


def bigtop(seed=9901):
    W, D = 91, 102
    p = Lot('bigtop', W, D, seed, sy=56)
    cx, cz = 45, 59
    A, B, a, b = 43.0, 38.0, 31.5, 26.5
    EDGE, PEAK = g + 12, g + 44
    quarter = [(int(round(cx + math.cos((k + 0.5) * math.pi / 5) * a * 0.62)), int(round(cz + math.sin((k + 0.5) * math.pi / 5) * b * 0.62))) for k in range(10)]
    WALL = 5
    GATE = 6
    p.loot = LOOT

    def rout(x, z):
        return ell(x, z, cx, cz, A, B)

    def rin(x, z):
        return ell(x, z, cx, cz, a, b)

    def roof(x, z):
        dx = max(abs(x - cx) - 13, 0)
        rr = math.hypot(dx / (A - 13), (z - cz) / B)
        sag = 1 - 0.3 * (1 - (min(abs(x - cx), 13) / 13.0) ** 2)
        bump = max([0.0] + [2.6 * (1 - math.hypot(x - qx, z - qz) / 5.0) for qx, qz in quarter])
        scallop = 1 if rr > 0.9 and int(math.atan2(z - cz, x - cx) * 20 / math.pi) % 2 == 0 else 0
        return int(round(EDGE + (PEAK - EDGE) * sag * max(0.0, 1 - rr) ** 1.22 + bump * (rr < 0.85) + scallop))

    def tier(x, z):
        d = (rin(x, z) - 1) * 29
        return min(g + WALL + int(d // 2), g + 9), d

    p.ground(lambda x, z: p.field(x, z))
    arena, stands, ring_wall, shell = set(), set(), set(), set()
    for x in range(W):
        for z in range(D):
            if rout(x, z) > 1:
                continue
            near = [(x + dx, z + dz) for dx, dz in STEP.values()]
            if any(rout(*n) > 1 for n in near):
                shell.add((x, z))
            elif rin(x, z) <= 1:
                arena.add((x, z))
            elif any(rin(*n) <= 1 for n in near):
                ring_wall.add((x, z))
            else:
                stands.add((x, z))
    south_gate = lambda x, z: abs(x - cx) <= 2 and z > cz
    north_gate = lambda x, z: abs(x - cx) <= 2 and z < cz
    aisle = lambda x, z: abs(z - cz) <= 1
    for x, z in arena:
        n = p.n(x, z, 5, 11)
        p.set(x, g, z, 'smooth_sandstone' if n < 0.3 else 'sand' if n < 0.74 else 'coarse_dirt')
        p.set(x, g - 1, z, 'sandstone')
    for x, z in ring_wall:
        gate = south_gate(x, z) or north_gate(x, z)
        k = int(math.atan2(z - cz, x - cx) * 14 / math.pi)
        for y in range(g + 1, g + WALL + 1):
            if gate and y <= g + GATE:
                p.keep.add((x, y, z))
                continue
            p.set(x, y, z, PLANK['red'] if k % 2 else PLANK['cream'])
        p.set(x, g, z, 'smooth_stone')
        p.no_furniture.add((x, z))
    for x, z in stands:
        h, d = tier(x, z)
        tunnel = abs(x - cx) <= 3 and True
        if tunnel:
            h = max(h, g + GATE + 1)
        p.set(x, g, z, 'gray_concrete' if p.n(x, z, 3, 12) < 0.75 else 'cobblestone')
        k = (h - g) % 3
        if tunnel and abs(x - cx) == 3:
            for y in range(g + 1, h):
                p.set(x, y, z, PLANK['teal'] if z > cz else PLANK['purple'])
            p.no_furniture.add((x, z))
        p.set(x, h, z, [PLANK['cream'], PLANK['red'], PLANK['yellow']][k] if p.n(x, z, 2, 13) < 0.86 else 'spruce_planks')
        if aisle(x, z) and int(d) % 2 == 1 and h < g + 9:
            p.stairs(x, h + 1, z, 'east' if x > cx else 'west', block='spruce_stairs')
        elif not aisle(x, z) and abs(x - cx) > 4 and int(d) % 2 == 1 and h < g + 9 and p.n(x, z, 1, 14) > 0.3 and (x + z) % 9 != 0:
            pass
        if not tunnel and int(d) % 4 == 2 and (x * 7 + z * 3) % 5 == 0:
            for y in range(g + 1, h):
                p.set(x, y, z, 'stripped_spruce_log', axis='y')
            p.no_furniture.add((x, z))
    for side in (-1, 1):
        for i in range(5):
            x = cx + side * (int(a) - 5 + i + 1)
            for z in (cz - 1, cz, cz + 1):
                if (x, z) in arena:
                    for y in range(g + 1, g + 1 + i):
                        p.set(x, y, z, PLANK['cream'])
                    p.stairs(x, g + 1 + i, z, 'east' if side > 0 else 'west', block='spruce_stairs')
                    p.no_furniture.add((x, z))
    for z_side, zz in (('south', cz + 30), ('north', cz - 30)):
        for dxs in (-3, 3):
            for z in range(zz - 1, zz + 1):
                for y in (g + 1, g + 2, g + 3):
                    p.set(cx + dxs, y, z, None)
                    p.keep.add((cx + dxs, y, z))
    for x, z in shell:
        gate = south_gate(x, z) or north_gate(x, z)
        top = roof(x, z)
        k = int(math.atan2(z - cz, x - cx) * 20 / math.pi)
        p.set(x, g, z, 'smooth_stone')
        for y in range(g + 1, top + 1):
            if gate and y <= g + GATE:
                p.keep.add((x, y, z))
                continue
            if y <= g + 2:
                block = 'stone_bricks' if p.n(x + z, y, 2, 15) < 0.8 else 'mossy_stone_bricks'
            elif k % 6 == 0:
                block = BEAM['white']
            else:
                block = CANVAS['red'] if p.n(x * 2 + y, z * 2, 3, 16) < 0.84 else TORN['red']
            p.set(x, y, z, block)
        p.no_furniture.add((x, z))
    holes = [(cx + 16, cz - 9, 6.5), (cx - 22, cz + 12, 5), (cx + 4, cz + 20, 4)]
    inner = arena | stands | ring_wall
    for x, z in inner:
        top = roof(x, z)
        hole = any(math.hypot(x - hx, z - hz) + (p.n(x, z, 2, 17) - 0.5) * 4 < hr for hx, hz, hr in holes)
        low = min([roof(x + dx, z + dz) for dx, dz in STEP.values() if (x + dx, z + dz) in inner or (x + dx, z + dz) in shell] or [top])
        sector = int(math.atan2(z - cz, x - cx) * 12 / math.pi) % 2
        for y in range(min(top, low), top + 1):
            if hole:
                continue
            edge_hole = any(math.hypot(x - hx, z - hz) < hr + 2.5 for hx, hz, hr in holes)
            block = TORN['red'] if edge_hole and p.n(x, z, 1.5, 18) > 0.4 else CANVAS['red'] if sector else CANVAS['purple'] if abs(x - cx) < 14 and abs(z - cz) < 5 else CANVAS['red']
            p.set(x, y, z, block)
    for mx in (cx - 13, cx + 13):
        for x in (mx, mx + 1):
            for z in (cz, cz + 1):
                for y in range(g + 1, PEAK + 3):
                    p.set(x, y, z, BEAM['white'] if (y // 4) % 2 else BEAM['red'])
                p.no_furniture.add((x, z))
        for y in range(PEAK + 3, PEAK + 7):
            p.set(mx, y, cz, 'spruce_fence')
        for fx in (1, 2, 3):
            p.set(mx + fx, PEAK + 6, cz, 'red_wool')
            p.set(mx + fx, PEAK + 5, cz, 'red_wool') if fx < 3 else None
        for dx in range(-1, 3):
            for dz in range(-1, 3):
                if p.get(mx + dx, g + 11, cz + dz) is None:
                    p.set(mx + dx, g + 11, cz + dz, PLANK['yellow'])
        for y in range(g + 1, g + 12):
            p.set(mx + (2 if mx < cx else -1), y, cz, 'ladder', facing='east' if mx < cx else 'west', waterlogged='false')
            p.keep.add((mx + (2 if mx < cx else -1), y, cz))
        p.set(mx + (2 if mx < cx else -1), g + 11, cz, 'ladder', facing='east' if mx < cx else 'west', waterlogged='false')
    for x in range(cx - 10, cx + 12):
        if p.get(x, g + 12, cz) is None:
            p.set(x, g + 12, cz, 'spruce_fence')
    for x, z in quarter:
        for y in range(g + 1, roof(x, z)):
            p.set(x, y, z, BEAM['teal'] if y <= g + 3 else BEAM['white'])
        p.no_furniture.add((x, z))
    TR = g + 12
    for x, z in arena:
        r = ell(x, z, cx, cz, a * 0.62, b * 0.62)
        if abs(r - 1) < 0.035 and p.get(x, TR, z) is None:
            p.set(x, TR, z, TRUSS)
            if (x + z) % 4 == 0 and p.get(x, TR - 1, z) is None:
                toward = 'south' if z < cz - 6 else 'north' if z > cz + 6 else 'east' if x < cx else 'west'
                p.hang('stage_light', x, TR - 1, z, toward)
    ring_c = (cx, cz + 4)
    for x, z in arena:
        r = math.hypot(x - ring_c[0], z - ring_c[1])
        if 8.0 <= r < 8.9:
            k = int(math.atan2(z - ring_c[1], x - ring_c[0]) * 16 / math.pi)
            if k % 8 in (3,):
                continue
            p.set(x, g + 1, z, 'red_terracotta' if k % 2 else 'white_terracotta')
            p.no_furniture.add((x, z))
        elif r < 8:
            p.set(x, g, z, 'sand' if p.n(x, z, 3, 19) < 0.8 else 'red_sand')
    for x in range(cx - 4, cx + 5):
        for z in range(cz - int(b) - 1, cz - int(b) + 5):
            if (x, z) in arena:
                p.set(x, g, z, 'dark_oak_planks')
    gz = min(z for x, z in ring_wall if x == cx)
    for x in range(cx - 4, cx + 5):
        for y in range(g + WALL + 1, g + WALL + 8):
            if abs(x - cx) == 4 or y >= g + WALL + 6:
                p.set(x, y, gz, M + 'velvet_curtain')
    for x in range(cx - 3, cx + 4):
        p.set(x, g + WALL, gz + 1, PLANK['yellow'])
        p.set(x, g + WALL, gz + 2, PLANK['yellow'])
        p.set(x, g + WALL + 1, gz + 2, 'spruce_fence') if abs(x - cx) != 0 else None
    for x in (cx - 3, cx + 3):
        for y in range(g + 1, g + WALL):
            p.set(x, y, gz + 2, 'stripped_spruce_log', axis='y')
        p.no_furniture.add((x, gz + 2))
    for x in (cx - 2, cx + 2):
        for y in (g + 3, g + 4):
            p.set(x, y, gz, M + 'velvet_curtain')
            p.keep.discard((x, y, gz))
    for x in range(cx - 2, cx + 3):
        p.set(x, g + 4, gz, M + 'velvet_curtain')
    wx0, wz0, ww, wd, wh = 18, 2, 55, 19, 6
    grid = Grid(ww, wd, 'c')
    grid.h(0, 0, ww - 1).h(wd - 1, 0, ww - 1).v(0, 0, wd - 1).v(ww - 1, 0, wd - 1)
    grid.h(11, 0, ww - 1)
    grid.fill(1, 1, 12, 10, 'Q').v(13, 0, 11).fill(14, 1, 22, 10, 'M').v(23, 0, 11).fill(24, 1, 34, 10, 'R').v(35, 0, 11)
    grid.fill(36, 1, 43, 10, 'l').v(44, 0, 11).fill(45, 1, 49, 10, 'p').v(50, 0, 11).fill(51, 1, 53, 4, 't').h(5, 50, 54).fill(51, 6, 53, 10, 'w')
    grid.put('D', (6, 11), (18, 11), (29, 11), (40, 11), (47, 11), (52, 11), (52, 5))
    grid.fill(1, 12, ww - 2, wd - 2, 'c')
    for c in range(25, 30):
        grid.put('O', (c, wd - 1))
    grid.put('D', (0, 15), (ww - 1, 15))
    rooms = p.storey(g, wh, wx0, wz0, grid, wall='white_concrete', floor='spruce_planks', door='spruce_door', floors={'c': 'polished_andesite', 'w': 'white_concrete', 't': 'white_concrete'})
    for x in range(wx0, wx0 + ww):
        for z in range(wz0, wz0 + wd):
            edge = x in (wx0, wx0 + ww - 1) or z in (wz0, wz0 + wd - 1)
            if rout(x, z) <= 1 and z > wz0 + wd - 2:
                continue
            p.set(x, g + wh, z, 'gray_concrete' if edge else 'smooth_stone')
            if edge:
                for y in range(g + 1, g + wh):
                    cur = p.get(x, y, z)
                    if cur == 'white_concrete':
                        p.set(x, y, z, PLANK['cream'] if y - g > 2 else 'bricks')
                p.no_furniture.add((x, z))
    for x in range(wx0 + 3, wx0 + ww - 3):
        for z in (wz0,):
            if (x - wx0) % 5 in (2, 3) and p.get(x, g + 3, z) and grid.rows[1][x - wx0] not in '#tw':
                p.set(x, g + 3, z, 'glass_pane')
                p.set(x, g + 2, z, 'glass_pane')
    for z in range(wz0 + wd, gz + 1):
        for x in range(cx - 3, cx + 4):
            if (x, z) in shell or (x, z) in stands or (x, z) in ring_wall:
                if abs(x - cx) <= 2:
                    for y in range(g + 1, g + 5):
                        if p.get(x, y, z) is not None and (x, z) not in ring_wall:
                            p.set(x, y, z, None)
                        p.keep.add((x, y, z))
                    p.set(x, g, z, 'dark_oak_planks')
    for room in rooms:
        if room.kind in 'QRM':
            p.loot = RARE if room.kind == 'R' else LOOT
            backstage_room(p, room)
        elif room.kind == 'c':
            p.lights(room, step=6)
            p.mess(room, papers=6, blood=3, bodies=1)
            p.wall_run(room, ['show_trunk', None, None, 'costume_rack', None, None, None, 'trash_bin', None, None, 'toy_box', None], rate=0.6)
        else:
            p.loot = QUARTERS
            furnish(p, room)
    p.mount('sign_staff', wx0 - 1, g + 3, wz0 + 15, 'west')
    p.mount('sign_staff', wx0 + ww, g + 3, wz0 + 15, 'east')
    for x, z in sorted(stands):
        h, d = tier(x, z)
        if abs(x - cx) <= 3 or aisle(x, z):
            continue
        if int(d) % 2 == 0 and h < g + 9 and p.get(x, h + 1, z) is None and (x * 5 + z * 11) % 4 != 0 and p.n(x, z, 6, 21) < 0.7:
            dxa, dza = cx - x, cz - z
            f = ('east' if dxa > 0 else 'west') if abs(dxa) * b > abs(dza) * a else ('south' if dza > 0 else 'north')
            p.mod('wooden_bench', x, h + 1, z, f)
            p.keep.add((x, h + 1, z))
        elif p.chance(0.03) and p.get(x, h + 1, z) is None:
            p.mod(p.R.choice(LITTER + ['plush_bear', 'popcorn_cart'][:1]), x, h + 1, z, p.R.choice(HORIZ))
    under = [(x, z) for x, z in sorted(stands) if abs(x - cx) > 3 and tier(x, z)[0] - g >= 5 and p.get(x, g + 1, z) is None]
    for x, z in under:
        if p.chance(0.035):
            name = p.R.choice(['show_trunk', 'oil_drum', 'trash_bin', 'show_trunk', 'toy_box', 'gift_boxes', 'jerry_can', 'debris', 'debris', 'scattered_tickets', 'dead_leaves'])
            p.mod(name, x, g + 1, z, p.R.choice(HORIZ))
            p.keep.add((x, g + 1, z))
    chests = [c for c in under if tier(*c)[0] - g >= 8]
    p.R.shuffle(chests)
    for x, z in chests[:4]:
        if p.get(x, g + 1, z) is None:
            p.chest(x, g + 1, z, 'south', LOOT)
    for name, x, z, f in (('show_trunk', cx - 6, cz + 6, 'east'), ('show_trunk', cx + 5, cz - 2, 'north'), ('mannequin', cx - 20, cz - 8, 'east'),
                          ('scare_figure_clown', cx + 22, cz + 9, 'west'), ('corpse_bitten', cx + 6, cz + 12, 'north'), ('corpse_torso', cx - 9, cz - 12, 'north'),
                          ('corpse_legless', cx + 18, cz - 3, 'east'), ('balloon_cluster', cx - 3, cz + 22, 'north'), ('teacup_yellow', cx + 2, cz + 6, 'north'),
                          ('blood_pool', cx + 1, cz - 14, 'north'), ('blood_pool', cx - 12, cz + 9, 'north'), ('show_trunk', cx - 2, cz - 21, 'south'),
                          ('popcorn_cart', cx + 9, cz + 23, 'north'), ('ride_console', cx + 3, cz - 23, 'south')):
        p.prop(name, x, z, f)
    p.litter(120, box=(cx - 28, cz - 23, cx + 28, cz + 23))
    for k, x in enumerate(range(cx - 22, cx + 23, 4)):
        for zz, f in ((cz - int(b * math.sqrt(max(0, 1 - ((x - cx) / a) ** 2))) + 1, 'south'), (cz + int(b * math.sqrt(max(0, 1 - ((x - cx) / a) ** 2))) - 1, 'north')):
            if abs(x - cx) > 4:
                p.mount('bulb_string' if k % 3 else 'bulb_string_dead', x, g + 4, zz, f) or p.mount('bunting', x, g + 4, zz + (1 if f == 'south' else -1), f)
    sz = max(z for x, z in shell if x == cx)
    for x in (cx - 4, cx + 4):
        for y in range(g + 1, g + 9):
            p.set(x, y, sz + 1, BEAM['red'] if (y // 2) % 2 else BEAM['white'])
        p.no_furniture.add((x, sz + 1))
    for x in range(cx - 4, cx + 5):
        p.set(x, g + 8, sz + 1, PLANK['yellow'])
        p.set(x, g + 9, sz + 1, CANVAS['purple']) if abs(x - cx) < 4 else None
    for x in range(cx - 3, cx + 4):
        for y in range(g + 5, g + 8):
            p.set(x, y, sz + 1, PLANK['red'])
    p.mod('poster_circus', cx, g + 5, sz + 2, 'south')
    p.keep.add((cx, g + 5, sz + 2))
    for x in (cx - 4, cx + 4):
        p.mount('bulb_string', x, g + 4, sz + 2, 'south')
    for x in range(W):
        for z in range(D):
            r = rout(x, z)
            if 1 < r <= 1.0 + 1.6 / A and not (wx0 <= x < wx0 + ww and wz0 <= z < wz0 + wd):
                k = int(math.atan2(z - cz, x - cx) * 20 / math.pi)
                if not (abs(x - cx) <= 5 and z > cz):
                    p.set(x, EDGE, z, CANVAS['purple'])
                    if k % 2 == 0:
                        p.set(x, EDGE - 1, z, CANVAS['purple'])
    for k in range(24):
        ang = 2 * math.pi * (k + 0.5) / 24
        ex, ez = cx + math.cos(ang) * (A + 1.2), cz + math.sin(ang) * (B + 1.2)
        ox, oz = int(round(cx + math.cos(ang) * (A + 6))), int(round(cz + math.sin(ang) * (B + 6)))
        ix, iz = int(round(ex)), int(round(ez))
        if not (2 <= ox < W - 2 and 2 <= oz < D - 2) or (wx0 - 2 <= ox < wx0 + ww + 2 and oz < wz0 + wd + 2) or (abs(ox - cx) <= 8 and oz > cz):
            continue
        if p.get(ox, g + 1, oz) is None:
            p.set(ox, g + 1, oz, 'spruce_fence')
            p.set(ox, g + 2, oz, 'spruce_fence')
            p.no_furniture.add((ox, oz))
    for x in range(cx - 4, cx + 5):
        for z in range(wz0 + wd, wz0 + wd + 4):
            if rout(x, z) <= 1:
                continue
            p.set(x, g, z, 'dark_oak_planks')
            p.no_furniture.add((x, z))
            for y in range(g + 1, g + 7):
                if abs(x - cx) >= 3 or y >= g + 5:
                    p.set(x, y, z, PLANK['cream'] if abs(x - cx) >= 3 else 'smooth_stone')
                else:
                    p.keep.add((x, y, z))
    for x in range(W):
        for z in range(D):
            if rout(x, z) > 1 and not (wx0 <= x < wx0 + ww and wz0 <= z < wz0 + wd):
                if rout(x, z) < 1.09 or (abs(x - cx) <= 6 and z > cz):
                    p.pave(x, z, 'walk')
    for x, z, r in ((6, 90, 2), (84, 92, 2), (5, 30, 3), (86, 28, 2), (10, 8, 2), (80, 6, 3)):
        p.bush(x, z, r)
    p.tree(8, 94, 6)
    p.tree(83, 12, 7)
    for x in range(0, 22):
        for z in (87, 88, 89):
            if rout(x, z) > 1.05:
                p.pave(x, z, 'walk')
                p.pave(W - 1 - x, z, 'walk')
    p.jigs = [(0, g + 1, 88, 'west', 'west_north', 'west_north'), (W - 1, g + 1, 88, 'east', 'coaster', 'coaster'), (cx, g + 1, D - 1, 'south', 'bigtop', None)]
    report = p.done((cx, g + 1, D - 1))
    audit_bigtop(p, cx, cz, a, b)
    return p


def audit_bigtop(p, cx, cz, a, b):
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] != 'air'}
    seen, jumps = player.explore(blocks, (p.entry[0], p.entry[1], p.entry[2] - 1))
    at = {}
    for x, z, h in seen:
        at.setdefault((x, z), set()).add(round(h, 1))
    floor = sum(1 for (x, z), hs in at.items() if ell(x, z, cx, cz, a, b) < 0.97 and any(abs(v - (g + 1)) < 0.6 for v in hs))
    seats = sum(1 for (x, z), hs in at.items() if ell(x, z, cx, cz, a, b) > 1.05 and any(v >= g + 6 for v in hs))
    under = sum(1 for (x, z), hs in at.items() if ell(x, z, cx, cz, a, b) > 1.1 and ell(x, z, cx, cz, 43, 38) < 0.98 and any(abs(v - (g + 1)) < 0.6 for v in hs) and abs(x - cx) > 4)
    back = sum(1 for (x, z), hs in at.items() if z < 20 and any(abs(v - (g + 1)) < 0.6 for v in hs))
    spawn = (p.size[0] // 2, p.size[2] // 2)
    col = [y for y in range(g + 1, g + 12) if p.get(spawn[0], y, spawn[1]) not in (None, 'air')]
    hops = 0
    for (x, z), hs in at.items():
        if ell(x, z, cx, cz, a, b) < 0.97 and any(abs(v - (g + 1)) < 0.6 for v in hs):
            ok = False
            for d, (dx, dz) in STEP.items():
                for reach in range(3, 11):
                    for up in range(2, 6):
                        bx, bz = x + dx * reach, z + dz * reach
                        if full(p.get(bx, g + 1 + up, bz)) and p.get(bx - dx, g + 1 + up, bz - dz) in (None, 'air') and p.get(bx - dx, g + 2 + up, bz - dz) in (None, 'air'):
                            ok = True
            hops += ok
    print('  bigtop arena floor %d, seats %d, under-stands %d, backstage %d, spawn column blocked %s, floor cells with hop wall in axis reach %d (%.0f%%)'
          % (floor, seats, under, back, col, hops, 100.0 * hops / max(floor, 1)))


def entrance(v=0):
    W, D = 101, 52
    p = Lot('entrance_%d' % v, W, D, 9911 + v, sy=20)
    cx = 50
    FZ = 44

    def ground(x, z):
        if z > FZ + 2:
            return 'gray_concrete' if p.n(x, z, 4, 51) < 0.8 else 'cobblestone'
        return p.field(x, z)
    p.ground(ground)
    for x in range(W):
        for z in range(D):
            if abs(x - cx) <= 6 and z <= FZ + 2:
                p.pave(x, z, 'walk')
            elif 30 <= z <= 41 and abs(x - cx) <= 16:
                p.pave(x, z, 'plaza')
            elif z > FZ + 2 and (x % 5 == 0) and z < D - 1 and abs(x - cx) > 22:
                p.set(x, g, z, 'white_concrete')
    for x in range(W):
        if abs(x - cx) <= 10:
            continue
        k = x % 6
        gap = p.n(x, 0, 5, 52) > 0.82
        if k == 0:
            for y in range(g + 1, g + 5):
                p.set(x, y, FZ, 'bricks')
            p.set(x, g + 5, FZ, 'stone_brick_slab', type='bottom', waterlogged='false')
        elif not gap:
            p.set(x, g + 1, FZ, 'bricks')
            p.set(x, g + 2, FZ, 'stone_brick_wall')
            p.set(x, g + 3, FZ, 'stone_brick_wall')
        p.no_furniture.add((x, FZ))
    for side in (-1, 1):
        tx = cx + side * 9
        for x in range(tx - 2, tx + 3):
            for z in range(FZ - 2, FZ + 3):
                edge = abs(x - tx) == 2 or abs(z - FZ) == 2
                p.set(x, g, z, 'smooth_stone')
                p.no_furniture.add((x, z))
                for y in range(g + 1, g + 12):
                    if edge:
                        band = (y - g) in (4, 8)
                        p.set(x, y, z, PLANK['yellow'] if band else PLANK['red'] if (abs(x - tx) + abs(z - FZ)) % 2 == 0 or y - g < 2 else PLANK['cream'])
                p.set(x, g + 12, z, CANVAS['red'])
        for r, y in ((1, g + 13), (1, g + 14), (0, g + 15), (0, g + 16)):
            for x in range(tx - r, tx + r + 1):
                for z in range(FZ - r, FZ + r + 1):
                    p.set(x, y, z, CANVAS['red'] if y < g + 16 else 'spruce_fence')
        p.set(tx, g + 17, FZ, 'red_wool')
        for y in (g + 1, g + 2):
            p.set(tx, y, FZ - 2, None)
            p.keep.add((tx, y, FZ - 2))
        p.set(tx, g + 6, FZ + 2, 'glass_pane')
        p.set(tx, g + 6, FZ - 2, 'glass_pane')
        p.prop('filing_cabinet', tx - 1, FZ + 1, 'north')
        p.chest(tx + 1, g + 1, FZ + 1, 'north', LOOT)
        p.mount('bulb_string_dead' if side < 0 else 'bulb_string', tx, g + 3, FZ + 3, 'south')
    for x in range(cx - 6, cx + 7):
        for y in range(g + 8, g + 12):
            p.set(x, y, FZ, PLANK['red'] if y < g + 11 else PLANK['yellow'])
        p.set(x, g + 12, FZ, CANVAS['red'])
    p.mod('poster_funfair', cx, g + 8, FZ + 1, 'south')
    p.keep.add((cx, g + 8, FZ + 1))
    for x in range(cx - 5, cx + 6, 2):
        p.mount('bulb_string' if x % 3 else 'bulb_string_dead', x, g + 7, FZ - 1, 'north') if False else None
    for x in range(cx - 6, cx + 7):
        k = x - (cx - 6)
        if k in (5, 6, 7):
            continue
        if k % 2 == 1:
            p.prop('turnstile', x, FZ, 'south')
        else:
            p.prop('queue_barrier', x, FZ, 'south')
    p.prop('queue_barrier', cx - 1, FZ + 1, 'east')
    for side in (-1, 1):
        stall(p, cx - 12 if side < 0 else cx + 18, FZ + 6, 'south', 7, 4, 'cream', 'gift', sign='sign_tickets')
    for z in range(FZ + 3, FZ + 7):
        for x in (cx - 4, cx, cx + 4):
            p.prop('queue_barrier', x, z, 'east') if (z + x) % 5 else None
    p.prop('mascot_statue', cx, 36, 'south')
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            r = math.hypot(dx, dz)
            if 2.6 <= r < 3.7:
                p.set(cx + dx, g + 1, 36 + dz, 'stone_brick_slab', type='bottom', waterlogged='false') if p.get(cx + dx, g + 1, 36 + dz) is None else None
                p.no_furniture.add((cx + dx, 36 + dz))
            elif r < 2.6 and (dx, dz) != (0, 0):
                p.set(cx + dx, g, 36 + dz, 'moss_block' if p.chance(0.5) else 'grass_block')
    p.prop('park_map_board', cx - 10, 39, 'south')
    p.prop('direction_sign', cx + 9, 33, 'south')
    for name, x, z, f in (('wooden_bench', cx - 13, 33, 'east'), ('wooden_bench', cx + 13, 37, 'west'), ('trash_bin', cx - 8, 31, 'south'),
                          ('balloon_cluster', cx + 5, 40, 'south'), ('popcorn_cart', cx - 5, 28, 'east'), ('ice_cream_cart', cx + 4, 20, 'west'),
                          ('cotton_candy_machine', cx - 4, 12, 'east'), ('wooden_bench', cx + 5, 9, 'west'), ('trash_bin', cx - 5, 5, 'east'),
                          ('corpse_bitten', cx + 2, 25, 'north'), ('corpse_legless', cx - 2, 41, 'north'), ('shopping_cart', cx + 3, 47, 'north'),
                          ('plush_bear', cx - 1, 16, 'south'), ('balloon_cluster', cx - 5, 22, 'north'), ('corpse_torso', cx + 11, 31, 'north'),
                          ('gift_boxes', cx + 2, 7, 'north'), ('newspaper_box', cx + 7, 42, 'south')):
        p.prop(name, x, z, f)
    for z in (4, 16, 28):
        p.lamp_post(cx - 7, z, 'east')
        p.lamp_post(cx + 7, z + 6, 'west')
    kinds = [('popcorn', 'red', 'sign_snacks'), ('ring', 'teal', 'sign_prizes'), ('prize', 'purple', None), ('ice', 'cream', 'sign_ice_cream'), ('cans', 'yellow', 'sign_prizes'), ('gift', 'teal', 'sign_gifts')]
    p.R.shuffle(kinds)
    for k, z in enumerate((1, 10, 19)):
        kind, color, sign = kinds[k]
        stall(p, cx - 8, z, 'east', 7, 5, color, kind, sign=sign, wrecked=k == 1)
        kind, color, sign = kinds[k + 3]
        stall(p, cx + 8, z + 6, 'west', 7, 5, color, kind, sign=sign, wrecked=k == 2)
    for x, z, name, f in ((cx - 26, FZ + 5, 'sedan_crashed', 'north'), (cx - 31, FZ + 5, 'hatchback_overgrown', 'north'), (cx + 25, FZ + 5, 'taxi', 'north'),
                          (cx + 35, FZ + 5, 'suv_black_burnt', 'north'), (cx - 41, FZ + 5, 'sedan_burnt', 'north')):
        p.park(name, x, z, f)
    for x, z, r in ((20, 20, 3), (26, 34, 2), (78, 14, 3), (84, 36, 2), (10, 8, 2), (92, 26, 2)):
        p.bush(x, z, r)
    for x, z, h in ((16, 30, 7), (30, 6, 6), (74, 30, 7), (88, 8, 6), (24, 14, 5)):
        p.tree(x, z, h)
    p.litter(150)
    p.jigs = [(cx, g + 1, 0, 'north', 'entrance', None), (0, g + 1, 48, 'west', 'parking_w', 'parking_w'), (W - 1, g + 1, 48, 'east', 'parking_e', 'parking_e')]
    p.done((cx, g + 1, D - 1))
    return p


def ferris(v=0):
    W, D = 65, 27
    R = 26
    p = Lot('ferris', W, D, 9921 + v, sy=R * 2 + 12)
    cx, cz, hy = 32, 13, g + 5 + R
    p.ground(lambda x, z: p.field(x, z))
    for x in range(W):
        for z in range(D):
            if abs(x - cx) <= 13 and 4 <= z <= 22:
                p.pave(x, z, 'plaza')
            elif abs(x - cx) <= 3 and z > 22:
                p.pave(x, z, 'walk')
    rim = []
    N = 16
    for zz in (cz - 1, cz + 1):
        prev = None
        for k in range(0, 361, 2):
            ang = math.radians(k)
            pt = (int(round(cx + R * math.cos(ang))), int(round(hy + R * math.sin(ang))), zz)
            if prev and pt != prev:
                broken = 200 < k < 214 and zz == cz + 1
                if not broken:
                    line(p, prev, pt, BEAM['white'] if (k // 22) % 2 else BEAM['red'])
            prev = pt
        for k in range(N):
            ang = 2 * math.pi * k / N
            tip = (int(round(cx + (R - 1) * math.cos(ang))), int(round(hy + (R - 1) * math.sin(ang))), zz)
            line(p, (cx, hy, zz), tip, TRUSS)
        inner = None
        for k in range(0, 361, 4):
            ang = math.radians(k)
            pt = (int(round(cx + R * 0.55 * math.cos(ang))), int(round(hy + R * 0.55 * math.sin(ang))), zz)
            if inner and pt != inner:
                line(p, inner, pt, TRUSS)
            inner = pt
    for z in range(cz - 3, cz + 4):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) < 2:
                    p.set(cx + dx, hy + dy, z, BEAM['red'])
    for zz in (cz - 3, cz + 3):
        for side in (-1, 1):
            cells = line(p, (cx, hy, zz), (cx + side * 14, g + 1, zz), BEAM['white'])
            for (x, y, z) in cells:
                if (y - g) % 9 == 0 and side > 0:
                    line(p, (x, y, zz), (2 * cx - x, y, zz), TRUSS)
        for x in (cx - 14, cx + 14):
            for dx in (-1, 0, 1):
                p.set(x + dx, g + 1, zz, 'polished_andesite')
                p.no_furniture.add((x + dx, zz))
    colors = ['red', 'yellow', 'teal', 'purple']
    missing = {3, 9, 14} if v == 0 else {1, 6, 7, 12}
    for k in range(N):
        ang = 2 * math.pi * (k + 0.5) / N - math.pi / 2
        x, y = int(round(cx + R * math.cos(ang))), int(round(hy + R * math.sin(ang)))
        for z in (cz - 1, cz, cz + 1):
            if p.get(x, y, z) is None:
                p.set(x, y, z, BEAM['red'])
        if k in missing:
            continue
        name = 'ferris_gondola_wrecked' if k in ((6, 11) if v == 0 else (4, 10, 15)) else 'ferris_gondola_' + colors[k % 4]
        if p.get(x, y - 1, cz) is None and p.get(x, y - 2, cz) is None and y - 2 > g + 1:
            p.hang(name, x, y - 2, cz, 'east')
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 3, cz + 4):
            if abs(z - cz) >= 2 and p.get(x, g + 1, z) is None:
                p.set(x, g + 1, z, 'spruce_planks' if p.n(x, z, 2, 61) < 0.85 else PLANK['teal'])
                p.no_furniture.add((x, z))
    for x in range(cx - 9, cx + 10):
        for z in (cz + 4,):
            if abs(x - cx) > 1:
                p.prop('queue_barrier', x, z, 'south') if x % 7 else None
    for x in (cx - 1, cx, cx + 1):
        p.stairs(x, g + 1, cz + 4, 'north', block='spruce_stairs')
        p.no_furniture.add((x, cz + 4))
    p.mod('ride_console', cx + 7, g + 2, cz + 3, 'north')
    p.keep.add((cx + 7, g + 2, cz + 3))
    hx, hz = cx + 9, cz + 6
    for x in range(hx, hx + 5):
        for z in range(hz, hz + 4):
            edge = x in (hx, hx + 4) or z in (hz, hz + 3)
            p.set(x, g, z, 'spruce_planks')
            p.no_furniture.add((x, z))
            for y in range(g + 1, g + 5):
                if edge and not (x == hx + 2 and z == hz + 3 and y < g + 3) and not (z == hz and y == g + 2 and x in (hx + 1, hx + 2, hx + 3)):
                    p.set(x, y, z, PLANK['teal'] if y - g != 1 else PLANK['cream'])
            p.set(x, g + 5, z, CANVAS['teal'])
    p.mod('sign_ferris', hx + 2, g + 4, hz - 1, 'north')
    p.keep.add((hx + 2, g + 4, hz - 1))
    p.mod('stool', hx + 2, g + 1, hz + 1, 'north')
    p.chest(hx + 3, g + 1, hz + 1, 'west', LOOT)
    p.prop('ferris_gondola_wrecked', cx - 16, cz + 7, 'east')
    p.prop('ferris_gondola_yellow', cx - 18, cz + 3, 'north')
    for name, x, z, f in (('wooden_bench', cx - 11, 21, 'north'), ('trash_bin', cx + 5, 21, 'north'), ('balloon_cluster', cx - 5, 20, 'north'),
                          ('corpse_bitten', cx + 3, 19, 'north'), ('ice_cream_cart', cx - 12, 6, 'south'), ('corpse_skeleton', cx - 20, 10, 'east')):
        p.prop(name, x, z, f)
    p.lamp_post(cx - 12, 22, 'north')
    p.lamp_post(cx + 12, 22, 'north')
    for x, z, r in ((6, 6, 2), (58, 5, 3), (60, 20, 2), (5, 22, 2)):
        p.bush(x, z, r)
    p.litter(60)
    p.done((cx, g + 1, D - 1))
    return p


def coaster(v=0):
    W, D = 71, 102
    p = Lot('coaster_%d' % v, W, D, 9931 + v, sy=38)
    LOW = g + 2
    p.ground(lambda x, z: p.field(x, z))
    for x in range(W):
        for z in range(D):
            if 14 <= x <= 48 and 78 <= z <= 87 or (28 <= x <= 34 and z < 78 and z > 60) or (8 <= x <= 14 and 62 <= z <= 87):
                p.pave(x, z, 'walk')
    nodes = [(18, 92, LOW), (60, 92, LOW), (60, 40, g + 28), (60, 34, g + 28), (48, 34, g + 28), (48, 54, g + 8), (48, 62, g + 8), (48, 72, g + 13), (48, 82, LOW + 2),
             (48, 86, LOW), (30, 86, LOW), (30, 26, LOW), (18, 26, LOW), (18, 92, LOW)]
    cells = []
    for (x0, z0, h0), (x1, z1, h1) in zip(nodes, nodes[1:]):
        n = abs(x1 - x0) + abs(z1 - z0)
        d = 'east' if x1 > x0 else 'west' if x1 < x0 else 'south' if z1 > z0 else 'north'
        dx, dz = STEP[d]
        for i in range(n):
            h = h0 + (h1 - h0) * i / n
            cells.append((x0 + dx * i, z0 + dz * i, h, d))
    heights = []
    for i, (x, z, h, d) in enumerate(cells):
        heights.append(int(round(h)))
    L = len(cells)
    broken = set(range(246, 256)) if v == 0 else set(range(150, 158))
    track = {}
    for i, (x, z, h, d) in enumerate(cells):
        e, nxt = heights[i], heights[(i + 1) % L]
        if i in broken:
            continue
        if nxt > e:
            p.mod('coaster_track_slope', x, e, z, d)
            y = e
        elif nxt < e:
            p.mod('coaster_track_slope', x, nxt, z, OPP[d])
            y = nxt
        else:
            p.mod('coaster_track', x, e, z, d if d in ('north', 'south') else d)
            y = e
        p.keep.add((x, y, z))
        p.no_furniture.add((x, z))
        track[i] = (x, y, z, d)
    tunnel = lambda x, z: 13 <= x <= 41 and 19 <= z <= 59
    for i, (x, y, z, d) in track.items():
        if tunnel(x, z):
            p.set(x, y - 1, z, 'gray_concrete') if y - 1 > g else None
            continue
        tall = y - g
        turn_cell = cells[i][3] != cells[(i + 1) % L][3] or cells[i][3] != cells[i - 1][3]
        if tall <= 3:
            for yy in range(g + 1, y):
                p.set(x, yy, z, 'cobblestone' if p.n(x, z, 2, 71) < 0.7 else 'mossy_cobblestone')
        elif i % 4 == 0 or turn_cell:
            for yy in range(g + 1, y):
                p.set(x, yy, z, BEAM['white'] if yy == g + 1 or (yy - g) % 8 == 0 else TRUSS)
            side = LEFT[d]
            sx, sz = STEP[side]
            if tall > 10 and i % 8 == 0:
                for k in (1, 2):
                    for yy in range(g + 1, y - 4 * k):
                        if p.get(x + sx * k, yy, z + sz * k) is None and (yy - g) % (2 if k == 1 else 3) == 0 or yy == y - 4 * k - 1:
                            pass
                line(p, (x, y - 2, z), (x + sx * 4, g + 1, z + sz * 4), TRUSS) if not tunnel(x + sx * 4, z + sz * 4) and 0 < x + sx * 4 < W - 1 else None
                line(p, (x, y - 2, z), (x - sx * 4, g + 1, z - sz * 4), TRUSS) if not tunnel(x - sx * 4, z - sz * 4) and 0 < x - sx * 4 < W - 1 else None
        else:
            p.set(x, y - 1, z, BEAM['white'])
    for i in ((244, 245, 256, 257) if v == 0 else (148, 149, 158, 159)):
        if i in track:
            x, y, z, d = track[i]
            p.set(x, y - 1, z, TRUSS)
    bx, bz = cells[250 if v == 0 else 154][0], cells[250 if v == 0 else 154][1]
    p.heap(bx - 3, bz, 3, 2, [TRUSS, BEAM['white'], 'cobblestone', M + 'rusted_panel'], seed=5)
    p.prop('coaster_car_red', bx + 3, bz + 1, 'east')
    for name, i in (('coaster_car_red', 8), ('coaster_car_red', 10), ('coaster_car_teal', 12), ('coaster_car_teal', 101), ('coaster_car_red', 205)):
        x, y, z, d = track[i]
        if p.get(x, y + 1, z) is None:
            p.mod(name, x, y + 1, z, OPP[d])
            p.keep.add((x, y + 1, z))
    for x in range(16, 46):
        for z in range(88, 92):
            for y in (g + 1, g + 2):
                p.set(x, y, z, 'smooth_stone' if y == g + 1 else ('spruce_planks' if z < 91 else M + 'hazard_block'))
            p.no_furniture.add((x, z)) if z == 91 else None
        for z in range(93, 96):
            for y in (g + 1, g + 2):
                p.set(x, y, z, 'smooth_stone' if y == g + 1 else 'spruce_planks')
    for x in (16, 24, 32, 40, 45):
        for z in (88, 95):
            for y in range(g + 3, g + 8):
                p.set(x, y, z, BEAM['teal'])
            p.no_furniture.add((x, z))
    for x in range(15, 47):
        for z in range(87, 97):
            ridge = 1 if 90 <= z <= 93 else 0
            p.set(x, g + 8 + ridge, z, CANVAS['teal'] if p.n(x, z, 3, 72) < 0.85 else TORN['teal'])
            if ridge and z in (90, 93):
                p.set(x, g + 8, z, CANVAS['teal'])
    for x in range(26, 37):
        p.set(x, g + 7, 87, PLANK['red'])
    p.mod('sign_coaster', 31, g + 7, 86, 'north')
    p.keep.add((31, g + 7, 86))
    for x in (20, 21, 22):
        p.stairs(x, g + 1, 87, 'south', block='stone_brick_stairs')
        p.stairs(x, g + 2, 88, 'south', block='stone_brick_stairs')
        p.set(x, g + 1, 88, 'smooth_stone')
        p.no_furniture |= {(x, 87), (x, 88)}
    for x in (40, 41, 42):
        p.stairs(x, g + 1, 87, 'south', block='stone_brick_stairs')
        p.stairs(x, g + 2, 88, 'south', block='stone_brick_stairs')
        p.set(x, g + 1, 88, 'smooth_stone')
        p.no_furniture |= {(x, 87), (x, 88)}
    p.mod('ride_console', 44, g + 3, 89, 'south')
    p.keep.add((44, g + 3, 89))
    for x in range(26, 38, 2):
        p.mod('queue_barrier', x, g + 3, 89, 'south')
        p.keep.add((x, g + 3, 89))
    for z in (80, 82, 84):
        for x in range(24, 40):
            if (x + z) % 9:
                p.prop('queue_barrier', x, z, 'south')
    TX0, TX1, TZ0, TZ1, TH = 13, 41, 19, 59, 9
    for x in range(TX0, TX1 + 1):
        for z in range(TZ0, TZ1 + 1):
            edge = x in (TX0, TX1) or z in (TZ0, TZ1)
            bump = int(p.n(x, z, 5, 73) * 4)
            p.set(x, g, z, 'gray_concrete' if p.n(x, z, 3, 74) < 0.8 else 'gravel')
            p.set(x, g - 1, z, 'stone')
            if edge:
                for y in range(g + 1, g + TH + bump):
                    n = p.n(x + z, y, 2, 75)
                    p.set(x, y, z, 'stone' if n < 0.45 else 'andesite' if n < 0.7 else 'mossy_cobblestone' if n < 0.86 else 'cobblestone')
                p.no_furniture.add((x, z))
            else:
                for y in range(g + TH, g + TH + bump + 1):
                    n = p.n(x * 2, z * 2 + y, 2, 76)
                    p.set(x, y, z, 'stone' if n < 0.5 else 'andesite' if n < 0.75 else 'moss_block' if y == g + TH + bump and n > 0.86 else 'cobblestone')
    for x, z, r in ((20, 30, 4), (34, 46, 5), (27, 24, 3), (18, 50, 3)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                hh = int(r * 1.3 - math.hypot(dx, dz) * 1.3)
                if hh > 0 and TX0 < x + dx < TX1 and TZ0 < z + dz < TZ1:
                    for y in range(g + TH, g + TH + 3 + hh):
                        if p.get(x + dx, y, z + dz) is None:
                            p.set(x + dx, y, z + dz, 'stone' if p.n(x + dx, z + dz + y, 2, 77) < 0.6 else 'andesite')
    for tx in (30, 18):
        for x in range(tx - 2, tx + 3):
            for y in range(g + 1, g + 6):
                if abs(x - tx) <= 1 or y < g + 5:
                    p.set(x, y, TZ1, None)
                    p.keep.add((x, y, TZ1))
    fx = 30
    for x in range(fx - 7, fx + 8):
        for y in range(g + 1, g + 14):
            dxa = abs(x - fx)
            if dxa > 7 - max(0, (y - g - 9)):
                continue
            mouth = dxa <= 3 and y <= g + 6 or dxa <= 2 and y == g + 7
            for z in (TZ1 + 1, TZ1 + 2):
                if mouth:
                    p.keep.add((x, y, z))
                    continue
                n = p.n(x, y, 3, 78)
                p.set(x, y, z, 'green_terracotta' if n < 0.6 else 'lime_terracotta' if n < 0.82 else 'moss_block')
            p.no_furniture |= {(x, TZ1 + 1), (x, TZ1 + 2)}
    for x in range(fx - 3, fx + 4):
        if (x - fx) % 2:
            p.set(x, g + 6, TZ1 + 2, 'bone_block', axis='y')
            p.set(x, g + 5, TZ1 + 2, 'bone_block', axis='y') if abs(x - fx) == 3 else None
    for x in (fx - 3, fx + 3):
        p.set(x, g + 1, TZ1 + 2, 'bone_block', axis='y')
        p.set(x, g + 2, TZ1 + 2, 'bone_block', axis='y')
    for ex in (fx - 4, fx + 4):
        for dx in (-1, 0, 1):
            for dy in (0, 1, 2):
                p.set(ex + dx, g + 9 + dy, TZ1 + 3, 'yellow_terracotta' if not (dx == 0 and dy < 2) else 'black_concrete')
        for dx in (-2, -1, 0, 1, 2):
            p.set(ex + dx, g + 12, TZ1 + 3, 'red_terracotta')
            p.no_furniture.add((ex + dx, TZ1 + 3))
        p.set(ex - (1 if ex < fx else -1) * 2, g + 13, TZ1 + 3, 'red_terracotta')
    for x in (fx - 1, fx + 1):
        p.set(x, g + 8, TZ1 + 3, 'black_concrete')
    for side, hx in ((-1, fx - 6), (1, fx + 6)):
        for k in range(4):
            p.set(hx + side * (k // 2), g + 13 + k, TZ1 + 1, 'bone_block', axis='y')
    wall = lambda x0, z0, x1, z1, mat='deepslate_tiles', top=TH - 1: [p.set(x, y, z, mat) or p.no_furniture.add((x, z)) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(g + 1, g + top + 1)]
    wall(20, 29, 27, 29)
    wall(20, 30, 20, 56)
    wall(27, 30, 27, 56)
    wall(21, 56, 26, 56)
    wall(33, 22, 33, 44)
    wall(34, 44, 40, 44)
    for z in (36, 37):
        for y in (g + 1, g + 2, g + 3):
            p.set(20, y, z, None)
            p.keep.add((20, y, z))
    for z in (50, 51):
        for y in (g + 1, g + 2, g + 3):
            p.set(27, y, z, None)
            p.keep.add((27, y, z))
    for x in (36, 37):
        for y in (g + 1, g + 2, g + 3):
            p.set(x, y, 44, None)
            p.keep.add((x, y, 44))
    p.door(33, g + 1, 30, 'east', block='iron_door', open_=True)
    p.door(TX1, g + 1, 33, 'east', block='iron_door')
    for (x, z, f, name) in ((23, 33, 'east', 'scare_figure_ghoul'), (25, 40, 'west', 'scare_figure_clown'), (22, 46, 'east', 'scare_figure_ghoul'), (24, 53, 'north', 'mannequin'),
                            (16, 30, 'east', 'scare_figure_ghoul'), (15, 44, 'east', 'scare_figure_clown'), (24, 22, 'south', 'scare_figure_ghoul'),
                            (36, 50, 'west', 'scare_figure_ghoul'), (38, 56, 'west', 'scare_figure_clown'), (34, 47, 'north', 'show_trunk')):
        p.prop(name, x, z, f)
    for x, z in ((22, 31), (25, 31), (22, 44), (25, 48), (23, 37), (35, 52), (39, 48), (37, 54), (15, 24), (16, 55)):
        hh = 2 + int(p.n(x, z, 1, 79) * 4)
        for y in range(g + 1, g + 1 + hh):
            p.set(x, y, z, 'dripstone_block')
        for y in range(g + TH - 1 - int(p.n(z, x, 1, 80) * 3), g + TH):
            p.set(x + 1, y, z, 'dripstone_block') if p.get(x + 1, y, z) is None else None
        p.no_furniture |= {(x, z), (x + 1, z)}
    for x in range(21, 27):
        for z in range(30, 56):
            if p.get(x, g, z) and p.n(x, z, 3, 81) > 0.5:
                p.set(x, g, z, 'moss_block' if p.n(x, z, 2, 82) > 0.6 else 'coarse_dirt')
    for x in range(22, 26):
        for y in range(g + 1, g + 4):
            if (x + y) % 2:
                p.set(x, y, 42, 'green_terracotta')
        p.no_furniture.add((x, 42))
    p.set(25, g + 4, 42, 'lime_terracotta')
    p.set(25, g + 4, 41, 'lime_terracotta')
    p.set(25, g + 3, 41, 'bone_block', axis='y')
    for name, x, z, f in (('ride_console', 36, 24, 'south'), ('locker', 39, 23, 'south'), ('metal_table', 36, 30, 'north'), ('office_chair', 37, 30, 'west'),
                          ('generator', 39, 40, 'west'), ('oil_drum', 35, 42, 'north'), ('jerry_can', 36, 42, 'north'), ('show_trunk', 38, 36, 'west'),
                          ('corpse_guard', 36, 34, 'north'), ('scattered_papers', 37, 27, 'north'), ('coaster_car_teal', 38, 28, 'south')):
        if name == 'locker':
            p.tall(name, x, g + 1, z, f)
            p.keep |= {(x, g + 1, z), (x, g + 2, z)}
        else:
            p.prop(name, x, z, f)
    p.chest(39, g + 1, 26, 'west', STORE)
    p.chest(24, g + 1, 55, 'north', RARE)
    for x, y, z, f in ((28, g + 4, 40, 'east'), (19, g + 4, 34, 'west'), (32, g + 4, 50, 'west'), (28, g + 4, 24, 'east'), (34, g + 3, 26, 'east'), (34, g + 3, 40, 'east'),
                       (21, g + 4, 48, 'east'), (26, g + 4, 34, 'west'), (17, g + 4, 58, 'north'), (31, g + 4, 58, 'north')):
        p.mount('emergency_lamp', x, y, z, f)
    for x, z in ((29, 45), (31, 33), (17, 38), (19, 27), (23, 26), (28, 22)):
        if p.get(x, g + TH - 1, z) is None:
            p.set(x, g + TH - 1, z, 'cobweb')
    bs.shed(p, 2, 64, 11, 9, 's', (10, 4), STORE)
    p.prop('coaster_car_teal', 5, 68, 'south')
    p.mount('sign_staff', 13, g + 3, 68, 'east')
    for name, x, z, f in (('trash_bin', 23, 79, 'south'), ('wooden_bench', 44, 79, 'south'), ('popcorn_cart', 16, 82, 'east'), ('corpse_bitten', 34, 83, 'north'),
                          ('balloon_cluster', 46, 84, 'north'), ('corpse_legless', 31, 70, 'north'), ('direction_sign', 26, 77, 'south'), ('plush_rabbit', 38, 81, 'north')):
        p.prop(name, x, z, f)
    p.lamp_post(14, 79, 'south')
    p.lamp_post(48, 79, 'south')
    for x, z, r in ((6, 12, 3), (66, 96, 2), (54, 60, 3), (66, 20, 3), (6, 96, 2), (55, 12, 2), (40, 68, 2), (64, 70, 3), (8, 40, 3)):
        p.bush(x, z, r)
    for x, z, h in ((6, 30, 7), (66, 50, 6), (54, 76, 7), (40, 10, 6), (8, 54, 6)):
        p.tree(x, z, h)
    for x in range(0, 15):
        for z in (87, 88, 89):
            p.pave(x, z, 'walk') if p.get(x, g + 1, z) is None else None
    p.litter(160)
    p.jigs = [(0, g + 1, 88, 'west', 'coaster', None)]
    report = p.done((31, g + 1, 78))
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] != 'air'}
    seen, jumps = player.explore(blocks, p.entry)
    at = {(x, z) for x, z, h in seen}
    inside = sum(1 for x, z in at if TX0 < x < TX1 and TZ0 < z < TZ1)
    plat = sum(1 for x, z, h in seen if 16 <= x < 46 and 88 <= z < 92 and h > g + 2)
    print('  coaster track cells %d (broken %d), tunnel floor reached %d, station platform reached %d' % (len(track), len(broken), inside, plat))
    return p


def rides(v=0):
    W, D = 71, 49
    p = Lot('rides_%d' % v, W, D, 9941 + v, sy=20)
    p.ground(lambda x, z: p.field(x, z))
    for x in range(W):
        for z in range(D):
            if 26 <= x <= 30 or 20 <= z <= 24 and x < 30:
                p.pave(x, z, 'walk')
    cx, cz, R = 13, 10, 9
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = math.hypot(x - cx, z - cz)
            if r <= R + 0.3 and p.inside(x, z):
                ringk = int(r // 2)
                p.set(x, g + 1, z, PLANK['red'] if ringk % 2 else PLANK['cream'])
                p.no_furniture.add((x, z))
                top = g + 7 + int(round((R + 1 - r) * 0.5))
                k = int(math.atan2(z - cz, x - cx) * 8 / math.pi)
                p.set(x, top, z, CANVAS['red'] if p.n(x, z, 3, 91) < 0.88 else TORN['red'])
                p.set(x, top - 1, z, CANVAS['red']) if r <= R - 0.7 and r > 1.6 else None
                if r > R - 0.7:
                    p.set(x, top - 1, z, PLANK['yellow'])
            elif r <= R + 1.3 and p.inside(x, z):
                p.set(x, g + 1, z, 'stone_brick_slab', type='bottom', waterlogged='false')
                p.no_furniture.add((x, z))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for y in range(g + 2, g + 12):
                p.set(cx + dx, y, cz + dz, PLANK['yellow'] if (y - g) % 3 == 0 else PLANK['cream'] if abs(dx) + abs(dz) != 2 else PLANK['red'])
    p.set(cx, g + 12, cz, 'spruce_fence')
    p.set(cx, g + 13, cz, 'red_wool')
    for f, (dx, dz) in STEP.items():
        p.mount('mirror_panel', cx + dx * 2, g + 2, cz + dz * 2, f)
        p.mount('bulb_string', cx + dx * 2, g + 5, cz + dz * 2, f)
    horses = ['carousel_horse_white', 'carousel_horse_black', 'carousel_horse_brown']
    k = 0
    for rad, count in ((4.6, 8), (7.2, 12)):
        for i in range(count):
            ang = 2 * math.pi * (i + 0.5 * (rad > 5)) / count
            x, z = int(round(cx + rad * math.cos(ang))), int(round(cz + rad * math.sin(ang)))
            tang = (-math.sin(ang), math.cos(ang))
            f = ('east' if tang[0] > 0 else 'west') if abs(tang[0]) > abs(tang[1]) else ('south' if tang[1] > 0 else 'north')
            fx, fz = STEP[f]
            k += 1
            if k in ((5, 13, 17) if v == 0 else (2, 9, 10, 16, 19)):
                continue
            if all(p.get(a, y, b) is None for a, b in ((x, z), (x + fx, z + fz)) for y in (g + 2, g + 3)) and math.hypot(x + fx - cx, z + fz - cz) < R:
                p.mod(horses[k % 3], x, g + 2, z, f)
                p.keep |= {(x, g + 2, z), (x, g + 3, z), (x + fx, g + 2, z + fz), (x + fx, g + 3, z + fz)}
                for y in range(g + 4, g + 12):
                    if p.get(x, y, z) is None:
                        p.set(x, y, z, 'spruce_fence')
                    else:
                        break
    for dx, dz in ((0, R + 1), (0, R + 2)):
        p.set(cx + dx, g + 1, cz + dz, None)
    for x in (cx - 1, cx, cx + 1):
        p.stairs(x, g + 1, cz + R + 1, 'north', block='stone_brick_stairs')
    p.mod('sign_carousel', cx, g + 6, cz + R + 1, 'south') if False else None
    p.prop('ride_console', cx + 4, cz + R + 3, 'north')
    tx, tz, TR = 13, 37, 7
    for x in range(tx - TR - 1, tx + TR + 2):
        for z in range(tz - TR - 1, tz + TR + 2):
            r = math.hypot(x - tx, z - tz)
            if r <= TR + 0.3:
                k = int(math.atan2(z - tz, x - tx) * 6 / math.pi)
                p.set(x, g, z, 'cyan_terracotta' if (k + int(r // 2.4)) % 2 else 'yellow_terracotta')
                p.set(x, g + 1, z, None)
            elif r <= TR + 1.3 and not (abs(x - tx) <= 1 and z < tz):
                p.set(x, g, z, 'stone_bricks')
                p.set(x, g + 1, z, 'spruce_fence')
                p.no_furniture.add((x, z))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for y in (g + 1, g + 2, g + 3):
                if abs(dx) + abs(dz) < 2 or y == g + 2:
                    p.set(tx + dx, y, tz + dz, 'white_terracotta' if y != g + 2 else 'cyan_terracotta')
            p.no_furniture.add((tx + dx, tz + dz))
    p.set(tx + 2, g + 2, tz, 'white_terracotta')
    p.set(tx + 3, g + 3, tz, 'white_terracotta')
    p.set(tx, g + 4, tz, 'yellow_terracotta')
    cups = ['teacup_red', 'teacup_teal', 'teacup_yellow']
    for i in range(8):
        ang = 2 * math.pi * i / 8 + 0.3
        x, z = int(round(tx + 4.6 * math.cos(ang))), int(round(tz + 4.6 * math.sin(ang)))
        if i != 5:
            p.prop(cups[i % 3], x, z, HORIZ[i % 4])
    p.prop('teacup_teal', tx - 9, tz + 6, 'east')
    p.prop('ride_console', tx + 3, tz - 9, 'south')
    bx0, bz0, bw, bd, bh = 33, 4, 29, 33, 7
    for x in range(bx0, bx0 + bw):
        for z in range(bz0, bz0 + bd):
            edge = x in (bx0, bx0 + bw - 1) or z in (bz0, bz0 + bd - 1)
            inner = x in (bx0 + 1, bx0 + bw - 2) or z in (bz0 + 1, bz0 + bd - 2)
            p.set(x, g, z, 'gray_concrete' if edge else 'polished_deepslate' if (x + z) % 2 else 'smooth_stone')
            post = edge and ((x - bx0) % 4 == 0 and z in (bz0, bz0 + bd - 1) or (z - bz0) % 4 == 0 and x in (bx0, bx0 + bw - 1))
            gate = x == bx0 and bz0 + 14 <= z <= bz0 + 18
            if post:
                for y in range(g + 1, g + bh):
                    p.set(x, y, z, BEAM['teal'])
            elif edge and not gate:
                p.set(x, g + 1, z, PLANK['teal'])
                if p.n(x, z, 3, 92) < 0.8:
                    p.set(x, g + 2, z, 'spruce_fence')
            elif inner and not edge and not (x == bx0 + 1 and bz0 + 14 <= z <= bz0 + 18):
                p.set(x, g + 1, z, 'black_concrete') if False else None
            if edge:
                p.no_furniture.add((x, z))
                p.set(x, g + bh - 1, z, PLANK['yellow']) if not post else None
            hole = math.hypot(x - (bx0 + 20), z - (bz0 + 8)) < 3.5 + p.n(x, z, 2, 93) * 2
            if not hole:
                p.set(x, g + bh, z, M + 'metal_grate' if not edge and (x + z) % 5 else CANVAS['teal'] if edge else M + 'rusted_panel')
    for x in range(bx0 + 4, bx0 + bw - 3, 4):
        for z in (bz0 + 1, bz0 + bd - 2):
            p.mount('bulb_string' if (x // 4) % 3 else 'bulb_string_dead', x, g + bh - 1, z, 'south' if z == bz0 + 1 else 'north')
    for z in range(bz0 + 13, bz0 + 20):
        p.set(bx0 - 1, g + bh - 1, z, PLANK['red'])
        p.set(bx0 - 1, g + bh, z, CANVAS['teal'])
    p.mod('sign_bumper', bx0 - 2, g + bh - 1, bz0 + 16, 'west')
    p.keep.add((bx0 - 2, g + bh - 1, bz0 + 16))
    cars = ['bumper_car_red', 'bumper_car_teal', 'bumper_car_yellow', 'bumper_car_purple']
    spots = [(4, 5), (7, 6), (5, 8), (12, 12), (20, 20), (22, 26), (8, 24), (15, 28), (24, 14), (18, 6), (6, 16), (25, 29), (23, 28), (24, 27), (13, 19)]
    for k, (dx, dz) in enumerate(spots):
        x, z = bx0 + dx, bz0 + dz
        if p.get(x, g + 1, z) is None and p.get(x, g + 2, z) is None:
            p.mod(cars[k % 4], x, g + 1, z, HORIZ[(k * 7 + dx) % 4])
            p.keep |= {(x, g + 1, z)}
            p.no_furniture.add((x, z))
    for name, dx, dz, f in (('ride_console', 2, 12, 'east'), ('corpse_bitten', 10, 16, 'north'), ('corpse_torso', 19, 23, 'north'), ('blood_pool', 11, 15, 'north'),
                            ('debris', 20, 9, 'north'), ('debris', 21, 7, 'north'), ('broken_glass', 19, 8, 'north'), ('plush_bear', 3, 20, 'east'),
                            ('scattered_tickets', 4, 15, 'north'), ('trash_bin', 2, 21, 'east')):
        p.prop(name, bx0 + dx, bz0 + dz, f)
    p.heap(bx0 + 20, bz0 + 8, 2.5, 1, [M + 'metal_grate', M + 'rusted_panel', 'cobblestone'], seed=3)
    sx, sz = 44, 43
    for y in range(g + 1, g + 9):
        p.set(sx, y, sz, BEAM['red'] if (y - g) % 2 else BEAM['white'])
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            r = math.hypot(dx, dz)
            if r <= 3.5:
                p.set(sx + dx, g + 9, sz + dz, CANVAS['purple'] if r > 1.5 else PLANK['yellow'])
            if abs(r - 3) < 0.5 and (dx == 0 or dz == 0 or abs(dx) == abs(dz)):
                if (dx, dz) not in ((3, 0),):
                    p.hang('swing_seat', sx + dx, g + 8, sz + dz, 'north' if abs(dx) > abs(dz) else 'east')
    p.set(sx, g + 10, sz, PLANK['red'])
    p.no_furniture.add((sx, sz))
    for x in range(52, 62):
        p.set(x, g, 44, 'gravel') if False else p.set(x, g, 44, 'cobblestone')
        p.set(x, g, 43, 'spruce_planks')
    p.prop('kiddie_train_engine', 53, 44, 'west')
    p.mod('kiddie_train_engine', 53, g + 1, 44, 'west')
    for x in (54, 55, 57):
        p.mod('kiddie_train_wagon', x, g + 1, 44, 'west')
        p.keep.add((x, g + 1, 44))
    for name, x, z, f in (('wooden_bench', 27, 14, 'east'), ('trash_bin', 31, 20, 'west'), ('balloon_cluster', 28, 30, 'north'), ('cotton_candy_machine', 30, 36, 'west'),
                          ('corpse_legless', 28, 8, 'north'), ('plush_rabbit', 22, 22, 'north'), ('carousel_horse_white', 24, 16, 'south'), ('direction_sign', 31, 25, 'south'),
                          ('gift_boxes', 27, 40, 'north')):
        p.prop(name, x, z, f)
    p.lamp_post(25, 22, 'east')
    p.lamp_post(31, 44, 'west')
    for x, z, r in ((3, 24, 2), (26, 46, 2), (62, 46, 2), (4, 46, 2)):
        p.bush(x, z, r)
    p.tree(24, 30, 6)
    for x in range(26, W):
        for z in (46, 47, 48):
            if p.get(x, g + 1, z) is None or p.get(x, g + 1, z) in ('short_grass', 'fern'):
                p.pave(x, z, 'walk')
    for x in range(65, W):
        for z in range(0, 46):
            p.pave(x, z, 'walk') if x < 68 else None
    p.litter(110)
    p.jigs = [(W - 1, g + 1, 47, 'east', 'rides', None)]
    p.done((28, g + 1, D - 1))
    return p


def scene(p, room, k):
    x0, z0, x1, z1 = p.bounds(room)
    figs = ['scare_figure_ghoul', 'scare_figure_clown', 'mannequin', 'scare_figure_ghoul']
    kinds = k % 4
    if kinds == 0:
        p.wall_run(room, ['show_trunk', None, 'scare_figure_ghoul', None, None, 'show_trunk', None], rate=0.9, limit=5)
        for x, z in ((x0 + 2, z0 + 2), (x1 - 2, z1 - 2), ((x0 + x1) // 2, (z0 + z1) // 2)):
            if p.fits(room, [(x, z)]):
                p.set(x, room.y + 1, z, 'cobblestone_wall')
                p.set(x, room.y + 2, z, 'stone_brick_wall')
                p.keep |= {(x, room.y + 1, z), (x, room.y + 2, z)}
        for x, z in sorted(room.cells):
            if p.n(x, z, 2, 95) > 0.6 and full(p.get(x, room.y, z)) and (x, z) not in room.clear:
                p.set(x, room.y, z, 'coarse_dirt' if p.chance(0.6) else 'podzol')
    elif kinds == 1:
        p.wall_run(room, ['mirror_panel', 'mirror_panel_broken', None, 'mirror_panel', None, None, 'scare_figure_clown', 'mirror_panel', None], rate=0.9, limit=9)
    elif kinds == 2:
        cxm, czm = (x0 + x1) // 2, (z0 + z1) // 2
        for dx in (-1, 0, 1):
            if p.fits(room, [(cxm + dx, czm)]):
                p.item(room, 'wooden_table', cxm + dx, czm)
        for dx, f in ((-1, 'south'), (1, 'south')):
            if p.fits(room, [(cxm + dx, czm - 1)]):
                p.item(room, 'wooden_chair', cxm + dx, czm - 1, f)
        if p.fits(room, [(cxm, czm + 1)]):
            p.item(room, 'corpse_sitting' if False else 'wooden_chair', cxm, czm + 1, 'north')
        p.wall_run(room, ['scare_figure_ghoul', None, 'wardrobe', None, 'mannequin', None, 'bookshelf'], rate=0.8, limit=5)
    else:
        p.wall_run(room, ['lab_bench', 'chemical_flasks', 'scare_figure_clown', None, 'specimen_tank_broken', None, 'lab_bench', 'mannequin'], rate=0.85, limit=6)
        cxm, czm = (x0 + x1) // 2, (z0 + z1) // 2
        if p.fits(room, [(cxm, czm), (cxm, czm - 1)]):
            p.item(room, 'stretcher' if False else 'metal_table', cxm, czm)
    p.mess(room, papers=1, blood=3, bodies=1)
    slots = p.ring(room, solid_back=True)
    p.R.shuffle(slots)
    for x, z, f in slots[:2]:
        p.mount('emergency_lamp', x, room.y + 4, z, f)
    for x, z in sorted(room.cells):
        if p.chance(0.03) and p.get(x, room.y + room.h - 1, z) is None:
            p.set(x, room.y + room.h - 1, z, 'cobweb')


def haunted(v=0):
    W, D = 41, 39
    p = Lot('haunted', W, D, 9951 + v, sy=30)
    p.ground(lambda x, z: p.field(x, z) if p.n(x, z, 4, 96) < 0.7 else 'podzol')
    x0, z0, w, d, h = 5, 4, 31, 25, 6
    for x in range(W):
        for z in range(D):
            if abs(x - 20) <= 2 and z >= z0 + d:
                p.pave(x, z, 'walk')
    lo = Grid(w, d, 'c')
    lo.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    lo.fill(11, 18, 19, 23, 'F').h(17, 10, 20).v(10, 17, 24).v(20, 17, 24)
    lo.fill(1, 15, 9, 23, 'X').h(14, 0, 10)
    lo.fill(21, 15, 29, 23, 'Y').h(14, 20, 30)
    lo.fill(1, 1, 8, 9, 'Z').v(9, 0, 10).h(10, 0, 9)
    lo.fill(22, 1, 29, 5, 'x').v(21, 0, 6).h(6, 21, 30)
    lo.fill(22, 7, 29, 9, 's').h(10, 21, 30)
    lo.put('D', (15, 24), (15, 17), (5, 14), (25, 14), (9, 5), (21, 3), (25, 10), (30, 12))
    lo.fill(1, 11, 9, 13, 'c').fill(10, 1, 20, 16, 'c').fill(21, 11, 29, 13, 'c')
    lo.v(13, 3, 12, '#').v(17, 5, 16, '#')
    up = Grid(w, d, 'c')
    up.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    up.fill(1, 15, 12, 23, 'V').h(14, 0, 13).v(13, 14, 24)
    up.fill(19, 15, 29, 23, 'W').h(14, 18, 30).v(18, 14, 24)
    up.fill(1, 1, 10, 9, 'T').h(10, 0, 11).v(11, 0, 10)
    up.fill(22, 1, 29, 9, 'U').h(10, 21, 30).v(21, 0, 10)
    up.put('D', (6, 14), (24, 14), (5, 10), (25, 10))
    up.fill(14, 15, 17, 23, 'c')
    sx, sz = x0 + 12, z0 + 1
    for c in range(14, 19):
        for r in range(1, 5):
            up.put('_', (c, r))
    floors = {'F': 'dark_oak_planks', 'X': 'dark_oak_planks', 'Y': 'dark_oak_planks', 'Z': 'dark_oak_planks', 'c': 'spruce_planks', 'x': 'gray_concrete', 's': 'gray_concrete',
              'V': 'dark_oak_planks', 'W': 'dark_oak_planks', 'T': 'dark_oak_planks', 'U': 'spruce_planks'}
    rooms = p.storey(g, h, x0, z0, lo, wall='dark_oak_planks', floor='spruce_planks', door='dark_oak_door', floors=floors)
    rooms += p.storey(g + h, h, x0, z0, up, wall='dark_oak_planks', floor='spruce_planks', door='dark_oak_door', floors=floors)
    p.ustair(sx, sz, [(g, h)], 2, 7, tread='dark_oak_stairs', deck='dark_oak_planks')
    top = g + 2 * h
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            corner = x in (x0, x0 + w - 1) and z in (z0, z0 + d - 1)
            if edge:
                for y in range(g + 1, top):
                    cur = p.get(x, y, z)
                    if cur != 'dark_oak_planks':
                        continue
                    dy = (y - g) % h
                    k = x if z in (z0, z0 + d - 1) else z
                    if corner or k % 6 == 0:
                        p.set(x, y, z, 'stripped_dark_oak_log', axis='y')
                    elif y - g <= 1:
                        p.set(x, y, z, 'deepslate_bricks')
                    elif dy in (2, 3) and k % 6 == 3 and y - g != 2:
                        p.set(x, y, z, 'purple_stained_glass_pane' if p.n(x + z, y, 1, 97) < 0.6 else 'spruce_trapdoor' if False else PLANK['purple'])
                    elif p.n(x * 3 + y, z * 3, 2, 98) > 0.82:
                        p.set(x, y, z, PLANK['purple'])
                p.no_furniture.add((x, z))
            rise = min(z - z0, z0 + d - 1 - z)
            ry = top + min(rise, 9)
            for y in range(top, ry + 1):
                if y == ry or edge or z in (z0, z0 + d - 1):
                    gable = x in (x0, x0 + w - 1) and y < ry
                    p.set(x, y, z, 'dark_oak_planks' if gable else 'deepslate_tiles' if p.n(x, z, 2, 99) < 0.9 else 'cobbled_deepslate')
    hole_x, hole_z = x0 + 24, z0 + 18
    for x in range(hole_x - 2, hole_x + 3):
        for z in range(hole_z - 2, hole_z + 3):
            if math.hypot(x - hole_x, z - hole_z) < 2.4:
                for y in range(top, top + 11):
                    if p.get(x, y, z) in ('deepslate_tiles', 'cobbled_deepslate'):
                        p.set(x, y, z, None)
    tx, tz = x0 + w - 5, z0 + d - 5
    for x in range(tx, tx + 5):
        for z in range(tz, tz + 5):
            edge = x in (tx, tx + 4) or z in (tz, tz + 4)
            for y in range(top, top + 8):
                if edge:
                    p.set(x, y, z, 'stripped_dark_oak_log' if (x in (tx, tx + 4) and z in (tz, tz + 4)) else 'dark_oak_planks' if (y - top) != 4 or (x + z) % 2 else 'purple_stained_glass_pane', **({'axis': 'y'} if (x in (tx, tx + 4) and z in (tz, tz + 4)) else {}))
            for k in range(4):
                if min(x - tx, tx + 4 - x, z - tz, tz + 4 - z) >= k - 1 and max(abs(x - tx - 2), abs(z - tz - 2)) <= 3 - k:
                    p.set(x, top + 8 + k * 2, z, 'deepslate_tiles')
                    p.set(x, top + 9 + k * 2, z, 'deepslate_tiles')
    p.set(tx + 2, top + 16, tz + 2, 'spruce_fence')
    for x in (x0 + 14, x0 + 16):
        for y in range(g + 1, g + 5):
            p.set(x, y, z0 + d, 'stripped_dark_oak_log', axis='y')
        p.no_furniture.add((x, z0 + d))
    for x in range(x0 + 13, x0 + 18):
        p.set(x, g + 5, z0 + d, 'deepslate_tiles')
        p.set(x, g + 5, z0 + d + 1, 'deepslate_tile_slab', type='bottom', waterlogged='false')
    p.mod('sign_haunted', x0 + 15, g + 4, z0 + d + 0, 'south') if False else None
    p.mount('sign_haunted', x0 + 15, g + 7, z0 + d, 'south')
    p.prop('scare_figure_ghoul', x0 + 12, z0 + d + 1, 'south')
    p.prop('scare_figure_clown', x0 + 18, z0 + d + 1, 'south')
    p.prop('turnstile', x0 + 15, z0 + d + 3, 'south')
    p.prop('queue_barrier', x0 + 14, z0 + d + 3, 'south')
    p.prop('queue_barrier', x0 + 16, z0 + d + 3, 'south')
    k = v
    for room in rooms:
        if room.kind in 'XYZVWT':
            p.loot = LOOT
            scene(p, room, k)
            k += 1
        elif room.kind == 'F':
            p.wall_run(room, ['scare_figure_ghoul', None, 'mirror_panel_broken', None, 'show_trunk', None], rate=0.7, limit=3)
            p.mess(room, papers=2, blood=1, bodies=0)
            p.lights(room, step=6)
        elif room.kind == 'x':
            p.loot = STORE
            p.wall_run(room, ['control_panel', 'locker', None, 'ride_console', 'chest', None, 'generator'], rate=0.95)
            p.station(room, p.bounds(room)[0] + 3, p.bounds(room)[1] + 2, 'south')
            p.lights(room)
            p.mess(room, papers=3, blood=1, bodies=1)
        elif room.kind in 'sU':
            p.loot = STORE
            p.wall_run(room, ['show_trunk', 'store_shelf', None, 'costume_rack', 'chest', 'mannequin', None, 'toy_box'], rate=0.85)
            p.lights(room, step=6)
        else:
            slots = p.ring(room, solid_back=True)
            p.R.shuffle(slots)
            for x, z, f in slots[:5]:
                p.mount('emergency_lamp' if p.chance(0.5) else 'mask_wall', x, room.y + 3, z, f)
            p.wall_run(room, [None, None, None, 'scare_figure_ghoul', None, None, None, None, 'mirror_panel_broken', None, None, None, None, None, 'show_trunk', None, None, None], rate=0.5, limit=6)
            p.mess(room, papers=2, blood=2, bodies=1)
    for z in range(z0 + d + 2, D - 1, 4):
        for x in (16, 24):
            p.set(x, g + 1, z, 'cobblestone_wall')
            p.no_furniture.add((x, z))
    for x, z in ((8, 33), (11, 35), (30, 33), (33, 35), (28, 36), (6, 36)):
        p.set(x, g + 1, z, 'stone_brick_wall')
        p.set(x, g + 2, z, 'stone_brick_slab', type='bottom', waterlogged='false')
        p.no_furniture.add((x, z))
    for x, z in ((3, 30), (37, 31), (2, 10), (38, 14), (36, 2)):
        for y in range(g + 1, g + 6):
            p.set(x, y, z, 'spruce_log', axis='y')
        p.set(x + 1, g + 4, z, 'spruce_fence')
        p.set(x - 1, g + 5, z, 'spruce_fence')
        p.no_furniture.add((x, z))
    for x in range(W):
        for z in range(D):
            if p.get(x, g, z) in ('grass_block', 'podzol') and p.get(x, g + 1, z) is None and p.chance(0.06):
                p.set(x, g + 1, z, 'dead_bush')
    p.litter(40)
    p.done((20, g + 1, D - 1), tufts=0.1)
    return p


def plaza(v=0):
    W, D = 91, 49
    p = Lot('plaza', W, D, 9961 + v, sy=20)
    cx = 45
    p.ground(lambda x, z: p.field(x, z))
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - 20)
            if r <= 12.5:
                p.pave(x, z, 'plaza')
            elif abs(x - cx) <= 6 or z >= 41:
                p.pave(x, z, 'walk')
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            r = math.hypot(dx, dz)
            x, z = cx + dx, 20 + dz
            if 3.6 <= r < 4.7:
                p.set(x, g + 1, z, 'stone_bricks' if p.n(x, z, 2, 101) < 0.7 else 'mossy_stone_bricks')
                p.no_furniture.add((x, z))
            elif r < 3.6:
                p.set(x, g, z, 'smooth_stone' if p.n(x, z, 2, 102) < 0.6 else 'moss_block')
                p.no_furniture.add((x, z))
                if r > 1.5 and p.n(x, z, 1, 103) > 0.6:
                    p.mod('dead_leaves', x, g + 1, z, 'north')
    for y in (g + 1, g + 2):
        p.set(cx, y, 20, 'stone_bricks')
    for dx, dz in STEP.values():
        p.set(cx + dx, g + 1, 20 + dz, 'stone_brick_slab', type='bottom', waterlogged='false')
    p.mod('plush_bear', cx, g + 3, 20, 'south')
    p.keep.add((cx, g + 3, 20))
    for ang in range(0, 360, 45):
        x, z = int(round(cx + 9.5 * math.cos(math.radians(ang)))), int(round(20 + 9.5 * math.sin(math.radians(ang))))
        if abs(x - cx) <= 3 or abs(z - 20) <= 1:
            continue
        f = ('west' if x > cx else 'east') if abs(x - cx) > abs(z - 20) else ('north' if z > 20 else 'south')
        p.prop('wooden_bench', x, z, f)
    for x, z, f in ((cx - 12, 9, 'east'), (cx + 12, 9, 'west'), (cx - 12, 31, 'east'), (cx + 12, 31, 'west'), (20, 40, 'south'), (70, 40, 'south'), (6, 40, 'south'), (84, 40, 'south')):
        p.lamp_post(x, z, f)
    kinds = [('snack', 'red', 'sign_snacks'), ('ice', 'cream', 'sign_ice_cream'), ('popcorn', 'yellow', 'sign_snacks'), ('gift', 'teal', 'sign_gifts'),
             ('cans', 'purple', 'sign_prizes'), ('ring', 'red', 'sign_prizes'), ('prize', 'teal', 'sign_prizes'), ('snack', 'cream', 'sign_snacks')]
    p.R.shuffle(kinds)
    spots = [(cx - 20, 2, 'east'), (cx - 20, 30, 'east'), (cx + 20, 8, 'west'), (cx + 20, 36, 'west'), (8, 39, 'south'), (34, 39, 'south'), (64, 39, 'south'), (88, 39, 'south')]
    for k, (x, z, f) in enumerate(spots):
        kind, color, sign = kinds[k]
        stall(p, x, z, f, 7, 5, color, kind, sign=sign, wrecked=(k + v) % 4 == 1)
    for x0, z0 in ((6, 6), (14, 14), (6, 22), (72, 14), (80, 24), (74, 4)):
        if p.open(x0, z0) and p.open(x0, z0 - 1) and p.open(x0, z0 + 1):
            p.mod('wooden_table', x0, g + 1, z0)
            p.mod('wooden_bench', x0, g + 1, z0 - 1, 'south')
            p.mod('wooden_bench', x0, g + 1, z0 + 1, 'north')
            p.keep |= {(x0, g + 1, z0), (x0, g + 1, z0 - 1), (x0, g + 1, z0 + 1)}
            p.no_furniture |= {(x0, z0), (x0, z0 - 1), (x0, z0 + 1)}
    for name, x, z, f in (('popcorn_cart', cx - 9, 12, 'east'), ('balloon_cluster', cx + 8, 27, 'north'), ('cotton_candy_machine', cx + 9, 13, 'west'),
                          ('ice_cream_cart', cx - 8, 29, 'east'), ('direction_sign', cx + 8, 38, 'south'), ('park_map_board', cx - 10, 38, 'south'),
                          ('trash_bin', cx + 5, 6, 'west'), ('trash_bin', cx - 5, 34, 'east'), ('corpse_bitten', cx + 3, 30, 'north'), ('corpse_legless', cx - 2, 10, 'north'),
                          ('gift_boxes', cx + 2, 44, 'north'), ('plush_rabbit', cx - 4, 25, 'south'), ('shopping_cart', 22, 44, 'east'), ('corpse_torso', 62, 45, 'north'),
                          ('balloon_cluster', 30, 43, 'north'), ('trash_bin', 58, 42, 'south'), ('newspaper_box', 26, 42, 'south'), ('corpse_skeleton', 10, 12, 'north'),
                          ('toy_box', 78, 18, 'north'), ('mascot_statue', 12, 30, 'east') if v else ('mascot_statue', 78, 32, 'west')):
        p.prop(name, x, z, f)
    for x, z, r in ((4, 2, 2), (86, 3, 2), (20, 18, 2), (68, 26, 3), (86, 20, 2), (4, 32, 2), (30, 12, 2), (60, 2, 2)):
        p.bush(x, z, r)
    for x, z, h in ((16, 6, 6), (26, 26, 7), (66, 8, 6), (84, 12, 7), (4, 16, 6), (62, 20, 5)):
        p.tree(x, z, h)
    p.litter(170)
    p.jigs = [(cx, g + 1, 0, 'north', 'bigtop', 'bigtop'), (cx, g + 1, D - 1, 'south', 'entrance', 'entrance'), (0, g + 1, 47, 'west', 'rides', 'rides'),
              (W - 1, g + 1, 47, 'east', 'backlot', 'backlot')]
    p.done((cx, g + 1, D - 1))
    return p


def arcade_room(p, room):
    x0, z0, x1, z1 = p.bounds(room)
    cabs = ['arcade_cabinet_red', 'arcade_cabinet_teal', 'arcade_cabinet_yellow']
    k = 0
    for x in range(x0 + 2, x1 - 1, 4):
        for z in range(z0 + 2, z1 - 4, 2):
            for dx, f in ((0, 'west'), (1, 'east')):
                if p.get(x + dx, room.y + 2, z) is None and p.fits(room, [(x + dx, z)]) and p.chance(0.82):
                    p.item(room, cabs[k % 3], x + dx, z, f)
                    k += 1
    p.wall_run(room, ['claw_machine', None, 'arcade_cabinet_teal', 'vending_machine', None, 'claw_machine', 'prize_shelf', None, 'trash_bin', 'arcade_cabinet_red', None], rate=0.85)
    p.lights(room, step=5)
    p.mess(room, papers=5, blood=3, bodies=1)
    for x, z in sorted(room.cells):
        if p.chance(0.03) and not p.taken(room, x, z) and (x, z) not in p.no_furniture:
            p.mod(p.R.choice(['scattered_tickets', 'plush_bear', 'broken_glass', 'scattered_tickets']), x, room.y + 1, z, p.R.choice(HORIZ))


def backlot(v=0):
    W, D = 71, 49
    p = Lot('backlot_%d' % v, W, D, 9971 + v, sy=22)
    p.ground(lambda x, z: p.field(x, z))
    for x in range(W):
        for z in range(D):
            if z >= 41 or (10 <= x <= 16 and z >= 27) or x >= 67 and z >= 2:
                p.pave(x, z, 'walk')
            elif 31 <= x <= 66 and 27 <= z <= 40:
                p.pave(x, z, 'service')
    ax, az, aw, ad, ah = 2, 3, 27, 24, 7
    grid = Grid(aw, ad, 'J')
    grid.h(0, 0, aw - 1).h(ad - 1, 0, aw - 1).v(0, 0, ad - 1).v(aw - 1, 0, ad - 1)
    grid.h(6, 0, aw - 1).fill(1, 1, 8, 5, 'p').v(9, 0, 6).fill(10, 1, 17, 5, 's').v(18, 0, 6).fill(19, 1, 25, 5, 'S').put('D', (4, 6), (14, 6), (22, 6))
    for c in (11, 12, 13):
        grid.put('O', (c, ad - 1))
    p.loot = STORE
    rooms = p.storey(g, ah, ax, az, grid, wall='white_concrete', floor='gray_concrete', door='spruce_door', floors={'J': 'polished_deepslate', 'S': 'spruce_planks'})
    for x in range(ax, ax + aw):
        for z in range(az, az + ad):
            edge = x in (ax, ax + aw - 1) or z in (az, az + ad - 1)
            p.set(x, g + ah, z, M + 'rusted_panel' if p.n(x, z, 3, 111) > 0.8 else 'gray_concrete')
            if edge:
                k = x if z in (az, az + ad - 1) else z
                for y in range(g + 1, g + ah):
                    if p.get(x, y, z) == 'white_concrete':
                        dy = y - g
                        p.set(x, y, z, PLANK['purple'] if dy >= 5 else 'light_blue_stained_glass' if dy in (2, 3) and k % 4 in (1, 2) and z == az + ad - 1 else PLANK['teal'] if dy > 1 else 'stone_bricks')
                p.set(x, g + ah + 1, z, PLANK['yellow'])
                p.no_furniture.add((x, z))
    p.mod('sign_arcade', ax + 12, g + 5, az + ad, 'south')
    p.keep.add((ax + 12, g + 5, az + ad))
    for x in (ax + 5, ax + 19):
        p.mount('bulb_string' if x < ax + 10 else 'bulb_string_dead', x, g + 4, az + ad, 'south')
    for room in rooms:
        if room.kind == 'J':
            arcade_room(p, room)
        elif room.kind == 'S':
            p.wall_run(room, ['prize_shelf', 'prize_shelf', 'gift_boxes', 'prize_shelf', 'toy_box', 'chest', 'prize_shelf'], rate=0.9)
            p.lights(room)
        else:
            p.loot = QUARTERS if room.kind == 'p' else STORE
            furnish(p, room)
    shatter(p, 0.4)
    for x in range(30, 67):
        for z in (1, 41):
            if not (60 <= x <= 64 and z == 41):
                p.wall(x, z, x) if False else None
    for x in range(30, 67):
        if not 58 <= x <= 63:
            for y in (g + 1, g + 2, g + 3):
                p.set(x, y, 40, 'bricks' if y < g + 3 or x % 6 == 0 else 'stone_brick_wall') if p.n(x, 0, 4, 112) < 0.9 or y == g + 1 else None
            p.no_furniture.add((x, 40))
    for z in range(1, 41):
        for y in (g + 1, g + 2, g + 3):
            p.set(30, y, z, 'bricks' if y < g + 3 or z % 6 == 0 else 'stone_brick_wall') if not (az <= z <= az + ad) or True else None
        p.no_furniture.add((30, z))
    p.mount('sign_staff', 57, g + 2, 41, 'south')
    bs.admin(p, 32, 2, v)
    bs.shed(p, 33, 29, 13, 10, 's', (12, 5), STORE, h=6, wall='light_gray_concrete')
    yard = [('coaster_car_red', 50, 31, 'east'), ('carousel_horse_black', 49, 36, 'south'), ('teacup_teal', 53, 36, 'north'), ('oil_drum', 48, 29, 'north'),
            ('oil_drum', 49, 29, 'north'), ('generator', 56, 29, 'south'), ('jerry_can', 57, 30, 'north'), ('ferris_gondola_wrecked', 62, 35, 'west'),
            ('bumper_car_yellow', 56, 36, 'east'), ('dumpster', 64, 29, 'south'), ('corpse_guard', 60, 38, 'north'), ('kiddie_train_wagon', 52, 33, 'east'),
            ('traffic_cone', 61, 39, 'north'), ('ride_console', 47, 38, 'north')]
    if v:
        yard = yard[:8] + [('swing_seat', 55, 34, 'north'), ('carousel_horse_white', 58, 34, 'west'), ('teacup_red', 60, 31, 'north'), ('corpse_bitten', 54, 38, 'north')]
    for name, x, z, f in yard:
        p.prop(name, x, z, f)
    p.park('truck_cab' if v == 0 else 'military_jeep', 63, 31, 'north')
    p.crate(34, 27, 1, 'container_red') if False else None
    for name, x, z, f in (('wooden_bench', 8, 30, 'east'), ('trash_bin', 18, 30, 'west'), ('balloon_cluster', 20, 44, 'north'), ('claw_machine', 17, 28, 'south'),
                          ('corpse_bitten', 13, 36, 'north'), ('popcorn_cart', 40, 44, 'south'), ('corpse_legless', 26, 45, 'north'), ('plush_bear', 12, 43, 'south'),
                          ('direction_sign', 22, 42, 'south')):
        p.prop(name, x, z, f)
    p.lamp_post(9, 40, 'south')
    p.lamp_post(26, 40, 'south')
    p.lamp_post(48, 42, 'south')
    for x, z, r in ((4, 34, 2), (24, 34, 2), (22, 30, 2)):
        p.bush(x, z, r)
    p.tree(5, 44, 6)
    p.litter(120)
    p.jigs = [(0, g + 1, 47, 'west', 'backlot', None)]
    p.done((13, g + 1, D - 1))
    return p


def maze(v=0):
    W, D = 27, 39
    p = Lot('maze', W, D, 9981 + v, sy=14)
    p.ground(lambda x, z: p.field(x, z))
    x0, z0, h = 2, 2, 6
    nx, nz = 7, 9
    w, d = nx * 3 + 1, nz * 3 + 1
    grid = Grid(w, d, '#')
    cellset = [(i, j) for i in range(nx) for j in range(nz)]
    seen = {(3, nz - 1)}
    stack = [(3, nz - 1)]
    opens = set()
    while stack:
        i, j = stack[-1]
        opts = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + di, j + dj) in cellset and (i + di, j + dj) not in seen]
        if not opts:
            stack.pop()
            continue
        n = p.R.choice(opts)
        opens.add(((i, j), n))
        seen.add(n)
        stack.append(n)
    for _ in range(7):
        i, j = p.R.choice(cellset)
        di, dj = p.R.choice([(1, 0), (0, 1)])
        if (i + di, j + dj) in cellset:
            opens.add(((i, j), (i + di, j + dj)))
    special = {(0, 0): 'x', (nx - 1, 0): 'R'}
    for (i, j) in cellset:
        grid.fill(1 + i * 3, 1 + j * 3, 2 + i * 3, 2 + j * 3, special.get((i, j), 'c'))
    for (a, b) in opens:
        (i, j), (k, l) = sorted((a, b))
        door = special.get((i, j)) or special.get((k, l))
        if k > i:
            grid.put('D' if door else 'c', (3 + i * 3, 1 + j * 3))
            if not door:
                grid.put('c', (3 + i * 3, 2 + j * 3))
            else:
                break_ = None
        else:
            grid.put('D' if door else 'c', (1 + i * 3, 3 + j * 3))
            if not door:
                grid.put('c', (2 + i * 3, 3 + j * 3))
    for c in (10, 11):
        grid.put('O', (c, d - 1))
    grid.put('D', (0, 4))
    for r in range(d):
        for c in range(w):
            if grid.rows[r][c] == '#' and 0 < r < d - 1 and 0 < c < w - 1 and p.n(c, r, 2, 121) > 0.45:
                grid.rows[r][c] = '+'
    p.loot = LOOT
    rooms = p.storey(g, h, x0, z0, grid, wall=PLANK['purple'], floor='polished_andesite', glass='light_blue_stained_glass' if v == 0 else 'magenta_stained_glass', door='spruce_door',
                     floors={'c': 'polished_deepslate'})
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            p.set(x, g + h, z, CANVAS['purple'] if edge or p.n(x, z, 3, 122) < 0.9 else TORN['red'])
            if edge:
                for y in range(g + 1, g + h):
                    if p.get(x, y, z) == PLANK['purple'] and ((x + z) // 2) % 2:
                        p.set(x, y, z, PLANK['yellow'] if y - g in (1, h - 1) else PLANK['purple'])
                p.no_furniture.add((x, z))
    p.mod('sign_mirrors', x0 + 11, g + 4, z0 + d, 'south')
    p.keep.add((x0 + 11, g + 4, z0 + d))
    for room in rooms:
        if room.kind == 'c':
            p.wall_run(room, ['mirror_panel', None, None, 'mirror_panel', None, 'mirror_panel_broken', None, None, None, 'mirror_panel', None, None], rate=0.9)
            slots = p.ring(room, solid_back=True)
            p.R.shuffle(slots)
            for x, z, f in slots[:14]:
                p.mount('emergency_lamp' if p.chance(0.35) else 'bulb_string' if p.chance(0.5) else 'bulb_string_dead', x, room.y + 4, z, f)
            p.mess(room, papers=3, blood=4, bodies=1)
            cells = sorted(room.cells)
            for name in ('scare_figure_clown', 'mannequin', 'corpse_bitten', 'plush_rabbit'):
                x, z = p.R.choice(cells)
                if p.fits(room, [(x, z)]) and p.get(x, room.y + 2, z) is None:
                    p.item(room, name, x, z, p.R.choice(HORIZ))
        elif room.kind == 'R':
            p.chest(max(c[0] for c in room.cells), g + 1, max(c[1] for c in room.cells), 'north', RARE)
            p.item(room, 'mirror_panel_broken', max(c[0] for c in room.cells), max(c[1] for c in room.cells), 'north') if False else None
        else:
            p.loot = STORE
            p.wall_run(room, ['ride_console', 'locker', 'chest'], rate=1.0, limit=2)
    p.prop('turnstile', x0 + 10, z0 + d + 2, 'south')
    p.prop('queue_barrier', x0 + 11, z0 + d + 2, 'south')
    for x in range(x0 + 8, x0 + 14):
        for z in range(z0 + d, D):
            p.pave(x, z, 'walk')
    p.litter(20)
    p.done((x0 + 10, g + 1, D - 1), tufts=0.15)
    return p


def blit(big, sub, ox, oz):
    for (x, y, z), b in sub.blocks.items():
        if b[0] == 'jigsaw':
            continue
        big.blocks[(x + ox, y, z + oz)] = b
    for (x, y, z), data in sub.nbt.items():
        if data.get('id') != 'minecraft:jigsaw':
            big.nbt[(x + ox, y, z + oz)] = data
    for (x, y, z) in sub.keep:
        big.keep.add((x + ox, y, z + oz))
    sx, _, sz = sub.size
    for x in range(sx):
        for z in range(sz):
            big.no_furniture.add((x + ox, z + oz))
    os.remove(os.path.join(DATA, 'structure', sub.path + '.nbt'))


def west_north(v=0):
    W, D = 71, 102
    p = Lot('west_north_%d' % v, W, D, 9991 + v, sy=70)
    p.ground(lambda x, z: p.field(x, z))
    parts = [(ferris(v), 3, 0), (haunted(v), 0, 29) if v == 0 else (haunted(v), 30, 29), (maze(v), 44, 29) if v == 0 else (maze(v), 1, 29)]
    for sub, ox, oz in parts:
        blit(p, sub, ox, oz)
    px = 41 if v == 0 else 29

    def path(x, z):
        if p.get(x, g + 1, z) in (None, 'air', 'short_grass', 'fern', 'dandelion', 'poppy', 'dead_bush') and p.get(x, g, z) in ('grass_block', 'coarse_dirt', 'podzol', 'moss_block', 'dirt'):
            if p.get(x, g + 1, z) not in (None, 'air'):
                p.set(x, g + 1, z, 'air')
            p.pave(x, z, 'walk')
    for z in range(22, 92):
        for x in range(px - 1, px + 2):
            path(x, z)
    for x in range(0, W):
        for z in range(68, 72):
            path(x, z)
        for z in range(86, 91):
            path(x, z)
    for x in range(32, 39):
        for z in range(22, 30):
            path(x, z)
    gx0, gz0, gw, gd, gh = 6, 74, 15, 9, 5
    grid = Grid(gw, gd, 'w')
    grid.h(0, 0, gw - 1).h(gd - 1, 0, gw - 1).v(0, 0, gd - 1).v(gw - 1, 0, gd - 1).v(7, 0, gd - 1)
    grid.h(4, 0, gw - 1).fill(1, 1, 2, 3, 't').v(3, 0, 4).fill(4, 1, 6, 3, 't').fill(8, 1, 10, 3, 't').v(11, 0, 4).fill(12, 1, 13, 3, 't')
    grid.put('D', (2, 4), (5, 4), (9, 4), (12, 4), (3, gd - 1), (11, gd - 1))
    rooms = p.storey(g, gh, gx0, gz0, grid, wall='white_concrete', floor='white_concrete', door='spruce_door')
    for x in range(gx0, gx0 + gw):
        for z in range(gz0, gz0 + gd):
            p.set(x, g + gh, z, CANVAS['teal'])
            if x in (gx0, gx0 + gw - 1) or z in (gz0, gz0 + gd - 1):
                for y in range(g + 1, g + gh):
                    if p.get(x, y, z) == 'white_concrete':
                        p.set(x, y, z, PLANK['teal'] if y - g > 1 else 'stone_bricks')
                p.no_furniture.add((x, z))
    for room in rooms:
        furnish(p, room)
    stall(p, 50, 82, 'south', 7, 5, 'yellow', 'snack' if v == 0 else 'ice', sign='sign_snacks' if v == 0 else 'sign_ice_cream')
    stall(p, 62, 82, 'south', 7, 5, 'red', 'ring', sign='sign_prizes', wrecked=True)
    for x0, z0 in ((26, 76), (32, 80), (26, 82), (60, 94), (50, 96), (12, 94), (22, 96)):
        if p.open(x0, z0) and p.open(x0, z0 - 1) and p.open(x0, z0 + 1):
            p.mod('wooden_table', x0, g + 1, z0)
            p.mod('wooden_bench', x0, g + 1, z0 - 1, 'south')
            p.mod('wooden_bench', x0, g + 1, z0 + 1, 'north')
            p.keep |= {(x0, g + 1, z0), (x0, g + 1, z0 - 1), (x0, g + 1, z0 + 1)}
            p.no_furniture |= {(x0, z0), (x0, z0 - 1), (x0, z0 + 1)}
    for name, x, z, f in (('trash_bin', 23, 73, 'south'), ('balloon_cluster', 36, 84, 'north'), ('popcorn_cart', 46, 91, 'north'), ('direction_sign', px + 3, 85, 'south'),
                          ('corpse_bitten', 30, 88, 'north'), ('plush_bear', 28, 77, 'north'), ('cotton_candy_machine', 40, 73, 'south'), ('corpse_legless', 55, 89, 'north'),
                          ('wooden_bench', 20, 85, 'south'), ('wooden_bench', 64, 92, 'north'), ('mascot_statue', 38, 96, 'north') if v else ('gift_boxes', 38, 96, 'north')):
        p.prop(name, x, z, f)
    for x, z, f in ((px + 2, 40, 'west'), (px + 2, 60, 'west'), (10, 86, 'south'), (34, 91, 'north'), (58, 86, 'south'), (px - 2, 24, 'east')):
        p.lamp_post(x, z, f)
    for x, z, r in ((4, 96, 2), (66, 98, 2), (44, 98, 2), (4, 72, 2), (68, 74, 2), (30, 98, 2)):
        p.bush(x, z, r)
    for x, z, h in ((16, 98, 6), (56, 99, 6), (3, 88, 7), (68, 94, 5)):
        p.tree(x, z, h)
    p.litter(120, box=(1, 68, W - 2, D - 2))
    p.jigs = [(W - 1, g + 1, 88, 'east', 'west_north', None)]
    p.weeds(0.15)
    p.entry = None
    p.validate(verbose=False)
    p.finish(verbose=False)
    p.seal()
    print('%-14s %3dx%2dx%3d composed' % (p.name, W, p.size[1], D))
    return p


def parking(side, v=0):
    W, D = 66, 52
    p = Lot('parking_%s_%d' % (side, v), W, D, 9801 + v + (10 if side == 'e' else 0), sy=16)
    FZ = 44

    def ground(x, z):
        if z > FZ + 2:
            return 'gray_concrete' if p.n(x, z, 4, 51) < 0.8 else 'cobblestone'
        n = p.n(x, z, 5, 131)
        if 4 <= x <= W - 5 and 3 <= z <= FZ - 3:
            return 'gray_concrete' if n < 0.72 else 'cobblestone' if n < 0.84 else 'grass_block' if n < 0.93 else 'gravel'
        return p.field(x, z)
    p.ground(ground)
    for x in range(W):
        k = x % 6
        if k == 0:
            for y in range(g + 1, g + 5):
                p.set(x, y, FZ, 'bricks')
        elif p.n(x, 0, 5, 132) < 0.84 and not 30 <= x <= 36:
            p.set(x, g + 1, FZ, 'bricks')
            p.set(x, g + 2, FZ, 'stone_brick_wall')
        p.no_furniture.add((x, FZ))
        if z_strip := (x % 5 == 0):
            for z in range(FZ + 4, D - 1):
                p.set(x, g, z, 'white_concrete') if (z % 3) else None
    outer = 0 if side == 'w' else W - 1
    for z in range(0, FZ):
        if z % 6 == 0:
            for y in range(g + 1, g + 5):
                p.set(outer, y, z, 'bricks')
        elif p.n(z, 3, 5, 133) < 0.85:
            p.set(outer, g + 1, z, 'bricks')
            p.set(outer, g + 2, z, 'stone_brick_wall')
        p.no_furniture.add((outer, z))
    rows = [6, 16, 26, 36]
    for z in rows:
        for x in range(6, W - 6):
            if x % 4 == 2:
                for dz in range(-2, 3):
                    if p.get(x, g, z + dz) == 'gray_concrete':
                        p.set(x, g, z + dz, 'white_concrete')
    cars = WRECKS + ['police_car', 'ambulance', 'sedan_blue', 'offroad_tan', 'hatchback_stripped']
    p.R.shuffle(cars)
    k = 0
    for z in rows:
        for x in range(8, W - 8, 4):
            if p.chance(0.3 if v == 0 else 0.4):
                name = cars[k % len(cars)]
                k += 1
                p.park(name, x, z - 1 if p.chance(0.5) else z + 1, 'north' if p.chance(0.5) else 'south')
    bus = ['school_bus', 'city_bus_wrecked', 'school_bus_burnt', 'city_bus'][(v + (side == 'e')) % 4]
    p.park(bus, 12 if side == 'w' else W - 14, FZ - 12, 'north')
    p.park('ambulance' if v else 'police_car', 34, FZ + 5, 'east') if side == 'e' else p.park('taxi', 30, FZ + 5, 'west')
    bs.booth(p, 28 if side == 'w' else 32, FZ - 8, 5 if side == 'w' else 0)
    for x in (10, 30, 50):
        for z in (11, 31):
            p.lamp_post(x, z, 'south')
    for name, x, z, f in (('shopping_cart', 20, 21, 'north'), ('corpse_bitten', 40, 22, 'north'), ('traffic_cone', 33, FZ + 1, 'north'), ('traffic_cone', 35, FZ + 2, 'north'),
                          ('trash_bin', 44, FZ - 2, 'south'), ('corpse_torso', 16, 32, 'north'), ('stop_sign', 37, FZ - 1, 'south'), ('corpse_skeleton', 52, 12, 'north'),
                          ('plush_rabbit', 26, 12, 'north'), ('balloon_cluster', 46, 40, 'north')):
        p.prop(name, x, z, f)
    for x, z, r in ((2, 2, 2), (W - 3, 2, 2), (22, 1, 2), (44, 1, 2)):
        p.bush(x, z, r)
    p.litter(110)
    p.jigs = [((W - 1) if side == 'w' else 0, g + 1, 48, 'east' if side == 'w' else 'west', 'parking_' + side, None)]
    p.done((33, g + 1, D - 1), tufts=0.3)
    return p


VARIANTS = 2
PIECES = {'plaza': lambda v: plaza(v), 'bigtop': lambda v: bigtop(), 'entrance': entrance, 'rides': rides, 'backlot': backlot, 'coaster': coaster, 'west_north': west_north,
          'parking_w': lambda v: parking('w', v), 'parking_e': lambda v: parking('e', v)}
SINGLE = {'plaza', 'bigtop'}
OFFSETS = {'west_north': (0, 0), 'bigtop': (71, 0), 'coaster': (162, 0), 'rides': (0, 102), 'plaza': (71, 102), 'backlot': (162, 102),
           'parking_w': (0, 151), 'entrance': (66, 151), 'parking_e': (167, 151)}


def assemble():
    import json
    import shutil
    base = os.path.join(DATA, 'worldgen/template_pool', ROOT.rstrip('/'))
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base, exist_ok=True)
    for stale in ('structure/fairground.nbt', 'structure/sample_fair'):
        path = os.path.join(DATA, stale)
        if os.path.isdir(path):
            shutil.rmtree(path)
        elif os.path.exists(path):
            os.remove(path)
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
    path = os.path.join(DATA, 'worldgen/structure/fairground.json')
    s = json.load(open(path))
    s.update({'terrain_adaptation': 'none', 'start_pool': NS + 'fairground/start', 'size': 3, 'max_distance_from_center': 128, 'max_slope': 5, 'floor_offset': 1 - g})
    s['distribution'].update({'extent': 129, 'surface_extent': 120, 'terrain': 'normal'})
    s['population'] = {'min': 34, 'max': 48, 'active_cap': 22, 'specials': 1.3, 'respawn_days': 5.0}
    json.dump(s, open(path, 'w'), indent=2)
    for v in range(VARIANTS):
        whole = Struct(233, 80, 203)
        for key, (ox, oz) in OFFSETS.items():
            piece = built[key][min(v, len(built[key]) - 1)]
            for (x, y, z), b in piece.blocks.items():
                if b[0] not in ('air', 'jigsaw') and y >= g:
                    whole.blocks[(x + ox, y, z + oz)] = b
        os.makedirs(PREV, exist_ok=True)
        whole.render(os.path.join(PREV, 'fair_park_%d.png' % v), yaw=-35, pitch=36, scale=5, size=(1800, 1300))
    return built


def render(p, name, yaw=-35, pitch=32, scale=9, cut=None, size=(1600, 1150)):
    os.makedirs(PREV, exist_ok=True)
    s = Struct(*p.size)
    s.blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw') and (cut is None or k[1] <= cut)}
    s.render(os.path.join(PREV, name + '.png'), yaw=yaw, pitch=pitch, scale=scale, size=size)


if __name__ == '__main__':
    if sys.argv[1:2] == ['piece']:
        p = PIECES[sys.argv[2]](int(sys.argv[3]) if len(sys.argv) > 3 else 0)
        render(p, 'fair_' + sys.argv[2])
        if sys.argv[2] == 'bigtop':
            render(p, 'fair_bigtop_cut', pitch=55, cut=g + 12)
    else:
        assemble()
