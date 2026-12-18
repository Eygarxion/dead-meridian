import json
import math
import os

ROOT = 'res/data/deadmeridian/puffish_skills'
CAT = os.path.join(ROOT, 'categories', 'survivor')
LANG = 'res/assets/deadmeridian/lang/'
POINTS = 30
RADII = [46, 90, 138, 184, 228, 282]
SPREAD = [[0], [-14, 14], [-15, 0, 15], [-13, 13], [0], [0]]

ATTRIBUTES = {
    'melee': ('deadmeridian:melee_damage', 'addition', 'Yakın dövüş hasarı +%s.', 'Melee damage +%s.'),
    'aspeed': ('minecraft:generic.attack_speed', 'multiply_total', 'Yakın dövüş saldırı hızı +%s.', 'Melee attack speed +%s.'),
    'slayer': ('deadmeridian:zombie_slayer', 'addition', 'Zombilere verdiğin hasar +%s.', 'Damage dealt to zombies +%s.'),
    'wcare': ('deadmeridian:weapon_care', 'addition', 'Silah ve aletlerin dayanıklılığı %s daha az azalır.', 'Weapons and tools wear %s slower.'),
    'zdmg': ('deadmeridian:zombie_damage', 'addition', 'Zombilerden alınan hasar %s azalır.', 'Damage taken from zombies reduced by %s.'),
    'hp': ('minecraft:generic.max_health', 'addition', '+%s kalp can.', '+%s max health.'),
    'kb': ('minecraft:generic.knockback_resistance', 'addition', 'Geri savrulma %s azalır.', 'Knockback reduced by %s.'),
    'acare': ('deadmeridian:armor_care', 'addition', 'Zırhların dayanıklılığı %s daha az azalır.', 'Armor wears %s slower.'),
    'regen': ('deadmeridian:regeneration', 'addition', 'Tokken can %s daha hızlı dolar.', 'Health regenerates %s faster while well fed.'),
    'bleed': ('deadmeridian:bleed_threshold', 'addition', 'Kanama ancak canın %s daha düşükken başlar.', 'Bleeding only starts at %s lower health.'),
    'hunger': ('deadmeridian:hunger_rate', 'addition', 'Açlık %s daha yavaş düşer.', 'Hunger drains %s slower.'),
    'infect': ('deadmeridian:infection_chance', 'multiply_total', 'Enfeksiyon kapma şansı %s azalır.', 'Chance of infection reduced by %s.'),
    'sprint': ('deadmeridian:sprint_hunger', 'multiply_total', 'Koşarken açlık %s daha yavaş düşer.', 'Sprinting drains hunger %s slower.'),
    'mspeed': ('deadmeridian:medical_speed', 'addition', 'Sağlık eşyalarını %s daha hızlı kullanırsın.', 'You use medical supplies %s faster.'),
    'mpot': ('deadmeridian:medical_potency', 'addition', 'Sağlık eşyaları %s daha fazla iyileştirir.', 'Medical supplies heal %s more.'),
    'rad': ('deadmeridian:radiation_intake', 'multiply_total', 'Radyasyon %s daha yavaş birikir.', 'Radiation builds up %s slower.'),
    'loot': ('deadmeridian:loot_chance', 'addition', 'Sandıklardan %s şansla ekstra ganimet.', '%s chance of extra loot from chests.'),
    'craft': ('deadmeridian:craft_speed', 'addition', 'Askerî tezgâhta üretim %s daha hızlı.', 'Military workbench crafting is %s faster.'),
    'dura': ('deadmeridian:durability_saving', 'addition', 'Eşyaların dayanıklılığı %s daha az azalır.', 'Item durability wears %s slower.'),
    'fuel': ('deadmeridian:fuel_economy', 'multiply_total', 'Sürdüğün araçlar %s daha az yakıt harcar.', 'Vehicles you drive burn %s less fuel.'),
    'gun': ('deadmeridian:gun_damage', 'addition', 'Silah (TacZ) hasarı +%s.', 'Gun (TacZ) damage +%s.'),
    'recoil': ('deadmeridian:recoil', 'multiply_total', 'Geri tepme %s azalır.', 'Recoil reduced by %s.'),
    'aim': ('deadmeridian:aim_time', 'multiply_total', 'Nişan alma %s daha hızlı.', 'Aiming down sights is %s faster.'),
    'spread': ('deadmeridian:spread', 'multiply_total', 'Mermi saçılması %s azalır.', 'Bullet spread reduced by %s.'),
    'head': ('deadmeridian:headshot', 'addition', 'Kafa vuruşu hasarı +%s.', 'Headshot damage +%s.'),
    'gmob': ('deadmeridian:gun_mobility', 'addition', 'Elinde silah (TacZ) varken %s daha hızlı hareket edersin.', 'You move %s faster while holding a gun (TacZ).'),
    'noise': ('deadmeridian:step_noise', 'multiply_total', 'Adım sesin %s azalır (sesle avlanan zombiler).', 'Your footsteps are %s quieter (sound-hunting zombies).'),
    'move': ('deadmeridian:move_bonus', 'addition', 'Hareket hızı +%s.', 'Movement speed +%s.'),
    'sneak': ('minecraft:player.sneaking_speed', 'multiply_base', 'Çömelerek %s daha hızlı yürürsün.', 'You move %s faster while sneaking.'),
    'fall': ('minecraft:generic.fall_damage_multiplier', 'addition', 'Düşme hasarı %s azalır.', 'Fall damage reduced by %s.'),
    'bloodlust': ('deadmeridian:bloodlust', 'addition', 'Yakın dövüşle öldürdüğün her düşman 6 saniye Hız ve Güç verir, 1 kalp iyileştirir.',
                  'Every melee kill grants Speed and Strength for 6 seconds and heals 1 heart.'),
    'last_stand': ('deadmeridian:last_stand', 'addition', 'Ölümcül darbe seni öldürmez: 2 kalple ayakta kalır, kısa süre hasara direnirsin. 10 dakikada bir.',
                   'A killing blow leaves you standing at 2 hearts with brief damage resistance. Once every 10 minutes.'),
    'steady': ('deadmeridian:steady_aim', 'addition', 'Çömelerek ya da sürünerek ateş ederken silah (TacZ) hasarı +%s.', 'Gun (TacZ) damage +%s while firing crouched or prone.'),
    'ghost': ('deadmeridian:ghost', 'addition', 'Çömelirken ya da sürünürken 5 bloktan uzaktaki zombiler seni fark etmez.', 'While sneaking or prone, zombies farther than 5 blocks do not notice you.'),
}

SECTORS = [
    ('butcher', 'Kasap', 'Butcher', [
        ('knuckles', 'fist', 'Sert Yumruk', 'Hard Knuckles', [('melee', 0.05)]),
        ('quick_hands', 'swift', 'Hızlı El', 'Quick Hands', [('aspeed', 0.05)]),
        ('zombie_hunter', 'slayer', 'Zombi Avcısı', 'Zombie Hunter', [('slayer', 0.08)]),
        ('flurry', 'swift', 'Seri Vuruş', 'Flurry', [('aspeed', 0.07)]),
        ('heavy_blow', 'axe', 'Ağır Darbe', 'Heavy Blow', [('melee', 0.07)]),
        ('skull_cracker', 'slayer', 'Kafa Kıran', 'Skull Cracker', [('slayer', 0.10)]),
        ('honed_steel', 'care', 'Bilenmiş Çelik', 'Honed Steel', [('wcare', 0.20)]),
        ('cleaver', 'axe', 'Satır', 'Cleaver', [('melee', 0.08)]),
        ('rage', 'fist+swift', 'Öfke', 'Rage', [('melee', 0.10), ('aspeed', 0.08)]),
        ('bloodlust', 'bloodlust', 'Kan Çılgınlığı', 'Bloodlust', [('bloodlust', 1.0), ('melee', 0.10)]),
    ], ('street_fighter', 'fist+weight', 'Sokak Dövüşçüsü', 'Street Fighter', [('melee', 0.05), ('kb', 0.10)])),
    ('tough', 'Dayanıklılık', 'Endurance', [
        ('thick_skin', 'shield', 'Kalın Deri', 'Thick Skin', [('zdmg', -0.05)]),
        ('firm_stance', 'weight', 'Sağlam Duruş', 'Firm Stance', [('kb', 0.15)]),
        ('sturdy', 'heart', 'Sağlam Yapı', 'Sturdy', [('hp', 2.0)]),
        ('armor_upkeep', 'vest', 'Zırh Bakımı', 'Armor Upkeep', [('acare', 0.15)]),
        ('calloused', 'shield', 'Nasır', 'Calloused', [('zdmg', -0.07)]),
        ('recovery', 'cross', 'Toparlanma', 'Recovery', [('regen', 0.20)]),
        ('iron_body', 'heart', 'Demir Beden', 'Iron Body', [('hp', 2.0)]),
        ('clotting', 'clot', 'Pıhtılaşma', 'Clotting', [('bleed', -0.15)]),
        ('veteran', 'heart+shield', 'Savaş Gazisi', 'Veteran', [('hp', 4.0), ('zdmg', -0.08)]),
        ('unkillable', 'last_stand', 'Ölmeyen', 'Unkillable', [('last_stand', 1.0), ('regen', 0.20)]),
    ], ('hardy', 'cross+bandage', 'Diri', 'Hardy', [('regen', 0.15), ('mspeed', 0.10)])),
    ('survival', 'Hayatta Kalma', 'Survival', [
        ('frugal', 'can', 'Tasarruflu', 'Frugal', [('hunger', -0.05)]),
        ('first_aid', 'bandage', 'İlk Yardım', 'First Aid', [('mspeed', 0.15)]),
        ('marathoner', 'boot', 'Maratoncu', 'Marathoner', [('sprint', -0.15)]),
        ('field_medic', 'syringe', 'Saha Hekimi', 'Field Medic', [('mpot', 0.20)]),
        ('natural_immunity', 'virus', 'Doğal Bağışıklık', 'Natural Immunity', [('infect', -0.10)]),
        ('iron_stomach', 'can', 'Demir Mide', 'Iron Stomach', [('hunger', -0.10)]),
        ('antibodies', 'virus', 'Antikorlar', 'Antibodies', [('infect', -0.15)]),
        ('lead_lungs', 'trefoil', 'Radyasyon Direnci', 'Radiation Resistance', [('rad', -0.20)]),
        ('famine_hardened', 'can+boot', 'Kıtlık Görmüş', 'Famine-Hardened', [('hunger', -0.15), ('sprint', -0.15)]),
        ('immune', 'mask', 'Bağışık', 'Immune', [('infect', -0.60), ('rad', -0.40), ('mpot', 0.30)]),
    ], ('forager', 'can+crate', 'Çöpçü', 'Forager', [('hunger', -0.05), ('loot', 0.05)])),
    ('tech', 'Teknisyen', 'Technician', [
        ('scavenger', 'crate', 'Yağmacı', 'Scavenger', [('loot', 0.05)]),
        ('keen_eye', 'eye', 'Keskin Göz', 'Keen Eye', [('loot', 0.07)]),
        ('handy', 'hammer', 'Becerikli Eller', 'Handy', [('craft', 0.15)]),
        ('scrapper', 'crate+gear', 'Hurdacı', 'Scrapper', [('loot', 0.08)]),
        ('thrifty_driver', 'jerry', 'Tutumlu Sürücü', 'Thrifty Driver', [('fuel', -0.15)]),
        ('careful', 'gear', 'Özenli', 'Careful', [('dura', 0.10)]),
        ('collector', 'clover', 'Koleksiyoncu', 'Collector', [('loot', 0.10)]),
        ('craftsman', 'hammer', 'Usta İşçi', 'Craftsman', [('craft', 0.20)]),
        ('solid_work', 'wrench', 'Sağlam İşçilik', 'Solid Work', [('dura', 0.20), ('fuel', -0.10)]),
        ('engineer', 'engineer', 'Mühendis', 'Engineer', [('fuel', -0.40), ('dura', 0.20), ('craft', 0.15)]),
    ], ('gun_care', 'care+pistol', 'Silah Bakımı', 'Gun Care', [('wcare', 0.15), ('recoil', -0.05)])),
    ('gunner', 'Nişancı', 'Gunner', [
        ('target_practice', 'bullet', 'Atış Talimi', 'Target Practice', [('gun', 0.03)]),
        ('steady_hand', 'pistol', 'Sabit El', 'Steady Hand', [('recoil', -0.08)]),
        ('quick_aim', 'aim', 'Çabuk Nişan', 'Quick Aim', [('aim', -0.10)]),
        ('tight_grip', 'spread', 'Sıkı Kabza', 'Tight Grip', [('spread', -0.10)]),
        ('piercing_rounds', 'bullet', 'Delici Mermi', 'Piercing Rounds', [('gun', 0.05)]),
        ('headhunter', 'headshot', 'Kafa Avcısı', 'Headhunter', [('head', 0.10)]),
        ('recoil_control', 'pistol', 'Geri Tepme Kontrolü', 'Recoil Control', [('recoil', -0.12)]),
        ('sharpshooter', 'headshot', 'Keskin Nişancı', 'Sharpshooter', [('head', 0.15)]),
        ('marksman', 'bullet+spread', 'Usta Atıcı', 'Marksman', [('gun', 0.07), ('spread', -0.10)]),
        ('cold_blooded', 'steady', 'Soğukkanlı', 'Cold Blooded', [('steady', 0.25), ('aim', -0.15)]),
    ], ('hunter', 'pistol+foot', 'Avcı', 'Hunter', [('gmob', 0.06), ('noise', -0.08)])),
    ('shadow', 'Gölge', 'Shadow', [
        ('light_step', 'foot', 'Hafif Adım', 'Light Step', [('noise', -0.10)]),
        ('agile', 'chevrons', 'Çevik', 'Agile', [('move', 0.03)]),
        ('sneaky', 'hood', 'Sinsi', 'Sneaky', [('sneak', 0.30)]),
        ('silent_walker', 'foot', 'Sessiz Gezgin', 'Silent Walker', [('noise', -0.15)]),
        ('soft_landing', 'feather', 'Yumuşak İniş', 'Soft Landing', [('fall', -0.20)]),
        ('runner', 'chevrons', 'Koşucu', 'Runner', [('move', 0.04)]),
        ('catlike', 'feather', 'Kedi Gibi', 'Catlike', [('fall', -0.25)]),
        ('shadow_step', 'hood', 'Gölge Adım', 'Shadow Step', [('sneak', 0.40)]),
        ('traceless', 'foot+chevrons', 'İz Bırakmayan', 'Traceless', [('noise', -0.20), ('move', 0.04)]),
        ('ghost', 'ghost', 'Hayalet', 'Ghost', [('ghost', 1.0), ('sneak', 0.30)]),
    ], ('ambush', 'hood+fist', 'Pusu', 'Ambush', [('melee', 0.05), ('move', 0.02)])),
]

RINGS = [0, 1, 1, 2, 2, 2, 3, 3, 4, 5]
SLOTS = [0, 0, 1, 0, 1, 2, 0, 1, 0, 0]
COSTS = [1, 1, 1, 1, 2, 3, 1]
LINKS = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 4), (2, 5), (3, 6), (4, 6), (4, 7), (5, 7), (6, 8), (7, 8), (8, 9)]


def amount(key, value):
    if key == 'hp':
        return ('%g' % (abs(value) / 2), '%g' % abs(value))
    percent = round(abs(value) * 100)
    return ('%%%%%d' % percent, '%d%%%%' % percent)


def describe(rewards):
    tr, en = [], []
    for key, value in rewards:
        t, e = ATTRIBUTES[key][2], ATTRIBUTES[key][3]
        a = amount(key, value)
        tr.append(t % a[0] if '%s' in t else t)
        en.append(e % a[1] if '%s' in e else e)
    return ' '.join(tr), ' '.join(en)


def position(sector, ring, offset):
    angle = math.radians(-90 + 60 * sector + offset)
    return round(math.cos(angle) * RADII[ring]), round(math.sin(angle) * RADII[ring])


def nodes():
    out = []
    for index, (key, tr, en, entries, bridge) in enumerate(SECTORS):
        for i, (name, icon, t, e, rewards) in enumerate(entries):
            ring = RINGS[i]
            x, y = position(index, ring, SPREAD[ring][SLOTS[i]])
            out.append({'id': key + '_' + name, 'sector': key, 'branch': key, 'index': index, 'slot': i, 'ring': ring, 'icon': icon, 'tr': t, 'en': e,
                        'rewards': rewards, 'cost': COSTS[ring], 'x': x, 'y': y})
        name, icon, t, e, rewards = bridge
        x, y = position(index, 2, 30)
        out.append({'id': 'link_' + name, 'sector': key, 'branch': key + '_' + SECTORS[(index + 1) % 6][0], 'index': index, 'slot': 10, 'ring': 6, 'icon': icon,
                    'tr': t, 'en': e, 'rewards': rewards, 'cost': COSTS[6], 'x': x, 'y': y})
    return out


def reward(key, value):
    attribute, operation = ATTRIBUTES[key][:2]
    return {'type': 'puffish_skills:attribute', 'data': {'attribute': attribute, 'value': value, 'operation': operation}}


def write(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def is_type(target):
    return {'operations': [{'type': 'get_killed_living_entity'}, {'type': 'get_type'}, {'type': 'puffish_skills:test', 'data': {'entity_type': target}}]}


def main():
    all_nodes = nodes()
    by_slot = {(n['index'], n['slot']): n['id'] for n in all_nodes}
    definitions, skills, tr, en = {}, {}, {}, {}
    for n in all_nodes:
        key = 'skill.deadmeridian.' + n['id']
        t, e = describe(n['rewards'])
        tr[key], en[key] = n['tr'], n['en']
        tr[key + '.desc'], en[key + '.desc'] = t, e
        frame = 'challenge' if n['ring'] == 5 else 'goal' if n['ring'] in (4, 6) else 'task'
        definitions[n['id']] = {
            'title': {'translate': key, 'extra': [{'text': ' '}, {'translate': 'skill.deadmeridian.advanced', 'color': 'gold'}]} if n['ring'] == 5 else {'translate': key},
            'description': {'translate': key + '.desc', 'color': 'gray'},
            'extra_description': {'translate': 'skill.deadmeridian.branch.' + n['branch'], 'color': 'dark_gray'},
            'icon': {'type': 'texture', 'data': {'texture': 'deadmeridian:textures/gui/skills/%s.png' % n['id']}},
            'frame': {'type': 'advancement', 'data': {'frame': frame}},
            'size': 1.5 if n['ring'] == 5 else 1.2 if n['ring'] == 4 else 1.0,
            'cost': n['cost'],
            'rewards': [reward(k, v) for k, v in n['rewards']],
        }
        skills[n['id']] = {'x': n['x'], 'y': n['y'], 'definition': n['id']}
        if n['ring'] == 0:
            skills[n['id']]['root'] = True
    normal, exclusive = [], []
    for index in range(6):
        normal += [[by_slot[(index, a)], by_slot[(index, b)]] for a, b in LINKS]
        after = (index + 1) % 6
        normal.append([by_slot[(index, 0)], by_slot[(after, 0)]])
        normal.append([by_slot[(index, 5)], by_slot[(index, 10)]])
        normal.append([by_slot[(index, 10)], by_slot[(after, 3)]])
        exclusive += [[by_slot[(index, 9)], by_slot[(other, 9)]] for other in range(index + 1, 6)]
    for index, (key, t, e, entries, bridge) in enumerate(SECTORS):
        tr['skill.deadmeridian.branch.' + key], en['skill.deadmeridian.branch.' + key] = t, e
        after = SECTORS[(index + 1) % 6]
        tr['skill.deadmeridian.branch.%s_%s' % (key, after[0])] = '%s / %s' % (t, after[1])
        en['skill.deadmeridian.branch.%s_%s' % (key, after[0])] = '%s / %s' % (e, after[2])
    tr['skill.deadmeridian.category'], en['skill.deadmeridian.category'] = 'Hayatta Kalan', 'Survivor'
    tr['skill.deadmeridian.advanced'], en['skill.deadmeridian.advanced'] = '(Gelişmiş yetenek)', '(Advanced skill)'
    tr['skill.deadmeridian.category.desc'] = ('Zombi ve haydut öldürerek tecrübe kazan. Altı dal, toplam %d puan; hepsine yetmez, yolunu sen seçersin. '
                                              'En dıştaki altı gelişmiş yetenekten yalnızca birini alabilirsin.') % POINTS
    en['skill.deadmeridian.category.desc'] = ('Earn experience by killing zombies and bandits. Six branches, %d points in total; not enough for everything, so pick your path. '
                                              'Only one of the six outer advanced skills can be taken.') % POINTS
    for name, (t, e) in {'fuel_economy': ('Yakıt Tüketimi', 'Fuel Consumption'), 'bloodlust': ('Kan Çılgınlığı', 'Bloodlust'), 'last_stand': ('Ölmeyen', 'Unkillable'),
                         'steady_aim': ('Soğukkanlı Atış', 'Steady Aim'), 'ghost': ('Hayalet', 'Ghost')}.items():
        tr['attribute.name.deadmeridian.' + name], en['attribute.name.deadmeridian.' + name] = t, e
    write(os.path.join(ROOT, 'config.json'), {'version': 3, 'categories': ['survivor']})
    write(os.path.join(CAT, 'category.json'), {
        'title': {'translate': 'skill.deadmeridian.category'},
        'description': {'translate': 'skill.deadmeridian.category.desc'},
        'icon': {'type': 'texture', 'data': {'texture': 'deadmeridian:textures/gui/skills/category.png'}},
        'background': 'deadmeridian:textures/gui/skills_background.png',
        'unlocked_by_default': True,
        'exclusive_root': False,
        'spent_points_limit': POINTS,
        'erase_on_death': False,
    })
    write(os.path.join(CAT, 'definitions.json'), definitions)
    write(os.path.join(CAT, 'skills.json'), skills)
    write(os.path.join(CAT, 'connections.json'), {'normal': {'bidirectional': normal}, 'exclusive': {'bidirectional': exclusive}})
    write(os.path.join(CAT, 'experience.json'), {
        'level_limit': POINTS,
        'experience_per_level': {'type': 'expression', 'data': {'expression': '60 + 6 * level ^ 2'}},
        'sources': [{
            'type': 'puffish_skills:kill_entity',
            'data': {
                'variables': {
                    'is_zombie': is_type('#deadmeridian:zombies'),
                    'is_bandit': is_type('deadmeridian:bandit'),
                    'is_soldier': is_type('deadmeridian:soldier'),
                    'max_health': {'operations': [{'type': 'get_killed_living_entity'}, {'type': 'get_max_health'}]},
                },
                'experience': [
                    {'condition': 'is_zombie', 'expression': 'max(1, floor(max_health / 25))'},
                    {'condition': 'is_bandit', 'expression': '3'},
                    {'condition': 'is_soldier', 'expression': '4'},
                ],
                'anti_farming': {'limit_per_chunk': 40, 'reset_after_seconds': 600},
            },
        }],
    })
    for name, data in (('tr_tr.json', tr), ('en_us.json', en)):
        lang = json.load(open(LANG + name, encoding='utf-8'))
        lang = {k: v for k, v in lang.items() if not k.startswith('skill.deadmeridian.') or k in data}
        lang.update(data)
        with open(LANG + name, 'w', encoding='utf-8') as f:
            json.dump(lang, f, ensure_ascii=False, indent=2)
    total = sum(n['cost'] for n in all_nodes)
    print(len(all_nodes), 'skills,', len(normal), 'links,', len(exclusive), 'exclusive, full cost', total, 'xp', sum(60 + 6 * level ** 2 for level in range(POINTS)))


if __name__ == '__main__':
    main()
