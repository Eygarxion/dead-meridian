import sys
from paint import Painter, skin, cloth, flat, drip, faces, gash

p = Painter(sys.argv[1], 29)

pale = skin((122, 128, 120), var=28, blotch=(80, 74, 90), blotch_amount=0.35, veins=(64, 56, 80), sores=0.02, alt=(134, 130, 116))
hoodie = cloth((44, 46, 50), var=16, stain=(78, 70, 54), stain_amount=0.3, blood=0.2, tear=0.12, under=pale)
inner = flat((16, 15, 16), 6)
jeans = cloth((46, 54, 70), var=18, stain=(60, 54, 44), stain_amount=0.35, blood=0.1, tear=0.2, under=pale)
shoe = cloth((30, 28, 26), var=10, stain_amount=0.2)

p.fill(p.cube('hips', 0), jeans)
torso = p.cube('torso', 0)
p.fill(torso, hoodie)
x, y, w, h = faces(torso)['front']
for fy in range(1, h):
    p.blend(torso, 'front', w // 2, fy, (20, 20, 22), 0.5)
for fy in (1, 2, 3):
    p.px(torso, 'front', 2, fy, (170, 168, 160))
    p.px(torso, 'front', 5, fy + 1, (170, 168, 160))
pocket = p.cube('torso', 1)
p.fill(pocket, hoodie)
x, y, w, h = faces(pocket)['front']
for fx in range(w):
    p.blend(pocket, 'front', fx, 0, (24, 24, 26), 0.7)

head = p.cube('head', 0)
p.fill(head, inner)
x, y, w, h = faces(head)['front']
for fy in range(h):
    for fx in range(w):
        shade = 0.22 + 0.13 * fy
        p.px(head, 'front', fx, fy, (int(122 * shade), int(128 * shade), int(120 * shade)))
for ex in (1, 5):
    p.px(head, 'front', ex, 2, (10, 8, 8))
    p.px(head, 'front', ex + (1 if ex == 1 else -1), 2, (10, 8, 8))
    pupil = ex + (1 if ex == 1 else -1)
    p.px(head, 'front', pupil, 2, (226, 230, 220))
    p.px(head, 'front', pupil, 2, (226, 230, 220), alpha=210, glow=True)
for fx in range(1, 6):
    p.px(head, 'front', fx, 4, (30, 12, 12) if fx % 2 else (150, 140, 120))
x, y, w, h = faces(head)['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(head, 'bottom', fx, fy, (40, 14, 14))
for c in p.cubes_of('head')[1:]:
    p.fill(c, hoodie)
for i, face in ((1, 'bottom'), (5, 'bottom'), (5, 'back')):
    c = p.cube('head', i)
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        for fx in range(w):
            p.px(c, face, fx, fy, (14, 14, 15))
for i, face in ((2, 'east'), (3, 'west'), (4, 'front')):
    c = p.cube('head', i)
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        for fx in range(w):
            p.px(c, face, fx, fy, (18, 18, 20))
jaw = p.cube('jaw', 0)
p.fill(jaw, skin((70, 74, 70), var=16))
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (60, 20, 22))
for fx in range(0, w, 2):
    p.px(jaw, 'top', fx, 0, (150, 140, 120))
drip(p, jaw, 'front', 2, 0, 2)

sleeve = p.cube('right_arm', 0)
p.fill(sleeve, hoodie)
fore = p.cubes_of('right_forearm')
p.fill(fore[0], pale)
gash(p, fore[0], 'front', 0, 2, 3, horizontal=False)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(fore[0])[side]
    for fx in range(w):
        p.blend(fore[0], side, fx, 0, (44, 46, 50), 0.9)
p.fill(fore[1], pale)
for c in fore[2:]:
    p.fill(c, pale)
    x, y, w, h = faces(c)['front']
    p.px(c, 'front', 0, h - 1, (40, 34, 26))
    p.px(c, 'front', 0, h - 2, (70, 62, 48))
p.fill(p.cube('right_leg', 0), jeans)
p.fill(p.cube('right_shin', 0), jeans)
foot = p.cube('right_foot', 0)
p.fill(foot, shoe)
for fx in range(3):
    p.px(foot, 'front', fx, 0, (190, 186, 176) if fx == 1 else (40, 38, 36))

p.save(sys.argv[2], sys.argv[3])
