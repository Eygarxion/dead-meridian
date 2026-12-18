import json
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', 'res', 'assets', 'deadmeridian')
COLORS = {'gray': (124, 128, 130), 'blue': (38, 84, 150), 'red': (158, 46, 38), 'green': (62, 104, 66), 'orange': (196, 104, 40)}
RUST = (128, 68, 36)
RIBS = [1.08, 1.0, 0.86, 0.94]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c) + (255,)


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def body(color, seed):
    r = random.Random(seed)
    im = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16):
            k = RIBS[x % 4] * (0.97 + r.random() * 0.06)
            im.putpixel((x, y), shade(color, k))
    for _ in range(3):
        x, y = r.randrange(16), r.randrange(4, 16)
        for d in range(r.randint(1, 3)):
            if y + d < 16:
                im.putpixel((x, y + d), shade(mix(color, RUST, 0.7), RIBS[x % 4]))
    return im


def door(color, seed):
    im = body(color, seed)
    frame = shade(color, 0.6)
    bar = shade((150, 152, 150), 1.0)
    for y in range(16):
        im.putpixel((7, y), frame)
        im.putpixel((8, y), frame)
    for x in (3, 5, 10, 12):
        for y in range(16):
            im.putpixel((x, y), bar if y % 5 else shade((90, 92, 92), 1.0))
    for x in range(2, 7):
        im.putpixel((x, 9), shade((60, 62, 62), 1.0))
    for x in range(9, 14):
        im.putpixel((x, 9), shade((60, 62, 62), 1.0))
    return im


def frame(im, color, rail, post, seed):
    r = random.Random(seed)
    out = im.copy()
    dark = shade(color, 0.55)
    edge = shade(color, 0.72)
    cast = shade((70, 72, 74), 1.0)
    if post:
        for y in range(16):
            for x in (0, 1, 14, 15):
                out.putpixel((x, y), dark)
            out.putpixel((2, y), edge)
            out.putpixel((13, y), edge)
    if rail in ('top', 'both'):
        for x in range(16):
            out.putpixel((x, 0), dark)
            out.putpixel((x, 1), dark)
            out.putpixel((x, 2), edge)
    if rail in ('bottom', 'both'):
        for x in range(16):
            out.putpixel((x, 15), dark)
            out.putpixel((x, 14), dark if r.random() > 0.25 else shade(RUST, 0.9))
            out.putpixel((x, 13), edge if r.random() > 0.2 else shade(mix(color, RUST, 0.6), 0.9))
    if post:
        for ys in ([0, 1, 2] if rail in ('top', 'both') else []) + ([13, 14, 15] if rail in ('bottom', 'both') else []):
            for x in (0, 1, 2, 13, 14, 15):
                out.putpixel((x, ys), cast)
    return out


def roof(color, seed):
    r = random.Random(seed)
    im = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16):
            k = (0.9 if y % 4 == 0 else 1.0) * (0.95 + r.random() * 0.07)
            im.putpixel((x, y), shade(color, k * 0.92))
    for _ in range(5):
        im.putpixel((r.randrange(16), r.randrange(16)), shade(mix(color, RUST, 0.7), 0.95))
    return im


def build():
    tex = os.path.join(ROOT, 'textures', 'block')
    kinds = {name: (color, body(color, sum(map(ord, name)))) for name, color in COLORS.items()}
    kinds['door'] = (COLORS['gray'], door(COLORS['gray'], 77))
    for name, (color, base) in kinds.items():
        block = 'container_' + name
        end = 'container_%s_top' % ('gray' if name == 'door' else name)
        roof(color, 5 + len(name)).save(os.path.join(tex, end + '.png'))
        variants = {}
        for rail in ('none', 'top', 'bottom', 'both'):
            for post in (False, True):
                suffix = ('' if rail == 'none' else '_' + rail) + ('_post' if post else '')
                frame(base, color, rail, post, 31 + len(suffix)).save(os.path.join(tex, block + suffix + '.png'))
                model = {'parent': 'minecraft:block/cube_column', 'textures': {'side': 'deadmeridian:block/' + block + suffix, 'end': 'deadmeridian:block/' + end}}
                with open(os.path.join(ROOT, 'models', 'block', block + suffix + '.json'), 'w') as f:
                    json.dump(model, f, indent=2)
                variants['post=%s,rail=%s' % (str(post).lower(), rail)] = {'model': 'deadmeridian:block/' + block + suffix}
        with open(os.path.join(ROOT, 'blockstates', block + '.json'), 'w') as f:
            json.dump({'variants': variants}, f, indent=2)


if __name__ == '__main__':
    build()
