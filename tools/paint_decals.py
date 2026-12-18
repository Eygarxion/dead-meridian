import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
S = 64


def canvas():
    return Image.new('RGBA', (S, S), (0, 0, 0, 0))


def shard(draw, rng, cx, cy, size):
    n = rng.randint(3, 5)
    a0 = rng.random() * math.tau
    pts = []
    for i in range(n):
        a = a0 + i * math.tau / n + rng.uniform(-0.4, 0.4)
        r = size * rng.uniform(0.45, 1.0)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * rng.uniform(0.5, 1.0)))
    tint = rng.choice([(196, 228, 232), (176, 214, 222), (210, 236, 236)])
    draw.polygon(pts, fill=tint + (rng.randint(110, 160),))
    for i in range(len(pts)):
        if rng.random() < 0.6:
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=(246, 252, 252, 220), width=1)


def broken_glass(seed):
    rng = random.Random(seed)
    im = canvas()
    d = ImageDraw.Draw(im)
    for _ in range(rng.randint(10, 15)):
        shard(d, rng, rng.uniform(6, 58), rng.uniform(6, 58), rng.uniform(2.5, 7.5))
    for _ in range(40):
        x, y = rng.randrange(S), rng.randrange(S)
        d.point((x, y), fill=(236, 248, 250, rng.randint(140, 230)))
    return im


def casing(d, rng, cx, cy):
    a = rng.random() * math.tau
    shotgun = rng.random() < 0.18
    length = rng.uniform(5.0, 7.0) if not shotgun else rng.uniform(8.0, 10.0)
    width = 2 if not shotgun else 3
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    for t in range(int(length * 2)):
        f = t / (length * 2)
        x = cx + dx * f * length
        y = cy + dy * f * length
        for w in range(width):
            o = w - (width - 1) / 2
            shade = 1.0 + 0.25 * (1 - abs(o) * 1.2) - 0.25 * (w == width - 1)
            if shotgun:
                base = (178, 40, 34) if f < 0.72 else (196, 160, 70)
            else:
                base = (204, 160, 70) if f > 0.08 else (150, 110, 46)
            c = tuple(min(255, int(v * shade)) for v in base)
            d.point((round(x + px * o), round(y + py * o)), fill=c + (255,))
    d.point((round(cx), round(cy)), fill=(70, 50, 24, 255))


def shell_casings(seed):
    rng = random.Random(seed)
    im = canvas()
    d = ImageDraw.Draw(im)
    for _ in range(rng.randint(9, 14)):
        casing(d, rng, rng.uniform(6, 56), rng.uniform(6, 56))
    return im


def chunk(d, rng, cx, cy, size, tone):
    n = rng.randint(4, 6)
    a0 = rng.random() * math.tau
    pts = [(cx + math.cos(a0 + i * math.tau / n + rng.uniform(-0.3, 0.3)) * size * rng.uniform(0.6, 1.0),
            cy + math.sin(a0 + i * math.tau / n + rng.uniform(-0.3, 0.3)) * size * rng.uniform(0.6, 1.0)) for i in range(n)]
    d.polygon([(x + 1, y + 1) for x, y in pts], fill=(30, 30, 30, 110))
    d.polygon(pts, fill=tone + (255,))
    top = [p for p in pts if p[1] <= cy]
    if len(top) >= 2:
        d.line(top, fill=tuple(min(255, v + 34) for v in tone) + (255,), width=1)


def debris(seed):
    rng = random.Random(seed)
    dust = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust)
    for _ in range(14):
        r = rng.uniform(5, 12)
        x, y = rng.uniform(8, 56), rng.uniform(8, 56)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=(150, 146, 138, rng.randint(40, 80)))
    dust = dust.filter(ImageFilter.GaussianBlur(3))
    im = dust
    d = ImageDraw.Draw(im)
    for _ in range(rng.randint(14, 20)):
        g = rng.randint(118, 170)
        chunk(d, rng, rng.uniform(5, 59), rng.uniform(5, 59), rng.uniform(1.5, 5.5), (g, g - 4, g - 10))
    for _ in range(rng.randint(1, 2)):
        x, y = rng.uniform(10, 54), rng.uniform(10, 54)
        a = rng.random() * math.tau
        l = rng.uniform(10, 18)
        d.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], fill=(92, 60, 42, 255), width=2)
        d.line([(x, y - 1), (x + math.cos(a) * l, y + math.sin(a) * l - 1)], fill=(140, 92, 62, 255), width=1)
    for _ in range(120):
        g = rng.randint(100, 180)
        d.point((rng.randrange(S), rng.randrange(S)), fill=(g, g, g - 6, 255))
    return im


def leaf(d, rng, cx, cy, size):
    a = rng.random() * math.tau
    color = rng.choice([(150, 86, 34), (176, 112, 40), (122, 70, 30), (190, 140, 56), (104, 64, 32)])
    pts = []
    for i in range(10):
        t = i / 9
        w = math.sin(t * math.pi) * size * 0.45
        pts.append((t * size - size / 2, w))
    pts += [(x, -y) for x, y in reversed(pts)]
    rot = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    d.polygon(rot, fill=color + (255,))
    d.line([rot[0], rot[9]], fill=tuple(int(v * 0.7) for v in color) + (255,), width=1)


def dead_leaves(seed):
    rng = random.Random(seed)
    im = canvas()
    d = ImageDraw.Draw(im)
    for _ in range(rng.randint(22, 30)):
        leaf(d, rng, rng.uniform(4, 60), rng.uniform(4, 60), rng.uniform(5, 10))
    return im


KINDS = {'broken_glass': broken_glass, 'shell_casings': shell_casings, 'debris': debris, 'dead_leaves': dead_leaves}
for name, fn in KINDS.items():
    for v in range(1, 4):
        fn(hash((name, v)) & 0xFFFF).save(f'{OUT}/{name}_{v}.png')
