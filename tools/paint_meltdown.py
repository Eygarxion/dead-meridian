import sys
from paint import Painter, skin, cloth, flat, faces, drip

p = Painter(sys.argv[1], 211)

suit = cloth((196, 168, 52), var=22, stain=(96, 90, 40), stain_amount=0.5, blood=0.05, tear=0.32, weave=False,
             under=skin((98, 150, 70), var=30, blotch=(60, 110, 40), blotch_amount=0.5, veins=(170, 230, 90), sores=0.05, sore_color=(190, 250, 110)))
rubber = flat((34, 36, 34), 12)
steel = cloth((92, 96, 96), var=18, stain=(120, 70, 36), stain_amount=0.55, weave=False)
GLOW = (150, 255, 90)
CORE = (214, 255, 160)


def glow_spot(c, face, fx, fy, r=0):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            p.px(c, face, fx + dx, fy + dy, GLOW)
            p.px(c, face, fx + dx, fy + dy, GLOW, alpha=200, glow=True)
    p.px(c, face, fx, fy, CORE)
    p.px(c, face, fx, fy, CORE, alpha=255, glow=True)


def leak(c, face, fx, fy, length):
    for i in range(length):
        p.px(c, face, fx, fy + i, GLOW)
        p.px(c, face, fx, fy + i, GLOW, alpha=220 - i * 30, glow=True)


def tape(c, face, row, color=(60, 60, 58)):
    x, y, w, h = faces(c)[face]
    for fx in range(w):
        p.blend(c, face, fx, row, color, 0.8)


for part in ('right_leg',):
    p.fill(p.cube(part, 0), suit)
    p.fill(p.cube(part, 1), rubber)
p.fill(p.cube('right_shin', 0), rubber)
for face in ('front', 'west', 'east', 'back'):
    tape(p.cube('right_shin', 0), face, 2, (24, 24, 24))
p.fill(p.cube('right_shin', 1), rubber)
x, y, w, h = faces(p.cube('right_shin', 1))['front']
for fx in range(w):
    p.px(p.cube('right_shin', 1), 'front', fx, h - 1, (60, 60, 56))

hips = p.cube('hips', 0)
p.fill(hips, suit)
for face in ('front', 'west', 'east', 'back'):
    tape(hips, face, 0, (40, 38, 34))
    tape(hips, face, 1, (54, 50, 44))

chest = p.cube('torso', 0)
p.fill(chest, suit)
x, y, w, h = faces(chest)['front']
for fy in range(4, h, 3):
    tape(chest, 'front', fy, (150, 126, 40))
glow_spot(chest, 'front', 2, 9, 1)
leak(chest, 'front', 2, 11, 3)
glow_spot(chest, 'west', 4, 6, 0)
glow_spot(chest, 'back', 9, 11, 1)
collar = p.cube('torso', 1)
p.fill(collar, suit)
for face in ('top', 'front', 'back', 'west', 'east'):
    x, y, w, h = faces(collar)[face]
    for fx in range(w):
        p.blend(collar, face, fx, 0 if face != 'top' else h // 2, (60, 56, 46), 0.6)
plate = p.cube('torso', 2)
p.fill(plate, flat((232, 204, 62), 8))
TREFOIL = ['.........', '...###...', '..#####...'[:9], '..#####..', '.........', '....#....', '.#.....#.', '###...###', '.##...##.']
for fy, row in enumerate(TREFOIL):
    for fx, bit in enumerate(row):
        if bit == '#':
            p.px(plate, 'front', fx, fy, (22, 22, 20))
for face in ('west', 'east', 'top', 'bottom'):
    x, y, w, h = faces(plate)[face]
    for fy in range(h):
        for fx in range(w):
            p.px(plate, face, fx, fy, (70, 62, 30))
for i in (5, 6):
    strap = p.cube('torso', i)
    p.fill(strap, flat((46, 46, 42), 10))
    x, y, w, h = faces(strap)['front']
    for fy in range(2, h, 3):
        p.px(strap, 'front', 0, fy, (28, 28, 26))
        p.px(strap, 'front', 1, fy, (28, 28, 26))
    p.px(strap, 'front', 0, h - 2, (140, 142, 138))
    p.px(strap, 'front', 1, h - 2, (110, 112, 108))
meter = p.cube('torso', 7)
p.fill(meter, flat((38, 40, 38), 8))
p.px(meter, 'front', 0, 0, (150, 255, 90))
p.px(meter, 'front', 0, 0, (150, 255, 90), alpha=230, glow=True)
p.px(meter, 'front', 1, 0, (200, 60, 40))
p.px(meter, 'front', 0, 2, (90, 92, 88))
p.px(meter, 'front', 1, 2, (90, 92, 88))
for i in (3, 4):
    wound = p.cube('torso', i)
    p.fill(wound, flat((70, 120, 50), 18))
    x, y, w, h = faces(wound)['front']
    glow_spot(wound, 'front', w // 2, h // 2)

for i in (0, 1):
    can = p.cube('tank', i)
    p.fill(can, steel)
    for face in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(can)[face]
        for fx in range(w):
            p.px(can, face, fx, 3, (220, 190, 50))
            p.px(can, face, fx, 4, (24, 24, 24) if fx % 2 else (220, 190, 50))
    leak(can, 'back', 1, 6 + i, 4)
    glow_spot(can, 'top', 1, 1)
p.fill(p.cube('tank', 2), steel)
bracket = p.cube('tank', 4)
p.fill(bracket, steel)
for face in ('back', 'west', 'east'):
    tape(bracket, face, 0, (40, 40, 38))
gauge = p.cube('tank', 5)
p.fill(gauge, flat((40, 42, 40), 8))
glow_spot(gauge, 'back', 0, 0)
p.px(gauge, 'back', 1, 1, (210, 60, 40))
valve = p.cube('tank', 3)
p.fill(valve, steel)
glow_spot(valve, 'top', 1, 1)

mask = p.cube('head', 0)
p.fill(mask, rubber)
x, y, w, h = faces(mask)['top']
for fy in range(h):
    for fx in range(w):
        if p.rng.random() < 0.25:
            p.blend(mask, 'top', fx, fy, (90, 140, 60), 0.6)
for face in ('west', 'east', 'back'):
    x, y, w, h = faces(mask)[face]
    for fy in range(h):
        for fx in range(w):
            p.px(mask, face, fx, fy, tuple(int(v) for v in suit(p, x + fx, y + fy, 1, 1, face)[0, 0]))
visor = p.cube('head', 1)
p.fill(visor, flat((40, 70, 40), 10))
x, y, w, h = faces(visor)['front']
for fx in range(w):
    for fy in range(h):
        p.px(visor, 'front', fx, fy, (110, 200, 80))
        p.px(visor, 'front', fx, fy, (130, 240, 90), alpha=170, glow=True)
for fx, fy in [(1, 0), (2, 1), (3, 1), (4, 2)]:
    p.px(visor, 'front', fx, fy, (20, 30, 20))
    p.px(visor, 'front', fx, fy, (0, 0, 0), alpha=0, glow=True)
snout = p.cube('head', 2)
p.fill(snout, rubber)
x, y, w, h = faces(snout)['front']
for fx in range(w):
    for fy in range(h):
        if (fx + fy) % 2 == 0:
            p.px(snout, 'front', fx, fy, (70, 72, 70))
leak(snout, 'front', 1, h - 1, 1)
f = p.cube('head', 3)
p.fill(f, flat((84, 88, 84), 12))
p.px(f, 'front', 1, 1, (30, 30, 30))
ROT = (104, 132, 84)
ROT_DARK = (70, 96, 60)
for fx, fy, rgb in ((6, 5, ROT), (7, 5, ROT_DARK), (6, 6, (62, 24, 24)), (7, 6, (62, 24, 24)), (6, 7, (212, 204, 166)), (7, 7, ROT_DARK), (5, 7, (62, 24, 24))):
    p.px(mask, 'front', fx, fy, rgb)
p.px(mask, 'front', 6, 6, (212, 204, 166))
for fx, fy in ((5, 0), (4, 1), (5, 1), (5, 2), (4, 2)):
    p.px(visor, 'front', fx, fy, ROT if (fx + fy) % 2 else ROT_DARK)
    p.px(visor, 'front', fx, fy, (0, 0, 0), alpha=0, glow=True)
p.px(visor, 'front', 4, 0, (18, 24, 18))
p.px(visor, 'front', 4, 0, (0, 0, 0), alpha=0, glow=True)
p.px(visor, 'front', 3, 2, (18, 24, 18))
p.px(visor, 'front', 3, 2, (0, 0, 0), alpha=0, glow=True)
p.px(visor, 'front', 4, 1, (30, 22, 20))
p.px(visor, 'front', 5, 1, (226, 255, 150))
p.px(visor, 'front', 5, 1, (226, 255, 150), alpha=255, glow=True)
pouch = p.cube('hips', 1)
p.fill(pouch, flat((60, 58, 50), 10))
tape(pouch, 'front', 1, (36, 36, 32))
p.px(pouch, 'front', 1, 1, (150, 150, 144))

arm = p.cube('right_arm', 0)
p.fill(arm, suit)
for face in ('front', 'west', 'east', 'back'):
    tape(arm, face, 10, (60, 58, 52))
glow_spot(arm, 'west', 2, 5)
cap = p.cube('right_arm', 1)
p.fill(cap, suit)
for face in ('front', 'west', 'east', 'back'):
    tape(cap, face, 2, (70, 64, 40))
x, y, w, h = faces(cap)['top']
for fx in range(w):
    p.blend(cap, 'top', fx, h // 2, (110, 96, 40), 0.7)
cuff = p.cube('right_forearm', 2)
p.fill(cuff, flat((52, 52, 48), 10))
for face in ('front', 'west', 'east', 'back'):
    tape(cuff, face, 0, (150, 126, 40))
fore = p.cube('right_forearm', 0)
p.fill(fore, suit)
glove = p.cube('right_forearm', 1)
p.fill(glove, rubber)
for face in ('front', 'west', 'east'):
    x, y, w, h = faces(glove)[face]
    for fx in range(0, w, 2):
        p.px(glove, face, fx, h - 1, (58, 58, 54))

lf = p.cube('left_forearm', 0)
p.fill(lf, suit)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(lf)[face]
    for fy in range(h - 4, h):
        for fx in range(w):
            if p.rng.random() < 0.3 + (fy - (h - 4)) * 0.18:
                p.px(lf, face, fx, fy, (100, 170, 70))
leak(lf, 'front', 1, 6, 3)
swell = p.cube('left_forearm', 1)
flesh_green = skin((98, 150, 70), var=30, blotch=(60, 110, 40), blotch_amount=0.5, veins=(170, 230, 90), sores=0.05, sore_color=(190, 250, 110))
p.fill(swell, flesh_green)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(swell)[face]
    for fx in range(w):
        if (fx + (0 if face in ('front', 'back') else 1)) % 3 != 1:
            p.px(swell, face, fx, 0, tuple(int(v) for v in suit(p, x + fx, y, 1, 1, face)[0, 0]))
    leak(swell, face, 1 + (2 if face in ('west', 'back') else 0), 1, 3)
for i in range(6):
    s = p.cube('sludge', i)
    for face, (x, y, w, h) in faces(s).items():
        for fy in range(h):
            for fx in range(w):
                r = p.rng.random()
                base = (90, 160, 60) if r < 0.4 else (120, 210, 70) if r < 0.8 else (180, 250, 110)
                p.px(s, face, fx, fy, base)
                if r > 0.55:
                    p.px(s, face, fx, fy, base, alpha=200, glow=True)
    if i == 0:
        for fx in (1, 4):
            p.px(s, 'front', fx, 2, (30, 30, 24))

p.save(sys.argv[2], sys.argv[3])
