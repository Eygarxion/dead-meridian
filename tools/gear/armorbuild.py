import os

import numpy as np
from PIL import Image

from core import Face, rasterize, rot_zyx, rx, ry
import mats as M

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TEX_DIR = os.path.join(ROOT, 'res/assets/deadmeridian/textures/models/armor')
JAVA_DIR = os.path.join(ROOT, 'src/com/eygarxion/deadmeridian/client/model/armor')
PREV_DIR = os.path.join(ROOT, 'build/preview')
HD = 2

PIVOTS = {
    'head': (0, 0, 0), 'hat': (0, 0, 0), 'body': (0, 0, 0),
    'right_arm': (-5, 2, 0), 'left_arm': (5, 2, 0),
    'right_leg': (-1.9, 12, 0), 'left_leg': (1.9, 12, 0),
}
MAIN = list(PIVOTS)
POSE = {}


class Cube:
    def __init__(self, part, lo, hi, mat):
        self.part = part
        self.lo = [float(v) for v in lo]
        self.hi = [float(v) for v in hi]
        self.mat = mat
        size = [h - l for l, h in zip(self.lo, self.hi)]
        self.size = [max(1, int(round(s))) for s in size]
        self.grow = [(s - n) / 2 for s, n in zip(size, self.size)]
        self.origin = [l + g for l, g in zip(self.lo, self.grow)]
        self.faces = []
        self.uv = None
        self.mirror = False

    def rect(self):
        w, h, d = self.size
        return 2 * (w + d), h + d


class Slot:
    def __init__(self):
        self.cubes = []
        self.children = {}

    def add(self, part, lo, hi, mat):
        c = Cube(part, lo, hi, mat)
        self.cubes.append(c)
        return c

    def child(self, parent, name, pivot, rot):
        self.children[name] = (parent, tuple(pivot), tuple(rot))

    def parent_of(self, part):
        return self.children[part][0] if part in self.children else None

    def matrix(self, part):
        chain = []
        p = part
        while p is not None:
            chain.append(p)
            p = self.parent_of(p)
        m = np.eye(4)
        for n in reversed(chain):
            if n in self.children:
                _, pivot, rot = self.children[n]
            else:
                pivot, rot = POSE.get(n, (PIVOTS[n], (0, 0, 0)))
            t = np.eye(4)
            t[:3, 3] = pivot
            r = np.eye(4)
            r[:3, :3] = rot_zyx(rot)
            m = m @ t @ r
        return m


def mirror_x(slot, cubes, part_map=None):
    part_map = part_map or {}
    for c in cubes:
        part = part_map.get(c.part, c.part)
        slot.add(part, (-c.hi[0], c.lo[1], c.lo[2]), (-c.lo[0], c.hi[1], c.hi[2]), c.mat)


def cube_polys(c):
    x, y, z = c.origin
    w, h, d = c.size
    gx, gy, gz = c.grow
    x0, y0, z0, x1, y1, z1 = x - gx, y - gy, z - gz, x + w + gx, y + h + gy, z + d + gz
    if c.mirror:
        x0, x1 = x1, x0
    u, v = c.uv
    p7 = (x0, y0, z0); p0 = (x1, y0, z0); p1 = (x1, y1, z0); p2 = (x0, y1, z0)
    p3 = (x0, y0, z1); p4 = (x1, y0, z1); p5 = (x1, y1, z1); p6 = (x0, y1, z1)
    f4, f5, f6, f7, f8, f9 = u, u + d, u + d + w, u + d + w + w, u + d + w + d, u + d + w + d + w
    f10, f11, f12 = v, v + d, v + d + h
    return [
        ('up', [p4, p3, p7, p0], f5, f10, f6, f11),
        ('down', [p1, p2, p6, p5], f6, f11, f7, f10),
        ('west', [p7, p3, p6, p2], f4, f11, f5, f12),
        ('north', [p0, p7, p2, p1], f5, f11, f6, f12),
        ('east', [p4, p0, p1, p5], f6, f11, f8, f12),
        ('south', [p3, p4, p5, p6], f8, f11, f9, f12),
    ]


NORMALS = {'up': (0, -1, 0), 'down': (0, 1, 0), 'west': (-1, 0, 0), 'east': (1, 0, 0), 'north': (0, 0, -1), 'south': (0, 0, 1)}


class FaceInfo:
    pass


def face_grid(verts, u1, v1, u2, v2):
    verts = np.array(verts, dtype=float)
    umin, vmin = min(u1, u2), min(v1, v2)
    W, H = int(round(abs(u2 - u1) * HD)), int(round(abs(v2 - v1) * HD))

    def at(tu, tv):
        su = (tu - u1) / (u2 - u1)
        sv = (tv - v1) / (v2 - v1)
        return verts[1] + (verts[0] - verts[1]) * su[..., None] + (verts[2] - verts[1]) * sv[..., None]
    return umin, vmin, W, H, at


def build_faces(slot, c):
    m = slot.matrix(c.part)
    c.faces = []
    for name, verts, u1, v1, u2, v2 in cube_polys(c):
        if abs(u2 - u1) < 1e-6 or abs(v2 - v1) < 1e-6:
            continue
        umin, vmin, W, H, at = face_grid(verts, u1, v1, u2, v2)
        jj, ii = np.mgrid[0:H, 0:W]
        local = at(umin + (ii + 0.5) / HD, vmin + (jj + 0.5) / HD)
        pos = local @ m[:3, :3].T + m[:3, 3]
        f = Face(c, name, pos, NORMALS[name], ii / HD, jj / HD, W / HD, H / HD)
        f.lu, f.lv = W / HD, H / HD
        f.at = at
        f.rect = (umin, vmin, W, H)
        f.m = m
        f.local_pos = local
        c.faces.append(f)


def pack(cubes, width=128):
    order = sorted(range(len(cubes)), key=lambda k: (-cubes[k].rect()[1], -cubes[k].rect()[0]))
    for height in (64, 128, 256):
        x = y = row = 0
        ok = True
        for k in order:
            w, h = cubes[k].rect()
            if x + w > width:
                x = 0
                y += row
                row = 0
            if y + h > height:
                ok = False
                break
            cubes[k].uv = (x, y)
            x += w
            row = max(row, h)
        if ok:
            return height
    raise SystemExit('armor texture overflow')


def paint(cubes, tex):
    for c in cubes:
        for f in c.faces:
            rgba = np.asarray(c.mat(f), dtype=float)
            if rgba.shape[-1] == 3:
                rgba = np.concatenate([rgba, np.full(rgba.shape[:2] + (1,), 255.0)], axis=-1)
            f.rgba = np.clip(rgba, 0, 255)
            umin, vmin, W, H = f.rect
            x, y = int(round(umin * HD)), int(round(vmin * HD))
            tex[y:y + H, x:x + W] = f.rgba


class _Xf:
    def __init__(self, m):
        self.m = m

    def rotation_matrix(self):
        return self.m[:3, :3], np.zeros(3)


def quads(cubes):
    out = []
    for c in cubes:
        for f in c.faces:
            umin, vmin, W, H = f.rect
            n = f.m[:3, :3] @ np.array(NORMALS[f.name], dtype=float)
            for j in range(H):
                for i in range(W):
                    col = f.rgba[j, i]
                    if col[3] < 20:
                        continue
                    tu = umin + np.array([i, i + 1, i + 1, i]) / HD
                    tv = vmin + np.array([j, j, j + 1, j + 1]) / HD
                    loc = f.at(tu, tv)
                    pts = loc @ f.m[:3, :3].T + f.m[:3, 3]
                    out.append((pts, col[:3], _Ident(), n))
    return out


class _Ident:
    def rotation_matrix(self):
        return None


def fmt(v):
    s = ('%.3f' % v).rstrip('0').rstrip('.')
    if s in ('-0', ''):
        s = '0'
    if '.' not in s:
        s += '.0'
    return s + 'F'


def java_slot(slot, method):
    lines = ['    public static LayerDefinition %s() {' % method,
             '        MeshDefinition mesh = new MeshDefinition();',
             '        PartDefinition root = mesh.getRoot();']
    by_part = {}
    for c in slot.cubes:
        by_part.setdefault(c.part, []).append(c)

    def cube_chain(part):
        cs = by_part.get(part, [])
        if not cs:
            return 'CubeListBuilder.create()'
        s = 'CubeListBuilder.create()'
        for c in cs:
            x, y, z = c.origin
            w, h, d = c.size
            gx, gy, gz = c.grow
            if abs(gx) < 1e-4 and abs(gy) < 1e-4 and abs(gz) < 1e-4:
                s += '\n                .texOffs(%d, %d).addBox(%s, %s, %s, %s, %s, %s)' % (c.uv[0], c.uv[1], fmt(x), fmt(y), fmt(z), fmt(w), fmt(h), fmt(d))
            else:
                s += '\n                .texOffs(%d, %d).addBox(%s, %s, %s, %s, %s, %s, new CubeDeformation(%s, %s, %s))' % (c.uv[0], c.uv[1], fmt(x), fmt(y), fmt(z), fmt(w), fmt(h), fmt(d), fmt(gx), fmt(gy), fmt(gz))
        return s

    def pose(part):
        if part in slot.children:
            _, (px, py, pz), (a, b, cc) = slot.children[part]
            if a == 0 and b == 0 and cc == 0:
                return 'PartPose.offset(%s, %s, %s)' % (fmt(px), fmt(py), fmt(pz))
            r = np.radians([a, b, cc])
            return 'PartPose.offsetAndRotation(%s, %s, %s, %s, %s, %s)' % (fmt(px), fmt(py), fmt(pz), fmt(r[0]), fmt(r[1]), fmt(r[2]))
        px, py, pz = PIVOTS[part]
        if px == 0 and py == 0 and pz == 0:
            return 'PartPose.ZERO'
        return 'PartPose.offset(%s, %s, %s)' % (fmt(px), fmt(py), fmt(pz))

    def var(part):
        return ''.join(w.capitalize() if k else w for k, w in enumerate(part.split('_')))

    used = {slot.parent_of(n) for n in slot.children}
    for part in MAIN:
        prefix = 'PartDefinition %s = ' % var(part) if part in used else ''
        lines.append('        %sroot.addOrReplaceChild("%s", %s, %s);' % (prefix, part, cube_chain(part), pose(part)))
    pending = list(slot.children)
    done = set(MAIN)
    while pending:
        for name in list(pending):
            parent = slot.parent_of(name)
            if parent in done:
                children_of = {slot.parent_of(n) for n in slot.children}
                prefix = 'PartDefinition %s = ' % var(name) if name in children_of else ''
                lines.append('        %s%s.addOrReplaceChild("%s", %s, %s);' % (prefix, var(parent), name, cube_chain(name), pose(name)))
                done.add(name)
                pending.remove(name)
    return lines


def build_set(name, cls, slots, preview_skin=True):
    all_cubes = [c for s in slots.values() for c in s.cubes]
    height = pack(all_cubes)
    tex = np.zeros((height * HD, 128 * HD, 4))
    for slot in slots.values():
        for c in slot.cubes:
            build_faces(slot, c)
    paint(all_cubes, tex)
    os.makedirs(TEX_DIR, exist_ok=True)
    Image.fromarray(tex.astype(np.uint8), 'RGBA').save(os.path.join(TEX_DIR, name + '.png'))
    body = ['package com.eygarxion.deadmeridian.client.model.armor;', '',
            'import net.minecraft.client.model.geom.PartPose;',
            'import net.minecraft.client.model.geom.builders.CubeDeformation;',
            'import net.minecraft.client.model.geom.builders.CubeListBuilder;',
            'import net.minecraft.client.model.geom.builders.LayerDefinition;',
            'import net.minecraft.client.model.geom.builders.MeshDefinition;',
            'import net.minecraft.client.model.geom.builders.PartDefinition;', '',
            'public final class %s {' % cls,
            '    private %s() {' % cls, '    }', '']
    for k, (slot_name, slot) in enumerate(slots.items()):
        body += java_slot(slot, slot_name)
        body.append('        return LayerDefinition.create(mesh, 128, %d);' % height)
        body.append('    }')
        if k < len(slots) - 1:
            body.append('')
    body.append('}')
    os.makedirs(JAVA_DIR, exist_ok=True)
    open(os.path.join(JAVA_DIR, cls + '.java'), 'w').write('\n'.join(body) + '\n')
    preview(name, slots)
    return height


SKIN = None


def skin_cubes():
    skin = M.solid((188, 142, 112), 0.04)
    shirt = M.solid((60, 130, 150), 0.05)
    pants = M.solid((48, 52, 96), 0.05)
    s = Slot()
    s.add('head', (-4, -8, -4), (4, 0, 4), skin)
    s.add('body', (-4, 0, -2), (4, 12, 2), shirt)
    s.add('right_arm', (-3, -2, -2), (1, 10, 2), skin)
    s.add('left_arm', (-1, -2, -2), (3, 10, 2), skin)
    s.add('right_leg', (-2, 0, -2), (2, 12, 2), pants)
    s.add('left_leg', (-2, 0, -2), (2, 12, 2), pants)
    pack(s.cubes)
    for c in s.cubes:
        build_faces(s, c)
    paint(s.cubes, np.zeros((128 * HD, 128 * HD, 4)))
    return s.cubes


def view(yaw, pitch):
    V = rx(pitch) @ ry(yaw)

    def f(p):
        return (V @ (p * np.array([-1, -1, 1])).T).T
    return f


def preview(name, slots):
    global SKIN
    if SKIN is None:
        SKIN = quads(skin_cubes())
    q = SKIN + quads([c for s in slots.values() for c in s.cubes])
    tiles = []
    for yaw, pitch in ((180, 8), (215, 10), (270, 4), (0, 8)):
        tiles.append(rasterize(q, view(yaw, pitch), (300, 520), 13, center=np.array([0.0, -10.0]), light=(0.3, 0.8, -0.5) if yaw != 0 else (0.3, 0.8, 0.5)))
    sheet = Image.new('RGB', (1220, 520), (30, 32, 36))
    for k, t in enumerate(tiles):
        sheet.paste(t, (k * 305, 0))
    os.makedirs(PREV_DIR, exist_ok=True)
    sheet.save(os.path.join(PREV_DIR, 'armor_' + name + '.png'))


def icon(name, slot_name, slot):
    q = quads(slot.cubes)
    if not q:
        return
    angle = {'helmet': (210, 16), 'chestplate': (195, 8), 'leggings': (195, 8), 'boots': (215, 22)}[slot_name]
    light = (0.25, 0.6, -0.75)
    big = rasterize(q, view(*angle), (256, 256), 1.0, bg=(0, 0, 0), light=light, ambient=0.72)
    arr = np.array(big)
    pts = np.argwhere(arr.sum(-1) > 0)
    (y0, x0), (y1, x1) = pts.min(0), pts.max(0)
    span = max(y1 - y0, x1 - x0) + 1
    scale = 240.0 / span
    big = rasterize(q, view(*angle), (256, 256), scale, bg=(0, 0, 0), light=light, ambient=0.72)
    arr = np.array(big).astype(float)
    mask = (arr.sum(-1) > 0).astype(float)
    small = np.array(Image.fromarray(arr.astype(np.uint8)).resize((32, 32), Image.BOX)).astype(float)
    a = np.array(Image.fromarray((mask * 255).astype(np.uint8)).resize((32, 32), Image.BOX)).astype(float)
    with np.errstate(invalid='ignore', divide='ignore'):
        small = np.where(a[..., None] > 0, small * 255.0 / np.maximum(a[..., None], 1), 0)
    alpha = np.where(a > 90, 255, 0)
    out = np.zeros((32, 32, 4))
    out[..., :3] = np.clip(small * 1.12 + 6, 0, 255)
    out[..., 3] = alpha
    solid = alpha > 0
    edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
    out[edge, :3] *= 0.55
    path = os.path.join(ROOT, 'res/assets/deadmeridian/textures/item/armor')
    os.makedirs(path, exist_ok=True)
    Image.fromarray(out.astype(np.uint8), 'RGBA').save(os.path.join(path, '%s_%s.png' % (name, slot_name)))
