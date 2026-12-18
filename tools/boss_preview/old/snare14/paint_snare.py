import sys
from paint import Painter, skin, cloth, flat, faces, sunken_eyes, gash, drip

p = Painter(sys.argv[1], 83)

pale = skin((150, 150, 160), var=26, blotch=(118, 110, 138), blotch_amount=0.32, veins=(98, 96, 128), sores=0.015, sore_color=(110, 60, 70), alt=(166, 160, 150))
bone_skin = skin((176, 172, 170), var=22, blotch=(140, 132, 150), blotch_amount=0.25, veins=(120, 118, 140), alt=(184, 176, 160))
rags = cloth((58, 60, 66), var=18, stain=(40, 38, 36), stain_amount=0.45, blood=0.12, tear=0.45, under=pale)
trousers = cloth((70, 66, 60), var=18, stain=(46, 42, 36), stain_amount=0.4, blood=0.08, tear=0.5, under=pale)
SLIME = (214, 232, 196)
SLIME_DARK = (150, 176, 140)


def goo(c, face):
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        for fx in range(w):
            p.px(c, face, fx, fy, SLIME if (fx + fy) % 3 else SLIME_DARK, alpha=210)
            if fy % 2 == 0:
                p.px(c, face, fx, fy, SLIME, alpha=90, glow=True)


def ribs(c, face, every=2):
    x, y, w, h = faces(c)[face]
    for fy in range(1, h - 1):
        if fy % every == 0:
            for fx in range(w):
                if fx != w // 2:
                    p.blend(c, face, fx, fy, (70, 66, 84), 0.5)


p.fill(p.cube('right_leg', 0), trousers)
knee = p.cube('right_leg', 1)
p.fill(knee, bone_skin)
shin = p.cube('right_shin', 0)
p.fill(shin, pale)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(shin)[face]
    for fy in range(h):
        if fy < 3 and p.rng.random() < 0.7:
            for fx in range(w):
                p.blend(shin, face, fx, fy, (70, 66, 60), 0.85)
gash(p, shin, 'front', 0, 5, 2, horizontal=False)
foot = p.cube('right_shin', 1)
p.fill(foot, bone_skin)
x, y, w, h = faces(foot)['front']
for fx in range(w):
    p.px(foot, 'front', fx, 0, (60, 56, 52))

p.fill(p.cube('hips', 0), trousers)
belt = p.cube('hips', 1)
p.fill(belt, rags)
x, y, w, h = faces(belt)['front']
for fx in range(w):
    p.px(belt, 'front', fx, 0, (34, 30, 28))
p.px(belt, 'front', w // 2, 0, (120, 110, 80))

waist = p.cube('torso', 0)
p.fill(waist, pale)
ribs(waist, 'front')
chest = p.cube('torso', 1)
p.fill(chest, pale)
ribs(chest, 'front')
ribs(chest, 'west')
ribs(chest, 'east')
for face in ('back', 'west', 'east'):
    x, y, w, h = faces(chest)[face]
    for fy in range(h):
        for fx in range(w):
            if fy < h - 2 and p.rng.random() < 0.75:
                p.px(chest, face, fx, fy, tuple(int(v) for v in rags(p, x + fx, y + fy, 1, 1, face)[0, 0]))
cavity = p.cube('torso', 2)
p.fill(cavity, flat((48, 26, 34), 10))
x, y, w, h = faces(cavity)['front']
for fy in range(h):
    p.px(cavity, 'front', 1, fy, SLIME_DARK, alpha=230)
    if fy % 2:
        p.px(cavity, 'front', 0, fy, (88, 40, 50))
        p.px(cavity, 'front', 2, fy, SLIME, alpha=200, glow=True)
spine = p.cube('torso', 3)
p.fill(spine, bone_skin)
x, y, w, h = faces(spine)['back']
for fy in range(0, h, 2):
    p.blend(spine, 'back', 0, fy, (90, 84, 100), 0.6)
for i in (4, 5):
    sh = p.cube('torso', i)
    p.fill(sh, rags)
    x, y, w, h = faces(sh)['top']
    for fx in range(w):
        p.blend(sh, 'top', fx, h // 2, (180, 176, 172), 0.6)

for i in range(3):
    goo(p.cube('strands', i), 'front')
    goo(p.cube('strands', i), 'back')

neck = p.cube('neck', 0)
p.fill(neck, pale)
for face in ('front', 'west', 'east'):
    x, y, w, h = faces(neck)[face]
    for fy in range(0, h, 2):
        p.blend(neck, face, 0, fy, (90, 86, 110), 0.5)
collar = p.cube('neck', 1)
p.fill(collar, rags)

skull = p.cube('head', 0)
p.fill(skull, pale)
x, y, w, h = faces(skull)['top']
for fy in range(h):
    for fx in range(w):
        if p.rng.random() < 0.35:
            p.blend(skull, 'top', fx, fy, (40, 38, 44), 0.8)
for face in ('west', 'east', 'back'):
    x, y, w, h = faces(skull)[face]
    for fy in range(3):
        for fx in range(w):
            if p.rng.random() < 0.55 - fy * 0.15:
                p.blend(skull, face, fx, fy, (40, 38, 44), 0.8)
sunken_eyes(p, skull, 2, gap=1, pupil=(226, 234, 214))
x, y, w, h = faces(skull)['front']
for fy in range(3, h):
    p.blend(skull, 'front', 1, fy, (96, 92, 120), 0.35)
    p.blend(skull, 'front', w - 2, fy, (96, 92, 120), 0.35)
for fx in range(1, w - 1):
    p.px(skull, 'front', fx, h - 1, (40, 18, 26))
brow = p.cube('head', 1)
p.fill(brow, bone_skin)
x, y, w, h = faces(brow)['front']
for fx in range(w):
    p.blend(brow, 'front', fx, h - 1, (60, 56, 70), 0.6)
crown = p.cube('head', 2)
p.fill(crown, bone_skin)
gash(p, crown, 'top', 0, 1, 3)

jaw = p.cube('jaw', 0)
p.fill(jaw, pale)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (60, 24, 34) if (fx + fy) % 2 else SLIME_DARK)
x, y, w, h = faces(jaw)['front']
for fx in range(w):
    p.px(jaw, 'front', fx, 0, (200, 196, 170) if fx % 2 == 0 else (60, 24, 34))
drip(p, jaw, 'front', 1, 1, 2, SLIME_DARK)
goo(p.cube('jaw', 1), 'front')
goo(p.cube('jaw', 1), 'back')

arm = p.cube('right_arm', 0)
p.fill(arm, rags)
x, y, w, h = faces(arm)['front']
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm)[face]
    for fy in range(h - 4, h):
        for fx in range(w):
            if p.rng.random() < 0.6:
                p.px(arm, face, fx, fy, tuple(int(v) for v in pale(p, x + fx, y + fy, 1, 1, face)[0, 0]))
fore = p.cube('right_forearm', 0)
p.fill(fore, pale)
gash(p, fore, 'front', 0, 4, 3, horizontal=False)
x, y, w, h = faces(fore)['west']
for fy in range(0, h, 3):
    p.blend(fore, 'west', 1, fy, (90, 86, 110), 0.5)
hand = p.cube('right_forearm', 1)
p.fill(hand, bone_skin)
for i in (2, 3, 4):
    f = p.cube('right_forearm', i)
    p.fill(f, bone_skin)
    for face in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(f)[face]
        p.px(f, face, 0, h - 1, (48, 44, 50))

p.save(sys.argv[2], sys.argv[3])
