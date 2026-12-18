import sys
from paint import Painter, skin, cloth, flat, drip, faces, gash

p = Painter(sys.argv[1], 71)

pale = skin((176, 172, 158), var=26, blotch=(140, 120, 130), blotch_amount=0.3, veins=(120, 90, 110), sores=0.015, alt=(168, 160, 150))
growth = skin((196, 142, 140), var=40, blotch=(150, 96, 120), blotch_amount=0.5, veins=(120, 50, 80), sores=0.08, sore_color=(214, 200, 120), alt=(206, 170, 140))
gown = cloth((150, 184, 196), var=16, stain=(140, 126, 84), stain_amount=0.45, blood=0.25, tear=0.2, under=pale)
gown_dots = cloth((150, 184, 196), var=16, stain=(140, 126, 84), stain_amount=0.45, blood=0.25, stripes=(120, 156, 176), stripe_every=4)

leg = p.cube('right_leg', 0)
p.fill(leg, pale)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(leg)[side]
    for fx in range(w):
        p.blend(leg, side, fx, h - 1, (90, 70, 60), 0.5)
b = p.cubes_of('body')
p.fill(b[0], pale)
p.fill(b[1], gown_dots)
x, y, w, h = faces(b[1])['back']
for fy in range(h):
    p.px(b[1], 'back', w // 2, fy, (150, 140, 130))
    if fy % 4 == 2:
        p.px(b[1], 'back', w // 2 - 1, fy, (220, 220, 210))

hs = p.cubes_of('head')
p.fill(hs[0], pale)
x, y, w, h = faces(hs[0])['front']
for fx in range(1, w - 1):
    p.px(hs[0], 'front', fx, h - 1, (40, 14, 16))
for fx in (1, 3, 4, 6):
    p.px(hs[0], 'front', fx, h - 1, (190, 180, 150))
p.blend(hs[0], 'front', 5, h - 2, (60, 40, 44), 0.6)
for c in hs[1:]:
    p.fill(c, growth)
    for face in ('front', 'top', 'west', 'east'):
        x, y, w, h = faces(c)[face]
        for i in range(max(1, w * h // 6)):
            fx, fy = int(p.rng.integers(0, w)), int(p.rng.integers(0, h))
            p.blend(c, face, fx, fy, (120, 50, 70), 0.6)
front = hs[1]
x, y, w, h = faces(front)['front']
for fx in range(1, w - 1):
    p.blend(front, 'front', fx, h - 1, (110, 60, 70), 0.6)
p.px(front, 'front', 1, h - 2, (60, 30, 30))
drip(p, front, 'front', 1, h - 1, 1, (210, 190, 120))
jaw = p.cube('jaw', 0)
p.fill(jaw, pale)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (80, 22, 26))
for fx in range(0, w, 2):
    p.px(jaw, 'top', fx, 0, (196, 186, 150))
x, y, w, h = faces(jaw)['front']
for fx in range(1, w - 1):
    p.px(jaw, 'front', fx, 0, (50, 16, 18) if fx % 2 else (190, 180, 150))
drip(p, jaw, 'front', 2, 1, 1)
drip(p, jaw, 'front', 5, 1, 1)
x, y, w, h = faces(hs[0])['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(hs[0], 'bottom', fx, fy, (70, 18, 22))

arm = p.cubes_of('right_arm')
p.fill(arm[0], pale)
gash(p, arm[0], 'front', 0, 8, 2)
x, y, w, h = faces(arm[0])['front']
for fx in range(w):
    p.blend(arm[0], 'front', fx, h - 1, (70, 50, 50), 0.6)
p.fill(arm[1], gown)

q = __import__('numpy').random.default_rng(171)
stitch = (214, 222, 222)
seam = (104, 132, 146)
g = b[1]
for side in ('front', 'back'):
    x, y, w, h = faces(g)[side]
    for fy in range(h):
        p.blend(g, side, 0, fy, seam, 0.45)
        p.blend(g, side, w - 1, fy, seam, 0.45)
        if fy % 2 == 0:
            p.blend(g, side, 1, fy, stitch, 0.35)
            p.blend(g, side, w - 2, fy, stitch, 0.35)
    for fx in range(w):
        p.blend(g, side, fx, h - 1, seam, 0.6)
        if fx % 2 == 1:
            p.blend(g, side, fx, h - 2, stitch, 0.4)
for side in ('west', 'east'):
    x, y, w, h = faces(g)[side]
    for fy in range(h):
        if fy % 2 == 1:
            p.blend(g, side, w // 2, fy, stitch, 0.4)
    for fx in range(w):
        p.blend(g, side, fx, h - 1, seam, 0.6)
x, y, w, h = faces(g)['top']
for fx in range(w):
    p.blend(g, 'top', fx, 0, seam, 0.5)
    p.blend(g, 'top', fx, h - 1, seam, 0.5)
for fy in range(h):
    p.blend(g, 'top', 0, fy, stitch, 0.4)
    p.blend(g, 'top', w - 1, fy, stitch, 0.4)
x, y, w, h = faces(g)['front']
for fy in (2, 3):
    for fx in (6, 7):
        p.blend(g, 'front', fx, fy, (232, 236, 236), 0.7)
p.blend(g, 'front', 6, 3, (60, 90, 120), 0.7)
p.blend(g, 'front', 7, 2, (60, 90, 120), 0.5)
for fy in range(9, 12):
    for fx in range(1, 4):
        p.blend(g, 'front', fx, fy, (150, 176, 150), 0.25 + 0.05 * fy)
x, y, w, h = faces(g)['back']
mid = w // 2
for fy in range(h):
    if fy % 4 != 2:
        p.blend(g, 'back', mid, fy, (176, 168, 150), 0.6)
        if q.random() < 0.5:
            p.blend(g, 'back', mid + 1, fy, (176, 168, 150), 0.35)
for fy in (2, 6, 10):
    p.px(g, 'back', mid - 1, fy, (230, 230, 222))
    p.px(g, 'back', mid + 1, fy, (230, 230, 222))
    p.blend(g, 'back', mid - 2, fy + 1, (230, 230, 222), 0.7)
for i in range(4):
    fx, fy = int(q.integers(1, w - 1)), int(q.integers(4, h - 2))
    p.blend(g, 'back', fx, fy, (140, 126, 84), 0.4)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm[1])[side]
    for fx in range(w):
        p.blend(arm[1], side, fx, h - 1, seam, 0.65)
        if fx % 2 == 0:
            p.blend(arm[1], side, fx, h - 2, stitch, 0.4)
x, y, w, h = faces(arm[1])['top']
for fx in range(w):
    p.blend(arm[1], 'top', fx, 1, stitch, 0.45)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm[0])[side]
    for fx in range(w):
        p.px(arm[0], side, fx, h - 3, (226, 228, 220))
        p.px(arm[0], side, fx, h - 4, (198, 204, 200) if side != 'front' else (226, 228, 220))
p.px(arm[0], 'front', 1, h - 4, (190, 60, 56))
p.px(arm[0], 'front', 1, h - 3, (40, 40, 44))
x, y, w, h = faces(arm[0])['front']
p.blend(arm[0], 'front', 1, 3, (110, 80, 120), 0.6)
p.blend(arm[0], 'front', 1, 4, (92, 64, 104), 0.55)
p.blend(arm[0], 'front', 0, 4, (220, 214, 196), 0.75)
p.blend(arm[0], 'front', 2, 4, (220, 214, 196), 0.75)
p.blend(arm[0], 'front', 1, 5, (130, 96, 120), 0.4)
x, y, w, h = faces(arm[0])['back']
for fy in range(2, h - 4):
    if q.random() < 0.25:
        p.blend(arm[0], 'back', int(q.integers(0, w)), fy, (130, 110, 130), 0.35)

p.save(sys.argv[2], sys.argv[3])
