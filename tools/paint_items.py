import sys
from PIL import Image

OUT = sys.argv[1]

CANS = {
    'tuna': ((52, 110, 170), (232, 236, 240), 'fish', (206, 178, 150)),
    'sardines': ((214, 170, 52), (60, 70, 96), 'fish', (150, 138, 120)),
    'beans': ((176, 58, 40), (240, 214, 160), 'bean', (168, 84, 50)),
    'corn': ((46, 120, 62), (244, 210, 64), 'corn', (238, 206, 72)),
    'peaches': ((236, 150, 62), (250, 230, 190), 'peach', (246, 172, 90)),
    'stew': ((96, 60, 40), (226, 196, 140), 'meat', (122, 70, 46)),
    'tomato_soup': ((200, 40, 40), (250, 244, 232), 'tomato', (186, 52, 36)),
    'luncheon_meat': ((40, 60, 120), (230, 90, 70), 'meat', (214, 130, 120)),
    'peas': ((94, 150, 48), (236, 240, 220), 'pea', (120, 170, 60)),
}

METAL = [(78, 82, 90), (130, 136, 146), (176, 182, 190), (214, 220, 226), (240, 244, 248)]
OUTLINE = (40, 42, 48)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def blank():
    return Image.new('RGBA', (16, 16), (0, 0, 0, 0))


def body_col(x):
    return [0.62, 0.78, 0.9, 1.0, 1.06, 1.08, 1.04, 0.98, 0.92, 0.84, 0.74][x]


def can(label, accent, motif, food, opened):
    im = blank()
    px = im.load()
    x0, x1 = 3, 13
    top, bottom = 4, 14
    for x in range(x0, x1 + 1):
        for y in range(top + 1, bottom + 1):
            k = body_col(x - x0)
            if y in (top + 1, bottom - 1):
                c = shade(METAL[2], k)
            elif y == bottom:
                c = shade(METAL[1], k)
            elif top + 2 <= y <= bottom - 2:
                c = shade(label, k)
                if y == top + 2 or y == bottom - 2:
                    c = shade(accent, k * 0.95)
            else:
                c = shade(METAL[2], k)
            px[x, y] = c + (255,)
    for x in range(x0, x1 + 1):
        px[x, bottom + 1] = OUTLINE + (255,) if x0 < x < x1 else (0, 0, 0, 0)
    for y in range(top + 1, bottom + 1):
        px[x0 - 1, y] = OUTLINE + (255,)
        px[x1 + 1, y] = OUTLINE + (255,)
    for x in range(x0, x1 + 1):
        edge = x in (x0, x1)
        px[x, top] = (METAL[4] if not edge else METAL[2]) + (255,)
        px[x, top - 1] = OUTLINE + (255,) if not edge else (0, 0, 0, 0)
    px[x0 - 1, top] = OUTLINE + (255,)
    px[x1 + 1, top] = OUTLINE + (255,)
    for x in range(x0 + 1, x1):
        px[x, top + 1] = (METAL[3] if opened is False else METAL[1]) + (255,)
    if opened:
        for x in range(x0 + 1, x1):
            px[x, top + 1] = shade(food, 0.8) + (255,)
            px[x, top] = shade(food, 1.05 if (x * 7) % 3 else 0.85) + (255,)
        px[x0, top] = METAL[3] + (255,)
        px[x1, top] = METAL[3] + (255,)
        rows = {0: (6, 10), 1: (5, 11), 2: (5, 11)}
        for y, (a, b) in rows.items():
            for x in range(a, b + 1):
                edge = x in (a, b) or y == 0
                px[x, y] = OUTLINE + (255,) if edge else (METAL[4] if (x + y) % 3 == 0 else METAL[3]) + (255,)
        px[6, 3] = METAL[1] + (255,)
        px[7, 3] = METAL[2] + (255,)
    else:
        px[6, top] = METAL[2] + (255,)
        px[7, top] = METAL[1] + (255,)
        px[8, top] = METAL[2] + (255,)
    cx, cy = 8, 9
    pal = {'fish': [(cx - 2, cy), (cx - 1, cy - 1), (cx - 1, cy), (cx - 1, cy + 1), (cx, cy), (cx + 1, cy - 1), (cx + 1, cy + 1), (cx, cy - 1), (cx, cy + 1)],
           'bean': [(cx - 1, cy), (cx, cy - 1), (cx, cy), (cx + 1, cy), (cx + 1, cy + 1), (cx - 2, cy + 1)],
           'corn': [(cx, cy - 1), (cx, cy), (cx, cy + 1), (cx - 1, cy), (cx + 1, cy), (cx - 1, cy + 1), (cx + 1, cy - 1)],
           'peach': [(cx - 1, cy), (cx, cy), (cx, cy - 1), (cx - 1, cy + 1), (cx, cy + 1), (cx + 1, cy), (cx + 1, cy - 1)],
           'meat': [(cx - 1, cy), (cx, cy), (cx + 1, cy), (cx - 1, cy + 1), (cx, cy + 1), (cx + 1, cy + 1), (cx - 2, cy + 1)],
           'tomato': [(cx - 1, cy), (cx, cy), (cx + 1, cy), (cx, cy - 1), (cx - 1, cy + 1), (cx, cy + 1), (cx + 1, cy + 1)],
           'pea': [(cx - 2, cy), (cx, cy), (cx + 2, cy), (cx - 1, cy + 1), (cx + 1, cy + 1)]}[motif]
    badge = accent
    for x in range(cx - 3, cx + 4):
        for y in range(cy - 2, cy + 3):
            if abs(x - cx) + abs(y - cy) <= 4:
                px[x, y] = shade(badge, body_col(x - x0)) + (255,)
    for x, y in pal:
        px[x, y] = shade(food, body_col(x - x0) * 1.05) + (255,)
    if motif == 'fish':
        px[cx - 1, cy - 1 if False else cy] = shade(food, 0.6) + (255,)
        px[cx + 2, cy - 1] = shade(food, 0.9) + (255,)
        px[cx + 2, cy + 1] = shade(food, 0.9) + (255,)
    if motif == 'peach' or motif == 'tomato':
        px[cx, cy - 2] = (70, 130, 50, 255)
    if motif == 'corn':
        px[cx + 1, cy + 1] = (90, 150, 60, 255)
        px[cx - 1, cy - 1] = (90, 150, 60, 255)
    px[x1 - 1, top + 3] = shade(METAL[4], 1.0) + (200,)
    return im


def antidote():
    im = blank()
    px = im.load()
    glass = (190, 220, 230)
    liquid = [(70, 200, 170), (90, 226, 190), (140, 246, 214)]
    for y in range(5, 15):
        for x in range(5, 11):
            edge = x in (5, 10) or y == 14
            if edge:
                px[x, y] = (60, 80, 92, 255)
            elif y >= 7:
                c = liquid[0] if x == 6 else liquid[2] if x == 9 else liquid[1]
                if y == 7:
                    c = shade(c, 1.15)
                px[x, y] = c + (255,)
            else:
                px[x, y] = glass + (150,)
    for y in range(9, 13):
        for x in range(6, 10):
            px[x, y] = (238, 238, 232, 255)
    px[7, 10] = (200, 40, 40, 255)
    px[8, 10] = (200, 40, 40, 255)
    px[7, 11] = (200, 40, 40, 255)
    px[8, 11] = (200, 40, 40, 255)
    px[7, 9] = (200, 40, 40, 255)
    px[8, 12] = (200, 40, 40, 255)
    px[6, 10] = (200, 40, 40, 255)
    px[9, 11] = (200, 40, 40, 255)
    for x in range(6, 10):
        px[x, 4] = (60, 64, 72, 255)
        px[x, 3] = (110, 116, 128, 255)
        px[x, 2] = (150, 156, 168, 255)
    px[5, 3] = (40, 42, 48, 255)
    px[10, 3] = (40, 42, 48, 255)
    px[5, 2] = (40, 42, 48, 255)
    px[10, 2] = (40, 42, 48, 255)
    for x in range(6, 10):
        px[x, 1] = (40, 42, 48, 255)
    px[7, 2] = (200, 206, 214, 255)
    px[9, 8] = (230, 255, 250, 255)
    px[9, 13] = shade(liquid[1], 0.8) + (255,)
    return im


def opener():
    im = blank()
    px = im.load()
    red = [(120, 24, 24), (168, 36, 34), (206, 60, 52)]
    steel = [(84, 88, 98), (150, 156, 168), (208, 214, 222), (240, 244, 248)]
    for i in range(7):
        x, y = 2 + i, 13 - i
        px[x, y] = red[1] + (255,)
        px[x + 1, y] = red[2] + (255,)
        px[x, y + 1] = red[0] + (255,)
        if i > 0:
            px[x - 1, y + 1] = (40, 20, 20, 255) if i % 2 else red[0] + (255,)
    for i in range(6):
        x, y = 4 + i, 14 - i
        px[x, y] = red[0] + (255,)
        px[x + 1, y] = red[1] + (255,)
    for x, y, c in [(9, 6, 2), (10, 5, 3), (11, 4, 2), (10, 6, 1), (11, 5, 2), (12, 4, 1), (12, 3, 2), (13, 3, 3), (13, 2, 1), (11, 6, 1), (12, 5, 1)]:
        px[x, y] = steel[c] + (255,)
    for x, y in [(13, 4), (14, 3), (14, 2), (12, 2)]:
        px[x, y] = (40, 42, 48, 255)
    px[10, 7] = steel[1] + (255,)
    px[9, 7] = steel[0] + (255,)
    px[11, 7] = (40, 42, 48, 255)
    px[10, 4] = (40, 42, 48, 255)
    px[3, 13] = (230, 120, 110, 255)
    return im


antidote().save(f'{OUT}/antidote.png')
opener().save(f'{OUT}/can_opener.png')
for name, (label, accent, motif, food) in CANS.items():
    can(label, accent, motif, food, False).save(f'{OUT}/canned_{name}.png')
    can(label, accent, motif, food, True).save(f'{OUT}/opened_{name}.png')


def sprite(rows, palette):
    im = blank()
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.':
                px[x, y] = palette[ch] + (255,)
    return im


SUPPLIES = {
    'bandage': ([
        '................',
        '................',
        '.....oooooo.....',
        '....owWWWWwo....',
        '...owWwwwwWwo...',
        '...oWwgggggwo...',
        '..owWgoooogWwo..',
        '..oWwgo..ogwWo..',
        '..oWwgo..ogwWo..',
        '..owWgoooogWwo..',
        '...oWwgggggwo...',
        '...owWwwwwWwo.ff',
        '....owWWWWwo.fWf',
        '.....oooooo.fWWf',
        '............fff.',
        '................'], {'o': (60, 56, 50), 'W': (244, 240, 228), 'w': (214, 206, 186), 'g': (170, 160, 140), 'f': (120, 112, 96)}),
    'first_aid_kit': ([
        '................',
        '......oooo......',
        '.....o....o.....',
        '..oooooooooooo..',
        '.oRRRRRRRRRRRRo.',
        '.oRrrrrrrrrrrRo.',
        '.oRrrrrWWrrrrRo.',
        '.oRrrrrWWrrrrRo.',
        '.oRrrWWWWWWrrRo.',
        '.oRrrWWWWWWrrRo.',
        '.oRrrrrWWrrrrRo.',
        '.oRrrrrWWrrrrRo.',
        '.oRrrrrrrrrrrRo.',
        '.oddddddddddddo.',
        '..oooooooooooo..',
        '................'], {'o': (52, 24, 24), 'R': (214, 64, 56), 'r': (186, 42, 38), 'W': (246, 244, 238), 'd': (130, 30, 28)}),
    'painkillers': ([
        '................',
        '.....oooooo.....',
        '.....oWWWWo.....',
        '.....oWwwWo.....',
        '....oooooooo....',
        '....oOOOOOOo....',
        '....oOOOOOoo....',
        '....oLLLLLLo....',
        '....oLrrLLLo....',
        '....oLLLLLLo....',
        '....oLkkkkLo....',
        '....oLLLLLLo....',
        '....oOOOOOOo....',
        '....oOOOOOoo....',
        '.....oooooo.....',
        '................'], {'o': (60, 36, 20), 'W': (246, 246, 240), 'w': (200, 200, 196), 'O': (222, 128, 40), 'L': (240, 236, 222), 'r': (200, 50, 44), 'k': (90, 90, 96)}),
    'energy_drink': ([
        '................',
        '.......ooo......',
        '......oSSSo.....',
        '.....oSSSSSo....',
        '.....oKKKKKo....',
        '.....oKgKKKo....',
        '.....oKggKKo....',
        '.....oKKggKo....',
        '.....oKKKggo....',
        '.....oKKggKo....',
        '.....oKggKKo....',
        '.....oKgKKKo....',
        '.....oKKKKKo....',
        '.....oSSSSSo....',
        '......ooooo.....',
        '................'], {'o': (30, 32, 36), 'S': (176, 182, 190), 'K': (40, 44, 52), 'g': (140, 236, 60)}),
    'iodine_pills': ([
        '................',
        '................',
        '..oooooooooooo..',
        '..oSSSSSSSSSSo..',
        '..oSbbSbbSbbSo..',
        '..oSbBSbBSbBSo..',
        '..oSSSSSSSSSSo..',
        '..oSbbSbbSbbSo..',
        '..oSbBSbBS..So..',
        '..oSSSSSSSSSSo..',
        '..oyyyyyyyyyyo..',
        '..oyKyyKKyyKyo..',
        '..oyyyyyyyyyyo..',
        '..oooooooooooo..',
        '................',
        '................'], {'o': (40, 42, 48), 'S': (196, 202, 210), 'b': (200, 200, 220), 'B': (150, 160, 200), 'y': (232, 196, 40), 'K': (30, 30, 30)}),
}
for name, (rows, pal) in SUPPLIES.items():
    sprite(rows, pal).save(f'{OUT}/{name}.png')
