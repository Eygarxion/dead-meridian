import sys
from paint import Painter, skin, cloth, flat, faces, gash, drip

p = Painter(sys.argv[1], 129)

ash = skin((158, 150, 146), var=24, blotch=(120, 104, 118), blotch_amount=0.3, veins=(104, 92, 120), sores=0.012, alt=(170, 160, 150))
dress = cloth((92, 26, 34), var=20, stain=(44, 22, 20), stain_amount=0.45, blood=0.18, tear=0.3, under=ash, stripes=(150, 110, 50), stripe_every=5)
shawl = cloth((62, 44, 70), var=18, stain=(30, 24, 28), stain_amount=0.4, blood=0.1, tear=0.2, stripes=(168, 132, 70), stripe_every=3)
HAIR = [(18, 16, 18), (30, 26, 28), (46, 40, 40), (64, 58, 56)]
NAIL = (44, 36, 34)


def hair(c, faces_to, ragged=True):
    for face in faces_to:
        x, y, w, h = faces(c)[face]
        if w <= 0 or h <= 0:
            continue
        cut = [h - int(p.rng.integers(0, max(1, h // 3))) for _ in range(w)] if ragged else [h] * w
        for fx in range(w):
            strand = int(p.rng.integers(0, 4))
            for fy in range(h):
                if fy >= cut[fx]:
                    p.px(c, face, fx, fy, (0, 0, 0), alpha=0)
                    continue
                tone = HAIR[(strand + (fy // 3) % 2) % 4]
                if fx % 2 == 1 and fy > h * 0.55 and p.rng.random() < 0.35:
                    p.px(c, face, fx, fy, (0, 0, 0), alpha=0)
                else:
                    p.px(c, face, fx, fy, tone)


def plane(c, material):
    for face, (x, y, w, h) in faces(c).items():
        if w > 0 and h > 0:
            rgb = material(p, x, y, w, h, face)
            for fy in range(h):
                for fx in range(w):
                    p.px(c, face, fx, fy, tuple(int(v) for v in rgb[fy, fx]))
                    if fy == h - 1 and fx % 2 == 0:
                        p.px(c, face, fx, fy, (0, 0, 0), alpha=0)


thigh = p.cube('right_leg', 0)
p.fill(thigh, ash)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(thigh)[face]
    for fy in range(0, 3):
        for fx in range(w):
            p.blend(thigh, face, fx, fy, (92, 26, 34), 0.8)
gash(p, thigh, 'front', 1, 6, 3, horizontal=False)
knee = p.cube('right_leg', 1)
p.fill(knee, skin((176, 166, 160), var=18, blotch=(130, 110, 120), blotch_amount=0.3))
shin = p.cube('right_shin', 0)
p.fill(shin, ash)
x, y, w, h = faces(shin)['front']
for fy in range(h):
    p.blend(shin, 'front', 0, fy, (110, 98, 120), 0.3)
drip(p, shin, 'west', 1, 2, 4)
foot = p.cube('right_shin', 1)
p.fill(foot, ash)
for i in (2, 3):
    toe = p.cube('right_shin', i)
    p.fill(toe, flat(NAIL, 8))

p.fill(p.cube('hips', 0), dress)
for i in range(4):
    plane(p.cube('skirt', i), dress)

waist = p.cube('torso', 0)
p.fill(waist, dress)
chest = p.cube('torso', 1)
p.fill(chest, dress)
x, y, w, h = faces(chest)['front']
for fy in range(0, 3):
    for fx in range(2, w - 2):
        p.px(chest, 'front', fx, fy, tuple(int(v) for v in ash(p, x + fx, y + fy, 1, 1, 'front')[0, 0]))
for fx in range(3, w - 3):
    p.blend(chest, 'front', fx, 1, (90, 80, 96), 0.5)
p.fill(p.cube('torso', 2), shawl)
for face in ('front', 'back', 'west', 'east'):
    x, y, w, h = faces(p.cube('torso', 2))[face]
    for fx in range(w):
        if fx % 2 == 0:
            p.px(p.cube('torso', 2), face, fx, h - 1, (196, 160, 90))
spine = p.cube('torso', 3)
p.fill(spine, skin((176, 166, 160), var=14))

p.fill(p.cube('neck', 0), ash)

skull = p.cube('head', 0)
p.fill(skull, ash)
x, y, w, h = faces(skull)['front']
for fy in range(h):
    for fx in range(w):
        p.blend(skull, 'front', fx, fy, (40, 34, 38), 0.45)
for ex in (1, 3):
    p.px(skull, 'front', ex, 3, (8, 6, 8))
    p.px(skull, 'front', ex, 3, (240, 60, 50), alpha=255, glow=True)
    p.px(skull, 'front', ex, 4, (60, 20, 20))
for fx in range(1, w - 1):
    p.px(skull, 'front', fx, h - 1, (24, 10, 12))
for face in ('top', 'west', 'east', 'back'):
    x, y, w, h = faces(skull)[face]
    for fy in range(h):
        for fx in range(w):
            p.px(skull, face, fx, fy, HAIR[(fx + fy) % 3])
cap = p.cube('head', 1)
p.fill(cap, flat(HAIR[1], 10))
hair(cap, ('top', 'west', 'east', 'back', 'front', 'bottom'), ragged=False)

jaw = p.cube('jaw', 0)
p.fill(jaw, ash)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (40, 14, 18))
x, y, w, h = faces(jaw)['front']
for fx in range(w):
    p.px(jaw, 'front', fx, 0, (206, 196, 170) if fx % 2 == 0 else (40, 14, 18))

for i in range(3):
    hair(p.cube('fringe', i), ('front', 'back'))
fr = p.cube('fringe', 0)
x, y, w, h = faces(fr)['front']
for fy in range(3, 6):
    p.px(fr, 'front', 1, fy, (0, 0, 0), alpha=0)
    p.px(fr, 'front', 4, fy, (0, 0, 0), alpha=0)
for i in range(3):
    c = p.cube('mane', i)
    hair(c, ('front', 'back', 'west', 'east'))

arm = p.cube('right_arm', 0)
p.fill(arm, ash)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm)[face]
    for fy in range(0, 4):
        for fx in range(w):
            p.blend(arm, face, fx, fy, (62, 44, 70), 0.85)
gash(p, arm, 'west', 0, 6, 3, horizontal=False)
fore = p.cube('right_forearm', 0)
p.fill(fore, ash)
for face in ('front', 'west'):
    x, y, w, h = faces(fore)[face]
    for fy in range(0, h, 4):
        p.blend(fore, face, 0, fy, (120, 96, 60), 0.6)
        p.blend(fore, face, 1, fy, (190, 160, 80), 0.6)
hand = p.cube('right_forearm', 1)
p.fill(hand, ash)
for i in (2, 3, 4):
    f = p.cube('right_forearm', i)
    p.fill(f, ash)
    for face in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(f)[face]
        for fy in range(h - 2, h):
            p.px(f, face, 0, fy, NAIL)

p.save(sys.argv[2], sys.argv[3])
