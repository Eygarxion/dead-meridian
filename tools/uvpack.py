import json
import re
import sys

PART = re.compile(r'addOrReplaceChild\("(\w+)"')
CUBE = re.compile(r'\.texOffs\((\d+), (\d+)\)(\.mirror\(\))?\.addBox\(([-\d.]+)F, ([-\d.]+)F, ([-\d.]+)F, ([\d.]+)F, ([\d.]+)F, ([\d.]+)F')


def parse(text):
    events = []
    for m in PART.finditer(text):
        events.append((m.start(), 'part', m.group(1)))
    for m in CUBE.finditer(text):
        events.append((m.start(), 'cube', m))
    events.sort(key=lambda e: e[0])
    part = None
    cubes = []
    counts = {}
    for _, kind, val in events:
        if kind == 'part':
            part = val
            continue
        w, h, d = (int(round(float(val.group(i)))) for i in (7, 8, 9))
        idx = counts.get(part, 0)
        counts[part] = idx + 1
        cubes.append({'part': part, 'index': idx, 'w': w, 'h': h, 'd': d, 'mirror': bool(val.group(3)),
                      'span': (val.start(1), val.end(2)), 'size': (2 * (w + d), h + d)})
    return cubes


def pack(cubes, width, height, unique=False):
    shared = {}
    order = sorted(range(len(cubes)), key=lambda i: (-cubes[i]['size'][1], -cubes[i]['size'][0]))
    x = y = row = 0
    for i in order:
        c = cubes[i]
        key = (c['part'].replace('left_', '').replace('right_', ''), c['index'], c['w'], c['h'], c['d'])
        if not unique and c['part'].startswith(('left_', 'right_')) and key in shared:
            c['u'], c['v'] = shared[key]
            c['shared'] = True
            continue
        cw, ch = c['size']
        if x + cw > width:
            x = 0
            y += row
            row = 0
        if y + ch > height:
            raise SystemExit('texture too small for ' + str(c['part']))
        c['u'], c['v'] = x, y
        if c['part'].startswith(('left_', 'right_')):
            shared[key] = (x, y)
        x += cw
        row = max(row, ch)
    return y + row


def main():
    path, width, height, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    text = open(path).read()
    cubes = parse(text)
    used = pack(cubes, width, height, len(sys.argv) > 5 and sys.argv[5] == 'unique')
    for c in sorted(cubes, key=lambda c: -c['span'][0]):
        a, b = c['span']
        text = text[:a] + '%d, %d' % (c['u'], c['v']) + text[b:]
    open(path, 'w').write(text)
    for c in cubes:
        del c['span']
    json.dump({'width': width, 'height': height, 'cubes': cubes}, open(out, 'w'), indent=1)
    print(path.split('/')[-1], len(cubes), 'cubes, rows used', used, '/', height)


main()
