import json
import os

import numpy as np
from PIL import Image

ROOT = 'res/assets/deadmeridian'
TEX = os.path.join(ROOT, 'textures/block')
COLORS = {'red': (150, 46, 36), 'blue': (38, 78, 128), 'green': (62, 100, 64), 'orange': (196, 104, 36), 'gray': (112, 116, 118)}
rng = np.random.default_rng(7)


def noise(seed, scale=1.0):
    r = np.random.default_rng(seed)
    n = r.normal(0, 1, (16, 16)) * 0.5
    n += np.kron(r.normal(0, 1, (4, 4)), np.ones((4, 4))) * 0.8
    return n * scale


def rust(img, seed, amount):
    r = np.random.default_rng(seed)
    m = np.kron(r.random((8, 8)), np.ones((2, 2))) + r.random((16, 16)) * 0.4
    mask = m > 1.4 - amount
    col = np.array([116, 62, 30], float) * (0.85 + r.random((16, 16, 1)) * 0.3)
    img[mask] = img[mask] * 0.3 + col[mask] * 0.7
    return img


def corrugated(color, seed):
    base = np.array(color, float)
    img = np.zeros((16, 16, 3))
    prof = [1.12, 1.0, 0.86, 0.74, 0.86, 1.0, 1.12, 1.18]
    for x in range(16):
        img[:, x] = base * prof[x % 8]
    img *= (1 + noise(seed, 0.04))[..., None]
    img[0, :] *= 0.62
    img[15, :] *= 0.55
    img = rust(img, seed + 1, 0.12)
    return img


def top(color, seed):
    base = np.array(color, float) * 0.9
    img = np.ones((16, 16, 3)) * base
    img *= (1 + noise(seed, 0.05))[..., None]
    img[:, 0] *= 0.6
    img[:, 15] *= 0.6
    img[0, :] *= 0.6
    img[15, :] *= 0.6
    img[7:9, :] *= 0.88
    return rust(img, seed + 3, 0.2)


def door(color, seed):
    img = corrugated(color, seed)
    img[:, 7:9] = img[:, 7:9] * 0.55
    steel = np.array([150, 152, 150], float)
    for x in (3, 12):
        img[1:15, x] = steel * 0.95
        img[1:15, x + 1] = steel * 0.7
        for y in (2, 13):
            img[y, x - 1:x + 3] = steel * 0.6
    for x in (4, 13):
        img[8, x - 2:x] = steel
        img[9, x - 2:x] = steel * 0.6
    img[5:7, 9:12] = np.array([230, 230, 220]) * 0.9
    return img


def prefab():
    base = np.array([226, 226, 218], float)
    img = np.ones((16, 16, 3)) * base
    img *= (1 + noise(91, 0.03))[..., None]
    img[:, 0] *= 0.72
    img[:, 15] *= 0.8
    img[0, :] *= 0.85
    img[15, :] *= 0.7
    for y in (4, 11):
        img[y, :] *= 0.9
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        img[y, x] = (150, 150, 146)
    grime = np.kron(np.random.default_rng(92).random((4, 16)), np.ones((4, 1)))
    img[12:16] *= (1 - grime[:4, :, None] * 0.12)
    return img


def save(img, name):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(TEX, name + '.png'))


def write(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2)


names = []
for i, (key, color) in enumerate(COLORS.items()):
    n = 'container_' + key
    save(corrugated(color, 100 + i * 10), n)
    save(top(color, 105 + i * 10), n + '_top')
    write(os.path.join(ROOT, 'models/block', n + '.json'), {'parent': 'minecraft:block/cube_column', 'textures': {'side': 'deadmeridian:block/' + n, 'end': 'deadmeridian:block/' + n + '_top'}})
    names.append(n)
save(door(COLORS['gray'], 300), 'container_door')
write(os.path.join(ROOT, 'models/block/container_door.json'), {'parent': 'minecraft:block/cube_column', 'textures': {'side': 'deadmeridian:block/container_door', 'end': 'deadmeridian:block/container_gray_top'}})
names.append('container_door')
save(prefab(), 'prefab_panel')
write(os.path.join(ROOT, 'models/block/prefab_panel.json'), {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'deadmeridian:block/prefab_panel'}})
names.append('prefab_panel')
for n in names:
    write(os.path.join(ROOT, 'blockstates', n + '.json'), {'variants': {'': {'model': 'deadmeridian:block/' + n}}})
    write(os.path.join(ROOT, 'models/item', n + '.json'), {'parent': 'deadmeridian:block/' + n})
    write(os.path.join('res/data/deadmeridian/loot_table/blocks', n + '.json'),
          {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'deadmeridian:' + n}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
print(names)
