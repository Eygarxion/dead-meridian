import json
import os
import sys

from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'res/assets/deadmeridian'
OUT = os.path.join(ROOT, 'textures/item')
MODELS = os.path.join(ROOT, 'models/item')

SPRITES = {
    'sulfuric_acid': ([
        '................',
        '......oooo......',
        '......oCCo......',
        '......oCCo......',
        '.....oGGGGo.....',
        '....oGgggggo....',
        '...oGgYYYYggo...',
        '...oGYyyyyYgo...',
        '..oGgLLLLLLggo..',
        '..oGgLkLLkLggo..',
        '..oGgLLkkLLggo..',
        '..oGyLkLLkLygo..',
        '..oGyLLLLLLyyo..',
        '..oGYyyyyyyyYo..',
        '...oooooooooo...',
        '................'], {'o': (40, 44, 38), 'C': (150, 110, 70), 'G': (210, 230, 220), 'g': (170, 200, 190), 'Y': (220, 230, 90), 'y': (190, 205, 60),
                             'L': (244, 236, 200), 'k': (210, 40, 30)}),
    'aramid_polymer': ([
        '................',
        '................',
        '....oooooooo....',
        '...oYYYYYYYYo...',
        '..oYyyyyyyyyYo..',
        '..oYyYYyyYYyyo..',
        '..oyyyyyyyyyyo..',
        '..oyYyyYYyyYyo..',
        '..oyyyyyyyyyyo..',
        '..oyyYYyyyYyyo..',
        '..oddyyyyyyddo..',
        '...oddddddddo...',
        '....oooooooo....',
        '................',
        '................',
        '................'], {'o': (90, 70, 20), 'Y': (252, 222, 110), 'y': (232, 188, 60), 'd': (180, 138, 36)}),
    'kevlar_fiber': ([
        '................',
        '.............o..',
        '............oYo.',
        '...........oYyo.',
        '..........oYyo..',
        '.........oYyo...',
        '...ooo..oYyo....',
        '..oYYYooYyo.....',
        '.oYyyyYYyo......',
        '.oYyddyyYo......',
        '.oYyddyyyo......',
        '..oYyyyyo.......',
        '...ooooo........',
        '................',
        '................',
        '................'], {'o': (96, 72, 20), 'Y': (250, 220, 104), 'y': (226, 184, 58), 'd': (176, 134, 34)}),
    'kevlar_fabric': ([
        '................',
        '................',
        '..oooooooooooo..',
        '..oYyYyYyYyYyo..',
        '..oyYyYyYyYyYo..',
        '..oYyYyYyYyYyo..',
        '..oyYyYyYyYyYo..',
        '..oYyYyYyYyYyo..',
        '..oyYyYyYyYyYo..',
        '..oYyYyYyYyYyo..',
        '..oyYyYyYyYyYo..',
        '..oYyYyYyYyYyo..',
        '..odddddddddd.o.',
        '..oooooooooooo..',
        '................',
        '................'], {'o': (90, 66, 18), 'Y': (240, 204, 90), 'y': (204, 160, 46), 'd': (150, 112, 28)}),
    'ballistic_plate': ([
        '................',
        '................',
        '...oooooooooo...',
        '..oSSSSSSSSSSo..',
        '..oSsssssssssSo.',
        '..oSsKKKKKKssSo.',
        '..oSsKkkkkKssSo.',
        '..oSssssssssSo..',
        '..oSssssssssSo..',
        '..oSsssssssssSo.',
        '..oSsssssssssSo.',
        '...oSsssssssSo..',
        '....oSsssssSo...',
        '.....oooooooo...',
        '................',
        '................'], {'o': (26, 28, 30), 'S': (96, 102, 92), 's': (66, 72, 62), 'K': (220, 216, 200), 'k': (40, 40, 40)}),
    'hmg_belt': ([
        '................',
        '................',
        '.b..b..b..b..b..',
        'bBbbBbbBbbBbbBb.',
        '.Y..Y..Y..Y..Y..',
        '.Y..Y..Y..Y..Y..',
        '.Y..Y..Y..Y..Y..',
        '.y..y..y..y..y..',
        '.y..y..y..y..y..',
        '.c..c..c..c..c..',
        '.c..c..c..c..c..',
        '.o..o..o..o..o..',
        '................',
        '................',
        '................',
        '................'], {'b': (56, 60, 52), 'B': (96, 100, 90), 'Y': (232, 190, 90), 'y': (196, 150, 60), 'c': (176, 120, 60), 'o': (110, 72, 34)}),
    'aa_shell': ([
        '................',
        '.......oo.......',
        '......oRRo......',
        '......oRro......',
        '.....oGGGGo.....',
        '.....oGggGo.....',
        '.....oGggGo.....',
        '.....oGggGo.....',
        '.....oYYYYo.....',
        '.....oYyyYo.....',
        '.....oYyyYo.....',
        '.....oYyyYo.....',
        '.....oYyyYo.....',
        '.....oddddo.....',
        '......oooo......',
        '................'], {'o': (30, 30, 26), 'R': (210, 60, 46), 'r': (160, 40, 30), 'G': (110, 120, 80), 'g': (80, 90, 58), 'Y': (236, 196, 96), 'y': (200, 156, 62), 'd': (140, 100, 40)}),
    'engagement_ring': ([
        '................',
        '................',
        '.......oo.......',
        '......oWDo......',
        '......oDdo......',
        '.......oo.......',
        '.....oYYYYo.....',
        '....oYyooyYo....',
        '...oYyo..oyYo...',
        '...oYo....oYo...',
        '...oYo....oYo...',
        '...oyYo..oYyo...',
        '....oyYYYYyo....',
        '.....oooooo.....',
        '................',
        '................'], {'o': (70, 50, 20), 'Y': (248, 214, 96), 'y': (200, 156, 50), 'W': (250, 252, 255), 'D': (180, 220, 240), 'd': (120, 170, 210)}),
}


def sprite(rows, palette):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.':
                px[x, y] = palette[ch] + (255,)
    return im


os.makedirs(OUT, exist_ok=True)
for name, (rows, pal) in SPRITES.items():
    assert all(len(r) == 16 for r in rows) and len(rows) == 16, name
    sprite(rows, pal).save(os.path.join(OUT, name + '.png'))
    with open(os.path.join(MODELS, name + '.json'), 'w') as f:
        json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'deadmeridian:item/' + name}}, f, indent=2)
    print(name)
