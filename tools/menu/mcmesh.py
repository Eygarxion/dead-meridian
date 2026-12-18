import json
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VANILLA = os.environ.get('MC_ASSETS', '/home/claude/mc/assets')
ROOTS = {
    'minecraft': [os.path.join(VANILLA, 'minecraft')],
    'deadmeridian': [os.path.join(ROOT, 'res/assets/deadmeridian')],
}
GRASS = (0.52, 0.66, 0.34)
FOLIAGE = (0.40, 0.56, 0.24)
TINTED = {'grass_block': GRASS, 'short_grass': GRASS, 'tall_grass': GRASS, 'fern': GRASS, 'large_fern': GRASS, 'potted_fern': GRASS,
          'oak_leaves': FOLIAGE, 'dark_oak_leaves': FOLIAGE, 'birch_leaves': (0.50, 0.60, 0.33), 'vine': FOLIAGE,
          'spruce_leaves': (0.38, 0.52, 0.38), 'lily_pad': (0.13, 0.50, 0.19)}
SEE_THROUGH = ('glass', 'leaves', 'ice', 'slime', 'honey')
FACE_DIRS = {'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0)}

_json = {}
_models = {}
_states = {}


def split(ref, kind=None):
    ns, _, path = ref.rpartition(':')
    return ns or 'minecraft', path


def find(ns, rel):
    for root in ROOTS.get(ns, []):
        p = os.path.join(root, rel)
        if os.path.exists(p):
            return p
    return None


def load_json(ns, rel):
    key = (ns, rel)
    if key not in _json:
        p = find(ns, rel)
        _json[key] = json.load(open(p)) if p else None
    return _json[key]


def model(ref):
    if ref in _models:
        return _models[ref]
    ns, path = split(ref)
    data = load_json(ns, 'models/' + path + '.json')
    if data is None:
        _models[ref] = None
        return None
    textures = {}
    elements = None
    if 'parent' in data and not data['parent'].startswith('builtin') and not data['parent'].startswith('minecraft:builtin'):
        parent = model(data['parent'])
        if parent:
            textures.update(parent['textures'])
            elements = parent['elements']
    textures.update(data.get('textures', {}))
    if 'elements' in data:
        elements = data['elements']
    out = {'textures': textures, 'elements': elements or []}
    _models[ref] = out
    return out


def texture(textures, ref):
    seen = 0
    while ref and ref.startswith('#') and seen < 12:
        ref = textures.get(ref[1:])
        seen += 1
    return ref


def matches(when, props):
    if 'OR' in when:
        return any(matches(w, props) for w in when['OR'])
    if 'AND' in when:
        return all(matches(w, props) for w in when['AND'])
    for k, v in when.items():
        if str(props.get(k, '')) not in str(v).split('|'):
            return False
    return True


def variants(name, props):
    ns, path = split(name)
    data = load_json(ns, 'blockstates/' + path + '.json')
    if data is None:
        return []
    out = []
    if 'variants' in data:
        for key, value in data['variants'].items():
            want = dict(p.split('=') for p in key.split(',') if p)
            if all(str(props.get(k, '')) == v for k, v in want.items()):
                out.append(value[0] if isinstance(value, list) else value)
                break
    for part in data.get('multipart', []):
        if 'when' not in part or matches(part['when'], props):
            apply = part['apply']
            out.append(apply[0] if isinstance(apply, list) else apply)
    return out


def rot_axis(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == 'x':
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y':
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def face_quad(name, f, t):
    x0, y0, z0 = f
    x1, y1, z1 = t
    if name == 'up':
        return [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], [x0, z0, x1, z1]
    if name == 'down':
        return [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)], [x0, 16 - z1, x1, 16 - z0]
    if name == 'north':
        return [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)], [16 - x1, 16 - y1, 16 - x0, 16 - y0]
    if name == 'south':
        return [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)], [x0, 16 - y1, x1, 16 - y0]
    if name == 'west':
        return [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], [z0, 16 - y1, z1, 16 - y0]
    return [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)], [16 - z1, 16 - y1, 16 - z0, 16 - y0]


def bake(name, props):
    key = (name, tuple(sorted(props.items())))
    if key in _states:
        return _states[key]
    quads = []
    full = False
    short = name.split(':')[1]
    tint = TINTED.get(short)
    for var in variants(name, props):
        m = model(var['model'])
        if not m:
            continue
        R = rot_axis('y', -var.get('y', 0)) @ rot_axis('x', -var.get('x', 0))
        for el in m['elements']:
            f, t = el['from'], el['to']
            if f == [0, 0, 0] and t == [16, 16, 16] and not any(s in short for s in SEE_THROUGH):
                full = True
            er = el.get('rotation')
            for face, spec in el.get('faces', {}).items():
                tex = texture(m['textures'], spec.get('texture'))
                if not tex:
                    continue
                corners, uv = face_quad(face, f, t)
                uv = spec.get('uv', uv)
                pts = np.array(corners, dtype=float)
                if er:
                    o = np.array(er['origin'], dtype=float)
                    M = rot_axis(er['axis'], er['angle'])
                    pts = (pts - o) @ M.T
                    if er.get('rescale'):
                        k = 1 / math.cos(math.radians(er['angle']))
                        for i, ax in enumerate('xyz'):
                            if ax != er['axis']:
                                pts[:, i] *= k
                    pts = pts + o
                pts = (pts - 8) @ R.T + 8
                u0, v0, u1, v1 = uv
                uvs = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
                r = spec.get('rotation', 0) // 90
                uvs = uvs[r:] + uvs[:r] if r else uvs
                cull = spec.get('cullface')
                cdir = None
                if cull:
                    d = np.array(FACE_DIRS[cull]) @ R.T
                    cdir = tuple(int(round(x)) for x in d)
                n = np.array(FACE_DIRS[face], dtype=float)
                if er:
                    n = n @ rot_axis(er['axis'], er['angle']).T
                n = n @ R.T
                quads.append({'pts': pts / 16.0, 'uv': uvs, 'tex': tex, 'cull': cdir, 'normal': n,
                              'tint': tint if 'tintindex' in spec else None, 'shade': el.get('shade', True)})
    out = {'quads': quads, 'full': full}
    _states[key] = out
    return out


class Atlas:
    def __init__(self):
        self.images = {}
        self.rects = {}
        self.size = (1, 1)

    def image(self, ref):
        if ref not in self.images:
            ns, path = split(ref)
            p = find(ns, 'textures/' + path + '.png')
            if p:
                im = Image.open(p).convert('RGBA')
                if im.height > im.width and im.height % im.width == 0 and os.path.exists(p + '.mcmeta'):
                    im = im.crop((0, 0, im.width, im.width))
            else:
                im = Image.new('RGBA', (16, 16), (255, 0, 255, 255))
            self.images[ref] = im
        return self.images[ref]

    def pack(self, pad=2):
        refs = sorted(self.images, key=lambda r: -self.images[r].height)
        width = 2048
        x = y = row = 0
        for r in refs:
            im = self.images[r]
            w, h = im.width + pad * 2, im.height + pad * 2
            if x + w > width:
                x = 0
                y += row
                row = 0
            self.rects[r] = (x + pad, y + pad, im.width, im.height)
            x += w
            row = max(row, h)
        height = 1
        while height < y + row:
            height *= 2
        sheet = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        for r in refs:
            im = self.images[r]
            x, y, w, h = self.rects[r]
            for dx in range(-pad, pad + 1):
                for dy in range(-pad, pad + 1):
                    if dx or dy:
                        sheet.paste(im, (x + dx, y + dy))
        for r in refs:
            x, y, w, h = self.rects[r]
            sheet.paste(self.images[r], (x, y))
        self.size = sheet.size
        return sheet

    def map(self, ref, u, v):
        x, y, w, h = self.rects[ref]
        return (x + u / 16.0 * w) / self.size[0], 1.0 - (y + v / 16.0 * h) / self.size[1]


class World:
    def __init__(self):
        self.blocks = {}

    def set(self, x, y, z, name, props=None):
        if name == 'minecraft:air':
            self.blocks.pop((x, y, z), None)
        else:
            self.blocks[(x, y, z)] = (name, props or {})

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))

    def mesh(self, atlas, keep=None):
        full = {}
        for pos, (name, props) in self.blocks.items():
            full[pos] = bake(name, props)['full']
        verts, uvs, colors, raw = [], [], [], []
        for pos, (name, props) in self.blocks.items():
            if keep and not keep(pos):
                continue
            baked = bake(name, props)
            off = np.array(pos, dtype=float)
            for q in baked['quads']:
                if q['cull']:
                    n = (pos[0] + q['cull'][0], pos[1] + q['cull'][1], pos[2] + q['cull'][2])
                    if full.get(n):
                        continue
                atlas.image(q['tex'])
                verts.append(q['pts'] + off)
                raw.append((q['tex'], q['uv']))
                colors.append(q['tint'] or (1.0, 1.0, 1.0))
        return verts, raw, colors


def stamp(world, template, ox, oy, oz, rotation=0, skip=()):
    sx, sy, sz = template['size']
    pal = template['palette']
    for b in template['blocks']:
        p = pal[b['state']]
        name = p['Name']
        if name in skip or name == 'minecraft:air' or name == 'minecraft:structure_void':
            continue
        x, y, z = b['pos']
        props = dict(p.get('Properties', {}))
        cx, cz = sx, sz
        for _ in range(rotation):
            x, z = cz - 1 - z, x
            cx, cz = cz, cx
            props = turn(props)
        world.set(ox + x, oy + y, oz + z, name, props)


CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}


def turn(props):
    out = dict(props)
    if props.get('facing') in CW:
        out['facing'] = CW[props['facing']]
    if props.get('axis') in ('x', 'z'):
        out['axis'] = 'z' if props['axis'] == 'x' else 'x'
    if 'rotation' in props:
        out['rotation'] = str((int(props['rotation']) + 4) % 16)
    sides = {k: props[k] for k in CW if k in props}
    for k, v in sides.items():
        out[CW[k]] = v
    return out
