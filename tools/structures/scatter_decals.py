import glob
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from refit import load
from kit import DATA, full

THEMES = {
    'hospital': [('scattered_papers', 4), ('blood_pool', 3), ('broken_glass', 2), ('debris', 1)],
    'research': [('scattered_papers', 4), ('broken_glass', 3), ('blood_pool', 2), ('debris', 1)],
    'nuclear': [('debris', 3), ('scattered_papers', 2), ('broken_glass', 1), ('shell_casings', 1)],
    'military_base': [('shell_casings', 4), ('debris', 2), ('scattered_papers', 1), ('dead_leaves', 1)],
    'school': [('scattered_papers', 5), ('broken_glass', 2), ('blood_pool', 1), ('dead_leaves', 1)],
    'radio_tower': [('debris', 2), ('scattered_papers', 2), ('dead_leaves', 2)],
    'house': [('scattered_papers', 2), ('broken_glass', 2), ('dead_leaves', 2), ('debris', 1)],
    'city/core': [('debris', 4), ('broken_glass', 3), ('scattered_papers', 2), ('shell_casings', 1)],
    'city/mid': [('broken_glass', 3), ('debris', 3), ('scattered_papers', 2), ('shell_casings', 1), ('dead_leaves', 1)],
    'city/outer': [('dead_leaves', 3), ('broken_glass', 2), ('scattered_papers', 2), ('debris', 1)],
    'city/plaza': [('dead_leaves', 3), ('debris', 2), ('scattered_papers', 1)],
    'gas_station': [],
}
DENSITY = 0.012
SKIP = ('prison',)


def theme_of(rel):
    for key in sorted(THEMES, key=len, reverse=True):
        if rel.startswith(key):
            return THEMES[key]
    return None


def indoors(s, x, y, z):
    for dy in range(2, 10):
        if full(s.get(x, y + dy, z) or 'air'):
            return True
    return False


def pick(rng, table):
    total = sum(w for _, w in table)
    roll = rng.uniform(0, total)
    for name, w in table:
        roll -= w
        if roll <= 0:
            return name
    return table[-1][0]


def near_deadmeridian(s, x, y, z):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            n = s.get(x + dx, y, z + dz) or ''
            if n.endswith('_door') or 'decal' in n or n.split(':')[-1] in ('scattered_papers', 'blood_pool', 'broken_glass', 'debris', 'shell_casings', 'dead_leaves'):
                return True
    return False


def run(path):
    rel = os.path.relpath(path, os.path.join(DATA, 'structure')).replace('\\', '/')
    if rel.startswith(SKIP):
        return 0
    table = theme_of(rel)
    if not table:
        return 0
    s = load(path)
    rng = random.Random(hash(rel) & 0xFFFFFFFF)
    placed = 0
    sx, sy, sz = s.size
    for (x, y, z), (name, props) in sorted(list(s.blocks.items())):
        if name != 'air' or y == 0:
            continue
        below = s.get(x, y - 1, z) or 'air'
        if not full(below) or below in ('grass_block', 'water', 'lava') or rng.random() > DENSITY:
            continue
        if (s.get(x, y + 1, z) or 'air') != 'air' or not indoors(s, x, y, z) or near_deadmeridian(s, x, y, z):
            continue
        s.mod(pick(rng, table), x, y, z, rng.choice(('north', 'south', 'east', 'west')))
        placed += 1
    if placed:
        s.save(path, finish=False)
    return placed


if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(DATA, 'structure/**/*.nbt'), recursive=True))
    total = 0
    for p in files:
        n = run(p)
        total += n
        if n:
            print(os.path.relpath(p, DATA), n)
    print('total', total)
