import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'structures'))
import reconnect
import shapes
import walk

STEP_UP = 0.6
BODY = 1.8
DIRS = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}


def tops(block, y):
    if block is None or walk.passable(block):
        return None
    s = shapes.short(block[0])
    if shapes.vanilla(block[0]) and s.endswith('_slab') and block[1].get('type') == 'bottom':
        return (y + 0.5, y + 0.5, None)
    if shapes.vanilla(block[0]) and s.endswith('_stairs') and block[1].get('half', 'bottom') == 'bottom':
        return (y + 0.5, y + 1.0, block[1].get('facing'))
    if walk.stands(block):
        return (y + 1.0, y + 1.0, None)
    return 'solid'


def surface(blocks, x, z, near, reach=4):
    y = int(near + 0.01)
    for yy in range(y, y - reach - 1, -1):
        t = tops(blocks.get((x, yy, z)), yy)
        if t == 'solid':
            return None
        if t is not None:
            return t
    return None


def clear(blocks, x, z, feet):
    top = feet + BODY
    yy = int(feet + 0.001) if abs(feet - round(feet)) < 0.001 else int(feet) + 1
    while yy < top - 0.001:
        b = blocks.get((x, yy, z))
        t = tops(b, yy)
        if t == 'solid':
            return False
        if t is not None and t[1] > feet + 0.001:
            return False
        yy += 1
    return True


def explore(blocks, start):
    first = surface(blocks, start[0], start[2], start[1])
    seen = {(start[0], start[2], first[1])}
    queue = collections.deque(seen)
    jumps = []
    while queue:
        x, z, h = queue.popleft()
        here = tops(blocks.get((x, int(h - 0.01), z)), int(h - 0.01))
        for name, (dx, dz) in DIRS.items():
            nx, nz = x + dx, z + dz
            t = surface(blocks, nx, nz, h + STEP_UP)
            if t is None or t == 'solid':
                continue
            low, high, facing = t
            entry = low if facing in (None, name) else high if facing == walk_opposite(name) else low
            leave = h
            if here not in (None, 'solid') and here[2] is not None:
                leave = here[1] if here[2] == name else here[0] if here[2] == walk_opposite(name) else h
            if entry - leave > STEP_UP + 0.001:
                if entry - leave <= 1.26 and clear(blocks, nx, nz, high) and h - leave < 0.01:
                    jumps.append(((x, round(h, 1), z), (nx, round(high, 1), nz)))
                continue
            if leave - entry > 3.01:
                continue
            if not (clear(blocks, nx, nz, entry) and clear(blocks, nx, nz, high) and clear(blocks, x, z, max(leave, entry))):
                continue
            key = (nx, nz, high)
            if key not in seen:
                seen.add(key)
                queue.append(key)
    return seen, jumps


def walk_opposite(name):
    return shapes.OPPOSITE[name]


def main():
    path = sys.argv[1]
    start = tuple(int(v) for v in sys.argv[2].split(','))
    root, states, blocks, index = reconnect.read(path)
    blocks = {k: v for k, v in blocks.items() if v[0] != 'air'}
    seen, jumps = explore(blocks, start)
    reached = {(x, z, h) for x, z, h in seen}
    levels = collections.Counter(int(h + 0.01) for _, _, h in seen if abs(h - round(h)) < 0.01)
    floors = {y: n for y, n in sorted(levels.items()) if n >= 30}
    loose, _ = walk_reach(blocks, start)
    loose_levels = collections.Counter(y for _, y, _ in loose)
    print(os.path.basename(path))
    for y in sorted(set(floors) | {y for y, n in loose_levels.items() if n >= 60}):
        print('  feet y=%3d  no-jump %4d  with-jump %4d' % (y, levels.get(y, 0), loose_levels.get(y, 0)))
    frontier = [j for j in jumps if (j[1][0], j[1][2], j[1][1]) not in reached]
    by_level = collections.Counter(int(j[1][1]) for j in frontier)
    print('  full-block steps at the edge of the walkable area (need a jump):', dict(sorted(by_level.items())))
    print('  examples:', frontier[:5])


def walk_reach(blocks, start):
    return walk.reach(blocks, start), None


if __name__ == '__main__':
    main()
