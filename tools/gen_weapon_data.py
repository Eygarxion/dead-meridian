import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA = os.path.join(ROOT, 'res/data')


def atk(anim, hitbox, mult, angle, sound, upswing=0.5, pitch=None):
    a = {'hitbox': hitbox, 'damage_multiplier': mult, 'angle': angle, 'upswing': upswing,
         'animation': 'bettercombat:' + anim, 'swing_sound': {'id': 'bettercombat:' + sound}}
    if pitch:
        a['swing_sound']['pitch'] = pitch
    return a


H, V, F = 'HORIZONTAL_PLANE', 'VERTICAL_PLANE', 'FORWARD_BOX'

ONE_BLUNT = lambda snd: [atk('one_handed_slash_horizontal_right', H, 1.0, 110, snd), atk('one_handed_slash_horizontal_left', H, 1.0, 110, snd), atk('one_handed_slam', V, 1.2, 60, 'mace_slam')]

WEAPONS = {
    'police_baton': {'category': 'baton', 'attacks': ONE_BLUNT('mace_slash')},
    'hunting_knife': {'category': 'dagger', 'attacks': [atk('one_handed_slash_horizontal_right', H, 0.9, 100, 'dagger_slash'), atk('one_handed_stab', F, 1.3, 0, 'dagger_slash', pitch=1.2), atk('one_handed_slash_horizontal_left', H, 0.9, 100, 'dagger_slash')]},
    'cleaver': {'category': 'cleaver', 'attacks': [atk('one_handed_slam', V, 1.15, 60, 'axe_slash'), atk('one_handed_slash_horizontal_right', H, 0.9, 100, 'axe_slash')]},
    'machete': {'category': 'machete', 'attacks': [atk('one_handed_slash_horizontal_right', H, 1.0, 120, 'sword_slash'), atk('one_handed_slash_horizontal_left', H, 1.0, 120, 'sword_slash'), atk('one_handed_slam', V, 1.15, 70, 'axe_slash')]},
    'katana': {'category': 'katana', 'two_handed': True, 'pose': 'bettercombat:pose_two_handed_katana', 'attacks': [atk('two_handed_slash_horizontal_right', H, 0.9, 130, 'katana_slash'), atk('two_handed_slash_vertical_left', V, 1.15, 100, 'katana_slash'), atk('two_handed_slash_vertical_right', V, 1.15, 100, 'katana_slash'), atk('two_handed_slash_horizontal_left', H, 0.9, 130, 'katana_slash')]},
    'hammer': {'category': 'hammer_small', 'attacks': [atk('one_handed_slam', V, 1.15, 60, 'mace_slam'), atk('one_handed_slash_horizontal_right', H, 0.9, 100, 'mace_slash')]},
    'crowbar': {'category': 'crowbar', 'attacks': ONE_BLUNT('mace_slash')},
    'metal_pipe': {'category': 'pipe', 'attacks': ONE_BLUNT('mace_slash')},
    'pipe_wrench': {'category': 'wrench', 'attacks': [atk('one_handed_slam', V, 1.2, 60, 'mace_slam'), atk('one_handed_slash_horizontal_right', H, 0.95, 100, 'mace_slash')]},
    'baseball_bat': {'category': 'bat', 'two_handed': True, 'pose': 'bettercombat:pose_two_handed_sword', 'attacks': [atk('two_handed_slash_horizontal_right', H, 1.0, 140, 'staff_slash', 0.55), atk('two_handed_slash_horizontal_left', H, 1.0, 140, 'staff_slash', 0.55)]},
    'spiked_bat': {'category': 'bat', 'two_handed': True, 'pose': 'bettercombat:pose_two_handed_sword', 'attacks': [atk('two_handed_slash_horizontal_right', H, 1.0, 140, 'staff_slash', 0.55), atk('two_handed_slash_horizontal_left', H, 1.0, 140, 'staff_slash', 0.55)]},
    'fire_axe': {'category': 'heavy_axe', 'two_handed': True, 'pose': 'bettercombat:pose_two_handed_heavy', 'attacks': [atk('two_handed_slam', V, 1.15, 60, 'double_axe_swing', 0.6), atk('two_handed_slash_horizontal_right', H, 0.9, 120, 'double_axe_swing', 0.6)]},
    'sledgehammer': {'category': 'hammer', 'two_handed': True, 'pose': 'bettercombat:pose_two_handed_heavy', 'attacks': [atk('two_handed_slam_heavy', F, 1.0, 0, 'hammer_slam', 0.65), atk('two_handed_slash_horizontal_right', H, 0.85, 110, 'hammer_slam', 0.65)]},
}

BLADES = ['hunting_knife', 'cleaver', 'machete', 'katana']


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, 'w'), indent=2)


for name, spec in WEAPONS.items():
    attrs = {'range_bonus': 0, 'two_handed': spec.get('two_handed', False), 'category': spec['category'], 'attacks': spec['attacks']}
    if 'pose' in spec:
        attrs['pose'] = spec['pose']
    write(os.path.join(DATA, 'deadmeridian/weapon_attributes', name + '.json'), {'attributes': attrs})

swords = [n for n in WEAPONS if n != 'fire_axe']
write(os.path.join(DATA, 'minecraft/tags/item/swords.json'), {'replace': False, 'values': ['deadmeridian:' + n for n in swords]})
write(os.path.join(DATA, 'minecraft/tags/item/axes.json'), {'replace': False, 'values': ['deadmeridian:fire_axe']})
print(len(WEAPONS), 'weapons')
