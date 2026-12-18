import sys
from paint import Painter, skin, cloth, flat, drip, faces, boil, sunken_eyes, gash

p = Painter(sys.argv[1], 11)

bloated = skin((156, 160, 96), var=34, blotch=(122, 92, 124), blotch_amount=0.3, veins=(96, 66, 112), sores=0.02, alt=(170, 150, 92))
bruised = skin((134, 144, 86), var=36, blotch=(92, 74, 102), blotch_amount=0.38, veins=(90, 60, 104), sores=0.03, alt=(120, 140, 96))
undershirt = cloth((196, 188, 160), stain=(150, 130, 70), stain_amount=0.5, blood=0.2, tear=0.3, under=bloated)
trousers = cloth((70, 64, 58), stain=(44, 38, 30), stain_amount=0.4, blood=0.1)
pus = flat((186, 182, 88), var=20)

for c in p.cubes_of('right_leg'):
    p.fill(c, trousers)
p.fill(p.cube('body', 0), trousers)
p.fill(p.cube('body', 1), undershirt)
p.fill(p.cube('belly', 0), undershirt)
p.fill(p.cube('belly', 1), bloated)
p.fill(p.cube('belly', 2), bloated)
p.fill(p.cube('belly', 3), bruised)
p.fill(p.cube('belly', 4), bruised)
p.fill(p.cube('belly', 5), bloated)
for i in range(6, 11):
    c = p.cube('belly', i)
    p.fill(c, pus)
    boil(p, c)
belly = p.cube('belly', 2)
gash(p, belly, 'front', 2, 3, 4)
gash(p, belly, 'front', 10, 0, 3, horizontal=False)
top = p.cube('belly', 1)
x, y, w, h = faces(top)['front']
for fx in range(w):
    if fx % 3 != 1:
        p.blend(top, 'front', fx, 0, (196, 188, 160), 0.9)
low = p.cube('belly', 4)
x, y, w, h = faces(low)['front']
for fx in range(w):
    p.blend(low, 'front', fx, h - 1, (70, 64, 58), 0.8)
p.fill(p.cube('chest', 0), undershirt)
p.fill(p.cube('chest', 1), bruised)
c = p.cube('chest', 2)
p.fill(c, pus)
boil(p, c)

head = p.cube('head', 0)
p.fill(head, skin((140, 150, 92), var=34, blotch=(104, 84, 112), blotch_amount=0.32, veins=(92, 68, 108), alt=(160, 150, 96)))
x, y, w, h = faces(head)['top']
for fy in range(h):
    for fx in range(w):
        if p.rng.random() < 0.4:
            p.blend(head, 'top', fx, fy, (54, 46, 36), 0.75)
sunken_eyes(p, head, 3, gap=2, pupil=(226, 236, 130))
p.blend(head, 'front', 3, 5, (60, 50, 40), 0.7)
p.blend(head, 'front', 4, 5, (60, 50, 40), 0.7)
jowl = p.cube('head', 1)
p.fill(jowl, bloated)
for fx in range(1, 6):
    p.px(jowl, 'front', fx, 0, (44, 20, 18))
for fx in (1, 3, 5):
    p.px(jowl, 'front', fx, 0, (200, 190, 140))
drip(p, jowl, 'front', 2, 1, 1, (170, 176, 80))
drip(p, jowl, 'front', 4, 1, 1, (170, 176, 80))

arm = p.cube('right_arm', 0)
p.fill(arm, bloated)
x, y, w, h = faces(arm)['top']
for fy in range(h):
    for fx in range(w):
        p.blend(arm, 'top', fx, fy, (196, 188, 160), 0.85)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm)[face]
    for fx in range(w):
        p.blend(arm, face, fx, 0, (196, 188, 160), 0.85)
fore = p.cube('right_forearm', 0)
p.fill(fore, bruised)
gash(p, fore, 'front', 1, 3, 3, horizontal=False)
x, y, w, h = faces(fore)['front']
for fx in range(w):
    p.blend(fore, 'front', fx, h - 1, (60, 40, 34), 0.7)

q = __import__('numpy').random.default_rng(111)
waist = p.cube('body', 0)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(waist)[side]
    for fx in range(w):
        p.blend(waist, side, fx, 0, (66, 44, 30), 0.85)
        p.blend(waist, side, fx, 1, (52, 36, 26), 0.45)
x, y, w, h = faces(waist)['front']
cx = w // 2
p.px(waist, 'front', cx, 0, (150, 140, 110))
p.px(waist, 'front', cx - 1, 0, (120, 110, 86))
shirt = p.cube('body', 1)
x, y, w, h = faces(shirt)['back']
for fy in range(h):
    for fx in range(w):
        d = abs(fx - w / 2 + 0.5) / (w / 2) + abs(fy - h * 0.45) / h
        if d < 0.55:
            p.blend(shirt, 'back', fx, fy, (176, 150, 70), 0.28 * (1 - d))
for fy in range(2, 6):
    p.blend(shirt, 'back', 3, fy, (156, 160, 96), 0.8)
    p.blend(shirt, 'back', 2, fy, (60, 52, 40), 0.35)
    p.blend(shirt, 'back', 4, fy, (60, 52, 40), 0.35)
p.blend(shirt, 'back', 3, 6, (110, 96, 120), 0.5)
for side in ('back', 'west', 'east'):
    x, y, w, h = faces(shirt)[side]
    for fx in range(w):
        if fx % 2 == 0:
            p.blend(shirt, side, fx, h - 1, (150, 140, 112), 0.5)
chest = p.cube('chest', 0)
x, y, w, h = faces(chest)['back']
for fx in range(0, w, 2):
    p.blend(chest, 'back', fx, 0, (170, 160, 130), 0.4)
for i in range(3):
    fx, fy = int(q.integers(1, w - 1)), int(q.integers(1, h))
    p.blend(chest, 'back', fx, fy, (150, 130, 70), 0.45)
p.blend(chest, 'back', w - 3, 2, (98, 22, 20), 0.6)
for c in p.cubes_of('right_leg'):
    for side in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(c)[side]
        for fx in range(w):
            p.blend(c, side, fx, h - 1, (38, 34, 32), 0.75)
            if q.random() < 0.3:
                p.blend(c, side, fx, h - 2, (98, 86, 66), 0.3)

p.save(sys.argv[2], sys.argv[3])
