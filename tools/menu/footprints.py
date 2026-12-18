import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import nbt

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'footprints.json')


def local(facing, o):
    ox, oy, oz = o
    if facing == 'east':
        return oz, oy, -ox
    if facing == 'south':
        return -ox, oy, -oz
    if facing == 'west':
        return -oz, oy, ox
    return ox, oy, oz


def scan():
    votes = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    files = glob.glob(os.path.join(ROOT, 'res/data/deadmeridian/structure/**/*.nbt'), recursive=True)
    files += glob.glob(os.path.join(ROOT, 'res/data/**/structure/**/*.nbt'), recursive=True)
    for f in files:
        try:
            v = nbt.plain(nbt.load(f))
        except Exception:
            continue
        pal = v['palette']
        groups = collections.defaultdict(lambda: collections.defaultdict(list))
        for b in v['blocks']:
            p = pal[b['state']]
            props = p.get('Properties', {})
            if props.get('part', 'x').isdigit() and 'facing' in props and p['Name'].startswith('deadmeridian'):
                groups[(p['Name'], props['facing'])][int(props['part'])].append(tuple(b['pos']))
        for (name, facing), parts in groups.items():
            for p0 in parts.get(0, []):
                for k, positions in parts.items():
                    best = min(positions, key=lambda q: abs(q[0] - p0[0]) + abs(q[1] - p0[1]) + abs(q[2] - p0[2]))
                    off = local(facing, (best[0] - p0[0], best[1] - p0[1], best[2] - p0[2]))
                    votes[name][k][off] += 1
    out = {}
    for name, parts in votes.items():
        out[name] = {str(k): list(c.most_common(1)[0][0]) for k, c in parts.items()}
    json.dump(out, open(CACHE, 'w'))
    return out


def load():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    return scan()


if __name__ == '__main__':
    data = scan()
    print(len(data))
    for n in ('street_lamp', 'traffic_light', 'dumpster', 'military_jeep', 'concrete_barrier', 'stop_sign', 'poster_evacuate', 'banner_quarantine',
              'blood_writing_run', 'corpse_soldier', 'body_bag', 'road_sign_downtown', 'bus_stop', 'portable_floodlight', 'military_truck', 'helicopter_wreck'):
        print(n, data.get('deadmeridian:' + n))
