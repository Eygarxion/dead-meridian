import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import lib
import quarantine as Q
from arch import Grid, Room, furnish
from city_lib import vines
from fair import line
from gas_station import noise2
from kit import DATA, HORIZ, OPP, PREV, STEP, Struct, full, turn
from quarantine import G, Zone, shell

M = 'deadmeridian:'
NS = M
ROOT = 'hatchery/'
SIZE = 215
MID = 107
OFFSETS = {'forest_nw': (0, 0), 'lab': (72, 0), 'forest_ne': (143, 0), 'glass_w': (0, 72), 'arena': (72, 72), 'glass_e': (143, 72), 'forest_sw': (0, 143),
           'gate': (72, 143), 'forest_se': (143, 143)}
DIMS = {'forest_nw': (72, 72), 'lab': (71, 72), 'forest_ne': (72, 72), 'glass_w': (72, 71), 'arena': (71, 71), 'glass_e': (72, 71), 'forest_sw': (72, 72),
        'gate': (71, 72), 'forest_se': (72, 72)}
LAB = NS + 'chests/nuclear_lab'
STORAGE = NS + 'chests/nuclear_storage'
QUARTERS = NS + 'chests/nuclear_quarters'
MEDICAL = NS + 'chests/nuclear_medical'
HOUSE = NS + 'chests/city'
RARE = NS + 'chests/boss_arena'
SOIL = M + 'infected_soil'
TURF = M + 'infected_grass'
BLIGHT = M + 'blighted_grass'
MASS = M + 'brood_mass'
MEMBRANE = M + 'brood_membrane'
GLOWMASS = M + 'glowing_brood_mass'
ISTONE = M + 'infected_stone'
ICONCRETE = M + 'infected_concrete'
LOG = M + 'infected_log'
BULGE = M + 'bulging_infected_log'
LEAVES = M + 'infected_leaves'
WITHER = M + 'withered_leaves'
GLASS = M + 'greenhouse_glass'
OVERGROWN = M + 'overgrown_greenhouse_glass'
FRAME = M + 'greenhouse_frame'
PLINTH = ('stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks')
ORGANIC_GROUND = {SOIL, TURF, BLIGHT, MASS, MEMBRANE, GLOWMASS}
GREEN = ('grass_block', 'podzol', 'coarse_dirt', 'moss_block', 'rooted_dirt')
BUILT = {}

lib.COLORS.update({
    SOIL: (104, 92, 86), TURF: (158, 140, 138), BLIGHT: (130, 132, 100), MASS: (96, 58, 76), MEMBRANE: (138, 82, 106), GLOWMASS: (150, 110, 100), ISTONE: (110, 100, 104),
    ICONCRETE: (138, 126, 130), LOG: (150, 136, 128), BULGE: (140, 116, 124), LEAVES: (186, 146, 160), WITHER: (124, 112, 92), GLASS: (176, 206, 200), OVERGROWN: (146, 110, 130),
    FRAME: (196, 206, 190), M + 'infected_roots': (140, 126, 120), M + 'root_knot': (140, 126, 120), M + 'infection_nodule': (130, 70, 95), M + 'glowing_nodule': (213, 198, 138),
    M + 'organic_pillar': (110, 62, 84), M + 'infected_sprouts': (193, 139, 170), M + 'spore_stalk': (170, 120, 140), M + 'infected_bush': (176, 150, 150),
    M + 'brood_egg_small': (150, 90, 100), M + 'brood_egg_cluster': (170, 110, 96), M + 'brood_egg': (190, 150, 110), M + 'active_brood_egg': (232, 214, 140),
    M + 'hatched_brood_egg': (74, 48, 60), M + 'brood_egg_husks': (84, 56, 68), M + 'large_brood_egg': (196, 160, 112), M + 'hanging_brood_sac': (180, 140, 110),
    M + 'hanging_tendrils': (112, 62, 84), M + 'ceiling_growth': (120, 66, 90), M + 'wall_growth': (120, 66, 90), M + 'wall_brood_eggs': (170, 120, 100),
    M + 'potting_bench': (150, 122, 84), M + 'infected_potting_bench': (140, 100, 96), M + 'seed_trays': (120, 124, 122), M + 'plant_pots': (158, 96, 70),
    M + 'large_planter': (158, 96, 70), M + 'infected_planter': (150, 86, 84), M + 'grow_bed': (112, 88, 60), M + 'soil_bags': (190, 178, 144), M + 'wheelbarrow': (78, 116, 86),
    M + 'hose_reel': (62, 112, 72), M + 'watering_cans': (92, 124, 96), M + 'specimen_case': (120, 92, 62), M + 'microscope': (214, 212, 200), M + 'specimen_jars': (160, 180, 170),
    M + 'botany_board': (162, 124, 84), M + 'plant_labels': (220, 216, 200), M + 'irrigation_pipe': (140, 142, 144), M + 'garden_tool_rack': (140, 110, 76),
    'mud_bricks': (137, 104, 79), 'bricks': (150, 97, 83), 'large_fern': (80, 120, 60), 'azalea': (100, 124, 48), 'flowering_azalea': (130, 120, 90), 'dirt_path': (148, 122, 66),
    'birch_log': (216, 215, 210), 'birch_leaves': (98, 140, 60), 'spruce_trapdoor': (106, 80, 48), 'packed_mud': (142, 106, 79), 'sandstone': (216, 203, 155),
    'smooth_sandstone': (223, 214, 170), 'cut_sandstone': (218, 206, 160),
})


def level(gx, gz):
    d = math.hypot(gx - MID, gz - MID)
    return 1 - d / MID + (noise2(gx, gz, 24, 4711) - 0.5) * 0.34 + (noise2(gx, gz, 7, 4712) - 0.5) * 0.1


def surface(gx, gz):
    lv = level(gx, gz)
    r = noise2(gx, gz, 2.5, 4713)
    m = noise2(gx, gz, 8, 4714)
    q = m * 0.6 + r * 0.4
    if lv > 0.72:
        if r > 0.86:
            return GLOWMASS if noise2(gx, gz, 1.3, 4715) > 0.7 else MEMBRANE
        return MASS if m < 0.52 else MEMBRANE if m < 0.62 else SOIL if r < 0.6 else TURF
    if lv > 0.52:
        return MASS if m > 0.7 and r > 0.4 else TURF if q < 0.52 else SOIL if q < 0.62 else BLIGHT if r > 0.75 else TURF
    if lv > 0.27:
        t = (lv - 0.27) / 0.25
        if q < 0.36 + 0.2 * t:
            return TURF if r < 0.72 else SOIL
        if q < 0.5 + 0.2 * t:
            return BLIGHT
        return 'grass_block' if r < 0.78 else 'podzol' if r < 0.9 else 'coarse_dirt'
    if lv > 0.07:
        t = (lv - 0.07) / 0.2
        if q < 0.3 + 0.08 * t and r < 0.5:
            return TURF
        if q < 0.36 + 0.14 * t:
            return BLIGHT
        return 'grass_block' if r < 0.84 else 'podzol' if r < 0.93 else 'coarse_dirt'
    return None


class Biome(Zone):
    def __init__(self, name, seed, sy=34, v=None):
        w, d = DIMS[name]
        super().__init__(name, w, d, seed, sy)
        self.path = ROOT + name + ('' if v is None else '_%d' % v)
        self.key = name
        self.off = OFFSETS[name]
        self.land = set()
        self.indoor = set()
        self.loot = HOUSE
        self.base_loot = HOUSE
        self.infect = 0.3
        self.active = 0
        self.jigs = []
        for x in range(w):
            for z in range(d):
                top = surface(x + self.off[0], z + self.off[1])
                if top is None:
                    continue
                self.land.add((x, z))
                lv = self.lv(x, z)
                for y in range(G - 2):
                    self.set(x, y, z, 'stone')
                self.set(x, G - 2, z, ISTONE if lv > 0.6 and self.n(x, z, 3, 3) > 0.6 else 'stone')
                self.set(x, G - 1, z, SOIL if lv > 0.4 else 'dirt')
                self.set(x, G, z, top)

    def lv(self, x, z):
        return level(x + self.off[0], z + self.off[1])

    def open(self, x, z, y=None):
        return (x, z) in self.land and super().open(x, z, y)

    def path_block(self, x, z, kind='walk'):
        lv = self.lv(x, z)
        n = self.n(x, z, 3, 31)
        m = self.n(x, z, 1.5, 32)
        if kind == 'trail':
            return 'coarse_dirt' if n < 0.55 else 'gravel' if n < 0.8 else self.get(x, G, z)
        if lv > 0.62 and n > 0.72 - (lv - 0.62):
            return MASS if m > 0.6 else ICONCRETE
        if kind == 'slab':
            return ICONCRETE if lv > 0.45 and n > 0.74 else 'smooth_stone' if (x // 3 + z // 3) % 2 else 'light_gray_concrete'
        return 'mossy_stone_bricks' if n > 0.7 else 'cracked_stone_bricks' if m > 0.74 else ICONCRETE if lv > 0.5 and m < 0.3 else 'stone_bricks'

    def pave(self, x, z, kind='walk'):
        if (x, z) in self.land:
            b = self.path_block(x, z, kind)
            self.set(x, G, z, 'cobblestone' if b == 'gravel' and self.get(x, G - 1, z) is None else b)

    def trail(self, points, width=3, kind='walk'):
        for a, b in zip(points, points[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
            for k in range(n + 1):
                cx = a[0] + (b[0] - a[0]) * k / n
                cz = a[1] + (b[1] - a[1]) * k / n
                wob = (self.n(int(cx), int(cz), 9, 61) - 0.5) * (4 if kind == 'trail' else 0)
                for dx in range(-(width // 2), width - width // 2):
                    for dz in range(-(width // 2), width - width // 2):
                        x, z = int(round(cx + dx + (wob if a[0] == b[0] else 0))), int(round(cz + dz + (wob if a[1] == b[1] else 0)))
                        if self.inside(x, z) and (kind != 'trail' or self.n(x, z, 2, 62) < 0.84):
                            self.pave(x, z, kind)
                            self.no_trees.add((x, z))

    no_trees = None

    def wrap(self, entry):
        self.validate(ground_y=G - 2, verbose=False)
        self.finish(verbose=False)
        ex, _, ez = entry
        spots = sorted(((x - ex) ** 2 + (z - ez) ** 2, x, z) for x, z in self.land
                       if self.get(x, G + 1, z) is None and self.get(x, G + 2, z) is None and full(self.get(x, G, z)) and (x, z) not in self.indoor)
        entry = (spots[0][1], G + 1, spots[0][2])
        self.entry = entry
        report = self.check() if entry else {'rooms': 0, 'bad': [], 'connections': '-', 'decor': '-'}
        sx, sy, sz = self.size
        tops = {}
        for (x, y, z), b in self.blocks.items():
            if b[0] != 'air':
                tops[(x, z)] = max(tops.get((x, z), 0), y)
        for x, z in self.land:
            for y in range(G + 1, sy):
                if (x, y, z) not in self.blocks:
                    self.blocks[(x, y, z)] = ('air', {})
        for (x, y, z), b in list(self.blocks.items()):
            if b[0] == 'air' and (x, z) not in self.land:
                del self.blocks[(x, y, z)]
        self.active = sum(1 for b in self.blocks.values() if b[0] == M + 'active_brood_egg')
        for x, y, z, front, name, pool in self.jigs:
            self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': NS + 'hatch_' + name, 'target': NS + 'hatch_' + name,
                                   'pool': NS + ROOT + pool if pool else 'minecraft:empty', 'joint': 'aligned', 'final_state': 'minecraft:air',
                                   'selection_priority': 0, 'placement_priority': 0}
            self.set(x, y, z, 'jigsaw', orientation=front + '_up')
        os.makedirs(os.path.join(DATA, 'structure', ROOT), exist_ok=True)
        Struct.save(self, os.path.join(DATA, 'structure', self.path + '.nbt'))
        BUILT[self.path] = self
        bad = report.get('bad') or []
        print('%-10s %3dx%2dx%3d land %4d rooms %2d bad %d conn %s decor %s active eggs %d' % (
            self.name, sx, sy, sz, len(self.land), report.get('rooms', 0), len(bad), report.get('connections'), report.get('decor'), self.active), bad if bad else '')
        return report


def leaf(p, x, y, z, infected=1.0):
    if not p.inside(x, z) or (x, z) not in p.land or p.get(x, y, z) is not None or y >= p.size[1] - 1:
        return
    if p.chance(infected):
        p.set(x, y, z, WITHER if p.chance(0.4) else LEAVES)
    else:
        p.set(x, y, z, 'oak_leaves' if p.chance(0.75) else WITHER, **({'persistent': 'true', 'distance': '7', 'waterlogged': 'false'} if True else {}))
        if p.get(x, y, z) == WITHER:
            p.blocks[(x, y, z)] = (WITHER, {})


def clump(p, cx, cy, cz, r, infected=1.0, flat=False, fill=0.82):
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            for dy in range(-1 if flat else -r, (1 if flat else r) + 1):
                d = dx * dx + dz * dz + dy * dy * (5 if flat else 1.6)
                if d <= r * r + 0.6 and (d < r * r * 0.4 or p.chance(fill)):
                    leaf(p, cx + dx, cy + dy, cz + dz, infected)


def droop(p, rate=0.08):
    for (x, y, z), (name, _) in list(p.blocks.items()):
        if name in (LEAVES, WITHER) and p.get(x, y - 1, z) is None and y - 1 > G + 3 and p.chance(rate):
            p.mod('hanging_tendrils', x, y - 1, z, p.R.choice(HORIZ))


def log(p, x, y, z, axis='y', infected=1.0, lumpy=0.12):
    if not p.inside(x, z) or (x, z) not in p.land:
        return
    if p.chance(infected):
        p.set(x, y, z, BULGE if p.chance(lumpy) else LOG, axis=axis)
    else:
        p.set(x, y, z, 'oak_log', axis=axis)


def limb(p, a, b, infected=1.0):
    x, y, z = a
    cells = [a]
    while (x, y, z) != tuple(b):
        opts = []
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (x + dx, y + dy, z + dz)
            if math.dist(n, b) < math.dist((x, y, z), b):
                opts.append((math.dist(n, b) + (0.3 if dy else 0), n, 'x' if dx else 'z' if dz else 'y'))
        _, (x, y, z), axis = min(opts)
        log(p, x, y, z, axis, infected, 0.08)
        cells.append((x, y, z))
    return cells


def roots(p, x, z, rate=0.6):
    for d, (dx, dz) in STEP.items():
        if p.chance(rate):
            p.prop('root_knot' if p.chance(0.3) else 'infected_roots', x + dx, z + dz, d if p.chance(0.5) else p.R.choice(HORIZ))


def tree(p, x, z, kind=None, infected=1.0, cap=99):
    if not p.open(x, z) or (p.no_trees and (x, z) in p.no_trees):
        return False
    kind = kind or p.R.choice(['spire', 'spire', 'umbrella', 'umbrella', 'snag', 'twin'])
    y0 = G + 1
    p.no_furniture.add((x, z))
    if kind == 'fallen':
        d = p.R.choice(HORIZ)
        dx, dz = STEP[d]
        n = p.R.randint(4, 8)
        cells = [(x + dx * k, z + dz * k) for k in range(n)]
        if any(not p.open(cx, cz) for cx, cz in cells[1:]):
            return False
        for k, (cx, cz) in enumerate(cells):
            if k == 1 and p.chance(0.5):
                continue
            log(p, cx, y0, cz, 'y' if k == 0 else ('x' if dx else 'z'), infected, 0.25)
            p.no_furniture.add((cx, cz))
            if k > 1 and p.chance(0.3):
                p.mod(p.R.choice(['infection_nodule', 'infected_sprouts', 'glowing_nodule', 'brood_egg_small']), cx, y0 + 1, cz, p.R.choice(HORIZ))
        log(p, x, y0 + 1, z, 'y', infected, 0.4)
        roots(p, x, z, 0.5)
        return True
    if kind == 'snag':
        h = min(cap, p.R.randint(4, 9))
        for k in range(h):
            log(p, x, y0 + k, z, 'y', infected, 0.3)
        for _ in range(p.R.randint(1, 3)):
            d = p.R.choice(HORIZ)
            dx, dz = STEP[d]
            y = y0 + p.R.randint(2, max(2, h - 1))
            limb(p, (x, y, z), (x + dx * p.R.randint(1, 2), y + p.R.randint(0, 1), z + dz * p.R.randint(1, 2)), infected)
        if infected > 0.5 and p.chance(0.5):
            p.mod('glowing_nodule', x, y0 + h, z, p.R.choice(HORIZ))
        roots(p, x, z, 0.45)
        return True
    if kind == 'spire':
        h = min(cap, p.R.randint(9, 15))
        for k in range(h):
            log(p, x, y0 + k, z, 'y', infected)
        k = p.R.randint(3, 5)
        while k < h - 1:
            d = p.R.choice(HORIZ)
            dx, dz = STEP[d]
            n = p.R.randint(1, 3)
            tip = (x + dx * n, y0 + k + p.R.randint(0, 1), z + dz * n)
            limb(p, (x, y0 + k, z), tip, infected)
            clump(p, tip[0], tip[1] + 1, tip[2], p.R.randint(1, 2), infected, fill=0.7)
            k += p.R.randint(2, 3)
        clump(p, x, y0 + h, z, 2, infected, fill=0.75)
        roots(p, x, z, 0.5)
        return True
    if kind == 'twin':
        h = min(cap, p.R.randint(7, 11))
        d = p.R.choice(HORIZ)
        dx, dz = STEP[d]
        for k in range(h):
            log(p, x, y0 + k, z, 'y', infected)
        tip = (x + dx * p.R.randint(3, 4), y0 + h - p.R.randint(1, 3), z + dz * p.R.randint(3, 4) + p.R.randint(-1, 1))
        limb(p, (x, y0 + 1, z), (x + dx, y0 + 2, z + dz), infected)
        limb(p, (x + dx, y0 + 2, z + dz), tip, infected)
        clump(p, x, y0 + h, z, 2, infected, fill=0.75)
        clump(p, tip[0], tip[1] + 1, tip[2], 2, infected, fill=0.7)
        roots(p, x, z, 0.6)
        return True
    h = min(cap, p.R.randint(6, 9))
    for k in range(h):
        log(p, x, y0 + k, z, 'y', infected)
    spread = p.R.sample(HORIZ, p.R.randint(3, 4))
    for d in spread:
        dx, dz = STEP[d]
        side = p.R.randint(-2, 2)
        n = p.R.randint(3, 5)
        tip = (x + dx * n + (side if dz else 0), y0 + h - 1 + p.R.randint(0, 2), z + dz * n + (side if dx else 0))
        limb(p, (x, y0 + h - p.R.randint(1, 3), z), tip, infected)
        clump(p, tip[0], tip[1] + 1, tip[2], p.R.randint(2, 3), infected, flat=True)
    clump(p, x, y0 + h, z, 3, infected, flat=True)
    roots(p, x, z, 0.8)
    return True


def plain_tree(p, x, z):
    if not p.open(x, z) or (p.no_trees and (x, z) in p.no_trees):
        return False
    birch = p.chance(0.3)
    h = p.R.randint(5, 8)
    for k in range(h):
        p.set(x, G + 1 + k, z, 'birch_log' if birch else 'oak_log', axis='y')
    p.no_furniture.add((x, z))
    for dy in range(-2, 2):
        r = 2 if dy < 0 else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) == r and abs(dz) == r and p.chance(0.6):
                    continue
                if p.inside(x + dx, z + dz) and (x + dx, z + dz) in p.land and p.get(x + dx, G + h + dy, z + dz) is None:
                    p.set(x + dx, G + h + dy, z + dz, 'birch_leaves' if birch else 'oak_leaves', persistent='true', distance='7', waterlogged='false')
    return True


def wild(p, box=None, trees=1.0, eggs=1.0, active=0.0):
    sx, _, sz = p.size
    x0, z0, x1, z1 = box or (0, 0, sx - 1, sz - 1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) not in p.land or (x, z) in p.indoor or p.get(x, G, z) not in ORGANIC_GROUND and p.get(x, G, z) not in GREEN:
                continue
            lv = p.lv(x, z)
            r = p.R.random()
            top = p.get(x, G, z)
            if lv < 0.27:
                rate = 0.022 * trees
                if r < rate:
                    if p.chance(max(0.0, (lv - 0.07) * 2.2)):
                        tree(p, x, z, p.R.choice(['spire', 'umbrella', 'snag', 'fallen']), infected=0.55)
                    else:
                        plain_tree(p, x, z)
                elif r < rate + 0.012 and top in ORGANIC_GROUND:
                    p.prop(p.R.choice(['infected_sprouts', 'infection_nodule', 'infected_bush', 'infected_roots', 'brood_egg_small']), x, z)
            elif lv < 0.52:
                rate = 0.03 * trees
                if r < rate:
                    tree(p, x, z, infected=1.0 if p.chance(0.85) else 0.5)
                elif r < rate + 0.006:
                    tree(p, x, z, 'fallen')
                elif r < rate + 0.05 and top in ORGANIC_GROUND:
                    name = p.R.choice(['infected_sprouts', 'infected_sprouts', 'infected_bush', 'infected_bush', 'infection_nodule', 'infected_roots', 'spore_stalk', 'glowing_nodule',
                                       'root_knot'])
                    p.prop(name, x, z)
                elif r < rate + 0.05 + 0.007 * eggs and top in ORGANIC_GROUND:
                    grove(p, x, z, p.R.randint(1, 2), active)
            elif lv < 0.72:
                rate = 0.012 * trees
                if r < rate:
                    tree(p, x, z, p.R.choice(['snag', 'umbrella', 'twin', 'spire']))
                elif r < rate + 0.04 and top in ORGANIC_GROUND:
                    p.prop(p.R.choice(['infected_sprouts', 'infection_nodule', 'spore_stalk', 'glowing_nodule', 'infected_roots', 'infected_bush', 'brood_egg_small']), x, z)
                elif r < rate + 0.04 + 0.008 * eggs and top in ORGANIC_GROUND:
                    grove(p, x, z, 2, active)
            else:
                if r < 0.03 and top in ORGANIC_GROUND:
                    p.prop(p.R.choice(['infection_nodule', 'glowing_nodule', 'spore_stalk', 'brood_egg_small', 'brood_egg_husks', 'infected_roots']), x, z)
                elif r < 0.03 + 0.012 * eggs:
                    grove(p, x, z, 2, active)
                elif r < 0.05 + 0.012 * eggs:
                    spire(p, x, z, p.R.randint(2, 6))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) in p.indoor:
                continue
            if (x, z) in p.land and p.get(x, G, z) in GREEN and p.get(x, G + 1, z) is None and (x, G + 1, z) not in p.keep and p.chance(0.22):
                p.set(x, G + 1, z, p.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'dead_bush', 'dandelion']))
            elif (x, z) in p.land and p.get(x, G, z) == BLIGHT and p.get(x, G + 1, z) is None and (x, G + 1, z) not in p.keep and p.chance(0.16):
                p.set(x, G + 1, z, p.R.choice(['dead_bush', 'short_grass', 'dead_bush']))
    droop(p)


def big_egg(p, x, z):
    if not p.open(x, z) or p.get(x, G + 2, z) is not None:
        return False
    p.mod('large_brood_egg', x, G + 1, z, p.R.choice(HORIZ))
    p.keep |= {(x, G + 1, z), (x, G + 2, z)}
    p.no_furniture.add((x, z))
    return True


def grove(p, x, z, r=2, active=0.0):
    done = 0
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            cx, cz = x + dx, z + dz
            if dx * dx + dz * dz > r * r + 1 or not p.open(cx, cz):
                continue
            if p.get(cx, G, cz) in ORGANIC_GROUND or p.get(cx, G, cz) in GREEN:
                p.set(cx, G, cz, MASS if p.chance(0.6) else MEMBRANE)
            if not p.chance(0.55):
                continue
            k = p.R.random()
            if k < active:
                p.prop('active_brood_egg', cx, cz)
            elif k < active + 0.12:
                big_egg(p, cx, cz)
            else:
                p.prop(p.R.choice(['brood_egg_cluster', 'brood_egg_cluster', 'brood_egg', 'brood_egg_small', 'brood_egg_husks', 'hatched_brood_egg', 'infection_nodule']), cx, cz)
            done += 1
    return done


def spire(p, x, z, h, thick=False):
    cells = [(x, z)] + ([(x + 1, z), (x, z + 1), (x + 1, z + 1)] if thick else [])
    if any(not p.open(cx, cz) for cx, cz in cells):
        return False
    for cx, cz in cells:
        top = h - (0 if (cx, cz) == (x, z) else p.R.randint(0, 2))
        for k in range(top):
            if thick or k < h // 3:
                p.set(cx, G + 1 + k, cz, GLOWMASS if p.chance(0.12) else MASS)
            else:
                p.mod('organic_pillar', cx, G + 1 + k, cz, p.R.choice(HORIZ))
        p.no_furniture.add((cx, cz))
        for k in range(top):
            p.keep.add((cx, G + 1 + k, cz))
    for cx, cz in cells:
        for d, (dx, dz) in STEP.items():
            if p.chance(0.4):
                p.prop(p.R.choice(['infection_nodule', 'infected_roots', 'brood_egg_small']), cx + dx, cz + dz)
    return True


def greenhouse(p, x0, z0, w, d, roof='barrel', eave=6, decay=0.08, infect=0.15, doors=('south',), kind='g', along='z', collapse=None, floor='walk'):
    span, run = (w, d) if along == 'z' else (d, w)
    s = (span - 1) / 2
    rise = min(int(s), 10)
    E = G + eave

    def at(i, j):
        return (x0 + i, z0 + j) if along == 'z' else (x0 + j, z0 + i)

    def hh(i):
        i = max(0, min(span - 1, i))
        if roof == 'barrel':
            return E + int(round(rise * math.sqrt(max(0.0, 1 - ((i - s) / s) ** 2))))
        t = min(i, span - 1 - i)
        return E + min(t, rise - 3) + (3 if abs(i - s) <= 2.5 else 0)
    glass = []
    cells = set()
    for i in range(span):
        for j in range(run):
            x, z = at(i, j)
            p.indoor.add((x, z))
            if (x, z) not in p.land:
                p.land.add((x, z))
                p.set(x, G - 1, z, 'dirt')
            side = i in (0, span - 1)
            end = j in (0, run - 1)
            rib = j % 4 == 0
            if side or end:
                p.found(x, z)
                p.set(x, G, z, 'stone_bricks')
                p.no_furniture.add((x, z))
                for y in (1, 2):
                    p.set(x, G + y, z, p.R.choice(PLINTH))
                top = E if side else hh(i)
                for y in range(G + 3, top + 1):
                    post = (side and (rib or end)) or (end and (i % 4 == 0 or i == span - 1)) or y == top or y == E
                    p.set(x, y, z, FRAME if post else GLASS)
                    if not post:
                        glass.append((x, y, z, i, j))
            else:
                p.pave(x, z, floor)
                cells.add((x, z))
                for y in range(G + 1, hh(i)):
                    p.set(x, y, z, None)
            if not side and not end:
                low = min(hh(i - 1), hh(i + 1))
                gone = collapse and collapse[0] <= j <= collapse[1]
                for y in range(min(hh(i), low + 1), hh(i) + 1):
                    ridge = abs(i - s) < 0.6
                    if rib or ridge:
                        if not (gone and ridge and not rib):
                            p.set(x, y, z, FRAME)
                    elif not gone:
                        p.set(x, y, z, GLASS)
                        glass.append((x, y, z, i, j))
                if j % 8 == 0 and hh(i) > E:
                    p.set(x, E, z, FRAME)
    for x, y, z, i, j in glass:
        n = p.n(x * 2 + y, z * 2 + y, 5, 71)
        m = p.n(x + y * 3, z - y * 2, 2, 72)
        local = infect * (1.5 - 0.9 * (y - G) / max(1, hh(int(s)) - G))
        if m < decay * (1.6 if y > E else 0.8):
            p.set(x, y, z, None)
        elif n < 0.5 * local + 0.25 * infect or (y <= G + 4 and m > 1 - infect * 0.5):
            p.set(x, y, z, OVERGROWN)
    gates = []
    for door in doors:
        if (door in ('north', 'south')) == (along == 'z'):
            j = 0 if door in ('north', 'west') else run - 1
            spots = [at(int(s) + k, j) for k in (-1, 0, 1)]
            if span % 2 == 0:
                spots.append(at(int(s) + 2, j))
        else:
            i = 0 if door in ('north', 'west') else span - 1
            mid = run // 2 // 4 * 4 + 2
            spots = [at(i, mid + k) for k in (-1, 0, 1)]
        for x, z in spots:
            p.set(x, G, z, 'stone_bricks')
            for y in range(1, 5):
                p.set(x, G + y, z, None)
                p.keep.add((x, G + y, z))
            p.set(x, G + 5, z, FRAME)
            gates.append((x, z))
        dx, dz = STEP[door]
        for x, z in spots:
            for k in (1, 2, 3):
                if p.inside(x + dx * k, z + dz * k):
                    p.pave(x + dx * k, z + dz * k, 'walk')
    room = Room(kind, G, eave + 1, cells)
    room.doors = len(doors)
    room.gates = gates
    for gx, gz in gates:
        for dx, dz in STEP.values():
            for k in (1, 2):
                c = (gx + dx * k, gz + dz * k)
                if c in cells:
                    room.clear.add(c)
    p.no_furniture |= room.clear
    room.span, room.run, room.at, room.E, room.hh, room.s = span, run, at, E, hh, s
    p.rooms.append(room)
    return room


def hang(p, room, names, rate):
    for j in range(8, room.run - 1, 8):
        for i in range(2, room.span - 2):
            x, z = room.at(i, j)
            if p.get(x, room.E, z) == FRAME and p.get(x, room.E - 1, z) is None and p.chance(rate):
                name = p.R.choice(names)
                facing = ('north' if room.at(1, 0)[0] != room.at(0, 0)[0] else 'east') if name == 'irrigation_pipe' else p.R.choice(HORIZ)
                p.mod(name, x, room.E - 1, z, facing)
                p.keep.add((x, room.E - 1, z))


def soil_patch(p, room, i0, i1, j0, j1, infect):
    plants = ['fern', 'short_grass', 'dead_bush', 'dead_bush', 'fern', None, None]
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            x, z = room.at(i, j)
            if (x, z) not in room.cells or (x, z) in room.clear:
                continue
            edge = i in (i0, i1) or j in (j0, j1)
            if edge:
                p.set(x, G, z, 'mud_bricks' if p.n(x, z, 2, 81) < 0.8 else 'packed_mud')
                continue
            sick = p.n(x, z, 4, 82) < infect
            p.set(x, G, z, (MASS if p.chance(0.3) else SOIL) if sick else p.R.choice(['podzol', 'rooted_dirt', 'coarse_dirt', 'podzol']))
            if not p.fits(room, [(x, z)]):
                continue
            if sick:
                name = p.R.choice(['infected_bush', 'infected_sprouts', 'spore_stalk', 'infection_nodule', 'brood_egg_small', None, None])
                if name:
                    p.item(room, name, x, z, p.R.choice(HORIZ))
            else:
                name = p.R.choice(plants)
                if name:
                    p.set(x, G + 1, z, name)
                elif p.chance(0.18):
                    p.item(room, 'plant_labels', x, z, p.R.choice(HORIZ))


def plant_house(p, room, style='nursery', infect=0.2, eggs=0.0, active=0, loot=STORAGE):
    p.loot = loot
    span, run, s = room.span, room.run, room.s
    aisle = {int(s) - 1, int(s), int(s) + 1} | ({int(s) + 2} if span % 2 == 0 else set())
    for j in range(1, run - 1):
        for i in aisle:
            c = room.at(i, j)
            if c in room.cells:
                room.clear.add(c)
                p.no_furniture.add(c)
    for j in range(run // 2 // 4 * 4 + 1, run // 2 // 4 * 4 + 4):
        for i in range(1, span - 1):
            c = room.at(i, j)
            if c in room.cells:
                room.clear.add(c)
                p.no_furniture.add(c)
    lo, hi = min(aisle), max(aisle)
    bands = [(2, lo - 2), (hi + 2, span - 3)]
    wall_side = [1, span - 2]
    j = 2
    block = 0
    while j < run - 3:
        n = p.R.choice([5, 6, 7])
        j1 = min(run - 3, j + n - 1)
        for b, (i0, i1) in enumerate(bands):
            if i1 - i0 < 1:
                continue
            mode = (block + b + (0 if style == 'nursery' else 1)) % 3 if style != 'wild' else 2
            if style == 'palm':
                mode = 2 if (block + b) % 3 else 0
            if mode == 2:
                soil_patch(p, room, i0, i1, j, j1, infect)
                ci, cj = (i0 + i1) // 2, (j + j1) // 2
                x, z = room.at(ci, cj)
                if p.chance(0.6) and p.fits(room, [(x, z)]):
                    cap = room.hh(ci) - G - 3
                    if p.n(x, z, 4, 82) < infect or p.chance(infect):
                        tree(p, x, z, p.R.choice(['snag', 'twin', 'umbrella']), cap=max(3, cap - 2))
                    else:
                        tree(p, x, z, 'snag', infected=0.0, cap=max(3, min(6, cap - 1)))
            elif mode == 0:
                for jj in range(j, j1 + 1):
                    for i in range(i0, i1 + 1):
                        x, z = room.at(i, jj)
                        if (i - i0) % 3 == 2 or not p.fits(room, [(x, z)]):
                            continue
                        sick = p.n(x, z, 4, 82) < infect
                        name = p.R.choice(['grow_bed', 'grow_bed', 'grow_bed', 'large_planter', None]) if not sick else p.R.choice(['grow_bed', 'infected_planter', 'brood_egg_small', None])
                        if name:
                            p.item(room, name, x, z, p.R.choice(HORIZ))
            else:
                for jj in range(j, j1 + 1):
                    for i in range(i0, i1 + 1):
                        x, z = room.at(i, jj)
                        if (jj - j) % 3 == 1 or (i - i0) % 4 == 3 or not p.fits(room, [(x, z)]):
                            continue
                        sick = p.n(x, z, 4, 82) < infect
                        facing = 'east' if room.at(0, 1)[1] != room.at(0, 0)[1] else 'south'
                        name = p.R.choice(['potting_bench', 'seed_trays', 'potting_bench', 'plant_pots', None]) if not sick else p.R.choice(['infected_potting_bench', 'infected_planter', 'seed_trays'])
                        if name:
                            p.item(room, name, x, z, facing if (i - i0) % 2 else OPP[facing])
        j = j1 + 2
        block += 1
    p.wall_run(room, ['soil_bags', None, 'hose_reel', 'watering_cans', None, 'wheelbarrow', 'plant_pots', None, 'chest', 'garden_tool_rack', None, 'large_planter', 'ibc_tank', None,
                      'wall_growth' if infect > 0.2 else None, 'wall_brood_eggs' if infect > 0.4 else None], rate=0.5)
    hang(p, room, ['irrigation_pipe'] * 3 + (['hanging_tendrils', 'hanging_brood_sac'] if infect > 0.3 else []) + (['hanging_brood_sac', 'ceiling_growth'] if infect > 0.6 else []), 0.5)
    cells = sorted(room.cells)
    for _ in range(int(len(cells) * eggs)):
        x, z = p.R.choice(cells)
        if p.fits(room, [(x, z)]):
            p.set(x, G, z, MASS)
            p.item(room, p.R.choice(['brood_egg_cluster', 'brood_egg', 'brood_egg_small', 'brood_egg_husks', 'infection_nodule', 'glowing_nodule']), x, z, p.R.choice(HORIZ))
    placed = 0
    for _ in range(200):
        if placed >= active:
            break
        x, z = p.R.choice(cells)
        if p.fits(room, [(x, z)]):
            p.set(x, G, z, MASS)
            p.item(room, 'active_brood_egg', x, z, p.R.choice(HORIZ))
            placed += 1
    for _ in range(int(len(cells) * 0.02)):
        x, z = p.R.choice(cells)
        if p.get(x, G + 1, z) is None and (x, z) not in p.no_furniture or (x, z) in room.clear and p.get(x, G + 1, z) is None:
            p.mod(p.R.choice(['broken_glass', 'broken_glass', 'dead_leaves', 'debris', 'scattered_papers']), x, G + 1, z, p.R.choice(HORIZ))


def infest(p, room, rate):
    cells = sorted(room.cells)
    for _ in range(int(len(cells) * rate * 0.12) + (1 if p.chance(rate) else 0)):
        x, z = p.R.choice(cells)
        if p.fits(room, [(x, z)]):
            p.item(room, p.R.choice(['infection_nodule', 'brood_egg_small', 'infected_sprouts', 'glowing_nodule', 'brood_egg_cluster', 'infected_roots']), x, z, p.R.choice(HORIZ))
    if p.chance(rate * 1.5):
        p.wall_run(room, ['wall_growth', None, None, 'wall_brood_eggs', None, None, None], rate=rate, limit=3)
    y = room.y + room.h - 1
    for x, z in cells:
        if p.get(x, y, z) is None and full(p.get(x, y + 1, z)) and p.chance(rate * 0.05):
            p.mod(p.R.choice(['ceiling_growth', 'hanging_tendrils', 'ceiling_growth', 'hanging_brood_sac']), x, y, z, p.R.choice(HORIZ))


def on_table(p, room, x, z, name):
    if p.get(x, room.y + 1, z) in (M + 'lab_bench', M + 'metal_table', M + 'wooden_table') and p.get(x, room.y + 2, z) is None:
        p.mod(name, x, room.y + 2, z, p.R.choice(HORIZ))


def fit(p, room):
    kind = room.kind
    x0, z0, x1, z1 = p.bounds(room)
    if kind == 'F':
        p.loot = LAB
        along_z = z1 - z0 > x1 - x0
        for k in range((z0 if along_z else x0) + 2, (z1 if along_z else x1) - 1, 4):
            for t in range((x0 if along_z else z0) + 2, (x1 if along_z else z1) - 1):
                x, z = (t, k) if along_z else (k, t)
                if (t % 5) and p.fits(room, [(x, z)]):
                    p.item(room, 'lab_bench', x, z, 'south' if along_z else 'east')
                    extra = p.R.choice(['microscope', 'specimen_jars', 'chemical_flasks', 'microscope', 'scattered_papers', None, None])
                    if extra:
                        p.mod(extra, x, room.y + 2, z, p.R.choice(HORIZ))
        p.wall_run(room, ['specimen_case', 'botany_board', None, 'filing_cabinet', 'seed_trays', None, 'specimen_tank_broken', 'kitchen_sink', 'chest', None, 'locker', 'botany_board',
                          'large_planter', None], rate=0.75, limit=14)
        p.lights(room)
        p.mess(room, papers=4, blood=2, bodies=1)
    elif kind == 'V':
        p.loot = STORAGE
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]) and p.chance(0.85):
                    p.item(room, p.R.choice(['store_shelf', 'store_shelf', 'seed_trays']), x, z, 'east')
        p.wall_run(room, ['soil_bags', 'specimen_jars', None, 'fridge', 'chest', 'supply_crate_green', None, 'plant_pots', 'soil_bags', None], rate=0.8, limit=10)
        p.lights(room, step=6)
        p.mess(room, papers=2, blood=1, bodies=0)
    elif kind == 'E':
        p.loot = LAB
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        for dx in (-1, 0, 1):
            if p.fits(room, [(cx + dx, cz)]):
                p.item(room, 'specimen_case', cx + dx, cz, 'south' if dx else 'north')
        p.wall_run(room, ['specimen_case', 'botany_board', 'large_planter', None, 'potting_bench', 'botany_board', None, 'plant_pots', 'armchair', None, 'bookshelf', 'chest',
                          'large_planter', None], rate=0.8, limit=16)
        for x, z in ((x0 + 2, z0 + 2), (x1 - 2, z1 - 2), (x1 - 2, z0 + 2), (x0 + 2, z1 - 2)):
            if p.fits(room, [(x, z)]) and p.chance(0.7):
                p.item(room, p.R.choice(['large_planter', 'plant_pots', 'grow_bed']), x, z, p.R.choice(HORIZ))
        p.lights(room)
        p.mess(room, papers=3, blood=1, bodies=1)
    elif kind == 'T':
        p.loot = STORAGE
        p.wall_run(room, ['garden_tool_rack', 'hose_reel', 'soil_bags', None, 'locker', 'wheelbarrow', 'generator', None, 'chest', 'watering_cans', 'ibc_tank', 'garden_tool_rack',
                          'oil_drum', None, 'soil_bags'], rate=0.85, limit=16)
        for x in range(x0 + 2, x1 - 1, 4):
            for z in range(z0 + 3, z1 - 2, 4):
                if p.fits(room, [(x, z)]) and p.chance(0.5):
                    p.item(room, p.R.choice(['wheelbarrow', 'soil_bags', 'supply_crate_green', 'plant_pots', 'large_planter']), x, z, p.R.choice(HORIZ))
        p.lights(room, step=6)
        p.mess(room, papers=1, blood=1, bodies=1)
    else:
        p.loot = QUARTERS if kind in 'kl' else p.base_loot
        furnish(p, room)
        if kind in 'ol':
            p.wall_run(room, ['large_planter', None, None, None, 'plant_pots', None, None, None, None], rate=0.5, limit=3)
    infest(p, room, p.infect)


Q.fit_out = fit


def hut(p, x0, z0, w, d, door, kind, wall='spruce_planks', loot=STORAGE, h=4, roof='dark_oak_slab'):
    grid = shell(w, d, kind)
    grid.put('D', door)
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.land.add((x, z))
            p.indoor.add((x, z))
            p.set(x, G - 1, z, 'dirt')
            p.set(x, G, z, 'spruce_planks')
    rooms = p.storey(G, h, x0, z0, grid, wall=wall, floor='spruce_planks', door='spruce_door')
    for x in range(x0 - 1, x0 + w + 1):
        for z in range(z0 - 1, z0 + d + 1):
            inner = x0 <= x < x0 + w and z0 <= z < z0 + d
            if inner:
                p.set(x, G + h, z, 'spruce_planks' if p.n(x, z, 3, 91) < 0.86 else MEMBRANE)
            elif p.inside(x, z) and (x, z) in p.land:
                p.slab(x, G + h, z, roof)
    for c in range(2, w - 2, 3):
        for z in (z0, z0 + d - 1):
            if grid.rows[z - z0][c] == '#':
                p.set(x0 + c, G + 2, z, 'glass_pane')
    for r in range(2, d - 2, 3):
        for x in (x0, x0 + w - 1):
            if grid.rows[r][x - x0] == '#':
                p.set(x, G + 2, z0 + r, 'glass_pane')
    p.base_loot = loot
    for room in rooms:
        fit(p, room)
    return rooms


def creep(p, rate=0.02):
    for (x, y, z), (name, _) in list(p.blocks.items()):
        if name in ('bricks', 'stone_bricks', 'white_terracotta', 'sandstone', 'smooth_sandstone', 'cut_sandstone', 'smooth_stone', 'spruce_planks', 'light_gray_concrete') \
                and y > G and (x, y, z) not in p.keep:
            lv = p.lv(x, z)
            if p.n(x * 2 + y, z * 2 - y, 6, 95) < (lv - 0.3) * 0.5 and p.n(x + y, z, 2, 96) < 0.75:
                p.set(x, y, z, MEMBRANE if p.chance(0.5) else MASS)


def arena(v=0):
    p = Biome('arena', 11100 + v)
    p.no_trees = set()
    W, D = p.size[0], p.size[2]
    cx, cz = W // 2, D // 2
    x0, z0, w, d = 18, 15, 35, 41
    for y in range(G - 2):
        p.set(cx, y, cz, 'stone')
    p.trail([(cx, D - 1), (cx, z0 + d)], 5)
    p.trail([(cx, 0), (cx, z0)], 3)
    p.trail([(0, cz), (x0, cz)], 3)
    p.trail([(W - 1, cz), (x0 + w, cz)], 3)
    for x in range(x0 - 3, x0 + w + 3):
        for z in range(z0 - 3, z0 + d + 3):
            p.no_trees.add((x, z))
    room = greenhouse(p, x0, z0, w, d, roof='barrel', eave=6, decay=0.16, infect=0.75, doors=('south', 'north', 'east', 'west'), kind='B', floor='walk')
    for x, z in room.cells:
        n = p.n(x, z, 5, 21)
        m = p.n(x, z, 2, 22)
        p.set(x, G, z, GLOWMASS if m > 0.9 and n > 0.5 else MASS if n < 0.55 else MEMBRANE if n < 0.68 else SOIL if m < 0.6 else ICONCRETE)
    keep_clear = {(x, z) for x in range(cx - 4, cx + 5) for z in range(cz - 4, cz + 5)}
    room.clear |= keep_clear & room.cells
    p.no_furniture |= keep_clear
    top = room.hh(int(room.s))
    for px, pz in ((x0 + 8, z0 + 9), (x0 + w - 10, z0 + 9), (x0 + 8, z0 + d - 11), (x0 + w - 10, z0 + d - 11)):
        for dx in (0, 1):
            for dz in (0, 1):
                x, z = px + dx, pz + dz
                i = x - x0
                for y in range(G + 1, room.hh(i)):
                    p.set(x, y, z, GLOWMASS if p.n(x + y, z, 2, 23) > 0.86 else MASS if p.n(x, y + z, 3, 24) < 0.7 else MEMBRANE)
                    p.keep.add((x, y, z))
                p.no_furniture.add((x, z))
        for dx in range(-1, 3):
            for dz in range(-1, 3):
                x, z = px + dx, pz + dz
                if (dx in (-1, 2) or dz in (-1, 2)) and (x, z) in room.cells:
                    p.no_furniture.add((x, z))
                    if p.chance(0.55) and not (dx in (-1, 2) and dz in (-1, 2)):
                        p.set(x, G + 1, z, MASS if p.chance(0.6) else MEMBRANE)
                        p.keep.add((x, G + 1, z))
                        if p.chance(0.4):
                            p.mod(p.R.choice(['glowing_nodule', 'brood_egg_small', 'infection_nodule']), x, G + 2, z, p.R.choice(HORIZ))
                    hi = room.hh(x - x0) - 1
                    if p.chance(0.5) and p.get(x, hi, z) is None and p.get(x, hi + 1, z) is not None:
                        p.set(x, hi, z, MEMBRANE)
    for i0, i1 in ((2, 6), (w - 7, w - 3)):
        for j0 in (3, 16, 29):
            for i in range(i0, i1 + 1):
                for j in range(j0, j0 + 9):
                    x, z = room.at(i, j)
                    if (x, z) in room.cells and (x, z) not in room.clear and (x, z) not in p.no_furniture:
                        edge = i in (i0, i1) or j in (j0, j0 + 8)
                        p.set(x, G, z, ('mud_bricks' if p.n(x, z, 2, 25) < 0.6 else MASS) if edge else (SOIL if p.chance(0.5) else MASS))
    spots = [(x0 + 2, z0 + 2), (x0 + w - 3, z0 + 2), (x0 + 2, z0 + d - 3), (x0 + w - 3, z0 + d - 3), (x0 + 2, z0 + 12), (x0 + w - 3, z0 + 28)]
    for x, z in spots:
        if p.fits(room, [(x, z)]) and p.get(x, G + 2, z) is None:
            p.item(room, 'large_brood_egg', x, z, p.R.choice(HORIZ))
            p.keep.add((x, G + 2, z))
    ring = [(x, z, f) for x, z, f in p.ring(room)]
    p.R.shuffle(ring)
    placed = {'active': 0, 'eggs': 0, 'old': 0}
    for x, z, f in ring:
        if not p.fits(room, [(x, z)]):
            continue
        if placed['active'] < 4 and p.chance(0.2):
            p.item(room, 'active_brood_egg', x, z, f)
            placed['active'] += 1
        elif placed['eggs'] < 26 and p.chance(0.4):
            p.item(room, p.R.choice(['brood_egg_cluster', 'brood_egg_cluster', 'brood_egg', 'brood_egg_small', 'brood_egg_husks', 'glowing_nodule', 'wall_brood_eggs', 'wall_growth',
                                     'wall_growth']), x, z, f)
            placed['eggs'] += 1
        elif placed['old'] < 9 and p.chance(0.25):
            p.item(room, p.R.choice(['infected_potting_bench', 'infected_planter', 'grow_bed', 'seed_trays', 'hose_reel', 'soil_bags', 'wheelbarrow']), x, z, f)
            placed['old'] += 1
    for x, z, f in ring:
        if p.fits(room, [(x, z)]) and z < z0 + 4:
            p.loot = RARE
            p.item(room, 'chest', x, z, f)
            break
    cells = sorted(c for c in room.cells if c not in room.clear)
    for _ in range(26):
        x, z = p.R.choice(cells)
        if p.fits(room, [(x, z)]) and min(abs(x - x0), abs(x - x0 - w + 1)) < 9:
            p.item(room, p.R.choice(['infection_nodule', 'infected_sprouts', 'brood_egg_small', 'infected_roots', 'spore_stalk', 'brood_egg_husks', 'infected_bush']), x, z,
                   p.R.choice(HORIZ))
    hang(p, room, ['hanging_brood_sac', 'hanging_brood_sac', 'hanging_tendrils', 'ceiling_growth', 'irrigation_pipe'], 0.4)
    for x, z in sorted(room.cells):
        if (x, z) in room.clear and p.get(x, G + 1, z) is None and p.chance(0.03):
            p.mod(p.R.choice(['broken_glass', 'blood_pool', 'debris', 'dead_leaves']), x, G + 1, z, p.R.choice(HORIZ))
    for x, z in ((6, 8), (60, 9), (8, 58), (62, 60), (30, 5), (44, 64), (8, 28), (63, 40)):
        spire(p, x, z, p.R.randint(5, 10), thick=True)
    for x, z in ((12, 14), (57, 16), (13, 50), (58, 54), (26, 9), (45, 60), (10, 40), (61, 28)):
        grove(p, x, z, 2, 0.07)
    wild(p, trees=1.0, eggs=0.9, active=0.02)
    p.jigs = [(cx, G + 1, 0, 'north', 'lab', 'lab'), (cx, G + 1, D - 1, 'south', 'gate', 'gate'), (0, G + 1, cz, 'west', 'glass_w', 'glass_w'),
              (W - 1, G + 1, cz, 'east', 'glass_e', 'glass_e')]
    p.wrap((cx, G + 1, D - 2))
    return p


def glass_e(v=0):
    p = Biome('glass_e', 11200 + v, v=v)
    p.no_trees = set()
    W, D = p.size[0], p.size[2]
    p.trail([(0, 35), (W - 6, 35)], 3)
    p.trail([(33, 4), (33, 66)], 3)
    for x in range(2, 66):
        for z in range(3, 68):
            p.no_trees.add((x, z))
    a = greenhouse(p, 5, 6, 25, 26, roof='gable', eave=5, decay=0.06, infect=0.12, doors=('south', 'east'), kind='g')
    b = greenhouse(p, 5, 40, 25, 27, roof='barrel', eave=5, decay=0.14, infect=0.5, doors=('north', 'east'), kind='g', collapse=(15, 22) if v == 0 else (4, 10))
    c = greenhouse(p, 38, 13, 27, 45, roof='barrel', eave=7, decay=0.08, infect=0.28, doors=('west', 'south', 'north'), kind='g')
    plant_house(p, a, 'nursery', infect=0.12, eggs=0.004, active=0)
    plant_house(p, b, 'wild', infect=0.55, eggs=0.03, active=2)
    plant_house(p, c, 'palm', infect=0.3, eggs=0.012, active=1)
    p.mount('sign_greenhouse', 36, G + 4, 36, 'west')
    for x, z in ((32, 8), (32, 14), (34, 44), (34, 52), (32, 60)):
        p.prop(p.R.choice(['ibc_tank', 'grow_bed', 'soil_bags', 'wheelbarrow', 'large_planter']), x, z)
    for x in range(40, 64, 3):
        for z in (62, 65):
            p.prop(p.R.choice(['grow_bed', 'grow_bed', 'plant_labels', 'infected_planter', 'large_planter']), x, z) if p.chance(0.8) else None
    for x, z in ((35, 38), (31, 38), (35, 30)):
        p.prop('wooden_bench', x, z, 'south')
    wild(p, trees=0.8, eggs=0.6, active=0.04)
    creep(p)
    p.jigs = [(0, G + 1, 35, 'west', 'glass_e', None)]
    p.wrap((1, G + 1, 35))
    return p


def lab(v=0):
    p = Biome('lab', 11300 + v, v=v)
    p.no_trees = set()
    p.infect = 0.3
    W, D = p.size[0], p.size[2]
    bx, bz = 13, 8
    lo = shell(44, 28)
    lo.fill(1, 11, 42, 13, 'c').h(10, 0, 43).h(14, 0, 43)
    lo.fill(1, 1, 14, 9, 'F').v(15, 0, 10).fill(16, 1, 27, 9, 'V').v(28, 0, 10).fill(29, 1, 42, 9, 'E').put('D', (7, 10), (21, 10), (35, 10))
    lo.fill(1, 15, 14, 26, 'T').v(15, 14, 27).fill(16, 15, 28, 26, 'l').v(29, 14, 27)
    lo.fill(30, 15, 36, 18, 'c').v(37, 14, 19).h(19, 29, 43).fill(38, 15, 42, 18, 't').fill(30, 20, 42, 26, 'k')
    lo.put('D', (7, 14), (34, 19), (37, 16), (0, 12), (43, 12), (0, 21)).put('O', (21, 14), (22, 14), (32, 14), (33, 14), (21, 27), (22, 27), (23, 27))
    up = shell(44, 28)
    up.fill(1, 11, 42, 13, 'c').h(10, 0, 43).h(14, 0, 43)
    north = ('o', 'F', 'm') if v == 0 else ('F', 'm', 'o')
    up.fill(1, 1, 14, 9, north[0]).v(15, 0, 10).fill(16, 1, 27, 9, north[1]).v(28, 0, 10).fill(29, 1, 42, 9, north[2]).put('D', (7, 10), (21, 10), (35, 10))
    up.fill(1, 15, 14, 26, 'E').v(15, 14, 27).fill(16, 15, 28, 26, 'L').v(29, 14, 27)
    up.fill(30, 15, 36, 18, 'c').v(37, 14, 19).h(19, 29, 43).fill(38, 15, 42, 18, 's').fill(30, 20, 42, 26, 'V')
    up.put('D', (7, 14), (22, 14), (40, 14), (29, 23)).put('O', (30, 14), (31, 14))
    for c in range(32, 37):
        for r in range(15, 19):
            up.put('_', (c, r))
    for x in range(bx, bx + 44):
        for z in range(bz, bz + 28):
            p.land.add((x, z))
            p.indoor.add((x, z))
    rooms, top = Q.building(p, bx, bz, [lo, up], 6, 'bricks', 'smooth_sandstone', floor='spruce_planks', inner='white_terracotta', stair=(30, 15, 2, 7), loot=LAB, solid='Vst',
                            floors={'c': 'polished_andesite', 'F': 'smooth_stone', 'V': 'smooth_stone', 'T': 'gray_concrete', 't': 'white_concrete', 'k': 'polished_andesite'})
    for x in range(bx + 4, bx + 40, 9):
        p.mod('ac_unit', x, top + 1, bz + 6, 'south')
    for x in range(bx + 18, bx + 27):
        for z in range(bz + 17, bz + 25):
            edge = x in (bx + 18, bx + 26) or z in (bz + 17, bz + 24) or x == bx + 22
            p.set(x, top, z, FRAME if edge else GLASS)
    p.mount('sign_botanical', bx + 22, G + 5, bz + 28, 'south')
    p.mount('sign_plant_lab', bx - 1, G + 4, bz + 5, 'west')
    p.trail([(35, D - 1), (35, bz + 28)], 5)
    p.trail([(4, 44), (66, 44)], 3)
    p.trail([(4, 44), (4, 20), (bx - 1, 20)], 3)
    p.trail([(66, 44), (66, 20), (bx + 44, 20)], 3)
    p.trail([(0, 20), (4, 20)], 3)
    p.trail([(66, 20), (W - 1, 20)], 3)
    for x in range(6, 66):
        for z in range(bz + 28, 68):
            p.no_trees.add((x, z))
    small = greenhouse(p, 46, 48, 19, 15, roof='gable', eave=4, decay=0.1, infect=0.2, doors=('west',), kind='g', along='x')
    plant_house(p, small, 'nursery', infect=0.2, eggs=0.006, active=1)
    for gx0, gz0 in ((8, 47), (8, 56), (20, 47), (20, 56)):
        for x in range(gx0, gx0 + 9):
            for z in range(gz0, gz0 + 6):
                edge = x in (gx0, gx0 + 8) or z in (gz0, gz0 + 5)
                if (x, z) not in p.land:
                    continue
                if edge:
                    p.set(x, G, z, 'mud_bricks')
                else:
                    sick = p.n(x, z, 4, 13) < 0.4
                    p.set(x, G, z, SOIL if sick else 'podzol')
                    if p.chance(0.55):
                        if sick:
                            p.prop(p.R.choice(['infected_bush', 'infected_sprouts', 'spore_stalk', 'brood_egg_small', 'infection_nodule']), x, z)
                        elif p.chance(0.3):
                            p.prop('plant_labels', x, z)
                        else:
                            p.set(x, G + 1, z, p.R.choice(['fern', 'dead_bush', 'short_grass', 'dead_bush']))
    for x, z, f in ((31, 47, 'south'), (39, 47, 'south'), (31, 60, 'north'), (39, 60, 'north'), (6, 53, 'east')):
        p.prop('wooden_bench', x, z, f)
    for x, z in ((33, 54), (37, 54)):
        tree(p, x, z, 'umbrella')
    for x, z in ((30, 40), (40, 40), (10, 40), (60, 40)):
        p.prop(p.R.choice(['large_planter', 'infected_planter']), x, z)
    for x, z in ((6, 12), (8, 30), (62, 10), (63, 30)):
        p.prop(p.R.choice(['ibc_tank', 'soil_bags', 'wheelbarrow', 'oil_drum', 'trash_bin']), x, z)
    p.park('hatchback_overgrown', 62, 36, 'north')
    wild(p, trees=0.9, eggs=0.5, active=0.04)
    creep(p)
    vines(p, 0.01, walls={'bricks', 'smooth_sandstone'}, longest=7)
    p.jigs = [(35, G + 1, D - 1, 'south', 'lab', None), (0, G + 1, 20, 'west', 'forest_nw', 'forest_nw'), (W - 1, G + 1, 20, 'east', 'forest_ne', 'forest_ne')]
    p.wrap((35, G + 1, D - 2))
    return p


def forest_sw(v=0):
    p = Biome('forest_sw', 11400 + v, v=v)
    p.no_trees = set()
    p.infect = 0.25
    W, D = p.size[0], p.size[2]
    p.trail([(W - 1, 20), (52, 18), (40, 28), (30, 30)], 3, 'trail')
    p.trail([(52, 16), (58, 0)], 3, 'trail')
    hx, hz = (22, 24) if v == 0 else (36, 6)
    for x in range(hx - 2, hx + 13):
        for z in range(hz - 2, hz + 11):
            p.no_trees.add((x, z))
    hut(p, hx, hz, 11, 8, (10, 4), 'T')
    p.prop('wheelbarrow', hx + 12, hz + 6, 'east')
    p.prop('soil_bags', hx + 12, hz + 2)
    p.prop('grow_bed', hx + 3, hz + 9)
    p.prop('grow_bed', hx + 5, hz + 9)
    for x in range(44, 54):
        for z in range(30, 39):
            if (x - 48.5) ** 2 + (z - 34) ** 2 < 17 and (x, z) in p.land:
                p.set(x, G, z, 'gravel' if p.n(x, z, 2, 14) < 0.7 else 'coarse_dirt')
                p.set(x, G - 1, z, 'dirt')
                p.no_trees.add((x, z))
    for x, z, f in ((45, 34, 'east'), (52, 34, 'west'), (48, 31, 'south')):
        p.prop('wooden_bench', x, z, f)
    p.prop('trash_bin', 51, 31)
    p.prop('corpse_skeleton', 48, 35)
    grove(p, 60, 30, 3, 0.12)
    grove(p, 36, 46, 2, 0.1)
    spire(p, 62, 27, 6, thick=True)
    wild(p, trees=1.15, eggs=0.9, active=0.04)
    creep(p, 0.02)
    p.jigs = [(W - 1, G + 1, 20, 'east', 'forest_sw', None)]
    p.wrap((W - 2, G + 1, 21))
    return p


def shelter(p, x0, z0, w, d, post='spruce_fence', roof='spruce_slab', h=4):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            if (x, z) not in p.land:
                continue
            p.indoor.add((x, z))
            corner = x in (x0, x0 + w - 1) and z in (z0, z0 + d - 1) or x in (x0, x0 + w - 1) and (z - z0) % 4 == 0
            p.set(x, G, z, 'gravel' if p.n(x, z, 2, 41) < 0.7 else 'coarse_dirt')
            p.set(x, G - 1, z, 'dirt')
            if corner:
                for y in range(1, h):
                    p.set(x, G + y, z, post)
                p.no_furniture.add((x, z))
            if p.n(x, z, 3, 42) < 0.85:
                p.slab(x, G + h, z, roof)


def plots(p, x0, z0, cols, rows, fence='oak_fence'):
    for c in range(cols):
        for r in range(rows):
            gx, gz = x0 + c * 9, z0 + r * 8
            for x in range(gx, gx + 7):
                for z in range(gz, gz + 6):
                    if (x, z) not in p.land:
                        continue
                    p.no_trees.add((x, z))
                    edge = x in (gx, gx + 6) or z in (gz, gz + 5)
                    if edge:
                        if p.chance(0.6) and not (z == gz + 5 and x == gx + 3) and p.open(x, z):
                            p.set(x, G + 1, z, fence)
                            p.keep.add((x, G + 1, z))
                            p.no_furniture.add((x, z))
                        continue
                    sick = p.n(x, z, 4, 43) < 0.35 + (p.lv(x, z) - 0.2)
                    p.set(x, G, z, SOIL if sick else 'podzol' if p.chance(0.5) else 'rooted_dirt')
                    kind = (c + r) % 3
                    if not p.chance(0.6):
                        continue
                    if sick:
                        p.prop(p.R.choice(['infected_bush', 'infected_sprouts', 'spore_stalk', 'infected_planter', 'brood_egg_small']), x, z)
                    elif kind == 0:
                        p.prop(p.R.choice(['grow_bed', 'grow_bed', 'plant_labels']), x, z)
                    elif kind == 1:
                        p.prop(p.R.choice(['large_planter', 'plant_pots', 'plant_labels', 'seed_trays']), x, z)
                    else:
                        p.set(x, G + 1, z, p.R.choice(['fern', 'dead_bush', 'short_grass', 'dead_bush']))


def forest_nw(v=0):
    p = Biome('forest_nw', 11500 + v, v=v)
    p.no_trees = set()
    p.infect = 0.5
    W, D = p.size[0], p.size[2]
    p.trail([(W - 1, 20), (56, 24), (48, 40), (44, 50)], 3, 'trail')
    gx, gz = (38, 46) if v == 0 else (44, 40)
    for x in range(gx - 2, gx + 13):
        for z in range(gz - 2, gz + 17):
            p.no_trees.add((x, z))
    ruin = greenhouse(p, gx, gz, 11, 15, roof='gable', eave=4, decay=0.4, infect=0.7, doors=('north',), kind='g', collapse=(5, 10))
    plant_house(p, ruin, 'wild', infect=0.7, eggs=0.05, active=1)
    for x, z in ((58, 52), (62, 40), (52, 62)):
        spire(p, x, z, p.R.randint(5, 9), thick=True)
    grove(p, 58, 46, 3, 0.1)
    grove(p, 50, 30, 2, 0.08)
    for x, z in ((30, 56), (26, 40)):
        tree(p, x, z, 'fallen')
    wild(p, trees=1.2, eggs=1.0, active=0.03)
    creep(p)
    p.jigs = [(W - 1, G + 1, 20, 'east', 'forest_nw', None)]
    p.wrap((W - 2, G + 1, 21))
    return p


def forest_ne(v=0):
    p = Biome('forest_ne', 11600 + v, v=v)
    p.no_trees = set()
    p.infect = 0.3
    W, D = p.size[0], p.size[2]
    p.trail([(0, 20), (14, 22), (22, 36), (20, 52)], 3, 'trail')
    sx, sz = (10, 30) if v == 0 else (8, 40)
    for x in range(sx - 2, sx + 15):
        for z in range(sz - 2, sz + 11):
            p.no_trees.add((x, z))
    shelter(p, sx, sz, 13, 9)
    p.park('offroad_tan' if v == 0 else 'hatchback_stripped', sx + 3, sz + 2, 'south')
    for x, z, name in ((sx + 7, sz + 2, 'soil_bags'), (sx + 8, sz + 2, 'soil_bags'), (sx + 10, sz + 3, 'ibc_tank'), (sx + 10, sz + 6, 'wheelbarrow'), (sx + 7, sz + 6, 'supply_crate_green'),
                       (sx + 8, sz + 6, 'oil_drum'), (sx + 11, sz + 1, 'hose_reel')):
        p.prop(name, x, z)
    hx, hz = (24, 54) if v == 0 else (4, 26)
    for x in range(hx - 2, hx + 10):
        for z in range(hz - 2, hz + 9):
            p.no_trees.add((x, z))
    hut(p, hx, hz, 8, 7, (0, 3), 'E', wall='stripped_spruce_wood', loot=LAB)
    grove(p, 12, 58, 3, 0.1)
    spire(p, 8, 62, 7, thick=True)
    for x, z in ((34, 44), (16, 12)):
        tree(p, x, z, 'fallen')
    wild(p, trees=1.1, eggs=0.8, active=0.03)
    creep(p)
    p.jigs = [(0, G + 1, 20, 'west', 'forest_ne', None)]
    p.wrap((1, G + 1, 21))
    return p


def forest_se(v=0):
    p = Biome('forest_se', 11700 + v, v=v)
    p.no_trees = set()
    p.infect = 0.25
    W, D = p.size[0], p.size[2]
    p.trail([(0, 20), (12, 18), (24, 22), (30, 34)], 3, 'trail')
    plots(p, 6, 26, 3 if v == 0 else 2, 2)
    hx, hz = (36, 12) if v == 0 else (28, 4)
    for x in range(hx - 2, hx + 10):
        for z in range(hz - 2, hz + 9):
            p.no_trees.add((x, z))
    hut(p, hx, hz, 8, 7, (0, 3), 'T', wall='spruce_planks')
    for x in range(14, 22):
        for z in range(6, 13):
            p.no_trees.add((x, z))
    if p.prop('wooden_table', 17, 9):
        p.prop('wooden_bench', 17, 8, 'south')
        p.prop('wooden_bench', 17, 10, 'north')
    p.prop('backpack', 19, 9)
    p.prop('corpse_bitten', 15, 11)
    grove(p, 10, 8, 2, 0.1)
    grove(p, 6, 50, 2, 0.08)
    wild(p, trees=1.1, eggs=0.7, active=0.03)
    creep(p)
    p.jigs = [(0, G + 1, 20, 'west', 'forest_se', None)]
    p.wrap((1, G + 1, 21))
    return p


def glass_w(v=0):
    p = Biome('glass_w', 11800 + v, v=v)
    p.no_trees = set()
    W, D = p.size[0], p.size[2]
    p.trail([(W - 1, 35), (8, 35)], 3)
    p.trail([(36, 6), (36, 64)], 3)
    for x in range(6, W):
        for z in range(4, 68):
            p.no_trees.add((x, z))
    long = greenhouse(p, 42, 4, 21, 27, roof='gable', eave=6, decay=0.1, infect=0.4, doors=('south', 'west'), kind='g')
    south = greenhouse(p, 42, 40, 21, 27, roof='barrel', eave=5, decay=0.05, infect=0.22, doors=('north', 'west'), kind='g')
    plant_house(p, long, 'palm', infect=0.45, eggs=0.02, active=1)
    plant_house(p, south, 'nursery', infect=0.2, eggs=0.006, active=1)
    states = [(0.05, 0.1, None), (0.3, 0.45, (3, 8)), (0.12, 0.85, None)]
    if v:
        states = states[::-1]
    for k, (decay, infect, fall) in enumerate(states):
        z0 = 5 + k * 21 + (9 if k else 0)
        if k == 1:
            z0 = 39
        if k == 2:
            z0 = 54
        small = greenhouse(p, 12, z0 if k else 8, 19, 11, roof='gable' if k % 2 == 0 else 'barrel', eave=4, decay=decay, infect=infect, doors=('east',), kind='g', along='x', collapse=fall)
        plant_house(p, small, ('nursery', 'wild', 'wild')[k if not v else 2 - k], infect=infect, eggs=0.01 + infect * 0.04, active=1 if infect > 0.4 else 0)
    p.mount('sign_greenhouse', 41, G + 4, 16, 'west')
    for x in range(14, 30, 3):
        for z in (22, 26, 30):
            if p.chance(0.75):
                p.prop(p.R.choice(['ibc_tank', 'ibc_tank', 'grow_bed', 'soil_bags', 'large_planter', 'infected_planter', 'oil_drum', 'wheelbarrow']), x, z)
    for x, z, f in ((34, 33, 'south'), (38, 37, 'north')):
        p.prop('wooden_bench', x, z, f)
    wild(p, trees=0.8, eggs=0.6, active=0.03)
    creep(p)
    p.jigs = [(W - 1, G + 1, 35, 'east', 'glass_w', None)]
    p.wrap((W - 2, G + 1, 36))
    return p


def gate(v=0):
    p = Biome('gate', 11900 + v, v=v)
    p.no_trees = set()
    p.infect = 0.15
    W, D = p.size[0], p.size[2]
    for x in range(32, 39):
        for z in range(30, D):
            if (x, z) in p.land:
                n = p.n(x, z, 4, 51)
                p.set(x, G, z, 'coarse_dirt' if n > 0.88 else 'gravel' if n > 0.8 else 'cyan_terracotta' if p.n(x, z, 1.5, 52) > 0.7 else 'gray_concrete')
                p.no_trees.add((x, z))
    p.trail([(35, 0), (35, 30)], 5)
    p.trail([(0, 20), (33, 20)], 3)
    p.trail([(37, 20), (W - 1, 20)], 3)
    for x in range(8, 64):
        for z in range(24, 58):
            p.no_trees.add((x, z))
    for x in range(42, 62):
        for z in range(34, 52):
            if (x, z) in p.land:
                p.pave(x, z, 'slab')
    cars = ['sedan_blue', 'hatchback_overgrown', 'sedan_crashed', 'suv_black', 'hatchback_stripped', 'taxi']
    p.R.shuffle(cars)
    for k, x in enumerate(range(44, 60, 4)):
        if p.chance(0.75):
            p.park(cars[k], x, 36, 'south')
        if p.chance(0.5):
            p.park(cars[(k + 3) % 6], x, 46, 'north')
    for side, x0 in (('w', 26), ('e', 39)):
        for x in range(x0, x0 + 6):
            p.found(x, 30)
            p.land.add((x, 30))
            top = 5 if x in (x0, x0 + 5) else 4
            for y in range(1, top + 1):
                p.set(x, G + y, 30, 'bricks' if y < top else 'smooth_sandstone')
            p.no_furniture.add((x, 30))
    p.mount('sign_botanical', 28, G + 3, 31, 'south')
    for x in list(range(8, 26)) + list(range(45, 64)):
        if (x, 30) in p.land and p.n(x, 30, 3, 53) < 0.7 and p.open(x, 30):
            p.set(x, G + 1, 30, 'stone_brick_wall')
            p.keep.add((x, G + 1, 30))
            p.no_furniture.add((x, 30))
    hx, hz = (16, 34) if v == 0 else (14, 40)
    grid = shell(13, 9, 'o')
    grid.v(8, 0, 8).fill(9, 1, 11, 7, 'T').put('D', (12, 4), (8, 5))
    for x in range(hx, hx + 13):
        for z in range(hz, hz + 9):
            p.land.add((x, z))
            p.indoor.add((x, z))
    Q.building(p, hx, hz, [grid], 5, 'bricks', 'smooth_sandstone', floor='spruce_planks', inner='white_terracotta', loot=QUARTERS, solid='T')
    p.big('bus_stop', 28, 44, 'east', [(-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]) if v == 0 else None
    for x, z in ((30, 34), (40, 56), (30, 60), (40, 40)):
        p.prop(p.R.choice(['trash_bin', 'large_planter', 'infected_planter', 'traffic_cone', 'suitcase']), x, z)
    for x, z in ((34, 58), (36, 48), (33, 40)):
        p.prop(p.R.choice(['corpse_bitten', 'blood_pool', 'backpack', 'debris']), x, z)
    for x, z in ((10, 12), (58, 10)):
        grove(p, x, z, 2, 0.08)
    wild(p, trees=1.0, eggs=0.6, active=0.03)
    creep(p)
    vines(p, 0.01, walls={'bricks', 'smooth_sandstone'}, longest=6)
    p.jigs = [(35, G + 1, 0, 'north', 'gate', None), (0, G + 1, 20, 'west', 'forest_sw', 'forest_sw'), (W - 1, G + 1, 20, 'east', 'forest_se', 'forest_se')]
    p.wrap((35, G + 1, 1))
    return p


VARIANTS = 2
PIECES = {'arena': arena, 'glass_e': glass_e, 'lab': lab, 'forest_sw': forest_sw, 'forest_nw': forest_nw, 'forest_ne': forest_ne, 'forest_se': forest_se, 'glass_w': glass_w,
          'gate': gate}
SINGLE = {'arena'}
POPULATION = {'min': 30, 'max': 44, 'active_cap': 20, 'specials': 1.3, 'respawn_days': 5.0}


def render(p, name, yaw=145, pitch=40, scale=10, cut=None, size=(1700, 1250)):
    os.makedirs(PREV, exist_ok=True)
    s = Struct(*p.size)
    s.blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw') and k[1] >= G and (cut is None or k[1] <= cut)}
    s.render(os.path.join(PREV, name + '.png'), yaw=yaw, pitch=pitch, scale=scale, size=size)


def assemble():
    import shutil
    base = os.path.join(DATA, 'worldgen/template_pool/hatchery')
    shutil.rmtree(base, ignore_errors=True)
    shutil.rmtree(os.path.join(DATA, 'structure/hatchery'), ignore_errors=True)
    old = os.path.join(DATA, 'structure/hatchery.nbt')
    if os.path.exists(old):
        os.remove(old)
    os.makedirs(base, exist_ok=True)
    built = {}
    for key, fn in PIECES.items():
        names = []
        for v in range(1 if key in SINGLE else VARIANTS):
            piece = fn(v)
            built.setdefault(key, []).append(piece)
            names.append(piece.path)
        pool = 'start' if key == 'arena' else key
        json.dump({'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': NS + n,
                   'processors': 'minecraft:empty', 'projection': 'rigid'}} for n in names]}, open(os.path.join(base, pool + '.json'), 'w'), indent=2)
    path = os.path.join(DATA, 'worldgen/structure/hatchery.json')
    s = json.load(open(path))
    s.update({'terrain_adaptation': 'none', 'start_pool': NS + 'hatchery/start', 'size': 3, 'max_distance_from_center': 112, 'max_slope': 8, 'floor_offset': 1 - G})
    s['distribution'].update({'extent': 113, 'surface_extent': 100, 'terrain': 'rolling'})
    s['population'] = POPULATION
    json.dump(s, open(path, 'w'), indent=2)
    for v in range(VARIANTS):
        whole = Struct(SIZE, 50, SIZE)
        for key, (ox, oz) in OFFSETS.items():
            piece = built[key][min(v, len(built[key]) - 1)]
            for (x, y, z), b in piece.blocks.items():
                if b[0] not in ('air', 'jigsaw') and y >= G:
                    whole.blocks[(x + ox, y - G, z + oz)] = b
        os.makedirs(PREV, exist_ok=True)
        whole.render(os.path.join(PREV, 'hatch_whole_%d.png' % v), yaw=145, pitch=42, scale=5, size=(1900, 1400))
    land = set()
    for key, pieces in built.items():
        ox, oz = OFFSETS[key]
        for piece in pieces:
            land |= {(x + ox, z + oz) for x, z in piece.land}
    reach, pad = 27, 28
    dist = {c: 0 for c in land}
    edge = list(land)
    for d in range(1, reach + 1):
        nxt = []
        for x, z in edge:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    c = (x + dx, z + dz)
                    if c not in dist:
                        dist[c] = d
                        nxt.append(c)
        edge = nxt
    rows = [''.join(chr(48 + min(reach, dist.get((x, z), reach))) for x in range(-pad, SIZE + pad)) for z in range(-pad, SIZE + pad)]
    java = os.path.join(DATA, '..', '..', '..', 'src/com/eygarxion/deadmeridian/world/structure/HatcheryMask.java')
    with open(java, 'w') as f:
        f.write('package com.eygarxion.deadmeridian.world.structure;\n\npublic final class HatcheryMask {\n    public static final int CENTER = %d;\n    public static final int REACH = %d;\n    private static final int PAD = %d;\n'
                '    private static final String[] ROWS = {\n%s\n    };\n\n    private HatcheryMask() {\n    }\n\n    public static int distance(int x, int z) {\n'
                '        int row = z + PAD;\n        int column = x + PAD;\n        if (row < 0 || row >= ROWS.length || column < 0 || column >= ROWS[row].length()) {\n'
                '            return Integer.MAX_VALUE;\n        }\n        int d = ROWS[row].charAt(column) - \'0\';\n        return d >= REACH ? Integer.MAX_VALUE : d;\n    }\n}\n'
                % (MID, reach, pad, ',\n'.join('            "%s"' % r for r in rows)))
    print('active eggs per variant:', [sum(built[k][min(v, len(built[k]) - 1)].active for k in built) for v in range(VARIANTS)])
    return built


if __name__ == '__main__':
    if sys.argv[1:2] == ['piece']:
        piece = PIECES[sys.argv[2]](int(sys.argv[3]) if len(sys.argv) > 3 else 0)
        render(piece, 'hatch_' + sys.argv[2])
    else:
        assemble()
