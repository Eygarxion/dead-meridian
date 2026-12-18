import sys

import numpy as np
from PIL import Image

from paint import Painter, cloth, drip, faces, flat, flesh, gash, skin

FONT = {
    'P': ['111', '101', '111', '100', '100'],
    'O': ['111', '101', '101', '101', '111'],
    'L': ['100', '100', '100', '100', '111'],
    'I': ['1', '1', '1', '1', '1'],
    'C': ['111', '100', '100', '100', '111'],
    'E': ['111', '100', '110', '100', '111'],
}
SIDES = ('front', 'back', 'west', 'east')
EDGE_LIGHT = (62, 70, 92)
EDGE_DARK = (12, 13, 18)
WORN = (92, 100, 116)
STEEL = (112, 120, 132)
WEB = (15, 15, 18)
WHITE = (236, 236, 230)


def armor(base, var=10, scuff=0.02):
    base = np.array(base, dtype=float)

    def material(p, x, y, w, h, face):
        n = p.big[y:y + h, x:x + w]
        f = p.fine[y:y + h, x:x + w]
        rgb = base[None, None, :] + ((f - 0.5) * var + (n - 0.5) * var * 0.6)[..., None]
        gloss = np.linspace(1.18, 0.9, h)[:, None] if face in SIDES else np.ones((h, 1))
        rgb = rgb * gloss[..., None]
        scratch = p.rng.random((h, w)) < scuff
        rgb[scratch] = rgb[scratch] * 0.5 + np.array([120, 124, 130]) * 0.5
        return rgb

    return material


def mixed(top, bottom, split):
    def material(p, x, y, w, h, face):
        a = top(p, x, y, w, h, face)
        b = bottom(p, x, y, w, h, face)
        if face == 'top':
            return a
        if face == 'bottom':
            return b
        rows = np.arange(h)[:, None, None]
        edge = split + (p.fine[y:y + h, x:x + w][..., None] - 0.5) * 3.0
        return np.where(rows < edge, a, b)

    return material


def text(img, x, y, word, color):
    cx = x
    for ch in word:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    img[y + gy, cx + gx, :3] = color
                    img[y + gy, cx + gx, 3] = 255
        cx += len(glyph[0]) + 1


def word_width(word):
    return sum(len(FONT[ch][0]) + 1 for ch in word) - 1


p = Painter(sys.argv[1], 77)


def rim(c, sides=SIDES, light=EDGE_LIGHT, dark=EDGE_DARK, top=0.55, bottom=0.6):
    if c.get('shared'):
        return
    for face in sides:
        x, y, w, h = faces(c)[face]
        if h < 2:
            continue
        for fx in range(w):
            p.blend(c, face, fx, 0, light, top)
            p.blend(c, face, fx, h - 1, dark, bottom)


def chips(c, face, count, color=WORN, strength=0.45):
    if c.get('shared'):
        return
    x, y, w, h = faces(c)[face]
    for _ in range(count):
        side = p.rng.integers(0, 4)
        fx = int(p.rng.integers(0, w))
        fy = int(p.rng.integers(0, h))
        if side == 0:
            fy = 0
        elif side == 1:
            fy = h - 1
        elif side == 2:
            fx = 0
        else:
            fx = w - 1
        p.blend(c, face, fx, fy, color, strength)


def line(c, face, row, color, t=1.0, start=0, end=None):
    x, y, w, h = faces(c)[face]
    for fx in range(start, w if end is None else end):
        p.blend(c, face, fx, row, color, t)


def column(c, face, col, color, t=1.0, start=0, end=None):
    x, y, w, h = faces(c)[face]
    for fy in range(start, h if end is None else end):
        p.blend(c, face, col, fy, color, t)


def pouch(c, body, flap=(46, 54, 78)):
    p.fill(c, body)
    rim(c, top=0.3, bottom=0.5)
    x, y, w, h = faces(c)['front']
    line(c, 'front', 1, flap, 0.75)
    p.px(c, 'front', w // 2, 1, STEEL)


hide = skin((122, 134, 112), var=30, blotch=(92, 104, 84), blotch_amount=0.4, veins=(78, 58, 84), sores=0.02, alt=(136, 140, 118))
navy = cloth((35, 43, 68), var=12, stain=(24, 24, 30), stain_amount=0.3, blood=0.2, tear=0.2, under=hide)
navy_dark = cloth((27, 32, 50), var=12, stain=(18, 18, 24), stain_amount=0.25, blood=0.12)
plate = armor((27, 30, 41))
plate_lit = armor((33, 37, 51), var=8, scuff=0.06)
gloss = armor((21, 23, 31), var=8, scuff=0.03)
leather = flat((25, 23, 23), var=10)
webbing = flat(WEB, var=6)
rubber = flat((14, 14, 15), var=5)
rot = flesh((120, 56, 52))
maw = flat((44, 14, 15), var=10)

thigh = p.cube('right_leg', 0)
p.fill(thigh, navy)
holster = p.cube('right_leg', 1)
p.fill(holster, leather)
rim(holster, top=0.25, bottom=0.5)
line(holster, 'west', 1, (58, 54, 52), 0.8)
p.px(holster, 'west', 1, 1, STEEL)
thigh_guard = p.cube('right_leg', 2)
p.fill(thigh_guard, plate)
rim(thigh_guard)
line(thigh_guard, 'front', 2, EDGE_DARK, 0.7)
chips(thigh_guard, 'front', 3)

shin = p.cube('right_shin', 0)
p.fill(shin, navy)
knee = p.cube('right_shin', 1)
p.fill(knee, plate)
rim(knee)
knee_cap = p.cube('right_shin', 3)
p.fill(knee_cap, plate_lit)
rim(knee_cap, top=0.75)
p.px(knee_cap, 'front', 2, 1, WORN)
chips(knee_cap, 'front', 2)
boot = p.cube('right_shin', 2)
p.fill(boot, leather)
x, y, w, h = faces(boot)['front']
for fx in range(w):
    p.px(boot, 'front', fx, h - 1, (10, 10, 11))
for face in ('west', 'east', 'back'):
    line(boot, face, 2, (10, 10, 11), 0.9)
cuff = p.cube('right_shin', 4)
p.fill(cuff, leather)
rim(cuff, light=(60, 58, 60), top=0.5, bottom=0.5)
x, y, w, h = faces(cuff)['front']
for fx in range(1, w - 1, 2):
    p.px(cuff, 'front', fx, 1, (84, 84, 88))
toe = p.cube('right_shin', 5)
p.fill(toe, rubber)
rim(toe, light=(52, 52, 56), top=0.6, bottom=0.3)

p.fill(p.cube('body', 0), navy)
belt = p.cube('body', 1)
p.fill(belt, leather)
x, y, w, h = faces(belt)['front']
for fx in (w // 2 - 1, w // 2):
    p.px(belt, 'front', fx, 0, (176, 178, 182))
    p.px(belt, 'front', fx, 1, (140, 142, 146))
for face in ('west', 'east', 'back'):
    line(belt, face, 0, (52, 48, 46), 0.6)
pouch(p.cube('body', 2), navy_dark)
pouch(p.cube('body', 3), navy_dark)
baton = p.cube('body', 4)
p.fill(baton, gloss)
line(baton, 'west', 1, (60, 60, 66), 0.9)
line(baton, 'east', 1, (60, 60, 66), 0.9)
pouch(p.cube('body', 5), navy_dark)

chest = p.cube('torso', 0)
p.fill(chest, navy)
gash(p, chest, 'west', 2, 6, 6, horizontal=False)
for face in ('west', 'east'):
    for row in (5, 9):
        line(chest, face, row, WEB, 0.85)
        line(chest, face, row + 1, WEB, 0.35)
    x, y, w, h = faces(chest)[face]
    p.px(chest, face, w // 2, 5, STEEL)
    p.px(chest, face, w // 2, 9, STEEL)

front_plate = p.cube('torso', 1)
back_plate = p.cube('torso', 2)
for c, face in ((front_plate, 'front'), (back_plate, 'back')):
    p.fill(c, plate)
    rim(c)
    x, y, w, h = faces(c)[face]
    for fy in range(1, 5):
        for fx in range(1, w - 1):
            p.blend(c, face, fx, fy, (17, 19, 27), 0.85)
    line(c, face, 5, EDGE_LIGHT, 0.35, 1, w - 1)
    column(c, face, 0, EDGE_LIGHT, 0.3)
    column(c, face, w - 1, EDGE_DARK, 0.4)
    for fx in (1, w - 2):
        p.px(c, face, fx, h - 2, WORN)
    chips(c, face, 3, strength=0.4)
gash(p, front_plate, 'front', 8, 8, 4)

yoke = p.cube('torso', 3)
p.fill(yoke, mixed(plate, navy_dark, 1))
rim(yoke, top=0.4, bottom=0.3)
p.fill(p.cube('torso', 4), hide)

for index, face in ((5, 'front'), (6, 'back')):
    c = p.cube('torso', index)
    p.fill(c, plate_lit)
    rim(c)
    x, y, w, h = faces(c)[face]
    for fx in (1, w - 2):
        p.px(c, face, fx, 1, WORN)
    chips(c, face, 3)

for index in (7, 8, 9):
    c = p.cube('torso', index)
    pouch(c, navy_dark)
    column(c, 'front', 0, EDGE_DARK, 0.5)

for index in (10, 11):
    c = p.cube('torso', index)
    p.fill(c, webbing)
    x, y, w, h = faces(c)['top']
    for fy in range(1, h, 3):
        for fx in range(w):
            p.blend(c, 'top', fx, fy, (48, 50, 58), 0.7)
    line(c, 'front', 0, (48, 50, 58), 0.7)
    line(c, 'back', 0, (48, 50, 58), 0.7)
    p.px(c, 'front', 1, 1, STEEL)

radio = p.cube('torso', 12)
p.fill(radio, flat((18, 19, 22), var=6))
rim(radio, light=(70, 74, 84), top=0.5, bottom=0.4)
p.px(radio, 'front', 0, 1, STEEL)
p.px(radio, 'front', 1, 2, (70, 74, 84))
p.px(radio, 'front', 0, 3, (70, 74, 84))
p.px(radio, 'front', 1, 3, (70, 74, 84))
pouch(p.cube('torso', 13), navy_dark)

skull = p.cube('head', 0)
p.fill(skull, hide)
x, y, w, h = faces(skull)['front']
for fx in range(1, w - 1):
    p.px(skull, 'front', fx, h - 1, (58, 22, 22) if fx in (3, 6) else (206, 196, 160))
for face in ('west', 'east'):
    fx0, fy0, fw, fh = faces(skull)[face]
    column(skull, face, fw // 2 + 1, WEB, 0.9, fh - 2, fh)
x, y, w, h = faces(skull)['bottom']
p.img[y:y + h, x:x + w, :3] = maw(p, x, y, w, h, 'bottom')
for fx in range(1, w - 1, 2):
    p.px(skull, 'bottom', fx, h - 1, (206, 196, 160))

helmet = p.cube('head', 1)
p.fill(helmet, gloss)
rim(helmet, light=(78, 88, 110), top=0.45, bottom=0.5)
x, y, w, h = faces(helmet)['back']
for fx in range(1, w - 1):
    p.px(helmet, 'back', fx, h - 2, (214, 214, 210))
x, y, w, h = faces(helmet)['top']
for fx in range(2, 4):
    p.blend(helmet, 'top', fx, h - 3, (88, 98, 120), 0.6)
chips(helmet, 'west', 3)
chips(helmet, 'east', 3)

visor = p.cube('head', 2)
p.fill(visor, armor((52, 60, 70), var=6, scuff=0.0))
x, y, w, h = faces(visor)['front']
for fx, fy in ((1, 0), (2, 1), (3, 1), (4, 2), (6, 0), (7, 1)):
    p.px(visor, 'front', fx, fy, (150, 160, 168))
for fx in range(w):
    p.blend(visor, 'front', fx, h - 1, (20, 22, 28), 0.7)
p.px(visor, 'front', 4, 1, (26, 28, 34))
for ex in (2, 6):
    p.px(visor, 'front', ex, 1, (255, 60, 40))
    p.px(visor, 'front', ex, 1, (255, 70, 46), alpha=230, glow=True)
neck_guard = p.cube('head', 3)
p.fill(neck_guard, gloss)
rim(neck_guard, light=(70, 78, 98), top=0.3, bottom=0.5)
line(neck_guard, 'back', 1, EDGE_DARK, 0.6)

nape = p.cube('head', 4)
p.fill(nape, hide)
x, y, w, h = faces(nape)['front']
p.img[y:y + h, x:x + w, :3] = maw(p, x, y, w, h, 'front') * 0.7
for face in ('west', 'east'):
    column(nape, face, 0, WEB, 0.9)

for index in (5, 6):
    c = p.cube('head', index)
    p.fill(c, gloss)
    rim(c, light=(78, 88, 110), top=0.5, bottom=0.5)
    for face in ('west', 'east'):
        p.px(c, face, 1, 1, (12, 12, 15))
        p.px(c, face, 2, 1, (12, 12, 15))
        p.px(c, face, 1, 2, (12, 12, 15))
        p.px(c, face, 2, 2, (40, 44, 54))

brim = p.cube('head', 7)
p.fill(brim, armor((40, 46, 58), var=6, scuff=0.04))
rim(brim, light=(120, 132, 150), top=0.5, bottom=0.6)
x, y, w, h = faces(brim)['front']
p.px(brim, 'front', 0, 1, STEEL)
p.px(brim, 'front', w - 1, 1, STEEL)
crest = p.cube('head', 8)
p.fill(crest, gloss)
x, y, w, h = faces(crest)['top']
for fy in range(h):
    p.blend(crest, 'top', 1, fy, (70, 80, 100), 0.5)

jaw = p.cube('jaw', 0)
p.fill(jaw, hide)
x, y, w, h = faces(jaw)['front']
for fx in range(1, w - 1):
    p.px(jaw, 'front', fx, 0, (198, 188, 152) if fx in (2, 5) else (50, 17, 18))
drip(p, jaw, 'front', 2, 1, 1)
drip(p, jaw, 'front', 5, 1, 1)
x, y, w, h = faces(jaw)['top']
p.img[y:y + h, x:x + w, :3] = maw(p, x, y, w, h, 'top')
for fx in range(0, w, 2):
    p.px(jaw, 'top', fx, h - 1, (198, 188, 152))
x, y, w, h = faces(jaw)['back']
p.img[y:y + h, x:x + w, :3] = maw(p, x, y, w, h, 'back') * 0.7
for face in ('west', 'east'):
    fx0, fy0, fw, fh = faces(jaw)[face]
    back_col = fw - 1 if face == 'west' else 0
    column(jaw, face, back_col, WEB, 0.9)

p.fill(p.cube('right_arm', 0), mixed(navy, hide, 4))
pauldron = p.cube('right_arm', 1)
p.fill(pauldron, plate)
rim(pauldron)
chips(pauldron, 'west', 4)
chips(pauldron, 'front', 3)
x, y, w, h = faces(pauldron)['west']
p.px(pauldron, 'west', 1, h - 2, WORN)
p.px(pauldron, 'west', w - 2, h - 2, WORN)
cap = p.cube('right_arm', 2)
p.fill(cap, plate_lit)
rim(cap, top=0.7, bottom=0.6)
x, y, w, h = faces(cap)['top']
for fy in range(1, h - 1):
    p.blend(cap, 'top', 1, fy, EDGE_LIGHT, 0.55)
chips(cap, 'top', 3)
lame = p.cube('right_arm', 3)
p.fill(lame, plate)
rim(lame, top=0.35, bottom=0.7)
x, y, w, h = faces(lame)['west']
for fx in (1, w - 2):
    p.px(lame, 'west', fx, 1, WORN)
chips(lame, 'west', 2)

p.fill(p.cube('right_forearm', 0), hide)
bracer = p.cube('right_forearm', 1)
p.fill(bracer, plate)
rim(bracer)
chips(bracer, 'west', 2)
glove = p.cube('right_hand', 0)
p.fill(glove, leather)
line(glove, 'front', 0, (50, 46, 46), 0.7)
line(glove, 'back', 0, (50, 46, 46), 0.7)
knuckle = p.cube('right_hand', 1)
p.fill(knuckle, gloss)
rim(knuckle, top=0.5, bottom=0.3)

shield = p.cube('shield', 0)
p.fill(shield, armor((37, 42, 55), var=8, scuff=0.05))
x, y, w, h = faces(shield)['front']
for fy in range(2, 7):
    for fx in range(2, w - 2):
        p.blend(shield, 'front', fx, fy, (92, 106, 120), 0.55)
for fx in range(1, w - 1):
    p.px(shield, 'front', fx, 1, (16, 17, 21))
    p.px(shield, 'front', fx, 7, (16, 17, 21))
for fy in range(1, 8):
    p.px(shield, 'front', 1, fy, (16, 17, 21))
    p.px(shield, 'front', w - 2, fy, (16, 17, 21))
for i in range(3):
    p.blend(shield, 'front', 4 + i, 5 - i, (150, 164, 176), 0.6)
    p.blend(shield, 'front', 8 + i, 5 - i, (150, 164, 176), 0.45)
for fy in range(9, 14):
    for fx in range(1, w - 1):
        p.blend(shield, 'front', fx, fy, (17, 19, 27), 0.88)
line(shield, 'front', 9, (150, 156, 170), 0.55, 1, w - 1)
line(shield, 'front', 13, (150, 156, 170), 0.55, 1, w - 1)
for i in range(4):
    drip(p, shield, 'front', 3 + i * 2, 15 + (i % 2), 3 - i % 2, rgb=(104, 18, 16))
for fx, fy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (0, h // 2), (w - 1, h // 2)):
    p.px(shield, 'front', fx, fy, WORN)
x, y, w, h = faces(shield)['back']
for fy in range(h):
    for fx in range(w):
        p.blend(shield, 'back', fx, fy, (20, 22, 28), 0.5)
line(shield, 'back', 3, WEB, 0.8, 2, w - 2)
line(shield, 'back', 6, WEB, 0.8, 2, w - 2)

frame = flat((19, 20, 26), var=6)
for index in (1, 2, 3, 4):
    c = p.cube('shield', index)
    p.fill(c, frame)
    for face in ('front', 'back'):
        fx0, fy0, fw, fh = faces(c)[face]
        if fw >= fh:
            line(c, face, 0, (70, 78, 96), 0.5)
    chips(c, 'front', 2)
kick = p.cube('shield', 5)
p.fill(kick, armor((30, 34, 45), var=8, scuff=0.06))
rim(kick, top=0.7, bottom=0.7)
x, y, w, h = faces(kick)['front']
for fx, fy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
    p.px(kick, 'front', fx, fy, STEEL)
for fx in range(2, w - 2, 3):
    p.blend(kick, 'front', fx, 2, WORN, 0.5)
    p.blend(kick, 'front', fx + 1, 1, WORN, 0.35)
for index in (6, 7):
    c = p.cube('shield', index)
    p.fill(c, webbing)
    rim(c, light=(60, 62, 70), top=0.5, bottom=0.3)

img = p.img
glow = p.glow
scale = 2
big = np.repeat(np.repeat(img, scale, axis=0), scale, axis=1)
big_glow = np.repeat(np.repeat(glow, scale, axis=0), scale, axis=1)


def scratch(c, face, fx, fy, length, slope, color=(126, 134, 148), t=0.6):
    x, y, w, h = faces(c)[face]
    for i in range(length):
        px = x * scale + fx + i
        py = y * scale + fy + int(i * slope)
        if x * scale <= px < (x + w) * scale and y * scale <= py < (y + h) * scale:
            big[py, px, :3] = big[py, px, :3] * (1 - t) + np.array(color) * t


scratch(shield, 'front', 5, 30, 9, 0.5)
scratch(shield, 'front', 15, 34, 7, -0.6)
scratch(shield, 'front', 4, 42, 6, 0.3)
scratch(shield, 'front', 17, 45, 8, 0.7)
scratch(shield, 'front', 9, 8, 5, 0.4, color=(190, 200, 210), t=0.4)
scratch(front_plate, 'front', 3, 13, 6, 0.5)
scratch(front_plate, 'front', 19, 15, 5, -0.4)
scratch(back_plate, 'back', 5, 14, 7, 0.4)
scratch(back_plate, 'back', 18, 17, 5, -0.5)
scratch(helmet, 'west', 5, 3, 5, 0.4)
scratch(helmet, 'east', 8, 4, 5, -0.3)
scratch(helmet, 'top', 9, 6, 6, 0.3)

for cube, face, row in ((shield, 'front', 20), (front_plate, 'front', 3), (back_plate, 'back', 3)):
    x, y, w, h = faces(cube)[face]
    tx = x * scale + (w * scale - word_width('POLICE')) // 2
    text(big, tx, y * scale + row, 'POLICE', WHITE)
Image.fromarray(np.clip(big, 0, 255).astype(np.uint8), 'RGBA').save(sys.argv[2])
Image.fromarray(np.clip(big_glow, 0, 255).astype(np.uint8), 'RGBA').save(sys.argv[3])
