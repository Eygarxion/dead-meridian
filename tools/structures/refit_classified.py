import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from refit import load
from kit import DATA

LOOT = 'deadmeridian:chests/classified'


def sign(s, x, y, z, facing):
    s.set(x, y, z, 'dark_oak_wall_sign', facing=facing, waterlogged='false')
    text = {'messages': [json.dumps({'translate': 'sign.deadmeridian.classified.%d' % i}) for i in range(1, 5)], 'color': 'red', 'has_glowing_text': False}
    s.nbt[(x, y, z)] = {'id': 'minecraft:sign', 'is_waxed': True, 'front_text': text,
                        'back_text': {'messages': ['""'] * 4, 'color': 'black', 'has_glowing_text': False}}


def research():
    path = os.path.join(DATA, 'structure', 'research/surface.nbt')
    s = load(path)
    for z in range(8, 13):
        for y in range(1, 6):
            s.set(31, y, z, 'white_concrete')
    for x in range(32, 35):
        for y in range(1, 6):
            s.set(x, y, 12, 'white_concrete')
    for x in range(32, 35):
        for z in range(9, 12):
            for y in range(1, 5):
                if (s.get(x, y, z) or 'air') not in ('air',) and not (s.get(x, y, z) or '').startswith('deadmeridian:blood_writing'):
                    s.set(x, y, z, 'air')
    s.door(31, 1, 10, 'east', False, 'iron_door')
    s.mod('keycard_reader', 30, 2, 11, 'west')
    s.chest(34, 1, 11, 'west', LOOT)
    s.mod('filing_cabinet', 32, 1, 9, 'south')
    s.mod('filing_cabinet', 33, 1, 9, 'south')
    s.mod('scattered_papers', 33, 1, 10, 'north')
    sign(s, 33, 2, 11, 'north')
    sign(s, 30, 3, 9, 'west')
    s.mod('ceiling_lamp', 33, 5, 10, 'north')
    s.save(path, finish=False)


def nuclear():
    path = os.path.join(DATA, 'structure', 'nuclear/surface.nbt')
    s = load(path)
    x0, z0, x1, z1 = 27, 2, 33, 7
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            s.set(x, 0, z, 'gray_concrete')
            for y in range(1, 5):
                edge = x in (x0, x1) or z in (z0, z1)
                s.set(x, y, z, 'gray_concrete' if edge else 'air')
            s.set(x, 5, z, 'smooth_stone_slab', type='bottom', waterlogged='false')
    s.door(30, 1, z1, 'south', False, 'iron_door')
    s.mod('keycard_reader', 31, 2, z1 + 1, 'south')
    s.chest(32, 1, 3, 'west', LOOT)
    s.mod('filing_cabinet', 28, 1, 3, 'south')
    s.mod('filing_cabinet', 29, 1, 3, 'south')
    s.set(31, 1, 5, 'deadmeridian:metal_table', north='false', south='false', east='false', west='false')
    s.mod('computer_monitor', 31, 2, 5, 'west', lit='false')
    s.mod('scattered_papers', 29, 1, 5, 'east')
    s.mod('corpse_scientist', 28, 1, 5, 'south')
    s.mod('ceiling_lamp', 30, 4, 4, 'north')
    sign(s, 29, 2, z1 + 1, 'south')
    s.set(28, 2, z0, 'iron_bars')
    s.set(32, 2, z0, 'iron_bars')
    s.save(path, finish=False)


if __name__ == '__main__':
    research()
    nuclear()
    print('ok')
