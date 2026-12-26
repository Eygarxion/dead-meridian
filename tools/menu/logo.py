import os
import random

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FONT = {
    'D': ['1110.', '1..1.', '1...1', '1...1', '1...1', '1..1.', '1110.'],
    'E': ['11111', '1....', '1....', '1111.', '1....', '1....', '11111'],
    'A': ['.111.', '1...1', '1...1', '11111', '1...1', '1...1', '1...1'],
    'M': ['1...1', '11.11', '1.1.1', '1.1.1', '1...1', '1...1', '1...1'],
    'R': ['1111.', '1...1', '1...1', '1111.', '1.1..', '1..1.', '1...1'],
    'I': ['111', '.1.', '.1.', '.1.', '.1.', '.1.', '111'],
    'N': ['1...1', '11..1', '1.1.1', '1.1.1', '1..11', '1...1', '1...1'],
    'B': ['1111.', '1...1', '1...1', '1111.', '1...1', '1...1', '1111.'],
    'U': ['1...1', '1...1', '1...1', '1...1', '1...1', '1...1', '.111.'],
    'L': ['1....', '1....', '1....', '1....', '1....', '1....', '11111'],
    'G': ['.1111', '1....', '1....', '1.111', '1...1', '1...1', '.111.'],
    'S': ['.1111', '1....', '1....', '.111.', '....1', '....1', '1111.'],
    ' ': ['..', '..', '..', '..', '..', '..', '..'],
}


def grid(text):
    rows = [''] * 7
    for ch in text:
        g = FONT[ch]
        for r in range(7):
            rows[r] += g[r] + '.'
    return [r[:-1] for r in rows]


def stone(size, seed, base, spread):
    r = random.Random(seed)
    img = np.zeros((size, size, 3), dtype=np.float32)
    for y in range(size):
        for x in range(size):
            v = r.uniform(-spread, spread)
            img[y, x] = [base[0] + v, base[1] + v, base[2] + v * 0.9]
    for _ in range(size // 3):
        x, y = r.randrange(size), r.randrange(size)
        for _ in range(r.randint(2, 5)):
            img[y % size, x % size] -= 0.16
            x += r.choice((-1, 0, 1))
            y += r.choice((0, 1))
    return np.clip(img, 0, 1)


def wordmark(text, cell=16, depth=7, accent=(0.72, 0.07, 0.06), face=(0.80, 0.78, 0.72), seed=3, line=True, drips=True):
    g = grid(text)
    cols, rows = len(g[0]), 7
    pad = cell * 2
    w = cols * cell + pad * 2
    h = rows * cell + pad * 2 + depth + cell
    img = np.zeros((h, w, 4), dtype=np.float32)
    r = random.Random(seed)
    tex = cell // 2
    filled = [[g[y][x] == '1' for x in range(cols)] for y in range(rows)]

    def has(x, y):
        return 0 <= x < cols and 0 <= y < rows and filled[y][x]

    for d in range(depth, 0, -1):
        for y in range(rows):
            for x in range(cols):
                if filled[y][x]:
                    px, py = pad + x * cell, pad + y * cell + d
                    shade = 0.20 + 0.10 * (1 - d / depth)
                    img[py:py + cell, px:px + cell, :3] = [face[0] * shade, face[1] * shade, face[2] * shade]
                    img[py:py + cell, px:px + cell, 3] = 1
    for y in range(rows):
        for x in range(cols):
            if not filled[y][x]:
                continue
            px, py = pad + x * cell, pad + y * cell
            t = stone(tex, r.randrange(1 << 30), face, 0.05)
            block = np.kron(t, np.ones((cell // tex, cell // tex, 1), dtype=np.float32))
            fade = 1.0 - 0.22 * (y / (rows - 1))
            block = block * fade
            b = max(1, cell // 8)
            if not has(x, y - 1):
                block[:b] = np.clip(block[:b] + 0.14, 0, 1)
            if not has(x - 1, y):
                block[:, :b] = np.clip(block[:, :b] + 0.08, 0, 1)
            if not has(x + 1, y):
                block[:, -b:] *= 0.72
            if not has(x, y + 1):
                block[-b:] *= 0.62
            img[py:py + cell, px:px + cell, :3] = block
            img[py:py + cell, px:px + cell, 3] = 1
    u = cell // 8 * 2 or 2
    for _ in range(cols * 2):
        x = r.randrange(cols)
        y = r.randrange(rows)
        if filled[y][x]:
            px = pad + x * cell + r.randrange(0, cell - u, u)
            py = pad + y * cell + r.randrange(0, cell - u, u)
            n = r.randint(2, 5)
            for k in range(n):
                img[py:py + u, px:px + u, :3] *= 0.45
                px += r.choice((-u, 0, u))
                py += u
                if not (pad <= px < w - pad - u and pad <= py < pad + rows * cell - u):
                    break
    if line:
        ly = pad + 3 * cell + cell // 2 - u // 2
        for x in range(cell // 2, w - cell // 2, u):
            if r.random() < 0.9:
                a = img[ly:ly + u, x:x + u, 3].max() > 0
                img[ly:ly + u, x:x + u, :3] = np.array(accent) * (1.0 if a else 0.85)
                img[ly:ly + u, x:x + u, 3] = 1
    if drips:
        for x in range(cols):
            if has(x, rows - 1) and r.random() < 0.22:
                px = pad + x * cell + r.randrange(0, cell - u, u)
                length = r.randint(2, 6)
                for k in range(length):
                    py = pad + rows * cell + depth - u + k * u - u * 2
                    img[py:py + u, px:px + u, :3] = np.array(accent) * (0.95 - 0.07 * k)
                    img[py:py + u, px:px + u, 3] = 1
        for _ in range(cols // 3):
            x = r.randrange(cols)
            y = r.randrange(rows)
            if filled[y][x]:
                px = pad + x * cell + r.randrange(0, cell - u * 2, u)
                py = pad + y * cell + r.randrange(0, cell - u * 2, u)
                for dx, dy in ((0, 0), (u, 0), (0, u), (u, u), (2 * u, u), (0, 2 * u)):
                    if r.random() < 0.75:
                        img[py + dy:py + dy + u, px + dx:px + dx + u, :3] = np.array(accent) * r.uniform(0.7, 1.0)
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA')
    alpha = out.split()[3]
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0))
    edge = alpha.filter(ImageFilter.MaxFilter(2 * max(1, cell // 8) + 1))
    shadow.putalpha(edge)
    soft = Image.new('RGBA', out.size, (0, 0, 0, 0))
    soft.putalpha(alpha.filter(ImageFilter.GaussianBlur(cell * 0.6)).point(lambda v: int(v * 0.75)))
    base = Image.alpha_composite(soft, shadow)
    return Image.alpha_composite(base, out)


def fit(img, width):
    box = img.getbbox()
    img = img.crop(box)
    k = width / img.width
    return img.resize((width, max(1, int(img.height * k))), Image.LANCZOS if k < 1 else Image.NEAREST)


def menu_logo(path):
    mark = wordmark('DEAD MERIDIAN', cell=16, depth=8)
    mark = fit(mark, 1000)
    canvas = Image.new('RGBA', (1024, 256), (0, 0, 0, 0))
    canvas.alpha_composite(mark, ((1024 - mark.width) // 2, (256 - mark.height) // 2))
    canvas.save(path)
    return canvas


if __name__ == '__main__':
    menu_logo(os.path.join(ROOT, 'res/assets/deadmeridian/textures/gui/menu_logo.png'))
