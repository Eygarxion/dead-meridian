import numpy as np
import sys
from paint import Painter, skin, cloth, flat, flesh, bone, drip, faces, sunken_eyes, gash, boil

p = Painter(sys.argv[1], 51)

hide = skin((150, 104, 96), var=40, blotch=(96, 112, 88), blotch_amount=0.42, veins=(92, 40, 60), sores=0.02, alt=(164, 120, 104))
dark_hide = skin((124, 84, 80), var=40, blotch=(80, 92, 72), blotch_amount=0.45, veins=(80, 32, 50), alt=(140, 96, 84))
muscle = flesh((140, 44, 40))
tumor = skin((150, 92, 124), var=34, blotch=(110, 60, 90), blotch_amount=0.5, veins=(90, 30, 60), sores=0.05, sore_color=(200, 190, 110))
rags = cloth((70, 66, 46), stain=(46, 36, 26), stain_amount=0.4, blood=0.3, tear=0.35, under=hide)
spur = bone((206, 194, 164))

p.fill(p.cube('right_leg', 0), rags)
for c in p.cubes_of('right_shin'):
    p.fill(c, dark_hide)
toe = p.cube('right_shin', 1)
x, y, w, h = faces(toe)['front']
for fx in range(0, w, 2):
    p.px(toe, 'front', fx, 0, (60, 40, 30))
p.fill(p.cube('body', 0), rags)

t = p.cubes_of('torso')
p.fill(t[0], hide)
gash(p, t[0], 'front', 4, 12, 6)
gash(p, t[0], 'west', 3, 4, 5, horizontal=False)
gash(p, t[0], 'east', 6, 8, 4, horizontal=False)
p.fill(t[1], muscle)
x, y, w, h = faces(t[1])['front']
for row in (1, 3, 5):
    for fx in range(1, w - 1):
        p.blend(t[1], 'front', fx, row, (214, 196, 168), 0.5)
p.fill(t[2], tumor)
p.fill(t[3], tumor)
for c in (t[2], t[3]):
    x, y, w, h = faces(c)['front']
    for i in range(3):
        fx, fy = int(p.rng.integers(1, w - 1)), int(p.rng.integers(1, h - 1))
        p.px(c, 'front', fx, fy, (220, 210, 120))
        p.px(c, 'front', fx, fy, (220, 210, 120), alpha=150, glow=True)
p.fill(t[4], dark_hide)
p.fill(t[5], dark_hide)
for c in t[6:]:
    p.fill(c, spur)

head = p.cube('head', 0)
p.fill(head, dark_hide)
sunken_eyes(p, head, 3, gap=3, pupil=(255, 70, 50), socket=(18, 10, 10))
sunken_eyes(p, head, 4, gap=6, pupil=(255, 90, 60), socket=(18, 10, 10))
p.fill(p.cube('head', 1), skin((110, 76, 72), var=30))
x, y, w, h = faces(head)['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(head, 'bottom', fx, fy, (70, 16, 18))
for fx in range(1, w - 1, 2):
    p.px(head, 'bottom', fx, 0, (214, 204, 170))
jaw = p.cubes_of('jaw')
p.fill(jaw[0], dark_hide)
x, y, w, h = faces(jaw[0])['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw[0], 'top', fx, fy, (88, 20, 22))
for fx in range(0, w, 2):
    p.px(jaw[0], 'top', fx, 0, (214, 204, 170))
drip(p, jaw[0], 'front', 3, 0, 3)
drip(p, jaw[0], 'front', 5, 0, 2)
for c in jaw[1:]:
    p.fill(c, spur)

def sculpt(c, top=1.12, bottom=0.78):
    for face, (x, y, w, h) in faces(c).items():
        for fy in range(h):
            t = fy / max(h - 1, 1) if face not in ('top', 'bottom') else 0.5
            k = top + (bottom - top) * t
            if face == 'top':
                k = top + 0.04
            if face == 'bottom':
                k = bottom - 0.08
            for fx in range(w):
                p.img[y + fy, x + fx, :3] = np.clip(p.img[y + fy, x + fx, :3] * k, 0, 255)


def fibers(c, sides, strength=0.75):
    for face in sides:
        x, y, w, h = faces(c)[face]
        for fx in range(w):
            for fy in range(h):
                n = p.big[y + fy, x + fx]
                if n > 0.5:
                    p.blend(c, face, fx, fy, (146, 52, 44), strength * min((n - 0.5) * 4, 1.0))
                    if (fx + int(p.fine[y + fy, x + fx] * 3)) % 3 == 0:
                        p.blend(c, face, fx, fy, (100, 32, 30), 0.3 * strength)


def veins(c, face, count):
    x, y, w, h = faces(c)[face]
    for _ in range(count):
        fx = int(p.rng.integers(0, w))
        for fy in range(h):
            fx = min(max(fx + int(p.rng.integers(-1, 2)), 0), w - 1)
            p.blend(c, face, fx, fy, (84, 40, 70), 0.55)


upper = p.cubes_of('right_arm')
for i, c in enumerate(upper):
    p.fill(c, hide if i in (0, 1, 3, 4, 6) else dark_hide)
fibers(upper[0], ('front', 'west', 'top'), 0.6)
fibers(upper[3], ('front', 'west', 'east'), 0.8)
fibers(upper[4], ('front', 'west', 'east', 'top'), 0.85)
fibers(upper[6], ('west', 'front', 'back'), 0.7)
veins(upper[1], 'front', 2)
veins(upper[2], 'west', 2)
for c, (top, bottom) in zip(upper, ((1.18, 0.9), (1.05, 0.82), (0.92, 0.74), (1.2, 0.8), (1.3, 0.92), (1.0, 0.76), (1.15, 0.85))):
    sculpt(c, top, bottom)
fore = p.cubes_of('right_forearm')
for i, c in enumerate(fore[:5]):
    p.fill(c, dark_hide if i in (0, 3) else hide)
fibers(fore[3], ('west', 'front', 'back'), 0.75)
fibers(fore[4], ('front',), 0.7)
gash(p, fore[1], 'front', 2, 1, 4)
veins(fore[0], 'front', 3)
veins(fore[1], 'west', 2)
for c, (top, bottom) in zip(fore, ((1.12, 0.86), (1.0, 0.8), (0.9, 0.72), (1.15, 0.82), (1.12, 0.84))):
    sculpt(c, top, bottom)
p.fill(fore[5], spur)
hand = p.cubes_of('right_hand')
knuckle = skin((150, 106, 96), var=26, blotch=(100, 72, 66), blotch_amount=0.3)
p.fill(hand[0], dark_hide)
for face in ('front', 'top', 'west', 'east'):
    x, y, w, h = faces(hand[0])[face]
    for i in range(1, w - 1, 2):
        for fy in range(h):
            p.blend(hand[0], face, i, fy, (96, 60, 54), 0.22)
x, y, w, h = faces(hand[0])['front']
for fx in (1, 3, 5, 7):
    if fx < w:
        p.blend(hand[0], 'front', fx, 1, (120, 50, 60), 0.5)
        p.blend(hand[0], 'front', fx, 2, (120, 50, 60), 0.35)
for c in hand[1:5]:
    p.fill(c, knuckle)
    for face in ('front', 'top'):
        x, y, w, h = faces(c)[face]
        for fx in range(w):
            p.blend(c, face, fx, 0, (210, 176, 150), 0.6)
    x, y, w, h = faces(c)['bottom']
    for fy in range(h):
        for fx in range(w):
            p.blend(c, 'bottom', fx, fy, (64, 46, 38), 0.6)
fingers = hand[5]
p.fill(fingers, knuckle)
for face in ('back', 'bottom', 'top'):
    x, y, w, h = faces(fingers)[face]
    for fx in range(1, w, 2):
        for fy in range(h):
            p.blend(fingers, face, fx, fy, (70, 44, 40), 0.55)
x, y, w, h = faces(fingers)['back']
for fx in range(0, w, 2):
    p.px(fingers, 'back', fx, h - 1, (50, 40, 30))
p.fill(hand[6], knuckle)
x, y, w, h = faces(hand[6])['bottom']
p.px(hand[6], 'bottom', 1, h - 1, (50, 40, 30))

p.save(sys.argv[2], sys.argv[3])
