import glob, gzip, json, math, os, struct, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'


def nbt_size(path):
    data = gzip.open(path).read()
    pos = [0]

    def take(fmt, n):
        v = struct.unpack_from(fmt, data, pos[0])[0]
        pos[0] += n
        return v

    def text():
        n = take('>H', 2)
        v = data[pos[0]:pos[0] + n].decode('utf8', 'replace')
        pos[0] += n
        return v

    def payload(t):
        sizes = {1: ('>b', 1), 2: ('>h', 2), 3: ('>i', 4), 4: ('>q', 8), 5: ('>f', 4), 6: ('>d', 8)}
        if t in sizes:
            return take(*sizes[t])
        if t == 7:
            pos[0] += take('>i', 4)
            return None
        if t == 8:
            return text()
        if t == 9:
            et = take('>b', 1)
            return [payload(et) for _ in range(take('>i', 4))]
        if t == 10:
            out = {}
            while True:
                tt = take('>b', 1)
                if tt == 0:
                    return out
                key = text()
                out[key] = payload(tt)
        if t == 11:
            pos[0] += 4 * take('>i', 4)
            return None
        if t == 12:
            pos[0] += 8 * take('>i', 4)
            return None

    t = take('>b', 1)
    text()
    return payload(t)['size']


def locate(resource):
    ns, path = resource.split(':')
    for base in ('res',):
        candidate = os.path.join(ROOT, base, 'data', ns, 'structure', path + '.nbt')
        if os.path.exists(candidate):
            return candidate
    return None


def pool(resource):
    ns, path = resource.split(':')
    for base in ('res',):
        candidate = os.path.join(ROOT, base, 'data', ns, 'worldgen', 'template_pool', path + '.json')
        if os.path.exists(candidate):
            return json.load(open(candidate))
    return None


problems = 0
for base in ('res',):
    for f in sorted(glob.glob(os.path.join(ROOT, base, 'data/deadmeridian/worldgen/structure/*.json'))):
        d = json.load(open(f))
        prof = d.get('distribution')
        if not prof:
            continue
        name = os.path.basename(f)[:-5]
        if d.get('size', 1) > 1:
            need = d['max_distance_from_center'] + 1
            how = 'jigsaw size %d, max distance %d' % (d['size'], d['max_distance_from_center'])
        else:
            spans = []
            for el in pool(d['start_pool'])['elements']:
                loc = el['element'].get('location')
                if loc and locate(loc):
                    sx, _, sz = nbt_size(locate(loc))
                    spans.append(max(sx, sz))
            need = math.ceil(max(spans) / 2) if spans else 0
            how = 'largest piece %d' % max(spans) if spans else 'no piece found'
        status = 'ok' if prof['extent'] >= need else 'TOO SMALL'
        problems += status != 'ok'
        print('%-22s extent %3d needs >= %3d (%s) %s' % (name, prof['extent'], need, how, status))
print('problems:', problems)
sys.exit(1 if problems else 0)
