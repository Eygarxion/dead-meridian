import json
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, HORIZ, STEP, OPP, DATA, PREV, full, worldgen, loot
from lib import Struct

LH = 7
SITE = 'research'
CORRIDOR = 'deadmeridian:research_corridor'
DOOR = 'deadmeridian:research_door'
SHAFT = 'deadmeridian:research_shaft'
LOOT = 'deadmeridian:chests/research_facility'
RARE = 'deadmeridian:chests/research_rare'
FACINGS = ['north', 'east', 'south', 'west']
PALETTE = {
    1: dict(floor=('white_concrete', 'light_gray_concrete'), wall='white_concrete', stripe='light_blue_concrete', base='light_gray_concrete',
            ceil='light_gray_concrete', trim='gray_concrete'),
    2: dict(floor=('white_concrete', 'white_concrete', 'light_gray_concrete'), wall='quartz_block', stripe='cyan_concrete', base='light_gray_concrete',
            ceil='smooth_stone', trim='cyan_terracotta'),
    3: dict(floor=('polished_deepslate', 'deepslate_tiles'), wall='deepslate_bricks', stripe='yellow_concrete', base='black_concrete',
            ceil='polished_deepslate', trim='black_concrete'),
}
SIGNS = ['biohazard_sign', 'radiation_sign']


def pool(path):
    return 'deadmeridian:%s/%s' % (SITE, path)


WALLS = {'white_concrete', 'quartz_block', 'deepslate_bricks', 'light_gray_concrete', 'black_concrete', 'light_blue_concrete', 'cyan_concrete', 'yellow_concrete'}


class P(B):
    def __init__(self, name, sx, sy, sz, seed, level):
        super().__init__(sx, sy, sz, seed)
        self.name = name
        self.level = level
        self.pal = PALETTE.get(level, PALETTE[1])
        self.jigsaws = []

    def jig(self, x, y, z, front, name, pool, top='up', final='minecraft:air', joint='rollable', priority=0):
        self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': name, 'target': name, 'pool': pool, 'joint': joint,
                               'final_state': final, 'selection_priority': 0, 'placement_priority': priority}
        self.jigsaws.append((x, y, z, front, top, name, pool, final))

    def seal(self):
        for x, y, z, front, top, *_ in self.jigsaws:
            self.set(x, y, z, 'jigsaw', orientation=front + '_' + top)


def shell(p, x0=0, z0=0, x1=None, z1=None):
    pal = p.pal
    x1 = p.size[0] - 1 if x1 is None else x1
    z1 = p.size[2] - 1 if z1 is None else z1
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            p.set(x, 0, z, pal['floor'][(x + z) % len(pal['floor'])])
            p.set(x, LH - 1, z, pal['ceil'])
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(1, LH - 1):
                if edge:
                    p.set(x, y, z, pal['base'] if y == 1 else (pal['stripe'] if y == 2 else pal['wall']))
                else:
                    p.set(x, y, z, 'air')


def opening(p, x, z, facing, width=3, height=3):
    half = width // 2
    for d in range(-half, half + 1):
        for y in range(1, 1 + height):
            pos = (x + d, y, z) if facing in ('north', 'south') else (x, y, z + d)
            p.set(*pos, 'air')
            p.keep.add(pos)
    dx, dz = STEP[facing]
    for k in range(1, 3):
        for d in range(-half, half + 1):
            for y in range(1, 1 + height):
                pos = (x - dx * k + d, y, z - dz * k) if facing in ('north', 'south') else (x - dx * k, y, z - dz * k + d)
                p.keep.add(pos)


def door_frame(p, x, z, facing, reader=True):
    pal = p.pal
    half = 1
    for d in (-2, 2):
        pos = (x + d, z) if facing in ('north', 'south') else (x, z + d)
        for y in range(1, 5):
            p.set(pos[0], y, pos[1], pal['trim'])
    for d in range(-2, 3):
        pos = (x + d, z) if facing in ('north', 'south') else (x, z + d)
        p.set(pos[0], 4, pos[1], pal['trim'])
    if reader:
        dx, dz = STEP[facing]
        inward = OPP[facing]
        rx, rz = (x + 2, z - dz) if facing in ('north', 'south') else (x - dx, z + 2)
        if p.get(rx, 2, rz) in (None, 'air'):
            p.mod('keycard_reader', rx, 2, rz, inward)
            p.keep.add((rx, 2, rz))


HOLE_DX = (1, 2)


def stair_hole(p, jx, jz, pool, floor_y=0):
    for dx in HOLE_DX:
        p.set(jx + dx, floor_y, jz, 'air')
        p.set(jx + dx, floor_y, jz + 1, 'air')
        p.stairs(jx + dx, floor_y, jz + 2, 'south', 'polished_andesite_stairs')
        for y in range(floor_y + 1, floor_y + 4):
            for dz in (0, 1, 2, 3):
                p.keep.add((jx + dx, y, jz + dz))
    for dz in (-1, 0, 1):
        p.set(jx + 3, floor_y + 1, jz + dz, 'iron_bars')
        p.keep.add((jx + 3, floor_y + 1, jz + dz))
    for dx in (1, 2):
        p.set(jx + dx, floor_y + 1, jz - 1, 'iron_bars')
        p.keep.add((jx + dx, floor_y + 1, jz - 1))
    for dz in (-1, 0, 1):
        p.set(jx, floor_y + 1, jz + dz, 'iron_bars')
        p.keep.add((jx, floor_y + 1, jz + dz))
    p.jig(jx, floor_y, jz, 'down', SHAFT, pool, top='south', final='minecraft:' + p.pal['floor'][0], joint='aligned', priority=1)


def stair_run(p, jx, jz):
    for k in range(6):
        z = jz - 4 + k
        for dx in HOLE_DX:
            p.stairs(jx + dx, 1 + k, z, 'south', 'polished_andesite_stairs')
            for y in range(1, k + 1):
                p.set(jx + dx, y, z, 'polished_andesite')
            for y in range(2 + k, LH - 1):
                p.set(jx + dx, y, z, 'air')
            for y in range(0, LH):
                p.keep.add((jx + dx, y, z))
    for dx in HOLE_DX:
        for z in (jz - 2, jz - 1, jz):
            p.set(jx + dx, LH - 1, z, 'air')
        for y in (1, 2):
            p.keep.add((jx + dx, y, jz - 5))
    for k in range(1, 6):
        p.set(jx, 1 + k, jz - 4 + k, 'iron_bars')
    for y in (1, 2, 3):
        for z in range(jz - 5, jz + 2):
            p.keep.add((jx + 3, y, z))
    p.jig(jx, LH - 1, jz, 'up', SHAFT, 'minecraft:empty', top='south', final='minecraft:' + p.pal['ceil'], joint='aligned')


def weather(p, amount=1.0, lamps_off=0.25):
    R = p.R
    sx, sy, sz = p.size
    for (x, y, z), (name, props) in list(p.blocks.items()):
        if (x, y, z) in p.keep:
            continue
        r = R.random()
        if name in WALLS and 0 < y < LH - 1 and r < 0.05 * amount:
            p.set(x, y, z, R.choice(['cracked_stone_bricks', 'andesite', 'tuff', 'light_gray_concrete', 'cobblestone']))
        elif name in ('glass_pane', 'white_stained_glass_pane', 'glass') and r < 0.45:
            p.set(x, y, z, 'air')
        elif name in ('deadmeridian:ceiling_lamp',) and r < lamps_off:
            p.set(x, y, z, 'air')
    for (x, y, z), (name, props) in list(p.blocks.items()):
        if name != 'air' or (x, y, z) in p.keep or not (0 < x < sx - 1 and 0 < z < sz - 1):
            continue
        below = p.get(x, y - 1, z)
        above = p.get(x, y + 1, z)
        r = R.random()
        if y == 1 and full(below) and r < 0.03 * amount:
            p.set(x, y, z, R.choice(['gravel', 'cobblestone', 'moss_carpet', 'light_gray_carpet']) if p.level < 3 else R.choice(['gravel', 'cobblestone', 'black_carpet']))
        elif y == LH - 2 and full(above) and r < 0.05 * amount:
            p.set(x, y, z, 'cobweb')
        elif y == LH - 2 and full(above) and r < 0.065 * amount and p.level < 3:
            p.set(x, y, z, 'hanging_roots', waterlogged='false')


def finish(p):
    weather(p, 1.0 if p.level < 3 else 0.7)
    p.fill_air(LH - 1)
    p.validate(verbose=False)
    p.seal()
    return p


def lamps(p, positions, flicker=0.55):
    for x, z in positions:
        if p.get(x, LH - 2, z) in (None, 'air'):
            p.lamp(x, LH - 2, z, p.R.random() < flicker)


def corridor(level, seed, variant=0):
    p = P('corridor' if not variant else 'corridor_%d' % variant, 5, LH, 13, seed, level)
    shell(p)
    pal = p.pal
    for z in range(13):
        p.set(2, 0, z, pal['trim'])
    pools = pool('l%d/corridors' % level), pool('l%d/rooms' % level)
    p.jig(2, 1, 0, 'north', CORRIDOR, pools[0])
    opening(p, 2, 0, 'north')
    p.jig(2, 1, 12, 'south', CORRIDOR, pools[0])
    opening(p, 2, 12, 'south')
    p.jig(0, 1, 6, 'west', DOOR, pools[1])
    opening(p, 0, 6, 'west')
    p.jig(4, 1, 6, 'east', DOOR, pools[1])
    opening(p, 4, 6, 'east')
    R = p.R
    for z in range(1, 12):
        if z % 4:
            p.set(1, LH - 2, z, 'iron_bars')
    lamps(p, [(2, 3), (2, 9)], 0.6)
    if R.random() < 0.5:
        p.mod('security_camera', 3, 4, 11, 'north')
    if variant == 1:
        for z in (4, 8):
            for x in (1, 3):
                p.set(x, 1, z, 'iron_bars')
        p.mod('concrete_barrier', 1, 1, 9, 'east')
        p.mod('corpse_soldier' if level < 3 else 'corpse_hazmat', 3, 1, 9, 'north')
        p.blood(2, 1, 9)
        p.mod('blood_splatter', 2, 1, 10, 'south')
    elif variant == 2:
        for z in range(3, 10):
            if R.random() < 0.6:
                p.mod('blood_splatter' if z % 2 else 'blood_pool', 2, 1, z, R.choice(HORIZ))
        p.mod('corpse_scientist', 1, 1, 10, 'south')
        p.mod('blood_writing_run', 3, 3, 3, 'west')
    elif variant == 3:
        p.mod('wheelchair', 1, 1, 3, 'south')
        p.mod('scattered_papers', 3, 1, 8, 'north')
        p.cot('stretcher', 3, 1, 9, 'south')
    if level == 3:
        p.mod(R.choice(SIGNS), 3, 3, 2, 'west')
    return finish(p)


def corner(level, seed):
    p = P('corner', 5, LH, 5, seed, level)
    shell(p)
    target = pool('l%d/corridors' % level)
    p.jig(2, 1, 0, 'north', CORRIDOR, target)
    opening(p, 2, 0, 'north')
    p.jig(4, 1, 2, 'east', CORRIDOR, target)
    opening(p, 4, 2, 'east')
    lamps(p, [(2, 2)])
    return finish(p)


def junction(level, seed, four=False):
    p = P('cross' if four else 'junction', 5, LH, 5, seed, level)
    shell(p)
    target = pool('l%d/corridors' % level)
    for x, z, f in ((2, 0, 'north'), (4, 2, 'east'), (0, 2, 'west')) + (((2, 4, 'south'),) if four else ()):
        p.jig(x, 1, z, f, CORRIDOR, target)
        opening(p, x, z, f)
    lamps(p, [(2, 2)])
    return finish(p)


def plug(name, kind, level, seed):
    p = P(name, 5, LH, 1, seed, level)
    pal = p.pal
    for x in range(5):
        p.set(x, 0, 0, pal['floor'][0])
        p.set(x, LH - 1, 0, pal['ceil'])
        for y in range(1, LH - 1):
            p.set(x, y, 0, pal['base'] if y == 1 else (pal['stripe'] if y == 2 else pal['wall']))
    if kind != DOOR and seed % 2:
        p.set(2, 2, 0, 'cobblestone')
        p.set(2, 1, 0, 'gravel')
    p.jig(2, 1, 0, 'north', kind, 'minecraft:empty', final='minecraft:' + pal['base'])
    p.seal()
    return p


def room(name, level, seed, fill, size=11, door_x=None):
    p = P(name, size, LH, size, seed, level)
    shell(p)
    dx = door_x if door_x is not None else size // 2
    door_frame(p, dx, 0, 'north', reader=p.R.random() < 0.6)
    opening(p, dx, 0, 'north')
    fill(p, p.R)
    p.jig(dx, 1, 0, 'north', DOOR, 'minecraft:empty')
    return finish(p)


def office(p, R):
    for x0 in (1, 6):
        for z in (3, 7):
            p.mod('wooden_table', x0 + 1, 1, z, 'north')
            p.mod('computer_monitor', x0 + 1, 2, z, 'south', lit='true' if R.random() < 0.3 else 'false')
            if R.random() < 0.8:
                p.mod('office_chair', x0 + 1, 1, z + 1, 'north')
            if R.random() < 0.6:
                p.mod('scattered_papers', x0 + 2, 1, z, R.choice(HORIZ))
    for z in (2, 4, 6, 8):
        if R.random() < 0.7:
            p.tall('locker', 9, 1, z, 'west')
    p.chest(1, 1, 9, 'east', LOOT)
    p.mod('corpse_scientist', 4, 1, 5, R.choice(HORIZ))
    p.blood(5, 1, 5)
    lamps(p, [(3, 5), (7, 5)])


def security(p, R):
    for x in range(2, 9):
        p.set(x, 1, 8, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 8 else 'false', west='true' if x > 2 else 'false')
        p.mod('computer_monitor', x, 2, 8, 'north', lit='true' if R.random() < 0.5 else 'false')
    for x in (3, 5, 7):
        p.mod('office_chair', x, 1, 7, 'south')
    p.tall('weapon_rack', 1, 1, 2, 'east')
    p.tall('weapon_rack', 1, 1, 4, 'east')
    p.tall('locker', 9, 1, 2, 'west')
    p.chest(9, 1, 4, 'west', LOOT)
    p.mod('corpse_soldier_sitting', 8, 1, 6, 'west')
    p.mod('blood_splatter', 7, 1, 6, 'north')
    p.mod('security_camera', 9, 4, 1, 'south')
    lamps(p, [(5, 4)], 0.7)


def dorm(p, R):
    for x in (1, 4, 7):
        for z in (2, 6):
            if R.random() < 0.85:
                p.mod('bunk_bed', x + 1, 1, z, 'south', part='foot')
                p.mod('bunk_bed', x + 1, 1, z + 1, 'south', part='head')
    for x in (2, 5, 8):
        if R.random() < 0.7:
            p.tall('locker', x, 1, 9, 'north')
        else:
            p.chest(x, 1, 9, 'north', LOOT)
    p.mod('corpse_bitten', 6, 1, 5, 'east')
    p.mod('blood_pool', 6, 1, 4, 'north')
    p.mod('backpack', 3, 1, 5, 'south')
    lamps(p, [(5, 4)])


def cafeteria(p, R):
    for z in (3, 7):
        for x in range(2, 9):
            p.set(x, 1, z, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 8 else 'false', west='true' if x > 2 else 'false')
            if R.random() < 0.7:
                p.mod('metal_bench', x, 1, z - 1, 'south')
            if R.random() < 0.7:
                p.mod('metal_bench', x, 1, z + 1, 'north')
    for x in range(2, 9):
        p.set(x, 1, 9, 'smooth_stone')
    p.set(3, 2, 9, 'cauldron')
    p.mod('cash_register', 6, 2, 9, 'north')
    p.mod('corpse_bitten' if R.random() < 0.6 else 'corpse_scientist', 5, 1, 5, 'east')
    p.blood(4, 1, 5)
    lamps(p, [(3, 5), (7, 5)])


def storage(p, R):
    for x in range(1, 10):
        for z in (1, 9):
            r = R.random()
            if r < 0.3:
                p.mod('ammo_crate' if p.level != 2 else 'hazard_barrel', x, 1, z, 'south' if z == 1 else 'north')
            elif r < 0.55:
                p.set(x, 1, z, 'barrel', facing='up', open='false')
                if R.random() < 0.5:
                    p.set(x, 2, z, 'barrel', facing='up', open='false')
            elif r < 0.7:
                p.mod('oil_drum', x, 1, z, 'north')
    p.chest(5, 1, 9, 'north', LOOT)
    p.chest(9, 1, 5, 'west', LOOT)
    p.mod('jerry_can', 3, 1, 5, 'east')
    lamps(p, [(5, 5)], 0.8)


def decon(p, R):
    for x in range(1, 10):
        p.set(x, 0, 5, 'yellow_concrete' if x % 2 else 'black_concrete')
    for z in (2, 8):
        for x in (2, 4, 6, 8):
            p.set(x, 5, z, 'iron_bars')
            p.set(x, 4, z, 'end_rod', facing='down')
    for x in (1, 9):
        for z in range(2, 9, 2):
            p.tall('locker', x, 1, z, 'east' if x == 1 else 'west')
    p.mod('corpse_hazmat', 5, 1, 9, 'north')
    p.mod('hazard_barrel', 3, 1, 9, 'north')
    p.mod('blood_splatter', 6, 1, 7, 'south')
    p.mod('biohazard_sign', 5, 3, 1, 'south')
    lamps(p, [(5, 3), (5, 7)], 0.4)


def server(p, R):
    for x in (2, 4, 6, 8):
        for z in (2, 4, 6):
            if R.random() < 0.85:
                p.tall('server_rack', x, 1, z, 'south')
    p.set(2, 1, 8, 'deadmeridian:metal_table', north='false', south='false', east='true', west='false')
    p.set(3, 1, 8, 'deadmeridian:metal_table', north='false', south='false', east='false', west='true')
    p.mod('computer_monitor', 2, 2, 8, 'north', lit='true')
    p.mod('office_chair', 2, 1, 9, 'north')
    p.mod('generator', 9, 1, 9, 'west')
    p.mod('corpse_sitting', 7, 1, 9, 'north')
    lamps(p, [(5, 5)], 0.6)


def lounge(p, R):
    p.mod('armchair', 2, 1, 3, 'east')
    p.mod('armchair', 2, 1, 5, 'east')
    p.mod('wooden_table', 4, 1, 4, 'east')
    p.mod('wooden_table', 9, 1, 4, 'west')
    p.mod('broken_lcd_tv', 9, 2, 4, 'west')
    for x in range(2, 8):
        p.set(x, 1, 8, 'deadmeridian:wooden_table', north='false', south='false', east='true' if x < 7 else 'false', west='true' if x > 2 else 'false')
        if R.random() < 0.6:
            p.mod('wooden_chair', x, 1, 7, 'south')
    p.mod('chalkboard', 5, 3, 9, 'north')
    p.mod('corpse_sitting', 8, 1, 7, 'west')
    lamps(p, [(5, 5)])


def conference(p, R):
    for x in range(2, 9):
        for z in (4, 5):
            p.set(x, 1, z, 'deadmeridian:wooden_table', north='true' if z == 5 else 'false', south='true' if z == 4 else 'false',
                  east='true' if x < 8 else 'false', west='true' if x > 2 else 'false')
        if R.random() < 0.8:
            p.mod('office_chair', x, 1, 3, 'south')
        if R.random() < 0.8:
            p.mod('office_chair', x, 1, 6, 'north')
    p.mod('chalkboard', 5, 3, 9, 'north')
    p.mod('scattered_papers', 4, 2, 4, 'north')
    p.mod('corpse_doctor', 7, 1, 8, 'west')
    p.blood(6, 1, 8)
    lamps(p, [(3, 5), (7, 5)])


def lab(p, R):
    for x in range(1, 10):
        if x == 5:
            p.chest(x, 1, 9, 'north', LOOT)
        else:
            p.mod('lab_bench', x, 1, 9, 'north')
    for x in (3, 7):
        for z in (3, 5):
            p.mod('lab_bench', x, 1, z, 'south' if z == 3 else 'north')
    for x in (3, 7):
        if R.random() < 0.7:
            p.mod('chemical_flasks', x, 2, 3, 'south')
    p.mod('computer_monitor', 1, 2, 9, 'north', lit='true')
    p.mod('corpse_scientist', 5, 1, 6, R.choice(HORIZ))
    p.blood(5, 1, 7)
    p.tall('specimen_tank_broken' if R.random() < 0.5 else 'specimen_tank', 9, 1, 2, 'west')
    lamps(p, [(3, 4), (7, 4), (5, 7)], 0.4)


def specimen(p, R):
    for x in (2, 4, 6, 8):
        for z in (3, 7):
            p.tall('specimen_tank' if R.random() < 0.55 else 'specimen_tank_broken', x, 1, z, 'north')
    p.mod('hazard_barrel', 1, 1, 9, 'north')
    p.mod('blood_writing_do_not_open', 5, 3, 9, 'north')
    p.mod('corpse_hazmat', 9, 1, 9, 'west')
    p.mod('blood_splatter', 5, 1, 5, 'east')
    lamps(p, [(5, 5)], 0.7)


def autopsy(p, R):
    for x in (2, 5, 8):
        p.cot('stretcher', x, 1, 4, 'south')
        if R.random() < 0.6:
            p.mod('corpse_patient', x, 1, 7, R.choice(HORIZ))
    for x in range(1, 10, 2):
        if R.random() < 0.7:
            p.mod('body_bag', x, 1, 9, 'east')
    p.mod('iv_stand', 3, 1, 3, 'south')
    p.mod('lab_bench', 9, 1, 2, 'west')
    p.mod('blood_pool', 5, 1, 6, 'north')
    p.chest(1, 1, 2, 'east', LOOT)
    lamps(p, [(5, 5)], 0.5)


def cryo(p, R):
    for x in (2, 4, 6, 8):
        for z in (2, 8):
            p.set(x, 0, z, 'blue_ice')
            if R.random() < 0.7:
                p.tall('specimen_tank', x, 1, z, 'south' if z == 2 else 'north')
            else:
                p.set(x, 1, z, 'packed_ice')
    for x in range(1, 10):
        p.set(x, 0, 5, 'packed_ice')
    p.mod('corpse_scientist', 6, 1, 5, 'west')
    p.mod('lab_bench', 9, 1, 5, 'west')
    p.mod('computer_monitor', 9, 2, 5, 'west', lit='true')
    lamps(p, [(5, 3), (5, 7)], 0.3)


def chemical(p, R):
    for x in range(1, 10):
        for z in (1, 9):
            r = R.random()
            if r < 0.45:
                p.mod('hazard_barrel', x, 1, z, 'south' if z == 1 else 'north')
            elif r < 0.65:
                p.mod('lab_bench', x, 1, z, 'south' if z == 1 else 'north')
                if R.random() < 0.6:
                    p.mod('chemical_flasks', x, 2, z, 'south')
    p.mod('corpse_hazmat', 5, 1, 5, 'east')
    p.mod('biohazard_sign', 5, 3, 10, 'north')
    p.chest(9, 1, 5, 'west', LOOT)
    lamps(p, [(5, 5)], 0.6)


def surgery(p, R):
    p.cot('stretcher', 5, 1, 4, 'south')
    for x, z in ((3, 4), (7, 4), (4, 7)):
        p.mod('iv_stand', x, 1, z, 'south')
    p.mod('lab_bench', 9, 1, 4, 'west')
    p.mod('chemical_flasks', 9, 2, 4, 'west')
    p.mod('corpse_slumped_doctor', 1, 1, 8, 'east')
    p.mod('blood_pool', 5, 1, 6, 'east')
    p.mod('wheelchair', 8, 1, 8, 'west')
    lamps(p, [(5, 4)], 0.3)


def greenhouse(p, R):
    for x in range(1, 10):
        for z in (2, 3, 7, 8):
            p.set(x, 0, z, 'moss_block')
            p.set(x, 1, z, R.choice(['short_grass', 'fern', 'brown_mushroom', 'moss_carpet', 'short_grass']))
    p.mod('corpse_scientist', 5, 1, 5, 'east')
    p.mod('chemical_flasks', 9, 1, 5, 'west')
    for x in range(1, 10, 2):
        p.set(x, 5, 5, 'verdant_froglight')
    lamps(p, [(3, 5), (7, 5)], 0.3)


def cells(p, R):
    for x0 in (1, 4, 7):
        if x0 < 7:
            for z in range(6, 10):
                for y in (1, 2, 3):
                    p.set(x0 + 2, y, z, 'iron_bars')
        broken = R.random() < 0.5
        for x in range(x0, min(x0 + 3, 10)):
            for y in (1, 2, 3):
                if not (broken and x == x0 + 1 and y < 3):
                    p.set(x, y, 5, 'iron_bars')
        if R.random() < 0.6:
            p.mod('blood_pool', x0 + 1, 1, 8, R.choice(HORIZ))
        else:
            p.mod('corpse_skeleton', x0 + 1, 1, 8, 'east')
        if R.random() < 0.5:
            p.mod('tally_marks', x0 + 1, 2, 9, 'north')
    p.mod('blood_writing_no_way_out', 5, 3, 1, 'south')
    p.mod('security_camera', 9, 4, 1, 'south')
    lamps(p, [(5, 3)], 0.8)


def generator_room(p, R):
    for x in (2, 4, 6, 8):
        p.mod('generator', x, 1, 8, 'north')
    for x in range(1, 10):
        p.set(x, 5, 8, 'iron_bars')
    for z in range(2, 7):
        if R.random() < 0.6:
            p.mod('oil_drum', 9, 1, z, 'west')
    p.mod('radiation_sign', 5, 3, 9, 'north')
    p.mod('jerry_can', 1, 1, 3, 'east')
    p.mod('corpse_legless', 4, 1, 5, 'east')
    p.blood(5, 1, 5)
    p.chest(1, 1, 2, 'east', LOOT)
    lamps(p, [(5, 4)], 0.8)


def incinerator(p, R):
    for x in (3, 7):
        for y in (1, 2):
            p.set(x - 1, y, 9, 'blast_furnace', facing='north', lit='false')
            p.set(x, y, 9, 'blast_furnace', facing='north', lit='false')
            p.set(x + 1, y, 9, 'blast_furnace', facing='north', lit='false')
    for x in range(1, 10):
        for z in range(6, 9):
            if R.random() < 0.3:
                p.set(x, 0, z, 'gray_concrete_powder')
    for x in (1, 3, 5):
        if R.random() < 0.8:
            p.mod('body_bag', x, 1, 3, 'east')
    p.mod('corpse_torso', 8, 1, 4, 'west')
    p.mod('blood_pool', 7, 1, 4, 'north')
    lamps(p, [(5, 5)], 0.9)


def archive(p, R):
    for z in (2, 4, 6):
        for x in range(1, 9):
            if R.random() < 0.85:
                p.set(x, 1, z, 'bookshelf')
                if R.random() < 0.6:
                    p.set(x, 2, z, 'bookshelf')
    for x in (2, 5, 8):
        p.tall('locker', x, 1, 9, 'north')
    p.mod('scattered_papers', 4, 1, 8, 'east')
    p.mod('scattered_papers', 7, 1, 7, 'north')
    p.chest(9, 1, 8, 'west', RARE)
    p.mod('corpse_scientist', 6, 1, 8, 'east')
    lamps(p, [(5, 3), (5, 7)], 0.7)


def director(p, R):
    p.set(4, 1, 6, 'deadmeridian:wooden_table', north='false', south='false', east='true', west='false')
    p.set(5, 1, 6, 'deadmeridian:wooden_table', north='false', south='false', east='true', west='true')
    p.set(6, 1, 6, 'deadmeridian:wooden_table', north='false', south='false', east='false', west='true')
    p.mod('computer_monitor', 5, 2, 6, 'north', lit='true')
    p.mod('scattered_papers', 6, 2, 6, 'north')
    p.mod('office_chair', 5, 1, 7, 'north')
    p.mod('corpse_doctor', 5, 1, 8, 'east')
    p.mod('blood_pool', 4, 1, 8, 'east')
    for x in (1, 2, 8, 9):
        p.set(x, 1, 9, 'bookshelf')
        p.set(x, 2, 9, 'bookshelf')
    p.mod('armchair', 2, 1, 3, 'east')
    p.mod('armchair', 8, 1, 3, 'west')
    p.chest(9, 1, 6, 'west', RARE)
    lamps(p, [(5, 4)], 0.3)


def observation(p, R):
    for x in range(1, 10):
        for y in (2, 3, 4):
            p.set(x, y, 6, 'glass_pane' if R.random() < 0.7 else 'air')
        p.set(x, 1, 6, p.pal['wall'])
    for x in range(2, 9):
        p.set(x, 1, 5, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 8 else 'false', west='true' if x > 2 else 'false')
    for x in (3, 5, 7):
        p.mod('computer_monitor', x, 2, 5, 'north', lit='true')
        p.mod('office_chair', x, 1, 4, 'south')
    p.tall('specimen_tank_broken', 5, 1, 8, 'north')
    p.mod('corpse_bitten', 3, 1, 8, 'east')
    p.mod('blood_splatter', 7, 1, 8, 'west')
    p.mod('blood_writing_run', 5, 3, 1, 'south')
    lamps(p, [(5, 3), (5, 8)], 0.8)


def specimen_hall(p, R):
    for x in (3, 6, 9, 12):
        for z in (4, 10):
            p.tall('specimen_tank' if R.random() < 0.4 else 'specimen_tank_broken', x, 1, z, 'south')
    for x in range(2, 14):
        p.set(x, 0, 7, 'yellow_concrete' if x % 2 else 'black_concrete')
    p.chest(7, 1, 13, 'north', RARE)
    p.chest(8, 1, 13, 'north', RARE)
    p.mod('corpse_hazmat', 1, 1, 13, 'east')
    p.mod('corpse_scientist', 10, 1, 7, 'north')
    p.blood(11, 1, 7)
    p.mod('blood_splatter', 6, 1, 8, 'east')
    p.mod('blood_writing_infected', 7, 3, 13, 'north')
    for x in (1, 13):
        for z in (5, 9):
            p.mod('hazard_barrel', x, 1, z, 'east')
    lamps(p, [(4, 7), (10, 7), (7, 3), (7, 11)], 0.6)


def big_cafeteria(p, R):
    for z in (4, 8, 12):
        for x in range(2, 12):
            p.set(x, 1, z, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 11 else 'false', west='true' if x > 2 else 'false')
            if R.random() < 0.6:
                p.mod('metal_bench', x, 1, z - 1, 'south')
            if R.random() < 0.6:
                p.mod('metal_bench', x, 1, z + 1, 'north')
    for z in range(2, 13):
        p.set(13, 1, z, 'smooth_stone')
    p.mod('cash_register', 13, 2, 6, 'west')
    p.set(13, 2, 9, 'cauldron')
    p.chest(13, 1, 13, 'west', LOOT)
    for x, z in ((4, 6), (9, 10)):
        p.mod('corpse_bitten', x, 1, z, R.choice(HORIZ))
        p.blood(x + 1, 1, z)
    p.mod('blood_writing_help', 7, 3, 14, 'north')
    lamps(p, [(4, 4), (10, 4), (4, 10), (10, 10)], 0.5)


def hub(level, seed):
    p = P('hub%d' % level, 15, LH, 15, seed, level)
    shell(p)
    target = pool('l%d/corridors' % level)
    for x, z, f in ((7, 0, 'north'), (14, 10, 'east'), (0, 11, 'west'), (7, 14, 'south')):
        core = level == 3 and f == 'north'
        p.jig(x, 1, z, f, DOOR if core else CORRIDOR, pool('l3/core') if core else target)
        opening(p, x, z, f)
        door_frame(p, x, z, f, reader=core)
    stair_run(p, 1, 8)
    if level < 3:
        stair_hole(p, 10, 4, pool('hub%d' % (level + 1)))
        for nz in range(3, 8):
            for nx in range(10, 14):
                for y in range(1, 4):
                    p.keep.add((nx, y, nz))
        sign = 'radiation_sign' if level == 2 else 'biohazard_sign'
        p.mod(sign, 12, 3, 1, 'south')
    for x, z in ((5, 3), (9, 9), (5, 11)):
        p.lamp(x, LH - 2, z, p.R.random() < 0.6)
    p.mod('security_camera', 13, 4, 13, 'north')
    desk = [(5, 12), (6, 12), (7, 12)]
    for x, z in desk:
        p.set(x, 1, z, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 7 else 'false', west='true' if x > 5 else 'false')
    p.mod('computer_monitor', 6, 2, 12, 'north', lit='true')
    p.mod('corpse_soldier' if level == 1 else ('corpse_scientist' if level == 2 else 'corpse_hazmat'), 8, 1, 11, 'east')
    p.blood(9, 1, 11)
    text = {1: 'evacuated', 2: 'do_not_open', 3: 'run'}[level]
    p.mod('blood_writing_' + text, 4, 3, 13, 'north')
    for i in range(3):
        p.set(10 + i, 3, 0, p.pal['stripe'])
    return finish(p)


def shaft(seed):
    p = P('shaft', 10, LH, 11, seed, 1)
    shell(p)
    for x in range(1, 9):
        for z in range(1, 10):
            p.set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'andesite')
    stair_run(p, 1, 8)
    stair_hole(p, 5, 4, pool('hub1'))
    p.mod('biohazard_sign', 4, 3, 1, 'south')
    p.mod('blood_writing_stay_away', 6, 3, 9, 'north')
    p.mod('corpse_soldier_sitting', 8, 1, 9, 'north')
    p.lamp(4, LH - 2, 3, True)
    p.lamp(6, LH - 2, 8, True)
    return finish(p)


def surface(seed):
    SX, SZ, SY = 44, 36, 14
    p = P('surface', SX, SY, SZ, seed, 1)
    R = p.R

    def ground(x, z):
        n = noise2(x, z, 4, 91)
        road = 18 <= x <= 25 and z >= 22 or 4 <= x <= 40 and 25 <= z <= 31
        if road:
            return 'gravel' if n > 0.82 else 'gray_concrete'
        return 'grass_block' if n < 0.62 else ('coarse_dirt' if n < 0.78 else 'gravel')
    p.ground(ground)
    for x in range(SX):
        for z in (0, SZ - 1):
            if z == SZ - 1 and 18 <= x <= 25:
                continue
            fence(p, x, z, x % 4 == 0)
    for z in range(SZ):
        for x in (0, SX - 1):
            fence(p, x, z, z % 4 == 0)
    bx0, bx1, bz0, bz1 = 8, 35, 4, 20
    for x in range(bx0, bx1 + 1):
        for z in range(bz0, bz1 + 1):
            p.set(x, 0, z, 'light_gray_concrete' if (x + z) % 2 else 'white_concrete')
    p.walls(bx0, bz0, bx1, bz1, 1, 5, 'white_concrete')
    for x in range(bx0, bx1 + 1):
        p.set(x, 1, bz0, 'gray_concrete')
        p.set(x, 1, bz1, 'gray_concrete')
        p.set(x, 5, bz0, 'light_blue_concrete')
        p.set(x, 5, bz1, 'light_blue_concrete')
    for z in range(bz0, bz1 + 1):
        p.set(bx0, 1, z, 'gray_concrete')
        p.set(bx1, 1, z, 'gray_concrete')
        p.set(bx0, 5, z, 'light_blue_concrete')
        p.set(bx1, 5, z, 'light_blue_concrete')
    p.carve(bx0 + 1, 1, bz0 + 1, bx1 - 1, 5, bz1 - 1)
    p.fill(bx0, 6, bz0, bx1, 6, bz1, 'gray_concrete')
    for x in range(bx0, bx1 + 1):
        p.set(x, 7, bz0, 'smooth_stone_slab', type='bottom', waterlogged='false')
        p.set(x, 7, bz1, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for z in range(bz0, bz1 + 1):
        p.set(bx0, 7, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
        p.set(bx1, 7, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in range(bx0 + 2, bx1 - 1, 3):
        for zz in (bz0, bz1):
            for y in (2, 3, 4):
                p.set(x, y, zz, 'glass_pane')
    for x in range(20, 24):
        p.carve(x, 1, bz1, x, 3, bz1)
    p.door(20, 1, bz1, 'north', True, 'iron_door', 'left')
    p.door(23, 1, bz1, 'north', False, 'iron_door', 'right')
    p.mod('wooden_barricade', 21, 1, bz1, 'north')
    p.mod('keycard_reader', 24, 2, bz1 + 1, 'south')
    for x in range(19, 25):
        for z in (21, 22):
            p.set(x, 4, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in (19, 24):
        for y in range(1, 4):
            p.set(x, y, 22, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    p.fill(bx0 + 1, 1, 12, 27, 5, 12, 'white_concrete')
    p.carve(21, 1, 12, 22, 3, 12)
    p.fill(27, 1, bz0 + 1, 27, 5, 11, 'white_concrete')
    p.carve(27, 1, 8, 27, 2, 8)
    p.door(27, 1, 8, 'east', False, 'iron_door')
    p.mod('keycard_reader', 28, 2, 9, 'east')
    for x in range(12, 18):
        p.set(x, 1, 16, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 17 else 'false', west='true' if x > 12 else 'false')
    p.mod('computer_monitor', 13, 2, 16, 'south', lit='false')
    p.mod('computer_monitor', 15, 2, 16, 'south', lit='true')
    p.mod('office_chair', 14, 1, 17, 'north')
    p.mod('metal_bench', 30, 1, 18, 'west')
    p.mod('metal_bench', 30, 1, 17, 'west')
    p.mod('corpse_soldier', 24, 1, 15, 'north')
    p.blood(24, 1, 16)
    p.mod('security_camera', bx1 - 1, 4, bz1 - 1, 'north')
    p.tall('locker', bx0 + 1, 1, 14, 'east')
    p.tall('locker', bx0 + 1, 1, 15, 'east')
    p.chest(bx0 + 1, 1, 18, 'east', LOOT)
    for x in range(10, 26, 5):
        for z in (6, 9):
            p.set(x, 1, z, 'deadmeridian:metal_table', north='false', south='false', east='false', west='false')
            p.mod('computer_monitor', x, 2, z, 'south', lit='false')
            if R.random() < 0.6:
                p.mod('office_chair', x, 1, z + 1, 'north')
    p.mod('scattered_papers', 14, 1, 7, 'east')
    p.mod('corpse_scientist', 18, 1, 8, 'east')
    p.mod('biohazard_sign', 29, 3, 5, 'south')
    stair_hole(p, 29, 6, pool('shaft'))
    p.mod('radiation_sign', 33, 3, 5, 'south')
    p.mod('blood_writing_do_not_open', 34, 3, 9, 'west')
    for y in range(1, 6):
        for x in (33, 34):
            p.set(x, y, 13, 'iron_bars' if y < 5 else 'gray_concrete')
    p.fill(32, 1, 14, 34, 5, 19, 'gray_concrete')
    p.carve(33, 1, 15, 33, 4, 18)
    p.door(33, 1, 14, 'north', True, 'iron_door')
    p.mod('corpse_bitten', 33, 1, 17, 'north')
    for x, z in ((12, 8), (20, 8), (14, 16), (24, 17), (30, 9)):
        p.lamp(x, 5, z, R.random() < 0.6)
    p.mod('satellite_dish', 12, 7, 8, 'south')
    for y in range(7, 13):
        p.set(30, y, 17, 'iron_bars')
    p.set(30, 13, 17, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    p.mod('generator', 37, 1, 6, 'west')
    p.mod('generator', 37, 1, 8, 'west')
    p.mod('oil_drum', 39, 1, 6, 'north')
    p.mod('hazard_barrel', 39, 1, 8, 'north')
    p.vehicle('suv_black', 10, 1, 28, 'west')
    p.vehicle('ambulance', 33, 1, 27, 'west')
    for x in (17, 26):
        for y in range(1, 4):
            p.set(x, y, SZ - 1, 'stone_bricks')
    for x in range(18, 22):
        p.set(x, 2, SZ - 1, 'white_wool' if x % 2 else 'red_wool')
    p.set(18, 1, SZ - 1, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    p.walls(27, 31, 30, 34, 1, 3, 'light_gray_concrete')
    p.carve(28, 1, 32, 29, 3, 33)
    p.fill(27, 4, 31, 30, 4, 34, 'gray_concrete')
    p.carve(27, 1, 32, 27, 2, 32)
    p.set(28, 2, 31, 'glass_pane')
    p.set(30, 2, 33, 'glass_pane')
    p.mod('metal_chair', 29, 1, 33, 'west')
    p.mod('corpse_soldier_sitting', 28, 1, 32, 'east')
    for x, z in ((19, 33), (24, 30), (15, 29)):
        p.mod('concrete_barrier', x, 1, z, 'east')
    p.mod('czech_hedgehog', 14, 1, 33, 'north')
    for vx, vz in ((3, 16), (3, 21)):
        p.fill(vx, 1, vz, vx + 2, 2, vz + 2, 'light_gray_concrete')
        for x in range(vx, vx + 3):
            for z in range(vz, vz + 3):
                p.set(x, 3, z, 'iron_bars' if (x + z) % 2 else 'iron_trapdoor', **({} if (x + z) % 2 else {'facing': 'north', 'half': 'bottom', 'open': 'false', 'powered': 'false', 'waterlogged': 'false'}))
        p.mod('biohazard_sign', vx + 1, 2, vz + 3, 'south')
    for x, z in ((6, 3), (38, 3), (6, 23), (38, 23)):
        for y in range(1, 5):
            p.set(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        p.set(x, 5, z, 'smooth_stone')
        p.mod('searchlight', x, 6, z, 'south' if z < 10 else 'north')
    for x, z, h in ((3, 10, 5), (40, 18, 4), (4, 33, 4), (40, 33, 5)):
        if p.get(x, 1, z) in (None, 'air'):
            p.tree(x, z, h)
    p.weather(glass=0.5, crack=0.05, floor_moss=0.05, cobweb=0.04, vine=0.03, walls=('white_concrete', 'light_gray_concrete', 'gray_concrete'))
    p.fill_air()
    p.grow(0.4)
    p.validate(verbose=False)
    p.seal()
    return p


def fence(p, x, z, post):
    if post:
        for y in range(1, 4):
            p.set(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        p.mod('barbed_wire', x, 4, z, 'north')
    else:
        for y in range(1, 4):
            p.set(x, y, z, 'iron_bars')


ROOMS = {
    1: [('office', office, 3), ('security', security, 2), ('dorm', dorm, 3), ('cafeteria', cafeteria, 2), ('storage', storage, 2),
        ('decon', decon, 2), ('server', server, 2), ('lounge', lounge, 2), ('conference', conference, 2)],
    2: [('lab', lab, 4), ('specimen', specimen, 3), ('autopsy', autopsy, 2), ('cryo', cryo, 2), ('chemical', chemical, 2),
        ('surgery', surgery, 2), ('greenhouse', greenhouse, 1), ('office', office, 1), ('director', director, 1), ('server', server, 1)],
    3: [('cells', cells, 4), ('generator', generator_room, 2), ('incinerator', incinerator, 2), ('archive', archive, 1),
        ('observation', observation, 3), ('storage', storage, 2), ('chemical', chemical, 1), ('specimen', specimen, 2)],
}
BIG = {1: [('big_cafeteria', big_cafeteria, 2)], 2: [('big_specimen', specimen_hall, 1)], 3: [('specimen_hall', specimen_hall, 3)]}


def build_level(level):
    base = 9000 + level * 1000
    pieces = {
        'corridor': corridor(level, base + 1),
        'corridor_blocked': corridor(level, base + 2, 1),
        'corridor_bloody': corridor(level, base + 3, 2),
        'corridor_med': corridor(level, base + 4, 3),
        'corner': corner(level, base + 5),
        'junction': junction(level, base + 6),
        'cross': junction(level, base + 7, True),
        'corridor_end': plug('corridor_end', CORRIDOR, level, base + 8),
        'door_end': plug('door_end', DOOR, level, base + 9),
        'hub': hub(level, base + 10),
    }
    rooms = []
    for i, (name, fn, w) in enumerate(ROOMS[level]):
        pieces['room_' + name] = room('room_' + name, level, base + 100 + i, fn)
        rooms.append(('room_' + name, w))
    for i, (name, fn, w) in enumerate(BIG[level]):
        pieces[name] = room(name, level, base + 200 + i, fn, size=15)
        rooms.append((name, w))
    pools = {
        'l%d/corridors' % level: (pool('l%d/corridor_ends' % level), [('corridor', 5), ('corridor_blocked', 1), ('corridor_bloody', 1), ('corridor_med', 1),
                                                                                  ('corner', 2), ('junction', 2), ('cross', 1)]),
        'l%d/corridor_ends' % level: ('minecraft:empty', [('corridor_end', 1)]),
        'l%d/rooms' % level: (pool('l%d/door_ends' % level), rooms),
        'l%d/door_ends' % level: ('minecraft:empty', [('door_end', 1)]),
        'hub%d' % level: ('minecraft:empty', [('hub', 1)]),
    }
    if level == 3:
        pools['l3/core'] = (pool('l3/door_ends'), [('specimen_hall', 1)])
    if level == 1:
        pieces['shaft'] = shaft(base + 11)
        pools['shaft'] = ('minecraft:empty', [('shaft', 1)])
    return pieces, pools


def write_all(levels, start, extra=None):
    shutil.rmtree(os.path.join(DATA, 'structure', SITE), ignore_errors=True)
    shutil.rmtree(os.path.join(DATA, 'worldgen/template_pool', SITE), ignore_errors=True)
    start.save(os.path.join(DATA, 'structure', SITE, 'surface.nbt'))
    pools = {'start': ('minecraft:empty', [('surface', 1)])}
    for name, (p, pool_def) in (extra or {}).items():
        p.save(os.path.join(DATA, 'structure', SITE, name + '.nbt'))
        pools[name] = pool_def
    for level, (pieces, lp) in levels.items():
        for name, p in pieces.items():
            p.save(os.path.join(DATA, 'structure', SITE, 'l%d' % level, name + '.nbt'))
        for key, (fallback, elements) in lp.items():
            pools[key] = (fallback, [('l%d/%s' % (level, n), w) for n, w in elements])
    
    for key, (fallback, elements) in pools.items():
        path = os.path.join(DATA, 'worldgen/template_pool', SITE, key + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({'fallback': fallback, 'elements': [{'weight': w, 'element': {
            'element_type': 'minecraft:single_pool_element', 'location': pool(n),
            'processors': 'minecraft:empty', 'projection': 'rigid'}} for n, w in elements]}, open(path, 'w'), indent=2)
    return pools


def rotate_piece(piece, turns):
    sx, sy, sz = piece.size
    blocks = {}
    for (x, y, z), b in piece.blocks.items():
        nx, nz, cd, cw = x, z, sz, sx
        for _ in range(turns):
            nx, nz = cd - 1 - nz, nx
            cw, cd = cd, cw
        blocks[(nx, y, nz)] = b
    jigs = []
    for x, y, z, front, top, name, pool, final in piece.jigsaws:
        nx, nz, cd, cw = x, z, sz, sx
        f, t = front, top
        for _ in range(turns):
            nx, nz = cd - 1 - nz, nx
            cw, cd = cd, cw
            if f in FACINGS:
                f = FACINGS[(FACINGS.index(f) + 1) % 4]
            if t in FACINGS:
                t = FACINGS[(FACINGS.index(t) + 1) % 4]
        jigs.append((nx, y, nz, f, t, name, pool, final))
    size = (sx if turns % 2 == 0 else sz, sy, sz if turns % 2 == 0 else sx)
    return blocks, jigs, size


OFFSET = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPPOSITE = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}


def assemble(levels, start, pools, seed, depth=9, max_dist=48, extra=None):
    rng = random.Random(seed)
    lookup = {name: p for name, (p, _) in (extra or {}).items()}
    for level, (pieces, lp) in levels.items():
        for name, p in pieces.items():
            lookup['l%d/%s' % (level, name)] = p
    lookup['surface'] = start
    placed = []
    boxes = []
    blocks, jigs, size = rotate_piece(start, 0)
    queue = [(blocks, jigs, size, (0, 0, 0), 0, 'surface', 0)]
    boxes.append(((0, 0, 0), size))
    while queue:
        blocks, jigs, size, pos, d, name, turns = queue.pop(0)
        placed.append((blocks, pos, name, size))
        ordered = sorted(jigs, key=lambda j: 0 if j[3] in ('up', 'down') else 1)
        for x, y, z, front, top, jname, target, final in ordered:
            if not target or target == 'minecraft:empty':
                continue
            key = target.split(SITE + '/')[1]
            fallback, elements = pools[key]
            cands = []
            if d < depth:
                bag = [n for n, w in elements for _ in range(w)]
                rng.shuffle(bag)
                for n in bag:
                    if n not in cands:
                        cands.append(n)
            if fallback != 'minecraft:empty':
                cands += [n for n, _ in pools[fallback.split(SITE + '/')[1]][1]]
            ox, oy, oz = OFFSET[front]
            tx, ty, tz = pos[0] + x + ox, pos[1] + y + oy, pos[2] + z + oz
            done = False
            for n in cands:
                for t in rng.sample([0, 1, 2, 3], 4):
                    rb, rj, rs = rotate_piece(lookup[n], t)
                    for kx, ky, kz, kf, kt, kname, kpool, kfinal in rj:
                        if kname != jname or kf != OPPOSITE[front]:
                            continue
                        if front in ('up', 'down') and kt != top:
                            continue
                        b0 = (tx - kx, ty - ky, tz - kz)
                        b1 = (b0[0] + rs[0], b0[1] + rs[1], b0[2] + rs[2])
                        if any(not (b1[0] <= a[0] or b0[0] >= a[0] + s[0] or b1[1] <= a[1] or b0[1] >= a[1] + s[1] or b1[2] <= a[2] or b0[2] >= a[2] + s[2]) for a, s in boxes):
                            continue
                        cx, cz = start.size[0] // 2, start.size[2] // 2
                        if max(abs(b0[0] - cx), abs(b0[2] - cz), abs(b1[0] - cx), abs(b1[2] - cz)) > max_dist:
                            continue
                        boxes.append((b0, rs))
                        queue.append((rb, [j for j in rj if (j[0], j[1], j[2]) != (kx, ky, kz)], rs, b0, d + 1, n, t))
                        done = True
                        break
                    if done:
                        break
                if done:
                    break
    return placed


def compose(placed):
    xs = [p[0] for _, p, _, _ in placed] + [p[0] + s[0] for _, p, _, s in placed]
    ys = [p[1] for _, p, _, _ in placed] + [p[1] + s[1] for _, p, _, s in placed]
    zs = [p[2] for _, p, _, _ in placed] + [p[2] + s[2] for _, p, _, s in placed]
    out = Struct(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    for blocks, (px, py, pz), name, size in placed:
        for (x, y, z), b in blocks.items():
            if b[0] != 'jigsaw':
                out.blocks[(x + px - min(xs), y + py - min(ys), z + pz - min(zs))] = b
    return out, min(ys)


if __name__ == '__main__':
    levels = {lv: build_level(lv) for lv in (1, 2, 3)}
    start = surface(9001)
    pools = write_all(levels, start)
    worldgen('research_facility', 9, 48, 3, adaptation='none', margin=4, start='research')
    loot('research_facility')
    loot('research_rare')
    os.makedirs(PREV, exist_ok=True)
    for seed in (1, 2, 3):
        placed = assemble(levels, start, pools, seed)
        names = [n for _, _, n, _ in placed]
        print('seed', seed, 'pieces', len(placed), {lv: sum(1 for n in names if n.startswith('l%d/' % lv)) for lv in (1, 2, 3)},
              'rooms', sum(1 for n in names if '/room_' in n or 'specimen' in n or 'cafeteria' in n))
        comp, y0 = compose(placed)
        surface_y = -y0
        for lv in (1, 2, 3):
            cut = Struct(*comp.size)
            ly = surface_y - (lv + 1) * LH
            cut.blocks = {k: v for k, v in comp.blocks.items() if ly <= k[1] < ly + LH - 1}
            cut.render(os.path.join(PREV, 'research_%d_l%d.png' % (seed, lv)), yaw=-30, pitch=60, scale=8, size=(1600, 1200))
        if seed == 1:
            comp.render(os.path.join(PREV, 'research_full.png'), yaw=-30, pitch=25, scale=6, size=(1600, 1200))
            start.preview('research_surface', cut=(4,))
