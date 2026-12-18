import glob
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import nbt
from kit import B, DATA


def load(path, seed=7):
    root = nbt.load(path)
    sx, sy, sz = root['size']
    s = B(sx, sy, sz, seed)
    s.connect = False
    palette = root['palette']
    for b in root['blocks']:
        entry = palette[b['state']]
        name = entry['Name']
        short = name[10:] if name.startswith('minecraft:') else name
        pos = tuple(b['pos'])
        s.blocks[pos] = (short, dict(entry.get('Properties', {})))
        if 'nbt' in b:
            s.nbt[pos] = b['nbt']
    s.entities = {tuple(e['blockPos']): e['nbt'] for e in root.get('entities', [])}
    return s


def targets():
    return [os.path.join(DATA, 'structure', 'gas_station.nbt')] + sorted(glob.glob(os.path.join(DATA, 'structure/hospital/**/*.nbt'), recursive=True))


if __name__ == '__main__':
    for p in sys.argv[1:] or targets():
        s = load(p)
        print(os.path.relpath(p, DATA), end=' ')
        s.finish()
        s.save(p, finish=False)
