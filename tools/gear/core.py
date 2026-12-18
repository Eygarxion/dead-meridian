import json
import math

import numpy as np
from PIL import Image, ImageDraw


def rx(d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rot_xyz(a):
    return rx(a[0]) @ ry(a[1]) @ rz(a[2])


def rot_zyx(a):
    return rz(a[2]) @ ry(a[1]) @ rx(a[0])


def euler_xyz(m):
    b = math.asin(max(-1.0, min(1.0, m[0, 2])))
    c = math.atan2(-m[0, 1], m[0, 0])
    a = math.atan2(-m[1, 2], m[2, 2])
    return [round(math.degrees(v), 2) for v in (a, b, c)]


def axis_rot(axis, deg):
    return {'x': rx, 'y': ry, 'z': rz}[axis](deg)


M32 = np.uint64(0xFFFFFFFF)


def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = h.astype(np.uint64) & M32
    h = ((h ^ (h >> np.uint64(13))) * np.uint64(1274126177)) & M32
    h = h ^ (h >> np.uint64(16))
    return (h & np.uint64(0xFFFFFF)).astype(np.float64) / float(0xFFFFFF)


def vnoise3(p, cell, seed):
    q = p / cell
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    i = i.astype(np.int64)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * _hash(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed)
    return out


def fbm3(p, cell, seed, octaves=3):
    total = 0.0
    weight = 0.0
    for o in range(octaves):
        amp = 0.5 ** o
        total = total + vnoise3(p, cell / (2 ** o), seed + o * 101) * amp
        weight += amp
    return total / weight


def rand2(i, j, seed):
    return _hash(np.asarray(i), np.asarray(j), np.zeros_like(np.asarray(i)), seed)


class Face:
    def __init__(self, box, name, pos, normal, uu, vv, w, h):
        self.box = box
        self.name = name
        self.pos = pos
        self.normal = np.array(normal, dtype=float)
        self.uu = uu
        self.vv = vv
        self.w = w
        self.h = h
        H, W = pos.shape[:2]
        jj, ii = np.mgrid[0:H, 0:W]
        self.i = ii
        self.j = jj
        self.edge = np.minimum(np.minimum(ii, W - 1 - ii), np.minimum(jj, H - 1 - jj))
        self.rgba = None

    @property
    def side(self):
        return self.name in ('north', 'south', 'east', 'west')

    def local(self):
        lo = np.array(self.box.lo)
        hi = np.array(self.box.hi)
        return (self.pos - lo) / np.maximum(hi - lo, 1e-6)


ITEM_FACES = {
    'south': (lambda lo, hi: (lo[0], hi[1], hi[2]), (1, 0, 0), (0, -1, 0), (0, 0, 1), 0, 1),
    'north': (lambda lo, hi: (hi[0], hi[1], lo[2]), (-1, 0, 0), (0, -1, 0), (0, 0, -1), 0, 1),
    'east': (lambda lo, hi: (hi[0], hi[1], hi[2]), (0, 0, -1), (0, -1, 0), (1, 0, 0), 2, 1),
    'west': (lambda lo, hi: (lo[0], hi[1], lo[2]), (0, 0, 1), (0, -1, 0), (-1, 0, 0), 2, 1),
    'up': (lambda lo, hi: (lo[0], hi[1], lo[2]), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, 2),
    'down': (lambda lo, hi: (lo[0], lo[1], hi[2]), (1, 0, 0), (0, 0, -1), (0, -1, 0), 0, 2),
}


class Box:
    def __init__(self, lo, hi, mat, rot=None, skip=(), name=''):
        self.lo = [float(v) for v in lo]
        self.hi = [float(v) for v in hi]
        self.mat = mat
        self.rot = rot
        self.skip = set(skip)
        self.name = name
        self.faces = []

    def rotation_matrix(self):
        if not self.rot:
            return None
        axis, angle, origin = self.rot
        return axis_rot(axis, angle), np.array(origin, dtype=float)

    def transform(self, pts):
        r = self.rotation_matrix()
        if r is None:
            return pts
        m, o = r
        return (pts - o) @ m.T + o


def build_faces(box, density):
    lo, hi = np.array(box.lo), np.array(box.hi)
    for name, (origin_fn, udir, vdir, normal, ua, va) in ITEM_FACES.items():
        if name in box.skip:
            continue
        lu = hi[ua] - lo[ua]
        lv = hi[va] - lo[va]
        if lu <= 1e-6 or lv <= 1e-6:
            continue
        W = max(1, int(round(lu * density)))
        H = max(1, int(round(lv * density)))
        origin = np.array(origin_fn(lo, hi), dtype=float)
        uu = (np.arange(W) + 0.5) * lu / W
        vv = (np.arange(H) + 0.5) * lv / H
        U, V = np.meshgrid(uu, vv)
        pos = origin + U[..., None] * np.array(udir) + V[..., None] * np.array(vdir)
        f = Face(box, name, pos, normal, U, V, lu, lv)
        f.origin = origin
        f.udir = np.array(udir, dtype=float)
        f.vdir = np.array(vdir, dtype=float)
        f.lu, f.lv = lu, lv
        box.faces.append(f)


def pack(rects, pad=1):
    order = sorted(range(len(rects)), key=lambda k: (-rects[k][1], -rects[k][0]))
    for size in (32, 64, 128, 256, 512):
        x = y = row = 0
        placed = {}
        ok = True
        for k in order:
            w, h = rects[k][0] + 2 * pad, rects[k][1] + 2 * pad
            if x + w > size:
                x = 0
                y += row
                row = 0
            if y + h > size or w > size:
                ok = False
                break
            placed[k] = (x + pad, y + pad)
            x += w
            row = max(row, h)
        if ok:
            return size, placed
    raise SystemExit('texture overflow')


def paint_faces(faces):
    for f in faces:
        rgba = np.asarray(f.box.mat(f), dtype=float)
        if rgba.shape[-1] == 3:
            rgba = np.concatenate([rgba, np.full(rgba.shape[:2] + (1,), 255.0)], axis=-1)
        f.rgba = np.clip(rgba, 0, 255)


def blit(tex, f, x, y, pad=1):
    H, W = f.rgba.shape[:2]
    tex[y:y + H, x:x + W] = f.rgba
    for k in range(1, pad + 1):
        tex[y - k, x:x + W] = f.rgba[0]
        tex[y + H - 1 + k, x:x + W] = f.rgba[-1]
        tex[y - pad:y + H + pad, x - k] = tex[y - pad:y + H + pad, x]
        tex[y - pad:y + H + pad, x + W - 1 + k] = tex[y - pad:y + H + pad, x + W - 1]


def texel_quads(faces, light_space=None):
    quads = []
    for f in faces:
        H, W = f.rgba.shape[:2]
        du = f.udir * (f.lu / W)
        dv = f.vdir * (f.lv / H)
        for j in range(H):
            for i in range(W):
                c = f.rgba[j, i]
                if c[3] < 20:
                    continue
                p0 = f.origin + du * i + dv * j
                corners = np.array([p0, p0 + du, p0 + du + dv, p0 + dv])
                quads.append((f.box.transform(corners), c[:3], f.box, f.normal))
    return quads


def box_normal(box, n):
    r = box.rotation_matrix()
    return n if r is None else r[0] @ n


def rasterize(quads, to_space, size, scale, center=None, light=(0.35, 0.75, 0.55), bg=(46, 50, 56), project=None, ambient=0.5, cull=True):
    L = np.array(light, dtype=float)
    L /= np.linalg.norm(L)
    items = []
    for corners, color, box, normal in quads:
        v = to_space(corners)
        n = to_space(box_normal(box, normal)[None, :] + corners[:1]) - to_space(corners[:1])
        n = n[0] / max(np.linalg.norm(n[0]), 1e-9)
        if project is None:
            facing = n[2]
            xy = v[:, :2]
            depth = v[:, 2].mean()
        else:
            facing = float(n @ -v.mean(0))
            if v[:, 2].max() > -0.05:
                continue
            xy = project(v)
            depth = v[:, 2].mean()
        if cull and facing <= 0:
            continue
        shade = ambient + (1 - ambient) * max(0.0, float(n @ L))
        items.append((depth, xy, np.clip(color * shade, 0, 255)))
    items.sort(key=lambda t: t[0])
    img = Image.new('RGB', size, bg)
    if not items:
        return img
    if center is None:
        allp = np.concatenate([it[1] for it in items])
        center = (allp.min(0) + allp.max(0)) / 2
    d = ImageDraw.Draw(img)
    cx, cy = size[0] / 2, size[1] / 2
    for _, pts, col in items:
        poly = [(cx + (x - center[0]) * scale, cy - (y - center[1]) * scale) for x, y in pts]
        d.polygon(poly, fill=tuple(int(c) for c in col))
    return img


def write_png(tex, path):
    Image.fromarray(tex.astype(np.uint8), 'RGBA').save(path)
