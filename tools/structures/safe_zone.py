import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gas_station import noise2
from kit import B, DATA, COLORS, write_single, loot

COLORS.update({'deadmeridian:container_red': (150, 46, 36), 'deadmeridian:container_blue': (38, 78, 128), 'deadmeridian:container_green': (62, 100, 64),
               'deadmeridian:container_orange': (196, 104, 36), 'deadmeridian:container_gray': (112, 116, 118), 'deadmeridian:container_door': (100, 104, 106),
               'deadmeridian:prefab_panel': (226, 226, 218), 'deadmeridian:hmg_turret': (84, 92, 60), 'deadmeridian:aa_gun': (84, 92, 60),
               'deadmeridian:military_workbench': (84, 92, 60), 'deadmeridian:sandbag': (150, 136, 98), 'deadmeridian:barbed_wire': (90, 90, 90),
               'smooth_sandstone': (223, 214, 170), 'cut_sandstone': (217, 206, 159), 'sandstone_slab': (216, 203, 155), 'smooth_stone': (158, 158, 158),
               'packed_mud': (142, 106, 79), 'farmland': (110, 74, 44), 'wheat': (200, 180, 80), 'carrots': (90, 160, 50), 'potatoes': (110, 150, 50),
               'yellow_concrete': (240, 175, 21), 'white_concrete': (207, 213, 214), 'gray_concrete': (54, 57, 61), 'light_gray_concrete': (125, 125, 115),
               'gray_concrete_powder': (76, 81, 84), 'coarse_dirt': (119, 85, 59), 'gravel': (131, 127, 126), 'grass_block': (95, 159, 53), 'red_sand': (190, 102, 33),
               'iron_door': (200, 200, 200), 'stone_button': (125, 125, 125), 'glass_pane': (170, 200, 210), 'iron_bars': (140, 140, 140),
               'chest': (160, 120, 60), 'scaffolding': (170, 140, 90), 'white_bed': (234, 236, 236), 'green_bed': (84, 109, 27), 'brown_bed': (114, 71, 40),
               'brown_wool': (114, 71, 40), 'water': (50, 90, 190), 'cauldron': (70, 70, 72), 'lantern': (200, 160, 80)})

SX, SY, SZ = 80, 14, 80
GATE = range(38, 42)


class Zone:
    def __init__(self, kind):
        self.kind = kind
        self.S = B(SX, SY, SZ, seed=7100 if kind == 'desert' else 7200)
        self.R = self.S.R
        desert = kind == 'desert'
        self.colors = (['orange', 'red', 'gray', 'orange', 'blue', 'gray'] if desert else ['green', 'blue', 'red', 'gray', 'orange', 'green'])
        self.wool = 'brown_wool' if desert else 'green_wool'
        self.road = 'smooth_sandstone' if desert else 'gravel'
        self.path = 'packed_mud' if desert else 'coarse_dirt'
        self.roof = 'smooth_stone_slab'

    def ground(self):
        desert = self.kind == 'desert'

        def fn(x, z):
            n = noise2(x, z, 5, 71)
            road = (38 <= x <= 41 and 18 <= z <= 79) or (10 <= x <= 69 and 44 <= z <= 47)
            if road:
                return self.road if noise2(x, z, 2, 72) < 0.85 else self.path
            if desert:
                return 'sand' if n < 0.62 else ('sandstone' if n < 0.8 else 'red_sand')
            return 'grass_block' if n < 0.7 else ('coarse_dirt' if n < 0.86 else 'gravel')
        self.S.ground(fn)

    def container_run(self, cells, y0):
        seg = 0
        for i, (x, z) in enumerate(cells):
            if i % 6 == 0:
                seg = self.R.choice(self.colors)
            for y in range(y0, y0 + 3):
                self.S.set(x, y, z, 'deadmeridian:container_' + seg)

    def wall(self):
        ring = []
        for x in range(2, 78):
            ring.append((x, 2))
        for z in range(3, 78):
            ring.append((77, z))
        for x in range(76, 1, -1):
            ring.append((x, 77))
        for z in range(76, 2, -1):
            ring.append((2, z))
        inner = [(x + (1 if x == 2 else -1 if x == 77 else 0), z + (1 if z == 2 else -1 if z == 77 else 0)) for x, z in ring]
        for layer, y0 in ((ring, 1), (ring, 4), (inner, 1), (inner, 4)):
            self.container_run([c for c in layer if not (c[0] in GATE and c[1] >= 76)], y0)
        for x, z in ring:
            if not (x in GATE and z >= 76) and (x + z) % 2 == 0:
                self.S.mod('barbed_wire', x, 7, z, 'north')
        for x in range(36, 44):
            for z in (76, 77):
                for y in (5, 6):
                    self.S.set(x, y, z, 'deadmeridian:container_gray')
        for x in GATE:
            for z in (76, 77):
                for y in (3, 4):
                    self.S.set(x, y, z, 'iron_bars')
        for i, x in enumerate(GATE):
            self.S.door(x, 1, 77, 'south', False, 'iron_door', 'left' if i % 2 == 0 else 'right')
            self.S.set(x, 1, 76, 'air')
            self.S.set(x, 2, 76, 'air')
        for x, z, f in ((37, 78, 'south'), (42, 78, 'south'), (37, 75, 'north'), (42, 75, 'north')):
            self.S.set(x, 2, z, 'stone_button', face='wall', facing=f, powered='false')
        for x in range(0, 80):
            for z in (0, 79):
                if not (34 <= x <= 45) and noise2(x, z, 3, 73) < 0.7:
                    self.S.mod('barbed_wire', x, 1, z, 'north')
        for z in range(0, 80):
            for x in (0, 79):
                if noise2(x, z, 3, 74) < 0.7:
                    self.S.mod('barbed_wire', x, 1, z, 'north')
        for x in (33, 35, 44, 46):
            self.S.mod('czech_hedgehog', x, 1, 79, 'north')
        for x in range(34, 38):
            self.S.mod('sandbag', x, 1, 79 if x % 2 else 78, 'south')
        for x in range(42, 46):
            self.S.mod('sandbag', x, 1, 78 if x % 2 else 79, 'south')

    def tower(self, x0, z0, facing, gun=True):
        S = self.S
        for dx in (0, 4):
            for dz in (0, 4):
                for y in range(1, 9):
                    S.set(x0 + dx, y, z0 + dz, 'stripped_spruce_log' if self.kind != 'desert' else 'stripped_birch_log', axis='y')
        S.fill(x0, 9, z0, x0 + 4, 9, z0 + 4, 'spruce_planks' if self.kind != 'desert' else 'birch_planks')
        for y in range(1, 10):
            S.set(x0 + 1, y, z0 + 1, 'scaffolding', distance='0', bottom='false', waterlogged='false')
        for i in range(5):
            for x, z in ((x0 + i, z0), (x0 + i, z0 + 4), (x0, z0 + i), (x0 + 4, z0 + i)):
                S.mod('sandbag', x, 10, z, 'north')
        S.set(x0 + 1, 10, z0 + 1, 'air')
        cx, cz = x0 + 2, z0 + 2
        if gun:
            S.mod('hmg_turret', cx, 10, cz, facing)
        S.mod('searchlight', x0 + 3, 10, z0 + 3 if facing == 'north' else z0 + 1, facing, lit='true')
        S.fill(x0 - 1, 12, z0 - 1, x0 + 5, 12, z0 + 5, 'spruce_slab' if self.kind != 'desert' else 'birch_slab', type='bottom', waterlogged='false')
        for dx in (0, 4):
            for dz in (0, 4):
                S.set(x0 + dx, 11, z0 + dz, 'spruce_fence' if self.kind != 'desert' else 'birch_fence', north='false', south='false', east='false', west='false', waterlogged='false')

    def house(self, x0, z0, door_side='south', kind='home'):
        S = self.S
        x1, z1 = x0 + 8, z0 + 6
        S.fill(x0, 0, z0, x1, 0, z1, 'smooth_stone')
        S.walls(x0, z0, x1, z1, 1, 3, 'deadmeridian:prefab_panel')
        S.carve(x0 + 1, 1, z0 + 1, x1 - 1, 3, z1 - 1)
        S.fill(x0 - 1, 4, z0 - 1, x1 + 1, 4, z1 + 1, self.roof, type='bottom', waterlogged='false')
        S.fill(x0, 4, z0, x1, 4, z1, 'light_gray_concrete')
        for x in (x0 + 2, x0 + 6):
            for z in (z0, z1):
                S.set(x, 2, z, 'glass_pane')
        for z in (z0 + 3,):
            S.set(x0, 2, z, 'glass_pane')
            S.set(x1, 2, z, 'glass_pane')
        dz = z1 if door_side == 'south' else z0
        S.carve(x0 + 4, 1, dz, x0 + 4, 2, dz)
        S.door(x0 + 4, 1, dz, 'south' if door_side == 'south' else 'north', False, 'spruce_door' if self.kind != 'desert' else 'birch_door')
        inner_back = z0 + 1 if door_side == 'south' else z1 - 1
        inner_front = z1 - 1 if door_side == 'south' else z0 + 1
        face_in = 'south' if door_side == 'south' else 'north'
        S.lamp(x0 + 4, 3, z0 + 3, False)
        if kind == 'home':
            bed = self.R.choice(['white_bed', 'green_bed', 'brown_bed', 'light_blue_bed'])
            for bx in (x0 + 1, x0 + 7):
                S.set(bx, 1, inner_back, bed, facing=face_in, part='head', occupied='false')
                S.set(bx, 1, inner_back + (1 if door_side == 'south' else -1), bed, facing=face_in, part='foot', occupied='false')
            S.chest(x0 + 2, 1, inner_back, face_in, 'deadmeridian:chests/safe_zone_house')
            S.tall('wardrobe', x0 + 6, 1, inner_back, face_in)
            S.mod('wooden_table', x0 + 4, 1, z0 + 3)
            S.mod('wooden_chair', x0 + 3, 1, z0 + 3, 'east')
            S.mod('wooden_chair', x0 + 5, 1, z0 + 3, 'west')
            S.set(x0 + 1, 1, inner_front, 'potted_fern' if self.kind != 'desert' else 'potted_dead_bush')
            S.set(x0 + 7, 1, inner_front, 'barrel', facing='up', open='false')
        elif kind == 'command':
            S.mod('map_table', x0 + 4, 1, z0 + 3)
            S.mod('radio_station', x0 + 1, 1, inner_back, face_in)
            S.tall('radio_rack', x0 + 2, 1, inner_back, face_in)
            S.tall('server_rack', x0 + 6, 1, inner_back, face_in)
            S.mod('computer_monitor', x0 + 7, 1, inner_back, face_in, lit='true')
            S.mod('office_chair', x0 + 3, 1, z0 + 3, 'east')
            S.mod('office_chair', x0 + 5, 1, z0 + 3, 'west')
            S.chest(x0 + 7, 1, inner_front, 'west', 'deadmeridian:chests/safe_zone_supply')
        elif kind == 'clinic':
            for bx in (x0 + 1, x0 + 3, x0 + 5):
                S.cot('military_cot', bx, 1, inner_back, face_in)
            S.mod('iv_stand', x0 + 2, 1, inner_back, face_in)
            S.mod('iv_stand', x0 + 6, 1, inner_back, face_in)
            S.chest(x0 + 7, 1, inner_back, face_in, 'deadmeridian:chests/safe_zone_medical')
            S.chest(x0 + 7, 1, inner_front, 'west', 'deadmeridian:chests/safe_zone_medical')
            S.mod('lab_bench', x0 + 1, 1, inner_front, face_in)

    def tent(self, x0, z0, length, kind):
        S = self.S
        x1, z1 = x0 + length - 1, z0 + 6
        S.fill(x0, 0, z0, x1, 0, z1, self.path)
        for x in range(x0, x1 + 1):
            for z, y in ((z0, 1), (z0, 2), (z1, 1), (z1, 2), (z0 + 1, 3), (z1 - 1, 3), (z0 + 2, 4), (z1 - 2, 4), (z0 + 3, 4)):
                S.set(x, y, z, self.wool)
        for x in (x0, x1):
            for z in range(z0, z1 + 1):
                for y in range(1, 5):
                    if (z, y) in ((z0, 1), (z0, 2), (z1, 1), (z1, 2), (z0 + 1, 3), (z1 - 1, 3), (z0 + 2, 4), (z1 - 2, 4), (z0 + 3, 4)):
                        continue
                    if (y <= 2) or (y == 3 and z0 + 1 < z < z1 - 1):
                        S.set(x, y, z, self.wool)
        S.carve(x0, 1, z0 + 3, x0, 2, z0 + 3)
        S.carve(x1, 1, z0 + 3, x1, 2, z0 + 3)
        if kind == 'mess':
            for x in range(x0 + 2, x1 - 1, 3):
                S.mod('wooden_table', x, 1, z0 + 2)
                S.mod('wooden_table', x, 1, z0 + 4)
                S.mod('wooden_bench', x, 1, z0 + 1, 'north')
                S.mod('wooden_bench', x, 1, z0 + 5, 'south')
            S.mod('stove', x0 + 1, 1, z0 + 1, 'east')
            S.mod('kitchen_counter', x0 + 1, 1, z0 + 5, 'east')
            S.chest(x1 - 1, 1, z0 + 1, 'west', 'deadmeridian:chests/safe_zone_supply')
            S.set(x0 + 1, 1, z0 + 2, 'barrel', facing='up', open='false')
        S.lamp(x0 + length // 2, 3, z0 + 3, False)

    def armory(self, x0, z0):
        S = self.S
        for x in range(x0, x0 + 10):
            for z in (z0, z0 + 6):
                for y in range(1, 4):
                    S.set(x, y, z, 'deadmeridian:container_gray')
        for z in range(z0, z0 + 7):
            for y in range(1, 4):
                S.set(x0, y, z, 'deadmeridian:container_gray')
                S.set(x0 + 9, y, z, 'deadmeridian:container_gray')
        S.fill(x0, 4, z0, x0 + 9, 4, z0 + 6, 'deadmeridian:container_gray')
        S.fill(x0 + 1, 0, z0 + 1, x0 + 8, 0, z0 + 5, 'gray_concrete')
        S.carve(x0 + 4, 1, z0, x0 + 5, 2, z0)
        S.door(x0 + 4, 1, z0, 'north', False, 'iron_door', 'left')
        S.door(x0 + 5, 1, z0, 'north', False, 'iron_door', 'right')
        S.mod('military_workbench', x0 + 2, 1, z0 + 5, 'north')
        S.tall('weapon_rack', x0 + 4, 1, z0 + 5, 'north')
        S.tall('weapon_rack', x0 + 6, 1, z0 + 5, 'north')
        S.chest(x0 + 8, 1, z0 + 5, 'north', 'deadmeridian:chests/safe_zone_armory')
        S.chest(x0 + 8, 1, z0 + 1, 'west', 'deadmeridian:chests/safe_zone_armory')
        S.mod('ammo_crate', x0 + 1, 1, z0 + 1, 'east')
        S.mod('ammo_crate', x0 + 1, 1, z0 + 2, 'east')
        S.tall('locker', x0 + 1, 1, z0 + 4, 'east')
        S.lamp(x0 + 5, 3, z0 + 3, False)

    def helipad(self, cx, cz):
        S = self.S
        for x in range(cx - 6, cx + 7):
            for z in range(cz - 6, cz + 7):
                d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
                if d <= 6.4:
                    S.set(x, 0, z, 'yellow_concrete' if 5.4 < d else 'gray_concrete')
        for z in range(cz - 3, cz + 4):
            S.set(cx - 2, 0, z, 'white_concrete')
            S.set(cx + 2, 0, z, 'white_concrete')
        for x in range(cx - 1, cx + 2):
            S.set(x, 0, cz, 'white_concrete')

    def aa_pit(self, x0, z0):
        S = self.S
        for i in range(5):
            for x, z in ((x0 + i, z0), (x0 + i, z0 + 4), (x0, z0 + i), (x0 + 4, z0 + i)):
                if (x, z) != (x0 + 2, z0 + 4):
                    S.mod('sandbag', x, 1, z, 'north')
                    if i % 2 == 0:
                        S.mod('sandbag', x, 2, z, 'north')
        S.fill(x0 + 1, 0, z0 + 1, x0 + 3, 0, z0 + 3, 'gray_concrete')
        S.mod('aa_gun', x0 + 2, 1, z0 + 2, 'north')
        S.mod('ammo_crate', x0 + 1, 1, z0 + 3, 'east')

    def farm(self, x0, z0, w, d):
        S = self.S
        crops = ['wheat', 'carrots', 'potatoes']
        for x in range(x0, x0 + w):
            for z in range(z0, z0 + d):
                if x == x0 + w // 2:
                    S.set(x, 0, z, 'water')
                    continue
                S.set(x, 0, z, 'farmland', moisture='7')
                S.set(x, 1, z, crops[(x - x0) // 3 % 3], age=str(self.R.randint(2, 7)) if crops[(x - x0) // 3 % 3] == 'wheat' else str(self.R.randint(2, 7)))
        for x in range(x0 - 1, x0 + w + 1):
            for z in (z0 - 1, z0 + d):
                S.set(x, 1, z, 'oak_fence', north='false', south='false', east='false', west='false', waterlogged='false')
        for z in range(z0 - 1, z0 + d + 1):
            for x in (x0 - 1, x0 + w):
                S.set(x, 1, z, 'oak_fence', north='false', south='false', east='false', west='false', waterlogged='false')
        S.set(x0 + w // 2, 1, z0 + d, 'oak_fence_gate', facing='south', open='false', powered='false', in_wall='false')

    def depot(self, x0, z0):
        S = self.S
        for i in range(4):
            S.mod('oil_drum', x0 + i, 1, z0, 'north')
            S.mod('jerry_can', x0 + i, 1, z0 + 1, 'north')
        S.mod('generator', x0 + 5, 1, z0, 'south')
        S.mod('satellite_dish', x0 + 7, 1, z0, 'south')
        S.chest(x0 + 5, 1, z0 + 2, 'north', 'deadmeridian:chests/safe_zone_supply')

    def lamps(self):
        S = self.S
        for z in range(22, 75, 9):
            for x in (37, 42):
                S.mod('street_lamp', x, 1, z, 'east' if x == 37 else 'west')
        for x in range(14, 68, 10):
            if 36 <= x <= 43:
                continue
            S.mod('street_lamp', x, 1, 43, 'south')

    def sign(self, x, y, z, facing, prefix):
        wood = 'spruce_wall_sign' if self.kind != 'desert' else 'birch_wall_sign'
        self.S.set(x, y, z, wood, facing=facing, waterlogged='false')
        text = lambda keys: {'messages': [json.dumps({'translate': k}) for k in keys], 'color': 'black', 'has_glowing_text': False}
        self.S.nbt[(x, y, z)] = {'id': 'minecraft:sign', 'is_waxed': True,
                                 'front_text': text(['sign.deadmeridian.zone.%s%d' % (prefix, i) for i in range(1, 5)]),
                                 'back_text': {'messages': ['""'] * 4, 'color': 'black', 'has_glowing_text': False}}
        self.S.keep.add((x, y, z))

    def signs(self):
        self.sign(35, 2, 78, 'south', 'l')
        self.sign(44, 2, 78, 'south', 'l')
        self.sign(36, 2, 75, 'north', 'l')
        self.sign(43, 2, 75, 'north', 'm')
        self.sign(48, 2, 63, 'north', 'm')
        self.sign(35, 2, 15, 'south', 'm')

    def flag(self, x, z):
        S = self.S
        for y in range(1, 9):
            S.set(x, y, z, 'iron_bars' if y > 1 else 'polished_andesite')
        for y in (7, 8):
            for dx in (1, 2, 3):
                S.set(x + dx, y, z, 'white_wool' if (y + dx) % 2 else ('red_wool' if self.kind == 'desert' else 'blue_wool'))

    def build(self):
        self.ground()
        self.wall()
        for x0, z0, f in ((4, 4, 'north'), (71, 4, 'north'), (4, 71, 'south'), (71, 71, 'south')):
            self.tower(x0, z0, f)
        self.tower(30, 69, 'south')
        self.tower(45, 69, 'south')
        self.house(33, 8, 'south', 'command')
        for x0 in (12, 23):
            for z0 in (12, 22, 32):
                self.house(x0, z0, 'south' if z0 != 32 else 'north')
        for x0 in (48, 59):
            for z0 in (22, 32):
                self.house(x0, z0, 'south' if z0 == 22 else 'north')
        self.house(55, 9, 'south', 'clinic')
        self.tent(12, 52, 13, 'mess')
        self.farm(12, 62, 11, 6)
        self.farm(26, 52, 8, 14)
        self.helipad(58, 60)
        self.aa_pit(47, 52)
        self.armory(46, 64)
        self.depot(66, 50)
        self.flag(36, 20)
        self.lamps()
        self.signs()
        self.S.fill_air()
        self.S.validate()
        return self.S


def biome_tag(name, biomes):
    p = os.path.join(DATA, 'tags/worldgen/biome/has_structure', name + '.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({'values': biomes}, open(p, 'w'), indent=2)


def structure(name, biome_tag_name):
    s = {'type': 'deadmeridian:flat_jigsaw', 'biomes': '#deadmeridian:has_structure/' + biome_tag_name, 'step': 'surface_structures', 'spawn_overrides': {},
         'terrain_adaptation': 'beard_box', 'start_pool': 'deadmeridian:%s/start' % name, 'size': 1, 'max_distance_from_center': 80, 'max_slope': 4, 'floor_offset': 1,
         'surface_margin': 6}
    json.dump(s, open(os.path.join(DATA, 'worldgen/structure', name + '.json'), 'w'), indent=2)


if __name__ == '__main__':
    for kind in ('desert', 'plains'):
        z = Zone(kind)
        S = z.build()
        name = 'safe_zone_' + kind
        print(name, write_single(name, struct=S))
        S.preview(name)
    opt = lambda ids: [{'id': i, 'required': False} for i in ids]
    biome_tag('safe_zone_desert', ['minecraft:desert', 'minecraft:savanna', 'minecraft:savanna_plateau', 'minecraft:badlands', 'minecraft:wooded_badlands']
              + opt(['#c:is_desert', '#c:is_savanna', '#c:is_badlands', 'terralith:hot_shrubland', 'terralith:desert_oasis', 'terralith:sandstone_valley',
                     'terralith:ancient_sands', 'terralith:lush_desert', 'terralith:arid_highlands', 'terralith:savanna_slopes', 'terralith:red_oasis']))
    biome_tag('safe_zone_plains', ['minecraft:plains', 'minecraft:sunflower_plains', 'minecraft:meadow']
              + opt(['#c:is_plains', 'terralith:shrubland', 'terralith:steppe', 'terralith:valley_clearing', 'terralith:blooming_valley', 'terralith:highlands']))
    structure('safe_zone_desert', 'safe_zone_desert')
    structure('safe_zone_plains', 'safe_zone_plains')
    json.dump({'structures': [{'structure': 'deadmeridian:safe_zone_desert', 'weight': 1}, {'structure': 'deadmeridian:safe_zone_plains', 'weight': 1}],
               'placement': {'type': 'minecraft:random_spread', 'spacing': 72, 'separation': 32, 'salt': 77104411, 'exclusion_zone': {'other_set': 'deadmeridian:sites', 'chunk_count': 2}}},
              open(os.path.join(DATA, 'worldgen/structure_set/safe_zones.json'), 'w'), indent=2)
    p = os.path.join(DATA, 'tags/worldgen/structure/safe_zone.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({'values': ['deadmeridian:safe_zone_desert', 'deadmeridian:safe_zone_plains', 'deadmeridian:professor_zone']}, open(p, 'w'), indent=2)
