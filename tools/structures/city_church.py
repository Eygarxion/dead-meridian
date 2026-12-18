import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from city_full import FULL, STAINED, lot, remains
from city_lib import CITY_LOOT, ground, interior_decay, rubble_heap, shatter, tree, tufts, vines
from kit import HORIZ

WALL = 'stone_bricks'
TRIM = 'polished_andesite'
ROOF = 'deepslate_tile_stairs'
ROOF_FULL = 'deepslate_tiles'
NX0, NX1 = 11, 25
NZ0, NZ1 = 7, 27
WALL_TOP = 10
CX = (NX0 + NX1) // 2
TX0, TZ0 = 26, 22
TS = 7
TOWER_TOP = 22


def brick(p, salt=0):
    r = p.R.random()
    if r < 0.12:
        return 'mossy_stone_bricks'
    if r < 0.2:
        return 'cracked_stone_bricks'
    return WALL


def lancet(p, x, z, along_x, y0=3, y1=8):
    for y in range(y0, y1 + 1):
        p.set(x, y, z, p.R.choice(STAINED) if y < y1 else p.R.choice(STAINED))
    for side in (-1, 1):
        sx, sz = (x + side, z) if along_x else (x, z + side)
        for y in range(y0, y1 - 1):
            p.set(sx, y, sz, p.R.choice(STAINED))
        facing = ('west' if side > 0 else 'east') if along_x else ('north' if side > 0 else 'south')
        p.set(sx, y1 - 1, sz, 'stone_brick_stairs', facing=facing, half='top', shape='straight', waterlogged='false')
    p.set(x, y1 + 1, z, 'chiseled_stone_bricks')


def nave(p):
    for x in range(NX0, NX1 + 1):
        for z in range(NZ0, NZ1 + 1):
            edge = x in (NX0, NX1) or z in (NZ0, NZ1)
            ground(p, x, 0, z, 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
            for y in range(1, WALL_TOP + 1):
                if edge:
                    p.set(x, y, z, TRIM if y in (1, WALL_TOP) else brick(p))
                else:
                    p.set(x, y, z, None)
    for z in range(NZ0 + 3, NZ1 - 1, 4):
        lancet(p, NX0, z, False)
        lancet(p, NX1, z, False)
    for z in range(NZ0 + 1, NZ1, 4):
        for x, f in ((NX0 - 1, 'west'), (NX1 + 1, 'east')):
            for y in range(1, 8):
                p.set(x, y, z, WALL if y < 7 else TRIM)
            p.set(x, 8, z, 'stone_brick_stairs', facing='east' if f == 'west' else 'west', half='bottom', shape='straight', waterlogged='false')
            ox = x - 1 if f == 'west' else x + 1
            for y in range(1, 5):
                p.set(ox, y, z, WALL)
            p.set(ox, 5, z, 'stone_brick_stairs', facing='east' if f == 'west' else 'west', half='bottom', shape='straight', waterlogged='false')
    half = (NX1 - NX0) // 2 + 1
    for i in range(half + 1):
        y = WALL_TOP + 1 + i
        for z in range(NZ0 - 1, NZ1 + 2):
            xl, xr = NX0 - 1 + i, NX1 + 1 - i
            if xl < xr:
                p.set(xl, y, z, ROOF, facing='east', half='bottom', shape='straight', waterlogged='false')
                p.set(xr, y, z, ROOF, facing='west', half='bottom', shape='straight', waterlogged='false')
                if i > 0:
                    p.set(xl, y - 1, z, 'dark_oak_planks') if z in (NZ0 - 1, NZ1 + 1) or NZ0 < z < NZ1 else None
                    p.set(xr, y - 1, z, 'dark_oak_planks') if z in (NZ0 - 1, NZ1 + 1) or NZ0 < z < NZ1 else None
            elif xl == xr:
                p.set(xl, y, z, ROOF_FULL)
        for x in range(NX0 + i, NX1 - i + 1):
            for z in (NZ0, NZ1):
                p.set(x, y, z, brick(p))
    for i in range(1, half):
        y = WALL_TOP + i
        for x in range(NX0 + i, NX1 - i + 1):
            for z in range(NZ0 + 1, NZ1):
                if p.get(x, y, z) is None and (x - NX0) % 4 == 2 and z % 4 == 1 and i == half - 1:
                    p.set(x, y, z, 'dark_oak_log', axis='z')
    for z in range(NZ0 + 1, NZ1):
        p.set(CX, WALL_TOP + half - 1, z, 'dark_oak_log', axis='z')
    rose(p)
    portal(p)


def rose(p):
    cy = WALL_TOP + 3
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = math.hypot(dx, dy)
            x, y = CX + dx, cy + dy
            if d <= 2.3:
                p.set(x, y, NZ1, 'black_stained_glass_pane' if (dx == 0 or dy == 0) and d > 0.5 else p.R.choice(STAINED))
            elif d <= 3.3:
                p.set(x, y, NZ1, 'chiseled_stone_bricks' if (dx + dy) % 2 == 0 else TRIM)


def portal(p):
    for x in range(CX - 1, CX + 2):
        for y in range(1, 5):
            p.set(x, y, NZ1, None)
    p.set(CX - 1, 5, NZ1, 'stone_brick_stairs', facing='east', half='top', shape='straight', waterlogged='false')
    p.set(CX + 1, 5, NZ1, 'stone_brick_stairs', facing='west', half='top', shape='straight', waterlogged='false')
    p.set(CX, 5, NZ1, None)
    p.set(CX, 6, NZ1, 'chiseled_stone_bricks')
    for x in (CX - 2, CX + 2):
        for y in range(1, 7):
            p.set(x, y, NZ1 + 1, TRIM if y < 6 else 'stone_brick_stairs', **({'facing': 'north', 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'} if y == 6 else {}))
    for x in range(CX - 1, CX + 2):
        p.set(x, 7, NZ1 + 1, 'stone_brick_slab', type='bottom', waterlogged='false')
    p.door(CX - 1, 1, NZ1, 'south', open_=True, block='dark_oak_door', hinge='left')
    p.door(CX + 1, 1, NZ1, 'south', open_=False, block='dark_oak_door', hinge='right')
    for k, z in enumerate((NZ1 + 2, NZ1 + 3)):
        for x in range(CX - 3, CX + 4):
            p.set(x, 0, z, 'stone_bricks')
    for x in range(CX - 2, CX + 3):
        p.set(x, 1, NZ1 + 2, 'stone_brick_stairs', facing='north', half='bottom', shape='straight', waterlogged='false') if x != CX + 1 else None
    p.mod('wooden_barricade', CX, 1, NZ1 - 1, 'south')


def apse(p):
    cz = NZ0
    r = 6
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, 1):
            d = math.hypot(dx, dz)
            x, z = CX + dx, cz + dz
            if d <= r + 0.5:
                ground(p, x, 0, z, 'polished_andesite' if d > 2 else 'smooth_quartz')
                for y in range(1, 9):
                    if d > r - 0.5:
                        p.set(x, y, z, TRIM if y in (1, 8) else brick(p))
                    elif dz < 0:
                        p.set(x, y, z, None)
            for k in range(0, r + 1):
                rr = r + 0.5 - k
                if d <= rr + 0.5 and dz <= 0 and p.get(x, 9 + k, z) is None:
                    outer = d > rr - 0.5
                    p.set(x, 9 + k, z, 'deepslate_tile_slab' if outer and k < r else ROOF_FULL, **({'type': 'top', 'waterlogged': 'false'} if outer and k < r else {}))
    for dx in (-3, 0, 3):
        z = cz - int(math.sqrt(max(0, r * r - dx * dx)))
        for y in range(3, 7):
            p.set(CX + dx, y, z, p.R.choice(STAINED))
    for x in range(NX0 + 1, NX1):
        for y in range(1, WALL_TOP):
            if abs(x - CX) <= 4 and y <= 8:
                p.set(x, y, NZ0, None)
    for x in range(CX - 5, CX + 6):
        p.set(x, 9, NZ0, 'stone_brick_stairs', facing='north', half='top', shape='straight', waterlogged='false') if abs(x - CX) == 5 else p.set(x, 9, NZ0, TRIM)


def tower(p):
    x0, z0 = TX0, TZ0
    x1, z1 = x0 + TS - 1, z0 + TS - 1
    belfry = range(16, 20)
    for y in range(0, TOWER_TOP + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                corner = x in (x0, x1) and z in (z0, z1)
                edge = x in (x0, x1) or z in (z0, z1)
                mid = (x == x0 + 3) or (z == z0 + 3)
                if y == 0:
                    ground(p, x, 0, z, 'stone_bricks')
                    continue
                if edge:
                    if y in belfry and not corner and (x0 + 2 <= x <= x1 - 2 or z0 + 2 <= z <= z1 - 2):
                        p.set(x, y, z, None)
                    elif y == belfry[-1] + 1 and not corner and mid:
                        p.set(x, y, z, 'chiseled_stone_bricks')
                    elif y in (6, 12, belfry[0] - 1, TOWER_TOP):
                        p.set(x, y, z, TRIM)
                    elif (y in (4, 9) and mid):
                        p.set(x, y, z, p.R.choice(STAINED))
                    else:
                        p.set(x, y, z, brick(p))
                elif y in (6, 12, belfry[0] - 1):
                    p.set(x, y, z, 'dark_oak_planks')
                else:
                    p.set(x, y, z, None)
        if 1 <= y < TOWER_TOP - 2:
            for x, z in ((x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x0 - 1, z1 + 1), (x1 + 1, z1 + 1)):
                if y < 8 - (2 if z == z0 - 1 else 0) and p.get(x, y, z) is None:
                    p.set(x, y, z, WALL)
    for y in range(1, belfry[0] - 1):
        p.set(x0 + 1, y, z0 + 1, 'ladder', facing='east', waterlogged='false')
    for y in (6, 12):
        p.set(x0 + 1, y, z0 + 1, 'ladder', facing='east', waterlogged='false')
    p.set(x0 + 1, belfry[0] - 1, z0 + 1, 'ladder', facing='east', waterlogged='false')
    p.set(x0 + 3, belfry[-1], z0 + 3, 'bell', attachment='ceiling', facing='north', powered='false')
    for x in range(x0 + 2, x0 + 5):
        for z in range(z0 + 2, z0 + 5):
            p.set(x, belfry[-1] + 1, z, 'dark_oak_planks')
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(TOWER_TOP + 1, TOWER_TOP + 4):
            p.set(x, y, z, 'stone_brick_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        p.set(x, TOWER_TOP + 4, z, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    cx, cz = x0 + 3, z0 + 3
    for h in range(0, 13):
        half = max(0, 3 - h // 3)
        y = TOWER_TOP + 1 + h
        for x in range(cx - half, cx + half + 1):
            for z in range(cz - half, cz + half + 1):
                edge = abs(x - cx) == half or abs(z - cz) == half
                if half and edge and h % 3 == 2:
                    f = 'north' if z == cz - half else 'south' if z == cz + half else 'west' if x == cx - half else 'east'
                    if abs(x - cx) == half and abs(z - cz) == half:
                        p.set(x, y, z, ROOF_FULL)
                    else:
                        p.set(x, y, z, ROOF, facing={'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[f], half='bottom', shape='straight', waterlogged='false')
                else:
                    p.set(x, y, z, ROOF_FULL)
    for y in range(TOWER_TOP + 14, TOWER_TOP + 16):
        p.set(cx, y, cz, 'deepslate_tile_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    p.set(cx, TOWER_TOP + 16, cz, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    for y in range(1, 4):
        p.set(x0, y, z0 + 3, None)
        p.set(x0, y, z0 + 2, None) if y < 3 else None


def interior(p):
    y = 1
    for x in (NX0 + 3, NX1 - 3):
        for z in range(NZ0 + 2, NZ1 - 1, 4):
            for yy in range(1, WALL_TOP + 1):
                p.set(x, yy, z, TRIM if yy in (1, WALL_TOP) else 'stone_brick_wall', **({} if yy in (1, WALL_TOP) else {'up': 'true', 'north': 'none', 'south': 'none', 'east': 'none', 'west': 'none', 'waterlogged': 'false'}))
            for yy in (WALL_TOP - 1,):
                for dx in (-1, 1):
                    p.set(x + dx, yy, z, 'stone_brick_stairs', facing='east' if dx < 0 else 'west', half='top', shape='straight', waterlogged='false')
    for z in range(NZ0 + 3, NZ1 - 3, 2):
        for x in list(range(NX0 + 1, CX - 1)) + list(range(CX + 2, NX1)):
            if x in (NX0 + 3, NX1 - 3) or p.chance(0.18):
                continue
            if p.chance(0.1):
                p.set(x, y, z, 'dark_oak_slab', type='bottom', waterlogged='false')
                continue
            p.set(x, y, z, 'dark_oak_stairs', facing='south', half='bottom', shape='straight', waterlogged='false')
    for z in range(NZ0 + 1, NZ1):
        for x in (CX - 1, CX, CX + 1):
            if p.chance(0.85):
                p.put(x, y, z, 'red_carpet')
    for x in range(CX - 2, CX + 3):
        p.set(x, 1, NZ0 - 3, 'polished_andesite_slab', type='top', waterlogged='false') if abs(x - CX) < 2 else p.set(x, 1, NZ0 - 3, TRIM)
    p.set(CX - 1, 2, NZ0 - 3, 'candle', candles='3', lit='false', waterlogged='false')
    p.set(CX + 1, 2, NZ0 - 3, 'candle', candles='2', lit='false', waterlogged='false')
    p.set(CX, 2, NZ0 - 3, 'lectern', facing='south', has_book='false', powered='false')
    for x, z in ((CX - 4, NZ0 + 6), (CX + 4, NZ0 + 6), (CX - 4, NZ0 + 14), (CX + 4, NZ0 + 14)):
        for yy in range(WALL_TOP - 1, WALL_TOP + 3):
            if p.get(x, yy, z) is None:
                p.set(x, yy, z, 'chain', axis='y', waterlogged='false')
        p.set(x, WALL_TOP - 2, z, 'lantern', hanging='true', waterlogged='false')
    for x, z in ((NX0 + 1, NZ0 + 1), (NX1 - 1, NZ0 + 1)):
        p.place('military_cot', x, 1, z + 1, 'south')
    p.chest(NX0 + 1, 1, NZ0 + 4, 'east', CITY_LOOT)
    p.keep.add((NX0 + 1, 1, NZ0 + 4))
    p.set(CX + 3, 1, NZ0 - 1, 'campfire', facing='north', lit='false', signal_fire='false', waterlogged='false')
    p.mod('blood_writing_help', NX1 - 1, 3, NZ0 + 9, 'west')
    p.keep.add((NX1 - 1, 3, NZ0 + 9))
    p.mod('wooden_barricade', NX0 + 1, 4, NZ0 + 11, 'east')


def collapse(p):
    cz = p.R.randint(NZ0 + 8, NZ1 - 8)
    cx = CX + p.R.choice([-3, 3])
    for x in range(NX0 - 1, NX1 + 2):
        for z in range(NZ0 + 1, NZ1):
            for y in range(WALL_TOP, WALL_TOP + 12):
                d = math.hypot((x - cx) * 0.8, z - cz)
                if d < 3.6 + p.R.random() * 1.2:
                    if p.get(x, y, z) not in (None,) and (x, y, z) not in p.keep:
                        p.set(x, y, z, None)
    for x in range(cx - 4, cx + 5):
        if NX0 < x < NX1:
            for y in range(WALL_TOP - 2, WALL_TOP + 1):
                if p.chance(0.5) and x in (NX0 + 1, NX1 - 1):
                    p.set(x, y, cz, None)
    rubble_heap(p, cx, cz, 3, 3, 2)
    for _ in range(6):
        x, z = cx + p.R.randint(-4, 4), cz + p.R.randint(-4, 4)
        if NX0 < x < NX1 and NZ0 < z < NZ1 and p.get(x, 1, z) is None:
            p.set(x, 1, z, p.R.choice(['dark_oak_planks', 'deepslate_tile_slab', 'cobblestone']), **({'type': 'bottom', 'waterlogged': 'false'} if 'slab' in 'deepslate_tile_slab' and False else {}))


def churchyard(p):
    for z in range(1, FULL - 1):
        if p.chance(0.85):
            p.set(1, 1, z, 'iron_bars')
        if p.chance(0.85) and abs(z - 16) > 1:
            p.set(9, 1, z, 'iron_bars')
    for x in range(1, 10):
        if p.chance(0.85):
            p.set(x, 1, 1, 'iron_bars')
            p.set(x, 1, FULL - 2, 'iron_bars')
    for x in range(2, 9):
        for z in range(2, FULL - 2):
            ground(p, x, 0, z, 'grass_block' if p.chance(0.75) else p.R.choice(['coarse_dirt', 'podzol']))
    for x in (3, 6):
        for z in range(4, FULL - 4, 3):
            if not p.chance(0.85):
                continue
            kind = p.R.random()
            if kind < 0.5:
                p.set(x, 1, z, p.R.choice(['stone_brick_wall', 'mossy_stone_brick_wall', 'cobblestone_wall']), up='true', north='none', south='none', east='none', west='none', waterlogged='false')
                p.set(x, 2, z, 'stone_brick_slab', type='bottom', waterlogged='false') if p.chance(0.5) else None
            elif kind < 0.8:
                p.set(x, 1, z, p.R.choice(['andesite', 'stone', 'polished_andesite']))
                p.set(x, 2, z, 'stone_button', face='floor', facing='north', powered='false') if p.chance(0.3) else None
            else:
                ground(p, x, 0, z + 1, 'coarse_dirt')
                ground(p, x, 0, z + 2, 'coarse_dirt')
                if p.chance(0.5):
                    p.set(x, 0, z + 1, None)
                    p.set(x, -0, z + 1, 'mud')
            for dz in (1, 2):
                if p.get(x, 0, z + dz) in ('grass_block',) and p.chance(0.4):
                    ground(p, x, 0, z + dz, 'podzol')
    tree(p, 5, 30, 6, dead=True)
    tree(p, 4, 9, 5, dead=True)
    p.set(5, 1, 17, 'lantern', hanging='false', waterlogged='false') if p.get(5, 1, 17) is None else None


def yard(p):
    for z in range(NZ1 + 2, FULL):
        for x in range(CX - 1, CX + 2):
            ground(p, x, 0, z, 'stone_bricks' if p.chance(0.7) else 'gravel')
    for x in range(NX0, NX1 + 1):
        for z in range(0, 3):
            ground(p, x, 0, z, 'grass_block' if p.chance(0.6) else 'coarse_dirt')
    p.place('trash_bin', NX1 + 2, 1, FULL - 3, 'west')
    p.place('wooden_bench', NX0 - 2, 1, NZ1 + 4, 'east')
    tree(p, 31, 4, 7)
    tree(p, 31, 12, 5, dead=True)


def church():
    p = lot('church', 44, 9411)
    churchyard(p)
    yard(p)
    nave(p)
    apse(p)
    tower(p)
    interior(p)
    collapse(p)
    remains(p, NX0 + 1, NZ0 + 1, NX1 - 1, NZ1 - 1, corpses=3, blood=4, papers=3)
    shatter(p, 0.25)
    interior_decay(p, NX0, 1, NZ0, NX1, WALL_TOP, NZ1)
    vines(p, 0.03, longest=6)
    tufts(p, 0.35)
    return p


if __name__ == '__main__':
    p = church()
    print(p.write(preview=False))
    p.render('/home/claude/prev/structures/church_new_a.png', yaw=-35, pitch=22, scale=13, size=(1500, 1300))
    p.render('/home/claude/prev/structures/church_new_b.png', yaw=145, pitch=22, scale=13, size=(1500, 1300))
