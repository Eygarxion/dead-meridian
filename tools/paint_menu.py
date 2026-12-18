import json
import os
import random
import sys

import numpy as np
from PIL import Image

OUT = sys.argv[1]
W, H = 200, 20


def noise(seed, w, h, scale):
    rng = np.random.default_rng(seed)
    small = rng.random((h // scale + 2, w // scale + 2))
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((w + scale * 2, h + scale * 2), Image.BICUBIC)
    return np.asarray(img, float)[:h, :w] / 255.0


def plate(seed, base, rust, edge, hl, blood):
    rng = random.Random(seed)
    n1 = noise(seed, W, H, 6)
    n2 = noise(seed + 1, W, H, 2)
    n3 = noise(seed + 2, W, H, 14)
    px = np.zeros((H, W, 4), float)
    col = np.array(base, float)
    shade = 0.82 + 0.18 * n1 + 0.08 * (n2 - 0.5)
    px[..., :3] = col * shade[..., None]
    rmask = np.clip((n3 - 0.58) * 4.0, 0, 1) * np.clip((n2 - 0.25) * 2, 0, 1)
    px[..., :3] = px[..., :3] * (1 - rmask[..., None] * 0.75) + np.array(rust, float) * rmask[..., None] * 0.75
    for _ in range(5):
        x = rng.randrange(4, W - 20)
        y = rng.randrange(3, H - 3)
        length = rng.randrange(6, 26)
        for i in range(length):
            xx = x + i
            yy = y + (i * rng.choice([0, 0, 0, 1]) // 9)
            if 2 < xx < W - 2 and 2 < yy < H - 2:
                px[yy, xx, :3] = px[yy, xx, :3] * 0.72 + np.array(hl) * 0.28
    for y in range(H):
        t = y / (H - 1)
        px[y, :, :3] *= 1.08 - 0.22 * t
    px[1, 2:W - 2, :3] = px[1, 2:W - 2, :3] * 0.5 + np.array(hl) * 0.5
    px[H - 2, 2:W - 2, :3] *= 0.6
    px[:, :, 3] = 255
    px[0, :, :3] = edge
    px[H - 1, :, :3] = edge
    px[:, 0, :3] = edge
    px[:, W - 1, :3] = edge
    for (x, y) in ((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)):
        px[y, x, 3] = 0
    for (x, y) in ((3, 3), (W - 4, 3), (3, H - 4), (W - 4, H - 4)):
        px[y, x, :3] = np.array(hl) * 0.9
        px[y + 1, x, :3] = np.array(base) * 0.35
        px[y, x + 1, :3] = np.array(base) * 0.5
    if blood:
        for _ in range(4):
            cx = rng.choice([rng.randrange(6, 40), rng.randrange(W - 40, W - 6)])
            cy = rng.randrange(2, 7)
            r = rng.uniform(1.2, 3.0)
            for y in range(H):
                for x in range(max(1, cx - 6), min(W - 1, cx + 6)):
                    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                    if d < r + rng.uniform(-0.6, 0.6):
                        px[y, x, :3] = px[y, x, :3] * 0.25 + np.array([120, 8, 8]) * 0.75
            if rng.random() < 0.7:
                for y in range(cy, min(H - 1, cy + rng.randrange(3, 9))):
                    px[y, cx, :3] = px[y, cx, :3] * 0.2 + np.array([105, 6, 6]) * 0.8
    return Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), 'RGBA')


def save(name, img):
    path = os.path.join(OUT, 'textures/gui/sprites/menu', name + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    meta = {'gui': {'scaling': {'type': 'nine_slice', 'width': W, 'height': H, 'border': 4}}}
    json.dump(meta, open(path + '.mcmeta', 'w'))


save('button', plate(11, (46, 44, 41), (74, 42, 26), (12, 11, 10), (92, 88, 80), False))
save('button_highlighted', plate(11, (58, 40, 36), (96, 36, 22), (128, 18, 18), (150, 70, 60), True))
save('button_disabled', plate(11, (30, 30, 30), (40, 34, 30), (18, 18, 18), (52, 52, 52), False))

S = 256
yy, xx = np.mgrid[0:S, 0:S]
d = np.sqrt(((xx - S / 2) / (S / 2)) ** 2 + ((yy - S / 2) / (S / 2)) ** 2)
a = np.clip((d - 0.45) / 0.75, 0, 1) ** 1.6
g = noise(7, S, S, 3)
img = np.zeros((S, S, 4), float)
img[..., 0] = 26 + 30 * a
img[..., 1] = 4
img[..., 2] = 4
img[..., 3] = np.clip(a * 235 + (g - 0.5) * 18 * a, 0, 255)
p = os.path.join(OUT, 'textures/gui/menu_vignette.png')
Image.fromarray(img.astype(np.uint8), 'RGBA').save(p)
print('ok')
