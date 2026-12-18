import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import arch
from arch import Grid, Site, furnish
from kit import DATA, HORIZ, OPP, PREV, STEP, Struct, full

M = 'deadmeridian:'
ROOT = 'burn_pit/'
NS = 'deadmeridian:'
W, D, G = 81, 101, 13
SY = G + 66
PX0, PX1, PZ0, PZ1 = 12, 68, 24, 72
T_ROOF, S_ROOF, P_ROOF, M_ROOF = G + 16, G + 18, G + 30, G + 26
GLASS = 'light_gray_stained_glass'
RUST = ['brown_terracotta', 'orange_terracotta', 'red_terracotta', 'gray_terracotta', 'light_gray_terracotta', 'polished_basalt', 'smooth_basalt', 'tuff',
        'cyan_terracotta', M + 'scrap_bale', M + 'scrap_bale', M + 'rusted_panel']
ASH = [M + 'ash_block', M + 'ash_block', M + 'ash_block', 'light_gray_concrete_powder', 'gray_concrete_powder']
RUBBLE = [M + 'corrugated_panel', M + 'rusted_panel', 'polished_deepslate', M + 'sooty_concrete', 'cobbled_deepslate', 'gray_concrete']
LOOT = 'deadmeridian:chests/city'
RARE = 'deadmeridian:chests/boss_arena'


def roof_at(x, z):
    if z > PZ1:
        return T_ROOF
    if z < PZ0:
        return M_ROOF
    if x < PX0 or x > PX1:
        return S_ROOF
    return P_ROOF


def in_pit(x, z):
    return PX0 < x < PX1 and PZ0 < z < PZ1


def facade(p, x, y, z, k, bands=(9, 10)):
    dy = y - G
    if k % 8 == 0:
        return 'gray_concrete' if dy <= 3 else 'light_gray_concrete'
    if dy <= 3:
        return M + 'sooty_concrete' if p.n(k, y, 3, 3) > 0.6 else 'gray_concrete'
    if dy in bands:
        return None if p.n(k, y, 1, 9) > 0.72 else GLASS
    return M + 'rusted_panel' if p.n(k, y, 2, 5) > 0.78 else M + 'corrugated_panel'


def heap(p, cx, cz, r, h, base, mats, seed=0, clip=None):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            if clip and not clip(x, z):
                continue
            d = math.hypot(x - cx, z - cz) / r
            height = int(round(h * (1 - d * d) + (p.n(x, z, 2.5, seed + 17) - 0.5) * 2.2))
            if d > 1.05 or height <= 0:
                continue
            for y in range(base, base + height):
                if p.get(x, y, z) is None and (x, y, z) not in p.keep:
                    p.set(x, y, z, p.R.choice(mats))
            p.no_furniture.add((x, z))


def truss(p, y, x0, x1, z, depth=3):
    for x in range(x0, x1 + 1):
        p.set(x, y, z, 'polished_deepslate')
        p.set(x, y - depth, z, 'polished_deepslate')
        if (x - x0) % 6 == 0:
            for dy in range(1, depth):
                p.set(x, y - dy, z, 'polished_deepslate_wall')


def shell(p):
    for x in range(W):
        for z in range(D):
            if not in_pit(x, z):
                n = p.n(x, z, 6, 1)
                p.set(x, G, z, 'gray_concrete' if n > 0.35 else 'light_gray_concrete' if n > 0.2 else M + 'sooty_concrete')
    for x in range(W):
        for z in range(D):
            if in_pit(x, z):
                n = p.n(x, z, 5, 2)
                p.set(x, 0, z, M + 'ash_block' if n > 0.72 else 'gray_concrete' if n > 0.55 else 'cobbled_deepslate' if n < 0.12 else M + 'sooty_concrete')
                continue
            line = x in (PX0, PX1) or z in (PZ0, PZ1)
            for y in range(0, G):
                if line:
                    b = M + 'hazard_block' if y == G - 1 and (x + z) % 2 else M + 'sooty_concrete' if p.n(x + z, y, 4, 7) > 0.42 - y * 0.02 else 'gray_concrete'
                else:
                    b = 'stone'
                p.set(x, y, z, b)
    for x in range(W):
        for z in range(D):
            top = roof_at(x, z)
            outer = x in (0, W - 1) or z in (0, D - 1)
            inner = z in (PZ0, PZ1) or (x in (PX0, PX1) and PZ0 <= z <= PZ1)
            if not (outer or inner):
                continue
            height = max(roof_at(min(W - 1, max(0, x + dx)), min(D - 1, max(0, z + dz))) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
            k = x if z in (0, D - 1, PZ0, PZ1) else z
            for y in range(G + 1, height + 1):
                low = min(roof_at(min(W - 1, max(0, x + dx)), min(D - 1, max(0, z + dz))) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
                if outer or y > low:
                    b = facade(p, x, y, z, k, bands=(9, 10, 22, 23))
                else:
                    b = 'gray_concrete' if k % 8 == 0 or y - G <= 3 else 'light_gray_concrete'
                if b:
                    p.set(x, y, z, b)
            p.set(x, height + 1, z, 'polished_deepslate')
    for x in range(1, W - 1):
        for z in range(1, D - 1):
            top = roof_at(x, z)
            if p.get(x, top, z) is None:
                p.set(x, top, z, M + 'rusted_panel' if p.n(x, z, 3, 11) > 0.8 else M + 'corrugated_panel')
    for z in range(PZ0 + 4, PZ1, 8):
        truss(p, P_ROOF - 1, PX0 + 1, PX1 - 1, z, depth=4)
    for z in range(PZ1 + 4, D - 1, 7):
        truss(p, T_ROOF - 1, 1, W - 2, z)
    for z in range(4, PZ0, 8):
        truss(p, M_ROOF - 1, 1, W - 2, z)


def openings(p):
    shut = {12: 0, 26: 2, 40: 7, 54: 1, 68: 4}
    for cx, closed in shut.items():
        for x in range(cx - 4, cx + 5):
            for y in range(G + 1, G + 9):
                frame = abs(x - cx) == 4 or y == G + 8
                rows = G + 8 - y
                if frame:
                    p.set(x, y, D - 1, M + 'hazard_block')
                elif rows <= closed:
                    p.set(x, y, D - 1, M + 'blast_door' if rows == closed else M + 'metal_panel')
                else:
                    p.set(x, y, D - 1, None)
                    p.keep.add((x, y, D - 1))
    for cx in (19, 29, 39, 49):
        for x in range(cx - 4, cx + 5):
            for y in range(G + 1, G + 9):
                if abs(x - cx) == 4 or y == G + 8:
                    p.set(x, y, PZ1, 'gray_concrete')
                else:
                    p.set(x, y, PZ1, M + 'hazard_block' if y == G + 1 and not (cx == 29 and x > cx) else None)
                    p.keep.add((x, y, PZ1))
        p.mount('hazard_sign', cx - 4, G + 4, PZ1 + 1, 'south')
    for x in range(64, 68):
        for y in range(G + 1, G + 7):
            p.set(x, y, PZ1, None)
            p.keep.add((x, y, PZ1))
    for x in (63, 68):
        for y in range(G + 1, G + 8):
            p.set(x, y, PZ1, M + 'hazard_block')
    for x in range(63, 69):
        p.set(x, G + 7, PZ1, M + 'hazard_block')
    for x in range(65, 68):
        for y in range(G + 1, G + 5):
            p.set(x, y, PZ0, None)
            p.keep.add((x, y, PZ0))
    for x, z in ((40, 0), (0, 86), (W - 1, 86), (0, 12), (W - 1, 12)):
        f = 'north' if z == 0 else 'east'
        p.door(x, G + 1, z, f, open_=p.chance(0.5), block='iron_door')
        for dy in (3, 4):
            p.set(x, G + dy, z, 'gray_concrete')


def pit(p):
    for z in range(25, 31):
        for x in range(13, 68):
            p.set(x, 6, z, M + 'sooty_concrete' if p.n(x, z, 3, 4) > 0.4 else 'gray_concrete')
    for x in range(15, 68, 6):
        for y in range(1, 6):
            p.set(x, y, 30, 'gray_concrete')
        p.no_furniture.add((x, 30))
    for x in range(13, 68):
        if not 14 <= x <= 16:
            p.set(x, 7, 30, 'iron_bars')
    p.flight(14, 36, 0, 6, 'north', width=3, tread='andesite_stairs', deck=M + 'sooty_concrete')
    for i in range(6):
        for x in range(14, 17):
            for y in range(1, i):
                p.set(x, y, 36 - i, M + 'sooty_concrete')
    p.flight(58, 25, 6, 7, 'east', width=3, tread='andesite_stairs', deck=M + 'sooty_concrete')
    for x in range(65, 68):
        for z in range(25, 28):
            p.set(x, G, z, 'gray_concrete')
            for y in range(7, G):
                if x == 67 or z == 25:
                    p.set(x, y, z, 'gray_concrete')
    for z in range(25, 28):
        p.set(64, G, z, None)
    p.flight(64, 59, 0, 13, 'south', width=4, tread='andesite_stairs', deck=M + 'sooty_concrete')
    for i in range(13):
        for x in range(64, 68):
            for y in range(1, i):
                p.set(x, y, 59 + i, M + 'sooty_concrete' if (x + y + i) % 5 else 'gray_concrete')
    furnaces(p)
    for z in range(34, 70, 9):
        for x in (13, 67):
            if x == 67 and z >= 57:
                continue
            for y in range(1, G + 1):
                p.set(x, y, z, 'gray_concrete' if y % 6 else M + 'hazard_block')
            p.no_furniture.add((x, z))
    for px in (29, 51):
        for x in range(px - 1, px + 2):
            for z in range(48, 51):
                for y in range(1, G):
                    p.set(x, y, z, 'gray_concrete' if y not in (1, G - 1) else M + 'sooty_concrete')
                p.no_furniture.add((x, z))
    for x in range(13, 68):
        if 34 <= x <= 46:
            continue
        hang = x in (33, 47)
        for z in range(47, 52):
            if hang and z in (47, 51):
                continue
            p.set(x, G, z, M + 'metal_grate')
            if z in (47, 51) and not hang:
                p.set(x, G + 1, z, 'iron_bars')
    for x, z, y in ((34, 49, G - 1), (34, 50, G - 1), (35, 49, G - 2), (46, 48, G - 1), (46, 49, G - 2)):
        p.set(x, y, z, M + 'metal_grate')
    for z in range(48, 51):
        for x in (PX0, PX1):
            for y in range(G + 1, G + 5):
                p.set(x, y, z, None)
                p.keep.add((x, y, z))
    for x in (13, 67):
        for z in range(25, 72):
            p.set(x, G + 20, z, 'polished_deepslate')
            if z % 8 == 0:
                p.set(x, G + 19, z, 'gray_concrete')
                p.set(x, G + 18, z, 'gray_concrete')
    for z in (40, 42):
        for x in range(13, 68):
            p.set(x, G + 21, z, 'yellow_terracotta' if (x // 3) % 5 else 'black_terracotta')
    for x in (13, 14, 66, 67):
        p.set(x, G + 21, 41, 'yellow_terracotta')
    for x in range(38, 43):
        for z in range(40, 43):
            p.set(x, G + 22, z, M + 'metal_panel' if (x + z) % 2 else M + 'hazard_block')
    p.set(40, G + 21, 41, M + 'metal_panel')
    for y in range(G + 9, G + 21):
        p.set(40, y, 41, 'chain', axis='y', waterlogged='false')
    p.mod('crane_hook', 40, G + 8, 41, 'north')
    for x in (40, 41):
        for z in (41, 42):
            for y in (G + 6, G + 7):
                p.set(x, y, z, M + 'scrap_bale', axis='y')
    heap(p, 20, 64, 7, 5, 1, RUBBLE, seed=3, clip=in_pit)
    heap(p, 56, 40, 6, 4, 1, RUST, seed=5, clip=in_pit)
    heap(p, 18, 44, 5, 3, 1, ASH, seed=7, clip=in_pit)
    heap(p, 44, 66, 6, 4, 1, ASH, seed=9, clip=in_pit)
    heap(p, 34, 34, 4, 2, 1, ASH, seed=11, clip=in_pit)
    heap(p, 60, 34, 4, 3, 7, RUST, seed=13, clip=lambda x, z: 25 <= z <= 29 and 40 <= x <= 56)
    bodies = ['body_bag', 'body_bag', 'body_bag', 'corpse_skeleton', 'corpse_torso', 'corpse_legless', 'corpse_bitten']
    placed = 0
    for _ in range(400):
        a, r = p.R.random() * math.tau, 3 + p.R.random() * 9
        x, z = int(40 + math.cos(a) * r), int(56 + math.sin(a) * r * 0.8)
        if placed < 22 and p.get(x, 1, z) is None and p.get(x, 1, z - 1) is None and full(p.get(x, 0, z)) and full(p.get(x, 0, z - 1)) \
                and (x, 1, z) not in p.keep and (x, 1, z - 1) not in p.keep and (x, z) not in p.no_furniture:
            p.mod(p.R.choice(bodies), x, 1, z, 'north')
            p.keep |= {(x, 1, z), (x, 1, z - 1)}
            placed += 1
    for name, x, z in (('jerry_can', 36, 52), ('jerry_can', 37, 60), ('oil_drum', 45, 52), ('oil_drum', 46, 53), ('jerry_can', 44, 61), ('hazard_barrel', 33, 58),
                       ('corpse_soldier', 30, 45), ('jerry_can', 48, 57), ('oil_drum', 31, 62)):
        if p.get(x, 1, z) is None and (x, 1, z) not in p.keep:
            p.mod(name, x, 1, z, p.R.choice(HORIZ))
            p.keep.add((x, 1, z))
    for _ in range(90):
        x, z = p.R.randint(14, 66), p.R.randint(26, 70)
        if p.get(x, 1, z) is None and full(p.get(x, 0, z)) and (x, 1, z) not in p.keep and (x, z) not in p.no_furniture:
            p.mod(p.R.choice(['debris', 'debris', 'blood_pool', 'dead_leaves', 'shell_casings', 'blood_splatter']), x, 1, z, p.R.choice(HORIZ))
    for z in range(28, 70, 7):
        p.mount('emergency_lamp' if z % 2 else 'wall_light', 13, G - 4, z, 'east')
        p.mount('wall_light' if z % 2 else 'emergency_lamp', 67, G - 4, z, 'west')
    for x in range(18, 64, 9):
        p.mount('emergency_lamp', x, G + 6, 25, 'south')
        p.mount('wall_light', x, G + 12, 71, 'north')
    p.mount('hazard_sign', 62, 3, 71, 'north')
    p.mount('banner_quarantine', 40, G + 3, 25, 'south')
    p.chest(66, 7, 29, 'west', RARE)
    p.chest(14, 1, 26, 'south', LOOT)
    for z in range(PZ0 + 4, PZ1, 8):
        for x in range(18, 66, 12):
            if p.get(x, P_ROOF - 6, z) is None:
                p.lamp(x, P_ROOF - 6, z, flicker=p.chance(0.5))
    for x in range(PX0 + 1, PX1):
        for z in range(PZ0 + 1, PZ1):
            d = ((x - 24) / 9.0) ** 2 + ((z - 60) / 11.0) ** 2 + (p.n(x, z, 3, 21) - 0.5) * 0.5
            if d < 1.0:
                for y in range(P_ROOF - 5, P_ROOF + 1):
                    if p.get(x, y, z) is not None:
                        p.set(x, y, z, None)


def furnaces(p):
    soot = M + 'sooty_concrete'
    for cx in (25, 40, 55):
        for x in range(cx - 3, cx + 4):
            for z in range(10, PZ0 + 1):
                for y in range(0, 7):
                    inner = abs(x - cx) <= 2 and 1 <= y <= 5 and z >= 11
                    if z == PZ0:
                        if abs(x - cx) <= 2 and 1 <= y <= 4:
                            p.set(x, y, z, None)
                            p.keep.add((x, y, z))
                        elif abs(x - cx) <= 3 and y <= 5:
                            p.set(x, y, z, M + 'hazard_block')
                        continue
                    if inner:
                        p.set(x, y, z, None)
                        p.keep.add((x, y, z))
                    elif y == 0:
                        n = p.n(x, z, 2, cx)
                        p.set(x, y, z, M + 'ash_block' if n > 0.55 else M + 'metal_grate' if n < 0.18 else soot)
                    else:
                        p.set(x, y, z, soot if (x + y + z) % 7 else 'cobbled_deepslate')
        for z in range(13, PZ0, 4):
            for side in (-3, 3):
                p.set(cx + side, 2, z, 'orange_stained_glass')
                p.set(cx + side + (1 if side > 0 else -1), 2, z, 'shroomlight')
        for x in (cx - 1, cx + 1):
            p.set(x, 6, PZ0 - 2, 'orange_stained_glass')
            p.set(x, 7, PZ0 - 2, 'shroomlight')
        for dx, dz, name in ((-2, 12, 'corpse_skeleton'), (1, 15, 'body_bag'), (-1, 19, 'corpse_skeleton'), (2, 21, 'body_bag'), (0, 17, 'debris'), (2, 13, 'debris'),
                             (-2, 22, 'debris')):
            if p.chance(0.8):
                p.mod(name, cx + dx, 1, dz, 'north')
                p.keep.add((cx + dx, 1, dz))
        heap(p, cx - 1, 12, 2.2, 2, 1, ASH, seed=cx, clip=lambda x, z, c=cx: abs(x - c) <= 2 and 11 <= z <= 14)
    for x in range(28, 53):
        for z in range(15, 20):
            for y in range(0, 5):
                if any(abs(x - cx) <= 2 for cx in (25, 40, 55)):
                    continue
                if 16 <= z <= 18 and 1 <= y <= 3:
                    p.set(x, y, z, None)
                    p.keep.add((x, y, z))
                elif any(abs(x - cx) == 3 for cx in (25, 40, 55)) and 16 <= z <= 18 and 1 <= y <= 3:
                    p.set(x, y, z, None)
                else:
                    p.set(x, y, z, soot)
    for cx in (25, 40, 55):
        for side in (-3, 3):
            x = cx + side
            if 28 <= x <= 52:
                for z in (16, 17, 18):
                    for y in (1, 2, 3):
                        p.set(x, y, z, None)
                        p.keep.add((x, y, z))
    for y in range(1, G + 1):
        p.set(32, y, 20, None)
        p.keep.add((32, y, 20))
        p.set(32, y, 21, soot if y < G else 'gray_concrete')
        p.set(32, y, 20, 'ladder', facing='north', waterlogged='false')
        for x, z in ((31, 20), (33, 20), (32, 19)):
            if y > 3:
                p.set(x, y, z, soot)
    for y in (1, 2, 3):
        p.set(32, y, 19, None)
        p.keep.add((32, y, 19))
    for x, z in ((31, 20), (33, 20), (31, 21), (33, 21), (32, 21)):
        p.set(x, G + 1, z, M + 'hazard_block') if (x, z) != (32, 21) else None
    p.chest(55, 1, 11, 'south', RARE)
    p.chest(25, 1, 11, 'south', LOOT)



def body(p, x0, y0, z0, length, color):
    for i in range(length):
        for j in range(3):
            for y in range(y0, y0 + 3):
                side = j in (0, 2) or y in (y0, y0 + 2) or i in (0, length - 1)
                if side:
                    p.set(x0 + j, y, z0 + i, color if (i % 2 == 0 or y != y0 + 1) else color.replace('terracotta', 'concrete'))
                p.keep.add((x0 + j, y, z0 + i))
            p.no_furniture.add((x0 + j, z0 + i))


def tipping(p):
    y = G + 1
    for cx in (19, 29, 39, 49):
        for z in range(PZ1 + 1, PZ1 + 16):
            for x in (cx - 3, cx + 3):
                if (z // 2) % 2:
                    p.set(x, G, z, 'yellow_concrete')
    p.vehicle('garbage_truck', 19, y, 88, 'south')
    p.vehicle('garbage_truck', 49, y, 92, 'south')
    p.vehicle('wheel_loader', 60, y, 76, 'north')
    for cx, z0, z1 in ((19, 82, 88), (49, 86, 92), (60, 76, 81)):
        for dx in (-1, 0, 1):
            for z in range(z0, z1 + 1):
                p.no_furniture.add((cx + dx, z))
    p.vehicle('military_truck', 30, y, 84, 'north')
    for x in range(34, 40):
        p.mod('sandbag', x, y, 92, 'north')
    for x, z in ((36, 76), (37, 76), (38, 76), (40, 76), (41, 76), (38, 78), (40, 78), (42, 77), (26, 75), (27, 75), (28, 77), (46, 75), (47, 75), (48, 77)):
        if p.get(x, y, z) is None and p.get(x, y, z - 1) is None:
            p.mod('body_bag', x, y, z, 'north')
            p.keep |= {(x, y, z), (x, y, z - 1)}
    for name, x, z in (('jerry_can', 33, 80), ('jerry_can', 34, 80), ('jerry_can', 33, 81), ('oil_drum', 35, 82), ('hazard_barrel', 44, 80), ('ammo_crate', 36, 93),
                       ('corpse_soldier', 42, 90), ('dumpster', 6, 76), ('dumpster', 8, 76), ('oil_drum', 74, 78), ('oil_drum', 75, 78), ('oil_drum', 74, 79),
                       ('traffic_cone', 23, 90), ('traffic_cone', 45, 91), ('traffic_cone', 60, 80), ('generator', 72, 96)):
        if p.get(x, y, z) is None and (x, y, z) not in p.keep:
            p.mod(name, x, y, z, p.R.choice(HORIZ))
            p.keep.add((x, y, z))
    for z in range(76, 98, 3):
        p.tall('locker', 1, y, z, 'east')
        p.keep |= {(1, y, z), (1, y + 1, z)}
    p.mod('corpse_hazmat', 79, y, 90, 'west')
    p.mod('corpse_sitting', 2, y, 99, 'north')
    p.chest(78, y, 98, 'west', LOOT)
    p.chest(1, y, 75, 'east', LOOT)
    for x in range(4, W - 2, 8):
        p.mount('wall_light' if (x // 8) % 3 else 'emergency_lamp', x, G + 5, D - 2, 'north')
    for z in range(76, D - 2, 8):
        p.mount('wall_light', 1, G + 6, z, 'east')
        p.mount('wall_light', W - 2, G + 6, z, 'west')
    for x in range(8, W - 6, 12):
        p.mount('industrial_fan', x, G + 13, D - 2, 'north')
        p.mount('industrial_fan', x + 4, G + 22, PZ1 + 1, 'south')
    for z in range(PZ1 + 4, D - 1, 7):
        for x in range(10, W - 6, 15):
            p.lamp(x, T_ROOF - 5, z, flicker=p.chance(0.5))
    for _ in range(120):
        x, z = p.R.randint(2, W - 3), p.R.randint(PZ1 + 1, D - 3)
        if p.get(x, y, z) is None and (x, y, z) not in p.keep and (x, z) not in p.no_furniture:
            p.mod(p.R.choice(['debris', 'debris', 'dead_leaves', 'blood_pool', 'shell_casings', 'scattered_papers', 'broken_glass']), x, y, z, p.R.choice(HORIZ))
    p.mount('banner_biohazard', 40, G + 10, PZ1 + 1, 'south')
    p.mount('poster_evacuate', 58, G + 3, PZ1 + 1, 'south')


def boiler(p, x0, z0, x1, z1, top, seed):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            corner = x in (x0, x1) and z in (z0, z1)
            for y in range(G + 1, top + 1):
                dy = y - G
                if corner:
                    b = 'polished_deepslate'
                elif dy == 1:
                    b = 'black_concrete'
                elif dy in (4, 12) and edge:
                    b = M + 'hazard_block'
                elif edge and (x + z + dy) % 6 == 0:
                    b = M + 'vent_duct'
                elif edge and p.n(x + z, y, 2, seed) > 0.62:
                    b = M + 'rusted_panel'
                elif edge and dy > 13:
                    b = M + 'corrugated_panel'
                else:
                    b = M + 'metal_panel'
                p.set(x, y, z, b)
            p.no_furniture.add((x, z))
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for x in range(cx - 2, cx + 3):
        for y in range(G + 2, G + 5):
            edge = abs(x - cx) == 2 or y == G + 4
            p.set(x, y, z1, M + 'hazard_block' if edge else 'orange_stained_glass')
            if not edge:
                p.set(x, y, z1 - 1, 'shroomlight')
    for dx, dz in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        for y in range(top + 1, M_ROOF):
            p.set(cx + dx, y, cz + dz, M + 'industrial_pipe', axis='y')
    for y in range(top + 1, G + 24):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx or dz:
                    p.set(cx + dx, y, cz + dz, M + 'vent_duct')
    for z in range(5, cz + 2):
        for dx in (-1, 0, 1):
            for y in (G + 22, G + 23, G + 24):
                if dx or y != G + 23:
                    p.set(cx + dx, y, z, M + 'vent_duct')
    p.mod('control_panel' if seed % 2 else 'broken_control_panel', cx - 4, G + 1, z1 + 1, 'north')
    p.mount('hazard_sign', cx + 4, G + 3, z1 + 1, 'south')


def deck(p, y, cells, rail=True):
    cells = set(cells)
    for x, z in cells:
        p.set(x, y, z, M + 'metal_grate')
    if rail:
        for x, z in cells:
            for dx, dz in STEP.values():
                n = (x + dx, z + dz)
                if n not in cells and p.get(n[0], y, n[1]) is None and p.get(n[0], y + 1, n[1]) is None and p.get(x, y + 1, z) is None:
                    p.set(x, y + 1, z, 'iron_bars')
                    break


def chimney(p, cx, cz):
    top = G + 64
    for y in range(G + 1, top + 1):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                ring = max(abs(dx), abs(dz)) == 3 and abs(dx) + abs(dz) <= 5 or (abs(dx) == 2 and abs(dz) == 2)
                inside = max(abs(dx), abs(dz)) <= 2 and not (abs(dx) == 2 and abs(dz) == 2)
                x, z = cx + dx, cz + dz
                if ring:
                    left = top - y
                    if left < 12:
                        b = 'red_concrete' if (left // 3) % 2 == 0 else 'white_concrete'
                    elif y - G <= 4:
                        b = 'gray_concrete'
                    else:
                        b = M + 'sooty_concrete' if p.n(x + z, y, 5, 31) > 0.78 - (y - G) * 0.004 else 'light_gray_concrete'
                    p.set(x, y, z, b)
                elif inside:
                    if p.get(x, y, z) is not None and y > G:
                        p.set(x, y, z, None)
                    p.keep.add((x, y, z))
        p.no_furniture |= {(cx + dx, cz + dz) for dx in range(-3, 4) for dz in range(-3, 4)}
    for y in (G + 40, top - 13):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if max(abs(dx), abs(dz)) == 4 and abs(dx) + abs(dz) <= 6:
                    p.set(cx + dx, y, cz + dz, M + 'metal_grate')
                    p.set(cx + dx, y + 1, cz + dz, 'iron_bars')
    for f in HORIZ:
        dx, dz = STEP[f]
        p.mount('emergency_lamp', cx + dx * 4, top - 2, cz + dz * 4, f)
        p.mount('emergency_lamp', cx + dx * 4, G + 34, cz + dz * 4, f)


def machine_hall(p):
    A, B2 = G + 8, G + 16
    for x in range(1, W - 1):
        for z in range(1, PZ0):
            if (x // 2 + z // 2) % 2 == 0:
                p.set(x, G, z, 'polished_andesite')
    for k, x0 in enumerate((14, 34, 54)):
        boiler(p, x0, 6, x0 + 12, 18, G + 20, 40 + k)
    for x in range(8, 73):
        for dz in (3, 4, 5):
            for y in (G + 22, G + 23, G + 24):
                if not (dz == 4 and y == G + 23) and p.get(x, y, dz) is None:
                    p.set(x, y, dz, M + 'vent_duct')
    chimney(p, 4, 4)
    chimney(p, W - 5, 4)
    south = {(x, z) for x in range(9, 72) for z in range(21, 24)}
    north = {(x, z) for x in range(9, 72) for z in range(1, 4)}
    cross = {(x, z) for x in list(range(28, 33)) + list(range(48, 53)) + list(range(69, 72)) for z in range(4, 21)}
    west = {(x, z) for x in range(9, 12) for z in range(4, 12)}
    p.flight(9, 19, G, 8, 'north', width=3, tread='andesite_stairs', deck=M + 'metal_panel')
    p.flight(69, 19, A, 8, 'north', width=3, tread='andesite_stairs', deck=M + 'metal_panel')
    deck(p, A, south | north | cross | west)
    upper = {(x, z) for x in range(9, 72) for z in range(1, 4)} | {(x, z) for x in range(69, 72) for z in range(4, 12)}
    deck(p, B2, {c for c in upper if p.get(c[0], B2, c[1]) is None})
    for x in range(9, 72, 6):
        for z in (3, 21):
            for y in range(G + 1, A):
                if p.get(x, y, z) is None:
                    p.set(x, y, z, 'andesite_wall')
            p.no_furniture.add((x, z))
        for y in range(A + 1, B2):
            if p.get(x, y, 3) is None or p.get(x, y, 3) == 'iron_bars':
                p.set(x, y, 3, 'andesite_wall')
    for x in list(range(14, 27)) + list(range(34, 47)) + list(range(54, 67)):
        if p.get(x, G + 1, 20) is None and p.get(x, G, 20) is not None:
            p.mod('conveyor_belt', x, G + 1, 20, 'east')
        p.no_furniture.add((x, 20))
    for x in range(16, 26, 3):
        p.set(x, G + 2, 20, M + 'scrap_bale', axis='y') if p.chance(0.5) else None
    for x in range(14, 70, 8):
        p.mount('industrial_fan', x, G + 13, 1, 'south')
        p.mount('wall_light' if (x // 8) % 2 else 'emergency_lamp', x + 3, G + 4, 1, 'south')
        p.mount('wall_light', x + 3, A + 4, 1, 'south')
    for x in range(16, 68, 10):
        p.mod('control_panel' if p.chance(0.6) else 'broken_control_panel', x, A + 1, 23, 'north')
    for name, x, z in (('generator', 30, 12), ('waste_drum', 31, 8), ('waste_drum', 32, 8), ('oil_drum', 50, 14), ('oil_drum', 51, 14), ('hazard_barrel', 49, 9),
                       ('corpse_sitting', 79, 16), ('jerry_can', 12, 22), ('traffic_cone', 70, 22), ('dumpster', 76, 20), ('corpse_legless', 44, 21)):
        if p.get(x, G + 1, z) is None:
            p.mod(name, x, G + 1, z, 'west' if name == 'corpse_sitting' else p.R.choice(HORIZ))
            p.keep.add((x, G + 1, z))
    for x in range(8, 13):
        p.tall('locker', x, G + 1, 23, 'north') if x != 10 else None
    p.chest(70, B2 + 1, 2, 'south', RARE)
    p.chest(30, A + 1, 22, 'north', LOOT)
    p.chest(77, G + 1, 22, 'north', LOOT)
    for z in range(4, PZ0, 8):
        for x in range(10, W - 6, 10):
            if p.get(x, M_ROOF - 5, z) is None:
                p.lamp(x, M_ROOF - 5, z, flicker=p.chance(0.5))
    for _ in range(110):
        x, z = p.R.randint(2, W - 3), p.R.randint(2, PZ0 - 2)
        if p.get(x, G + 1, z) is None and full(p.get(x, G, z)) and (x, z) not in p.no_furniture:
            p.mod(p.R.choice(['debris', 'debris', 'dead_leaves', 'blood_pool', 'scattered_papers', 'broken_glass']), x, G + 1, z, p.R.choice(HORIZ))


def gallery(p, east, kinds):
    def X(c):
        return W - 1 - c if east else c
    levels = [(G, 6), (G + 6, 6), (G + 12, 6)]
    sx0 = 73 if east else 1
    sz0 = PZ0 + 40
    for k, (y, h) in enumerate(levels):
        g = Grid(13, 49, 'c')
        g.v(0, 0, 48).h(0, 0, 12).h(48, 0, 12)
        g.v(12, 0, 48, '#' if k == 0 else '+')
        for r in range(0, 49, 6):
            g.put('#', (12, r))
        row = 1
        for kind in kinds[k]:
            span = 23 if kind.isupper() and kind == 'Z' else 11
            if kind == 'Z':
                g.fill(1, row, 11, row + span - 1, 'Z')
            else:
                g.fill(1, row, 7, row + span - 1, kind)
                g.v(8, row, row + span - 1)
                g.put('D', (8, row + span // 2))
            g.h(row + span, 1, 8)
            if kind == 'Z':
                g.h(row - 1, 1, 8) if row > 1 else None
                g.put('O', (9, row + span), (10, row + span), (11, row + span)) if False else None
            row += span + 1
        g.fill(1, 37, 8, 47, 'c')
        if k == 0:
            g.put('D', (10, 0), (10, 48)).put('O', (12, 24), (12, 25), (12, 26))
        if k == 2:
            for c in range(sx0 + 2, sx0 + 7):
                for z in range(sz0, sz0 + 4):
                    cc = W - 1 - c if east else c
                    g.put('_', (cc, z - PZ0))
        if east:
            for r in range(49):
                g.rows[r] = g.rows[r][::-1]
        p.storey(y, h, 68 if east else 0, PZ0, g, wall='light_gray_concrete', floor='polished_andesite' if k else 'gray_concrete', glass=GLASS, door='iron_door',
                 rail='iron_bars', floors={'Z': 'gray_concrete', 'x': 'gray_concrete', 'v': 'gray_concrete'})
        ox = W - 1 if east else 0
        for z in range(PZ0 + 1, PZ1):
            p.set(ox, y, z, 'gray_concrete')
            for dy in range(1, h + (1 if k == 2 else 0)):
                if dy in (2, 3) and (z - PZ0) % 4 in (1, 2) and (z - PZ0) % 12 != 0:
                    b = None if p.n(z, y, 1, 13) > 0.7 else GLASS
                else:
                    b = facade(p, ox, G + 5 + dy, z, z, bands=())
                p.set(ox, y + dy, z, b)
        px = PX1 if east else PX0
        if k == 0:
            for z in range(PZ0 + 1, PZ1):
                if not 48 <= z <= 50:
                    for dy in range(1, h):
                        p.set(px, y + dy, z, 'gray_concrete' if (z % 8 == 0 or dy <= 3) else 'light_gray_concrete')
    p.ustair(sx0, sz0, levels[:2], 2, 7, tread='andesite_stairs', deck='smooth_stone')
    for room in [r for r in p.rooms if (min(c[0] for c in r.cells) >= 68) == east and PZ0 <= min(c[1] for c in r.cells) <= PZ1 and min(c[0] for c in r.cells) in range(0 if not east else 68, 13 if not east else W)]:
        if room.kind == 'Z':
            control(p, room, east)
        elif room.kind == 'c':
            p.lights(room, step=6)
            p.mess(room, papers=6, blood=2, bodies=1)
        else:
            furnish(p, room)


def control(p, room, east):
    y = room.y
    wx = 69 if east else 11
    f = 'east' if east else 'west'
    zs = sorted({c[1] for c in room.cells})
    for z in zs[2:-2:2]:
        if p.fits(room, [(wx, z), (wx + (1 if east else -1), z)]):
            p.item(room, 'control_panel' if p.chance(0.7) else 'broken_control_panel', wx, z, f)
            if p.chance(0.75):
                p.item(room, 'office_chair', wx + (1 if east else -1), z, OPP[f])
    back = 79 if east else 1
    for z in zs[1:-1]:
        name = ['server_rack', 'server_rack', None, 'radio_rack', 'locker', None, 'filing_cabinet', None][z % 8]
        if name and p.fits(room, [(back, z)]):
            p.item(room, name, back, z, OPP[f] if east else 'east')
    cx = 75 if east else 5
    for z in (zs[len(zs) // 2 - 1], zs[len(zs) // 2], zs[len(zs) // 2 + 1]):
        if p.fits(room, [(cx, z)]):
            p.item(room, 'metal_table', cx, z)
    p.item(room, 'scattered_papers', cx, zs[len(zs) // 2], 'north', dy=2)
    if p.fits(room, [(back, zs[-1])]):
        p.chest(back, y + 1, zs[-1], OPP[f] if east else 'east', RARE)
    p.lights(room, step=5)
    p.mess(room, papers=5, blood=2, bodies=1)


JIGS = [(0, G + 1, 50, 'west', 'west', 'minecraft:gray_concrete'), (W - 1, G + 1, 50, 'east', 'east', 'minecraft:gray_concrete'),
        (40, G + 1, D - 1, 'south', 'south', 'deadmeridian:blast_door')]


def jig(p, x, y, z, front, kind, pool, final='minecraft:air'):
    p.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': NS + 'burn_' + kind, 'target': NS + 'burn_' + kind, 'pool': pool, 'joint': 'aligned',
                        'final_state': final, 'selection_priority': 0, 'placement_priority': 0}
    p.set(x, y, z, 'jigsaw', orientation=front + '_up')


def deliver(p, name):
    p.validate(verbose=False)
    p.finish(verbose=False)
    report = p.check()
    for x in range(W):
        for z in range(D):
            lo = 1 if in_pit(x, z) else G + 1
            for y in range(lo, roof_at(x, z) + 1):
                if (x, y, z) not in p.blocks:
                    p.blocks[(x, y, z)] = ('air', {})
    for (x, y, z) in list(p.keep):
        if y <= G and (x, y, z) not in p.blocks:
            p.blocks[(x, y, z)] = ('air', {})
    for x, y, z, front, kind, final in JIGS:
        jig(p, x, y, z, front, kind, NS + ROOT + kind, final)
    Struct.save(p, os.path.join(DATA, 'structure', ROOT + name + '.nbt'))
    return report


def main_building(seed=8801):
    p = Site(ROOT + 'main', W, SY, D, seed)
    p.loot = LOOT
    shell(p)
    openings(p)
    pit(p)
    tipping(p)
    machine_hall(p)
    gallery(p, False, [['x', 's', 'G'], ['k', 's', 'a'], ['U', 'l', 'x']])
    gallery(p, True, [['v', 'x', 's'], ['Z', 'm'], ['o', 'e', 'a']])
    p.entry = (26, G + 1, D - 2)
    return p


def audit(p):
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] != 'air'}
    seen, jumps = player.explore(blocks, p.entry)
    at = {}
    for x, z, h in seen:
        at.setdefault((x, z), set()).add(round(h, 1))

    def hit(x0, z0, x1, z1, h):
        return sum(1 for (x, z), hs in at.items() if x0 <= x <= x1 and z0 <= z <= z1 and any(abs(v - h) < 0.6 for v in hs))
    print('  pit floor', hit(13, 25, 67, 71, 1), 'ledge', hit(13, 25, 67, 30, 7), 'bridge', hit(13, 47, 67, 51, G + 1), 'tipping', hit(1, 73, 79, 99, G + 1),
          'machine floor', hit(1, 1, 79, 23, G + 1), 'catwalk A', hit(9, 1, 71, 23, G + 9), 'catwalk B', hit(9, 1, 71, 11, G + 17),
          'west L2', hit(1, 25, 11, 71, G + 7), 'west L3', hit(1, 25, 11, 71, G + 13), 'east L2', hit(69, 25, 79, 71, G + 7), 'east L3', hit(69, 25, 79, 71, G + 13),
          'spawn', (40, 50) in at and 1.0 in at[(40, 50)])


if __name__ == '__main__':
    p = main_building()
    report = deliver(p, 'main')
    print('main %dx%dx%d blocks %d rooms %d bad %s conn %s decor %s' % (W, SY, D, len(p.blocks), report['rooms'], report['bad'], report['connections'], report['decor']))
    audit(p)
    os.makedirs(PREV, exist_ok=True)
    for tag, top, yaw, pitch in (('cut', G + 12, -25, 58), ('full', SY, -35, 28)):
        cut = Struct(*p.size)
        cut.blocks = {k: v for k, v in p.blocks.items() if k[1] <= top and v[0] != 'air'}
        cut.render(os.path.join(PREV, 'burn_main_%s.png' % tag), yaw=yaw, pitch=pitch, scale=9, size=(1500, 1100))
