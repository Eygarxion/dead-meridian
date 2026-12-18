import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, HORIZ, STEP, OPP, write_single, worldgen, loot, PREV

SX, SY, SZ = 64, 18, 56
S = B(SX, SY, SZ, seed=5101)
R = S.R
LOOT = 'deadmeridian:chests/school'
WALL = 'bricks'
TRIM = 'white_concrete'
FLOOR = ('light_gray_concrete', 'white_concrete')
WING_A = (4, 46, 4, 17)
WING_B = (4, 18, 17, 40)
GYM = (48, 62, 4, 26)
FH = 5


def ground():
    def fn(x, z):
        n = noise2(x, z, 4, 51)
        yard = 19 <= x <= 47 and 19 <= z <= 47
        drive = 46 <= x <= 63 and z >= 28 or 25 <= x <= 38 and z >= 40
        path = 8 <= x <= 14 and 40 <= z
        if yard or drive or path:
            if n > 0.84:
                return 'gravel'
            if noise2(x, z, 2, 53) > 0.78:
                return 'gray_concrete_powder'
            return 'gray_concrete' if not path else 'light_gray_concrete'
        if n > 0.72:
            return 'coarse_dirt'
        return 'grass_block'
    S.ground(fn)
    for x in range(22, 45):
        for z in range(24, 45):
            worn = noise2(x, z, 3, 52) > 0.78
            S.set(x, 0, z, 'gravel' if worn else 'green_concrete')
    marks = set()
    for x in range(22, 45):
        marks |= {(x, 24), (x, 44), (x, 34)}
    for z in range(24, 45):
        marks |= {(22, z), (44, z)}
    for x in range(30, 37):
        marks |= {(x, 31), (x, 37)}
    for z in range(31, 38):
        marks |= {(30, z), (36, z)}
    for x in range(29, 38):
        marks |= {(x, 28), (x, 40)}
    for z in range(24, 29):
        marks |= {(29, z), (37, z)}
    for z in range(40, 45):
        marks |= {(29, z), (37, z)}
    for x, z in marks:
        S.set(x, 0, z, 'white_concrete')
    for z in range(30, 55, 3):
        for x in range(57, 63):
            if z % 6 == 0:
                S.set(x, 0, z, 'yellow_concrete')


def fence():
    gate = range(26, 38)
    for x in range(SX):
        for z in (0, SZ - 1):
            if z == SZ - 1 and x in gate:
                continue
            post = x % 6 == 0
            S.set(x, 1, z, WALL)
            if post:
                S.set(x, 2, z, WALL)
                S.set(x, 3, z, 'stone_brick_slab', type='bottom', waterlogged='false')
            else:
                S.set(x, 2, z, 'iron_bars')
    for z in range(SZ):
        for x in (0, SX - 1):
            post = z % 6 == 0
            S.set(x, 1, z, WALL)
            if post:
                S.set(x, 2, z, WALL)
                S.set(x, 3, z, 'stone_brick_slab', type='bottom', waterlogged='false')
            else:
                S.set(x, 2, z, 'iron_bars')
    for x in (25, 38):
        for y in range(1, 5):
            S.set(x, y, SZ - 1, WALL)
        S.set(x, 5, SZ - 1, 'stone_brick_slab', type='bottom', waterlogged='false')
    S.set(29, 1, SZ - 1, 'iron_bars')
    S.set(30, 1, SZ - 1, 'iron_bars')
    for x in range(30, 35):
        if R.random() < 0.5:
            S.mod('concrete_barrier', x, 1, SZ - 2, 'south')
    S.mod('sandbag', 26, 1, SZ - 2, 'south')
    S.mod('sandbag', 27, 1, SZ - 2, 'south')
    S.mod('sandbag', 36, 1, SZ - 2, 'south')
    S.mod('sandbag', 37, 1, SZ - 2, 'south')
    S.mod('sandbag', 26, 2, SZ - 2, 'south')
    S.mod('barbed_wire', 35, 1, SZ - 2, 'south')
    for x, z in ((31, 52), (33, 50), (28, 51)):
        S.mod('traffic_cone', x, 1, z, R.choice(HORIZ))


def room_floor(x0, z0, x1, z1, y, pattern=FLOOR):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            S.set(x, y, z, pattern[(x + z) % len(pattern)])


def shell(x0, x1, z0, z1, floors, height=FH):
    for k in range(floors):
        y0 = k * height
        room_floor(x0, z0, x1, z1, y0)
        S.walls(x0, z0, x1, z1, y0 + 1, y0 + height - 1, WALL)
        for x in range(x0, x1 + 1):
            S.set(x, y0 + height - 1, z0, TRIM)
            S.set(x, y0 + height - 1, z1, TRIM)
        for z in range(z0, z1 + 1):
            S.set(x0, y0 + height - 1, z, TRIM)
            S.set(x1, y0 + height - 1, z, TRIM)
        S.fill(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y0 + height - 1, z1 - 1, 'air')
    top = floors * height
    S.fill(x0, top, z0, x1, top, z1, 'light_gray_concrete')
    for x in range(x0, x1 + 1):
        S.set(x, top + 1, z0, 'stone_brick_slab', type='bottom', waterlogged='false')
        S.set(x, top + 1, z1, 'stone_brick_slab', type='bottom', waterlogged='false')
    for z in range(z0, z1 + 1):
        S.set(x0, top + 1, z, 'stone_brick_slab', type='bottom', waterlogged='false')
        S.set(x1, top + 1, z, 'stone_brick_slab', type='bottom', waterlogged='false')


def windows_x(x0, x1, z, floors, step=3, height=FH, skip=()):
    for k in range(floors):
        for x in range(x0, x1 + 1, step):
            if x in skip:
                continue
            for y in (2, 3):
                S.set(x, k * height + y, z, 'glass_pane')
                if step == 3 and x + 1 <= x1:
                    S.set(x + 1, k * height + y, z, 'glass_pane')


def windows_z(z0, z1, x, floors, step=3, height=FH, skip=()):
    for k in range(floors):
        for z in range(z0, z1 + 1, step):
            if z in skip:
                continue
            for y in (2, 3):
                S.set(x, k * height + y, z, 'glass_pane')
                if step == 3 and z + 1 <= z1:
                    S.set(x, k * height + y, z + 1, 'glass_pane')


def wall_x(x0, x1, z, y0, y1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            S.set(x, y, z, 'white_concrete' if y > y0 + 2 else 'light_gray_concrete')


def wall_z(z0, z1, x, y0, y1):
    for z in range(z0, z1 + 1):
        for y in range(y0, y1 + 1):
            S.set(x, y, z, 'white_concrete' if y > y0 + 2 else 'light_gray_concrete')


def classroom(x0, x1, z0, z1, y, door_x, door_z, door_facing, variant):
    xs = list(range(x0 + 3, x1, 2))
    board_x = x0
    S.mod('chalkboard', board_x + 1, y + 2, (z0 + z1) // 2, 'east')
    S.mod('wooden_table', x0 + 1, y + 1, z0 + 1, 'east')
    if variant != 2:
        S.mod('office_chair', x0 + 1, y + 1, z0 + 2, 'east')
    for x in (x0 + 3, x0 + 5, x0 + 7):
        if x >= x1:
            continue
        for z in range(z0 + 1, z1, 2):
            if variant == 1 and R.random() < 0.4:
                continue
            S.mod('school_desk', x, y + 1, z, 'west' if R.random() < 0.85 else R.choice(HORIZ))
    if variant == 1:
        for z in range(z0 + 1, z1):
            if (door_x, door_z) != (x1, z) and R.random() < 0.8:
                S.mod('school_desk', x1 - 1, y + 1, z, R.choice(HORIZ))
                if R.random() < 0.45:
                    S.mod('wooden_chair', x1 - 1, y + 2, z, R.choice(HORIZ))
        S.mod('corpse_sitting', x0 + 2, y + 1, z1 - 1, 'south')
        S.mod('blood_writing_help', (x0 + x1) // 2, y + 2, z0 + 1, 'south')
    elif variant == 2:
        S.mod('corpse_bitten', x0 + 4, y + 1, z0 + 3, R.choice(HORIZ))
        S.blood(x0 + 5, y + 1, z0 + 3)
        S.mod('blood_splatter', x0 + 6, y + 1, z0 + 4, 'east')
    elif variant == 3:
        S.mod('corpse_doctor', x0 + 5, y + 1, z1 - 2, 'west')
        S.mod('blood_writing_no_way_out', x1 - 1, y + 2, (z0 + z1) // 2, 'west')
    S.scatter(x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1, ['backpack', 'scattered_papers', 'scattered_papers'], 4)
    S.lamp((x0 + x1) // 2, y + 4, (z0 + z1) // 2)


def wing_a():
    x0, x1, z0, z1 = WING_A
    shell(x0, x1, z0, z1, 2)
    windows_x(x0 + 2, x1 - 6, z0, 2)
    for k in range(2):
        y = k * FH
        wall_x(x0 + 1, x1 - 1, 12, y + 1, y + 4)
        for x in (13, 22, 31, 40):
            wall_z(z0 + 1, 11, x, y + 1, y + 4)
        rooms = [(5, 12), (14, 21), (23, 30), (32, 39)]
        for i, (rx0, rx1) in enumerate(rooms):
            dx = rx0 + 3
            S.carve(dx, y + 1, 12, dx, y + 2, 12)
            S.door(dx, y + 1, 12, 'south', open_=R.random() < 0.5, block='oak_door', hinge='left')
            variant = [0, 1, 2, 3, 2, 0, 3, 1][k * 4 + i]
            classroom(rx0 - 1, rx1 + 1, z0, 12, y, dx, 12, 'south', variant)
        for x in range(x0 + 2, x1 - 1, 2):
            if x in (8, 17, 26, 35):
                continue
            S.tall('locker', x, y + 1, 13, 'south')
        for x in range(x0 + 2, x1 - 1, 6):
            S.lamp(x, y + 4, 15)
        for x in range(x0 + 3, x1 - 6, 4):
            for yy in (2, 3):
                S.set(x, y + yy, z1, 'glass_pane')
                S.set(x + 1, y + yy, z1, 'glass_pane')
    stair_x = 42
    for i in range(5):
        S.stairs(stair_x + 1, 1 + i, 6 + i, 'south')
        S.stairs(stair_x + 2, 1 + i, 6 + i, 'south')
    for z in range(6, 10):
        for x in (43, 44):
            S.set(x, FH, z, 'air')
    for z in range(6, 11):
        S.set(42, FH + 1, z, 'iron_bars')
    S.set(42, FH + 1, 11, 'iron_bars')
    S.carve(41, 1, 12, 41, 2, 12)
    S.carve(41, FH + 1, 12, 41, FH + 2, 12)
    S.mod('blood_writing_stay_away', 44, FH + 2, 5, 'south')
    S.mod('barbed_wire', 43, FH + 1, 11, 'south')


def wing_b():
    x0, x1, z0, z1 = WING_B
    shell(x0, x1, z0, z1, 2)
    S.carve(x0 + 1, 1, z0, x1 - 1, 4, z0)
    S.carve(x0 + 1, FH + 1, z0, x1 - 1, FH + 4, z0)
    windows_z(z0 + 3, z1 - 3, x0, 2)
    windows_z(z0 + 3, z1 - 10, x1, 2)
    for k in range(2):
        y = k * FH
        wall_x(x0 + 1, x1 - 1, 27, y + 1, y + 4)
        wall_x(x0 + 1, x1 - 1, 32, y + 1, y + 4)
        S.carve(10, y + 1, 27, 11, y + 3, 27)
        S.carve(10, y + 1, 32, 11, y + 3, 32)
    cafeteria(x0, x1, z0, 27)
    office(x0, x1, 27, 32)
    lobby(x0, x1, 32, z1)
    library(x0, x1, z0, 27, FH)
    nurse(x0, x1, 27, 32, FH)
    teachers_room(x0, x1, 32, z1, FH)
    for i in range(5):
        S.stairs(16, 1 + i, 39 - i, 'north')
        S.stairs(17, 1 + i, 39 - i, 'north')
    for z in range(36, 40):
        for x in (16, 17):
            S.set(x, FH, z, 'air')
    for z in range(34, 40):
        S.set(15, FH + 1, z, 'iron_bars')


def cafeteria(x0, x1, z0, z1):
    y = 0
    for z in (20, 24):
        for x in range(x0 + 2, x0 + 10):
            S.set(x, 1, z, 'deadmeridian:metal_table', north='false', south='false', east='true' if x < x0 + 9 else 'false', west='true' if x > x0 + 2 else 'false')
            if R.random() < 0.75:
                S.mod('metal_bench', x, 1, z - 1, 'south')
            if R.random() < 0.75:
                S.mod('metal_bench', x, 1, z + 1, 'north')
    for z in range(z0 + 2, z1 - 1):
        S.set(x1 - 2, 1, z, 'smooth_stone')
        S.set(x1 - 2, 2, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    S.set(x1 - 1, 1, z0 + 3, 'cauldron')
    S.mod('cash_register', x1 - 2, 2, z0 + 3, 'west')
    S.set(x1 - 1, 1, z0 + 6, 'barrel', facing='up', open='false')
    S.chest(x1 - 1, 1, z0 + 7, 'west', LOOT)
    S.mod('corpse_bitten', x0 + 5, 1, 22, 'east')
    S.blood(x0 + 6, 1, 22)
    S.blood(x0 + 7, 1, 21, 'blood_splatter')
    S.mod('dead_chicken', x1 - 3, 1, z0 + 2, 'north')
    for x, z in ((7, 20), (12, 24)):
        S.lamp(x, 4, z)


def office(x0, x1, z0, z1):
    S.mod('wooden_table', 7, 1, 29, 'south')
    S.mod('wooden_table', 8, 1, 29, 'south')
    S.mod('computer_monitor', 7, 2, 29, 'south', lit='false')
    S.mod('office_chair', 7, 1, 30, 'north')
    S.tall('locker', 5, 1, 28, 'east')
    S.tall('locker', 5, 1, 30, 'east')
    S.mod('armchair', 13, 1, 30, 'west')
    S.chest(16, 1, 28, 'west', LOOT)
    S.mod('scattered_papers', 9, 1, 30, 'east')
    S.set(15, 1, 31, 'bookshelf')
    S.set(16, 1, 31, 'bookshelf')
    S.lamp(10, 4, 29)


def lobby(x0, x1, z0, z1):
    for x in range(9, 13):
        S.carve(x, 1, z1, x, 3, z1)
    S.door(9, 1, z1, 'north', True, 'iron_door', 'left')
    S.door(12, 1, z1, 'north', False, 'iron_door', 'right')
    for x in (10, 11):
        S.mod('wooden_barricade', x, 1, z1, 'north')
        S.mod('wooden_barricade', x, 2, z1, 'north')
    for z in (35, 37):
        S.set(5, 1, z, 'bookshelf')
        S.set(5, 2, z, 'glass')
    S.mod('wooden_table', 7, 1, 37, 'south')
    S.mod('wooden_table', 8, 1, 37, 'south')
    S.mod('wooden_table', 6, 1, 33, 'south')
    S.mod('lcd_tv', 6, 2, 33, 'south', lit='false')
    S.mod('corpse_skeleton', 10, 1, 35, 'north')
    S.mod('blood_pool', 11, 1, 35, 'east')
    S.mod('blood_writing_evacuated', 10, 2, 33, 'south')
    S.mod('security_camera', 5, 3, 39, 'east')
    S.mod('metal_bench', 13, 1, 38, 'west')
    S.mod('metal_bench', 13, 1, 37, 'west')
    S.lamp(10, 4, 36, True)


def library(x0, x1, z0, z1, y):
    for z in range(z0 + 2, z1 - 1, 2):
        for x in range(x0 + 2, x0 + 7):
            S.set(x, y + 1, z, 'bookshelf')
            S.set(x, y + 2, z, 'bookshelf' if R.random() < 0.7 else 'air')
    for z in (19, 23):
        S.set(13, y + 1, z, 'deadmeridian:wooden_table', north='false', south='true', east='false', west='false')
        S.set(13, y + 1, z + 1, 'deadmeridian:wooden_table', north='true', south='false', east='false', west='false')
        S.mod('wooden_chair', 12, y + 1, z, 'east')
        S.mod('wooden_chair', 14, y + 1, z + 1, 'west')
    S.set(x1 - 2, y + 1, 20, 'lectern', facing='west', has_book='false', powered='false')
    S.mod('scattered_papers', 11, y + 1, 21, 'north')
    S.mod('scattered_papers', 15, y + 1, 25, 'west')
    S.mod('corpse_sitting', x1 - 1, y + 1, 25, 'west')
    S.mod('backpack', 12, y + 1, 25, 'north')
    S.chest(x0 + 1, y + 1, z1 - 1, 'east', LOOT)
    S.lamp(10, y + 4, 22)


def nurse(x0, x1, z0, z1, y):
    S.cot('stretcher', 6, y + 1, 28, 'south')
    S.mod('iv_stand', 8, y + 1, 28, 'south')
    S.tall('locker', 16, y + 1, 28, 'west')
    S.mod('corpse_patient', 12, y + 1, 30, 'north')
    S.blood(12, y + 1, 29)
    S.mod('wooden_table', 16, y + 1, 30, 'west')
    S.lamp(10, y + 4, 29, True)


def teachers_room(x0, x1, z0, z1, y):
    for x in (7, 8, 9):
        S.set(x, y + 1, 36, 'deadmeridian:wooden_table', north='false', south='false', east='true' if x < 9 else 'false', west='true' if x > 7 else 'false')
        S.mod('wooden_chair', x, y + 1, 35, 'south')
        S.mod('wooden_chair', x, y + 1, 37, 'north')
    S.mod('computer_monitor', 8, y + 2, 36, 'north', lit='false')
    S.mod('lcd_tv', 5, y + 2, 38, 'east', lit='false')
    S.mod('wooden_table', 5, y + 1, 38, 'east')
    S.mod('chalkboard', 12, y + 2, 39, 'north')
    S.mod('corpse_axe', 11, y + 1, 37, 'east')
    S.mod('blood_splatter', 11, y + 1, 36, 'north')
    S.chest(13, y + 1, 34, 'south', LOOT)
    S.lamp(9, y + 4, 36)


def gym():
    x0, x1, z0, z1 = GYM
    h = 10
    room_floor(x0, z0, x1, z1, 0, ('oak_planks', 'oak_planks', 'birch_planks'))
    S.walls(x0, z0, x1, z1, 1, h, WALL)
    for x in range(x0, x1 + 1):
        S.set(x, h, z0, TRIM)
        S.set(x, h, z1, TRIM)
    S.fill(x0 + 1, 1, z0 + 1, x1 - 1, h, z1 - 1, 'air')
    S.fill(x0, h + 1, z0, x1, h + 1, z1, 'light_gray_concrete')
    for z in range(z0 + 3, z1 - 2, 4):
        for x in range(x0 + 3, x1 - 2, 4):
            S.set(x, h + 1, z, 'glass')
            S.set(x + 1, h + 1, z, 'glass')
    for x in range(x0, x1 + 1):
        S.set(x, h + 2, z0, 'stone_brick_slab', type='bottom', waterlogged='false')
        S.set(x, h + 2, z1, 'stone_brick_slab', type='bottom', waterlogged='false')
    for z in range(z0, z1 + 1):
        S.set(x0, h + 2, z, 'stone_brick_slab', type='bottom', waterlogged='false')
        S.set(x1, h + 2, z, 'stone_brick_slab', type='bottom', waterlogged='false')
    for z in range(z0 + 2, z1 - 1, 3):
        for y in (6, 7, 8):
            S.set(x0, y, z, 'glass_pane')
            S.set(x1, y, z, 'glass_pane')
    for x in range(x0 + 1, x1):
        S.set(x, 0, 15, 'white_concrete' if x % 2 else 'oak_planks')
    S.tall('basketball_hoop', 55, 1, z0 + 1, 'south')
    S.tall('basketball_hoop', 55, 1, z1 - 1, 'north')
    for i, x in enumerate(range(x1 - 3, x1)):
        for z in range(z0 + 4, z1 - 3):
            S.stairs(x, 1 + i, z, 'east', 'oak_stairs')
            for yy in range(1, 1 + i):
                S.set(x, yy, z, 'oak_planks')
    for z in range(6, 24, 2):
        for x in (50, 53):
            if R.random() < 0.8:
                S.cot('military_cot', x, 1, z, 'east')
    S.mod('corpse_soldier', 52, 1, 20, 'north')
    S.blood(52, 1, 19)
    S.mod('ammo_crate', 57, 1, 6, 'south')
    S.mod('ammo_crate', 57, 2, 6, 'south')
    S.mod('jerry_can', 56, 1, 6, 'south')
    S.chest(56, 1, 7, 'south', LOOT)
    S.cot('stretcher', 49, 1, 24, 'north')
    S.mod('iv_stand', 50, 1, 25, 'north')
    S.mod('radio_station', 57, 1, 24, 'north')
    S.mod('blood_writing_run', 55, 3, z0 + 1, 'south')
    door_z = 15
    S.carve(x0, 1, door_z, x0, 3, door_z + 1)
    S.door(x0, 1, door_z, 'east', False, 'iron_door', 'left')
    S.door(x0, 1, door_z + 1, 'east', False, 'iron_door', 'right')
    S.carve(55, 1, z1, 56, 3, z1)
    for x in (55, 56):
        S.mod('wooden_barricade', x, 1, z1, 'south')
        S.mod('wooden_barricade', x, 2, z1, 'south')
    for x, z in ((51, 8), (55, 12), (51, 18), (57, 20)):
        S.lamp(x, h, z, True)
    S.hole(58, 16, 61, 20, h + 1, True, 0)


def corridor_link():
    for y in (0, FH):
        S.carve(5, y + 1, 17, 17, y + 4, 17)
    S.set(17, 4, 17, TRIM)
    for x in range(WING_A[1] + 1, GYM[0]):
        S.set(x, 0, 15, 'gray_concrete')
        S.set(x, 0, 16, 'gray_concrete')
    S.carve(46, 1, 15, 46, 2, 16)


def roof_details():
    for x, z in ((10, 7), (30, 14), (8, 30), (24, 8)):
        top = 2 * FH + 1
        S.fill(x, top, z, x + 2, top, z + 1, 'smooth_stone')
        S.set(x, top + 1, z, 'iron_trapdoor', facing='north', half='bottom', open='false', powered='false', waterlogged='false')
        S.set(x + 1, top + 1, z, 'iron_bars')
        S.set(x + 2, top + 1, z + 1, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    for x in range(8, 14):
        for z in (41, 42):
            S.set(x, 4, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    for x in (8, 13):
        for y in range(1, 4):
            S.set(x, y, 42, 'stone_brick_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
    for x in range(40, 45):
        S.set(x, 0, 48, 'smooth_stone')


def yard():
    S.tall('basketball_hoop', 33, 1, 25, 'south')
    S.tall('basketball_hoop', 33, 1, 43, 'north')
    for z in range(28, 41, 3):
        S.mod('wooden_bench', 21, 1, z, 'east')
    for y in range(1, 12):
        S.set(16, y, 46, 'iron_bars')
    S.set(16, 12, 46, 'lightning_rod', facing='up', powered='false', waterlogged='false')
    S.set(17, 11, 46, 'white_wool')
    S.set(18, 11, 46, 'white_wool')
    S.set(17, 10, 46, 'red_wool')
    S.set(18, 10, 46, 'white_wool')
    S.set(16, 0, 46, 'stone_bricks')
    for x, z, h in ((3, 44, 5), (20, 50, 4), (45, 21, 5), (3, 22, 4), (42, 51, 5)):
        if S.get(x, 1, z) in (None, 'air'):
            S.tree(x, z, h)
    for x in range(40, 45, 2):
        S.set(x, 1, 48, 'iron_bars')
    S.mod('corpse_legless', 30, 1, 36, 'east')
    S.blood(31, 1, 36)
    S.mod('blood_splatter', 29, 1, 37, 'north')
    S.mod('backpack', 34, 1, 31, 'west')
    S.mod('backpack', 25, 1, 41, 'south')
    S.mod('traffic_cone', 43, 1, 45, 'north')


def vehicles():
    S.vehicle('school_bus', 49, 1, 44, 'north')
    S.vehicle('school_bus_burnt', 54, 1, 53, 'south')
    S.vehicle('police_car', 30, 1, 52, 'south')
    S.vehicle('sedan_crashed', 61, 1, 30, 'south')
    S.mod('corpse_doctor', 57, 1, 50, 'north')
    S.blood(57, 1, 51)
    S.mod('dead_fox_torn', 45, 1, 50, 'east')


def build():
    ground()
    fence()
    wing_a()
    wing_b()
    gym()
    corridor_link()
    yard()
    roof_details()
    vehicles()
    S.weather(glass=0.45, crack=0.05, floor_moss=0.05, cobweb=0.05, vine=0.025, walls=(WALL, 'white_concrete', 'light_gray_concrete', TRIM))
    S.hole(25, 5, 29, 9, 2 * FH, True, FH)
    S.hole(6, 19, 9, 22, 2 * FH, True, FH)
    S.fill_air()
    S.grow(0.35, rich=True)
    S.validate()
    return S


if __name__ == '__main__':
    build()
    print(write_single('school', struct=S))
    worldgen('school', 1, 80, 3)
    loot('school')
    S.preview('school', cut=(4, 9))
