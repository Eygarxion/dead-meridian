import json
import math
import sys
import tempfile

from paint import Painter, cloth, faces, flat, flesh, skin

SCALE = 2
SIDES = ('front', 'back', 'west', 'east')
ALL = SIDES + ('top', 'bottom')

data = json.load(open(sys.argv[1]))
data['width'] *= SCALE
data['height'] *= SCALE
for c in data['cubes']:
    for k in ('u', 'v', 'w', 'h', 'd'):
        c[k] *= SCALE
tmp = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False)
json.dump(data, tmp)
tmp.close()
p = Painter(tmp.name, 517)

SKIN = (179, 183, 179)
SHADOW = (116, 127, 131)
GOWN = (69, 107, 118)
DEEP = (38, 52, 61)
BORDO = (116, 60, 73)
CYAN = (112, 221, 229)
WHITE = (228, 245, 245)
STEEL = (92, 100, 108)

sk = skin(SKIN, var=7, blotch=SHADOW, blotch_amount=0.16, veins=(140, 160, 166), sores=0.002, sore_color=BORDO, alt=(188, 191, 186))
gown = cloth(GOWN, var=12, stain=DEEP, stain_amount=0.3, blood=0.1, tear=0.0, weave=True)
gown_torn = cloth(GOWN, var=12, stain=DEEP, stain_amount=0.35, blood=0.16, tear=0.0, weave=True)
strap = flat((70, 62, 56), 10)
metal = flat(STEEL, 10)
brain_mat = flesh((168, 96, 112), 22)


def glow(c, face, fx, fy, rgb, alpha):
    p.px(c, face, fx, fy, rgb, alpha=alpha, glow=True)


def vein(c, face, fx, fy, length, strength=1.0, wander=0.7, branch=0.12, depth=0):
    x, y, w, h = faces(c)[face]
    ang = p.rng.random() * math.tau
    for i in range(length):
        ix, iy = int(round(fx)), int(round(fy))
        if not (0 <= ix < w and 0 <= iy < h):
            return
        fade = strength * (1.0 - i / length)
        p.blend(c, face, ix, iy, (86, 150, 164), 0.5 + 0.3 * fade)
        if fade > 0.35 and p.rng.random() < 0.75:
            p.px(c, face, ix, iy, tuple(int(CYAN[k] * fade + 90 * (1 - fade)) for k in range(3)))
            glow(c, face, ix, iy, CYAN, int(70 + 150 * fade))
        if depth < 2 and p.rng.random() < branch:
            vein(c, face, fx, fy, max(3, length // 2), strength * 0.7, wander, branch, depth + 1)
        ang += (p.rng.random() - 0.5) * wander * 2
        fx += math.cos(ang)
        fy += math.sin(ang)


def shade_rows(c, face, t0, t1, rgb=SHADOW):
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        t = t0 + (t1 - t0) * fy / max(1, h - 1)
        for fx in range(w):
            p.blend(c, face, fx, fy, rgb, max(0.0, t))


def band(c, face, row, rgb, t=0.9, rows=1):
    x, y, w, h = faces(c)[face]
    for r in range(rows):
        for fx in range(w):
            p.blend(c, face, fx, row + r, rgb, t)


def cuff(c):
    p.fill(c, strap)
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        band(c, face, 0, (40, 36, 34), 0.7)
        band(c, face, h - 1, (40, 36, 34), 0.7)
        p.px(c, face, w // 2, h // 2, (150, 156, 160))
        p.px(c, face, w // 2 - 1, h // 2, (110, 116, 122))


thigh = p.cube('right_leg', 0)
p.fill(thigh, sk)
shin = p.cube('right_shin', 0)
p.fill(shin, sk)
for c in (thigh, shin):
    for face in SIDES:
        shade_rows(c, face, 0.0, 0.22)
x, y, w, h = faces(shin)['front']
vein(shin, 'front', w // 2, h - 3, 9, 0.9)
vein(thigh, 'west', 2, 4, 8, 0.6)
foot = p.cube('right_shin', 1)
p.fill(foot, sk)
x, y, w, h = faces(foot)['top']
for fx in range(1, w, 2):
    p.blend(foot, 'top', fx, h - 1, SHADOW, 0.7)
cuff(p.cube('right_shin', 2))
chain = p.cube('right_shin', 3)
p.fill(chain, metal)
for face in SIDES:
    x, y, w, h = faces(chain)[face]
    for fy in range(1, h, 3):
        for fx in range(w):
            p.blend(chain, face, fx, fy, (40, 44, 50), 0.8)

pelvis, waist, chest, neck, collar, port0, port1, port2, clav = (p.cube('body', i) for i in range(9))
p.fill(pelvis, gown)
p.fill(waist, gown)
p.fill(chest, gown)
for c in (pelvis, waist, chest):
    for face in SIDES:
        shade_rows(c, face, 0.0, 0.18, rgb=DEEP)
x, y, w, h = faces(chest)['front']
for fy in range(h):
    p.blend(chest, 'front', w // 2 + 2, fy, DEEP, 0.35)
for fx in range(4):
    for fy in range(4 - fx):
        p.px(chest, 'front', w // 2 - 2 + fx, fy, tuple(int(v) for v in sk(p, x + w // 2 - 2 + fx, y + fy, 1, 1, 'front')[0, 0]))
for fy in range(4, 8):
    for fx in range(2, 9):
        p.px(chest, 'front', fx, fy, (214, 218, 212))
for fx in range(2, 9):
    p.px(chest, 'front', fx, 4, (150, 156, 152))
for gx in (3, 5, 6, 8):
    for gy in (5, 6):
        p.px(chest, 'front', gx, gy, (40, 48, 54))
for fx in range(w - 5, w - 1):
    for fy in range(h - 4, h):
        if (fx + fy) % 2 == 0:
            p.blend(chest, 'front', fx, fy, BORDO, 0.7)
x, y, w, h = faces(chest)['back']
for fy in range(h):
    for fx in range(w // 2 - 2, w // 2 + 2):
        p.px(chest, 'back', fx, fy, tuple(int(v) for v in sk(p, x + fx, y + fy, 1, 1, 'back')[0, 0]))
    p.blend(chest, 'back', w // 2 - 3, fy, DEEP, 0.6)
    p.blend(chest, 'back', w // 2 + 2, fy, DEEP, 0.6)
for fy in (2, 7):
    for fx in range(w // 2 - 3, w // 2 + 3):
        p.px(chest, 'back', fx, fy, (200, 206, 204))
for start in ((w // 2 - 1, 1), (w // 2, 5), (w // 2 - 1, 9)):
    vein(chest, 'back', start[0], start[1], 10, 1.0)
x, y, w, h = faces(waist)['back']
for fy in range(h):
    for fx in range(w // 2 - 2, w // 2 + 2):
        p.px(waist, 'back', fx, fy, tuple(int(v) for v in sk(p, x + fx, y + fy, 1, 1, 'back')[0, 0]))
vein(waist, 'back', w // 2, 2, 8, 0.8)
p.fill(neck, sk)
p.fill(collar, strap)
for face in SIDES:
    x, y, w, h = faces(collar)[face]
    p.px(collar, face, w // 2, 0, (150, 156, 160))
    p.px(collar, face, w // 2, 1, (110, 116, 122))
x, y, w, h = faces(collar)['front']
p.px(collar, 'front', 1, 1, (214, 190, 80))
p.px(collar, 'front', 2, 1, (214, 190, 80))
for port in (port0, port1, port2):
    p.fill(port, metal)
    x, y, w, h = faces(port)['back']
    for fx in (1, 2):
        p.px(port, 'back', fx, 0, CYAN)
        glow(port, 'back', fx, 0, CYAN, 210)
p.fill(clav, sk)

front, back_l, back_r, side_r, side_l = (p.cube('gown', i) for i in range(5))
for i, c in enumerate((front, back_l, back_r, side_r, side_l)):
    for face, (x, y, w, h) in faces(c).items():
        if w <= 0 or h <= 0:
            continue
        rgb = gown_torn(p, x, y, w, h, face)
        for fy in range(h):
            for fx in range(w):
                ragged = h - 1 - int(2 + 3 * abs(math.sin(fx * 0.8 + i * 1.3)))
                if fy > ragged:
                    continue
                shade = 1.0 - 0.25 * fy / h
                p.px(c, face, fx, fy, tuple(int(v * shade) for v in rgb[fy, fx]))
        for fx in range(2, w, 5):
            for fy in range(h):
                p.blend(c, face, fx, fy, DEEP, 0.25)

head = p.cube('head', 0)
p.fill(head, sk)
for face in SIDES:
    shade_rows(head, face, -0.05, 0.2)
x, y, w, h = faces(head)['front']
for ex in (2, 9):
    for dy in range(-1, 4):
        for dx in range(-1, 4):
            p.blend(head, 'front', ex + dx, 5 + dy, (96, 106, 116), 0.55 if 0 <= dx < 3 and 0 <= dy < 3 else 0.3)
for ex, ey in ((2, 6), (9, 5)):
    for dx in range(3):
        for dy in range(2):
            p.px(head, 'front', ex + dx, ey + dy, WHITE)
            glow(head, 'front', ex + dx, ey + dy, WHITE, 235)
for fy in (8, 9):
    p.blend(head, 'front', 6, fy, SHADOW, 0.5)
    p.blend(head, 'front', 7, fy, SHADOW, 0.5)
for fx in range(4, 10):
    p.px(head, 'front', fx, 11, (70, 60, 70))
p.px(head, 'front', 10, 10, (70, 60, 70))
p.px(head, 'front', 3, 11, (120, 110, 116))
for fy in range(11, 14):
    p.blend(head, 'front', 5, fy, (60, 70, 80), 0.5 - (fy - 11) * 0.12)
for fx, fy in ((1, 3), (2, 2), (12, 9), (11, 10), (12, 11)):
    p.blend(head, 'front', fx, fy, BORDO, 0.6)
for fy in range(1, 5):
    p.blend(head, 'front', 6 + (fy % 2), fy, (130, 60, 74), 0.7)
vein(head, 'front', 11, 2, 9, 0.9)
vein(head, 'east', 3, 3, 9, 0.9)
vein(head, 'back', 7, 2, 12, 1.0)
x, y, w, h = faces(head)['top']
for fy in range(h):
    for fx in range(w):
        edge = min(fx, fy, w - 1 - fx, h - 1 - fy)
        if edge >= 2:
            p.px(head, 'top', fx, fy, (120, 50, 64))
        elif edge == 1:
            p.px(head, 'top', fx, fy, (214, 206, 190))
ring = p.cube('head', 1)
p.fill(ring, metal)
for face in SIDES:
    x, y, w, h = faces(ring)[face]
    for fx in range(1, w, 5):
        p.px(ring, face, fx, 0, (170, 176, 182))
        p.px(ring, face, fx, 1, (50, 54, 60))
x, y, w, h = faces(ring)['top']
for fy in range(h):
    for fx in range(w):
        if min(fx, fy, w - 1 - fx, h - 1 - fy) >= 2:
            p.px(ring, 'top', fx, fy, (0, 0, 0), alpha=0)
x, y, w, h = faces(ring)['bottom']
for fy in range(h):
    for fx in range(w):
        if min(fx, fy, w - 1 - fx, h - 1 - fy) >= 2:
            p.px(ring, 'bottom', fx, fy, (0, 0, 0), alpha=0)
for i in (2, 3):
    bolt = p.cube('head', i)
    p.fill(bolt, metal)
    for face in ALL:
        x, y, w, h = faces(bolt)[face]
        p.px(bolt, face, w // 2, h // 2, (40, 44, 50))
    p.px(bolt, 'top', 1, 1, CYAN)
    glow(bolt, 'top', 1, 1, CYAN, 200)
cable = p.cube('head', 4)
p.fill(cable, flat((34, 38, 44), 6))
for face in SIDES:
    x, y, w, h = faces(cable)[face]
    for fy in range(2, h, 4):
        for fx in range(w):
            p.blend(cable, face, fx, fy, (90, 96, 104), 0.7)
tag = p.cube('head', 5)
p.fill(tag, flat((206, 210, 204), 6))
p.px(tag, 'front', 1, 0, (40, 48, 54))
p.px(tag, 'front', 2, 0, (40, 48, 54))

for i in range(3):
    lobe = p.cube('brain', i)
    p.fill(lobe, brain_mat)
    for face in ALL:
        x, y, w, h = faces(lobe)[face]
        for fy in range(h):
            for fx in range(w):
                fold = math.sin(fx * 1.3 + math.sin(fy * 0.9) * 1.6) > 0.55
                if fold:
                    p.blend(lobe, face, fx, fy, (104, 50, 66), 0.7)
                elif (fx * 3 + fy * 5 + i) % 11 == 0:
                    p.px(lobe, face, fx, fy, (150, 214, 222))
                    glow(lobe, face, fx, fy, CYAN, 160)
        if w > 2 and h > 2:
            vein(lobe, face, w // 2, h // 2, 6, 0.9)

arm = p.cube('right_arm', 0)
p.fill(arm, sk)
x, y, w, h = faces(arm)['west']
for face in SIDES:
    xx, yy, ww, hh = faces(arm)[face]
    for fy in range(0, 6):
        for fx in range(ww):
            if fy < 5 or (fx + fy) % 2:
                p.px(arm, face, fx, fy, tuple(int(v) for v in gown(p, xx + fx, yy + fy, 1, 1, face)[0, 0]))
    shade_rows(arm, face, 0.0, 0.2)
fore = p.cube('right_forearm', 0)
p.fill(fore, sk)
for face in SIDES:
    shade_rows(fore, face, 0.0, 0.2)
    xx, yy, ww, hh = faces(fore)[face]
    for fy in range(hh - 4, hh):
        for fx in range(ww):
            p.blend(fore, face, fx, fy, SHADOW, 0.25)
for i in (1, 2, 3, 5, 6):
    finger = p.cube('right_forearm' if i > 3 else 'right_forearm', i)
    p.fill(finger, flat((150, 156, 154), 10))
    for face in SIDES:
        xx, yy, ww, hh = faces(finger)[face]
        for fx in range(ww):
            p.blend(finger, face, fx, hh - 1, (70, 80, 90), 0.8)
growth = p.cube('right_forearm', 4)
p.fill(growth, skin((150, 170, 176), var=16, blotch=(90, 120, 132), blotch_amount=0.4, alt=(170, 186, 188)))
for face in ALL:
    xx, yy, ww, hh = faces(growth)[face]
    for _ in range(2):
        vein(growth, face, p.rng.integers(0, ww), p.rng.integers(0, hh), 9, 1.0)
vein(fore, 'west', 3, 2, 12, 1.0)
vein(fore, 'front', 3, 3, 10, 0.8)
vein(arm, 'west', 3, 12, 8, 0.7)
cuff(p.cube('left_forearm', 4))
stub = p.cube('left_forearm', 5)
p.fill(stub, metal)
for face in SIDES:
    xx, yy, ww, hh = faces(stub)[face]
    for fy in range(1, hh, 3):
        for fx in range(ww):
            p.blend(stub, face, fx, fy, (40, 44, 50), 0.8)
tube = p.cube('tube', 0)
for face, (x, y, w, h) in faces(tube).items():
    for fy in range(h):
        for fx in range(w):
            t = fy / max(1, h - 1)
            p.px(tube, face, fx, fy, (int(150 - 40 * t), int(190 - 20 * t), int(200 - 10 * t)))
            if fy % 5 == 2:
                glow(tube, face, fx, fy, CYAN, 150)

p.save(sys.argv[2], sys.argv[3])
