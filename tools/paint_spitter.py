import sys
from paint import Painter, skin, cloth, flat, bone, drip, faces, sunken_eyes, gash, boil

p = Painter(sys.argv[1], 47)

hide = skin((150, 152, 104), var=30, blotch=(104, 122, 70), blotch_amount=0.34, veins=(86, 108, 60), sores=0.03, sore_color=(120, 150, 40), alt=(168, 150, 110))
raw = skin((132, 140, 94), var=34, blotch=(88, 110, 58), blotch_amount=0.42, veins=(70, 96, 48), sores=0.05, sore_color=(150, 190, 50), alt=(150, 120, 96))
gown = cloth((150, 172, 176), var=18, stain=(130, 140, 60), stain_amount=0.55, blood=0.15, tear=0.35, under=hide, stripes=(120, 140, 150), stripe_every=4)
pants = cloth((84, 84, 80), var=20, stain=(70, 80, 40), stain_amount=0.45, blood=0.1, tear=0.3, under=raw)
acid = flat((150, 214, 60), var=26)
rib = bone((196, 186, 150), var=18)
gum = flat((96, 40, 46), var=14)
ACID = (176, 236, 70)
CORE = (214, 255, 120)


def burn(c, face, fx, fy, r):
    x, y, w, h = faces(c)[face]
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 0.5:
                p.blend(c, face, fx + dx, fy + dy, (70, 90, 30), 0.5)
    p.px(c, face, fx, fy, (120, 180, 40))


def acid_drip(c, face, fx, fy, length):
    for i in range(length):
        p.px(c, face, fx, fy + i, ACID)
        p.px(c, face, fx, fy + i, ACID, alpha=200 - i * 40, glow=True)


p.fill(p.cube('right_leg', 0), pants)
shin = p.cube('right_shin', 0)
p.fill(shin, raw)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(shin)[side]
    for fx in range(w):
        if p.rng.random() < 0.6:
            p.blend(shin, side, fx, 0, (84, 84, 80), 0.9)
gash(p, shin, 'front', 0, 2, 2, horizontal=False)
foot = p.cube('right_shin', 1)
p.fill(foot, raw)
x, y, w, h = faces(foot)['top']
for fx in range(w):
    p.px(foot, 'front', fx, 0, (70, 60, 48) if fx % 2 else (110, 100, 70))

p.fill(p.cube('hips', 0), pants)
waist = p.cube('torso', 0)
p.fill(waist, gown)
chest = p.cube('torso', 1)
p.fill(chest, raw)
x, y, w, h = faces(chest)['front']
for fy in range(1, h, 2):
    for fx in range(w):
        if fx not in (w // 2 - 1, w // 2):
            p.blend(chest, 'front', fx, fy, (70, 64, 44), 0.45)
for face in ('west', 'east', 'back'):
    x, y, w, h = faces(chest)[face]
    for fy in range(h // 2, h):
        for fx in range(w):
            if p.rng.random() < 0.8:
                p.px(chest, face, fx, fy, tuple(int(v) for v in gown(p, 0, 0, 1, 1, face)[0, 0]))
burn(chest, 'back', 2, 1, 1)
burn(chest, 'west', 1, 2, 1)
for i in (2, 3):
    c = p.cube('torso', i)
    p.fill(c, hide)
    for face in ('front', 'west', 'east'):
        x, y, w, h = faces(c)[face]
        for fy in range(h):
            for fx in range(w):
                if fy % 2:
                    p.blend(c, face, fx, fy, (58, 60, 38), 0.55)
                else:
                    p.blend(c, face, fx, fy, (200, 196, 150), 0.25)
for i in (4, 5, 6):
    c = p.cube('torso', i)
    p.fill(c, rib if i == 4 else raw)
    if i == 4:
        x, y, w, h = faces(c)['back']
        for fy in range(0, h, 2):
            p.blend(c, 'back', 0, fy, (90, 80, 60), 0.6)
    else:
        boil(p, c, rim=(90, 110, 40), body=(150, 200, 60), core=CORE)

neck = p.cube('neck', 0)
p.fill(neck, hide)
for side in ('west', 'east'):
    x, y, w, h = faces(neck)[side]
    for fy in range(h):
        p.blend(neck, side, 1, fy, (86, 120, 56), 0.6)

sac = p.cube('sac', 0)
p.fill(sac, flat((126, 168, 66), 16))
for face, (x, y, w, h) in faces(sac).items():
    lit = face in ('front', 'west', 'east', 'bottom')
    for fy in range(h):
        for fx in range(w):
            edge = fx in (0, w - 1) or fy in (0, h - 1)
            if edge and face != 'bottom':
                p.blend(sac, face, fx, fy, (120, 130, 84), 0.6)
            elif lit:
                p.px(sac, face, fx, fy, ACID, alpha=110, glow=True)
    if lit:
        vx = w // 2
        for fy in range(h):
            vx = max(0, min(w - 1, vx + int(p.rng.integers(-1, 2))))
            p.px(sac, face, vx, fy, (70, 96, 40))
        for fx in range(1, w - 1):
            if p.rng.random() < 0.4:
                p.px(sac, face, fx, h // 2 - 1, (78, 104, 44))
        cx, cy = 1 + int(p.rng.integers(0, max(1, w - 2))), max(1, h // 2)
        p.px(sac, face, cx, cy, CORE)
        p.px(sac, face, cx, cy, CORE, alpha=255, glow=True)
tip = p.cube('sac', 1)
p.fill(tip, acid)
for face in ('front', 'bottom', 'west', 'east'):
    x, y, w, h = faces(tip)[face]
    for fx in range(w):
        p.px(tip, face, fx, h - 1, ACID, alpha=200, glow=True)

skull = p.cube('head', 0)
p.fill(skull, hide)
x, y, w, h = faces(skull)['top']
for fy in range(h):
    for fx in range(w):
        if p.rng.random() < 0.18:
            p.blend(skull, 'top', fx, fy, (110, 140, 60), 0.6)
burn(skull, 'top', 2, 3, 1)
burn(skull, 'east', 4, 2, 1)
sunken_eyes(p, skull, 2, gap=2, pupil=(200, 255, 90))
x, y, w, h = faces(skull)['front']
p.blend(skull, 'front', w // 2, 3, (40, 36, 30), 0.8)
p.blend(skull, 'front', w // 2 - 1, 3, (40, 36, 30), 0.6)
for fx in range(w):
    p.px(skull, 'front', fx, h - 1, gum(p, 0, 0, 1, 1, 'front')[0, 0].astype(int).tolist())
acid_drip(skull, 'west', 6, 3, 2)
brow = p.cube('head', 1)
p.fill(brow, raw)
x, y, w, h = faces(brow)['front']
for fx in range(w):
    p.blend(brow, 'front', fx, 0, (60, 60, 40), 0.4)
teeth = p.cube('head', 2)
p.fill(teeth, gum)
x, y, w, h = faces(teeth)['front']
for fx in range(w):
    p.px(teeth, 'front', fx, 0, (214, 206, 150) if fx % 2 == 0 else (120, 110, 60))
lump = p.cube('head', 3)
p.fill(lump, raw)
boil(p, lump, faces_to=('top',), rim=(96, 120, 50), body=(150, 196, 64), core=CORE)

jaw = p.cube('jaw', 0)
p.fill(jaw, hide)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (70, 30, 34) if (fx + fy) % 3 else (110, 160, 50))
x, y, w, h = faces(jaw)['front']
for fx in range(w):
    p.blend(jaw, 'front', fx, h - 1, (86, 110, 56), 0.5)
lower = p.cube('jaw', 1)
p.fill(lower, gum)
x, y, w, h = faces(lower)['front']
for fx in range(w):
    p.px(lower, 'front', fx, 0, (220, 210, 150) if fx % 2 else (90, 80, 50))
drool = p.cube('jaw', 2)
p.fill(drool, acid)
for face, (x, y, w, h) in faces(drool).items():
    for fy in range(h):
        for fx in range(w):
            p.px(drool, face, fx, fy, ACID, alpha=210, glow=True)

arm = p.cube('right_arm', 0)
p.fill(arm, raw)
gash(p, arm, 'front', 0, 2, 3, horizontal=False)
burn(arm, 'west', 0, 4, 1)
shoulder = p.cube('right_arm', 1)
p.fill(shoulder, hide)
for face in ('top', 'front', 'back'):
    x, y, w, h = faces(shoulder)[face]
    for fy in range(h):
        p.blend(shoulder, face, w // 2, fy, (150, 172, 176), 0.85)
burn(shoulder, 'west', 1, 0, 1)
fore = p.cube('right_forearm', 0)
p.fill(fore, hide)
x, y, w, h = faces(fore)['front']
for fy in range(h):
    p.blend(fore, 'front', 1, fy, (86, 116, 54), 0.4)
hand = p.cube('right_forearm', 1)
p.fill(hand, raw)
acid_drip(hand, 'front', 1, 1, 1)
for i in (2, 3):
    claw = p.cube('right_forearm', i)
    p.fill(claw, flat((70, 62, 44), 12))
    for face in ('front', 'west', 'east', 'back'):
        p.px(claw, face, 0, 1, (34, 30, 22))

p.save(sys.argv[2], sys.argv[3])
