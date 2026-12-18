import json
import os

OUT = 'res/data/deadmeridian/recipe'
WB = os.path.join(OUT, 'workbench')


def I(item, n=1):
    return (item if ':' in item else 'minecraft:' + item, n)


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2)


def wb(name, group, ingredients, count=1, result=None):
    write(os.path.join(WB, name + '.json'), {'type': 'deadmeridian:workbench', 'group': group,
                                            'ingredients': [{'tag' if i.startswith('#') else 'item': i.lstrip('#'), 'count': n} for i, n in ingredients],
                                            'result': {'id': 'deadmeridian:' + (result or name), 'count': count}})


wb('sulfuric_acid', 'a_materials', [I('gunpowder', 2), I('glass_bottle'), I('coal')])
wb('aramid_polymer', 'a_materials', [I('coal', 3), I('redstone'), I('deadmeridian:sulfuric_acid')], 2)
wb('kevlar_fiber', 'a_materials', [I('deadmeridian:aramid_polymer'), I('string', 2)], 4)
wb('kevlar_fabric', 'a_materials', [I('deadmeridian:kevlar_fiber', 6)])
wb('ballistic_plate', 'a_materials', [I('deadmeridian:kevlar_fabric', 2), I('iron_ingot', 2)])

DYES = {'desert': 'yellow_dye', 'forest': 'green_dye', 'night': 'black_dye'}
PIECES = {'helmet': [('kevlar_fabric', 2), ('ballistic_plate', 1), ('leather', 1)],
          'chestplate': [('kevlar_fabric', 4), ('ballistic_plate', 2), ('leather', 2)],
          'leggings': [('kevlar_fabric', 3), ('ballistic_plate', 1), ('leather', 2)],
          'boots': [('kevlar_fabric', 1), ('leather', 2), ('string', 2)]}
for camo, dye in DYES.items():
    for piece, parts in PIECES.items():
        wb('%s_%s' % (camo, piece), 'b_armor_' + camo, [I(('deadmeridian:' if p in ('kevlar_fabric', 'ballistic_plate') else '') + p, n) for p, n in parts] + [I(dye)])

HAZMAT = {'helmet': [('kevlar_fabric', 1), ('aramid_polymer', 3), ('glass_pane', 2), ('charcoal', 4)],
          'chestplate': [('kevlar_fabric', 3), ('aramid_polymer', 4), ('iron_ingot', 4)],
          'leggings': [('kevlar_fabric', 2), ('aramid_polymer', 3), ('iron_ingot', 3)],
          'boots': [('kevlar_fabric', 1), ('aramid_polymer', 2), ('iron_ingot', 2), ('leather', 1)]}
for piece, parts in HAZMAT.items():
    wb('hazmat_' + piece, 'b_armor_hazmat', [I(('deadmeridian:' if p in ('kevlar_fabric', 'aramid_polymer') else '') + p, n) for p, n in parts] + [I('yellow_dye')])

JUGGERNAUT = {'helmet': [('netherite_ingot', 2), ('ballistic_plate', 3), ('kevlar_fabric', 2), ('iron_block', 1), ('glass_pane', 1)],
              'chestplate': [('netherite_ingot', 2), ('ballistic_plate', 6), ('kevlar_fabric', 4), ('iron_block', 2)],
              'leggings': [('netherite_ingot', 2), ('ballistic_plate', 5), ('kevlar_fabric', 3), ('iron_block', 1)],
              'boots': [('netherite_ingot', 2), ('ballistic_plate', 2), ('kevlar_fabric', 2), ('iron_block', 1), ('leather', 2)]}
for piece, parts in JUGGERNAUT.items():
    wb('juggernaut_' + piece, 'b_armor_juggernaut', [(p, n) if p.startswith('#') else I(('deadmeridian:' if p in ('kevlar_fabric', 'ballistic_plate') else '') + p, n) for p, n in parts])

MELEE = {
    'hunting_knife': [I('iron_ingot', 2), I('stick', 2), I('leather')],
    'police_baton': [I('iron_ingot', 3), I('leather', 2), I('black_dye')],
    'metal_pipe': [I('iron_ingot', 4), I('copper_ingot')],
    'cleaver': [I('iron_ingot', 4), I('stick', 2)],
    'hammer': [I('iron_ingot', 5), I('stick', 2)],
    'machete': [I('iron_ingot', 5), I('stick', 2), I('leather')],
    'crowbar': [I('iron_ingot', 6)],
    'pipe_wrench': [I('iron_ingot', 6), I('copper_ingot', 2)],
    'baseball_bat': [I('#minecraft:logs', 4), I('leather', 2), I('string', 2)],
    'spiked_bat': [I('deadmeridian:baseball_bat'), I('iron_ingot', 2), I('iron_nugget', 16)],
    'fire_axe': [I('iron_ingot', 5), I('copper_ingot', 3), I('stick', 2)],
    'sledgehammer': [I('iron_block', 2), I('stick', 4), I('leather', 2)],
}
for name, ing in MELEE.items():
    wb(name, 'c_melee', ing)

wb('molotov', 'd_explosives', [I('glass_bottle'), I('coal', 2), I('string')], 2)
wb('pipe_bomb', 'd_explosives', [I('iron_ingot', 2), I('gunpowder', 3), I('string')])
wb('grenade', 'd_explosives', [I('iron_ingot', 3), I('gunpowder', 2), I('iron_nugget', 2)], 2)
wb('smoke_grenade', 'd_explosives', [I('iron_ingot'), I('gunpowder'), I('sugar', 2)], 2)

wb('hmg_turret', 'e_defense', [I('iron_block', 2), I('deadmeridian:ballistic_plate', 2), I('deadmeridian:sandbag', 2), I('piston')])
wb('aa_gun', 'e_defense', [I('iron_block', 4), I('deadmeridian:ballistic_plate', 4), I('redstone_block'), I('piston', 2)])
wb('hmg_belt', 'f_ammo', [I('copper_ingot', 2), I('gunpowder', 2), I('iron_nugget', 6)])
wb('aa_shell', 'f_ammo', [I('copper_ingot', 2), I('gunpowder', 3), I('iron_nugget', 2)], 2)


def shaped(name, pattern, keys, count=1, category='misc'):
    write(os.path.join(OUT, name + '.json'), {'type': 'minecraft:crafting_shaped', 'category': category, 'pattern': pattern,
                                             'key': {k: ({'tag': v[1:]} if v.startswith('#') else {'item': v}) for k, v in keys.items()},
                                             'result': {'id': 'deadmeridian:' + name, 'count': count}})


shaped('military_workbench', ['III', 'ICI', 'PSP'], {'I': 'minecraft:iron_ingot', 'C': 'minecraft:crafting_table', 'S': 'minecraft:smithing_table', 'P': '#minecraft:planks'})
shaped('engagement_ring', [' D ', 'G G', ' G '], {'D': 'minecraft:diamond', 'G': 'minecraft:gold_nugget'})
for color in ('red', 'blue', 'green', 'orange', 'gray'):
    shaped('container_' + color, ['III', 'IDI', 'III'], {'I': 'minecraft:iron_ingot', 'D': 'minecraft:%s_dye' % color}, 4, 'building')
shaped('container_door', ['IBI', 'I I', 'IBI'], {'I': 'minecraft:iron_ingot', 'B': 'minecraft:iron_bars'}, 2, 'building')
shaped('prefab_panel', ['QIQ', 'IWI', 'QIQ'], {'Q': 'minecraft:quartz', 'I': 'minecraft:iron_nugget', 'W': 'minecraft:white_concrete'}, 4, 'building')
print('ok')
