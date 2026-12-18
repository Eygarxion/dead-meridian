import sys
from paint import Painter, skin, cloth, flat, hair, drip, faces, sunken_eyes, gash

p = Painter(sys.argv[1], 61)

rot = skin((112, 132, 100), var=32, blotch=(84, 76, 96), blotch_amount=0.35, veins=(70, 60, 88), sores=0.02, alt=(128, 132, 104))
hoodie = cloth((58, 66, 54), var=20, stain=(36, 30, 24), stain_amount=0.35, blood=0.3, tear=0.2, under=rot)
jeans = cloth((52, 72, 108), var=24, stain=(60, 52, 40), stain_amount=0.35, blood=0.15, tear=0.25, under=rot)
shirt = cloth((150, 140, 120), stain=(90, 70, 50), stain_amount=0.4, blood=0.35)

leg = p.cube('right_leg', 0)
p.fill(leg, jeans)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(leg)[side]
    for fx in range(w):
        p.px(leg, side, fx, h - 1, (40, 34, 30))
        p.px(leg, side, fx, h - 2, (60, 52, 46))
b = p.cubes_of('body')
p.fill(b[0], shirt)
p.fill(b[1], hoodie)
x, y, w, h = faces(b[1])['front']
for fy in range(1, h):
    p.blend(b[1], 'front', w // 2, fy, (30, 30, 28), 0.6)
p.px(b[1], 'front', 3, 1, (200, 196, 180))
p.px(b[1], 'front', 5, 1, (200, 196, 180))
p.px(b[1], 'front', 3, 2, (200, 196, 180))
p.px(b[1], 'front', 5, 3, (200, 196, 180))
p.fill(b[2], hoodie)

head = p.cube('head', 0)
p.fill(head, rot)
sunken_eyes(p, head, 4, gap=2, pupil=(240, 200, 110))
gash(p, head, 'front', 5, 1, 3, horizontal=False)
x, y, w, h = faces(head)['top']
messy = hair((48, 40, 32))
for face in ('top', 'west', 'east', 'back', 'front'):
    x, y, w, h = faces(head)[face]
    rows = h if face == 'top' else (2 if face == 'front' else 4)
    tex = messy(p, x, y, w, h, face)
    for fy in range(rows):
        for fx in range(w):
            if face == 'top' or p.rng.random() < 0.85 - fy * 0.15:
                p.px(head, face, fx, fy, tuple(int(v) for v in tex[fy, fx]))
jaw = p.cube('head', 1)
p.fill(jaw, flat((120, 40, 38), 20))
for fx in range(6):
    p.px(jaw, 'front', fx, 0, (210, 200, 168) if fx % 2 == 0 else (60, 14, 16))
drip(p, jaw, 'front', 1, 1, 1)
drip(p, jaw, 'front', 4, 1, 1)

arm = p.cubes_of('right_arm')
p.fill(arm[0], rot)
gash(p, arm[0], 'front', 1, 7, 3)
p.fill(arm[1], hoodie)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm[1])[side]
    for fx in range(w):
        if p.rng.random() < 0.5:
            p.px(arm[1], side, fx, h - 1, (0, 0, 0), alpha=0)

q = __import__('numpy').random.default_rng(161)
sole = (30, 27, 26)
canvas = (150, 146, 134)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(leg)[side]
    for fx in range(w):
        p.px(leg, side, fx, h - 1, sole)
        p.blend(leg, side, fx, h - 2, canvas, 0.85)
        p.blend(leg, side, fx, h - 3, (38, 50, 74), 0.55)
        if q.random() < 0.35:
            p.blend(leg, side, fx, h - 3, (150, 140, 120), 0.35)
    for fx in range(w):
        if q.random() < 0.45:
            p.blend(leg, side, fx, h - 2, (96, 78, 54), 0.5)
for fx in (1, 2):
    p.px(leg, 'front', fx, 10, (214, 208, 190))
p.blend(leg, 'front', 0, 10, (60, 56, 52), 0.6)
x, y, w, h = faces(leg)['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(leg, 'bottom', fx, fy, (40, 36, 34) if (fx + fy) % 3 else (58, 54, 50))
for fy in (3, 5, 8):
    for fx in range(w):
        if q.random() < 0.5:
            p.blend(leg, 'front', fx, fy, (96, 120, 156), 0.2)
p.blend(leg, 'front', 1, 6, (116, 140, 170), 0.5)
p.blend(leg, 'front', 2, 6, (116, 140, 170), 0.45)
p.blend(leg, 'front', 1, 7, (38, 28, 26), 0.5)
hood = b[1]
x, y, w, h = faces(hood)['front']
for fx in range(1, w - 1):
    p.blend(hood, 'front', fx, 6, (40, 46, 38), 0.55)
p.blend(hood, 'front', 1, 7, (40, 46, 38), 0.55)
p.blend(hood, 'front', w - 2, 7, (40, 46, 38), 0.55)
for side in ('front', 'back', 'west', 'east'):
    x, y, w, h = faces(hood)[side]
    for fx in range(w):
        p.blend(hood, side, fx, h - 1, (34, 38, 32), 0.6)
        if q.random() < 0.3:
            p.blend(hood, side, fx, h - 2, (92, 100, 82), 0.3)
    for i in range(2):
        fx, fy = int(q.integers(0, w)), int(q.integers(1, h - 1))
        p.blend(hood, side, fx, fy, (84, 94, 76), 0.35)
x, y, w, h = faces(hood)['back']
p.blend(hood, 'back', 2, 4, (112, 132, 100), 0.85)
p.blend(hood, 'back', 3, 4, (24, 20, 18), 0.7)
for c in (arm[1],):
    for side in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(c)[side]
        for fy in range(h):
            if fy % 3 == 1:
                p.blend(c, side, 0, fy, (74, 84, 68), 0.3)
x, y, w, h = faces(arm[1])['east']
p.blend(arm[1], 'east', 2, 3, (118, 132, 100), 0.8)
for face in ('top', 'west', 'east', 'back'):
    x, y, w, h = faces(head)[face]
    rows = h if face == 'top' else 3
    for fy in range(rows):
        for fx in range(w):
            if q.random() < 0.12:
                p.blend(head, face, fx, fy, (82, 70, 56), 0.55)
            elif q.random() < 0.08:
                p.blend(head, face, fx, fy, (30, 24, 20), 0.6)
for fx in (2, 5):
    p.blend(head, 'front', fx, 2, (48, 40, 32), 0.7)

p.save(sys.argv[2], sys.argv[3])
