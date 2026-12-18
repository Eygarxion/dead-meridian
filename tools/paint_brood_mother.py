import json
import math
import sys
import tempfile

import numpy as np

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
p = Painter(tmp.name, 412)

PALE = (164, 147, 141)
GREY = (130, 118, 111)
BORDO = (89, 55, 70)
PURPLE = (130, 70, 95)
PINK = (193, 139, 170)
YOLK = (213, 198, 138)
DARK = (46, 26, 34)

sk = skin(PALE, var=20, blotch=PURPLE, blotch_amount=0.22, veins=(104, 62, 96), sores=0.006, sore_color=(110, 40, 56), alt=(176, 156, 148))
old = skin((172, 156, 150), var=18, blotch=(140, 110, 116), blotch_amount=0.25, veins=(110, 80, 110), alt=(150, 136, 130))
bloat = skin((158, 128, 136), var=22, blotch=BORDO, blotch_amount=0.4, veins=(96, 50, 84), sores=0.01, sore_color=(100, 34, 50), alt=(176, 146, 150))
bed = flesh((112, 52, 70), 30)
gown = cloth((150, 166, 174), var=14, stain=(110, 100, 66), stain_amount=0.5, blood=0.3, tear=0.35, under=old)
membrane = flesh((184, 110, 142), 26)


def each(c, face):
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        for fx in range(w):
            yield fx, fy, w, h


def glow(c, face, fx, fy, rgb, alpha):
    p.px(c, face, fx, fy, rgb, alpha=alpha, glow=True)


def vein(c, face, fx, fy, length, rgb=(98, 46, 80), lit=0.0, wander=0.6):
    x, y, w, h = faces(c)[face]
    ang = p.rng.random() * math.tau
    for i in range(length):
        ix, iy = int(round(fx)), int(round(fy))
        if not (0 <= ix < w and 0 <= iy < h):
            return
        p.blend(c, face, ix, iy, rgb, 0.75)
        if lit > 0 and p.rng.random() < lit:
            p.px(c, face, ix, iy, (226, 150, 176))
            glow(c, face, ix, iy, (236, 150, 180), int(90 + 80 * p.rng.random()))
        ang += (p.rng.random() - 0.5) * wander * 2
        fx += math.cos(ang)
        fy += math.sin(ang)


def shade_rows(c, face, t0, t1, rgb=(60, 36, 46)):
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        t = t0 + (t1 - t0) * fy / max(1, h - 1)
        for fx in range(w):
            p.blend(c, face, fx, fy, rgb, max(0.0, t))


def lumps(c, face, count, rgb=(186, 152, 150), dark=(104, 70, 84)):
    x, y, w, h = faces(c)[face]
    for _ in range(count):
        cx, cy = int(p.rng.integers(1, max(2, w - 2))), int(p.rng.integers(1, max(2, h - 2)))
        p.blend(c, face, cx, cy, rgb, 0.7)
        p.blend(c, face, cx + 1, cy, rgb, 0.5)
        p.blend(c, face, cx, cy + 1, dark, 0.5)
        p.blend(c, face, cx + 1, cy + 1, dark, 0.6)


def sac(c, seed, ripe):
    rng = np.random.default_rng(seed)
    p.fill(c, membrane)
    for face in ALL:
        x, y, w, h = faces(c)[face]
        cx = w / 2 - 0.5 + (rng.random() - 0.5) * w * 0.3
        cy = h / 2 - 0.5 + (rng.random() - 0.5) * h * 0.3
        r = min(w, h) * (0.28 + 0.12 * ripe)
        for fy in range(h):
            for fx in range(w):
                d = math.hypot((fx - cx) * (1.0 + 0.25 * rng.random()), fy - cy)
                edge = min(fx, fy, w - 1 - fx, h - 1 - fy)
                if edge == 0:
                    p.blend(c, face, fx, fy, BORDO, 0.7)
                elif edge == 1:
                    p.blend(c, face, fx, fy, PURPLE, 0.35)
                if d < r * 0.55:
                    p.px(c, face, fx, fy, DARK if ripe > 0.5 else (120, 60, 80))
                    if ripe > 0.5:
                        glow(c, face, fx, fy, (0, 0, 0), 0)
                elif d < r:
                    t = (r - d) / (r * 0.45)
                    col = tuple(int(PINK[i] * (1 - t) + YOLK[i] * t) for i in range(3))
                    p.px(c, face, fx, fy, col)
                    glow(c, face, fx, fy, YOLK if ripe > 0.3 else (226, 160, 180), int((90 + 120 * ripe) * min(1.0, t + 0.3)))
                elif d < r * 1.35 and rng.random() < 0.5:
                    p.blend(c, face, fx, fy, PINK, 0.5)
        for _ in range(2):
            vein(c, face, rng.integers(0, w), rng.integers(0, h), int(min(w, h) * 0.8), rgb=(110, 44, 70))
    if ripe > 0.5:
        for face in ('front', 'west'):
            x, y, w, h = faces(c)[face]
            cx, cy = w // 2, h // 2
            for dx, dy in ((0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (0, -1)):
                p.px(c, face, cx + dx, cy + dy, (30, 16, 22))
                glow(c, face, cx + dx, cy + dy, (0, 0, 0), 0)


core, rear, tip, sag, sag2, lump_l, lump_r, bed_f, bed_r, cord_a, cord_b = (p.cube('belly', i) for i in range(11))
under = skin((120, 78, 92), var=22, blotch=(74, 40, 54), blotch_amount=0.45, veins=(60, 26, 44), alt=(140, 96, 108))
for c, mat in ((core, sk), (rear, bloat), (tip, bloat), (sag, under), (sag2, under), (lump_l, bloat), (lump_r, bloat)):
    p.fill(c, mat)
for c in (core, rear, tip):
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        for fy in range(h):
            t = fy / (h - 1)
            for fx in range(w):
                if t < 0.3:
                    p.blend(c, face, fx, fy, (190, 172, 164), 0.35 * (1 - t / 0.3))
                elif t > 0.62:
                    p.blend(c, face, fx, fy, (104, 56, 76), 0.6 * (t - 0.62) / 0.38)
        for _ in range(max(1, w * h // 400)):
            cx, cy, r = p.rng.integers(3, w - 3), p.rng.integers(3, h - 3), p.rng.integers(2, 5)
            for fy in range(h):
                for fx in range(w):
                    d = math.hypot(fx - cx, (fy - cy) * 1.3)
                    if d < r:
                        p.blend(c, face, fx, fy, (96, 48, 84), 0.55 * (1 - d / r))
for c in (core, rear, tip):
    for face in SIDES:
        shade_rows(c, face, -0.1, 0.4)
        x, y, w, h = faces(c)[face]
        for _ in range(max(2, w * h // 140)):
            vein(c, face, p.rng.integers(0, w), p.rng.integers(0, h // 2 + 1), int(h * 0.9), lit=0.0)
        lumps(c, face, max(2, w * h // 160))
    x, y, w, h = faces(c)['top']
    for _ in range(max(3, w * h // 90)):
        vein(c, 'top', p.rng.integers(0, w), p.rng.integers(0, h), 10, rgb=(120, 50, 80), lit=0.12)
for face in ('west', 'east', 'back'):
    x, y, w, h = faces(rear)[face]
    for i in range(3):
        sx = int(w * (0.2 + 0.3 * i))
        for fy in range(2, h - 3):
            wob = int(round(math.sin(fy * 0.5 + i) * 1.2))
            p.blend(rear, face, sx + wob, fy, (108, 62, 84), 0.55)
            p.blend(rear, face, sx + wob + 1, fy, (190, 160, 160), 0.3)
for c in (sag, sag2):
    for face in ALL:
        shade_rows(c, face, 0.25, 0.55, rgb=(70, 40, 52))
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        for fx in range(0, w, 3):
            p.blend(c, face, fx, h - 1, (40, 22, 30), 0.7)
for c in (lump_l, lump_r):
    for face in ALL:
        lumps(c, face, 3)
        x, y, w, h = faces(c)[face]
        vein(c, face, w // 2, h // 2, 8, rgb=(96, 40, 70), lit=0.15)
for c in (bed_f, bed_r):
    p.fill(c, bed)
    for face in ALL:
        x, y, w, h = faces(c)[face]
        for _ in range(max(2, w * h // 60)):
            vein(c, face, p.rng.integers(0, w), p.rng.integers(0, h), 9, rgb=(70, 26, 44), lit=0.2)
        for fx, fy, w, h in each(c, face):
            if p.rng.random() < 0.05:
                p.px(c, face, fx, fy, (196, 150, 150))
for c in (cord_a, cord_b):
    p.fill(c, flesh((132, 70, 92), 20))
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        for fy in range(0, h, 3):
            for fx in range(w):
                p.blend(c, face, fx, fy, (70, 32, 50), 0.6)

for i, ripe in enumerate((1.0, 0.7, 0.35, 0.85, 0.5, 0.15, 0.6)):
    sac(p.cube('sac%d' % i, 0), 900 + i * 17, ripe)
husk = p.cube('husk', 0)
p.fill(husk, flesh((120, 60, 80), 26))
for face in SIDES:
    x, y, w, h = faces(husk)[face]
    for fx in range(w):
        if (fx * 7 + 3) % 5 < 2:
            p.px(husk, face, fx, 0, (0, 0, 0), alpha=0)
        p.blend(husk, face, fx, h - 1, BORDO, 0.6)
x, y, w, h = faces(husk)['top']
for fx, fy, w, h in each(husk, 'top'):
    edge = min(fx, fy, w - 1 - fx, h - 1 - fy)
    p.px(husk, 'top', fx, fy, (168, 96, 120) if edge < 2 and (fx + fy) % 3 else (0, 0, 0), alpha=255 if edge < 2 and (fx + fy) % 3 else 0)
inner = p.cube('husk', 1)
p.fill(inner, flat((38, 18, 26), 10))
for fx, fy, w, h in each(inner, 'top'):
    if p.rng.random() < 0.18:
        p.px(inner, 'top', fx, fy, (150, 120, 70))

ribs, yoke, rag, k0, k1, k2, hump, neck = (p.cube('chest', i) for i in range(8))
p.fill(ribs, old)
for face in ('west', 'east', 'back', 'front'):
    x, y, w, h = faces(ribs)[face]
    for fy in range(3, h - 2, 4):
        for fx in range(w):
            if face in ('back', 'front') and abs(fx - w / 2) < 2:
                continue
            p.blend(ribs, face, fx, fy, (104, 88, 92), 0.6)
            p.blend(ribs, face, fx, fy - 1, (196, 182, 174), 0.4)
    shade_rows(ribs, face, 0.0, 0.3)
x, y, w, h = faces(ribs)['back']
for fy in range(h):
    p.blend(ribs, 'back', w // 2 - 1, fy, (96, 70, 84), 0.6)
    p.blend(ribs, 'back', w // 2, fy, (96, 70, 84), 0.6)
p.fill(yoke, old)
for face in SIDES:
    shade_rows(yoke, face, 0.0, 0.35)
p.fill(hump, old)
lumps(hump, 'top', 4)
lumps(hump, 'back', 3)
p.fill(rag, gown)
x, y, w, h = faces(rag)['front']
for fx in range(w):
    cut = int(2 + 3 * abs(math.sin(fx * 0.9)))
    for fy in range(h - cut, h):
        p.px(rag, 'front', fx, fy, (0, 0, 0), alpha=0)
for fx, fy, w, h in each(rag, 'front'):
    if fy < 3 and abs(fx - w // 2) < 3:
        p.px(rag, 'front', fx, fy, (0, 0, 0), alpha=0)
for k in (k0, k1, k2):
    p.fill(k, flat((206, 196, 180), 12))
    shade_rows(k, 'back', 0.0, 0.4)
p.fill(neck, old)
for face in SIDES:
    x, y, w, h = faces(neck)[face]
    for fx in range(1, w, 3):
        for fy in range(h):
            p.blend(neck, face, fx, fy, (118, 100, 104), 0.5)

head = p.cube('head', 0)
p.fill(head, old)
x, y, w, h = faces(head)['front']
SOCKET = (34, 20, 28)
for (ex, ey, ew, eh) in ((2, 3, 4, 4), (8, 4, 4, 5)):
    for dy in range(-1, eh + 1):
        for dx in range(-1, ew + 1):
            inside = 0 <= dx < ew and 0 <= dy < eh
            if inside:
                p.px(head, 'front', ex + dx, ey + dy, SOCKET)
            else:
                p.blend(head, 'front', ex + dx, ey + dy, (96, 60, 78), 0.6)
for px_, py_ in ((4, 5), (10, 7)):
    p.px(head, 'front', px_, py_, (255, 170, 214))
    glow(head, 'front', px_, py_, (255, 170, 214), 255)
p.px(head, 'front', 3, 5, (150, 60, 100))
glow(head, 'front', 3, 5, (220, 110, 160), 120)
p.px(head, 'front', 10, 6, (150, 60, 100))
glow(head, 'front', 10, 6, (220, 110, 160), 120)
for fy in range(7, 9):
    p.blend(head, 'front', 6, fy, (92, 70, 80), 0.7)
    p.blend(head, 'front', 7, fy, (92, 70, 80), 0.7)
for fx in range(0, w):
    lift = 2 if fx in (0, w - 1) else 1 if fx in (1, w - 2) else 0
    top = h - 4 - lift
    for fy in range(top, h):
        p.px(head, 'front', fx, fy, (40, 12, 22))
    if fx % 2 == 0 or fx in (5, 9):
        p.px(head, 'front', fx, top, (222, 212, 184))
        if fx % 4 == 0:
            p.px(head, 'front', fx, top + 1, (200, 188, 160))
    p.blend(head, 'front', fx, top - 1, (120, 50, 66), 0.7)
for fx in (3, 8):
    for fy in range(h - 3, h):
        p.blend(head, 'front', fx, fy, (120, 30, 50), 0.6)
for fy in range(0, 3):
    for fx in range(1, w - 1, 2):
        p.blend(head, 'front', fx + (fy % 2), fy, (126, 108, 110), 0.5)
for fx, fy in ((1, 9), (2, 10), (12, 2), (11, 1), (6, 2)):
    p.blend(head, 'front', fx, fy, (110, 50, 70), 0.7)
for face in ('west', 'east'):
    x, y, w2, h2 = faces(head)[face]
    front_col = w2 - 1 if face == 'west' else 0
    step = -1 if face == 'west' else 1
    for i in range(5):
        p.blend(head, face, front_col + step * i, h2 - 3, (96, 40, 52), 0.75 - i * 0.1)
        p.blend(head, face, front_col + step * i, h2 - 2, (60, 24, 34), 0.75 - i * 0.1)
for face in ('top', 'back', 'west', 'east'):
    x, y, w2, h2 = faces(head)[face]
    for fx, fy, _, _ in each(head, face):
        thin = 0.1 if face == 'top' else 0.3 if fy < 5 else 0.0
        if p.rng.random() < thin:
            p.px(head, face, fx, fy, (58, 52, 56))
    for _ in range(3):
        vein(head, face, p.rng.integers(0, w2), p.rng.integers(0, h2), 7, rgb=(120, 86, 110))
x, y, w, h = faces(head)['bottom']
for fx, fy, w, h in each(head, 'bottom'):
    p.px(head, 'bottom', fx, fy, (46, 16, 26))
growth = p.cube('head', 1)
p.fill(growth, bloat)
for face in ALL:
    lumps(growth, face, 2)
    x, y, w, h = faces(growth)[face]
    p.px(growth, face, w // 2, h // 2, (226, 150, 176))
    glow(growth, face, w // 2, h // 2, (236, 150, 180), 150)

for i in (0, 1):
    c = p.cube('hair', i)
    for face, (x, y, w, h) in faces(c).items():
        if w <= 0 or h <= 0:
            continue
        for fx in range(w):
            strand = p.rng.random() < 0.55
            length = int(h * (0.4 + 0.6 * p.rng.random()))
            for fy in range(h):
                if strand and fy < length:
                    v = int(60 + 30 * p.rng.random())
                    p.px(c, face, fx, fy, (v, v - 6, v))

jaw = p.cube('jaw', 0)
p.fill(jaw, old)
x, y, w, h = faces(jaw)['front']
for fx in range(w):
    p.px(jaw, 'front', fx, 0, (40, 12, 22))
    p.px(jaw, 'front', fx, 1, (214, 204, 176) if fx % 2 else (40, 12, 22))
    p.blend(jaw, 'front', fx, 2, (120, 50, 66), 0.6)
for fx in (3, 9):
    for fy in range(1, h):
        p.blend(jaw, 'front', fx, fy, (88, 30, 44), 0.7)
for fx, fy, w, h in each(jaw, 'top'):
    p.px(jaw, 'top', fx, fy, (52, 18, 28))
gland = p.cube('jaw', 1)
p.fill(gland, flat((120, 150, 60), 24))
for face in ('top', 'front'):
    for fx, fy, w, h in each(gland, face):
        if (fx + fy) % 3 == 0:
            p.px(gland, face, fx, fy, (186, 214, 90))
            glow(gland, face, fx, fy, (190, 220, 96), 170)

arm = p.cube('right_arm', 0)
p.fill(arm, old)
fore = p.cube('right_forearm', 0)
p.fill(fore, old)
for c in (arm, fore):
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        vein(c, face, w // 2, 1, h - 2, rgb=(112, 84, 112), wander=0.25)
        shade_rows(c, face, 0.0, 0.25)
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        for fx in range(w):
            p.blend(c, face, fx, 0, (120, 96, 100), 0.5)
            p.blend(c, face, fx, h - 1, (120, 96, 100), 0.5)
palm = p.cube('right_forearm', 1)
p.fill(palm, flat((112, 86, 92), 14))
for i in (2, 3, 4):
    f = p.cube('right_forearm', i)
    p.fill(f, flat((96, 72, 80), 12))
    x, y, w, h = faces(f)['top']
    for fx in range(w):
        p.px(f, 'top', fx, h - 1, (40, 26, 32))
        p.px(f, 'top', fx, h - 2, (40, 26, 32))
    for face in ('west', 'east'):
        x, y, w, h = faces(f)[face]
        for fy in range(h):
            p.px(f, face, 0 if face == 'west' else w - 1, fy, (40, 26, 32))
            p.px(f, face, 1 if face == 'west' else w - 2, fy, (40, 26, 32))
for c in (p.cube('left_arm', 1), p.cube('left_forearm', 5)):
    p.fill(c, bloat)
    for face in ALL:
        lumps(c, face, 3)
        x, y, w, h = faces(c)[face]
        vein(c, face, w // 2, h // 2, 8, rgb=(96, 40, 70), lit=0.2)
stub = p.cube('right_stub', 0)
p.fill(stub, skin((182, 150, 156), var=16, blotch=PURPLE, blotch_amount=0.3, alt=(196, 164, 168)))
p.fill(p.cube('right_stub', 1), flat((120, 86, 96), 12))

thigh = p.cube('right_leg', 0)
p.fill(thigh, bloat)
shin = p.cube('right_shin', 0)
p.fill(shin, old)
foot = p.cube('right_shin', 1)
p.fill(foot, flat((112, 90, 94), 14))
for c in (thigh, shin):
    for face in SIDES:
        x, y, w, h = faces(c)[face]
        vein(c, face, w // 2, 0, h, rgb=(104, 62, 96), wander=0.3)
x, y, w, h = faces(foot)['front']
for fx in range(1, w, 3):
    p.px(foot, 'front', fx, h - 1, (40, 26, 32))
    p.px(foot, 'front', fx, h - 2, (40, 26, 32))

p.save(sys.argv[2], sys.argv[3])
