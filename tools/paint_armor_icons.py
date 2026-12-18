import os
import numpy as np
from PIL import Image

OUT = 'res/assets/deadmeridian/textures/item/armor'
CAMO = {
    'desert': [(196, 172, 124), (168, 140, 96), (140, 112, 76), (214, 196, 154)],
    'forest': [(84, 96, 60), (62, 74, 46), (104, 88, 62), (40, 46, 34)],
    'night': [(52, 56, 62), (38, 40, 46), (66, 70, 78), (28, 30, 34)],
}
SHAPES = {
    'helmet': [
        '................',
        '................',
        '................',
        '.....######.....',
        '...##########...',
        '..############..',
        '..############..',
        '.##############.',
        '.##############.',
        '.###SSSSSSSS###.',
        '.##S........S##.',
        '.#S..........S#.',
        '..............#.',
        '................',
        '................',
        '................'],
    'chestplate': [
        '................',
        '...###....###...',
        '..####....####..',
        '.######..######.',
        '.##############.',
        '.###PP####PP###.',
        '..##PP####PP##..',
        '..############..',
        '..###PP##PP###..',
        '..###PP##PP###..',
        '..############..',
        '..############..',
        '..SSSSSSSSSSSS..',
        '..############..',
        '................',
        '................'],
    'leggings': [
        '................',
        '..SSSSSSSSSSSS..',
        '..############..',
        '..############..',
        '..#####..#####..',
        '..#####..#####..',
        '..####....####..',
        '..#P##....##P#..',
        '..#P##....##P#..',
        '..####....####..',
        '..####....####..',
        '..####....####..',
        '..####....####..',
        '..####....####..',
        '................',
        '................'],
    'boots': [
        '................',
        '................',
        '................',
        '................',
        '...###....###...',
        '...###....###...',
        '...###....###...',
        '...###....###...',
        '...####...####..',
        '..#####..#####..',
        '.######.######..',
        '.BBBBBB.BBBBBB..',
        '................',
        '................',
        '................',
        '................'],
}


def paint(camo, piece, seed):
    rng = np.random.default_rng(seed)
    cols = [np.array(c, float) for c in CAMO[camo]]
    field = np.kron(rng.random((4, 4)), np.ones((4, 4))) * 0.6 + rng.random((16, 16)) * 0.4
    edges = np.quantile(field, [0.3, 0.6, 0.85])
    rows = SHAPES[piece]
    img = np.zeros((16, 16, 4))
    for y in range(16):
        for x in range(16):
            ch = rows[y][x]
            if ch == '.':
                continue
            if ch == '#':
                c = cols[int(np.digitize(field[y, x], edges))]
            elif ch == 'S':
                c = np.array([40, 38, 34], float) if camo != 'night' else np.array([20, 20, 22], float)
            elif ch == 'P':
                c = cols[1] * 0.8
            else:
                c = np.array([30, 28, 26], float)
            shade = 1.08 - 0.012 * y
            img[y, x, :3] = c * shade
            img[y, x, 3] = 255
    alpha = img[..., 3] > 0
    out = img.copy()
    for y in range(16):
        for x in range(16):
            if alpha[y, x]:
                continue
            near = any(0 <= y + dy < 16 and 0 <= x + dx < 16 and alpha[y + dy, x + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near:
                out[y, x] = (24, 22, 20, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


OUTFIT = {
    'police': {'base': (34, 44, 78), 'dark': (22, 28, 50), 'trim': (210, 180, 60), 'stripe': (230, 230, 230)},
    'firefighter': {'base': (176, 148, 86), 'dark': (120, 98, 54), 'trim': (230, 220, 60), 'stripe': (200, 204, 210)},
    'hazmat': {'base': (222, 196, 42), 'dark': (160, 140, 24), 'trim': (60, 62, 66), 'stripe': (40, 40, 44)},
}
HELMETS = {
    'police': ['................', '................', '................', '................', '....########....',
               '...##########...', '..####TTTT####..', '..############..', '..############..', '..DDDDDDDDDDDD..',
               '.DDDDDDDDDDDDDD.', '..DDDDDDDDDDDD..', '................', '................', '................', '................'],
    'firefighter': ['................', '................', '................', '.....######.....', '....##TT####....',
                    '...###TT#####...', '...###########..', '..############..', '..############..', '.DDDDDDDDDDDDDD..',
                    'DDDDDDDDDDDDDDDD', '.DDDDDDDDDDDDDD.', '................', '................', '................', '................'],
    'hazmat': ['................', '.....######.....', '....########....', '...##########...', '...#VVVVVVVV#...',
               '...#VVVVVVVV#...', '...#VVVVVVVV#...', '...##########...', '..TT###TT###TT..', '.TTT##TTTT##TTT.',
               '.TTT###TT###TTT.', '..TT########TT..', '....########....', '................', '................', '................'],
}


def outfit(name, piece):
    pal = OUTFIT[name]
    rows = HELMETS[name] if piece == 'helmet' else SHAPES[piece]
    rng = np.random.default_rng(len(name) * 7 + len(piece))
    img = np.zeros((16, 16, 4))
    for y in range(16):
        for x in range(16):
            ch = rows[y][x]
            if ch == '.':
                continue
            if ch == '#':
                c = np.array(pal['base'], float) * (0.94 + 0.1 * rng.random())
            elif ch in ('D', 'S'):
                c = np.array(pal['dark'], float)
            elif ch == 'T':
                c = np.array(pal['trim'], float)
            elif ch == 'V':
                c = np.array((150, 200, 220), float) * (1.1 if (x + y) % 3 == 0 else 0.9)
            elif ch == 'P':
                c = np.array(pal['dark'], float)
            else:
                c = np.array((30, 28, 26), float)
            img[y, x, :3] = c * (1.08 - 0.012 * y)
            img[y, x, 3] = 255
    if piece == 'chestplate':
        for x in range(2, 14):
            if img[9, x, 3]:
                img[9, x, :3] = pal['stripe']
            if name != 'police' and img[10, x, 3]:
                img[10, x, :3] = pal['trim']
        if name == 'police':
            img[5, 10, :3] = pal['trim']
            img[5, 11, :3] = pal['trim']
            img[6, 10, :3] = pal['trim']
    if piece == 'leggings' and name != 'police':
        for y in (10, 11):
            for x in range(16):
                if img[y, x, 3]:
                    img[y, x, :3] = pal['trim'] if y == 10 else pal['stripe']
    if piece == 'boots':
        for y in range(16):
            for x in range(16):
                if img[y, x, 3]:
                    img[y, x, :3] = (36, 34, 32) if name != 'hazmat' else (40, 44, 40)
    alpha = img[..., 3] > 0
    out = img.copy()
    for y in range(16):
        for x in range(16):
            if not alpha[y, x] and any(0 <= y + dy < 16 and 0 <= x + dx < 16 and alpha[y + dy, x + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y, x] = (24, 22, 20, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


JUGGERNAUT = {
    'helmet': ['................', '................', '.....######.....', '....########....', '...##########...',
               '..############..', '..#VVVVVVVVVV#..', '..DDDDDDDDDDDD..', '..############..', '..##DD####DD##..',
               '...##########...', '...#DDDDDDDD#...', '....########....', '................', '................', '................'],
    'chestplate': ['................', '.####......####.', '######DDDD######', '######DDDD######', '.DDD########DDD.',
                   '..##########TT..', '..############..', '..####DDDD####..', '..############..', '..##DDDDDDDD##..',
                   '..############..', '..DD########DD..', '...##########...', '................', '................', '................'],
    'leggings': ['................', '..SSSSSSSSSSSS..', '..SSSSTTTSSSSS..', '..############..', '..#####..#####..',
                 '..#####..#####..', '..##D#....#D##..', '..##D#....#D##..', '..KKKK....KKKK..', '..KKKK....KKKK..',
                 '..####....####..', '..####....####..', '..SSSS....SSSS..', '................', '................', '................'],
    'boots': ['................', '................', '................', '................', '...###....###...',
              '...###....###...', '...SSS....SSS...', '...###....###...', '..####...####...', '.#####..#####...',
              '.######.######..', '.BBBBBB.BBBBBB..', '................', '................', '................', '................'],
}


def juggernaut(piece):
    base, dark, strap = np.array((56, 59, 63), float), np.array((36, 38, 42), float), np.array((40, 38, 34), float)
    rng = np.random.default_rng(1900 + len(piece))
    rows = JUGGERNAUT[piece]
    img = np.zeros((16, 16, 4))
    for y in range(16):
        for x in range(16):
            ch = rows[y][x]
            if ch == '.':
                continue
            if ch == '#':
                c = base * (0.92 + 0.12 * rng.random())
            elif ch == 'D':
                c = dark
            elif ch == 'K':
                c = base * 1.12
            elif ch == 'S':
                c = strap
            elif ch == 'T':
                c = np.array((120, 118, 112), float)
            elif ch == 'V':
                c = np.array((62, 82, 88), float) * (1.25 if x in (4, 5) else 1.0)
            else:
                c = np.array((24, 24, 26), float)
            img[y, x, :3] = c * (1.08 - 0.012 * y)
            img[y, x, 3] = 255
    alpha = img[..., 3] > 0
    out = img.copy()
    for y in range(16):
        for x in range(16):
            if not alpha[y, x] and any(0 <= y + dy < 16 and 0 <= x + dx < 16 and alpha[y + dy, x + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y, x] = (20, 20, 22, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


for name in OUTFIT:
    for piece in SHAPES:
        outfit(name, piece).save(os.path.join(OUT, '%s_%s.png' % (name, piece)))
for i, camo in enumerate(CAMO):
    for j, piece in enumerate(SHAPES):
        paint(camo, piece, 100 + i * 10 + j).save(os.path.join(OUT, '%s_%s.png' % (camo, piece)))
for piece in JUGGERNAUT:
    juggernaut(piece).save(os.path.join(OUT, 'juggernaut_%s.png' % piece))
print('ok')
