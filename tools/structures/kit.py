import json
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'gear'))
from cells import CITY, PANELS, FAIR, FAIR_PANELS, FAIR_HANGING, QUAR, QUAR_PANELS, HATCH, HATCH_SIGNS, HATCH_HANGING, HATCH_FULL, HATCH_WALL, BLACK, BLACK_FULL, BLACK_WALL, FUEL
from gas_station import noise2
from lib import Struct, COLORS, NOT_FULL
import shapes
import decor

FAIR_HANGING = dict(FAIR_HANGING, **HATCH_HANGING)
shapes.FULL_PLATING |= HATCH_FULL
decor.WALL_BACKED |= set(HATCH_WALL + HATCH_SIGNS)
for _name in HATCH_WALL + HATCH_SIGNS:
    decor.RULES[_name] = 'wall'
shapes.FULL_PLATING |= BLACK_FULL
decor.WALL_BACKED |= set(BLACK_WALL)
for _name in BLACK_WALL:
    decor.RULES[_name] = 'wall'
for _name in ('lab_console', 'lab_console_broken', 'research_computer'):
    decor.RULES[_name] = 'screen'

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'res/data/deadmeridian')
BUILDINGS_DATA = os.path.join(ROOT, 'res/data/deadmeridian')
STORY = ('nuclear', 'city', 'burn_pit', 'fairground', 'quarantine_outpost', 'hatchery', 'black_site', 'boss_arena', 'classified', 'professor_zone', 'safe_zone_armory', 'safe_zone_house', 'safe_zone_medical', 'safe_zone_supply')


def root(name):
    return DATA if name.split('/')[0].startswith(STORY) else BUILDINGS_DATA
PREV = '/home/claude/prev/structures'
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
STEP = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
HORIZ = ('north', 'east', 'south', 'west')

COLORS.update({
    'dark_oak_door': (66, 44, 22), 'dark_oak_fence': (66, 44, 22), 'dark_oak_log': (60, 46, 26), 'deepslate_tile_stairs': (54, 54, 58), 'deepslate_tile_slab': (54, 54, 58),
    'dirt_path': (148, 122, 66), 'light_blue_bed': (58, 175, 217), 'light_blue_carpet': (58, 175, 217), 'podzol': (92, 64, 26), 'potted_fern': (90, 70, 50),
    'red_bed': (160, 39, 34), 'green_bed': (84, 109, 27), 'yellow_bed': (248, 197, 39), 'white_bed': (234, 236, 236), 'pink_bed': (237, 141, 172), 'pink_carpet': (237, 141, 172),
    'lime_carpet': (112, 185, 25), 'dark_oak_stairs': (66, 44, 22), 'dark_oak_slab': (66, 44, 22), 'spruce_door': (106, 80, 48), 'birch_door': (200, 186, 130),
    'stripped_dark_oak_log': (96, 76, 50), 'stripped_spruce_wood': (116, 90, 52), 'rooted_dirt': (144, 104, 76), 'potted_dead_bush': (110, 80, 50),
    'andesite_wall': (136, 136, 136), 'polished_andesite_stairs': (132, 134, 133), 'birch_planks': (192, 175, 121), 'smooth_stone_slab': (158, 158, 158),
    'moss_block': (89, 109, 45), 'azalea_leaves': (90, 118, 44), 'terracotta': (152, 94, 67), 'birch_leaves': (98, 140, 60), 'spruce_stairs': (114, 84, 48), 'oak_stairs': (162, 130, 78),
    'deadmeridian:sofa': (104, 112, 92), 'deadmeridian:fridge': (226, 222, 206), 'deadmeridian:wardrobe': (120, 82, 50), 'deadmeridian:toilet': (232, 230, 222),
    'deadmeridian:bathtub': (232, 230, 222), 'deadmeridian:kitchen_counter': (206, 196, 170), 'deadmeridian:kitchen_sink': (190, 190, 186), 'deadmeridian:stove': (222, 220, 212),
    'deadmeridian:locker': (74, 104, 112), 'deadmeridian:server_rack': (30, 31, 33), 'deadmeridian:specimen_tank': (70, 200, 110), 'deadmeridian:specimen_tank_broken': (120, 124, 130),
    'deadmeridian:radio_rack': (112, 118, 112), 'deadmeridian:weapon_rack': (70, 78, 58), 'deadmeridian:basketball_hoop': (220, 220, 214), 'deadmeridian:school_desk': (196, 160, 112),
    'deadmeridian:backpack': (44, 92, 150), 'deadmeridian:ammo_crate': (86, 92, 58), 'deadmeridian:military_cot': (96, 104, 70), 'deadmeridian:radio_station': (84, 92, 70),
    'deadmeridian:map_table': (176, 196, 140), 'deadmeridian:oil_drum': (44, 74, 120), 'deadmeridian:hazard_barrel': (216, 176, 30), 'deadmeridian:jerry_can': (80, 88, 56),
    'deadmeridian:czech_hedgehog': (92, 90, 86), 'deadmeridian:satellite_dish': (222, 222, 216), 'deadmeridian:generator': (206, 168, 40), 'deadmeridian:lab_bench': (214, 216, 214),
    'deadmeridian:chemical_flasks': (120, 220, 90), 'deadmeridian:biohazard_sign': (226, 190, 30), 'deadmeridian:radiation_sign': (226, 190, 30), 'deadmeridian:keycard_reader': (48, 50, 54),
    'deadmeridian:chalkboard': (38, 56, 46), 'deadmeridian:corpse_scientist': (226, 228, 224), 'deadmeridian:corpse_hazmat': (206, 172, 38), 'deadmeridian:corpse_soldier': (96, 106, 66),
    'deadmeridian:corpse_soldier_sitting': (96, 106, 66), 'deadmeridian:corpse_doctor': (230, 230, 224), 'deadmeridian:corpse_slumped_doctor': (88, 148, 112),
    'deadmeridian:corpse_legless': (110, 90, 70), 'deadmeridian:corpse_torso': (120, 60, 50), 'deadmeridian:corpse_axe': (90, 70, 60), 'deadmeridian:body_bag': (30, 30, 32),
    'deadmeridian:blood_writing_help': (110, 12, 10), 'deadmeridian:blood_writing_evacuated': (110, 12, 10), 'deadmeridian:blood_writing_no_way_out': (110, 12, 10),
    'deadmeridian:blood_writing_run': (110, 12, 10), 'deadmeridian:wooden_chair': (150, 110, 70), 'deadmeridian:metal_chair': (60, 78, 104), 'deadmeridian:stool': (150, 110, 70),
    'deadmeridian:wooden_bench': (156, 112, 70), 'deadmeridian:metal_bench': (92, 100, 104), 'deadmeridian:metal_table': (170, 174, 178), 'deadmeridian:wooden_table': (160, 118, 76),
    'deadmeridian:armchair': (112, 62, 38), 'deadmeridian:office_chair': (44, 46, 52), 'deadmeridian:lcd_tv': (26, 26, 28), 'deadmeridian:cash_register': (58, 60, 64),
    'deadmeridian:wheelchair': (60, 60, 64), 'deadmeridian:dead_cow': (90, 70, 50), 'deadmeridian:dead_fox': (200, 110, 40), 'deadmeridian:dead_chicken': (230, 230, 220),
    'deadmeridian:dead_sheep': (220, 220, 210), 'deadmeridian:dead_pig': (230, 160, 150),
    'white_wool': (234, 236, 236), 'green_wool': (84, 109, 27), 'lime_wool': (112, 185, 25), 'brown_wool': (114, 71, 40), 'blue_wool': (53, 57, 157),
    'orange_concrete': (224, 97, 0), 'green_concrete': (73, 91, 36), 'lime_concrete': (94, 168, 24), 'blue_concrete': (44, 46, 143), 'brown_concrete': (96, 59, 31),
    'cyan_concrete': (21, 119, 136), 'purple_concrete': (100, 31, 156), 'light_blue_concrete': (35, 137, 198), 'oak_planks': (162, 130, 78), 'birch_planks': (192, 175, 121),
    'oak_fence': (162, 130, 78), 'spruce_fence': (114, 84, 48), 'oak_slab': (162, 130, 78), 'oak_stairs': (162, 130, 78), 'bookshelf': (117, 94, 60),
    'iron_bars': (140, 140, 140), 'polished_andesite_slab': (132, 134, 133), 'stone_brick_wall': (122, 121, 122), 'andesite_wall': (136, 136, 136),
    'cobblestone_wall': (128, 127, 128), 'mud_bricks': (137, 104, 79), 'bricks': (150, 97, 83), 'brick_slab': (150, 97, 83), 'brick_stairs': (150, 97, 83),
    'deepslate_tiles': (54, 54, 55), 'polished_deepslate': (72, 72, 73), 'deepslate_tile_slab': (54, 54, 55), 'deepslate_bricks': (70, 70, 71),
    'cracked_deepslate_tiles': (52, 52, 52), 'tuff_bricks': (98, 104, 96), 'polished_tuff': (98, 104, 96), 'calcite': (223, 224, 220),
    'quartz_block': (235, 229, 222), 'quartz_pillar': (235, 229, 222), 'smooth_quartz_stairs': (235, 229, 222), 'white_concrete_powder': (225, 227, 227),
    'redstone_lamp': (95, 55, 30), 'lightning_rod': (200, 120, 90), 'end_rod': (240, 230, 220), 'ladder': (150, 120, 70), 'scaffolding': (170, 140, 90),
    'red_wool': (160, 39, 34), 'black_wool': (21, 21, 26), 'gray_wool': (62, 68, 71), 'light_gray_wool': (142, 142, 135), 'yellow_wool': (248, 197, 39),
    'oak_door': (140, 110, 60), 'spruce_door': (106, 80, 48), 'iron_trapdoor': (200, 200, 200), 'oak_trapdoor': (140, 110, 60), 'white_banner': (230, 230, 230),
    'red_banner': (160, 39, 34), 'stone': (125, 125, 125), 'deepslate': (80, 80, 82), 'oak_log': (110, 85, 50), 'spruce_log': (60, 45, 30),
    'note_block': (100, 70, 50), 'crafting_table': (130, 100, 60), 'anvil': (70, 70, 72), 'grindstone': (140, 140, 140), 'heavy_weighted_pressure_plate': (200, 200, 200),
    'stone_pressure_plate': (125, 125, 125), 'piston': (150, 140, 120), 'tinted_glass': (40, 36, 44), 'water_cauldron': (60, 80, 140), 'bell': (220, 180, 60),
    'green_carpet': (84, 109, 27), 'gray_carpet': (62, 68, 71), 'black_carpet': (21, 21, 26), 'blue_carpet': (53, 57, 157), 'cyan_carpet': (21, 137, 145),
    'iron_chain': (60, 65, 75), 'rail': (140, 120, 100), 'pointed_dripstone': (130, 100, 80), 'dripstone_block': (130, 100, 80), 'sculk_vein': (20, 40, 50),
    'mossy_stone_brick_slab': (115, 121, 105), 'mossy_stone_brick_stairs': (115, 121, 105), 'stone_brick_stairs': (122, 121, 122), 'cobweb': (220, 220, 220),
    'glowstone': (220, 180, 100), 'shroomlight': (240, 150, 70), 'ochre_froglight': (240, 230, 160), 'pearlescent_froglight': (230, 210, 220), 'verdant_froglight': (200, 230, 180),
    'cut_copper': (190, 110, 80), 'exposed_cut_copper': (160, 125, 105), 'weathered_cut_copper': (110, 150, 115), 'oxidized_cut_copper': (80, 160, 130),
    'waxed_oxidized_cut_copper': (80, 160, 130), 'copper_grate': (190, 110, 80), 'oxidized_copper_grate': (80, 160, 130), 'waxed_oxidized_copper_grate': (80, 160, 130),
    'waxed_copper_door': (190, 110, 80), 'waxed_exposed_copper_door': (160, 125, 105), 'waxed_weathered_copper_door': (110, 150, 115),
    'waxed_oxidized_copper_door': (80, 160, 130), 'deadmeridian:keycard_reader_on': (48, 50, 54),
    'hopper': (70, 70, 72), 'lectern': (150, 115, 70), 'cartography_table': (110, 90, 70), 'loom': (150, 120, 90), 'barrel': (110, 80, 45),
    'deadmeridian:street_lamp': (58, 62, 60), 'deadmeridian:traffic_light': (40, 42, 40), 'deadmeridian:stop_sign': (176, 28, 26), 'deadmeridian:statue': (104, 120, 90),
    'deadmeridian:bus_stop': (80, 104, 108), 'deadmeridian:dumpster': (40, 84, 52), 'deadmeridian:road_sign_downtown': (24, 98, 56), 'deadmeridian:fire_hydrant': (168, 34, 28),
    'deadmeridian:trash_bin': (44, 70, 52), 'deadmeridian:newspaper_box': (36, 78, 140), 'deadmeridian:shopping_cart': (176, 180, 184), 'deadmeridian:mailbox': (46, 60, 120),
    'deadmeridian:filing_cabinet': (120, 124, 120), 'deadmeridian:ac_unit': (178, 180, 172), 'deadmeridian:vending_machine': (172, 34, 30), 'deadmeridian:store_shelf': (150, 154, 158),
    'deadmeridian:sign_pharmacy': (34, 120, 64), 'deadmeridian:sign_market': (168, 40, 34), 'deadmeridian:sign_diner': (40, 60, 120), 'deadmeridian:sign_hardware': (196, 104, 26),
    'deadmeridian:sign_cafe': (98, 66, 44), 'deadmeridian:sign_police': (24, 54, 120), 'deadmeridian:sign_hotel': (126, 28, 40), 'deadmeridian:sign_bank': (26, 34, 66),
    'deadmeridian:sign_laundry': (60, 140, 170), 'deadmeridian:sign_liquor': (92, 40, 110), 'deadmeridian:banner_biohazard': (150, 26, 24),
    'deadmeridian:banner_quarantine': (214, 176, 32), 'deadmeridian:poster_helcar': (30, 26, 40), 'deadmeridian:poster_evacuate': (196, 34, 30),
    'deadmeridian:poster_cola': (226, 38, 42), 'deadmeridian:poster_insurance': (34, 70, 120),
    'azure_bluet': (200, 210, 230), 'oxeye_daisy': (230, 230, 210), 'black_terracotta': (37, 22, 16), 'blackstone': (42, 36, 40),
    'blue_bed': (53, 57, 157), 'campfire': (110, 80, 50), 'chiseled_stone_bricks': (120, 118, 120), 'coal_block': (16, 16, 18),
    'cobbled_deepslate': (77, 77, 80), 'cobbled_deepslate_slab': (77, 77, 80), 'cyan_terracotta': (86, 91, 91), 'dark_oak_leaves': (50, 74, 30),
    'polished_deepslate_slab': (72, 72, 73), 'polished_diorite': (192, 193, 194), 'potted_bamboo': (90, 140, 40), 'potted_oak_sapling': (80, 120, 50),
    'red_sandstone_slab': (186, 99, 29), 'stone_slab': (125, 125, 125), 'tuff_slab': (108, 109, 102), 'water': (50, 90, 190),
    'light_blue_wool': (58, 175, 217), 'orange_wool': (240, 118, 19), 'light_blue_terracotta': (113, 108, 137), 'brown_terracotta': (77, 51, 35),
    'dark_oak_planks': (66, 43, 20), 'dark_oak_slab': (66, 43, 20), 'stone_brick_slab': (122, 121, 122), 'black_wool': (21, 21, 26),
    'lily_pad': (32, 128, 48), 'dirt_path': (148, 122, 66), 'sand': (219, 207, 163), 'hay_block': (166, 136, 38), 'melon': (114, 146, 30),
    'pumpkin': (198, 118, 24), 'blue_concrete': (44, 46, 143), 'blue_terracotta': (74, 59, 91), 'lantern': (200, 160, 80),
    'deepslate_tile_stairs': (54, 54, 58), 'purple_stained_glass_pane': (127, 63, 178), 'red_stained_glass_pane': (153, 51, 51),
    'yellow_stained_glass_pane': (229, 229, 51), 'blue_stained_glass_pane': (51, 76, 178), 'candle': (230, 220, 190), 'bell': (220, 180, 60),
    'cobblestone_wall': (128, 127, 128), 'mossy_cobblestone_wall': (110, 118, 94), 'stone_button': (125, 125, 125), 'sandstone': (216, 203, 155),
})
for _v, _c in (('sedan', (52, 84, 140)), ('police', (230, 230, 230)), ('taxi', (222, 178, 30)), ('hatchback', (70, 118, 72)), ('suv', (34, 36, 40)),
               ('offroad', (168, 150, 110)), ('ambulance', (232, 232, 226)), ('truck_cab', (150, 36, 30)), ('school_bus', (226, 166, 24)),
               ('city_bus', (226, 226, 220)), ('prison_bus', (214, 214, 208)), ('military', (84, 92, 58)), ('helicopter', (70, 80, 56)), ('garbage', (196, 192, 180)), ('wheel', (214, 166, 34))):
    for _n in ('sedan_blue', 'sedan_burnt', 'sedan_crashed', 'police_car', 'taxi', 'hatchback_stripped', 'hatchback_overgrown', 'suv_black', 'suv_black_burnt',
               'offroad_tan', 'offroad_flipped', 'ambulance', 'truck_cab', 'school_bus', 'school_bus_burnt', 'city_bus', 'city_bus_wrecked', 'prison_bus',
               'military_truck', 'military_jeep', 'helicopter_wreck', 'garbage_truck', 'wheel_loader'):
        if _n.startswith(_v):
            COLORS['deadmeridian:' + _n] = (60, 50, 44) if 'burnt' in _n else _c
PLANTS = {'short_grass', 'fern', 'dandelion', 'poppy', 'dead_bush', 'oak_sapling', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'white_carpet',
          'light_gray_carpet', 'brown_carpet', 'red_carpet', 'green_carpet', 'gray_carpet', 'black_carpet', 'blue_carpet', 'cyan_carpet', 'tall_grass'}
CEILING = {'deadmeridian:ceiling_lamp', 'deadmeridian:flickering_lamp', 'hanging_roots'}
WALL_MOUNT = {'deadmeridian:blood_splatter', 'deadmeridian:security_camera', 'deadmeridian:tally_marks', 'deadmeridian:biohazard_sign', 'deadmeridian:radiation_sign', 'deadmeridian:keycard_reader', 'deadmeridian:chalkboard',
              'deadmeridian:blood_writing_help', 'deadmeridian:blood_writing_stay_away', 'deadmeridian:blood_writing_infected', 'deadmeridian:blood_writing_do_not_open',
              'deadmeridian:blood_writing_evacuated', 'deadmeridian:blood_writing_no_way_out', 'deadmeridian:blood_writing_run', 'ladder'}
CORPSE_LYING = ['corpse_patient', 'corpse_doctor', 'corpse_bitten', 'corpse_axe', 'corpse_legless', 'corpse_torso', 'corpse_skeleton', 'body_bag']
VEHICLE_SIZES = {'sedan_blue': (2, 2, 3), 'sedan_burnt': (2, 2, 3), 'sedan_crashed': (2, 2, 3), 'police_car': (2, 2, 3), 'taxi': (2, 2, 3),
                 'hatchback_stripped': (2, 2, 3), 'hatchback_overgrown': (2, 2, 3), 'suv_black': (2, 2, 4), 'suv_black_burnt': (2, 2, 4),
                 'offroad_tan': (2, 2, 4), 'offroad_flipped': (2, 2, 4), 'ambulance': (2, 3, 5), 'truck_cab': (3, 3, 4), 'school_bus': (3, 3, 10),
                 'school_bus_burnt': (3, 3, 10), 'city_bus': (3, 3, 10), 'city_bus_wrecked': (3, 3, 10), 'prison_bus': (3, 3, 10),
                 'military_truck': (3, 3, 7), 'military_jeep': (2, 2, 4), 'helicopter_wreck': (3, 3, 8), 'garbage_truck': (3, 3, 7), 'wheel_loader': (3, 3, 6)}


def paired():
    out = {}
    folder = os.path.join(DATA, '../../assets/deadmeridian/blockstates')
    for f in os.listdir(folder):
        keys = next(iter(json.load(open(os.path.join(folder, f))).get('variants', {'': 0})))
        if f == 'copper_door.json':
            continue
        if 'half=' in keys:
            out[f[:-5]] = 'half'
        elif 'part=head' in keys or 'part=foot' in keys:
            out[f[:-5]] = 'part'
    return out


PAIRED = paired()
SITTING = {'corpse_sitting', 'corpse_slumped_doctor', 'corpse_inmate', 'corpse_hazmat', 'corpse_soldier_sitting'}
LYING = {'bathtub', 'corpse_patient', 'corpse_doctor', 'corpse_legless', 'corpse_torso', 'corpse_axe', 'body_bag', 'corpse_skeleton', 'corpse_rubble', 'corpse_rebar',
         'corpse_bitten', 'corpse_guard', 'corpse_scientist', 'corpse_soldier', 'corpse_irradiated', 'dead_pig', 'dead_pig_torn', 'dead_fox', 'dead_fox_torn'}
BIG = {'dead_cow', 'dead_cow_torn', 'dead_sheep', 'dead_sheep_torn'}
WRITINGS = {'blood_writing_help', 'blood_writing_stay_away', 'blood_writing_infected', 'blood_writing_do_not_open', 'blood_writing_evacuated',
            'blood_writing_no_way_out', 'blood_writing_run', 'chalkboard'}
MOUNTED = WRITINGS | set(FUEL) | set(PANELS) | set(FAIR_PANELS) | set(QUAR_PANELS)
WALL_MOUNT |= {'deadmeridian:' + name for name in PANELS + list(FUEL)}
WALL_MOUNT |= {'deadmeridian:' + name for name in FAIR_PANELS + QUAR_PANELS + ['mask_wall', 'bulb_string', 'bulb_string_dead', 'bunting', 'claw_marks']}
WALL_MOUNT |= {'deadmeridian:' + name for name in HATCH_WALL + HATCH_SIGNS}
WALL_MOUNT |= {'deadmeridian:' + name for name in BLACK_WALL}
WALL_MOUNT |= {'deadmeridian:' + name for name in ('emergency_lamp', 'wall_light', 'level_sign_1', 'level_sign_2', 'level_sign_3', 'industrial_fan', 'hazard_sign')}
WRITING_CELLS = [(0, 0, 0), (-1, 0, 0), (1, 0, 0), (0, 1, 0), (-1, 1, 0), (1, 1, 0)]
HOOP_CELLS = [(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0), (-1, 2, -1), (0, 2, -1), (1, 2, -1), (-1, 3, -1), (0, 3, -1), (1, 3, -1)]
MISSILE_CELLS = [(0, 0, 0)] + [(dx, dy, dz) for dy in range(15) for dz in (-1, 0, 1) for dx in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]
LEFT_OF = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
RIGHT_OF = {v: k for k, v in LEFT_OF.items()}
COPPER_DOORS = ['waxed_copper_door', 'waxed_exposed_copper_door', 'waxed_weathered_copper_door', 'waxed_oxidized_copper_door']
GRAVITY = {'gravel': 'cobblestone', 'sand': 'sandstone', 'red_sand': 'red_sandstone'}
GROUND = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'farmland', 'mud', 'mycelium'}
SOIL_PLANTS = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'oak_sapling', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'sweet_berry_bush'}
SOFT = {None, 'air', 'cave_air', 'short_grass', 'fern', 'dead_bush', 'cobweb', 'moss_carpet', 'tall_grass', 'vine'}


def footprint(short):
    if short in SITTING:
        return [(0, 0, 0), (0, 1, 0)]
    if short in LYING:
        return [(0, 0, 0), (0, 0, -1)]
    if short in BIG:
        return [(0, 0, 0), (1, 0, 0), (0, 0, -1)]
    if short in WRITINGS:
        return WRITING_CELLS
    if short == 'basketball_hoop':
        return HOOP_CELLS
    if short == 'missile':
        return MISSILE_CELLS
    return CITY.get(short) or FAIR.get(short) or QUAR.get(short) or HATCH.get(short) or BLACK.get(short) or FUEL.get(short)


def turn(facing, dx, dz):
    return {'north': (dx, dz), 'east': (-dz, dx), 'south': (-dx, -dz), 'west': (dz, -dx)}[facing]


def full(name):
    if name in (None, 'air', 'cave_air', 'jigsaw', 'structure_void'):
        return False
    if name.startswith('deadmeridian:container_') or name == 'deadmeridian:prefab_panel' or name[13:] in shapes.FULL_PLATING:
        return True
    if ':' in name and not name.startswith('minecraft:'):
        return False
    short = name.split(':')[-1]
    if short in PLANTS or short in ('glass_pane', 'iron_bars', 'vine', 'cobweb', 'chain', 'ladder', 'lever', 'lantern', 'end_rod', 'lightning_rod'):
        return False
    if short.endswith('glass_pane') or short.endswith('_fence') or short.endswith('_wall') or short.endswith('_banner'):
        return False
    return not any(short.endswith(k) or short == k for k in NOT_FULL)


class B(Struct):
    def __init__(self, sx, sy, sz, seed):
        super().__init__(sx, sy, sz, seed=seed)
        self.R = random.Random(seed)
        self.keep = set()
        self.seed = seed

    def mod(self, name, x, y, z, facing='north', **props):
        if name in ('wooden_table', 'metal_table'):
            self.set(x, y, z, 'deadmeridian:' + name, north='false', south='false', east='false', west='false')
            return
        self.set(x, y, z, 'deadmeridian:' + name, facing=facing, **props)

    def connect_tables(self):
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name in ('deadmeridian:wooden_table', 'deadmeridian:metal_table'):
                new = {d: 'true' if self.get(x + dx, y, z + dz) == name else 'false' for d, (dx, dz) in STEP.items()}
                self.blocks[(x, y, z)] = (name, new)

    def connect_sofas(self):
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name != 'deadmeridian:sofa':
                continue
            f = props.get('facing', 'north')
            new = dict(props)
            for side, turn_to in (('left', LEFT_OF), ('right', RIGHT_OF)):
                dx, dz = STEP[turn_to[f]]
                other = self.blocks.get((x + dx, y, z + dz))
                new[side] = 'true' if other and other[0] == name and other[1].get('facing') == f else 'false'
            self.blocks[(x, y, z)] = (name, new)

    def save(self, path, finish=True):
        if finish:
            self.finish()
        return Struct.save(self, path)

    def pair(self):
        free = lambda q: self.blocks.get(q, ('air', {}))[0] == 'air' and q[1] < self.size[1]
        for pos, (name, props) in sorted(self.blocks.items()):
            kind = PAIRED.get(name.replace('deadmeridian:', '')) if name.startswith('deadmeridian:') else None
            if kind is None or self.get(*pos) != name:
                continue
            x, y, z = pos
            if kind == 'half':
                half = props.get('half', 'lower')
                mate = (x, y + 1, z) if half == 'lower' else (x, y - 1, z)
                if self.get(*mate) == name and self.blocks[mate][1].get('half') not in (None, half):
                    continue
                if half == 'lower' and free(mate):
                    self.blocks[pos] = (name, dict(props, half='lower'))
                    self.blocks[mate] = (name, dict(props, half='upper'))
                else:
                    self.set(x, y, z, 'air')
                continue
            part, f = props.get('part', 'foot'), props.get('facing', 'north')
            for d in [f] + [o for o in HORIZ if o != f]:
                dx, dz = STEP[d]
                mate = (x + dx, y, z + dz) if part == 'foot' else (x - dx, y, z - dz)
                whole = self.get(*mate) == name and self.blocks[mate][1].get('facing') == d and self.blocks[mate][1].get('part') not in (None, part)
                if whole and d == f:
                    break
                if part == 'foot' and free(mate) and full(self.get(mate[0], y - 1, mate[2])):
                    self.blocks[pos] = (name, dict(props, facing=d, part='foot'))
                    self.blocks[mate] = (name, dict(props, facing=d, part='head'))
                    break
            else:
                self.set(x, y, z, 'air')

    def finish(self, verbose=True):
        self.pair()
        self.connect_tables()
        self.connect_sofas()
        settled = self.settle()
        doors = self.fix_doors()
        moved = self.fix_wall_mounts()
        kept, dropped = self.expand_multi()
        turned = self.orient_barbed()
        self.face_monitors()
        decor.orient(self.blocks)
        self.connect_fences()
        if verbose:
            print('finish: wall mounts fixed %d/removed %d, multi kept %d dropped %d, barbed wire turned %d, loose blocks %d, doors %s'
                  % (moved[0], moved[1], kept, dropped, turned, settled, doors))

    def settle(self):
        changed = 0
        for (x, y, z), (name, props) in sorted(self.blocks.items()):
            below = self.short(x, y - 1, z)
            if name in GRAVITY or name.endswith('concrete_powder'):
                if y > 0 and not full(self.get(x, y - 1, z)):
                    self.set(x, y, z, GRAVITY.get(name) or name.replace('_powder', ''))
                    changed += 1
            elif name in SOIL_PLANTS and below not in GROUND:
                self.set(x, y, z, 'air')
                changed += 1
            elif name in ('brown_mushroom', 'red_mushroom') and below not in ('podzol', 'mycelium'):
                self.set(x, y, z, 'air' if below not in GROUND else 'fern')
                changed += 1
            elif name in ('wheat', 'carrots', 'potatoes', 'beetroots') and below != 'farmland':
                self.set(x, y, z, 'air')
                changed += 1
        return changed

    def reader_near(self, x, y, z):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(0, 3):
                    if self.get(x + dx, y + dy, z + dz) == 'deadmeridian:keycard_reader':
                        return True
        return False

    def door_open_side(self, x, y, z, dx, dz):
        for dy in (0, 1):
            name = self.get(x + dx, y + dy, z + dz)
            if full(name) or (name and name.endswith('_door')):
                return False
        return True

    def fix_doors(self):
        kept = closed = 0
        for (x, y, z), (name, props) in sorted(self.blocks.items()):
            if not name.endswith('_door') or props.get('half') != 'lower' or not (name == 'iron_door' or name.startswith('waxed_')):
                continue
            want = 'iron_door' if self.reader_near(x, y, z) else (name if name != 'iron_door' else COPPER_DOORS[(x * 7 + z * 13 + y) % 4])
            if want == 'iron_door':
                kept += 1
            dx, dz = STEP[props.get('facing', 'north')]
            if not (self.door_open_side(x, y, z, dx, dz) and self.door_open_side(x, y, z, -dx, dz * -1)):
                side = [self.get(x + sx, y, z + sz) for sx, sz in ((dz, dx), (-dz, -dx))]
                wall = next((n for n in side if full(n)), 'stone_bricks')
                self.set(x, y, z, wall)
                self.set(x, y + 1, z, wall)
                closed += 1
                continue
            for dy in (0, 1):
                n, pr = self.blocks.get((x, y + dy, z), (None, {}))
                if n and n.endswith('_door'):
                    self.blocks[(x, y + dy, z)] = (want, pr)
        for pos, data in self.nbt.items():
            final = data.get('final_state', '') if isinstance(data, dict) else ''
            if 'iron_door' in final and not self.reader_near(*pos):
                data['final_state'] = final.replace('iron_door', COPPER_DOORS[(pos[0] * 7 + pos[2] * 13 + pos[1]) % 4])
        return '%d iron/%d closed' % (kept, closed)

    def short(self, x, y, z):
        name = self.get(x, y, z)
        return name.split(':')[-1] if name else None

    def fix_wall_mounts(self):
        turned = removed = 0
        for (x, y, z), (name, props) in sorted(self.blocks.items()):
            if name not in WALL_MOUNT or name == 'ladder' or name.split(':')[-1] in MOUNTED:
                continue
            f = props.get('facing', 'north')
            dx, dz = STEP[OPP[f]]
            if full(self.get(x + dx, y, z + dz)):
                continue
            for g in HORIZ:
                gx, gz = STEP[OPP[g]]
                if full(self.get(x + gx, y, z + gz)):
                    self.blocks[(x, y, z)] = (name, dict(props, facing=g))
                    turned += 1
                    break
            else:
                self.set(x, y, z, 'air')
                removed += 1
        return turned, removed

    def cells(self, x, y, z, facing, cells):
        out = []
        for dx, dy, dz in cells:
            ox, oz = turn(facing, dx, dz)
            out.append((x + ox, y + dy, z + oz))
        return out

    def multi_fits(self, short, x, y, z, facing, claimed, origin):
        cells = self.cells(x, y, z, facing, footprint(short))
        sx, sy, sz = self.size
        for i, (cx, cy, cz) in enumerate(cells):
            if not (0 <= cx < sx and 0 <= cy < sy and 0 <= cz < sz) or (cx, cy, cz) in claimed:
                return None
            if (cx, cy, cz) != origin and self.get(cx, cy, cz) not in SOFT:
                return None
            if short in MOUNTED:
                bx, bz = STEP[OPP[facing]]
                if not full(self.get(cx + bx, cy, cz + bz)):
                    return None
            elif short not in FAIR_HANGING and footprint(short)[i][1] == 0 and self.get(cx, cy - 1, cz) in SOFT:
                return None
        return cells

    def expand_multi(self):
        origins = []
        for (x, y, z), (name, props) in sorted(self.blocks.items()):
            short = name.split(':')[-1]
            if not name.startswith('deadmeridian:') or footprint(short) is None:
                continue
            if props.get('part', '0') != '0' or props.get('half') == 'upper':
                self.set(x, y, z, 'air')
                continue
            origins.append((x, y, z, name, props.get('facing', 'north')))
        for x, y, z, name, facing in origins:
            self.set(x, y, z, 'air')

        def rank(o):
            short = o[3].split(':')[-1]
            return (0 if short == 'basketball_hoop' else 2 if short in MOUNTED else 1, o[:3])
        origins.sort(key=rank)
        claimed = set()
        kept = dropped = 0
        for x, y, z, name, facing in origins:
            short = name.split(':')[-1]
            options = []
            if short in MOUNTED:
                lx, lz = turn(facing, 1, 0)
                for dy in (0, -1, 1):
                    for k in (0, 1, -1, 2, -2):
                        options.append((x + lx * k, y + dy, z + lz * k, facing))
                options += [(x, y, z, g) for g in HORIZ if g != facing]
            else:
                options = [(x, y, z, facing)] + [(x, y, z, g) for g in HORIZ if g != facing]
            for ox, oy, oz, f in options:
                cells = self.multi_fits(short, ox, oy, oz, f, claimed, (x, y, z))
                if cells:
                    for i, c in enumerate(cells):
                        self.set(*c, name, facing=f, part=i)
                        claimed.add(c)
                    kept += 1
                    break
            else:
                dropped += 1
        return kept, dropped

    def orient_barbed(self):
        turned = 0
        rails = ('_wall', '_fence', 'iron_bars', 'glass_pane', 'barbed_wire', 'sandbag', 'concrete_barrier')
        for (x, y, z), (name, props) in sorted(self.blocks.items()):
            if name != 'deadmeridian:barbed_wire':
                continue

            def line(px, pz):
                score = 0
                for k in (1, 2, -1, -2):
                    w = 2 if abs(k) == 1 else 1
                    if self.short(x + px * k, y, z + pz * k) == 'barbed_wire':
                        score += 2 * w
                    below = self.short(x + px * k, y - 1, z + pz * k)
                    if below is not None and (full(self.get(x + px * k, y - 1, z + pz * k)) or below.endswith(rails)):
                        score += w
                    beside = self.short(x + pz * k, y - 1, z + px * k)
                    if beside is not None and full(self.get(x + pz * k, y - 1, z + px * k)):
                        score -= w
                return score
            along_x, along_z = line(1, 0), line(0, 1)
            if along_x == along_z:
                continue
            want = ('north', 'south') if along_x > along_z else ('east', 'west')
            f = props.get('facing', 'north')
            if f not in want:
                self.blocks[(x, y, z)] = (name, dict(props, facing=want[0] if self.R.random() < 0.5 else want[1]))
                turned += 1
        return turned

    def face_monitors(self):
        seats = ('office_chair', 'metal_chair', 'wooden_chair', 'stool', 'armchair', 'sofa', 'metal_bench', 'wooden_bench')
        turned = 0
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name not in ('deadmeridian:computer_monitor', 'deadmeridian:lcd_tv', 'deadmeridian:broken_lcd_tv', 'deadmeridian:control_panel'):
                continue
            best = None
            for d, (dx, dz) in STEP.items():
                for dist in (1, 2):
                    for dy in (0, -1):
                        if self.short(x + dx * dist, y + dy, z + dz * dist) in seats:
                            if best is None or dist < best[1]:
                                best = (d, dist)
            if best and props.get('facing') != best[0]:
                self.blocks[(x, y, z)] = (name, dict(props, facing=best[0]))
                turned += 1
        return turned

    def connect_fences(self):
        return shapes.resolve(self.blocks)

    def tall(self, name, x, y, z, facing='north'):
        self.mod(name, x, y, z, facing, half='lower')
        self.mod(name, x, y + 1, z, facing, half='upper')

    def cot(self, name, x, y, z, facing):
        dx, dz = STEP[facing]
        self.mod(name, x, y, z, facing, part='foot')
        self.mod(name, x + dx, y, z + dz, facing, part='head')

    def vehicle(self, name, x, y, z, facing):
        W, H, L = VEHICLE_SIZES[name]
        cells = []
        for k in range(L):
            for j in range(H):
                for i in range(W):
                    dx, dz = i - (W - 1) // 2, k
                    ox, oz = {'north': (dx, dz), 'east': (-dz, dx), 'south': (-dx, -dz), 'west': (dz, -dx)}[facing]
                    cells.append((x + ox, y + j, z + oz, i + W * (j + H * k)))
        for cx, cy, cz, part in cells:
            self.mod(name, cx, cy, cz, facing, part=part)
            self.keep.add((cx, cy, cz))
        return cells

    def chest(self, x, y, z, facing, loot):
        self.set(x, y, z, 'chest', facing=facing, type='single', waterlogged='false')
        self.nbt[(x, y, z)] = {'id': 'minecraft:chest', 'LootTable': loot}
        self.keep.add((x, y, z))

    def door(self, x, y, z, facing, open_=False, block='iron_door', hinge='left'):
        for h, dy in (('lower', 0), ('upper', 1)):
            self.set(x, y + dy, z, block, facing=facing, half=h, hinge=hinge, open='true' if open_ else 'false', powered='false')
            self.keep.add((x, y + dy, z))

    def lamp(self, x, y, z, flicker=None):
        flick = self.R.random() < 0.5 if flicker is None else flicker
        if flick:
            self.mod('flickering_lamp', x, y, z, self.R.choice(['north', 'east']), lit='true')
        else:
            self.mod('ceiling_lamp', x, y, z, self.R.choice(['north', 'east']))

    def stairs(self, x, y, z, facing, block='stone_brick_stairs', half='bottom'):
        self.set(x, y, z, block, facing=facing, half=half, shape='straight', waterlogged='false')

    def slab(self, x, y, z, block, kind='bottom'):
        self.set(x, y, z, block, type=kind, waterlogged='false')

    def fill(self, x0, y0, z0, x1, y1, z1, name, **props):
        Struct.fill(self, x0, y0, z0, x1, y1, z1, name, **props)

    def walls(self, x0, z0, x1, z1, y0, y1, block, **props):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                self.set(x, y, z0, block, **props)
                self.set(x, y, z1, block, **props)
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                self.set(x0, y, z, block, **props)
                self.set(x1, y, z, block, **props)

    def carve(self, x0, y0, z0, x1, y1, z1):
        self.fill(x0, y0, z0, x1, y1, z1, 'air')

    def wall_writing(self, key, x, y, z, facing):
        self.mod('blood_writing_' + key if key != 'chalkboard' else 'chalkboard', x, y, z, facing)

    def blood(self, x, y, z, kind=None):
        kind = kind or self.R.choice(['blood_pool', 'blood_pool', 'blood_splatter'])
        if kind == 'blood_splatter':
            walls = [d for d in HORIZ if full(self.get(x + STEP[OPP[d]][0], y, z + STEP[OPP[d]][1]))]
            if not walls:
                kind = 'blood_pool'
            else:
                self.mod(kind, x, y, z, self.R.choice(walls))
                return
        self.mod(kind, x, y, z, self.R.choice(HORIZ))

    def floor_free(self, x, y, z):
        return self.get(x, y, z) in (None, 'air') and full(self.get(x, y - 1, z))

    def scatter(self, x0, z0, x1, z1, y, items, count, tries=60):
        placed = 0
        for _ in range(tries):
            if placed >= count:
                break
            x, z = self.R.randint(x0, x1), self.R.randint(z0, z1)
            if self.floor_free(x, y, z) and (x, y, z) not in self.keep:
                name = self.R.choice(items)
                self.mod(name, x, y, z, self.R.choice(HORIZ))
                self.keep.add((x, y, z))
                placed += 1
        return placed

    def ground(self, fn):
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                block = fn(x, z)
                self.set(x, 0, z, block, **({'snowy': 'false'} if block == 'grass_block' else {}))

    def fill_air(self, top=None):
        top = top or self.size[1]
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                for y in range(1, top):
                    if self.get(x, y, z) is None:
                        self.set(x, y, z, 'air')

    def grow(self, chance=0.35, rich=False):
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name != 'air' or (x, y, z) in self.keep:
                continue
            below = self.get(x, y - 1, z)
            r = self.R.random()
            if below in ('grass_block', 'moss_block') and r < chance:
                self.set(x, y, z, self.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'dandelion' if rich else 'short_grass', 'poppy' if rich else 'fern']))
            elif below == 'coarse_dirt' and r < 0.12:
                self.set(x, y, z, self.R.choice(['short_grass', 'dead_bush']))

    def weather(self, glass=0.5, crack=0.06, floor_moss=0.08, cobweb=0.04, vine=0.03, walls=('light_gray_concrete', 'white_concrete', 'gray_concrete', 'stone_bricks', 'bricks')):
        R = self.R
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if (x, y, z) in self.keep:
                continue
            r = R.random()
            if name in ('glass_pane', 'glass', 'white_stained_glass_pane', 'light_blue_stained_glass_pane', 'gray_stained_glass_pane') and r < glass:
                self.set(x, y, z, 'air')
            elif name in walls and r < crack:
                self.set(x, y, z, {'stone_bricks': 'cracked_stone_bricks', 'bricks': 'mud_bricks'}.get(name, R.choice(['light_gray_concrete', 'andesite', 'tuff', 'mossy_cobblestone'])))
            elif name in ('stone_bricks',) and r < 0.25:
                self.set(x, y, z, 'mossy_stone_bricks')
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name != 'air' or (x, y, z) in self.keep:
                continue
            below = self.get(x, y - 1, z)
            above = self.get(x, y + 1, z)
            r = R.random()
            if full(below) and below not in ('grass_block', 'moss_block') and r < floor_moss and y > 0:
                self.set(x, y, z, R.choice(['moss_carpet', 'moss_carpet', 'gray_carpet' if below.endswith('concrete') else 'moss_carpet']))
            elif full(above) and r < cobweb and y > 1:
                self.set(x, y, z, 'cobweb')
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name not in walls or R.random() > vine:
                continue
            for d, (dx, dz) in STEP.items():
                vx, vz = x + dx, z + dz
                if self.get(vx, y, vz) not in (None, 'air') or (vx, y, vz) in self.keep:
                    continue
                length = R.randint(2, 6)
                for i in range(length):
                    yy = y - i
                    if yy < 1 or self.get(vx, yy, vz) not in (None, 'air') or (vx, yy, vz) in self.keep:
                        break
                    self.set(vx, yy, vz, 'vine', **{f: 'true' if f == OPP[d] else 'false' for f in ('north', 'south', 'east', 'west', 'up')})
                break

    def hole(self, x0, z0, x1, z1, y, debris=True, floor_below=None):
        R = self.R
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) and z in (z0, z1) and R.random() < 0.6:
                    continue
                if (x, y, z) in self.keep:
                    continue
                self.set(x, y, z, 'air')
                if self.get(x, y + 1, z) in ('smooth_stone_slab', 'stone_brick_slab', 'polished_andesite_slab'):
                    self.set(x, y + 1, z, 'air')
                if debris and floor_below is not None and self.get(x, floor_below + 1, z) in (None, 'air') and (x, floor_below + 1, z) not in self.keep and R.random() < 0.55:
                    self.set(x, floor_below + 1, z, R.choice(['gravel', 'cobblestone', 'andesite', 'moss_block', 'light_gray_concrete', 'tuff']))

    def tree(self, x, z, h, y=0, leaves='oak_leaves', log='oak_log'):
        self.set(x, y, z, 'dirt')
        for i in range(1, h + 1):
            self.set(x, y + i, z, log, axis='y')
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in range(h - 1, h + 2):
                    if abs(dx) + abs(dz) + max(0, dy - h) * 2 <= 3 and self.get(x + dx, y + dy, z + dz) in (None, 'air') and self.R.random() > 0.15:
                        self.set(x + dx, y + dy, z + dz, leaves, persistent='true', distance='1', waterlogged='false')

    def supported(self, x, y, z, name, props):
        short = name.split(':')[-1]
        below = self.get(x, y - 1, z)
        if name in CEILING:
            return full(self.get(x, y + 1, z))
        if name in WALL_MOUNT:
            f = props.get('facing', 'north')
            dx, dz = STEP[OPP[f]]
            return full(self.get(x + dx, y, z + dz))
        if short == 'vine':
            above = self.blocks.get((x, y + 1, z))
            for d in ('north', 'south', 'east', 'west'):
                if props.get(d) == 'true':
                    dx, dz = STEP[d]
                    if full(self.get(x + dx, y, z + dz)) or self.get(x + dx, y, z + dz) == 'vine':
                        return True
                    if above and above[0] == 'vine' and above[1].get(d) == 'true':
                        return True
            return props.get('up') == 'true' and full(self.get(x, y + 1, z))
        if short in PLANTS:
            return full(below) or (short.endswith('carpet') and below not in (None, 'air') and below != 'vine')
        if short == 'cobweb':
            return any(self.get(x + dx, y + dy, z + dz) not in (None, 'air') for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
        if name.startswith('deadmeridian:'):
            if short in FAIR_HANGING:
                return props.get('part', '0') != '0' or self.get(x, y + FAIR_HANGING[short], z) not in (None, 'air')
            if short.startswith('container_') or short == 'prefab_panel' or short in shapes.FULL_PLATING or short in ('industrial_pipe', 'pipe_joint'):
                return True
            if props.get('half') == 'upper':
                return self.get(x, y - 1, z) == name
            if 'part' in props and short in VEHICLE_SIZES:
                return True
            return below not in (None, 'air', 'vine', 'cobweb') and short not in ('short_grass',)
        if short in ('chest', 'lantern', 'barrel', 'cauldron', 'brewing_stand', 'flower_pot', 'candle', 'lever', 'iron_door', 'oak_door', 'spruce_door', 'white_bed', 'red_bed', 'green_bed', 'lightning_rod', 'end_rod'):
            if short.endswith('door') and props.get('half') == 'upper':
                return self.get(x, y - 1, z) == name
            if short.endswith('_bed'):
                return below not in (None, 'air')
            return below not in (None, 'air', 'vine', 'cobweb')
        return True

    def validate(self, ground_y=0, anchors=None, verbose=True):
        removed = 0
        for _ in range(4):
            changed = 0
            for (x, y, z), (name, props) in list(self.blocks.items()):
                if name == 'air':
                    continue
                if not self.supported(x, y, z, name, props):
                    self.set(x, y, z, 'air')
                    changed += 1
            removed += changed
            if not changed:
                break
        solid = {p for p, (n, _) in self.blocks.items() if n not in ('air', 'cave_air')}
        seen = set()
        stack = [p for p in solid if p[1] == ground_y] + [p for p in (anchors or []) if p in solid]
        seen.update(stack)
        while stack:
            x, y, z = stack.pop()
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x + dx, y + dy, z + dz)
                if q in solid and q not in seen:
                    seen.add(q)
                    stack.append(q)
        floating = solid - seen
        for p in floating:
            self.set(*p, 'air')
        if verbose:
            print('validate: removed %d unsupported, %d floating' % (removed, len(floating)))
        return removed, len(floating)

    def preview(self, name, cut=None):
        os.makedirs(PREV, exist_ok=True)
        self.render(os.path.join(PREV, name + '_a.png'), yaw=-30, pitch=34, scale=12, size=(1500, 1100))
        self.render(os.path.join(PREV, name + '_b.png'), yaw=150, pitch=34, scale=12, size=(1500, 1100))
        if cut:
            for i, y in enumerate(cut):
                c = Struct(*self.size)
                c.blocks = {k: v for k, v in self.blocks.items() if k[1] <= y}
                c.render(os.path.join(PREV, '%s_cut%d.png' % (name, i)), yaw=-30, pitch=62, scale=12, size=(1500, 1100))


def write_single(name, path_name=None, struct=None):
    p = os.path.join(root(path_name or name), 'structure', (path_name or name) + '.nbt')
    n = struct.save(p)
    pool = {'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {
        'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:' + (path_name or name), 'processors': 'minecraft:empty', 'projection': 'rigid'}}]}
    pp = os.path.join(root(name), 'worldgen/template_pool', name, 'start.json')
    os.makedirs(os.path.dirname(pp), exist_ok=True)
    json.dump(pool, open(pp, 'w'), indent=2)
    return n


def worldgen(name, size, max_distance, slope, adaptation='beard_thin', margin=0, start=None):
    s = {'type': 'deadmeridian:flat_jigsaw', 'biomes': '#deadmeridian:has_structure/surface_ruins', 'step': 'surface_structures', 'spawn_overrides': {},
         'terrain_adaptation': adaptation, 'start_pool': 'deadmeridian:%s/start' % (start or name), 'size': size, 'max_distance_from_center': max_distance,
         'max_slope': slope, 'floor_offset': 1}
    if margin:
        s['surface_margin'] = margin
    p = os.path.join(root(start or name), 'worldgen/structure', name + '.json')
    json.dump(s, open(p, 'w'), indent=2)


def loot(name):
    p = os.path.join(root(name), 'loot_table/chests', name + '.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        json.dump({'type': 'minecraft:chest', 'pools': []}, open(p, 'w'), indent=2)
