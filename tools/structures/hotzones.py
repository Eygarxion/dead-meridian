import json
import math
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
import research as R
from gas_station import noise2
from kit import HORIZ, STEP, OPP, DATA, PREV, worldgen, loot, footprint
from lib import Struct
from research import P

HUB = 35
SW, SD = 60, 25
JX = SW - HUB + HUB // 2
CORNER = SW - HUB
FACINGS = ['north', 'east', 'south', 'west']

RUST = ['brown_terracotta', 'orange_terracotta', 'exposed_cut_copper', 'exposed_copper', 'red_terracotta', 'brown_terracotta']
STEEL = ['gray_terracotta', 'light_gray_terracotta', 'polished_basalt', 'smooth_basalt', 'tuff', 'polished_andesite', 'cyan_terracotta']
OLD_GREEN = ['weathered_cut_copper', 'weathered_copper', 'oxidized_cut_copper']
TOPS = ['iron_bars', 'chain', 'iron_trapdoor', 'rail', 'cauldron', 'hopper', 'damaged_anvil', 'exposed_cut_copper_slab', 'cut_copper_stairs', 'lightning_rod']
CAR_COLORS = ['red_terracotta', 'blue_terracotta', 'white_terracotta', 'light_gray_terracotta', 'gray_terracotta', 'black_terracotta', 'green_terracotta',
              'cyan_terracotta', 'yellow_terracotta', 'red_concrete', 'blue_concrete', 'white_concrete']
WRECKS = ['sedan_crashed', 'sedan_burnt', 'hatchback_stripped', 'hatchback_overgrown', 'sedan_blue', 'taxi', 'suv_black_burnt', 'offroad_tan']


class Zone(P):
    def __init__(self, site, name, sx, sy, sz, seed):
        super().__init__(name, sx, sy, sz, seed, 1)
        self.site = site

    base = 0

    def put(self, x, y, z, name, **props):
        if 0 <= x < self.size[0] and 0 <= z < self.size[2] and 0 <= y < self.size[1]:
            self.set(x, y, z, name, **props)

    def free(self, x, y, z):
        return 0 <= x < self.size[0] and 0 <= z < self.size[2] and self.get(x, y, z) in (None, 'air') and (x, y, z) not in self.keep

    def top(self, x, z):
        for y in range(self.size[1] - 1, -1, -1):
            if self.get(x, y, z) not in (None, 'air'):
                return y
        return 0


def place_top(p, x, z, name, **props):
    y = p.top(x, z) + 1
    if p.free(x, y, z):
        p.put(x, y, z, name, **props)
        return y
    return None


def deco_top(p, x, y, z, rng):
    name = rng.choice(TOPS)
    if name == 'chain':
        p.put(x, y, z, 'chain', axis=rng.choice(['x', 'z']), waterlogged='false')
    elif name == 'iron_bars':
        p.put(x, y, z, 'iron_bars')
    elif name == 'iron_trapdoor':
        p.put(x, y, z, 'iron_trapdoor', facing=rng.choice(HORIZ), half='bottom', open='false', powered='false', waterlogged='false')
    elif name == 'rail':
        p.put(x, y, z, 'rail', shape=rng.choice(['north_south', 'east_west']), waterlogged='false')
    elif name == 'hopper':
        p.put(x, y, z, 'hopper', facing='down', enabled='false')
    elif name == 'damaged_anvil':
        p.put(x, y, z, 'damaged_anvil', facing=rng.choice(HORIZ))
    elif name == 'exposed_cut_copper_slab':
        p.put(x, y, z, 'exposed_cut_copper_slab', type='bottom', waterlogged='false')
    elif name == 'cut_copper_stairs':
        p.put(x, y, z, 'exposed_cut_copper_stairs', facing=rng.choice(HORIZ), half=rng.choice(['bottom', 'top']), shape='straight', waterlogged='false')
    elif name == 'lightning_rod':
        p.put(x, y, z, 'lightning_rod', facing=rng.choice(['up', 'north', 'east']), powered='false', waterlogged='false')
    else:
        p.put(x, y, z, name)


def scrap_pile(p, cx, cz, r, h, rng, mats=None, seed=0, base=1):
    mats = mats or RUST + STEEL + OLD_GREEN[:1]
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(x - cx, z - cz) / r
            n = noise2(x, z, 2.5, seed + 17)
            height = int(round(h * (1 - d * d) + (n - 0.5) * 2.2))
            if d > 1.05 or height <= 0:
                continue
            for y in range(base, base + height):
                if (x, y, z) in p.keep or not (0 <= x < p.size[0] and 0 <= z < p.size[2]):
                    continue
                p.put(x, y, z, rng.choice(mats))
            if rng.random() < 0.45 and p.free(x, base + height, z):
                deco_top(p, x, base + height, z, rng)


def clutter(p, rng, x0, z0, x1, z1, piles=4, items=14, seed=0):
    for i in range(piles):
        for _ in range(20):
            x, z = rng.randint(x0, x1), rng.randint(z0, z1)
            if all(p.free(x + dx, 1, z + dz) for dx in (-2, 0, 2) for dz in (-2, 0, 2)):
                scrap_pile(p, x, z, rng.uniform(1.6, 2.8), rng.randint(1, 3), rng, seed=seed + i * 7)
                break
    for _ in range(items * 3):
        if items <= 0:
            break
        x, z = rng.randint(x0, x1), rng.randint(z0, z1)
        if p.free(x, 1, z) and p.get(x, 0, z) not in (None, 'air', 'water'):
            r = rng.random()
            if r < 0.35:
                deco_top(p, x, 1, z, rng)
            else:
                p.mod(rng.choice(['debris', 'debris', 'broken_glass', 'oil_drum', 'jerry_can', 'trash_bin', 'shopping_cart', 'dead_leaves']), x, 1, z, rng.choice(HORIZ))
            items -= 1


def bale(p, x, y, z, rng):
    color = rng.choice(CAR_COLORS)
    for dx in (0, 1):
        for dz in (0, 1):
            p.put(x + dx, y, z + dz, color if rng.random() < 0.8 else rng.choice(STEEL))


def car(p, name, x, y, z, facing):
    p.vehicle(name, x, y, z, facing)


def chain_fence(p, x, z, post, barb=True, height=3):
    if post:
        for y in range(1, height + 1):
            p.put(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        if barb:
            p.mod('barbed_wire', x, height + 1, z, 'north')
    else:
        for y in range(1, height + 1):
            p.put(x, y, z, 'iron_bars')


def perimeter(p, rng, gap=None, broken=0.06, barb=True):
    sx, _, sz = p.size
    for x in range(sx):
        if gap and gap[0] <= x <= gap[1]:
            continue
        if rng.random() < broken and x % 4:
            p.put(x, 1, 0, 'iron_bars')
            continue
        chain_fence(p, x, 0, x % 4 == 0, barb)
    for z in range(1, sz):
        if rng.random() < broken and z % 4:
            continue
        chain_fence(p, 0, z, z % 4 == 0, barb)


def banner_stand(p, name, x, z, facing, backing='polished_basalt'):
    y = p.base + 2
    bx, bz = STEP[OPP[facing]]
    cells = p.cells(x, y, z, facing, footprint(name))
    for cx, cy, cz in cells:
        p.put(cx + bx, cy, cz + bz, backing)
        for yy in range(p.base + 1, cy):
            p.put(cx + bx, yy, cz + bz, backing)
        p.set(cx, cy, cz, None)
    p.mod(name, x, y, z, facing)
    p.keep.add((x, y, z))


def sign_post(p, x, z, facing, sign='radiation_sign', h=2):
    if sign.startswith('banner'):
        banner_stand(p, sign, x, z, facing)
        return
    h += p.base
    for y in range(p.base + 1, h + 1):
        p.put(x, y, z, 'polished_basalt', axis='y')
    p.put(x, h + 1, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    dx, dz = STEP[facing]
    p.mod(sign, x + dx, h, z + dz, facing)


def glow_spot(p, x, z, rng, radius=1.6):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            d = math.hypot(dx, dz)
            if d > radius:
                continue
            if d < 0.8:
                p.put(x + dx, p.base, z + dz, 'verdant_froglight', axis='y')
                p.put(x + dx, p.base + 1, z + dz, 'lime_stained_glass')
            elif rng.random() < 0.7:
                p.put(x + dx, p.base, z + dz, rng.choice(['green_concrete_powder', 'lime_terracotta', 'moss_block']))


def lamp_post(p, x, z, facing, lit=True):
    p.mod('street_lamp', x, p.base + 1, z, facing, lit='true' if lit else 'false')


def shell_box(p, x0, z0, x1, z1, y0, h, wall, floor=None, roof=None, stripe=None):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            if floor:
                p.put(x, y0, z, floor)
            for y in range(y0 + 1, y0 + h):
                if edge:
                    p.put(x, y, z, stripe if stripe and y == y0 + 1 else wall)
                else:
                    p.put(x, y, z, 'air')
                    p.keep.add((x, y, z))
            if roof:
                p.put(x, y0 + h, z, roof)


def window_row(p, x0, x1, z, y, every=3, pane='glass_pane'):
    for x in range(x0, x1 + 1):
        if (x - x0) % every == 1:
            p.put(x, y, z, pane)


def window_col(p, z0, z1, x, y, every=3, pane='glass_pane'):
    for z in range(z0, z1 + 1):
        if (z - z0) % every == 1:
            p.put(x, y, z, pane)


def doorway(p, x, y, z, facing, block='iron_door', open_=False):
    p.door(x, y, z, facing, open_=open_, block=block)


def table_row(p, x0, x1, y, z, block='metal_table'):
    for x in range(x0, x1 + 1):
        p.mod(block, x, y, z)


def ground_fn(kind, seed):
    def scrap(x, z):
        n = noise2(x, z, 5, seed)
        m = noise2(x, z, 2, seed + 9)
        if n < 0.22:
            return 'grass_block'
        if m > 0.8:
            return 'mud'
        if n < 0.45:
            return 'coarse_dirt'
        if n < 0.7:
            return 'gravel'
        return 'packed_mud' if m < 0.35 else 'dirt'

    def depot(x, z):
        n = noise2(x, z, 4, seed)
        m = noise2(x, z, 2, seed + 5)
        if n < 0.18:
            return 'grass_block'
        if n < 0.32:
            return 'coarse_dirt'
        return 'gravel' if m > 0.8 else ('light_gray_concrete' if m > 0.55 else 'gray_concrete')
    return scrap if kind == 'scrap' else depot


DEPTH = 3


def sink(p, depth=DEPTH):
    sx, sy, sz = p.size
    p.size = (sx, sy + depth, sz)
    p.blocks = {(x, y + depth, z): b for (x, y, z), b in p.blocks.items()}
    p.nbt = {(x, y + depth, z): d for (x, y, z), d in p.nbt.items()}
    p.keep = {(x, y + depth, z) for (x, y, z) in p.keep}
    p.base = depth
    for x in range(sx):
        for z in range(sz):
            for y in range(depth):
                p.blocks[(x, y, z)] = ('dirt' if y == depth - 1 else 'stone', {})


def pit(p, x0, z0, x1, z1, depth, wall='light_gray_concrete', floor='gray_concrete', water=False):
    g = p.base
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(g - depth, g + 1):
                if edge:
                    p.put(x, y, z, wall)
                elif y == g - depth:
                    p.put(x, y, z, floor)
                else:
                    p.put(x, y, z, 'water' if water else 'air', **({'level': '0'} if water else {}))
                    p.keep.add((x, y, z))


def finish(p, grow=0.2, weather=True):
    if weather:
        p.weather(glass=0.35, crack=0.05, floor_moss=0.05, cobweb=0.02, vine=0.03)
    p.grow(grow)
    p.fill_air()
    p.validate(verbose=False)
    p.seal()
    return p


def sector_jig(p, name):
    p.jig(JX, p.base + 1, SD - 1, 'south', name, 'minecraft:empty')
    p.keep.add((JX, p.base + 1, SD - 1))


def hub_jigs(p, name, pool):
    c = HUB // 2
    for x, z, f in ((c, 0, 'north'), (HUB - 1, c, 'east'), (c, HUB - 1, 'south'), (0, c, 'west')):
        p.jig(x, p.base + 1, z, f, name, pool)
        p.keep.add((x, p.base + 1, z))


def lanes(p, mat, width=2, rng=None):
    c = HUB // 2
    for k in range(HUB):
        for w in range(-width, width + 1):
            for x, z in ((c + w, k), (k, c + w)):
                if (x, 0, z) not in p.keep:
                    p.put(x, 0, z, mat if rng is None or rng.random() < 0.85 else 'coarse_dirt')


SCRAP_JIG = 'deadmeridian:scrapyard_sector'
DEPOT_JIG = 'deadmeridian:waste_depot_sector'
SCRAP_LOOT = 'deadmeridian:chests/scrapyard'
SCRAP_RARE = 'deadmeridian:chests/scrapyard_office'
DEPOT_LOOT = 'deadmeridian:chests/waste_depot'
DEPOT_RARE = 'deadmeridian:chests/waste_depot_control'


def scrap_hub(seed):
    p = Zone('scrapyard', 'hub', HUB, 28, HUB, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    lanes(p, 'gravel', 1, rng)
    c = HUB // 2
    for x, z in ((6, 6), (28, 7), (7, 27), (27, 28)):
        scrap_pile(p, x + rng.uniform(-1, 1), z + rng.uniform(-1, 1), rng.uniform(4.2, 5.6), rng.randint(4, 6), rng, seed=seed + x * 3 + z)
    cx, cz = (3, c + 6) if rng.random() < 0.5 else (HUB - 4, c - 6)
    crane(p, cx, cz, c, c, rng)
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            d = max(abs(dx), abs(dz))
            if d == 4 and (dx + dz) % 2 == 0:
                p.mod('traffic_cone', c + dx, 1, c + dz, rng.choice(HORIZ))
            elif d < 4:
                p.put(c + dx, 0, c + dz, rng.choice(['coarse_dirt', 'gravel', 'mud']))
    glow_spot(p, c, c, rng, 1.2)
    for x, z in ((c + 1, c), (c - 1, c + 1)):
        p.put(x, 1, z, 'polished_deepslate')
    p.put(c + 1, 2, c, 'polished_deepslate_slab', type='bottom', waterlogged='false')
    p.mod('metal_table', c + 2, 1, c - 2)
    p.mod('metal_table', c + 3, 1, c - 2)
    p.put(c + 2, 2, c - 2, 'grindstone', face='floor', facing='west')
    p.put(c - 3, 1, c + 2, 'anvil', facing='north')
    p.mod('corpse_irradiated', c - 2, 1, c - 2, 'east')
    p.mod('scattered_papers', c + 1, 1, c + 2, 'north')
    for x, z, f in ((c - 6, c - 6, 'north'), (c + 6, c + 6, 'south'), (c + 6, c - 6, 'east'), (c - 6, c + 6, 'west')):
        sign_post(p, x, z, f)
    for x, z in ((c - 5, c + 5), (c + 5, c - 5)):
        sign_post(p, x, z, rng.choice(HORIZ), sign='banner_quarantine', h=3)
    for x in (c - 8, c + 8):
        lamp_post(p, x, c - 3, 'east' if x < c else 'west', rng.random() < 0.6)
    p.vehicle(rng.choice(['truck_cab', 'offroad_flipped']), 24, 1, 19, 'east')
    p.chest(c + 3, 1, c + 3, 'west', SCRAP_LOOT)
    p.mod('waste_drum', c - 3, 1, c - 3, 'east')
    p.mod('hazard_barrel', c - 4, 1, c - 2, 'east')
    for _ in range(6):
        x, z = rng.randint(2, HUB - 3), rng.randint(2, HUB - 3)
        if p.free(x, 1, z):
            p.mod(rng.choice(['debris', 'broken_glass', 'oil_drum', 'jerry_can']), x, 1, z, rng.choice(HORIZ))
    clutter(p, rng, 2, 2, HUB - 3, HUB - 3, piles=2, items=10, seed=seed)
    hub_jigs(p, SCRAP_JIG, 'deadmeridian:scrapyard/sectors')
    return finish(p, 0.18)


def crane(p, bx, bz, tx, tz, rng):
    H = 22
    for y in range(1, H):
        for dx, dz in ((0, 0), (2, 0), (0, 2), (2, 2)):
            p.put(bx + dx - 1, y, bz + dz - 1, 'yellow_concrete' if y % 6 else 'black_concrete')
        if y % 3 == 0:
            for dx in (0, 1, 2):
                for dz in (0, 1, 2):
                    if (dx, dz) not in ((0, 0), (2, 0), (0, 2), (2, 2)):
                        p.put(bx + dx - 1, y, bz + dz - 1, 'iron_bars')
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            p.put(bx + dx, H, bz + dz, 'yellow_concrete')
            p.put(bx + dx, 0, bz + dz, 'smooth_stone')
    for y in range(H + 1, H + 3):
        p.put(bx, y, bz, 'yellow_terracotta')
    p.put(bx, H + 1, bz + (1 if bz < tz else -1), 'glass')
    sx = 1 if tx > bx else -1
    length = abs(tx - bx) + 1
    for i in range(1, length):
        x = bx + sx * i
        p.put(x, H, bz, 'yellow_concrete')
        p.put(x, H + 1, bz, 'iron_bars')
        if i % 3 == 0:
            p.put(x, H - 1, bz, 'iron_bars')
    for i in range(1, 6):
        p.put(bx - sx * i, H, bz, 'yellow_concrete')
    for dz in (-1, 0, 1):
        for dy in range(0, 3):
            p.put(bx - sx * 5, H - 1 - dy, bz + dz, 'gray_concrete')
    for y in range(H + 1, H + 5):
        p.put(bx, y, bz, 'iron_bars')
    for i in range(1, length, 2):
        p.put(bx + sx * i, H + 2, bz, 'chain', axis='x', waterlogged='false') if i < 6 else None
    ex, ez = bx + sx * (length - 1), bz
    for y in range(12, H):
        p.put(ex, y, ez, 'chain', axis='y', waterlogged='false')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            p.put(ex + dx, 11, ez + dz, 'polished_blackstone_slab', type='top', waterlogged='false')
    p.vehicle(rng.choice(['sedan_crashed', 'hatchback_stripped', 'sedan_burnt']), ex, 9, ez - 1, 'south')
    for cell in [(ex, 10, ez), (ex, 9, ez)]:
        p.keep.add(cell)


def scrap_cars(seed):
    p = Zone('scrapyard', 'car_stacks', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    perimeter(p, rng)
    for z in range(SD - 4, SD):
        for x in range(1, SW):
            p.put(x, 0, z, 'gravel' if rng.random() < 0.8 else 'coarse_dirt')
    rows = [3, 9, 15]
    for rz in rows:
        x = 3 + rng.randint(0, 2)
        while x < SW - 4:
            if rng.random() < 0.15:
                x += 4
                continue
            levels = rng.choice([1, 2, 2, 3, 3])
            for lv in range(levels):
                name = rng.choice(WRECKS[:6])
                if lv == levels - 1 and rng.random() < 0.15:
                    name = 'offroad_flipped' if rng.random() < 0.5 else name
                length = 4 if name.startswith(('suv', 'offroad')) else 3
                p.vehicle(name, x + length - 1, 1 + lv * 2, rz, 'west')
            x += 4 + rng.randint(0, 1)
    for x in range(4, SW - 4, 9):
        lamp_post(p, x, 13, 'south', rng.random() < 0.5)
    for _ in range(10):
        x, z = rng.randint(2, SW - 3), rng.randint(6, SD - 2)
        if p.free(x, 1, z) and p.free(x, 2, z):
            p.mod(rng.choice(['debris', 'broken_glass', 'oil_drum', 'traffic_cone', 'jerry_can']), x, 1, z, rng.choice(HORIZ))
    for _ in range(3):
        x, z = rng.randint(4, SW - 5), rng.choice([7, 13, 19])
        if p.free(x, 1, z):
            p.mod(rng.choice(['corpse_bitten', 'corpse_sitting', 'corpse_torso']), x, 1, z, rng.choice(HORIZ))
            p.blood(x + 1, 1, z)
    p.chest(rng.randint(10, 50), 1, 7, 'south', SCRAP_LOOT)
    clutter(p, rng, 2, 2, SW - 3, SD - 3, seed=seed)
    sector_jig(p, SCRAP_JIG)
    return finish(p, 0.22)


def scrap_crusher(seed):
    p = Zone('scrapyard', 'crusher', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    perimeter(p, rng)
    x0 = 30 + rng.randint(-4, 4)
    z0 = 6
    for x in range(x0, x0 + 9):
        for z in range(z0, z0 + 7):
            p.put(x, 0, z, 'smooth_stone')
    for x in range(x0, x0 + 9):
        for z in (z0, z0 + 6):
            for y in range(1, 6):
                p.put(x, y, z, 'yellow_concrete' if y == 5 else ('black_concrete' if (x + y) % 4 == 0 else 'gray_concrete'))
    for z in range(z0, z0 + 7):
        for y in range(1, 6):
            p.put(x0 + 8, y, z, 'gray_concrete' if y < 5 else 'yellow_concrete')
    for x in range(x0 + 1, x0 + 8):
        for z in range(z0 + 1, z0 + 6):
            p.put(x, 6, z, 'polished_basalt', axis='x')
    for x in range(x0 + 2, x0 + 7, 2):
        for y in (4, 5):
            p.put(x, y, z0 + 3, 'iron_bars')
    for z in range(z0 + 1, z0 + 6):
        p.put(x0 + 4, 3, z, 'heavy_weighted_pressure_plate', power='0')
    p.vehicle(rng.choice(['sedan_crashed', 'hatchback_stripped']), x0 + 3, 1, z0 + 2, 'south')
    for x in range(x0 - 8, x0):
        p.put(x, 0, z0 + 3, 'smooth_stone')
        p.put(x, 1, z0 + 3, 'rail', shape='east_west', waterlogged='false')
        p.put(x, 0, z0 + 2, 'polished_andesite')
        p.put(x, 0, z0 + 4, 'polished_andesite')
    bx, bz = x0 + 1, z0 + 9
    shell_box(p, bx, bz, bx + 4, bz + 3, 0, 4, 'white_terracotta', floor='smooth_stone', roof='smooth_stone_slab')
    window_row(p, bx, bx + 4, bz, 2, 2)
    p.put(bx + 2, 1, bz + 3, 'air')
    p.put(bx + 2, 2, bz + 3, 'air')
    p.mod('control_panel', bx + 1, 1, bz + 1, 'north')
    p.mod('control_panel', bx + 2, 1, bz + 1, 'north')
    p.mod('office_chair', bx + 2, 1, bz + 2, 'north')
    p.chest(bx + 3, 1, bz + 2, 'west', SCRAP_LOOT)
    for sx in (4, 9, 14, SW - 14, SW - 9):
        if abs(sx - x0) < 12:
            continue
        for sz in (4, 8, 13):
            height = rng.randint(2, 4)
            for lv in range(height):
                bale(p, sx, 1 + lv, sz, rng)
            if rng.random() < 0.35:
                bale(p, sx + 2, 1, sz, rng)
    scrap_pile(p, x0 + 14, 15, 4.5, 5, rng, seed=seed)
    for _ in range(8):
        x, z = rng.randint(2, SW - 3), rng.randint(16, SD - 2)
        if p.free(x, 1, z):
            p.mod(rng.choice(['debris', 'oil_drum', 'jerry_can', 'broken_glass']), x, 1, z, rng.choice(HORIZ))
    p.mod('corpse_axe', x0 - 3, 1, z0 + 6, 'east')
    p.blood(x0 - 2, 1, z0 + 6)
    lamp_post(p, x0 - 2, 2, 'south', True)
    clutter(p, rng, 2, 2, SW - 3, SD - 3, seed=seed)
    sector_jig(p, SCRAP_JIG)
    return finish(p, 0.2)


def portacabin(p, x0, z0, y0, w, d, rng, color='white_terracotta', door_side='south'):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            p.put(x, y0, z, 'light_gray_terracotta' if y0 > 0 else 'smooth_stone')
            edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            for y in range(y0 + 1, y0 + 4):
                if edge:
                    p.put(x, y, z, color)
                else:
                    p.put(x, y, z, 'air')
                    p.keep.add((x, y, z))
            p.put(x, y0 + 4, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in range(x0 + 1, x0 + w - 1):
        if (x - x0) % 3 == 1:
            p.put(x, y0 + 2, z0, 'glass_pane')
            p.put(x, y0 + 2, z0 + d - 1, 'glass_pane')
    dz = z0 + d - 1 if door_side == 'south' else z0
    dx = x0 + w // 2
    p.put(dx, y0 + 1, dz, 'air')
    p.put(dx, y0 + 2, dz, 'air')
    p.door(dx, y0 + 1, dz, door_side, open_=rng.random() < 0.6, block='iron_door')
    return dx, dz


def scrap_office(seed):
    p = Zone('scrapyard', 'office', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    gate = (26, 33)
    perimeter(p, rng, gap=gate)
    for x in range(gate[0], gate[1] + 1):
        for z in range(0, SD):
            p.put(x, 0, z, 'gravel' if rng.random() < 0.85 else 'coarse_dirt')
    for x in (gate[0] - 1, gate[1] + 1):
        for y in range(1, 5):
            p.put(x, y, 0, 'gray_concrete')
        p.mod('radiation_sign', x, 3, 1, 'south')
    for x in range(gate[0], gate[0] + 3):
        p.put(x, 1, 1, 'iron_bars')
        p.put(x, 2, 1, 'iron_bars')
    p.mod('concrete_barrier', gate[0] + 4, 1, 2, 'north')
    sign_post(p, gate[1], 2, 'south', sign='banner_quarantine', h=3)
    for x in range(30, 40):
        for z in range(9, 13):
            p.put(x, 0, z, 'polished_andesite' if x in (30, 39) or z in (9, 12) else 'smooth_stone')
    p.vehicle('truck_cab', 35, 1, 10, 'west')
    portacabin(p, 6, 6, 0, 11, 7, rng)
    portacabin(p, 6, 6, 4, 11, 7, rng, color='light_gray_terracotta')
    for y in range(1, 5):
        p.put(18, y, 12, 'iron_bars')
    for i, y in enumerate(range(1, 5)):
        p.stairs(17, y, 13 - i, 'north', block='andesite_stairs')
    p.put(17, 5, 9, 'smooth_stone_slab', type='bottom', waterlogged='false')
    p.put(16, 5, 9, 'air')
    p.door(16, 5, 9, 'east', open_=True, block='iron_door')
    p.put(16, 6, 9, 'air')
    p.mod('metal_table', 8, 1, 8)
    p.mod('metal_table', 9, 1, 8)
    p.mod('computer_monitor', 8, 2, 8, 'south', lit='false')
    p.mod('office_chair', 8, 1, 9, 'north')
    p.mod('filing_cabinet', 15, 1, 7, 'west')
    p.mod('filing_cabinet', 15, 1, 8, 'west')
    p.tall('locker', 7, 1, 11, 'east')
    p.chest(14, 1, 11, 'west', SCRAP_RARE)
    p.mod('scattered_papers', 11, 1, 9, 'north')
    p.mod('corpse_slumped_doctor' if rng.random() < 0.2 else 'corpse_sitting', 12, 1, 10, 'west')
    p.mod('wooden_table', 9, 5, 9)
    p.mod('wooden_chair', 10, 5, 9, 'west')
    p.mod('sofa', 14, 5, 10, 'west')
    p.mod('lcd_tv', 8, 5, 11, 'east')
    p.chest(7, 5, 7, 'east', SCRAP_LOOT)
    p.wall_writing('stay_away', 6, 6, 9, 'west')
    bx, bz = gate[1] + 3, 2
    shell_box(p, bx, bz, bx + 2, bz + 2, 0, 3, 'white_concrete', floor='smooth_stone', roof='smooth_stone_slab')
    p.put(bx + 1, 2, bz, 'glass_pane')
    p.put(bx + 1, 1, bz + 2, 'air')
    p.put(bx + 1, 2, bz + 2, 'air')
    p.mod('metal_chair', bx + 1, 1, bz + 1, 'north')
    for x, z in ((42, 6), (48, 8), (53, 5)):
        scrap_pile(p, x, z, rng.uniform(3, 4), rng.randint(3, 4), rng, seed=seed + x)
    for x in range(42, 56, 4):
        bale(p, x, 1, 15, rng)
        if rng.random() < 0.6:
            bale(p, x, 2, 15, rng)
    lamp_post(p, gate[0] - 3, 4, 'east', True)
    lamp_post(p, 22, 16, 'south', rng.random() < 0.5)
    for _ in range(6):
        x, z = rng.randint(2, SW - 3), rng.randint(14, SD - 2)
        if p.free(x, 1, z):
            p.mod(rng.choice(['debris', 'oil_drum', 'traffic_cone', 'trash_bin']), x, 1, z, rng.choice(HORIZ))
    clutter(p, rng, 2, 2, SW - 3, SD - 3, seed=seed)
    sector_jig(p, SCRAP_JIG)
    return finish(p, 0.2)


def scrap_tires(seed):
    p = Zone('scrapyard', 'tires', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    perimeter(p, rng)
    tires = ['black_concrete', 'black_terracotta', 'blackstone', 'polished_blackstone', 'black_concrete', 'gray_terracotta']
    tx = rng.choice([14, 44])
    scrap_pile(p, tx, 10, 8.5, 7, rng, mats=tires, seed=seed)
    for _ in range(14):
        x, z = tx + rng.randint(-10, 10), rng.randint(3, 20)
        y = place_top(p, x, z, 'black_carpet')
    fx = 44 if tx < 30 else 10
    for x in range(fx, fx + 10):
        for y in range(1, 6):
            for z in range(4, 9):
                dy, dz = y - 3, z - 6
                if dy * dy + dz * dz <= 5:
                    p.put(x, y, z, 'white_concrete' if dy * dy + dz * dz >= 3 or x in (fx, fx + 9) else 'light_gray_concrete')
    for x in (fx + 1, fx + 8):
        p.put(x, 1, 4, 'stone_brick_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        p.put(x, 1, 8, 'stone_brick_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    for x in range(fx + 2, fx + 8):
        p.put(x, 3, 3, 'red_concrete' if x % 2 else 'white_concrete')
    p.mod('radiation_sign', fx + 5, 3, 9, 'south')
    for _ in range(12):
        x, z = fx + rng.randint(-2, 11), rng.randint(10, 15)
        if p.free(x, 1, z):
            p.mod(rng.choice(['oil_drum', 'oil_drum', 'jerry_can', 'hazard_barrel']), x, 1, z, rng.choice(HORIZ))
    for _ in range(5):
        x, z = rng.randint(4, SW - 5), rng.randint(12, SD - 3)
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                if rng.random() < 0.75 and (x + dx, 0, z + dz) not in p.keep:
                    p.put(x + dx, 0, z + dz, rng.choice(['black_concrete', 'black_concrete_powder', 'mud']))
    bx = rng.randint(22, 34)
    for dx in range(-3, 4):
        for dz in range(-2, 3):
            if math.hypot(dx, dz * 1.4) < 3.2:
                p.put(bx + dx, 0, 17 + dz, 'blackstone' if rng.random() < 0.7 else 'black_concrete_powder')
    p.vehicle('sedan_burnt', bx, 1, 16, 'north')
    p.mod('corpse_skeleton', bx + 3, 1, 19, 'west')
    p.chest(fx + 4, 1, 11, 'north', SCRAP_LOOT)
    lamp_post(p, 30, 21, 'south', rng.random() < 0.5)
    clutter(p, rng, 2, 2, SW - 3, SD - 3, seed=seed)
    sector_jig(p, SCRAP_JIG)
    return finish(p, 0.15)


def container(p, x0, y0, z0, length, color, rng, open_end=False, along='x'):
    for i in range(length):
        for j in range(3):
            for y in range(y0, y0 + 3):
                x, z = (x0 + i, z0 + j) if along == 'x' else (x0 + j, z0 + i)
                edge_side = j in (0, 2) or y in (y0, y0 + 2)
                end = i in (0, length - 1)
                if end and open_end and i == length - 1 and not edge_side:
                    p.put(x, y, z, 'air')
                    continue
                if edge_side or end:
                    p.put(x, y, z, color if (i % 2 == 0 or not edge_side or y in (y0, y0 + 2)) else color.replace('terracotta', 'concrete'))
                else:
                    p.put(x, y, z, 'air')
                    p.keep.add((x, y, z))


def scrap_containers(seed):
    p = Zone('scrapyard', 'containers', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    perimeter(p, rng)
    colors = ['red_terracotta', 'blue_terracotta', 'green_terracotta', 'orange_terracotta', 'cyan_terracotta', 'brown_terracotta']
    x0 = 4 if rng.random() < 0.5 else 30
    for k in range(3):
        z = 3 + k * 4
        stack = rng.randint(1, 3)
        for lv in range(stack):
            container(p, x0, 1 + lv * 3, z, 9, rng.choice(colors), rng, open_end=(lv == 0 and k == 1))
    p.chest(x0 + 6, 1, 8, 'west', SCRAP_LOOT)
    p.mod('corpse_hazmat', x0 + 4, 1, 8, 'east')
    p.mod('radiation_sign', x0 + 8, 2, 7, 'east') if False else None
    sx = 34 if x0 == 4 else 6
    for x in range(sx, sx + 16):
        for z in range(4, 13):
            p.put(x, 0, z, 'smooth_stone' if (x + z) % 7 else 'cracked_stone_bricks')
            if (x - sx) % 5 == 0 and z in (4, 12):
                for y in range(1, 5):
                    p.put(x, y, z, 'polished_basalt', axis='y')
            if x == sx + 15 and z in (4, 12):
                for y in range(1, 5):
                    p.put(x, y, z, 'polished_basalt', axis='y')
    for x in range(sx - 1, sx + 17):
        for z in range(3, 14):
            if rng.random() < 0.9:
                p.put(x, 5, z, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
    for z in range(4, 13):
        p.put(sx, 1, z, 'light_gray_concrete')
        p.put(sx, 2, z, 'light_gray_concrete')
    p.put(sx + 3, 1, 5, 'crafting_table')
    p.put(sx + 4, 1, 5, 'anvil', facing='east')
    p.put(sx + 5, 1, 5, 'smithing_table')
    p.put(sx + 6, 1, 5, 'grindstone', face='floor', facing='north')
    p.mod('generator', sx + 9, 1, 6, 'south')
    table_row(p, sx + 11, sx + 13, 1, 11)
    p.mod('jerry_can', sx + 2, 1, 11, 'north')
    p.chest(sx + 14, 1, 6, 'west', SCRAP_LOOT)
    p.lamp(sx + 7, 4, 8, True)
    p.vehicle('hatchback_stripped', sx + 8, 1, 9, 'east')
    for z in (17, 20):
        for x in range(4, SW - 4, 5):
            if rng.random() < 0.55:
                for lv in range(rng.randint(1, 3)):
                    bale(p, x, 1 + lv, z, rng)
    clutter(p, rng, 2, 2, SW - 3, SD - 3, seed=seed)
    sector_jig(p, SCRAP_JIG)
    return finish(p, 0.2)


def scrap_bays(seed):
    p = Zone('scrapyard', 'bays', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('scrap', seed))
    perimeter(p, rng)
    kinds = ['copper', 'beams', 'white', 'radiators', 'electronics', 'hot']
    rng.shuffle(kinds)
    if 'hot' not in kinds[:6]:
        kinds[0] = 'hot'
    for i in range(6):
        x0 = 3 + i * 9
        for x in range(x0, x0 + 8):
            for z in range(3, 12):
                p.put(x, 0, z, 'smooth_stone' if rng.random() < 0.85 else 'cracked_stone_bricks')
        for y in range(1, 4):
            for z in range(3, 12):
                p.put(x0, y, z, 'light_gray_concrete' if y < 3 else 'gray_concrete')
                p.put(x0 + 7, y, z, 'light_gray_concrete' if y < 3 else 'gray_concrete')
            for x in range(x0, x0 + 8):
                p.put(x, y, 3, 'light_gray_concrete' if y < 3 else 'gray_concrete')
        kind = kinds[i]
        inner = [(x, z) for x in range(x0 + 1, x0 + 7) for z in range(4, 10)]
        if kind == 'copper':
            scrap_pile(p, x0 + 3.5, 6, 3.2, 3, rng, mats=['exposed_cut_copper', 'weathered_cut_copper', 'exposed_copper', 'oxidized_cut_copper'], seed=seed + i)
        elif kind == 'beams':
            for lv in range(rng.randint(2, 4)):
                for z in range(4, 10, 2):
                    for x in range(x0 + 1, x0 + 7):
                        p.put(x, 1 + lv, z, 'polished_basalt', axis='x')
        elif kind == 'white':
            for x, z in inner:
                if rng.random() < 0.3:
                    p.mod(rng.choice(['fridge', 'stove', 'kitchen_sink', 'ac_unit', 'vending_machine']) if False else rng.choice(['ac_unit', 'stove']), x, 1, z, rng.choice(HORIZ))
            scrap_pile(p, x0 + 3.5, 7, 2.6, 2, rng, mats=['white_concrete', 'white_terracotta', 'light_gray_concrete', 'quartz_bricks'], seed=seed + i)
        elif kind == 'radiators':
            for x, z in inner:
                h = rng.randint(1, 3)
                for y in range(1, h + 1):
                    p.put(x, y, z, 'iron_bars')
        elif kind == 'electronics':
            for x, z in inner:
                if rng.random() < 0.35:
                    p.mod(rng.choice(['computer_monitor', 'broken_lcd_tv', 'radio_rack' if False else 'computer_monitor']), x, 1, z, rng.choice(HORIZ))
            p.tall('server_rack', x0 + 2, 1, 4, 'south')
            p.tall('server_rack', x0 + 5, 1, 4, 'south')
        else:
            glow_spot(p, x0 + 4, 7, rng, 1.8)
            scrap_pile(p, x0 + 3.5, 5, 2.4, 2, rng, mats=RUST + ['lime_terracotta'], seed=seed + i)
            p.mod('radiation_sign', x0 + 1, 2, 3 + 1, 'south')
            p.mod('corpse_irradiated', x0 + 2, 1, 10, 'east')
            p.mod('waste_drum', x0 + 6, 1, 10, 'west')
            p.mod('blood_writing_do_not_open', x0 + 4, 2, 4, 'south')
            for x in range(x0, x0 + 8):
                if rng.random() < 0.8:
                    p.mod('traffic_cone', x, 1, 12, 'north')
    p.chest(rng.choice([7, 25, 43]), 1, 10, 'north', SCRAP_LOOT)
    for x in range(3, SW - 3, 10):
        lamp_post(p, x, 15, 'south', rng.random() < 0.5)
    for _ in range(8):
        x, z = rng.randint(2, SW - 3), rng.randint(14, SD - 2)
        if p.free(x, 1, z):
            p.mod(rng.choice(['debris', 'oil_drum', 'shopping_cart', 'jerry_can']), x, 1, z, rng.choice(HORIZ))
    clutter(p, rng, 2, 2, SW - 3, SD - 3, seed=seed)
    sector_jig(p, SCRAP_JIG)
    return finish(p, 0.2)


def depot_hub(seed):
    p = Zone('waste_depot', 'hub', HUB, 18, HUB, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    lanes(p, 'gray_concrete', 2)
    c = HUB // 2
    x0, z0, x1, z1 = 6, 6, 28, 28
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if abs(x - c) <= 2 or abs(z - c) <= 2:
                continue
    b = (8, 8, 26, 26)
    for x in range(b[0], b[2] + 1):
        for z in range(b[1], b[3] + 1):
            p.put(x, 0, z, 'polished_andesite')
            edge = x in (b[0], b[2]) or z in (b[1], b[3])
            for y in range(1, 6):
                if edge:
                    p.put(x, y, z, 'gray_concrete' if y == 1 else ('yellow_concrete' if y == 2 else 'light_gray_concrete'))
                else:
                    p.put(x, y, z, 'air')
                    p.keep.add((x, y, z))
            p.put(x, 6, z, 'smooth_stone')
            p.put(x, 7, z, 'smooth_stone_slab', type='bottom', waterlogged='false') if edge else None
    for k in range(b[0] + 1, b[2]):
        if (k - b[0]) % 3 == 1:
            for side_z in (b[1], b[3]):
                p.put(k, 3, side_z, 'glass_pane')
            for side_x in (b[0], b[2]):
                p.put(side_x, 3, k, 'glass_pane')
    for x, z, f in ((c, b[1], 'north'), (c, b[3], 'south'), (b[0], c, 'west'), (b[2], c, 'east')):
        for d in (-1, 0, 1):
            for y in (1, 2, 3):
                if f in ('north', 'south'):
                    p.put(x + d, y, z, 'air')
                else:
                    p.put(x, y, z + d, 'air')
        dx, dz = STEP[f]
        for d in (-2, 2):
            px, pz = (x + d, z + dz) if f in ('north', 'south') else (x + dx, z + d)
            for y in range(1, 4):
                p.put(px, y, pz, 'yellow_concrete' if y == 3 else 'light_gray_concrete')
    for z in range(b[1] + 1, b[3]):
        p.put(c - 4, 1, z, 'light_gray_concrete') if z not in range(c - 2, c + 3) else None
        p.put(c + 4, 1, z, 'light_gray_concrete') if z not in range(c - 2, c + 3) else None
        for y in (2, 3, 4):
            if z not in range(c - 2, c + 3):
                p.put(c - 4, y, z, 'white_concrete')
                p.put(c + 4, y, z, 'white_concrete')
    for x in range(b[0] + 1, b[2]):
        for y in (1, 2, 3, 4):
            if x not in range(c - 4, c + 5):
                p.put(x, y, c, 'white_concrete')
    for x in range(c - 3, c + 4):
        for z in range(c - 2, c + 3):
            p.put(x, 0, z, 'white_concrete' if (x + z) % 2 else 'light_gray_concrete')
    for x in (c - 2, c + 2):
        for y in range(1, 4):
            p.put(x, y, c - 2, 'smooth_quartz')
            p.put(x, y, c + 2, 'smooth_quartz')
    p.mod('radiation_sign', c, 3, c - 2, 'south')
    p.mod('corpse_hazmat', c + 1, 1, c, 'west')
    for x in range(b[0] + 2, c - 4):
        p.put(x, 4, b[1] + 1, 'iron_bars')
        p.put(x, 1, b[1] + 1, 'iron_trapdoor', facing='south', half='bottom', open='false', powered='false', waterlogged='false')
    for z in (b[1] + 2, b[1] + 4):
        p.tall('locker', b[0] + 1, 1, z, 'east')
    p.mod('metal_bench', b[0] + 3, 1, b[1] + 5, 'north')
    p.mod('metal_bench', b[0] + 4, 1, b[1] + 5, 'north')
    p.chest(b[0] + 1, 1, b[1] + 6, 'east', DEPOT_LOOT)
    for x in range(c + 6, b[2]):
        p.mod('control_panel', x, 1, b[1] + 1, 'south')
    p.mod('computer_monitor', c + 6, 1, b[1] + 4, 'north')
    p.mod('metal_table', c + 6, 1, b[1] + 4) if False else None
    p.mod('office_chair', c + 7, 1, b[1] + 3, 'north')
    p.tall('server_rack', b[2] - 1, 1, b[1] + 5, 'west')
    p.chest(b[2] - 1, 1, b[1] + 3, 'west', DEPOT_RARE)
    p.mod('security_camera', b[2] - 1, 4, b[1] + 1, 'south')
    p.mod('corpse_scientist', c + 8, 1, b[1] + 5, 'north')
    p.blood(c + 9, 1, b[1] + 5)
    for x in range(b[0] + 2, c - 4, 2):
        p.cot('stretcher', x, 1, b[3] - 2, 'north')
    p.mod('iv_stand', b[0] + 1, 1, b[3] - 1, 'north')
    p.mod('body_bag', b[0] + 3, 1, c + 3, 'east')
    p.mod('body_bag', b[0] + 5, 1, c + 3, 'east')
    p.chest(c - 5, 1, b[3] - 1, 'north', DEPOT_LOOT)
    for x in range(c + 6, b[2], 2):
        p.mod('waste_drum', x, 1, b[3] - 1, 'north')
    p.mod('filing_cabinet', b[2] - 1, 1, c + 3, 'west')
    p.mod('scattered_papers', c + 7, 1, c + 5, 'north')
    p.wall_writing('evacuated', b[2] - 1, 3, c + 6, 'west')
    for x, z in ((c - 6, c - 6), (c + 6, c - 6), (c - 6, c + 6), (c + 6, c + 6)):
        p.lamp(x, 5, z, rng.random() < 0.6)
    for x, z, f in ((3, 3, 'south'), (31, 3, 'south'), (3, 31, 'north'), (31, 31, 'north')):
        p.mod('searchlight', x, 1, z, f, lit='true' if rng.random() < 0.5 else 'false')
    for x, z in ((2, c - 4), (c + 4, 2), (HUB - 3, c + 4), (c - 4, HUB - 3)):
        sign_post(p, x, z, rng.choice(HORIZ), sign='banner_quarantine', h=3)
    for _ in range(6):
        x, z = rng.choice([rng.randint(1, 6), rng.randint(28, 33)]), rng.randint(1, 33)
        if p.free(x, 1, z):
            p.mod(rng.choice(['hazard_barrel', 'waste_drum', 'traffic_cone', 'concrete_barrier']), x, 1, z, rng.choice(HORIZ))
    for x in range(b[0], b[2] + 1):
        for z in (b[1], b[3]):
            p.put(x, 7, z, 'light_gray_concrete')
    for z in range(b[1], b[3] + 1):
        for x in (b[0], b[2]):
            p.put(x, 7, z, 'light_gray_concrete')
    for x, z in ((b[0] + 3, b[1] + 3), (b[0] + 3, b[1] + 6), (b[2] - 4, b[3] - 4)):
        p.mod('ac_unit', x, 7, z, rng.choice(HORIZ))
    for x in range(c - 2, c + 3):
        for z in range(c + 3, c + 6):
            p.put(x, 7, z, 'gray_concrete')
    for x in (c - 2, c + 2):
        for y in range(8, 11):
            p.put(x, y, c + 4, 'polished_andesite')
    for x in range(c - 2, c + 3):
        p.put(x, 11, c + 4, 'iron_bars')
    p.mod('satellite_dish', b[2] - 3, 7, b[1] + 3, 'south')
    for y in range(7, 13):
        p.put(b[0] + 2, y, b[3] - 2, 'iron_bars' if y < 12 else 'lightning_rod', **({'facing': 'up', 'powered': 'false', 'waterlogged': 'false'} if y == 12 else {}))
    p.mod('searchlight', c, 7, b[1] + 1, 'north', lit='true')
    hub_jigs(p, DEPOT_JIG, 'deadmeridian:waste_depot/sectors')
    return finish(p, 0.12)


def depot_trenches(seed):
    p = Zone('waste_depot', 'trenches', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    perimeter(p, rng, broken=0.03)
    sink(p)
    g = p.base
    for t, z0 in enumerate((3, 12)):
        x0, x1 = 4, SW - 5
        z1 = z0 + 6
        pit(p, x0, z0, x1, z1, DEPTH)
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                if rng.random() < 0.06:
                    p.put(x, g - DEPTH, z, 'verdant_froglight', axis='y')
                    p.put(x, g - DEPTH + 1, z, 'lime_stained_glass')
                elif (x + z) % 2 == 0 and rng.random() < 0.85:
                    p.mod(rng.choice(['waste_drum', 'waste_drum', 'hazard_barrel']), x, g - DEPTH + 1, z, rng.choice(HORIZ))
                    if rng.random() < 0.45:
                        p.mod(rng.choice(['waste_drum', 'hazard_barrel']), x, g - DEPTH + 2, z, rng.choice(HORIZ))
        for x in range(x0, x1 + 1):
            p.put(x, g + 1, z0, 'yellow_concrete' if x % 4 < 2 else 'black_concrete')
            p.put(x, g + 1, z1, 'yellow_concrete' if x % 4 < 2 else 'black_concrete')
        gx = rng.randint(x0 + 6, x1 - 8)
        for gxx in (gx, gx + 2):
            for z in range(z0 - 1, z1 + 2):
                p.put(gxx, g + 6, z, 'yellow_concrete')
            for y in range(g + 1, g + 6):
                p.put(gxx, y, z0 - 1, 'yellow_concrete' if y % 2 else 'black_concrete')
                p.put(gxx, y, z1 + 1, 'yellow_concrete' if y % 2 else 'black_concrete')
        for z in range(z0 - 1, z1 + 2):
            p.put(gx + 1, g + 6, z, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
        for y in range(g - 1, g + 6):
            p.put(gx + 1, y, z0 + 3, 'chain', axis='y', waterlogged='false')
        p.mod('waste_drum', gx + 1, g - 2, z0 + 3, 'north')
        for x in range(x0 + 3, x1, 9):
            sign_post(p, x, z1 + 2, 'south') if p.free(x, g + 1, z1 + 2) else None
    for x in range(6, SW - 6, 12):
        lamp_post(p, x, 21, 'south', rng.random() < 0.5)
    p.mod('corpse_hazmat', rng.randint(10, 50), g + 1, 21, 'east')
    p.chest(rng.randint(10, 50), g + 1, 22, 'north', DEPOT_LOOT)
    p.vehicle('military_jeep', 52, g + 1, 20, 'west')
    sector_jig(p, DEPOT_JIG)
    return finish(p, 0.12)


def depot_warehouse(seed):
    p = Zone('waste_depot', 'warehouse', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    perimeter(p, rng, broken=0.03)
    x0, z0, x1, z1 = 4, 3, 44, 19
    H = 9
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            p.put(x, 0, z, 'polished_andesite' if (x + z) % 9 else 'gray_concrete')
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(1, H):
                if edge:
                    p.put(x, y, z, 'gray_concrete' if y < 3 else ('yellow_concrete' if y == 3 else 'light_gray_concrete'))
                else:
                    p.put(x, y, z, 'air')
                    p.keep.add((x, y, z))
            p.put(x, H, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in range(x0 + 2, x1 - 1, 4):
        for z in (z0, z1):
            p.put(x, 6, z, 'glass_pane')
    for x in range(x0 + 4, x1 - 3, 6):
        for z in range(z0 + 1, z1):
            p.put(x, 8, z, 'polished_basalt', axis='z')
    door_x = rng.choice([14, 24, 34])
    for x in range(door_x - 2, door_x + 3):
        for y in range(1, 5):
            p.put(x, y, z1, 'air')
    for x in range(door_x - 3, door_x + 4):
        p.put(x, 5, z1, 'yellow_concrete')
    hole_x = rng.randint(x0 + 6, x1 - 8)
    for x in range(hole_x, hole_x + 4):
        for y in range(1, rng.randint(3, 6)):
            p.put(x, y, z0, 'air')
        p.put(x, 1, z0 - 1, rng.choice(['gravel', 'cobblestone', 'gray_concrete']))
    for rx in range(x0 + 3, x1 - 2, 6):
        for z in range(z0 + 2, z1 - 4):
            for lv in range(3):
                y = 1 + lv * 2
                p.put(rx, y + 1, z, 'smooth_stone_slab', type='bottom', waterlogged='false') if lv else None
                if rng.random() < 0.75:
                    p.mod(rng.choice(['waste_drum', 'waste_drum', 'hazard_barrel']), rx, y + (1 if lv else 0), z, 'east')
            if z in (z0 + 2, z1 - 5):
                for y in range(1, 7):
                    p.put(rx + 1, y, z, 'iron_bars')
    p.vehicle('truck_cab', door_x, 1, z1 - 2, 'north') if rng.random() < 0.5 else None
    for _ in range(4):
        x, z = rng.randint(x0 + 2, x1 - 2), rng.randint(z1 - 3, z1 - 1)
        if p.free(x, 1, z):
            p.mod(rng.choice(['waste_drum', 'hazard_barrel']), x, 1, z, rng.choice(HORIZ))
            p.put(x + 1, 0, z, 'lime_terracotta') if (x + 1, 0, z) not in p.keep else None
    p.mod('corpse_hazmat', x0 + 3, 1, z1 - 2, 'east')
    p.blood(x0 + 4, 1, z1 - 2)
    p.chest(x1 - 2, 1, z0 + 1, 'south', DEPOT_LOOT)
    p.chest(x0 + 1, 1, z0 + 1, 'south', DEPOT_LOOT)
    for x, z in ((x0 + 6, z0 + 8), (x1 - 6, z0 + 8)):
        p.lamp(x, H - 1, z, rng.random() < 0.6)
    for x in range(48, 57, 4):
        for z in range(4, 16, 4):
            if rng.random() < 0.7:
                p.mod(rng.choice(['waste_drum', 'hazard_barrel', 'oil_drum']), x, 1, z, rng.choice(HORIZ))
    sector_jig(p, DEPOT_JIG)
    return finish(p, 0.1)


def cask(p, x, z, rng):
    for y in range(1, 6):
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                if abs(dx) + abs(dz) == 2 and y in (1, 5):
                    continue
                p.put(x + dx, y, z + dz, 'light_gray_concrete' if y < 5 else 'smooth_stone')
    p.put(x, 6, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    p.put(x, 3, z - 1, 'yellow_concrete')
    p.put(x, 3, z + 1, 'yellow_concrete')


def depot_casks(seed):
    p = Zone('waste_depot', 'casks', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    perimeter(p, rng, broken=0.03)
    for x in range(3, SW - 3):
        for z in range(3, 19):
            p.put(x, 0, z, 'smooth_stone' if (x // 5 + z // 5) % 2 else 'polished_andesite')
    for x in range(3, SW - 3):
        for z in (2, 19):
            p.put(x, 1, z, 'iron_bars' if x % 3 else 'andesite_wall', **({} if x % 3 else {'up': 'true', 'north': 'none', 'south': 'none', 'east': 'none', 'west': 'none', 'waterlogged': 'false'}))
    gap = rng.randint(10, 46)
    for x in range(gap, gap + 3):
        p.put(x, 1, 19, 'air')
    for cx in range(6, SW - 5, 5):
        for cz in (6, 12):
            if rng.random() < 0.88:
                cask(p, cx, cz, rng)
            else:
                for dx in range(-1, 2):
                    for dz in range(-1, 2):
                        p.put(cx + dx, 0, cz + dz, 'black_concrete')
                p.mod('debris', cx, 1, cz, 'north')
    tipped = rng.randint(8, 50)
    for x in range(tipped, tipped + 5):
        for y in (1, 2, 3):
            for z in (15, 16, 17):
                if not (y in (1, 3) and z in (15, 17)):
                    p.put(x, y, z, 'light_gray_concrete')
    glow_spot(p, tipped + 6, 16, rng, 1.4)
    p.mod('corpse_irradiated', tipped + 7, 1, 17, 'west')
    p.mod('radiation_sign', 5, 2, 19 + 1, 'south')
    p.mod('radiation_sign', SW - 6, 2, 19 + 1, 'south')
    sign_post(p, 30, 21, 'south', sign='banner_biohazard', h=3)
    for x in (12, 30, 48):
        p.mod('searchlight', x, 1, 21, 'north', lit='true' if rng.random() < 0.4 else 'false')
    p.chest(rng.randint(8, 50), 1, 22, 'north', DEPOT_LOOT)
    sector_jig(p, DEPOT_JIG)
    return finish(p, 0.1)


def depot_ponds(seed):
    p = Zone('waste_depot', 'ponds', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    perimeter(p, rng, broken=0.05)
    sink(p)
    g = p.base
    for k, (x0, x1) in enumerate(((4, 24), (30, 50))):
        z0, z1 = 4, 17
        pit(p, x0, z0, x1, z1, DEPTH, wall='light_gray_concrete', floor='lime_terracotta', water=True)
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                p.put(x, g + 1, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                p.put(x, g + 1, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1, 4):
                p.put(x + rng.randint(0, 1), g - DEPTH, z, 'verdant_froglight', axis='y')
        sign_post(p, (x0 + x1) // 2, z1 + 2, 'south')
    hx, hz = 52, 6
    shell_box(p, hx, hz, hx + 5, hz + 6, g, 5, 'white_terracotta', floor='smooth_stone', roof='smooth_stone_slab', stripe='gray_concrete')
    p.put(hx + 2, g + 1, hz + 6, 'air')
    p.put(hx + 2, g + 2, hz + 6, 'air')
    p.put(hx + 3, g + 1, hz + 6, 'air')
    p.put(hx + 3, g + 2, hz + 6, 'air')
    window_col(p, hz, hz + 6, hx, g + 3, 3)
    p.mod('generator', hx + 2, g + 1, hz + 2, 'south')
    p.mod('control_panel', hx + 4, g + 1, hz + 1, 'south')
    p.put(hx + 1, g + 1, hz + 4, 'cauldron')
    p.chest(hx + 4, g + 1, hz + 4, 'west', DEPOT_LOOT)
    for x in range(25, 30):
        p.put(x, g + 1, 10, 'polished_basalt', axis='x')
    for x in range(hx - 3, hx):
        p.put(x, g + 1, 9, 'polished_basalt', axis='x')
    for x, z in ((26, 20), (40, 21), (12, 21)):
        p.tree(x, z, 4, y=g, leaves='oak_leaves', log='stripped_oak_log') if rng.random() < 0.5 else p.put(x, g + 1, z, 'dead_bush')
    p.mod('corpse_hazmat', rng.randint(6, 48), g + 1, 19, 'east')
    p.mod('street_lamp', 27, g + 1, 2, 'south', lit='true' if rng.random() < 0.5 else 'false')
    sector_jig(p, DEPOT_JIG)
    return finish(p, 0.18, weather=False)


def depot_gate(seed):
    p = Zone('waste_depot', 'gatehouse', SW, 16, SD, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    gate = (27, 33)
    perimeter(p, rng, gap=gate, broken=0.02)
    for x in range(gate[0], gate[1] + 1):
        for z in range(0, SD):
            p.put(x, 0, z, 'gray_concrete' if (x + z) % 5 else 'light_gray_concrete')
    for x in (gate[0] - 1, gate[1] + 1):
        for y in range(1, 5):
            p.put(x, y, 0, 'yellow_concrete' if y % 2 else 'black_concrete')
    for x in range(gate[0], gate[0] + 4):
        p.put(x, 2, 1, 'red_concrete' if x % 2 else 'white_concrete')
    p.put(gate[0] - 1, 1, 1, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    for x, z in ((gate[0] + 1, 3), (gate[1] - 1, 4)):
        p.mod('czech_hedgehog', x, 1, z, 'north')
    for x in range(gate[0] - 6, gate[0] - 1):
        p.mod('sandbag', x, 1, 3, 'north')
    for x in range(gate[1] + 2, gate[1] + 7):
        p.mod('sandbag', x, 1, 3, 'north')
    tx, tz = gate[1] + 6, 8
    for y in range(1, 9):
        for dx, dz in ((0, 0), (3, 0), (0, 3), (3, 3)):
            p.put(tx + dx, y, tz + dz, 'spruce_log', axis='y') if y < 8 else None
    for dx in range(-1, 5):
        for dz in range(-1, 5):
            p.put(tx + dx, 8, tz + dz, 'spruce_planks')
            if dx in (-1, 4) or dz in (-1, 4):
                p.put(tx + dx, 9, tz + dz, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
    for dx in range(0, 4):
        for dz in range(0, 4):
            p.put(tx + dx, 11, tz + dz, 'spruce_slab', type='bottom', waterlogged='false')
    for dx, dz in ((-1, -1), (4, -1), (-1, 4), (4, 4)):
        p.put(tx + dx, 10, tz + dz, 'spruce_fence', north='false', south='false', east='false', west='false', waterlogged='false')
    for y in range(1, 9):
        p.put(tx + 1, y, tz + 4, 'ladder', facing='south', waterlogged='false')
    p.put(tx + 1, 8, tz + 4, 'air')
    p.mod('searchlight', tx + 1, 9, tz + 1, 'north', lit='true')
    p.mod('corpse_soldier_sitting', tx + 2, 9, tz + 2, 'north')
    gx, gz = gate[0] - 9, 6
    shell_box(p, gx, gz, gx + 6, gz + 5, 0, 4, 'light_gray_concrete', floor='smooth_stone', roof='smooth_stone_slab', stripe='yellow_concrete')
    window_row(p, gx, gx + 6, gz, 2, 2)
    p.put(gx + 6, 1, gz + 3, 'air')
    p.put(gx + 6, 2, gz + 3, 'air')
    p.mod('metal_table', gx + 2, 1, gz + 1)
    p.mod('computer_monitor', gx + 2, 2, gz + 1, 'south', lit='false')
    p.mod('radio_station', gx + 3, 1, gz + 1, 'south') if False else None
    p.mod('metal_chair', gx + 2, 1, gz + 2, 'north')
    p.tall('weapon_rack', gx + 1, 1, gz + 4, 'east')
    p.chest(gx + 5, 1, gz + 4, 'north', DEPOT_LOOT)
    p.mod('corpse_soldier', gx + 4, 1, gz + 2, 'west')
    p.blood(gx + 3, 1, gz + 3)
    p.vehicle('military_truck', 12, 1, 12, 'east')
    p.vehicle(rng.choice(['military_jeep', 'offroad_tan']), 47, 1, 18, 'west')
    for x in range(4, SW - 4, 3):
        if rng.random() < 0.4:
            p.mod('concrete_barrier', x, 1, 22, 'north')
    for x in (gate[0] - 2, gate[1] + 2):
        sign_post(p, x, 2, 'south', sign='banner_quarantine', h=3)
    p.mod('radiation_sign', gate[0] - 1, 3, 1, 'south')
    p.mod('radiation_sign', gate[1] + 1, 3, 1, 'south')
    for _ in range(6):
        x, z = rng.randint(3, SW - 4), rng.randint(14, SD - 2)
        if p.free(x, 1, z):
            p.mod(rng.choice(['shell_casings', 'debris', 'traffic_cone', 'jerry_can']), x, 1, z, rng.choice(HORIZ))
    lamp_post(p, gate[0] - 2, 6, 'east', True)
    lamp_post(p, gate[1] + 2, 15, 'west', rng.random() < 0.5)
    sector_jig(p, DEPOT_JIG)
    return finish(p, 0.15)


def depot_dock(seed):
    p = Zone('waste_depot', 'dock', SW, 14, SD, seed)
    rng = p.R
    p.ground(ground_fn('depot', seed))
    perimeter(p, rng, broken=0.03)
    x0, x1 = 6, 46
    for x in range(x0, x1 + 1):
        for z in range(3, 9):
            for y in range(0, 2):
                p.put(x, y, z, 'light_gray_concrete' if y == 1 and z == 8 else 'gray_concrete')
            p.put(x, 2, z, 'air')
        if (x - x0) % 8 == 4:
            for y in range(2, 6):
                p.put(x, y, 3, 'gray_concrete')
            for z in range(3, 9):
                p.put(x, 6, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
        p.put(x, 1, 9, 'yellow_concrete' if x % 2 else 'black_concrete')
    for x in range(x0, x1 + 1):
        for z in range(3, 9):
            if (x, 6, z) not in p.blocks and x % 8 != 4:
                p.put(x, 6, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for bay in range(x0 + 2, x1 - 2, 8):
        p.vehicle(rng.choice(['military_truck', 'truck_cab', 'truck_cab']), bay + 1, 1, 15, 'north')
        for _ in range(3):
            x, z = bay + rng.randint(0, 5), rng.randint(4, 7)
            if p.free(x, 2, z):
                p.mod(rng.choice(['waste_drum', 'hazard_barrel']), x, 2, z, rng.choice(HORIZ))
    for _ in range(6):
        x, z = rng.randint(4, SW - 5), rng.randint(19, SD - 2)
        if p.free(x, 1, z):
            p.mod(rng.choice(['waste_drum', 'hazard_barrel']), x, 1, z, rng.choice(HORIZ))
            if rng.random() < 0.5:
                p.put(x + 1, 0, z, 'lime_terracotta')
    p.chest(rng.randint(8, 44), 2, 4, 'south', DEPOT_LOOT)
    p.mod('corpse_soldier', rng.randint(8, 44), 1, 12, 'east')
    for x in range(52, 57):
        for z in range(3, 12):
            p.put(x, 0, z, 'gravel')
    p.vehicle('ambulance', 54, 1, 5, 'south')
    sector_jig(p, DEPOT_JIG)
    return finish(p, 0.12)


SITES = {
    'scrapyard': {
        'hubs': [scrap_hub],
        'sectors': [('car_stacks', scrap_cars, 3), ('crusher', scrap_crusher, 2), ('office', scrap_office, 2),
                    ('tires', scrap_tires, 2), ('containers', scrap_containers, 2), ('bays', scrap_bays, 2)],
        'jig': SCRAP_JIG,
    },
    'waste_depot': {
        'hubs': [depot_hub],
        'sectors': [('trenches', depot_trenches, 3), ('warehouse', depot_warehouse, 2), ('casks', depot_casks, 2),
                    ('ponds', depot_ponds, 2), ('gatehouse', depot_gate, 2), ('dock', depot_dock, 2)],
        'jig': DEPOT_JIG,
    },
}
VARIANTS = 2


def pool_json(site, elements, fallback='minecraft:empty'):
    return {'fallback': fallback, 'elements': [{'weight': w, 'element': {
        'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:%s/%s' % (site, n),
        'processors': 'minecraft:empty', 'projection': 'rigid'}} for n, w in elements]}


def build(site, base_seed):
    spec = SITES[site]
    sdir = os.path.join(DATA, 'structure', site)
    pdir = os.path.join(DATA, 'worldgen/template_pool', site)
    shutil.rmtree(sdir, ignore_errors=True)
    shutil.rmtree(pdir, ignore_errors=True)
    pieces = {}
    hubs = []
    for i, fn in enumerate(spec['hubs']):
        for v in range(VARIANTS):
            name = 'hub_%d' % (i * VARIANTS + v)
            pieces[name] = fn(base_seed + 10 * i + v)
            hubs.append((name, 1))
    sectors = []
    for k, (name, fn, w) in enumerate(spec['sectors']):
        for v in range(VARIANTS):
            n = '%s_%d' % (name, v)
            pieces[n] = fn(base_seed + 100 + k * 10 + v)
            sectors.append((n, w))
    for name, p in pieces.items():
        p.save(os.path.join(sdir, name + '.nbt'))
    os.makedirs(pdir, exist_ok=True)
    json.dump(pool_json(site, hubs), open(os.path.join(pdir, 'start.json'), 'w'), indent=2)
    json.dump(pool_json(site, sectors), open(os.path.join(pdir, 'sectors.json'), 'w'), indent=2)
    return pieces, hubs, sectors


def mc_rot(x, z, r):
    return [(x, z), (-z, x), (-x, -z), (z, -x)][r]


def assemble(pieces, hubs, sectors, seed):
    rng = random.Random(seed)
    hub = pieces[rng.choice(hubs)[0]]
    comp = Struct(HUB + 2 * SD, 34, HUB + 2 * SD)
    ox = oz = SD
    for (x, y, z), b in hub.blocks.items():
        if b[0] != 'jigsaw':
            comp.blocks[(x + ox, y + DEPTH, z + oz)] = b
    bag = [n for n, w in sectors for _ in range(w)]
    c = HUB // 2
    for r, (tx, tz) in enumerate([(c, -1), (HUB, c), (c, HUB), (-1, c)]):
        piece = pieces[rng.choice(bag)]
        jx, jz = mc_rot(JX, SD - 1, r)
        dy = piece.base
        for (x, y, z), b in piece.blocks.items():
            if b[0] == 'jigsaw':
                continue
            rx, rz = mc_rot(x, z, r)
            props = dict(b[1])
            if 'facing' in props and props['facing'] in FACINGS:
                props['facing'] = FACINGS[(FACINGS.index(props['facing']) + r) % 4]
            comp.blocks[(rx - jx + tx + ox, y - dy + DEPTH, rz - jz + tz + oz)] = (b[0], props)
    return comp


if __name__ == '__main__':
    os.makedirs(PREV, exist_ok=True)
    for site, seed in (('scrapyard', 52000), ('waste_depot', 53000)):
        pieces, hubs, sectors = build(site, seed)
        worldgen(site, 2, 80, 3, adaptation='beard_thin')
        loot(site)
        for s in (1, 2):
            comp = assemble(pieces, hubs, sectors, s)
            comp.render(os.path.join(PREV, '%s_%d.png' % (site, s)), yaw=-35, pitch=40, scale=11, size=(1900, 1400))
        print(site, len(pieces), 'pieces')
