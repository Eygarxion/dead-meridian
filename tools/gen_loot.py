import json
import os

ROOT = 'res/data/deadmeridian/loot_table'


def item(name, weight, lo=1, hi=1, damage=None):
    e = {'type': 'minecraft:item', 'name': name, 'weight': weight}
    f = []
    if hi > 1 or lo > 1:
        f.append({'function': 'minecraft:set_count', 'count': {'min': lo, 'max': hi}})
    if damage:
        f.append({'function': 'minecraft:set_damage', 'damage': {'min': damage[0], 'max': damage[1]}})
    if f:
        e['functions'] = f
    return e


def k(name, weight, lo=1, hi=1, damage=None):
    return item('deadmeridian:' + name, weight, lo, hi, damage)


def m(name, weight, lo=1, hi=1, damage=None):
    return item('minecraft:' + name, weight, lo, hi, damage)


AUTO = {'m4a1', 'ak47', 'hk_mp5a5', 'ump45', 'uzi', 'cz75', 'm16a1'}


def gun(gid, weight):
    mode = 'AUTO' if gid in AUTO else 'SEMI'
    return {'type': 'minecraft:item', 'name': 'tacz:modern_kinetic_gun', 'weight': weight,
            'functions': [{'function': 'minecraft:set_components',
                           'components': {'minecraft:custom_data': '{GunId:"tacz:%s",GunFireMode:"%s",GunCurrentAmmoCount:0}' % (gid, mode)}}]}


def ammo(aid, weight, lo, hi):
    return {'type': 'minecraft:item', 'name': 'tacz:ammo', 'weight': weight,
            'functions': [{'function': 'minecraft:set_components', 'components': {'minecraft:custom_data': '{AmmoId:"tacz:%s"}' % aid}},
                          {'function': 'minecraft:set_count', 'count': {'min': lo, 'max': hi}}]}


def att(aid, weight):
    return {'type': 'minecraft:item', 'name': 'tacz:attachment', 'weight': weight,
            'functions': [{'function': 'minecraft:set_components', 'components': {'minecraft:custom_data': '{AttachmentId:"tacz:%s"}' % aid}}]}


def pool(entries, lo, hi=None, empty=0):
    if empty:
        entries = entries + [{'type': 'minecraft:empty', 'weight': empty}]
    return {'rolls': lo if hi is None else {'min': lo, 'max': hi}, 'entries': entries}


def scarce(entries, lo, hi, share):
    total = sum(e['weight'] for e in entries)
    empty = max(1, round(total * (1 - share) / share))
    return pool(entries, lo, hi, empty)


def chance(entry, p):
    return {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': p}], 'entries': [entry]}


def write(path, pools):
    name = path.split('/')[-1]
    core = path.startswith('containers/') or name.startswith(('classified', 'nuclear', 'city', 'boss_arena', 'safe_zone'))
    full = f'{ROOT if core else "buildings/" + ROOT}/{path}.json'
    os.makedirs(os.path.dirname(full), exist_ok=True)
    json.dump({'type': 'minecraft:chest', 'pools': pools}, open(full, 'w'), indent=2)


CANS = ['tuna', 'sardines', 'beans', 'corn', 'peaches', 'stew', 'tomato_soup', 'luncheon_meat', 'peas']


def cans(weight_each, lo=1, hi=2):
    return [k('canned_' + c, weight_each, lo, hi) for c in CANS]


PISTOLS = [gun('glock_17', 6), gun('m9a4', 5), gun('m1911', 5), gun('p320', 4), gun('cz75', 2)]
SMGS = [gun('uzi', 4), gun('hk_mp5a5', 4), gun('ump45', 3)]
SHOTGUNS = [gun('db_short', 4), gun('m870', 3), gun('db_long', 2)]
RIFLES = [gun('sks_tactical', 4), gun('m16a1', 3), gun('ak47', 3), gun('m4a1', 2)]
AMMO_PISTOL = [ammo('9mm', 6, 8, 20), ammo('45acp', 4, 6, 16)]
AMMO_ALL = AMMO_PISTOL + [ammo('12g', 4, 4, 10), ammo('556x45', 4, 10, 24), ammo('762x39', 4, 8, 20)]
ATTACH = [att('sight_t1', 4), att('sight_sro_dot', 3), att('sight_rmr_dot', 3), att('sight_fastfire_rifle', 3), att('sight_fastfire_pistol', 3),
          att('sight_okp7', 3), att('sight_exp3', 2), att('scope_retro_2x', 2), att('scope_elcan_4x', 1),
          att('grip_vertical_ranger', 3), att('grip_vertical_military', 3), att('grip_td', 2),
          att('laser_compact', 3), att('laser_lopro', 2),
          att('muzzle_compensator_trident', 2), att('muzzle_brake_pioneer', 2), att('muzzle_silencer_ptilopsis', 1),
          att('extended_mag_1', 3), att('light_extended_mag_1', 3), att('shotgun_extended_mag_1', 2),
          att('stock_moe', 2), att('oem_stock_light', 2), att('stock_tactical_ar', 2)]
MEDS_LIGHT = [k('bandage', 3, 1, 2), k('painkillers', 1)]
JUNK = [m('rotten_flesh', 10, 1, 4), m('bone', 6, 1, 3), m('string', 6, 1, 3), m('paper', 6, 1, 4), m('glass_bottle', 5, 1, 2), m('stick', 5, 1, 3),
        m('leather', 3), m('iron_nugget', 3, 1, 4), m('bowl', 3)]
CLOTH = lambda outfit, w: [k(f'{outfit}_{p}', w, damage=(0.35, 0.9)) for p in ('helmet', 'chestplate', 'leggings', 'boots')]

write('chests/house', [
    chance(m('golden_apple', 1), 0.03),
    scarce(cans(1) + [m('bread', 3), m('potato', 4, 1, 3), m('carrot', 3, 1, 2), m('apple', 3, 1, 2), m('cookie', 1, 1, 3), m('rotten_flesh', 4, 1, 2)], 1, 2, 0.55),
    scarce(MEDS_LIGHT, 1, 1, 0.18),
    pool([m('candle', 4, 1, 2), m('torch', 6, 1, 4), m('string', 4, 1, 3), m('paper', 4, 1, 4), m('book', 2), m('leather', 2),
          m('flint_and_steel', 1), m('shears', 1, damage=(0.3, 0.8)), k('energy_drink', 1)], 1, 2, empty=4),
    chance(k('can_opener', 1, damage=(0.1, 0.6)), 0.08),
    pool([k('hunting_knife', 3, damage=(0.2, 0.7)), k('cleaver', 3, damage=(0.2, 0.7)), k('hammer', 3, damage=(0.2, 0.7)), k('baseball_bat', 3, damage=(0.2, 0.7)),
          k('molotov', 1)], 1, empty=50),
])
write('chests/city', [
    chance(m('golden_apple', 1), 0.03),
    scarce(cans(1) + [m('bread', 2), k('energy_drink', 2), m('apple', 2)], 1, 1, 0.4),
    scarce(MEDS_LIGHT, 1, 1, 0.12),
    pool(JUNK + [m('torch', 4, 1, 4), m('compass', 1), m('spyglass', 1)], 1, 3, empty=6),
    pool([k('crowbar', 3, damage=(0.3, 0.8)), k('metal_pipe', 3, damage=(0.3, 0.8)), k('machete', 2, damage=(0.3, 0.8)), k('molotov', 2), k('pipe_bomb', 1)], 1, empty=40),
    chance(k('can_opener', 1, damage=(0.1, 0.6)), 0.08),
])
write('chests/city_store', [
    scarce(cans(2, 1, 2) + [m('bread', 3, 1, 2), k('energy_drink', 4), m('cookie', 3, 1, 4), m('honey_bottle', 1)], 1, 3, 0.6),
    scarce([k('bandage', 3), k('painkillers', 1)], 1, 1, 0.15),
    pool([m('torch', 4, 1, 4), m('candle', 3, 1, 2), m('string', 3, 1, 3), m('paper', 3, 1, 4), m('glass_bottle', 3, 1, 2)], 1, 2, empty=4),
    chance(k('can_opener', 1), 0.25),
])
write('chests/city_police', [
    scarce(PISTOLS, 1, 1, 0.3),
    scarce(AMMO_PISTOL + [ammo('12g', 2, 4, 8)], 1, 2, 0.6),
    scarce([k('police_baton', 4, damage=(0.1, 0.6)), k('smoke_grenade', 3), k('bandage', 3), k('first_aid_kit', 1)], 1, 2, 0.5),
    pool(CLOTH('police', 2), 1, empty=4),
    pool([att('sight_fastfire_pistol', 2), att('sight_rmr_dot', 2), att('laser_compact', 2), att('light_extended_mag_1', 2)], 1, empty=10),
])
write('chests/gas_station', [
    chance(m('golden_apple', 1), 0.02),
    scarce(cans(1) + [k('energy_drink', 4), m('bread', 2), m('cookie', 2, 1, 3)], 1, 2, 0.5),
    pool([k('crowbar', 3, damage=(0.3, 0.8)), k('pipe_wrench', 3, damage=(0.3, 0.8)), k('molotov', 3, 1, 2), m('coal', 4, 2, 6),
          m('flint_and_steel', 2), m('bucket', 1), m('glass_bottle', 3, 1, 3), m('string', 3, 1, 2)], 1, 3),
    chance(k('can_opener', 1), 0.15),
])
write('chests/hospital', [
    chance(m('golden_apple', 1), 0.04),
    scarce([k('bandage', 10, 1, 2), k('painkillers', 4), k('first_aid_kit', 2), k('antidote', 1)], 1, 2, 0.45),
    pool([m('glass_bottle', 5, 1, 3), m('paper', 5, 1, 4), m('string', 3, 1, 2), m('sugar', 2, 1, 3), m('honey_bottle', 1)], 1, 2),
    chance(k('antidote', 1), 0.04),
])
write('chests/hospital_rare', [
    pool([k('antidote', 3), k('first_aid_kit', 4), k('painkillers', 3, 1, 2)], 1, 2),
    chance(m('golden_apple', 1), 0.15),
    pool(CLOTH('hazmat', 1), 1, empty=4),
])
write('chests/school', [
    chance(m('golden_apple', 1), 0.02),
    pool([m('paper', 8, 2, 6), m('book', 5, 1, 2), m('writable_book', 2), m('ink_sac', 2), m('apple', 4, 1, 2), m('bread', 4, 1, 2), m('cookie', 3, 1, 4)], 2, 4),
    pool([k('baseball_bat', 3, damage=(0.2, 0.7)), k('bandage', 2), k('energy_drink', 2)] + cans(1), 1, empty=14),
])
write('chests/prison', [
    chance(m('golden_apple', 1), 0.03),
    pool([m('bread', 3), m('rotten_flesh', 8, 1, 4), m('bone', 3, 1, 2), m('string', 3, 1, 3), m('paper', 2, 1, 3)] + cans(1), 1, 2, empty=4),
    pool([k('metal_pipe', 3, damage=(0.3, 0.9)), k('hunting_knife', 2, damage=(0.4, 0.9)), k('hammer', 2, damage=(0.3, 0.9)), k('bandage', 1)], 1, empty=12),
])
write('chests/prison_armory', [
    pool([gun('glock_17', 5), gun('m9a4', 4), gun('m870', 3), gun('db_short', 2)], 1, empty=10),
    pool(AMMO_PISTOL + [ammo('12g', 5, 6, 12)], 2, 3),
    pool([k('police_baton', 4, damage=(0.1, 0.5)), k('smoke_grenade', 4, 1, 2), k('first_aid_kit', 2), k('bandage', 3, 1, 2)], 1, 2),
    pool(CLOTH('police', 2), 1, 2),
    pool(ATTACH[:9], 1, empty=6),
])
write('chests/radio_tower', [
    chance(m('golden_apple', 1), 0.03),
    scarce(cans(1) + [k('energy_drink', 2), m('bread', 2)], 1, 1, 0.4),
    pool([m('redstone', 5, 2, 6), m('copper_ingot', 4, 1, 4), m('iron_ingot', 2, 1, 2), m('compass', 2), m('map', 2), m('spyglass', 1),
          k('pipe_wrench', 2, damage=(0.3, 0.8)), k('bandage', 1)], 1, 2),
])
write('chests/military_base', [
    chance(m('golden_apple', 1), 0.04),
    scarce(PISTOLS + SMGS + SHOTGUNS + RIFLES[:3], 1, 1, 0.25),
    pool(AMMO_ALL, 1, 3),
    pool(ATTACH, 1, empty=40),
    scarce([k('grenade', 2), k('smoke_grenade', 3), k('first_aid_kit', 1), k('bandage', 3, 1, 2)] + cans(1, 1, 2), 1, 2, 0.5),
    pool(CLOTH('forest', 2) + CLOTH('desert', 2) + CLOTH('night', 1), 1, empty=10),
])
write('chests/military_armory', [
    pool(SMGS + SHOTGUNS + RIFLES, 1, 2),
    pool(AMMO_ALL, 2, 4),
    pool(ATTACH, 1, 3),
    pool([k('grenade', 3, 1, 3), k('smoke_grenade', 3, 1, 2), k('first_aid_kit', 2)], 1, 2),
    chance(k('machete', 1, damage=(0.5, 1.0)), 0.06),
])
write('chests/nuclear_facility', [
    scarce([k('iodine_pills', 6), k('bandage', 4), k('painkillers', 2), k('first_aid_kit', 1)], 1, 1, 0.45),
    scarce(cans(1) + [k('energy_drink', 2), m('bread', 2)], 1, 1, 0.35),
    scarce(PISTOLS + SMGS, 1, 1, 0.12),
    pool(AMMO_PISTOL + [ammo('556x45', 2, 8, 16)], 1, empty=4),
    pool(CLOTH('hazmat', 3) + [k('geiger_counter', 1)], 1, empty=6),
    pool([m('redstone', 4, 2, 6), m('iron_ingot', 3, 1, 3), m('copper_ingot', 3, 1, 4), m('paper', 3, 1, 4)], 1, 2),
])
NUCLEAR_MEDS = scarce([k('iodine_pills', 6), k('bandage', 4), k('painkillers', 2), k('first_aid_kit', 1)], 1, 1, 0.45)
NUCLEAR_FOOD = scarce(cans(1) + [k('energy_drink', 2), m('bread', 2)], 1, 1, 0.35)
NUCLEAR_AMMO = pool(AMMO_PISTOL + [ammo('556x45', 2, 8, 16)], 1, empty=4)
NUCLEAR_GEAR = pool(CLOTH('hazmat', 3) + [k('geiger_counter', 1)], 1, empty=6)
NUCLEAR_PARTS = pool([m('redstone', 4, 2, 6), m('iron_ingot', 3, 1, 3), m('copper_ingot', 3, 1, 4), m('paper', 3, 1, 4)], 1, 2)
write('chests/nuclear_quarters', [NUCLEAR_FOOD, NUCLEAR_PARTS, chance(k('keycard', 1), 0.02)])
write('chests/nuclear_medical', [NUCLEAR_MEDS, NUCLEAR_FOOD])
write('chests/nuclear_storage', [NUCLEAR_PARTS, NUCLEAR_AMMO, chance(k('keycard', 1), 0.04)])
write('chests/nuclear_lab', [NUCLEAR_GEAR, NUCLEAR_MEDS, NUCLEAR_PARTS])
write('chests/nuclear_rare', [
    pool(RIFLES + SMGS, 1),
    pool(AMMO_ALL, 2, 3),
    pool(ATTACH, 1, 2),
    pool([k('iodine_pills', 4, 1, 3), k('first_aid_kit', 3), k('grenade', 2, 1, 2)], 1, 2),
    chance(m('golden_apple', 1), 0.08),
])
write('chests/research_facility', [
    scarce([k('bandage', 6), k('painkillers', 3), k('first_aid_kit', 1), k('iodine_pills', 2), k('antidote', 1)], 1, 1, 0.4),
    pool([m('paper', 6, 2, 6), m('book', 3), m('glass_bottle', 4, 1, 3), m('redstone', 3, 1, 4), k('sulfuric_acid', 2, 1, 2),
          k('aramid_polymer', 1)], 1, 3),
    pool(cans(1) + [k('energy_drink', 2)], 1, empty=14),
    pool(CLOTH('hazmat', 1), 1, empty=8),
    chance(k('keycard', 1), 0.01),
])
write('chests/research_rare', [
    pool([k('antidote', 3, 1, 2), k('first_aid_kit', 3), k('iodine_pills', 2, 1, 2)], 1, 3),
    pool([k('sulfuric_acid', 3, 1, 3), k('aramid_polymer', 2, 1, 2), k('geiger_counter', 1), k('night_vision_goggles', 1)], 1, 2),
    chance(k('keycard', 1), 0.04),
    chance(m('golden_apple', 1), 0.1),
])

write('chests/scrapyard', [
    pool(JUNK + [m('iron_nugget', 6, 2, 6), m('chain', 3, 1, 2), m('iron_bars', 2, 1, 3), m('rail', 2, 1, 4), m('copper_ingot', 2, 1, 2),
                 m('redstone', 2, 1, 3), m('coal', 3, 1, 3)], 1, 3, empty=4),
    pool([k('crowbar', 3, damage=(0.3, 0.8)), k('pipe_wrench', 3, damage=(0.3, 0.8)), k('metal_pipe', 3, damage=(0.3, 0.9)), k('sledgehammer', 1, damage=(0.4, 0.9)),
          k('hammer', 2, damage=(0.3, 0.8))], 1, empty=14),
    scarce(cans(1) + [k('energy_drink', 2)], 1, 1, 0.2),
    scarce(MEDS_LIGHT + [k('iodine_pills', 2)], 1, 1, 0.12),
    pool([m('bucket', 1), m('flint_and_steel', 1), k('molotov', 1)], 1, empty=16),
])
write('chests/scrapyard_office', [
    chance(m('golden_apple', 1), 0.03),
    pool([m('paper', 8, 1, 5), m('book', 2), m('map', 2), m('compass', 1), m('clock', 1)], 1, 2),
    scarce([k('bandage', 3), k('painkillers', 1), k('iodine_pills', 3)], 1, 1, 0.35),
    scarce(cans(1) + [k('energy_drink', 2), m('bread', 2)], 1, 1, 0.35),
    pool([gun('m1911', 3), gun('db_short', 2)], 1, empty=40),
    scarce(AMMO_PISTOL + [ammo('12g', 3, 2, 6)], 1, 1, 0.2),
    chance(k('geiger_counter', 1), 0.05),
    chance(k('can_opener', 1, damage=(0.1, 0.6)), 0.1),
])
write('chests/waste_depot', [
    scarce([k('iodine_pills', 6), k('bandage', 3), k('painkillers', 1), k('first_aid_kit', 1)], 1, 1, 0.4),
    pool(CLOTH('hazmat', 3) + [k('geiger_counter', 1)], 1, empty=22),
    pool([m('paper', 5, 1, 4), m('redstone', 3, 1, 3), m('iron_nugget', 4, 2, 6), m('glass_bottle', 3, 1, 2), m('string', 2, 1, 2), m('copper_ingot', 2, 1, 2)], 1, 2, empty=4),
    scarce(cans(1) + [k('energy_drink', 2)], 1, 1, 0.25),
    scarce(PISTOLS[:3], 1, 1, 0.04),
    scarce(AMMO_PISTOL, 1, 1, 0.12),
])
write('chests/waste_depot_control', [
    pool([k('iodine_pills', 4, 1, 2), k('first_aid_kit', 2), k('antidote', 1)], 1, 2),
    pool(CLOTH('hazmat', 2) + [k('geiger_counter', 2)], 1, empty=4),
    scarce(PISTOLS + SMGS[:1], 1, 1, 0.2),
    scarce(AMMO_PISTOL, 1, 2, 0.5),
    chance(k('keycard', 1), 0.02),
])
C = 'containers/'
write(C + 'fridge', [pool([m('rotten_flesh', 6, 1, 3), m('spider_eye', 2), m('apple', 3), m('carrot', 3, 1, 2), m('potato', 3, 1, 2), m('egg', 2, 1, 2),
                           k('energy_drink', 3), m('melon_slice', 2, 1, 2), m('glass_bottle', 2)] + cans(1), 1, 2, empty=5)])
write(C + 'kitchen_counter', [pool(cans(3) + [m('bowl', 4, 1, 2), m('glass_bottle', 3), m('sugar', 3, 1, 2), m('wheat', 2, 1, 2), m('bread', 4), m('cookie', 2, 1, 3)], 1, 2, empty=7),
                              chance(k('can_opener', 1, damage=(0.1, 0.7)), 0.05),
                              pool([k('cleaver', 2, damage=(0.2, 0.7)), k('hunting_knife', 1, damage=(0.2, 0.7))], 1, empty=24)])
write(C + 'stove', [pool([m('baked_potato', 3, 1, 2), m('charcoal', 4, 1, 3), m('bowl', 3), m('rotten_flesh', 2, 1, 2)] + cans(1), 1, empty=6)])
write(C + 'wardrobe', [pool([m('leather', 4, 1, 3), m('string', 4, 1, 3), m('white_wool', 3, 1, 2), m('paper', 2), m('book', 1)], 1, 2, empty=4),
                       pool(CLOTH('firefighter', 1) + CLOTH('police', 1), 1, empty=22)])
write(C + 'locker', [pool([k('bandage', 1), m('leather', 3, 1, 2), m('string', 3, 1, 2), m('paper', 3, 1, 3), k('energy_drink', 1), m('torch', 3, 1, 3)],
                          1, 2, empty=8),
                     pool(CLOTH('firefighter', 1) + CLOTH('police', 1) + [k('police_baton', 1, damage=(0.3, 0.8)), k('crowbar', 1, damage=(0.3, 0.8))],
                          1, empty=20)])
write(C + 'filing_cabinet', [pool([m('paper', 10, 1, 6), m('book', 3), m('writable_book', 1), m('map', 1), m('name_tag', 1), m('ink_sac', 1)], 1, 2, empty=5)])
write(C + 'dumpster', [pool(JUNK + [k('metal_pipe', 1, damage=(0.5, 0.9)), k('canned_beans', 1), k('canned_corn', 1)], 1, 3, empty=6)])
write(C + 'trash_bin', [pool(JUNK, 1, 2, empty=8)])
write(C + 'ammo_crate', [pool(AMMO_ALL, 1, 3), pool([k('grenade', 1), k('smoke_grenade', 1)], 1, empty=10)])
write(C + 'backpack', [pool(cans(1) + MEDS_LIGHT + [m('torch', 4, 1, 3), m('string', 3, 1, 2), k('energy_drink', 2), m('bread', 2), m('paper', 2, 1, 3), m('book', 1)], 1, 2, empty=10),
                       chance(k('can_opener', 1, damage=(0.2, 0.7)), 0.06)])
write(C + 'mailbox', [pool([m('paper', 10, 1, 4), m('book', 1), m('map', 1)], 1, empty=4)])
write(C + 'vending_machine', [pool([k('energy_drink', 6), m('cookie', 4, 1, 3), m('honey_bottle', 1)], 1, 2, empty=8)])
write(C + 'car', [pool(JUNK[:6] + [m('torch', 3, 1, 3), m('map', 1), m('compass', 1), m('paper', 3, 1, 3)], 1, 2, empty=8),
                  scarce(cans(1) + MEDS_LIGHT + [k('energy_drink', 2)], 1, 1, 0.2),
                  pool([k('crowbar', 2, damage=(0.3, 0.8)), k('pipe_wrench', 2, damage=(0.3, 0.8)), k('baseball_bat', 2, damage=(0.3, 0.8)), k('molotov', 1)], 1, empty=40),
                  chance(k('can_opener', 1, damage=(0.2, 0.8)), 0.04)])
write(C + 'work_truck', [pool([k('crowbar', 3, damage=(0.3, 0.8)), k('pipe_wrench', 3, damage=(0.3, 0.8)), k('sledgehammer', 1, damage=(0.4, 0.9)), m('iron_ingot', 2, 1, 3),
                               m('string', 3, 1, 3), m('coal', 3, 2, 5), m('bucket', 1)], 1, 2, empty=8)])
write(C + 'police_car', [scarce(PISTOLS[:3], 1, 1, 0.12), scarce(AMMO_PISTOL + [ammo('12g', 3, 4, 8)], 1, 2, 0.5),
                         chance(k('smoke_grenade', 1), 0.25), chance(k('grenade', 1), 0.06),
                         pool([k('police_baton', 3, damage=(0.2, 0.7)), k('bandage', 1), k('smoke_grenade', 1)] + CLOTH('police', 1) + JUNK[:4], 1, 2, empty=14)])
write(C + 'ambulance', [scarce([k('bandage', 8, 1, 2), k('painkillers', 2), k('first_aid_kit', 1)], 1, 2, 0.35),
                        chance(k('antidote', 1), 0.03),
                        ])
write(C + 'military_vehicle', [scarce(SMGS + SHOTGUNS + RIFLES[:3], 1, 1, 0.15), scarce(AMMO_ALL, 1, 3, 0.75), scarce(ATTACH, 1, 1, 0.15),
                               chance(k('grenade', 1), 0.25),
                               scarce([k('grenade', 2), k('smoke_grenade', 3), k('first_aid_kit', 1), k('bandage', 3)] + cans(1), 1, 1, 0.45),
                               pool(CLOTH('forest', 1) + CLOTH('desert', 1), 1, empty=10)])
write('chests/safe_zone_house', [
    pool(cans(2, 1, 3) + [m('bread', 4, 1, 3), m('baked_potato', 3, 1, 4), m('apple', 3, 1, 3), k('energy_drink', 2)], 2, 4),
    pool([k('bandage', 5, 1, 3), k('painkillers', 3), k('first_aid_kit', 1)], 1, 2, empty=4),
    pool([m('torch', 4, 2, 6), m('string', 3, 1, 3), m('paper', 2, 1, 4), m('candle', 2, 1, 2), k('can_opener', 1)], 1, 2),
    pool(AMMO_PISTOL, 1, empty=6),
])
write('chests/safe_zone_supply', [
    chance(m('golden_apple', 1), 0.05),
    pool(cans(2, 2, 4) + [m('bread', 3, 2, 4), m('wheat_seeds', 2, 2, 6), m('carrot', 2, 2, 4), m('potato', 2, 2, 4)], 2, 4),
    pool([m('iron_ingot', 4, 1, 4), m('copper_ingot', 3, 2, 5), m('coal', 4, 3, 8), m('gunpowder', 3, 1, 4), m('string', 3, 2, 5), m('leather', 2, 1, 3)], 2, 3),
    pool([k('kevlar_fiber', 3, 2, 6), k('kevlar_fabric', 2, 1, 2), k('sulfuric_acid', 2, 1, 2)], 1, empty=3),
])
write('chests/safe_zone_medical', [
    pool([k('bandage', 6, 2, 4), k('painkillers', 4, 1, 2), k('first_aid_kit', 3), k('iodine_pills', 2, 1, 2)], 2, 3),
    chance(k('antidote', 1), 0.12),
])
write('chests/safe_zone_armory', [
    pool(SMGS + SHOTGUNS + RIFLES, 1, 2),
    pool(AMMO_ALL, 2, 4),
    pool(ATTACH, 1, 2),
    pool([k('hmg_belt', 4, 1, 3), k('aa_shell', 2, 2, 6), k('ballistic_plate', 2, 1, 2), k('kevlar_fabric', 2, 1, 3)], 1, 2),
    pool([k('grenade', 3, 1, 3), k('smoke_grenade', 3, 1, 2), k('first_aid_kit', 2)], 1, 2),
    pool(CLOTH('forest', 2) + CLOTH('desert', 2) + CLOTH('night', 1), 1, empty=6),
    chance(k('machete', 1, damage=(0.5, 1.0)), 0.05),
])
print('ok')
