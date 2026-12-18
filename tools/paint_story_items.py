import json
import os
import numpy as np
from PIL import Image

TEX = 'res/assets/deadmeridian/textures/item'
MOD = 'res/assets/deadmeridian/models/item'
DNA = {'meltdown': (120, 230, 60), 'bulwark': (200, 200, 190), 'abomination': (190, 30, 30), 'drifter': (160, 90, 220),
       'runaway': (230, 150, 40), 'brood_mother': (230, 110, 160), 'subject_zero': (40, 210, 220)}

VIAL = [
    '......####......',
    '.....#cccc#.....',
    '.....#CCCC#.....',
    '......#gg#......',
    '......#gg#......',
    '.....#gggg#.....',
    '....#gwLLLg#....',
    '....#gLLLLL#....',
    '....#gLLHLL#....',
    '....#gLHLHL#....',
    '....#gLLHLL#....',
    '....#gLHLHL#....',
    '....#gLLLLL#....',
    '....#gDDDDD#....',
    '.....#####......',
    '................']

FILE = [
    '................',
    '..########......',
    '.#mmmmmmmm#####.',
    '.#MMMMMMMMMMMMM#',
    '.#MppppppppppMM#',
    '.#MpttttttttpMM#',
    '.#MppppppppppMM#',
    '.#MpRRRRRRRpMMM#',
    '.#MpRrrrrrRpMMM#',
    '.#MpRRRRRRRpMMM#',
    '.#MpttttttppMMM#',
    '.#MppppppppppMM#',
    '.#MMMMMMMMMMMMM#',
    '.#mmmmmmmmmmmmm#',
    '..#############.',
    '................']

SYRINGE = [
    '..............#.',
    '.............#n.',
    '............#n..',
    '...........###..',
    '..........#gL#..',
    '.........#gLL#..',
    '........#gLLL#..',
    '.......#gLLw#...',
    '......#gLLw#....',
    '.....#gLLL#.....',
    '....#gLLL#......',
    '...####L#.......',
    '..#pp###........',
    '.#pp#...........',
    '#pp#............',
    '##..............']


def paint(rows, colors):
    img = np.zeros((16, 16, 4), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colors:
                img[y, x, :3] = colors[ch]
                img[y, x, 3] = 255
    return Image.fromarray(img, 'RGBA')


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def model(name, parent='minecraft:item/generated'):
    if parent == 'egg':
        json.dump({'parent': 'minecraft:item/template_spawn_egg'}, open(os.path.join(MOD, name + '.json'), 'w'), indent=2)
        return
    json.dump({'parent': parent, 'textures': {'layer0': 'deadmeridian:item/' + name}}, open(os.path.join(MOD, name + '.json'), 'w'), indent=2)


for boss, c in DNA.items():
    colors = {'#': (30, 32, 36), 'c': (150, 150, 156), 'C': (110, 110, 116), 'g': (190, 214, 220), 'w': (240, 250, 252),
              'L': c, 'H': shade(c, 1.45), 'D': shade(c, 0.6)}
    paint(VIAL, colors).save(os.path.join(TEX, 'dna_%s.png' % boss))
    model('dna_' + boss)

paint(FILE, {'#': (40, 30, 22), 'm': (150, 120, 70), 'M': (196, 164, 106), 'p': (236, 232, 218), 't': (120, 120, 120),
             'R': (190, 30, 30), 'r': (240, 230, 220)}).save(os.path.join(TEX, 'classified_file.png'))
model('classified_file')
paint(SYRINGE, {'#': (40, 44, 50), 'n': (200, 204, 210), 'g': (200, 224, 230), 'L': (70, 220, 230), 'w': (220, 252, 255),
                'p': (210, 210, 214)}).save(os.path.join(TEX, 'meridian_serum.png'))
model('meridian_serum')
model('professor_spawn_egg', 'egg')
print('ok')
