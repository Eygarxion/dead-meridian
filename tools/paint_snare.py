import sys
from paint import Painter, skin, cloth, flat, flesh, faces, gash, drip

p = Painter(sys.argv[1], 83)

hide = skin((98, 107, 89), var=22, blotch=(112, 88, 94), blotch_amount=0.34, veins=(66, 72, 63), sores=0.02, sore_color=(112, 88, 94), alt=(110, 116, 98))
taut = skin((133, 135, 122), var=18, blotch=(98, 107, 89), blotch_amount=0.3, veins=(112, 88, 94), alt=(140, 138, 126))
dark = skin((66, 72, 63), var=18, blotch=(41, 44, 48), blotch_amount=0.4, veins=(112, 88, 94), alt=(76, 80, 70))
rags = cloth((41, 44, 48), var=14, stain=(66, 72, 63), stain_amount=0.4, blood=0.06, tear=0.5, under=dark)
maw = flesh((112, 88, 94), var=26)
SLIME = (196, 214, 176)
SLIME_DARK = (140, 160, 126)
BONE = (164, 160, 144)


def ridges(c, face, every=2, color=(66, 72, 63), t=0.55):
    x, y, w, h = faces(c)[face]
    for fy in range(h):
        if fy % every == 0:
            for fx in range(w):
                p.blend(c, face, fx, fy, color, t)


def slime(c, faces_to, alpha=210, glow=90):
    for face in faces_to:
        x, y, w, h = faces(c)[face]
        for fy in range(h):
            for fx in range(w):
                p.px(c, face, fx, fy, SLIME if (fx + fy) % 3 else SLIME_DARK, alpha=alpha)
                if glow and fy % 2 == 0:
                    p.px(c, face, fx, fy, SLIME, alpha=glow, glow=True)


thigh = p.cube('right_leg', 0)
p.fill(thigh, hide)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(thigh)[face]
    for fy in range(4):
        for fx in range(w):
            if p.rng.random() < 0.8 - fy * 0.15:
                p.blend(thigh, face, fx, fy, (41, 44, 48), 0.85)
knee = p.cube('right_leg', 1)
p.fill(knee, taut)
x, y, w, h = faces(knee)['front']
p.blend(knee, 'front', 1, 0, BONE, 0.7)
shin = p.cube('right_shin', 0)
p.fill(shin, hide)
ridges(shin, 'back', 3)
gash(p, shin, 'front', 0, 4, 2, horizontal=False)
foot = p.cube('right_shin', 1)
p.fill(foot, dark)
talon = p.cube('right_shin', 2)
p.fill(talon, flat((41, 44, 48), 10))

pelvis = p.cube('hips', 0)
p.fill(pelvis, hide)
shorts = p.cube('hips', 1)
p.fill(shorts, rags)
for face in ('front', 'west', 'east', 'back'):
    x, y, w, h = faces(shorts)[face]
    for fx in range(w):
        if p.rng.random() < 0.45:
            p.blend(shorts, face, fx, h - 1, (66, 72, 63), 0.8)

waist = p.cube('torso', 0)
p.fill(waist, hide)
ridges(waist, 'front', 2, (66, 72, 63), 0.45)
x, y, w, h = faces(waist)['back']
for fy in range(h):
    p.blend(waist, 'back', w // 2, fy, BONE, 0.45)

chest = p.cube('torso', 1)
p.fill(chest, taut)
x, y, w, h = faces(chest)['front']
for fy in range(h):
    for fx in range(w):
        if 2 <= fx <= 4:
            p.px(chest, 'front', fx, fy, (41, 30, 36) if fx != 3 else (70, 44, 54))
for fy in range(1, h, 2):
    p.px(chest, 'front', 3, fy, SLIME_DARK, alpha=230)
    p.px(chest, 'front', 3, fy, SLIME, alpha=170, glow=True)
for side in ('west', 'east'):
    ridges(chest, side, 2, (98, 107, 89), 0.6)
x, y, w, h = faces(chest)['back']
for fy in range(h):
    p.blend(chest, 'back', w // 2, fy, (66, 72, 63), 0.6)
    for fx in (1, w - 2):
        if fy % 2 == 1:
            p.blend(chest, 'back', fx, fy, (98, 107, 89), 0.5)
for i in (2, 3):
    plate = p.cube('torso', i)
    p.fill(plate, taut)
    x, y, w, h = faces(plate)['front']
    for fy in range(h):
        if fy % 2 == 1:
            for fx in range(w):
                p.blend(plate, 'front', fx, fy, (66, 72, 63), 0.7)
    for face in ('west', 'east'):
        x, y, w, h = faces(plate)[face]
        for fy in range(h):
            p.blend(plate, face, 0, fy, (112, 88, 94), 0.5)
    drip(p, plate, 'front', 1 if i == 2 else 0, 5, 1, (90, 46, 56))
for i in (4, 5):
    p.fill(p.cube('torso', i), taut)
    ridges(p.cube('torso', i), 'top', 2, BONE, 0.4)
for i in (6, 7, 8):
    p.fill(p.cube('torso', i), flat(BONE, 14))

for i in range(3):
    slime(p.cube('strands', i), ('front', 'west', 'east', 'back', 'bottom'), glow=40)

neck = p.cube('neck', 0)
p.fill(neck, hide)
ridges(neck, 'front', 2, (112, 88, 94), 0.4)
p.fill(p.cube('neck', 1), taut)
p.fill(p.cube('neck', 2), flat(BONE, 12))

skull = p.cube('head', 0)
p.fill(skull, hide)
x, y, w, h = faces(skull)['front']
for fy in range(h):
    for fx in range(w):
        p.blend(skull, 'front', fx, fy, (133, 135, 122), 0.25)
for ex in (0, 3):
    p.px(skull, 'front', ex, 2, (24, 22, 24))
    p.blend(skull, 'front', ex, 3, (66, 72, 63), 0.6)
p.px(skull, 'front', 0, 2, (210, 220, 196), alpha=200)
p.px(skull, 'front', 0, 2, (200, 214, 180), alpha=110, glow=True)
p.px(skull, 'front', 3, 2, (210, 220, 196), alpha=200)
p.px(skull, 'front', 3, 2, (200, 214, 180), alpha=110, glow=True)
for fx in (1, 2):
    for fy in range(3, h):
        p.px(skull, 'front', fx, fy, (41, 30, 36) if fy > 3 else (90, 60, 70))
x, y, w, h = faces(skull)['bottom']
for fy in range(h):
    for fx in range(w):
        p.px(skull, 'bottom', fx, fy, (70, 40, 50))
for fx in range(w):
    p.px(skull, 'bottom', fx, 0, BONE if fx % 2 == 0 else (70, 40, 50))
for side in ('west', 'east'):
    ridges(skull, side, 2, (66, 72, 63), 0.45)
    gash(p, skull, side, 1, 1, 2)
crest = p.cube('head', 1)
p.fill(crest, dark)
ridges(crest, 'top', 1, (98, 107, 89), 0.3)
brow = p.cube('head', 2)
p.fill(brow, dark)
x, y, w, h = faces(brow)['front']
for fx in range(w):
    p.blend(brow, 'front', fx, h - 1, (41, 44, 48), 0.7)
p.fill(p.cube('head', 3), taut)

jaw = p.cube('jaw', 0)
p.fill(jaw, hide)
x, y, w, h = faces(jaw)['top']
for fy in range(h):
    for fx in range(w):
        p.px(jaw, 'top', fx, fy, (70, 40, 50) if fx != 1 else (112, 70, 82))
for fx in range(w):
    p.px(jaw, 'top', fx, 0, BONE if fx % 2 == 0 else (70, 40, 50))
slime(p.cube('jaw', 1), ('front', 'west', 'east', 'back'), glow=60)

for side in ('right_cheek',):
    c = p.cube(side, 0)
    p.fill(c, hide)
    x, y, w, h = faces(c)['east']
    for fy in range(h):
        for fx in range(w):
            p.px(c, 'east', fx, fy, (70, 40, 50) if (fx + fy) % 2 else (90, 56, 66))
    for fy in range(h):
        p.px(c, 'east', 0, fy, BONE if fy % 2 == 0 else (70, 40, 50))
    x, y, w, h = faces(c)['west']
    for fy in range(h):
        if fy % 2 == 0:
            for fx in range(w):
                p.blend(c, 'west', fx, fy, (66, 72, 63), 0.45)
    for fy in range(faces(c)['front'][3]):
        p.blend(c, 'front', 0, fy, BONE, 0.6 if fy % 2 == 0 else 0.0)

tongue = p.cube('tongue', 0)
p.fill(tongue, flat((150, 104, 116), 10))
x, y, w, h = faces(tongue)['top']
for fy in range(h):
    p.px(tongue, 'top', 0, fy, (150, 104, 116))
tip = p.cube('tongue_tip', 0)
p.fill(tip, maw)
slime(tip, ('front',), alpha=230, glow=70)

arm = p.cube('right_arm', 0)
p.fill(arm, hide)
ridges(arm, 'back', 3)
gash(p, arm, 'front', 0, 6, 2)
p.fill(p.cube('right_arm', 1), taut)
fore = p.cube('right_forearm', 0)
p.fill(fore, hide)
x, y, w, h = faces(fore)['front']
for fy in range(h - 4, h):
    for fx in range(w):
        p.blend(fore, 'front', fx, fy, (66, 72, 63), 0.5)
p.fill(p.cube('right_forearm', 1), dark)
for i in (2, 3, 4):
    claw = p.cube('right_forearm', i)
    p.fill(claw, flat((41, 44, 48), 10))
    x, y, w, h = faces(claw)['front']
    p.blend(claw, 'front', 0, h - 1, BONE, 0.6)

p.save(sys.argv[2], sys.argv[3])
