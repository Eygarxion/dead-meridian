import collections
import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'structures'))
import reconnect

TURN = {'north': lambda x, z: (x, z), 'east': lambda x, z: (-z, x), 'south': lambda x, z: (-x, -z), 'west': lambda x, z: (z, -x)}


def footprints():
    out = {}
    for f in glob.glob('src/**/*.java', recursive=True) + glob.glob('buildings/src/**/*.java', recursive=True):
        for m in re.finditer(r'"([a-z0-9_]+)"[^;"]*?new int\[\]\[\]\s*\{((?:\s*\{[-\d, ]+\},?)+)\s*\}', open(f, encoding='utf8').read()):
            out[m[1]] = [tuple(map(int, c.split(','))) for c in re.findall(r'\{([-\d, ]+)\}', m[2])]
    return out


def missing(blocks, shapes):
    for pos, (name, props) in blocks.items():
        short = name.split(':')[-1]
        part = props.get('part')
        if not name.startswith('deadmeridian') or part is None:
            continue
        x, y, z = pos
        if part in ('head', 'foot'):
            dx, dz = TURN[props['facing']](0, -1 if part == 'foot' else 1)
            need = [((x + dx, y, z + dz), 'head' if part == 'foot' else 'foot')]
        elif short in shapes and int(part) < len(shapes[short]):
            cells = shapes[short]
            c = cells[int(part)]
            need = []
            for i, o in enumerate(cells):
                dx, dz = TURN[props['facing']](o[0] - c[0], o[2] - c[2])
                need.append(((x + dx, y + o[1] - c[1], z + dz), str(i)))
        else:
            continue
        for q, want in need:
            other = blocks.get(q)
            if not other or other[0] != name or other[1].get('part') != want or other[1].get('facing') != props['facing']:
                yield pos, name, props, q, want, other


if __name__ == '__main__':
    shapes = footprints()
    total = collections.Counter()
    for path in reconnect.paths():
        _, _, blocks, _ = reconnect.read(path)
        for pos, name, props, q, want, other in missing(blocks, shapes):
            total[name, other[0] if other else None] += 1
            print(os.path.relpath(path, reconnect.ROOT).split('structure/')[-1], pos, name, props['facing'], props['part'], '->', q, want, other)
    print(len(shapes), total)
