import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, HORIZ, STEP, OPP, write_single, worldgen, loot

SX, SY, SZ = 50, 58, 44
S = B(SX, SY, SZ, seed=7307)
R = S.R
LOOT = 'deadmeridian:chests/radio_tower'
TX, TZ = 22, 4
WALL = 'light_gray_concrete'
SOS = {'S': ['111', '100', '111', '001', '111'], 'O': ['111', '101', '101', '101', '111']}


def ground():
    def fn(x, z):
        n = noise2(x, z, 4, 71)
        inside = 1 <= x <= 48 and 1 <= z <= 42
        road = 21 <= x <= 28 and z >= 30
        if road:
            return 'gravel' if n > 0.8 else 'gray_concrete'
        if inside:
            return 'gravel' if n > 0.62 else ('coarse_dirt' if n > 0.5 else 'grass_block')
        return 'grass_block'
    S.ground(fn)


def fence():
    gate = range(21, 29)
    broken = range(38, 44)
    for x in range(SX):
        for z in (0, SZ - 1):
            if z == SZ - 1 and x in gate:
                continue
            post(x, z, x % 4 == 0, z == 0 and x in broken)
    for z in range(SZ):
        for x in (0, SX - 1):
            post(x, z, z % 4 == 0, False)
    S.set(21, 1, SZ - 1, 'iron_bars')
    S.set(22, 1, SZ - 1, 'iron_bars')
    S.set(27, 1, SZ - 1, 'iron_bars')


def post(x, z, is_post, broken):
    if broken:
        if is_post:
            S.set(x, 1, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        return
    if is_post:
        for y in range(1, 4):
            S.set(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        S.mod('barbed_wire', x, 4, z, 'north')
    else:
        for y in range(1, 4):
            S.set(x, y, z, 'iron_bars')


def lattice_face(x0, z0, w, y0, y1, axis, at):
    span = w - 1
    for y in range(y0, y1 + 1):
        t = (y - y0) % span
        for i in {t, t + 1, span - t, span - t - 1}:
            if not 0 <= i <= span:
                continue
            x, z = (x0 + i, at) if axis == 'x' else (at, z0 + i)
            if S.get(x, y, z) in (None, 'air'):
                S.set(x, y, z, 'iron_bars')


def tower():
    segs = [(0, 18, 7), (18, 36, 5), (36, 50, 3)]
    cx, cz = TX + 3, TZ + 3
    for y in range(1, 51):
        S.set(cx, y, cz, 'polished_andesite')
        S.set(cx, y, cz + 1, 'ladder', facing='south', waterlogged='false')
    S.fill(TX - 1, 0, TZ - 1, TX + 7, 0, TZ + 7, 'smooth_stone')
    for y0, y1, w in segs:
        off = (7 - w) // 2
        x0, z0 = TX + off, TZ + off
        x1, z1 = x0 + w - 1, z0 + w - 1
        for y in range(y0 + 1, y1 + 1):
            band = ((y - 1) // 6) % 2 == 0
            for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
                S.set(x, y, z, 'red_concrete' if band else 'white_concrete')
        lattice_face(x0, z0, w, y0 + 1, y1, 'x', z0)
        lattice_face(x0, z0, w, y0 + 1, y1, 'x', z1)
        lattice_face(x0, z0, w, y0 + 1, y1, 'z', x0)
        lattice_face(x0, z0, w, y0 + 1, y1, 'z', x1)
        S.set(cx, y1, cz + 1, 'ladder', facing='south', waterlogged='false')
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if (x, z) in ((cx, cz), (cx, cz + 1)):
                    continue
                edge = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                S.set(x, y1, z, 'iron_trapdoor', facing='north', half='top', open='false', powered='false', waterlogged='false')
                if edge:
                    S.set(x, y1 + 1, z, 'iron_bars')
    S.set(cx, 51, cz, 'red_concrete')
    for y in range(52, 56):
        S.set(cx, y, cz, 'iron_bars')
    S.set(cx, 56, cz, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    for x, z, f in ((TX, TZ + 2, 'west'), (TX + 6, TZ + 4, 'east'), (TX + 2, TZ + 6, 'south')):
        S.mod('satellite_dish', x, 19, z, f)
    for x, z, f in ((TX + 1, TZ + 3, 'west'), (TX + 5, TZ + 3, 'east')):
        S.mod('satellite_dish', x, 37, z, f)
    S.mod('radio_station', TX + 4, 19, TZ + 5, 'south')
    S.mod('corpse_bitten', TX + 1, 19, TZ + 4, 'east')
    S.blood(TX + 2, 19, TZ + 4)
    for y in (18, 36, 50):
        S.set(cx, y, cz + 1, 'ladder', facing='south', waterlogged='false')


def fallen_dish():
    S.mod('satellite_dish', 31, 1, 7, 'east')
    for x, z in ((30, 9), (31, 10), (29, 8)):
        S.set(x, 1, z, R.choice(['iron_bars', 'gravel', 'andesite']))
    S.mod('corpse_legless', 33, 1, 9, 'west')
    S.blood(32, 1, 9)


def building(x0, z0, x1, z1, h, door, roof='gray_concrete'):
    S.fill(x0, 0, z0, x1, 0, z1, 'smooth_stone')
    S.walls(x0, z0, x1, z1, 1, h, WALL)
    S.carve(x0 + 1, 1, z0 + 1, x1 - 1, h, z1 - 1)
    S.fill(x0, h + 1, z0, x1, h + 1, z1, roof)
    for x in range(x0, x1 + 1):
        S.set(x, h + 2, z0, 'smooth_stone_slab', type='bottom', waterlogged='false')
        S.set(x, h + 2, z1, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for z in range(z0, z1 + 1):
        S.set(x0, h + 2, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
        S.set(x1, h + 2, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in range(x0 + 2, x1 - 1, 3):
        for zz in (z0, z1):
            S.set(x, 2, zz, 'glass_pane')
            S.set(x, 3, zz, 'glass_pane')
    for x in range(x0, x1 + 1):
        S.set(x, 1, z0, 'gray_concrete')
        S.set(x, 1, z1, 'gray_concrete')
    for z in range(z0, z1 + 1):
        S.set(x0, 1, z, 'gray_concrete')
        S.set(x1, 1, z, 'gray_concrete')
    dx, dz, f = door
    S.carve(dx, 1, dz, dx, 2, dz)
    S.door(dx, 1, dz, f, R.random() < 0.5, 'iron_door')


def transmitter():
    x0, z0, x1, z1 = 3, 15, 18, 29
    building(x0, z0, x1, z1, 4, (12, z1, 'north'))
    for z in range(z0 + 1, z1 - 1, 2):
        S.tall('radio_rack', x0 + 1, 1, z, 'east')
    for x in range(x0 + 4, x0 + 9, 2):
        S.tall('server_rack', x, 1, z0 + 1, 'south')
    for x in range(10, 15):
        S.set(x, 1, 21, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < 14 else 'false', west='true' if x > 10 else 'false')
    S.mod('radio_station', 10, 2, 21, 'south')
    S.mod('computer_monitor', 11, 2, 21, 'south', lit='true')
    S.mod('computer_monitor', 12, 2, 21, 'south', lit='false')
    S.mod('radio_station', 13, 2, 21, 'south')
    S.mod('scattered_papers', 14, 2, 21, 'east')
    S.mod('office_chair', 11, 1, 22, 'north')
    S.mod('corpse_sitting', 13, 1, 22, 'north')
    S.blood(12, 1, 23)
    S.wall_writing('help', 10, 2, z0 + 1, 'south')
    S.mod('generator', x1 - 1, 1, z0 + 1, 'west')
    S.mod('generator', x1 - 1, 1, z0 + 3, 'west')
    S.chest(x1 - 1, 1, z1 - 2, 'west', LOOT)
    S.mod('security_camera', x1 - 1, 4, z1 - 1, 'north')
    for x, z in ((7, 19), (14, 19), (7, 25), (14, 25)):
        S.lamp(x, 4, z)
    top = 5
    for i, ch in enumerate('SOS'):
        pat = SOS[ch]
        for r, row in enumerate(pat):
            for c, v in enumerate(row):
                if v == '1':
                    S.set(x0 + 2 + i * 4 + c, top, z0 + 4 + r, 'white_concrete')


def quarters():
    x0, z0, x1, z1 = 31, 18, 46, 30
    building(x0, z0, x1, z1, 4, (38, z1, 'north'))
    S.fill(38, 1, z0 + 1, 38, 4, z1 - 1, WALL)
    S.carve(38, 1, 24, 38, 2, 24)
    S.door(38, 1, 24, 'east', True, 'oak_door')
    for z in (z0 + 1, z0 + 4):
        S.mod('bunk_bed', x0 + 1, 1, z, 'south', part='foot')
        S.mod('bunk_bed', x0 + 1, 1, z + 1, 'south', part='head')
    S.tall('locker', x0 + 1, 1, z1 - 2, 'east')
    S.tall('locker', x0 + 1, 1, z1 - 3, 'east')
    S.mod('armchair', 36, 1, 26, 'west')
    S.mod('lcd_tv', 34, 2, 28, 'north', lit='false')
    S.mod('wooden_table', 34, 1, 28, 'north')
    S.mod('corpse_bitten', 34, 1, 22, 'east')
    S.mod('blood_pool', 35, 1, 22, 'north')
    for x in range(40, 46):
        S.set(x, 1, z0 + 1, 'smooth_stone')
        S.set(x, 2, z0 + 1, 'smooth_stone_slab', type='bottom', waterlogged='false')
    S.set(44, 1, z0 + 1, 'barrel', facing='up', open='false')
    for x in (41, 42, 43):
        S.set(x, 1, 24, 'deadmeridian:wooden_table', north='false', south='false', east='true' if x < 43 else 'false', west='true' if x > 41 else 'false')
        S.mod('wooden_chair', x, 1, 23, 'south')
        S.mod('wooden_chair', x, 1, 25, 'north')
    S.mod('dead_chicken_torn', 44, 1, 27, 'west')
    S.chest(45, 1, 28, 'west', LOOT)
    S.wall_writing('evacuated', 42, 2, z1 - 1, 'north')
    for x, z in ((34, 23), (42, 22), (42, 27)):
        S.lamp(x, 4, z, True)


def fuel():
    x0, z0 = 36, 4
    for y in range(1, 6):
        for x in range(x0, x0 + 5):
            for z in range(z0, z0 + 5):
                corner = x in (x0, x0 + 4) and z in (z0, z0 + 4)
                if corner:
                    continue
                S.set(x, y, z, 'white_concrete' if y < 5 else 'light_gray_concrete')
    for y in range(1, 6):
        S.set(x0 - 1, y, z0 + 2, 'ladder', facing='west', waterlogged='false')
    for x in (x0, x0 + 4):
        for z in (z0 + 1, z0 + 3):
            S.set(x, 6, z, 'iron_bars')
    S.set(x0 + 2, 6, z0 + 2, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
    S.mod('radiation_sign', x0 + 2, 2, z0 + 5, 'south')
    S.mod('hazard_barrel', x0 + 6, 1, z0 + 1, 'west')
    for x, z in ((43, 6), (44, 6), (43, 7), (44, 9)):
        S.mod('oil_drum', x, 1, z, 'north')
    S.mod('jerry_can', 42, 1, 10, 'east')
    S.mod('generator', 44, 1, 11, 'west')


def poles():
    for x, z in ((20, 14), (20, 22), (24, 30)):
        for y in range(1, 7):
            S.set(x, y, z, 'spruce_fence')
        S.set(x, 7, z, 'spruce_planks')


def yard():
    S.vehicle('offroad_tan', 30, 1, 39, 'west')
    S.vehicle('suv_black_burnt', 41, 1, 35, 'south')
    S.vehicle('truck_cab', 7, 1, 33, 'north')
    S.mod('corpse_axe', 17, 1, 36, 'north')
    S.blood(16, 1, 36)
    for x, z in ((12, 33), (13, 33), (12, 34)):
        S.mod('oil_drum', x, 1, z, 'north')
    S.mod('traffic_cone', 23, 1, 40, 'north')
    S.mod('concrete_barrier', 25, 1, 41, 'north')
    for x, z, h in ((3, 38, 5), (46, 15, 4), (2, 8, 5), (16, 6, 4)):
        if S.get(x, 1, z) in (None, 'air'):
            S.tree(x, z, h)


def build():
    ground()
    fence()
    tower()
    fallen_dish()
    transmitter()
    quarters()
    fuel()
    poles()
    yard()
    S.weather(glass=0.5, crack=0.05, floor_moss=0.06, cobweb=0.03, vine=0.03, walls=(WALL, 'gray_concrete', 'white_concrete'))
    S.hole(5, 25, 7, 27, 5, True, 0)
    S.fill_air()
    S.grow(0.4)
    S.validate()
    return S


if __name__ == '__main__':
    build()
    print(write_single('radio_tower', struct=S))
    worldgen('radio_tower', 1, 80, 3)
    loot('radio_tower')
    S.preview('radio_tower', cut=(4,))
