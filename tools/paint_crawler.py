import sys
from paint import Painter, skin, cloth, flat, flesh, bone, hair, drip, faces, sunken_eyes, gash

p = Painter(sys.argv[1], 83)

rot = skin((118, 134, 104), var=32, blotch=(88, 78, 98), blotch_amount=0.38, veins=(74, 60, 90), sores=0.02, alt=(134, 128, 100))
plaid = cloth((140, 46, 40), var=18, stain=(60, 46, 36), stain_amount=0.4, blood=0.3, tear=0.2, under=rot, stripes=(40, 30, 30), stripe_every=3)
gore = flesh((120, 26, 24))
spine = bone((200, 188, 160))

b = p.cubes_of('body')
p.fill(b[0], plaid)
x, y, w, h = faces(b[0])['front']
for fy in range(h):
    p.px(b[0], 'front', w // 2, fy, (210, 200, 180) if fy % 3 == 1 else (90, 30, 26))
p.fill(b[1], gore)
x, y, w, h = faces(b[0])['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(b[0], 'bottom', fx, fy, (110, 24, 22))
g = p.cubes_of('guts')
p.fill(g[0], spine)
p.fill(g[1], gore)
p.fill(g[2], flesh((150, 70, 80)))

head = p.cube('head', 0)
p.fill(head, rot)
x, y, w, h = faces(head)['front']
p.px(head, 'front', 1, 3, (24, 18, 16))
p.px(head, 'front', 2, 3, (24, 18, 16))
p.px(head, 'front', 2, 3, (236, 220, 140))
p.px(head, 'front', 2, 3, (236, 220, 140), alpha=210, glow=True)
p.blend(head, 'front', 1, 2, (40, 34, 36), 0.5)
p.blend(head, 'front', 2, 2, (40, 34, 36), 0.5)
p.blend(head, 'front', 1, 4, (70, 50, 60), 0.5)
for fx, fy in ((5, 3), (6, 3), (5, 4), (6, 4)):
    p.px(head, 'front', fx, fy, (70, 18, 18))
p.px(head, 'front', 5, 3, (30, 8, 8))
drip(p, head, 'front', 6, 5, 2)
p.blend(head, 'front', 3, 4, (60, 50, 44), 0.6)
p.blend(head, 'front', 4, 4, (60, 50, 44), 0.6)
for fx in range(1, 7):
    p.px(head, 'front', fx, 6, (36, 10, 10))
for fx in (5, 6):
    p.px(head, 'front', fx, 5, (120, 30, 28))
    p.px(head, 'front', fx, 6, (210, 198, 160) if fx == 5 else (200, 186, 150))
for fx in (2, 4):
    p.px(head, 'front', fx, 6, (196, 186, 154))
p.blend(head, 'front', 3, 7, (90, 20, 18), 0.7)
scalp = hair((58, 48, 38))
bald = skin((128, 136, 110), var=28, blotch=(96, 84, 100), blotch_amount=0.3)
for face in ('top', 'back', 'west', 'east', 'front'):
    x, y, w, h = faces(head)[face]
    tex = scalp(p, x, y, w, h, face)
    rows = h if face == 'top' else (1 if face == 'front' else 3)
    for fy in range(rows):
        for fx in range(w):
            patch = p.big[y + fy, x + fx] > 0.58
            if face == 'top' and patch:
                continue
            if p.rng.random() < 0.9 - (fy * 0.2 if face != 'top' else 0):
                p.px(head, face, fx, fy, tuple(int(v) for v in tex[fy, fx]))
x, y, w, h = faces(head)['top']
for fy in range(h):
    for fx in range(w):
        if p.big[y + fy, x + fx] > 0.58:
            p.blend(head, 'top', fx, fy, (120, 96, 92), 0.35)
gash(p, head, 'west', 2, 3, 3)

arm = p.cube('right_arm', 0)
p.fill(arm, rot)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm)[side]
    for fy in range(3):
        for fx in range(w):
            p.blend(arm, side, fx, fy, (140, 46, 40), 0.9)
    for fx in range(w):
        p.blend(arm, side, fx, h - 1, (60, 44, 34), 0.7)
gash(p, arm, 'front', 0, 6, 2)

q = __import__('numpy').random.default_rng(183)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(b[0])[side]
    for fx in range(w):
        r = q.random()
        if r < 0.3:
            p.blend(b[0], side, fx, h - 1, (70, 18, 16), 0.7)
        elif r < 0.6:
            p.blend(b[0], side, fx, h - 1, (90, 30, 26), 0.6)
        if q.random() < 0.25:
            p.blend(b[0], side, fx, h - 2, (110, 34, 30), 0.4)
    for fy in range(1, h - 2, 3):
        for fx in range(w):
            if (fx + fy) % 3 == 0:
                p.blend(b[0], side, fx, fy, (176, 76, 66), 0.25)
x, y, w, h = faces(b[0])['back']
p.blend(b[0], 'back', 2, 3, (36, 26, 26), 0.6)
p.blend(b[0], 'back', 3, 3, (118, 134, 104), 0.7)
p.blend(b[0], 'back', 5, 6, (118, 134, 104), 0.6)
x, y, w, h = faces(b[0])['top']
for fx in range(w):
    p.blend(b[0], 'top', fx, 0, (150, 56, 48), 0.3)
for face in ('top', 'west', 'east', 'back'):
    x, y, w, h = faces(head)[face]
    rows = h if face == 'top' else 3
    for fy in range(rows):
        for fx in range(w):
            if face == 'top' and p.big[y + fy, x + fx] > 0.58:
                continue
            v = q.random()
            if v < 0.1:
                p.blend(head, face, fx, fy, (88, 74, 58), 0.5)
            elif v < 0.17:
                p.blend(head, face, fx, fy, (34, 26, 22), 0.55)
for side in ('west', 'east'):
    x, y, w, h = faces(head)[side]
    p.blend(head, side, w - 2, 3, (52, 42, 34), 0.6)

p.save(sys.argv[2], sys.argv[3])
