DIRS = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPPOSITE = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
LEFT = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
RIGHT = {v: k for k, v in LEFT.items()}
FULL_MOD = ('container_', 'prefab_panel')
FULL_PLATING = {'steel_truss', 'striped_canvas_red', 'striped_canvas_teal', 'striped_canvas_purple', 'painted_planks_red', 'painted_planks_teal', 'painted_planks_yellow', 'painted_planks_cream', 'painted_planks_purple', 'ride_beam_white', 'ride_beam_red', 'ride_beam_teal', 'velvet_curtain', 'metal_panel', 'rusted_panel', 'metal_grate', 'blast_door', 'reactor_casing', 'vent_duct', 'corrugated_panel', 'sooty_concrete', 'ash_block', 'scrap_bale', 'hazard_block', 'concrete_panel', 'concrete_panel_stained', 'concrete_panel_cracked', 'concrete_panel_hazard', 'concrete_panel_mossy', 'tent_canvas_olive', 'tent_canvas_white', 'tent_canvas_tan', 'tent_canvas_blue'}
NEVER = {'barrier', 'carved_pumpkin', 'jack_o_lantern', 'melon', 'pumpkin'}
PARTIAL_SUFFIX = ('_carpet', '_bed', '_trapdoor', '_door', '_button', '_sign', '_pressure_plate', '_fence_gate', '_wall', '_fence', '_pane', '_banner', '_sapling',
                  '_torch', '_rail', '_leaves', '_candle', '_head', '_skull', '_anvil', '_bush', '_tulip', '_coral', '_fan', '_shulker_box')
PARTIAL = {'air', 'cave_air', 'void_air', 'structure_void', 'jigsaw', 'iron_bars', 'chain', 'vine', 'cobweb', 'ladder', 'lever', 'lantern', 'soul_lantern', 'torch',
           'end_rod', 'lightning_rod', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'poppy', 'dandelion', 'hanging_roots', 'brewing_stand',
           'cauldron', 'water_cauldron', 'lava_cauldron', 'powder_snow_cauldron', 'chest', 'trapped_chest', 'ender_chest', 'hopper', 'anvil', 'grindstone', 'bell',
           'water', 'lava', 'rail', 'snow', 'campfire', 'soul_campfire', 'lectern', 'stonecutter', 'composter', 'scaffolding', 'pointed_dripstone', 'glow_lichen',
           'brown_mushroom', 'red_mushroom', 'azalea', 'flowering_azalea', 'bamboo', 'sugar_cane', 'cactus', 'daylight_detector', 'enchanting_table', 'dirt_path',
           'farmland', 'conduit', 'dragon_egg', 'decorated_pot', 'flower_pot', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid',
           'lily_of_the_valley', 'redstone_wire', 'repeater', 'comparator', 'tripwire', 'tripwire_hook', 'cake', 'turtle_egg', 'sea_pickle', 'lily_pad', 'fire',
           'candle', 'carrots', 'potatoes', 'wheat', 'beetroots', 'cocoa', 'nether_wart', 'sunflower', 'lilac', 'peony', 'rose_bush', 'seagrass', 'kelp',
           'spore_blossom', 'big_dripleaf', 'small_dripleaf', 'moss_carpet', 'pink_petals', 'sculk_vein', 'chorus_plant', 'chorus_flower', 'honey_block',
           'soul_sand', 'mud', 'piston_head', 'moving_piston', 'light', 'spawner'}


def short(name):
    return name.split(':')[-1] if name else None


def vanilla(name):
    return ':' not in name or name.startswith('minecraft:')


def kind(name):
    if name is None or not vanilla(name):
        return None
    s = short(name)
    if s.endswith('_wall'):
        return 'wall'
    if s == 'iron_bars' or s.endswith('glass_pane'):
        return 'pane'
    if s.endswith('_fence'):
        return 'fence'
    if s.endswith('_fence_gate'):
        return 'gate'
    return None


def full_cube(name, props=None):
    if name is None:
        return False
    s = short(name)
    if not vanilla(name):
        return s.startswith(FULL_MOD[0]) or s == FULL_MOD[1] or s in FULL_PLATING
    if s in PARTIAL or s in NEVER or s.startswith('potted_') or s.endswith(PARTIAL_SUFFIX) or s.endswith('_stairs'):
        return False
    if s.endswith('_slab'):
        return (props or {}).get('type') == 'double'
    return True


def sturdy_side(block, side):
    if block is None:
        return False
    name, props = block
    s = short(name)
    if vanilla(name) and s.endswith('_stairs'):
        facing = props.get('facing')
        shape = props.get('shape', 'straight')
        if shape == 'straight':
            return facing == side
        if shape == 'inner_left':
            return side in (facing, LEFT[facing])
        if shape == 'inner_right':
            return side in (facing, RIGHT[facing])
        return False
    return full_cube(name, props)


def sturdy_bottom(block):
    if block is None:
        return False
    name, props = block
    s = short(name)
    if vanilla(name) and s.endswith('_slab'):
        return props.get('type') in ('double', 'bottom')
    if vanilla(name) and s.endswith('_stairs'):
        return props.get('half', 'bottom') == 'bottom'
    return full_cube(name, props)


def gate_links(block, direction):
    return block[1].get('facing', 'north') in (('east', 'west') if direction in ('north', 'south') else ('north', 'south'))


def links(mine, other, direction):
    if other is None:
        return False
    k = kind(mine[0])
    ok = kind(other[0])
    face = sturdy_side(other, OPPOSITE[direction])
    if k == 'fence':
        if ok == 'fence':
            return ('nether' in other[0]) == ('nether' in mine[0])
        if ok == 'gate':
            return gate_links(other, direction)
        return face
    if k == 'pane':
        return ok in ('pane', 'wall') or face
    if k == 'wall':
        if ok == 'gate':
            return gate_links(other, direction)
        return ok in ('wall', 'pane') or face
    return False


def linked(block, direction):
    return block[1].get(direction, 'none') not in ('none', 'false')


def wall_height(blocks, pos, direction, want):
    x, y, z = pos
    above = blocks.get((x, y + 1, z))
    if above is None:
        return 'low'
    ak = kind(above[0])
    if sturdy_bottom(above):
        return 'tall'
    if ak in ('wall', 'pane'):
        dx, dz = DIRS[direction]
        side = blocks.get((x + dx, y + 1, z + dz))
        return 'tall' if side is not None and links(above, side, direction) else 'low'
    return 'low'


def wall_post(blocks, pos, sides):
    x, y, z = pos
    above = blocks.get((x, y + 1, z))
    if above is not None and kind(above[0]) == 'wall' and above[1].get('up', 'true') == 'true':
        return True
    n, s, e, w = (sides[d] != 'none' for d in ('north', 'south', 'east', 'west'))
    straight = (n and s and not e and not w) or (e and w and not n and not s)
    if not straight:
        return True
    if above is None:
        return False
    a = short(above[0])
    if vanilla(above[0]) and (a.endswith(('torch', 'lantern', '_sign', '_banner', 'pressure_plate')) or a in ('end_rod', 'lightning_rod') or kind(above[0]) == 'fence'):
        return True
    tall = (sides['north'] == 'tall' and sides['south'] == 'tall') or (sides['east'] == 'tall' and sides['west'] == 'tall')
    return False if tall else sturdy_bottom(above) and not kind(above[0])


def resolve(blocks, locked=()):
    changed = 0
    updates = {}
    for pos, block in blocks.items():
        k = kind(block[0])
        if k is None or pos in locked:
            continue
        x, y, z = pos
        name, props = block
        new = dict(props)
        if k == 'gate':
            facing = props.get('facing', 'north')
            flanks = [blocks.get((x + DIRS[d][0], y, z + DIRS[d][1])) for d in (LEFT[facing], RIGHT[facing])]
            new['in_wall'] = 'true' if any(f is not None and kind(f[0]) == 'wall' for f in flanks) else 'false'
            for key, value in (('facing', facing), ('open', 'false'), ('powered', 'false')):
                new.setdefault(key, value)
        elif k == 'wall':
            authored = 'up' in props
            for d, (dx, dz) in DIRS.items():
                want = links(block, blocks.get((x + dx, y, z + dz)), d)
                if not want:
                    new[d] = 'none'
                elif not authored or props.get(d, 'none') == 'none':
                    new[d] = wall_height(blocks, pos, d, want)
            if not authored:
                new['up'] = 'true' if wall_post(blocks, pos, new) else 'false'
            new.setdefault('waterlogged', 'false')
        else:
            for d, (dx, dz) in DIRS.items():
                new[d] = 'true' if links(block, blocks.get((x + dx, y, z + dz)), d) else 'false'
            new.setdefault('waterlogged', 'false')
        if new != props:
            updates[pos] = (name, new)
    for pos, block in updates.items():
        blocks[pos] = block
        changed += 1
    return changed


def audit(blocks):
    issues = []
    for pos, block in blocks.items():
        k = kind(block[0])
        if k not in ('wall', 'pane', 'fence'):
            continue
        x, y, z = pos
        for d, (dx, dz) in DIRS.items():
            other = blocks.get((x + dx, y, z + dz))
            want = links(block, other, d)
            if want != linked(block, d):
                issues.append((pos, k, d, 'missing' if want else 'extra', short(other[0]) if other else 'air'))
    return issues
