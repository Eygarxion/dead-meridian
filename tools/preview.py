import math
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

CHILD = re.compile(r'(?:PartDefinition (\w+) = )?([\w.()]+)\.addOrReplaceChild\("(\w+)", CubeListBuilder\.create\(\)(.*?), PartPose\.(offset|offsetAndRotation|ZERO)\(?([^;]*?)\)?\);', re.S)
CUBE = re.compile(r'\.texOffs\((\d+), (\d+)\)(\.mirror\(\))?\.addBox\(([-\d.]+)F, ([-\d.]+)F, ([-\d.]+)F, ([\d.]+)F, ([\d.]+)F, ([\d.]+)F(?:, new CubeDeformation\(([\d.]+)F\))?')
NUM = re.compile(r'-?[\d.]+')


def parse(text):
    parts = {}
    var_to_part = {}
    for m in CHILD.finditer(text):
        var, parent_expr, name, cubes, kind, args = m.groups()
        parent = None if 'getRoot' in parent_expr else var_to_part.get(parent_expr, parent_expr if parent_expr in parts else None)
        nums = [float(n) for n in NUM.findall(args or '')] if kind != 'ZERO' else []
        pose = (nums + [0.0] * 6)[:6]
        cube_list = []
        for c in CUBE.finditer(cubes):
            u, v = int(c.group(1)), int(c.group(2))
            x, y, z, w, h, d = (float(c.group(i)) for i in range(4, 10))
            cube_list.append((u, v, bool(c.group(3)), x, y, z, w, h, d, float(c.group(10) or 0.0)))
        parts[name] = {'parent': parent, 'pose': pose, 'cubes': cube_list}
        if var:
            var_to_part[var] = name
    return parts


def rot_matrix(rx, ry, rz):
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return mz @ my @ mx


def world_transform(parts, name, overrides):
    chain = []
    while name is not None:
        chain.append(name)
        name = parts[name]['parent']
    m = np.eye(4)
    for n in reversed(chain):
        x, y, z, rx, ry, rz = parts[n]['pose']
        if n in overrides:
            if len(overrides[n]) == 6:
                x, y, z, rx, ry, rz = overrides[n]
            else:
                rx, ry, rz = overrides[n]
        t = np.eye(4)
        t[:3, 3] = [x, y, z]
        r = np.eye(4)
        r[:3, :3] = rot_matrix(rx, ry, rz)
        m = m @ t @ r
    return m


def cube_faces(u, v, mirror, x, y, z, w, h, d, grow=0.0):
    x0, y0, z0, x1, y1, z1 = x - grow, y - grow, z - grow, x + w + grow, y + h + grow, z + d + grow
    if mirror:
        x0, x1 = x1, x0
    p7 = (x0, y0, z0)
    p0 = (x1, y0, z0)
    p1 = (x1, y1, z0)
    p2 = (x0, y1, z0)
    p3 = (x0, y0, z1)
    p4 = (x1, y0, z1)
    p5 = (x1, y1, z1)
    p6 = (x0, y1, z1)
    f4, f5, f6, f7, f8, f9 = u, u + d, u + d + w, u + d + w + w, u + d + w + d, u + d + w + d + w
    f10, f11, f12 = v, v + d, v + d + h
    polys = [
        ([p4, p3, p7, p0], f5, f10, f6, f11),
        ([p1, p2, p6, p5], f6, f11, f7, f10),
        ([p7, p3, p6, p2], f4, f11, f5, f12),
        ([p0, p7, p2, p1], f5, f11, f6, f12),
        ([p4, p0, p1, p5], f6, f11, f8, f12),
        ([p3, p4, p5, p6], f8, f11, f9, f12),
    ]
    if mirror:
        polys = [([q[3], q[2], q[1], q[0]], b, c2, a, d2) for (q, a, c2, b, d2) in polys]
    return polys


def render(java_path, tex_path, out_path, yaw_deg=-30, pitch_deg=12, scale=10, overrides=None, glow_path=None):
    text = open(java_path).read()
    parts = parse(text)
    tex = np.array(Image.open(tex_path).convert('RGBA')).astype(float)
    glow = np.array(Image.open(glow_path).convert('RGBA')).astype(float) if glow_path else None
    declared = re.search(r'LayerDefinition\.create\(mesh, (\d+), (\d+)\)', text)
    k = tex.shape[1] / int(declared.group(1)) if declared else 1.0
    overrides = overrides or {}
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    view = rot_matrix(pitch, 0, 0) @ rot_matrix(0, yaw, 0)
    light = np.array([0.4, 0.8, -0.6])
    light /= np.linalg.norm(light)
    quads = []
    for name, part in parts.items():
        m = world_transform(parts, name, overrides)
        for cube in part['cubes']:
            for verts, ua, va, ub, vb in cube_faces(*cube):
                pts = np.array([m @ np.array([*p, 1.0]) for p in verts])[:, :3]
                pts = pts * np.array([-1, -1, 1])
                du = ub - ua
                dv = vb - va
                if abs(du) < 1e-6 or abs(dv) < 1e-6:
                    continue
                normal = np.cross(pts[1] - pts[0], pts[2] - pts[1])
                if np.linalg.norm(normal) > 0:
                    normal = normal / np.linalg.norm(normal)
                bright = 0.55 + 0.45 * abs(float(normal @ light))
                nu, nv = int(round(abs(du) * k)), int(round(abs(dv) * k))
                for i in range(nu):
                    for j in range(nv):
                        tu = int(math.floor(min(ua, ub) * k + i))
                        tv = int(math.floor(min(va, vb) * k + j))
                        if not (0 <= tv < tex.shape[0] and 0 <= tu < tex.shape[1]):
                            continue
                        rgba = tex[tv, tu]
                        if rgba[3] < 10:
                            continue
                        color = rgba[:3] * bright
                        if glow is not None and glow[tv, tu, 3] > 10:
                            color = glow[tv, tu, :3]
                        s0 = (tu / k - ua) / du
                        s1 = ((tu + 1) / k - ua) / du
                        t0 = (tv / k - va) / dv
                        t1 = ((tv + 1) / k - va) / dv
                        corners = []
                        for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1)):
                            p = pts[1] + (pts[0] - pts[1]) * s + (pts[2] - pts[1]) * t
                            corners.append(view @ p)
                        depth = sum(c[2] for c in corners) / 4
                        quads.append((depth, [(c[0], c[1]) for c in corners], tuple(int(v) for v in np.clip(color, 0, 255))))
    quads.sort(key=lambda q: -q[0])
    xs = [pt[0] for q in quads for pt in q[1]]
    ys = [pt[1] for q in quads for pt in q[1]]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    pad = 10
    size = (int((maxx - minx) * scale) + pad * 2, int((maxy - miny) * scale) + pad * 2)
    img = Image.new('RGB', size, (58, 64, 70))
    draw = ImageDraw.Draw(img)
    for _, poly, color in quads:
        draw.polygon([((maxx - x) * scale + pad, (maxy - y) * scale + pad) for x, y in poly], fill=color)
    img.save(out_path)
    return img


def sheet(java_path, tex_path, out_path, glow_path=None, overrides=None, scale=9):
    views = [render(java_path, tex_path, '/tmp/_v%d.png' % i, yaw, pitch, scale, overrides, glow_path)
             for i, (yaw, pitch) in enumerate([(-35, 12), (0, 5), (90, 5), (180, 10)])]
    w = sum(v.width for v in views) + 10 * (len(views) - 1)
    h = max(v.height for v in views)
    out = Image.new('RGB', (w, h), (40, 44, 48))
    x = 0
    for v in views:
        out.paste(v, (x, h - v.height))
        x += v.width + 10
    out.save(out_path)


if __name__ == '__main__':
    sheet(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
