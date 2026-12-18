import sys
from paint import Painter, skin, cloth, flat, hair, drip, faces

p = Painter(sys.argv[1], 37)

pale = skin((150, 160, 144), var=24, blotch=(112, 114, 136), blotch_amount=0.3, veins=(100, 96, 132), alt=(166, 162, 150))
pajama = cloth((214, 148, 168), var=16, stain=(120, 110, 80), stain_amount=0.38, blood=0.22, tear=0.12, under=pale)
pants = cloth((222, 176, 188), var=14, stain=(110, 100, 74), stain_amount=0.42, blood=0.1, stripes=(250, 222, 230), stripe_every=3)
brown = hair((62, 44, 32), var=22)
socket = (34, 22, 28)
blood = (116, 18, 22)
seam = (176, 104, 128)
thread = (246, 230, 236)
clip = (232, 110, 150)


def hair_fill(c, sides=None):
    p.fill(c, brown, sides)
    for face, (x, y, w, h) in faces(c).items():
        if sides is not None and face not in sides:
            continue
        for fy in range(h):
            for fx in range(w):
                r = p.rng.random()
                if r < 0.16:
                    p.blend(c, face, fx, fy, (104, 76, 54), 0.55)
                elif r < 0.28:
                    p.blend(c, face, fx, fy, (30, 20, 16), 0.5)
                elif face in ('front', 'back', 'west', 'east') and fx % 2 == 0:
                    p.blend(c, face, fx, fy, (46, 32, 24), 0.25)


def hem(c, faces_to, color, row_from_bottom=0, t=0.7):
    for face in faces_to:
        x, y, w, h = faces(c)[face]
        for fx in range(w):
            p.blend(c, face, fx, h - 1 - row_from_bottom, color, t)


for leg in (p.cube('right_leg', 0),):
    p.fill(leg, pants)
    for side in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(leg)[side]
        for fx in range(w):
            p.blend(leg, side, fx, h - 1, (150, 160, 144), 0.9)
            p.blend(leg, side, fx, h - 2, (150, 160, 144), 0.6)
            p.blend(leg, side, fx, h - 3, seam, 0.45)
    p.blend(leg, 'front', 1, 3, blood, 0.35)
    p.blend(leg, 'front', 1, 4, (90, 70, 60), 0.4)
foot = p.cube('right_leg', 1)
p.fill(foot, pale)
x, y, w, h = faces(foot)['front']
for fx in range(w):
    p.blend(foot, 'front', fx, 0, (70, 60, 62), 0.4)

torso = p.cube('body', 0)
p.fill(torso, pajama)
for fy, fx in ((2, 1), (4, 4), (6, 1), (1, 4), (6, 5)):
    p.px(torso, 'front', fx, fy, (250, 236, 150))
    p.blend(torso, 'front', fx + 1, fy, (250, 236, 150), 0.35)
for side in ('west', 'east'):
    x, y, w, h = faces(torso)[side]
    for fy in range(h):
        p.blend(torso, side, w // 2, fy, seam, 0.55)
        if fy % 2 == 0:
            p.blend(torso, side, w // 2, fy, thread, 0.3)
x, y, w, h = faces(torso)['back']
for fy in range(2, 6):
    p.blend(torso, 'back', 2, fy, (60, 40, 44), 0.5)
    p.blend(torso, 'back', 3, fy, (150, 160, 144), 0.85)
    if fy % 2 == 0:
        p.blend(torso, 'back', 2, fy, thread, 0.45)
        p.blend(torso, 'back', 4, fy, thread, 0.45)
p.blend(torso, 'back', 4, 3, (60, 40, 44), 0.5)
drip(p, torso, 'back', 3, 6, 1, blood)
skirt = p.cube('body', 1)
p.fill(skirt, pajama)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(skirt)[face]
    for fx in range(w):
        p.blend(skirt, face, fx, 0, seam, 0.5)
        if fx % 2 == 0:
            p.blend(skirt, face, fx, h - 1, (250, 214, 226), 0.6)
        elif p.rng.random() < 0.4:
            p.blend(skirt, face, fx, h - 1, (120, 80, 96), 0.5)
collar = p.cube('body', 2)
p.fill(collar, flat((246, 222, 230), 10))
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(collar)[face]
    for fx in range(w):
        if fx % 2 == 1:
            p.blend(collar, face, fx, 0, seam, 0.5)
patch = p.cube('body', 3)
p.fill(patch, flat((196, 120, 146), 10))
for face in ('front', 'west', 'east', 'top', 'bottom'):
    x, y, w, h = faces(patch)[face]
    for fy in range(h):
        for fx in range(w):
            if (fx + fy) % 2 == 0:
                p.blend(patch, face, fx, fy, (236, 200, 212), 0.45)

jaw = p.cube('head', 0)
p.fill(jaw, pale)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (100, 26, 34) if fy < h - 3 else (62, 16, 22))
for fy in range(2, 5):
    for fx in range(3, 5):
        p.px(jaw, 'top', fx, fy, (150, 64, 76))
for fx in range(1, w - 1):
    p.px(jaw, 'top', fx, 0, (206, 196, 176) if fx % 2 else (100, 26, 34))
x, y, w, h = faces(jaw)['front']
for fx in range(w):
    p.blend(jaw, 'front', fx, h - 1, (110, 116, 108), 0.4)
p.px(jaw, 'front', 3, 0, (64, 30, 36))
p.px(jaw, 'front', 4, 0, (64, 30, 36))
drip(p, jaw, 'front', 2, 0, 2, blood)
drip(p, jaw, 'front', 5, 0, 1, blood)
for side in ('west', 'east'):
    x, y, w, h = faces(jaw)[side]
    for fx in range(w):
        p.blend(jaw, side, fx, 0, (120, 128, 118), 0.3)

face = p.cube('skull', 0)
p.fill(face, pale)
x, y, w, h = faces(face)['front']
for fx, fy in ((1, 1), (2, 1), (5, 1), (6, 1)):
    p.blend(face, 'front', fx, fy, (96, 88, 106), 0.5)
for ex in (1, 5):
    p.px(face, 'front', ex, 2, socket)
    p.px(face, 'front', ex + 1, 2, socket)
    p.blend(face, 'front', ex, 3, (76, 60, 80), 0.6)
    p.blend(face, 'front', ex + 1, 3, (76, 60, 80), 0.45)
p.px(face, 'front', 2, 2, (214, 40, 36))
p.px(face, 'front', 5, 2, (214, 40, 36))
p.px(face, 'front', 2, 2, (220, 50, 40), alpha=150, glow=True)
p.px(face, 'front', 5, 2, (220, 50, 40), alpha=150, glow=True)
for fx in (1, 6):
    for fy in range(3, 6):
        p.blend(face, 'front', fx, fy, blood, 0.75 - (fy - 3) * 0.12)
p.blend(face, 'front', 2, 4, blood, 0.35)
p.blend(face, 'front', 5, 5, blood, 0.3)
p.blend(face, 'front', 3, 3, (124, 132, 122), 0.4)
p.blend(face, 'front', 4, 3, (124, 132, 122), 0.4)
p.blend(face, 'front', 3, 4, (100, 94, 98), 0.5)
p.blend(face, 'front', 4, 4, (100, 94, 98), 0.5)
for fx in range(2, 6):
    p.blend(face, 'front', fx, 5, (96, 62, 70), 0.4)
x, y, w, h = faces(face)['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(face, 'bottom', fx, fy, (74, 20, 26))
for fx in range(1, w - 1):
    p.px(face, 'bottom', fx, 0, (206, 196, 176) if fx % 2 else (74, 20, 26))
for side in ('west', 'east'):
    p.blend(face, side, 1, 3, (110, 120, 112), 0.4)

hair_fill(p.cube('skull', 1))
x, y, w, h = faces(p.cube('skull', 1))['front']
for fx in range(w):
    if fx % 3 == 1:
        p.blend(p.cube('skull', 1), 'front', fx, h - 1, (30, 20, 16), 0.6)
for i in (2, 3):
    hair_fill(p.cube('skull', i))
    c = p.cube('skull', i)
    for side in ('front', 'west', 'east', 'back'):
        x, y, w, h = faces(c)[side]
        for fx in range(w):
            if p.rng.random() < 0.5:
                p.blend(c, side, fx, h - 1, (30, 20, 16), 0.5)
bangs = p.cube('skull', 4)
hair_fill(bangs)
for fx in range(3):
    p.blend(bangs, 'front', fx, 1, (30, 22, 18), 0.6)
p.fill(p.cube('skull', 5), flat(clip, 14))
p.blend(p.cube('skull', 5), 'front', 0, 0, (255, 190, 210), 0.6)
hair_fill(p.cube('skull', 6))
p.fill(p.cube('skull', 7), flat(clip, 14))

back = p.cube('back_hair', 0)
hair_fill(back)
x, y, w, h = faces(back)['back']
for fx in range(w):
    for fy in range(h):
        if fx % 2 == 1:
            p.blend(back, 'back', fx, fy, (40, 28, 20), 0.3)
    if p.rng.random() < 0.5:
        p.blend(back, 'back', fx, h - 1, (30, 20, 16), 0.55)
p.blend(back, 'back', 5, 3, (80, 56, 40), 0.4)
p.blend(back, 'back', 2, 6, (100, 26, 30), 0.45)
for i in (1, 2):
    hair_fill(p.cube('back_hair', i))
for lock in ('right_lock', 'left_lock'):
    c = p.cube(lock, 0)
    hair_fill(c)
    hem(c, ('front', 'west', 'east', 'back'), (26, 18, 14), 0, 0.5)

arm = p.cube('right_arm', 0)
p.fill(arm, pale)
for side in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(arm)[side]
    for fy in range(3):
        for fx in range(w):
            p.blend(arm, side, fx, fy, (214, 148, 168), 0.92)
    for fx in range(w):
        p.blend(arm, side, fx, 2, seam, 0.55)
        if fx % 2 == 0:
            p.blend(arm, side, fx, 3, (250, 214, 226), 0.5)
x, y, w, h = faces(arm)['top']
for fy in range(h):
    for fx in range(w):
        p.blend(arm, 'top', fx, fy, (214, 148, 168), 0.9)
fore = p.cube('right_forearm', 0)
p.fill(fore, pale)
p.blend(fore, 'front', 0, 1, (120, 104, 132), 0.5)
p.blend(fore, 'front', 1, 2, blood, 0.4)
x, y, w, h = faces(fore)['back']
p.blend(fore, 'back', 1, 0, (90, 80, 110), 0.5)
hand = p.cube('right_forearm', 1)
p.fill(hand, pale)
x, y, w, h = faces(hand)['front']
for fx in range(w):
    p.blend(hand, 'front', fx, 0, (80, 66, 70), 0.35)
x, y, w, h = faces(hand)['bottom']
for fy in range(h):
    for fx in range(w):
        if (fx + fy) % 2 == 0:
            p.blend(hand, 'bottom', fx, fy, (70, 40, 44), 0.5)

p.save(sys.argv[2], sys.argv[3])
