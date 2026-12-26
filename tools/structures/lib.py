import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'gear'))
import nbt
import shapes

COLORS = {
    'mud': (60, 57, 61), 'packed_mud': (142, 106, 79), 'exposed_copper': (161, 125, 103), 'exposed_cut_copper': (154, 121, 101),
    'weathered_copper': (108, 153, 110), 'weathered_cut_copper': (109, 145, 107), 'oxidized_cut_copper': (79, 153, 126), 'oxidized_copper': (82, 162, 132),
    'gray_terracotta': (57, 42, 35), 'black_terracotta': (37, 22, 16), 'blue_terracotta': (74, 59, 91), 'cyan_terracotta': (86, 91, 91),
    'yellow_terracotta': (186, 133, 35), 'lime_terracotta': (103, 117, 52), 'polished_basalt': (99, 98, 100), 'smooth_basalt': (72, 72, 78),
    'polished_deepslate': (72, 72, 73), 'polished_deepslate_slab': (72, 72, 73), 'verdant_froglight': (229, 244, 228), 'blackstone': (42, 36, 41),
    'polished_blackstone': (53, 48, 56), 'polished_blackstone_slab': (53, 48, 56), 'green_concrete_powder': (97, 119, 44), 'blue_concrete': (44, 46, 143),
    'quartz_bricks': (234, 229, 221), 'andesite_wall': (136, 136, 136), 'andesite_stairs': (136, 136, 136), 'stone_brick_wall': (122, 121, 122),
    'anvil': (68, 68, 68), 'damaged_anvil': (68, 68, 68), 'grindstone': (140, 140, 140), 'crafting_table': (120, 90, 55), 'smithing_table': (60, 60, 70),
    'rail': (120, 110, 90), 'hopper': (70, 70, 70), 'lightning_rod': (180, 110, 80), 'exposed_cut_copper_slab': (154, 121, 101), 'exposed_cut_copper_stairs': (154, 121, 101),
    'heavy_weighted_pressure_plate': (200, 200, 200), 'black_carpet': (20, 21, 25), 'spruce_log': (58, 37, 16), 'stripped_oak_log': (177, 144, 86),
    'water': (50, 90, 200), 'lime_concrete': (94, 168, 24), 'green_concrete': (73, 91, 36), 'red_sandstone': (186, 99, 29),
    'deadmeridian:metal_panel': (104, 110, 116), 'deadmeridian:rusted_panel': (122, 92, 72), 'deadmeridian:metal_grate': (70, 74, 80), 'deadmeridian:blast_door': (72, 76, 80),
    'deadmeridian:reactor_casing': (60, 130, 70), 'deadmeridian:vent_duct': (128, 132, 134), 'deadmeridian:industrial_pipe': (92, 110, 96), 'deadmeridian:pipe_joint': (100, 112, 104),
    'deadmeridian:corrugated_panel': (126, 86, 64), 'deadmeridian:sooty_concrete': (78, 75, 71), 'deadmeridian:ash_block': (174, 167, 154), 'deadmeridian:scrap_bale': (110, 90, 78),
    'deadmeridian:hazard_block': (150, 126, 40), 'deadmeridian:conveyor_belt': (120, 70, 44), 'deadmeridian:crane_hook': (200, 164, 40), 'deadmeridian:industrial_fan': (90, 96, 94),
    'deadmeridian:hazard_sign': (214, 176, 38),
    'deadmeridian:emergency_lamp': (214, 44, 36), 'deadmeridian:wall_light': (236, 232, 208), 'deadmeridian:broken_control_panel': (70, 76, 72),
    'deadmeridian:waste_drum': (210, 180, 30), 'deadmeridian:hazard_barrel': (200, 160, 20), 'deadmeridian:oil_drum': (40, 60, 120), 'deadmeridian:jerry_can': (150, 30, 30),
    'deadmeridian:radiation_sign': (230, 200, 20), 'deadmeridian:street_lamp': (60, 60, 60), 'deadmeridian:debris': (110, 105, 100), 'deadmeridian:broken_glass': (170, 200, 210),
    'deadmeridian:corpse_irradiated': (120, 140, 60), 'deadmeridian:corpse_hazmat': (220, 200, 40), 'deadmeridian:corpse_soldier': (80, 90, 50), 'deadmeridian:control_panel': (90, 95, 100),
    'deadmeridian:banner_quarantine': (220, 200, 30), 'deadmeridian:banner_biohazard': (220, 130, 30), 'deadmeridian:metal_table': (150, 150, 150), 'deadmeridian:locker': (100, 110, 120),
    'deadmeridian:server_rack': (30, 30, 35), 'deadmeridian:generator': (180, 150, 30), 'deadmeridian:czech_hedgehog': (70, 70, 70), 'deadmeridian:body_bag': (20, 20, 20),
    'deadmeridian:ac_unit': (200, 200, 200), 'deadmeridian:stove': (220, 220, 220),
    'deadmeridian:bunk_bed': (150, 146, 128), 'deadmeridian:steel_toilet': (185, 188, 190), 'deadmeridian:scattered_papers': (225, 222, 205), 'deadmeridian:tally_marks': (200, 196, 186),
    'deadmeridian:corpse_inmate': (226, 110, 36), 'deadmeridian:corpse_guard': (36, 44, 64), 'deadmeridian:blood_pool': (110, 12, 10), 'deadmeridian:blood_splatter': (110, 12, 10),
    'deadmeridian:security_camera': (214, 214, 208), 'deadmeridian:ceiling_lamp': (250, 248, 230), 'deadmeridian:flickering_lamp': (230, 228, 210), 'deadmeridian:computer_monitor': (34, 34, 36),
    'deadmeridian:broken_lcd_tv': (40, 40, 44), 'deadmeridian:stretcher': (200, 206, 210), 'deadmeridian:iv_stand': (190, 192, 196), 'deadmeridian:searchlight': (96, 100, 92),
    'deadmeridian:barbed_wire': (120, 120, 116), 'deadmeridian:sandbag': (176, 160, 120), 'deadmeridian:spiked_barrel': (110, 80, 50), 'deadmeridian:concrete_barrier': (170, 168, 160),
    'deadmeridian:traffic_cone': (230, 110, 30), 'deadmeridian:wooden_barricade': (140, 104, 64), 'deadmeridian:corpse_skeleton': (128, 132, 104), 'deadmeridian:corpse_patient': (160, 196, 216),
    'deadmeridian:corpse_sitting': (92, 108, 74), 'deadmeridian:corpse_bitten': (70, 84, 120), 'deadmeridian:corpse_rubble': (150, 148, 142),
    'deadmeridian:blood_writing_stay_away': (110, 12, 10), 'deadmeridian:blood_writing_infected': (110, 12, 10), 'deadmeridian:blood_writing_do_not_open': (110, 12, 10),
    'dark_oak_planks': (66, 43, 20), 'dark_oak_slab': (66, 43, 20), 'polished_andesite_slab': (132, 134, 133), 'polished_andesite_stairs': (132, 134, 133),
    'hanging_roots': (160, 115, 90), 'birch_log': (215, 210, 200), 'birch_leaves': (110, 150, 70), 'flowering_azalea_leaves': (120, 135, 80),
    'light_gray_carpet': (140, 140, 135), 'brown_carpet': (110, 75, 45), 'andesite_slab': (136, 136, 136), 'cobblestone_slab': (128, 127, 128),
    'bone_block': (220, 215, 195), 'spruce_trapdoor': (110, 80, 50), 'sea_lantern': (170, 200, 190),
    'light_blue_terracotta': (113, 108, 137), 'light_blue_concrete': (35, 137, 198), 'white_stained_glass_pane': (230, 230, 230),
    'iron_door': (190, 190, 190), 'jigsaw': (80, 70, 90), 'red_carpet': (160, 39, 34), 'white_carpet': (233, 236, 236), 'chest': (160, 110, 40),
    'white_bed': (230, 230, 230), 'spruce_stairs': (114, 84, 48), 'spruce_fence': (114, 84, 48), 'chiseled_bookshelf': (170, 140, 90),
    'brewing_stand': (120, 100, 80), 'glass': (200, 220, 225), 'lime_stained_glass': (120, 200, 30), 'redstone_lamp': (95, 55, 30),
    'lantern': (90, 80, 60), 'smooth_quartz_slab': (235, 229, 222), 'gray_concrete': (54, 57, 61),
    'gray_concrete': (54, 57, 61), 'black_concrete': (8, 10, 15), 'light_gray_concrete': (125, 125, 115),
    'white_concrete': (207, 213, 214), 'red_concrete': (142, 32, 32), 'yellow_concrete': (240, 175, 21),
    'white_terracotta': (209, 178, 161), 'light_gray_terracotta': (135, 106, 97), 'orange_terracotta': (161, 83, 37),
    'red_terracotta': (143, 61, 46), 'green_terracotta': (76, 83, 42), 'brown_terracotta': (77, 51, 35),
    'stone_bricks': (122, 121, 122), 'mossy_stone_bricks': (115, 121, 105), 'cracked_stone_bricks': (118, 117, 118),
    'smooth_stone': (158, 158, 158), 'smooth_stone_slab': (158, 158, 158), 'stone_brick_slab': (122, 121, 122),
    'gravel': (131, 127, 126), 'coarse_dirt': (119, 85, 59), 'dirt': (134, 96, 67), 'grass_block': (95, 159, 53),
    'moss_block': (89, 109, 45), 'moss_carpet': (89, 109, 45), 'short_grass': (110, 170, 60), 'tall_grass': (110, 170, 60),
    'fern': (90, 150, 55), 'dead_bush': (130, 100, 50), 'poppy': (180, 40, 30), 'dandelion': (230, 210, 60),
    'glass_pane': (180, 210, 215), 'white_stained_glass': (230, 230, 230), 'gray_stained_glass_pane': (70, 75, 80),
    'black_stained_glass': (25, 25, 30), 'light_blue_stained_glass_pane': (130, 180, 210),
    'iron_door': (190, 190, 190), 'iron_bars': (140, 140, 140), 'chain': (60, 65, 75), 'lever': (110, 100, 80),
    'cobweb': (220, 220, 220), 'oak_leaves': (60, 120, 40), 'oak_log': (110, 85, 50), 'vine': (60, 110, 30),
    'spruce_planks': (114, 84, 48), 'spruce_slab': (114, 84, 48), 'dark_oak_trapdoor': (66, 43, 20),
    'smooth_quartz': (235, 229, 222), 'quartz_slab': (235, 229, 222), 'polished_andesite': (132, 134, 133),
    'iron_block': (220, 220, 220), 'iron_trapdoor': (200, 200, 200), 'cauldron': (70, 70, 72), 'barrel': (110, 80, 45),
    'smooth_sandstone': (223, 214, 170), 'smooth_sandstone_slab': (223, 214, 170), 'smoker': (90, 85, 80),
    'flower_pot': (124, 68, 52), 'candle': (210, 200, 170), 'andesite': (136, 136, 136), 'cobblestone': (128, 127, 128),
    'mossy_cobblestone': (110, 118, 94), 'stone_brick_stairs': (122, 121, 122), 'light_gray_concrete_powder': (154, 154, 148),
    'gray_concrete_powder': (76, 81, 84), 'tuff': (108, 109, 102), 'oak_sapling': (80, 140, 40), 'azalea_leaves': (90, 130, 45),
    'hay_block': (170, 140, 20), 'composter': (120, 80, 40), 'stone_button': (120, 120, 120), 'polished_blackstone_button': (40, 35, 40),
    'brown_mushroom': (150, 110, 80), 'sea_lantern': (170, 200, 190), 'black_concrete_powder': (25, 27, 30),
}
SOLID = {'gray_concrete', 'black_concrete', 'light_gray_concrete', 'white_concrete', 'red_concrete', 'yellow_concrete',
         'white_terracotta', 'light_gray_terracotta', 'orange_terracotta', 'red_terracotta', 'green_terracotta', 'brown_terracotta',
         'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'smooth_stone', 'gravel', 'coarse_dirt', 'dirt',
         'grass_block', 'moss_block', 'spruce_planks', 'smooth_quartz', 'polished_andesite', 'iron_block', 'smooth_sandstone',
         'andesite', 'cobblestone', 'mossy_cobblestone', 'white_stained_glass', 'black_stained_glass', 'oak_log', 'tuff',
         'light_gray_concrete_powder', 'gray_concrete_powder', 'barrel', 'smoker', 'black_concrete_powder', 'hay_block', 'sea_lantern'}
MOD_COLORS = {'deadmeridian:wooden_barricade': (130, 96, 60), 'deadmeridian:concrete_barrier': (168, 166, 160), 'deadmeridian:traffic_cone': (226, 104, 28),
              'deadmeridian:barbed_wire': (150, 152, 156), 'deadmeridian:spiked_barrel': (122, 38, 30), 'deadmeridian:sandbag': (172, 150, 106), 'chest': (160, 110, 40)}
PLANTS = {'short_grass', 'fern', 'dead_bush', 'poppy', 'dandelion', 'oak_sapling', 'brown_mushroom'}


NOT_FULL = ('_slab', '_stairs', '_carpet', '_bed', '_trapdoor', '_door', '_button', '_sign', '_pressure_plate', '_fence_gate', '_wall',
            'torch', 'lantern', 'chain', 'vine', 'cobweb', 'flower_pot', 'short_grass', 'tall_grass', 'fern', 'dead_bush', 'hanging_roots',
            'lever', 'brewing_stand', 'cauldron', 'chest', 'air', 'jigsaw', 'sapling', 'poppy', 'dandelion', 'moss_carpet', 'rail', 'ladder')


def connects(name, pane):
    short = name.split(':')[-1]
    if pane and (short.endswith('glass_pane') or short == 'iron_bars'):
        return True
    if not pane and short.endswith('_fence'):
        return True
    if ':' in name and not name.startswith('minecraft:'):
        return False
    return not any(short.endswith(k) or short == k for k in NOT_FULL) and not short.endswith('glass_pane') and short not in ('iron_bars',) and not short.endswith('_fence')


POST_OVERRIDE = ('torch', 'lantern', '_sign', '_banner', 'pressure_plate', 'end_rod', 'lightning_rod')


def short_of(name):
    return name.split(':')[-1] if name else None


def is_wall(s):
    return s is not None and s.endswith('_wall')


def is_pane(s):
    return s is not None and (s.endswith('glass_pane') or s == 'iron_bars')


def is_fence(s):
    return s is not None and s.endswith('_fence')


def sturdy(name):
    if name is None or (':' in name and not name.startswith('minecraft:')):
        return False
    s = short_of(name)
    if is_wall(s) or is_pane(s) or is_fence(s) or s.endswith('leaves'):
        return False
    return not any(s.endswith(k) or s == k for k in NOT_FULL) and s not in ('iron_bars', 'barrier', 'water', 'lava', 'cave_air', 'structure_void')


def connect_shapes(blocks):
    return shapes.resolve(blocks)


class Struct:
    def __init__(self, sx, sy, sz, seed=1):
        self.size = (sx, sy, sz)
        self.blocks = {}
        self.rng = random.Random(seed)
        self.nbt = {}

    def set(self, x, y, z, name, **props):
        if 0 <= x < self.size[0] and 0 <= y < self.size[1] and 0 <= z < self.size[2]:
            if name is None:
                self.blocks.pop((x, y, z), None)
            else:
                self.blocks[(x, y, z)] = (name, {k: str(v).lower() for k, v in props.items()})

    def get(self, x, y, z):
        b = self.blocks.get((x, y, z))
        return b[0] if b else None

    def fill(self, x0, y0, z0, x1, y1, z1, name, **props):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, name, **props)

    def solid(self, x, y, z):
        return self.get(x, y, z) in SOLID

    def tidy(self):
        dirs = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}
        for (x, y, z), (name, props) in list(self.blocks.items()):
            short = name.split(':')[-1]
            if short.endswith('_bed') and props.get('part') in ('head', 'foot'):
                dx, _, dz = dirs[props.get('facing', 'north')]
                step = 1 if props.get('part') == 'foot' else -1
                other = self.blocks.get((x + dx * step, y, z + dz * step))
                if not other or other[0] != name or other[1].get('part') == props.get('part'):
                    self.blocks[(x, y, z)] = ('air', {})
        connect_shapes(self.blocks)

    def save(self, path):
        self.tidy()
        palette = []
        index = {}
        blocks = []
        for (x, y, z), (name, props) in sorted(self.blocks.items()):
            key = (name, tuple(sorted(props.items())))
            if key not in index:
                index[key] = len(palette)
                entry = {'Name': name if ':' in name else 'minecraft:' + name}
                if props:
                    entry['Properties'] = dict(sorted(props.items()))
                palette.append(entry)
            block = {'pos': [x, y, z], 'state': index[key]}
            if (x, y, z) in self.nbt:
                block['nbt'] = self.nbt[(x, y, z)]
            blocks.append(block)
        root = {
            'DataVersion': 3955,
            'size': list(self.size),
            'palette': palette,
            'blocks': blocks,
            'entities': nbt.Tag(nbt.LIST, [{'pos': [x + 0.5, float(y), z + 0.5], 'blockPos': [x, y, z], 'nbt': data}
                                          for (x, y, z), data in getattr(self, 'entities', {}).items()], nbt.COMPOUND),
        }
        os.makedirs(os.path.dirname(path), exist_ok=True)
        nbt.save(path, root)
        return len(blocks), len(palette)

    def render(self, path, yaw=35, pitch=30, scale=17, size=(1500, 1000)):
        img = Image.new('RGB', size, (148, 178, 210))
        d = ImageDraw.Draw(img)
        cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

        def proj(x, y, z):
            rx = x * cy_ - z * sy_
            rz = x * sy_ + z * cy_
            ry = y * cp - rz * sp
            depth = y * sp + rz * cp
            return rx, ry, depth
        cx, cz = self.size[0] / 2, self.size[2] / 2
        faces = []
        for (x, y, z), (name, props) in self.blocks.items():
            if name == 'air':
                continue
            col = np.array(COLORS.get(name, COLORS.get(name.split(':')[-1], MOD_COLORS.get(name, (150, 148, 140) if name.startswith('deadmeridian:') else (255, 0, 255)))), dtype=float)
            plant = name in PLANTS or name in ('vine', 'cobweb', 'chain', 'lever', 'moss_carpet', 'glass_pane', 'iron_bars',
                                              'gray_stained_glass_pane', 'light_blue_stained_glass_pane', 'flower_pot', 'candle')
            h = 0.5 if 'slab' in name and props.get('type') == 'bottom' else 1.0
            y0 = y + (0.5 if 'slab' in name and props.get('type') == 'top' else 0.0)
            if name == 'moss_carpet':
                h = 0.07
            px, pz = x - cx, z - cz
            for nx, ny, nz, shade in ((0, 1, 0, 1.0), (1, 0, 0, 0.8), (0, 0, 1, 0.65), (-1, 0, 0, 0.8), (0, 0, -1, 0.65)):
                nb = self.get(x + nx, y + ny, z + nz)
                if nb in SOLID and not plant and h == 1.0:
                    continue
                if ny == 1:
                    q = [(px, y0 + h, pz), (px + 1, y0 + h, pz), (px + 1, y0 + h, pz + 1), (px, y0 + h, pz + 1)]
                elif nx:
                    xx = px + (1 if nx > 0 else 0)
                    q = [(xx, y0, pz), (xx, y0, pz + 1), (xx, y0 + h, pz + 1), (xx, y0 + h, pz)]
                else:
                    zz = pz + (1 if nz > 0 else 0)
                    q = [(px, y0, zz), (px + 1, y0, zz), (px + 1, y0 + h, zz), (px, y0 + h, zz)]
                pts = [proj(*p) for p in q]
                nrm = proj(nx, ny, nz)
                if nrm[2] < 0 and not plant:
                    continue
                c = col * shade
                if plant:
                    c = col * shade
                faces.append((sum(p[2] for p in pts) / 4, [(p[0], p[1]) for p in pts], tuple(int(v) for v in c), plant))
        faces.sort(key=lambda f: f[0])
        allx = [p[0] for f in faces for p in f[1]]
        ally = [p[1] for f in faces for p in f[1]]
        ox = size[0] / 2 - (min(allx) + max(allx)) / 2 * scale
        oy = size[1] / 2 + (min(ally) + max(ally)) / 2 * scale
        for _, poly, c, plant in faces:
            d.polygon([(ox + x * scale, oy - y * scale) for x, y in poly], fill=c, outline=None if plant else tuple(max(0, v - 18) for v in c))
        img.save(path)


def noise2(x, z, cell, seed):
    def h(ix, iz):
        n = (ix * 73856093) ^ (iz * 19349663) ^ (seed * 83492791)
        n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    fx, fz = x / cell, z / cell
    ix, iz = math.floor(fx), math.floor(fz)
    tx, tz = fx - ix, fz - iz
    tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
    a = h(ix, iz) * (1 - tx) + h(ix + 1, iz) * tx
    b = h(ix, iz + 1) * (1 - tx) + h(ix + 1, iz + 1) * tx
    return a * (1 - tz) + b * tz
