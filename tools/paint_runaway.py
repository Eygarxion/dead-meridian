import sys

from paint import Painter, bone, cloth, drip, faces, flat, flesh, gash, skin

SIDES = ('front', 'back', 'west', 'east')
p = Painter(sys.argv[1], 311)

sk = skin((136, 132, 112), var=24, blotch=(98, 104, 78), blotch_amount=0.35, veins=(72, 66, 82), sores=0.012, alt=(150, 142, 116))
dark = skin((104, 100, 84), var=20, blotch=(74, 78, 58), blotch_amount=0.4, veins=(60, 54, 70), alt=(118, 110, 90))
cloth_blue = cloth((44, 60, 98), var=16, stain=(34, 30, 26), stain_amount=0.45, blood=0.18, tear=0.28, under=sk, stripes=(196, 198, 190), stripe_every=7)
hide = flat((70, 60, 48), 14)
horn = bone((206, 196, 166), 16)
claw = flat((44, 38, 32), 10)
muscle = flesh((126, 46, 42), 28)
BLUE = (44, 60, 98)
EYE = (255, 214, 60)


def shade(c, face, rows, rgb, t):
    x, y, w, h = faces(c)[face]
    for fy in rows:
        for fx in range(w):
            p.blend(c, face, fx, fy, rgb, t)


def striate(c, face, every=2, rgb=(96, 90, 74), t=0.35, start=0):
    x, y, w, h = faces(c)[face]
    for fx in range(start, w, every):
        for fy in range(1, h - 1):
            p.blend(c, face, fx, fy, rgb, t)


def tip(c, rgb=(238, 230, 204)):
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        for fx in range(w):
            p.blend(c, face, fx, h - 1, rgb, 0.8)


thigh = p.cube('right_leg', 0)
p.fill(thigh, sk)
for face in SIDES:
    x, y, w, h = faces(thigh)[face]
    for fy in range(0, 4):
        for fx in range(w):
            if fy < 3 or (fx + (1 if face in ('west', 'east') else 0)) % 2 == 0:
                p.px(thigh, face, fx, fy, tuple(int(v) for v in cloth_blue(p, x + fx, y + fy, 1, 1, face)[0, 0]))
    striate(thigh, face, 2, start=1)
    shade(thigh, face, (4,), (60, 54, 44), 0.35)
quad = p.cube('right_leg', 1)
p.fill(quad, sk)
striate(quad, 'front', 2, (104, 98, 80), 0.4)
shade(quad, 'front', (0,), BLUE, 0.85)
gash(p, quad, 'front', 1, 3, 3)

shin = p.cube('right_shin', 0)
p.fill(shin, dark)
for face in SIDES:
    shade(shin, face, (8, 9), (64, 56, 46), 0.5)
calf = p.cube('right_shin', 1)
p.fill(calf, sk)
striate(calf, 'back', 1, (104, 98, 80), 0.3)
foot = p.cube('right_foot', 0)
p.fill(foot, dark)
x, y, w, h = faces(foot)['top']
for fx in range(w):
    p.blend(foot, 'top', fx, h - 1, (58, 50, 42), 0.6)
shade(foot, 'front', (1,), (40, 34, 30), 0.7)
for i in (1, 2):
    p.fill(p.cube('right_foot', i), claw)

cuff = p.cube('left_shin', 2)
p.fill(cuff, flat((30, 31, 34), 6))
for face in SIDES:
    shade(cuff, face, (0,), (70, 72, 78), 0.6)
p.px(cuff, 'east', 1, 1, (255, 50, 40))
p.px(cuff, 'east', 1, 1, (255, 60, 46), alpha=230, glow=True)
p.px(cuff, 'east', 2, 1, (120, 124, 130))
p.px(cuff, 'front', 2, 1, (120, 124, 130))

hips = p.cube('hips', 0)
p.fill(hips, cloth_blue)
band = p.cube('hips', 1)
p.fill(band, flat((30, 40, 68), 8))
x, y, w, h = faces(band)['front']
for fx in (3, 4, 5):
    p.px(band, 'front', fx, 0, (206, 206, 198))

belly = p.cube('torso', 0)
p.fill(belly, sk)
for face in ('front',):
    x, y, w, h = faces(belly)[face]
    for fy in (1, 3):
        for fx in (1, 2, 4, 5):
            p.blend(belly, face, fx, fy, (92, 86, 70), 0.55)
    for fy in range(h):
        p.blend(belly, face, 3, fy, (88, 82, 68), 0.4)
for face in ('west', 'east'):
    x, y, w, h = faces(belly)[face]
    for fy in range(0, h, 2):
        for fx in range(w):
            p.blend(belly, face, fx, fy, (94, 88, 72), 0.45)
gash(p, belly, 'front', 1, 4, 4)

chest = p.cube('torso', 1)
p.fill(chest, sk)
x, y, w, h = faces(chest)['front']
for fx in range(w):
    p.blend(chest, 'front', fx, 3, (92, 86, 70), 0.5)
for fy in range(h):
    p.blend(chest, 'front', w // 2 - 1, fy, (88, 82, 68), 0.45)
for fy in (4, 5, 6):
    for fx in (0, 1, 2, 3):
        if (fx + fy) % 2 == 0:
            p.blend(chest, 'front', fx, fy, (96, 30, 28), 0.5)
for face in ('west', 'east'):
    x, y, w, h = faces(chest)[face]
    for fy in range(1, h, 2):
        for fx in range(w):
            p.blend(chest, face, fx, fy, (92, 86, 70), 0.5)
gash(p, chest, 'back', 2, 5, 5)
gash(p, chest, 'west', 1, 3, 3, horizontal=False)

hump = p.cube('torso', 2)
p.fill(hump, dark)
for face in ('back', 'top'):
    x, y, w, h = faces(hump)[face]
    cx = w // 2
    for fy in range(h):
        p.blend(hump, face, cx - 1, fy, (120, 44, 40), 0.7)
        p.blend(hump, face, cx, fy, (120, 44, 40), 0.7)
        p.blend(hump, face, cx - 2, fy, (70, 60, 50), 0.5)
        p.blend(hump, face, cx + 1, fy, (70, 60, 50), 0.5)
striate(hump, 'back', 3, (80, 74, 60), 0.4)
neck = p.cube('torso', 3)
p.fill(neck, dark)
striate(neck, 'front', 2, (76, 70, 58), 0.5)
for i in (4, 5, 6, 7, 10):
    c = p.cube('torso', i)
    p.fill(c, horn)
    for face in ('west', 'east', 'bottom'):
        x, y, w, h = faces(c)[face]
        for fx in range(w):
            p.blend(c, face, fx, h - 1, (120, 60, 52), 0.6)

rag = p.cube('torso', 8)
p.fill(rag, cloth_blue)
x, y, w, h = faces(rag)['front']
for fx in range(w):
    if fx % 2:
        p.px(rag, 'front', fx, h - 1, tuple(int(v) for v in sk(p, x + fx, y + h - 1, 1, 1, 'front')[0, 0]))
QMARK = ['.##.', '#..#', '#.##', '.###']
for gy, row in enumerate(QMARK):
    for gx, bit in enumerate(row):
        if bit == '#' and gy < h:
            p.blend(rag, 'front', 1 + gx, gy, (214, 196, 70), 0.85)
strap = p.cube('torso', 9)
p.fill(strap, cloth_blue)

head = p.cube('head', 0)
p.fill(head, sk)
for face in ('top', 'back', 'west', 'east'):
    x, y, w, hh = faces(head)[face]
    for fy in range(hh if face == 'top' else 2):
        for fx in range(w):
            if p.rng.random() < (0.5 if face == 'top' else 0.35):
                p.px(head, face, fx, fy, (42, 34, 28))
x, y, w, h = faces(head)['front']
for fx in (1, 2, 4, 5):
    p.px(head, 'front', fx, 3, EYE if fx in (1, 5) else (250, 170, 40))
    p.px(head, 'front', fx, 3, EYE if fx in (1, 5) else (250, 170, 40), alpha=240, glow=True)
    p.blend(head, 'front', fx, 4, (40, 32, 28), 0.6)
p.px(head, 'front', 0, 3, (26, 20, 18))
p.px(head, 'front', 6, 3, (26, 20, 18))
p.px(head, 'front', 3, 3, (70, 64, 54))
p.px(head, 'front', 3, 4, (36, 28, 26))
for fx in range(1, w - 1):
    p.px(head, 'front', fx, h - 1, (212, 204, 170) if fx % 2 else (54, 20, 20))
for fx, fy in ((6, 4), (6, 5)):
    p.px(head, 'front', fx, fy, (118, 44, 40))
x, y, w, h = faces(head)['east']
for fx, fy in ((0, 3), (1, 3), (0, 4), (1, 4), (2, 4)):
    p.px(head, 'east', fx, fy, (118, 44, 40))
p.px(head, 'east', 1, 4, (212, 204, 170))
x, y, w, h = faces(head)['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(head, 'bottom', fx, fy, (48, 16, 18))
brow = p.cube('head', 1)
p.fill(brow, dark)
shade(brow, 'front', (1,), (40, 34, 30), 0.7)
shade(brow, 'bottom', range(1), (20, 16, 14), 0.8)
crest = p.cube('head', 2)
p.fill(crest, horn)
p.fill(p.cube('head', 3), horn)

jaw = p.cube('jaw', 0)
p.fill(jaw, sk)
x, y, w, h = faces(jaw)['front']
for fx in range(w):
    p.px(jaw, 'front', fx, 0, (54, 20, 20) if fx % 2 else (206, 198, 164))
drip(p, jaw, 'front', 1, 1, 1)
drip(p, jaw, 'front', 4, 1, 1)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (52, 18, 20))
for i in (1, 2):
    p.fill(p.cube('jaw', i), horn)

shoulder = p.cube('right_arm', 0)
p.fill(shoulder, dark)
striate(shoulder, 'west', 2, (80, 74, 60), 0.4)
gash(p, shoulder, 'west', 1, 2, 2)
upper = p.cube('right_arm', 1)
p.fill(upper, sk)
for face in SIDES:
    striate(upper, face, 2, (100, 94, 78), 0.3, 1)
p.fill(p.cube('right_arm', 2), horn)
tag = p.cube('left_arm', 2)
p.fill(tag, flat((214, 190, 60), 8))
for face in SIDES:
    x, y, w, h = faces(tag)[face]
    for fx in range(w):
        if fx % 2 == 0:
            p.px(tag, face, fx, 1, (26, 26, 24))
        p.blend(tag, face, fx, 0, (236, 216, 96), 0.5)

fore = p.cube('right_forearm', 0)
p.fill(fore, dark)
for face in SIDES:
    x, y, w, h = faces(fore)[face]
    striate(fore, face, 2, (72, 66, 54), 0.45)
    for fy in range(h - 3, h):
        for fx in range(w):
            p.blend(fore, face, fx, fy, (52, 44, 38), 0.35 + 0.15 * (fy - (h - 3)))
    for fx in range(w):
        p.blend(fore, face, fx, 0, (120, 44, 40), 0.45)
gash(p, fore, 'west', 1, 4, 4, horizontal=False)
p.fill(p.cube('right_forearm', 1), horn)
p.fill(p.cube('right_forearm', 2), horn)
palm = p.cube('right_hand', 0)
p.fill(palm, hide)
shade(palm, 'front', (2,), (30, 26, 22), 0.6)
for i in (1, 2, 3, 7):
    c = p.cube('right_hand', i)
    p.fill(c, claw)
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        p.blend(c, face, 0, 0, (90, 80, 66), 0.6)
for i in (4, 5, 6):
    c = p.cube('right_hand', i)
    p.fill(c, horn)

p.save(sys.argv[2], sys.argv[3])
