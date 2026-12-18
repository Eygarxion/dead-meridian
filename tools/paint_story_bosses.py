import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from paint import Painter, skin, cloth, flat, flesh, bone, hair, faces, gash, zombie_face, sunken_eyes

OUT = 'res/assets/deadmeridian/textures/entity'
SIDES = ('front', 'back', 'west', 'east')


def claws(p, part, indices, rgb=(40, 34, 30), tip=(210, 200, 170)):
    for i in indices:
        c = p.cube(part, i)
        p.fill(c, flat(rgb, 10))
        for face in SIDES:
            x, y, w, h = faces(c)[face]
            for fx in range(w):
                p.px(c, face, fx, h - 1, tip)


def runaway():
    p = Painter('tools/uv/runaway.json', 311)
    sk = skin((134, 128, 104), var=26, blotch=(96, 84, 70), blotch_amount=0.35, veins=(70, 64, 80), sores=0.015, alt=(150, 140, 112))
    shorts = cloth((40, 56, 92), var=18, stain=(30, 26, 22), stain_amount=0.45, blood=0.2, tear=0.25, under=sk, stripes=(220, 220, 210), stripe_every=6)
    muscle = flesh((128, 44, 40), 30)
    for part in ('right_leg', 'left_leg'):
        c = p.cube(part, 0)
        p.fill(c, sk)
        for face in SIDES:
            x, y, w, h = faces(c)[face]
            for fy in range(0, 5):
                for fx in range(w):
                    p.blend(c, face, fx, fy, (40, 56, 92), 0.9)
    for part in ('right_shin', 'left_shin'):
        p.fill(p.cube(part, 0), sk)
        p.fill(p.cube(part, 1), flat((60, 54, 46), 14))
        c = p.cube(part, 1)
        for face in ('front',):
            x, y, w, h = faces(c)[face]
            for fx in range(w):
                p.px(c, face, fx, h - 1, (210, 200, 170))
    p.fill(p.cube('hips', 0), shorts)
    t = p.cube('torso', 0)
    p.fill(t, sk)
    for face in ('front', 'back'):
        x, y, w, h = faces(t)[face]
        for fy in range(h):
            for fx in range(w):
                if (fx + fy * 2) % 7 == 0 and fy > 2:
                    p.blend(t, face, fx, fy, (96, 30, 28), 0.6)
        gash(p, t, face, 1, 5, 5)
        gash(p, t, face, 2, 9, 4)
    x, y, w, h = faces(t)['front']
    for fy in (3, 6, 9):
        for fx in (1, 2, 5, 6):
            p.blend(t, 'front', fx, fy, (90, 80, 66), 0.5)
    for i in (1, 2, 3):
        p.fill(p.cube('torso', i), bone((200, 190, 160), 16))
    h = p.cube('head', 0)
    p.fill(h, sk)
    for face in ('top', 'back', 'west', 'east'):
        x, y, w, hh = faces(h)[face]
        for fy in range(hh if face == 'top' else 2):
            for fx in range(w):
                if p.rng.random() < 0.55:
                    p.px(h, face, fx, fy, (40, 32, 26))
    sunken_eyes(p, h, 3, gap=1, pupil=(255, 150, 40))
    x, y, w, hh = faces(h)['front']
    for fx in range(1, w - 1):
        p.px(h, 'front', fx, hh - 1, (30, 10, 10))
        if fx % 2:
            p.px(h, 'front', fx, hh - 2, (220, 210, 170))
    j = p.cube('jaw', 0)
    p.fill(j, muscle)
    x, y, w, hh = faces(j)['top']
    for fx in range(w):
        if fx % 2 == 0:
            p.px(j, 'top', fx, 0, (230, 220, 180))
    for part in ('right_arm', 'left_arm'):
        c = p.cube(part, 0)
        p.fill(c, sk)
        gash(p, c, 'west', 1, 4, 5, horizontal=False)
    for part in ('right_forearm', 'left_forearm'):
        c = p.cube(part, 0)
        p.fill(c, sk)
        for face in SIDES:
            x, y, w, hh = faces(c)[face]
            for fy in range(hh - 3, hh):
                for fx in range(w):
                    p.blend(c, face, fx, fy, (60, 30, 26), 0.6)
        claws(p, part, (1, 2, 3))
    p.save(os.path.join(OUT, 'runaway.png'), os.path.join(OUT, 'runaway_glow.png'))


def brood_mother():
    p = Painter('tools/uv/brood_mother.json', 412)
    sk = skin((176, 146, 150), var=28, blotch=(150, 90, 110), blotch_amount=0.4, veins=(110, 60, 110), sores=0.01, alt=(190, 160, 158))
    gown = cloth((160, 176, 186), var=16, stain=(120, 110, 70), stain_amount=0.5, blood=0.3, tear=0.35, under=sk)
    sacm = flesh((196, 96, 126), 34)
    b = p.cube('belly', 0)
    p.fill(b, sk)
    for face in ('top', 'west', 'east', 'back', 'bottom', 'front'):
        x, y, w, h = faces(b)[face]
        for fy in range(h):
            for fx in range(w):
                n = p.big[y + fy, x + fx]
                if n > 0.62:
                    p.blend(b, face, fx, fy, (150, 70, 100), min(0.8, (n - 0.62) * 4))
                if (fx * 3 + fy * 5) % 13 == 0 and n > 0.45:
                    p.px(b, face, fx, fy, (220, 140, 170))
                    p.px(b, face, fx, fy, (255, 150, 190), alpha=120, glow=True)
    for face in ('west', 'east', 'front', 'back'):
        x, y, w, h = faces(b)[face]
        for fy in range(0, 4):
            for fx in range(w):
                if p.rng.random() < 0.8:
                    p.blend(b, face, fx, fy, (160, 176, 186), 0.75)
    for i in range(4):
        s = p.cube('sac%d' % i, 0)
        p.fill(s, sacm)
        for face in ('top', 'front', 'west', 'east', 'back'):
            x, y, w, h = faces(s)[face]
            cx, cy = w // 2, h // 2
            for fy in range(h):
                for fx in range(w):
                    d = abs(fx - cx) + abs(fy - cy)
                    if d <= 1:
                        p.px(s, face, fx, fy, (255, 200, 120))
                        p.px(s, face, fx, fy, (255, 190, 110), alpha=200, glow=True)
                    elif (fx + fy) % 3 == 0:
                        p.blend(s, face, fx, fy, (120, 40, 70), 0.5)
    c = p.cube('chest', 0)
    p.fill(c, gown)
    h = p.cube('head', 0)
    p.fill(h, sk)
    zombie_face(p, h, eyes=(255, 120, 170), eye_row=3, mouth_row=5, mouth_w=4)
    p.fill(p.cube('jaw', 0), flesh((140, 50, 60), 30))
    for i in range(3):
        hc = p.cube('hair', i)
        p.fill(hc, hair((30, 22, 20), 20))
        for face in ('front', 'back', 'west', 'east'):
            x, y, w, hh = faces(hc)[face]
            if w <= 0 or hh <= 0:
                continue
            for fx in range(w):
                cut = hh - int(p.rng.integers(0, max(1, hh // 3)))
                for fy in range(cut, hh):
                    p.px(hc, face, fx, fy, (0, 0, 0), alpha=0)
    for part in ('right_arm', 'left_arm', 'right_forearm', 'left_forearm', 'right_leg', 'left_leg', 'right_shin', 'left_shin'):
        for cc in p.cubes_of(part):
            p.fill(cc, sk)
    for part in ('right_forearm', 'left_forearm'):
        cc = p.cube(part, 1)
        p.fill(cc, flat((70, 40, 44), 16))
    for part in ('right_arm', 'left_arm'):
        cc = p.cube(part, 0)
        for face in SIDES:
            x, y, w, hh = faces(cc)[face]
            for fy in range(0, 4):
                for fx in range(w):
                    p.blend(cc, face, fx, fy, (160, 176, 186), 0.8)
    p.save(os.path.join(OUT, 'brood_mother.png'), os.path.join(OUT, 'brood_mother_glow.png'))


def subject_zero():
    p = Painter('tools/uv/subject_zero.json', 513)
    sk = skin((196, 196, 204), var=18, blotch=(160, 170, 190), blotch_amount=0.25, veins=(60, 120, 200), alt=(206, 204, 210))
    gown = cloth((150, 196, 206), var=14, stain=(140, 130, 100), stain_amount=0.3, blood=0.12, tear=0.15, under=sk, stripes=(120, 160, 176), stripe_every=4)
    for part in ('right_leg', 'left_leg', 'right_shin', 'left_shin', 'right_arm', 'left_arm', 'right_forearm', 'left_forearm'):
        for c in p.cubes_of(part):
            p.fill(c, sk)
    b = p.cube('body', 0)
    p.fill(b, gown)
    x, y, w, h = faces(b)['back']
    for fy in range(0, h):
        for fx in (3, 4):
            p.px(b, 'back', fx, fy, (196, 196, 204))
        if fy % 4 == 1:
            p.px(b, 'back', 2, fy, (230, 230, 230))
            p.px(b, 'back', 5, fy, (230, 230, 230))
    x, y, w, h = faces(b)['front']
    for fx in range(1, 5):
        p.px(b, 'front', fx, 3, (240, 240, 236))
    p.px(b, 'front', 1, 4, (40, 40, 44))
    p.px(b, 'front', 2, 4, (40, 40, 44))
    p.px(b, 'front', 3, 4, (40, 40, 44))
    for i in range(2):
        g = p.cube('gown', i)
        p.fill(g, gown)
        for face in ('front', 'back'):
            x, y, w, hh = faces(g)[face]
            for fx in range(w):
                if p.rng.random() < 0.5:
                    p.px(g, face, fx, hh - 1, (0, 0, 0), alpha=0)
    h = p.cube('head', 0)
    p.fill(h, sk)
    x, y, w, hh = faces(h)['front']
    for fx in (1, 2, 5, 6):
        p.px(h, 'front', fx, 4, (60, 56, 70))
        p.px(h, 'front', fx, 5, (150, 146, 160))
    for fx in (2, 5):
        p.px(h, 'front', fx, 4, (220, 240, 255))
        p.px(h, 'front', fx, 4, (150, 220, 255), alpha=255, glow=True)
        p.px(h, 'front', fx, 3, (40, 40, 50))
    for fx in range(3, 5):
        p.px(h, 'front', fx, 6, (60, 50, 56))
    for face in ('west', 'east', 'back', 'front', 'top'):
        x, y, w, hh = faces(h)[face]
        for fy in range(hh):
            for fx in range(w):
                if face == 'top' or (fy < 2 and face != 'front'):
                    p.px(h, face, fx, fy, (150, 60, 70) if (fx + fy) % 3 else (120, 40, 50))
        if face in ('west', 'east'):
            for fy in range(2, 6):
                p.px(h, face, 3 + fy % 2, fy, (80, 130, 190))
                p.px(h, face, 3 + fy % 2, fy, (90, 190, 255), alpha=150, glow=True)
    br = p.cube('brain', 0)
    p.fill(br, flesh((200, 130, 140), 26))
    for face in ('top', 'front', 'west', 'east', 'back'):
        x, y, w, hh = faces(br)[face]
        for fy in range(hh):
            for fx in range(w):
                if (fx + 2 * fy) % 4 == 0:
                    p.px(br, face, fx, fy, (150, 210, 255), alpha=200, glow=True)
    for part in ('right_arm', 'left_arm', 'right_forearm', 'left_forearm', 'right_leg', 'left_leg', 'right_shin', 'left_shin'):
        for c in p.cubes_of(part):
            for face in SIDES:
                x, y, w, hh = faces(c)[face]
                if p.rng.random() < 0.6:
                    vx = int(p.rng.integers(0, w))
                    start = int(p.rng.integers(0, max(1, hh - 4)))
                    for fy in range(start, min(hh, start + 4)):
                        vx = max(0, min(w - 1, vx + int(p.rng.integers(-1, 2)) * (fy % 2)))
                        p.px(c, face, vx, fy, (80, 130, 190))
                        p.px(c, face, vx, fy, (90, 190, 255), alpha=140, glow=True)
    c = p.cube('left_forearm', 0)
    for face in ('front',):
        x, y, w, hh = faces(c)[face]
        for fx in range(w):
            p.px(c, face, fx, 2, (236, 236, 230))
    tube = p.cube('tube', 0)
    p.fill(tube, flat((200, 220, 226), 10))
    for face in SIDES:
        x, y, w, hh = faces(tube)[face]
        for fy in range(0, hh, 3):
            p.px(tube, face, 0, fy, (120, 200, 255))
            p.px(tube, face, 0, fy, (120, 200, 255), alpha=180, glow=True)
    p.save(os.path.join(OUT, 'subject_zero.png'), os.path.join(OUT, 'subject_zero_glow.png'))


if __name__ == '__main__':
    print('ok')
