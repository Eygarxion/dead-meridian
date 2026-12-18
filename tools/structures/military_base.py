import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, HORIZ, STEP, OPP, write_single, worldgen, loot

SX, SY, SZ = 64, 20, 60
S = B(SX, SY, SZ, seed=6203)
R = S.R
LOOT = 'deadmeridian:chests/military_base'
ARMORY = 'deadmeridian:chests/military_armory'
OLIVE = 'green_terracotta'
CONC = 'light_gray_concrete'


def ground():
    def fn(x, z):
        n = noise2(x, z, 4, 61)
        inside = 2 <= x <= 61 and 2 <= z <= 57
        road = 28 <= x <= 35 and z >= 40 or 22 <= x <= 47 and 26 <= z <= 44
        pad = 48 <= x <= 62 and 26 <= z <= 42
        if road or pad:
            return 'gravel' if n > 0.86 else ('gray_concrete' if noise2(x, z, 2, 62) < 0.8 else 'gray_concrete_powder')
        if inside:
            if n > 0.66:
                return 'coarse_dirt'
            if n > 0.5:
                return 'gravel'
            return 'grass_block'
        return 'grass_block' if n < 0.7 else 'coarse_dirt'
    S.ground(fn)
    cx, cz = 55, 34
    for x in range(48, 63):
        for z in range(27, 42):
            d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
            if 5.6 < d < 6.6:
                S.set(x, 0, z, 'yellow_concrete')
            elif d <= 5.6:
                S.set(x, 0, z, 'gray_concrete')
    for z in range(31, 38):
        S.set(53, 0, z, 'white_concrete')
        S.set(57, 0, z, 'white_concrete')
    for x in range(54, 57):
        S.set(x, 0, 34, 'white_concrete')
    for x in range(23, 47, 4):
        for z in range(27, 31):
            S.set(x, 0, z, 'yellow_concrete')


def fence():
    gate = range(27, 37)
    for x in range(1, SX - 1):
        for z in (1, SZ - 2):
            if z == SZ - 2 and x in gate:
                continue
            fence_post(x, z, x % 5 == 0)
    for z in range(1, SZ - 1):
        for x in (1, SX - 2):
            fence_post(x, z, z % 5 == 0)
    for x in (26, 37):
        for y in range(1, 4):
            S.set(x, y, SZ - 2, 'stone_bricks')
        S.set(x, 4, SZ - 2, 'stone_brick_slab', type='bottom', waterlogged='false')
    S.set(27, 1, SZ - 2, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    for x in range(28, 33):
        S.set(x, 2, SZ - 2, 'white_wool' if x % 2 else 'red_wool')
    S.set(27, 2, SZ - 2, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')


def fence_post(x, z, post):
    if post:
        for y in range(1, 4):
            S.set(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        S.mod('barbed_wire', x, 4, z, 'north')
    else:
        broken = noise2(x, z, 3, 63) > 0.8
        for y in range(1, 2 if broken else 4):
            S.set(x, y, z, 'iron_bars')
        if not broken:
            S.mod('barbed_wire', x, 4, z, 'north')


def hut(x0, z0, x1, z1, h, wall, roof, door, windows=True, floor='gray_concrete'):
    S.fill(x0, 0, z0, x1, 0, z1, floor)
    S.walls(x0, z0, x1, z1, 1, h, wall)
    S.carve(x0 + 1, 1, z0 + 1, x1 - 1, h, z1 - 1)
    S.fill(x0, h + 1, z0, x1, h + 1, z1, roof)
    if windows:
        for x in range(x0 + 2, x1 - 1, 3):
            for zz in (z0, z1):
                S.set(x, 2, zz, 'glass_pane')
                if h >= 4:
                    S.set(x, 3, zz, 'glass_pane')
    dx, dz, facing = door
    S.carve(dx, 1, dz, dx, 2, dz)
    S.door(dx, 1, dz, facing, R.random() < 0.5, 'iron_door')


def barracks():
    x0, x1, z0, z1 = 4, 25, 4, 15
    hut(x0, z0, x1, z1, 4, OLIVE, 'gray_concrete', (14, z1, 'north'))
    S.carve(x0 + 1, 1, z1, x0 + 1, 2, z1)
    for x in range(x0 + 2, x1 - 1, 3):
        for zz in (z0,):
            S.set(x, 2, zz, 'glass_pane')
    for x in range(x0 + 1, x1, 2):
        if x in (13, 14, 15):
            continue
        if R.random() < 0.85:
            S.cot('military_cot', x, 1, z0 + 1, 'south')
        S.tall('locker', x, 1, z1 - 1, 'north') if R.random() < 0.5 else S.mod('ammo_crate', x, 1, z1 - 1, 'north')
    S.tall('weapon_rack', 13, 1, z0 + 1, 'south')
    S.tall('weapon_rack', 15, 1, z0 + 1, 'south')
    S.chest(14, 1, z0 + 1, 'south', LOOT)
    S.mod('corpse_soldier', 9, 1, 9, 'east')
    S.blood(10, 1, 9)
    S.mod('corpse_soldier_sitting', 22, 1, 10, 'west')
    S.blood(21, 1, 10, 'blood_splatter')
    S.mod('scattered_papers', 17, 1, 9, 'north')
    S.mod('jerry_can', 6, 1, 9, 'east')
    for x in (8, 14, 20):
        S.lamp(x, 4, 9, None)
    S.mod('blood_writing_no_way_out', 8, 2, z1 + 1, 'south')


def command():
    x0, x1, z0, z1 = 30, 46, 4, 18
    S.fill(x0, 0, z0, x1, 0, z1, 'gray_concrete')
    for k, y0 in enumerate((0, 5)):
        S.walls(x0, z0, x1, z1, y0 + 1, y0 + 4, CONC)
        S.carve(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y0 + 4, z1 - 1)
        S.fill(x0, y0 + 5, z0, x1, y0 + 5, z1, 'gray_concrete')
        for x in range(x0 + 2, x1 - 1, 3):
            S.set(x, y0 + 2, z1, 'glass_pane')
            S.set(x, y0 + 3, z1, 'glass_pane')
            S.set(x, y0 + 3, z0, 'glass_pane')
    for x in range(x0, x1 + 1):
        S.set(x, 11, z0, 'smooth_stone_slab', type='bottom', waterlogged='false')
        S.set(x, 11, z1, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for z in range(z0, z1 + 1):
        S.set(x0, 11, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
        S.set(x1, 11, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    S.carve(38, 1, z1, 39, 3, z1)
    S.door(38, 1, z1, 'north', True, 'iron_door', 'left')
    S.door(39, 1, z1, 'north', False, 'iron_door', 'right')
    for x in range(37, 41):
        for z in (19, 20):
            S.set(x, 4, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in (37, 40):
        for y in range(1, 4):
            S.set(x, y, 20, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    for i in range(4):
        S.stairs(x0 + 1, 1 + i, z0 + 3 + i, 'south', 'polished_andesite_stairs')
    S.carve(x0 + 1, 5, z0 + 3, x0 + 1, 5, z0 + 6)
    S.set(x0 + 2, 6, z0 + 3, 'iron_bars')
    S.set(x0 + 2, 6, z0 + 4, 'iron_bars')
    S.set(x0 + 2, 6, z0 + 5, 'iron_bars')
    S.mod('map_table', 38, 1, 10, 'south')
    S.mod('map_table', 39, 1, 10, 'south')
    for x in (37, 40):
        S.mod('metal_chair', x, 1, 10, 'east' if x == 37 else 'west')
    for x in (43, 44, 45):
        S.set(x, 1, z0 + 1, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 45 else 'false', west='true' if x > 43 else 'false')
    S.mod('radio_station', 43, 2, z0 + 1, 'south')
    S.mod('computer_monitor', 44, 2, z0 + 1, 'south', lit='true')
    S.mod('computer_monitor', 45, 2, z0 + 1, 'south', lit='false')
    S.mod('office_chair', 44, 1, z0 + 2, 'north')
    S.tall('radio_rack', 34, 1, z0 + 1, 'south')
    S.tall('radio_rack', 35, 1, z0 + 1, 'south')
    S.mod('generator', 45, 1, z1 - 2, 'west')
    S.chest(x0 + 1, 1, z1 - 1, 'east', LOOT)
    S.mod('corpse_soldier', 41, 1, 13, 'north')
    S.blood(41, 1, 12)
    S.mod('scattered_papers', 36, 1, 13, 'east')
    S.mod('security_camera', 45, 4, z1 - 1, 'north')
    for x, z in ((35, 9), (42, 9), (35, 15), (42, 15)):
        S.lamp(x, 4, z)
    y = 5
    for x in range(x0 + 4, x1 - 1, 2):
        if R.random() < 0.6:
            S.cot('military_cot', x, y + 1, z0 + 1, 'south')
    S.set(40, y + 1, 12, 'deadmeridian:wooden_table', north='false', south='false', east='false', west='false')
    S.mod('radio_station', 40, y + 2, 12, 'west')
    S.tall('server_rack', 44, y + 1, z1 - 1, 'north')
    S.tall('server_rack', 45, y + 1, z1 - 1, 'north')
    S.mod('corpse_soldier_sitting', 36, y + 1, z1 - 1, 'north')
    S.mod('blood_writing_help', 38, y + 2, z0 + 1, 'south')
    S.chest(x1 - 1, y + 1, z0 + 6, 'west', LOOT)
    for x, z in ((36, 10), (42, 10)):
        S.lamp(x, y + 4, z, True)
    S.mod('satellite_dish', 33, 11, 7, 'south')
    S.mod('satellite_dish', 43, 11, 8, 'south')
    for y in range(11, 19):
        S.set(38, y, 11, 'iron_bars')
    S.set(38, 19, 11, 'lightning_rod', facing='up', powered='false', waterlogged='false')


def armory():
    x0, x1, z0, z1 = 51, 61, 4, 14
    S.fill(x0, 0, z0, x1, 0, z1, 'gray_concrete')
    S.walls(x0, z0, x1, z1, 1, 4, 'polished_andesite')
    S.carve(x0 + 1, 1, z0 + 1, x1 - 1, 4, z1 - 1)
    S.fill(x0, 5, z0, x1, 5, z1, 'polished_andesite')
    S.fill(x0 + 1, 6, z0 + 1, x1 - 1, 6, z1 - 1, 'gravel')
    S.carve(56, 1, z1, 56, 2, z1)
    S.door(56, 1, z1, 'north', False, 'iron_door')
    S.mod('keycard_reader', 57, 2, z1 + 1, 'south')
    for x in range(x0 + 1, x1, 2):
        S.tall('weapon_rack', x, 1, z0 + 1, 'south')
    for z in range(z0 + 3, z1 - 1, 2):
        S.mod('ammo_crate', x0 + 1, 1, z, 'east')
        if R.random() < 0.6:
            S.mod('ammo_crate', x0 + 1, 2, z, 'east')
    S.chest(x1 - 1, 1, z0 + 4, 'west', ARMORY)
    S.chest(x1 - 1, 1, z0 + 6, 'west', ARMORY)
    S.chest(x1 - 1, 1, z0 + 8, 'west', LOOT)
    S.mod('corpse_soldier', 56, 1, 9, 'north')
    S.blood(57, 1, 9)
    S.mod('security_camera', x1 - 1, 4, z1 - 1, 'north')
    S.lamp(56, 4, 8, True)
    for x in range(x0, x1 + 1, 2):
        S.mod('sandbag', x, 1, z1 + 2, 'north')


def tent(x0, z0, length, wool, inside):
    for i in range(length):
        z = z0 + i
        for x, y in ((x0, 1), (x0, 2), (x0 + 1, 3), (x0 + 2, 4), (x0 + 3, 4), (x0 + 4, 3), (x0 + 5, 2), (x0 + 5, 1)):
            S.set(x, y, z, wool)
    for z in (z0, z0 + length - 1):
        for x in range(x0 + 1, x0 + 5):
            for y in range(1, 4):
                if (x, y) in ((x0 + 1, 3), (x0 + 4, 3)):
                    continue
                S.set(x, y, z, wool)
    for y in (1, 2):
        S.set(x0 + 2, y, z0 + length - 1, 'air')
        S.set(x0 + 3, y, z0 + length - 1, 'air')
    for x in range(x0 + 1, x0 + 5):
        for z in range(z0 + 1, z0 + length - 1):
            S.set(x, 0, z, 'coarse_dirt')
    inside(x0, z0, length)


def medical(x0, z0, length):
    for z in range(z0 + 1, z0 + length - 2, 2):
        if R.random() < 0.8:
            S.cot('stretcher', x0 + 1, 1, z, 'east')
    S.mod('iv_stand', x0 + 3, 1, z0 + 2, 'west')
    S.mod('iv_stand', x0 + 3, 1, z0 + 6, 'west')
    if S.get(x0 + 4, 1, z0 + 4) in (None, 'air'):
        S.mod('corpse_patient', x0 + 4, 1, z0 + 4, 'north')
    S.blood(x0 + 3, 1, z0 + 4)
    S.chest(x0 + 4, 1, z0 + 1, 'west', LOOT)


def mess(x0, z0, length):
    for z in range(z0 + 2, z0 + length - 2, 3):
        S.set(x0 + 2, 1, z, 'deadmeridian:wooden_table', north='false', south='false', east='true', west='false')
        S.set(x0 + 3, 1, z, 'deadmeridian:wooden_table', north='false', south='false', east='false', west='true')
        S.mod('stool', x0 + 2, 1, z + 1, 'north')
        S.mod('stool', x0 + 3, 1, z - 1, 'south')
    S.set(x0 + 1, 1, z0 + 1, 'barrel', facing='up', open='false')
    S.set(x0 + 4, 1, z0 + 1, 'cauldron')
    S.mod('corpse_bitten', x0 + 3, 1, z0 + length - 3, 'west')


def body_bags():
    for i, x in enumerate(range(5, 17, 2)):
        if R.random() < 0.85:
            S.mod('body_bag', x, 1, 41, 'north')
    S.mod('blood_pool', 9, 1, 43, 'east')


def tower(x0, z0, facing):
    h = 6
    for dx in (0, 3):
        for dz in (0, 3):
            for y in range(1, h):
                S.set(x0 + dx, y, z0 + dz, 'spruce_log', axis='y')
    S.fill(x0, h, z0, x0 + 3, h, z0 + 3, 'spruce_planks')
    for x in range(x0, x0 + 4):
        for z in range(z0, z0 + 4):
            if x in (x0, x0 + 3) or z in (z0, z0 + 3):
                S.mod('sandbag', x, h + 1, z, OPP[facing])
    for dx in (0, 3):
        for dz in (0, 3):
            for y in range(h + 2, h + 4):
                S.set(x0 + dx, y, z0 + dz, 'spruce_fence')
    S.fill(x0, h + 4, z0, x0 + 3, h + 4, z0 + 3, 'spruce_slab', type='bottom', waterlogged='false')
    lx, lz = x0 + 1, z0 + 4
    S.set(lx, h, z0 + 3, 'spruce_trapdoor', facing='south', half='top', open='true', powered='false', waterlogged='false')
    for y in range(1, h + 1):
        S.set(lx, y, lz, 'ladder', facing='south', waterlogged='false')
    S.set(lx, h, z0 + 3, 'spruce_planks')
    S.set(lx, h + 1, z0 + 3, 'air')
    for y in range(1, h + 1):
        S.set(lx, y, z0 + 3, 'spruce_planks')
    S.mod('searchlight', x0 + 2, h + 1, z0 + 1, facing)
    S.mod('corpse_soldier_sitting', x0 + 1, h + 1, z0 + 1, OPP[facing])


def bunker(x0, z0, facing):
    for x in range(x0, x0 + 4):
        for z in range(z0, z0 + 4):
            if x in (x0, x0 + 3) or z in (z0, z0 + 3):
                S.mod('sandbag', x, 1, z, facing)
                if (x + z) % 2 == 0:
                    S.mod('sandbag', x, 2, z, facing)
    S.mod('ammo_crate', x0 + 1, 1, z0 + 1, facing)
    S.mod('corpse_soldier', x0 + 2, 1, z0 + 2, facing) if R.random() < 0.5 else S.blood(x0 + 2, 1, z0 + 2)


def depot():
    S.vehicle('military_truck', 25, 1, 33, 'north')
    S.vehicle('military_truck', 31, 1, 33, 'north')
    S.vehicle('military_jeep', 37, 1, 32, 'north')
    S.vehicle('suv_black', 42, 1, 31, 'north')
    for x in range(23, 47, 2):
        if S.get(x, 1, 43) in (None, 'air') and R.random() < 0.6:
            S.mod(R.choice(['oil_drum', 'oil_drum', 'jerry_can']), x, 1, 43, 'north')
    S.mod('generator', 45, 1, 42, 'north')
    S.mod('corpse_soldier', 35, 1, 41, 'west')
    S.blood(34, 1, 41)


def supplies():
    for x, z in ((48, 20), (49, 20), (50, 20), (48, 21), (49, 21), (52, 20), (53, 20)):
        S.mod('ammo_crate', x, 1, z, 'south')
    S.mod('ammo_crate', 48, 2, 20, 'south')
    S.mod('ammo_crate', 49, 2, 20, 'west')
    for x, z in ((57, 20), (58, 20), (59, 21), (57, 21)):
        S.mod('oil_drum', x, 1, z, 'north')
    S.mod('hazard_barrel', 59, 1, 20, 'north')
    S.chest(51, 1, 21, 'north', LOOT)


def flag():
    for y in range(1, 13):
        S.set(29, y, 47, 'iron_bars')
    S.set(29, 0, 47, 'stone_bricks')
    for x, y in ((30, 12), (31, 12), (30, 11), (32, 12)):
        S.set(x, y, 47, 'green_wool')


def outside():
    for x in (24, 27, 36, 39):
        S.mod('czech_hedgehog', x, 1, SZ - 1, 'north')
    for z in range(46, 56, 3):
        S.mod('concrete_barrier', 33, 1, z, 'east')
    for z in range(47, 56, 3):
        S.mod('concrete_barrier', 30, 1, z, 'east')
    S.mod('traffic_cone', 31, 1, 50, 'north')
    hut(39, 49, 42, 52, 3, CONC, 'gray_concrete', (39, 50, 'west'), windows=False)
    S.set(40, 2, 49, 'glass_pane')
    S.set(41, 2, 49, 'glass_pane')
    S.set(42, 2, 50, 'glass_pane')
    S.mod('metal_chair', 41, 1, 51, 'north')
    S.mod('blood_writing_stay_away', 26, 2, SZ - 1, 'south')
    for x, z, h in ((5, 52, 5), (58, 52, 4), (3, 22, 5), (60, 46, 4)):
        if S.get(x, 1, z) in (None, 'air'):
            S.tree(x, z, h)


def lamp_posts():
    for x, z in ((20, 22), (47, 24), (20, 46), (47, 46)):
        for y in range(1, 6):
            S.set(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        S.set(x, 6, z, 'smooth_stone')
        S.set(x, 6, z + 1, 'smooth_stone')
        S.lamp(x, 5, z + 1, True)


def build():
    ground()
    fence()
    barracks()
    command()
    armory()
    tent(5, 21, 10, 'green_wool', mess)
    tent(13, 21, 10, 'white_wool', medical)
    body_bags()
    tower(3, 50, 'south')
    tower(56, 50, 'south')
    bunker(44, 50, 'south')
    bunker(16, 50, 'south')
    depot()
    supplies()
    flag()
    outside()
    lamp_posts()
    S.weather(glass=0.5, crack=0.04, floor_moss=0.06, cobweb=0.03, vine=0.03, walls=(OLIVE, CONC, 'polished_andesite', 'stone_bricks'))
    S.hole(41, 6, 44, 9, 10, True, 5)
    S.hole(7, 6, 10, 9, 5, True, 0)
    S.fill_air()
    S.grow(0.4)
    S.validate()
    return S


if __name__ == '__main__':
    build()
    print(write_single('military_base', struct=S))
    worldgen('military_base', 1, 80, 3)
    loot('military_base')
    loot('military_armory')
    S.preview('military_base', cut=(4, 9))
