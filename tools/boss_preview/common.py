import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
_src = open(os.path.join(ROOT, 'tools', 'preview.py')).read().replace("if __name__ == '__main__':", 'if False:')
pv = {}
exec(compile(_src, 'preview', 'exec'), pv)
MODELS = os.path.join(ROOT, 'src/com/eygarxion/deadmeridian/client/model')
TEX = os.path.join(ROOT, 'res/assets/deadmeridian/textures/entity')


def euler(R):
    return math.atan2(R[2, 1], R[2, 2]), math.asin(-R[2, 0]), math.atan2(R[1, 0], R[0, 0])


def window(t, a, b):
    if t < a:
        return 0.0
    if t > b:
        return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)


def lerp(w, a, b):
    return a + (b - a) * w


class Pose:
    def __init__(self, model):
        self.parts = pv['parse'](open(os.path.join(MODELS, model + '.java')).read())
        self.p = {n: list(v['pose']) for n, v in self.parts.items()}

    def add(self, name, **kw):
        for k, v in kw.items():
            self.p[name]['x y z xr yr zr'.split().index(k)] += v

    def set(self, name, **kw):
        for k, v in kw.items():
            self.p[name]['x y z xr yr zr'.split().index(k)] = v

    def get(self, name, k):
        return self.p[name]['x y z xr yr zr'.split().index(k)]

    def blend(self, name, x, y, z, w):
        if w <= 0:
            return
        q = self.p[name]
        q[3], q[4], q[5] = lerp(w, q[3], x), lerp(w, q[4], y), lerp(w, q[5], z)

    def blend_x(self, name, x, w):
        if w > 0:
            self.p[name][3] = lerp(w, self.p[name][3], x)


def shot(model, tex, pose, views, scale=7):
    java = os.path.join(MODELS, model + '.java')
    t = os.path.join(TEX, tex + '.png')
    g = os.path.join(TEX, tex + '_glow.png')
    return [pv['render'](java, t, '/tmp/_s.png', yaw, pitch, scale, pose.p if pose else None, g if os.path.exists(g) else None) for yaw, pitch in views]


def strip(images, out, pad=8, bg=(40, 44, 48)):
    w = sum(i.width for i in images) + pad * (len(images) - 1)
    h = max(i.height for i in images)
    sheet = Image.new('RGB', (w, h), bg)
    x = 0
    for i in images:
        sheet.paste(i, (x, h - i.height))
        x += i.width + pad
    sheet.save(out)
    return sheet


def grid(rows, out, pad=8, bg=(40, 44, 48)):
    strips = [strip(r, '/tmp/_r.png', pad, bg) for r in rows]
    w = max(s.width for s in strips)
    h = sum(s.height for s in strips) + pad * (len(strips) - 1)
    sheet = Image.new('RGB', (w, h), bg)
    y = 0
    for s in strips:
        sheet.paste(s, (0, y))
        y += s.height + pad
    sheet.save(out)


def clip_report(pose, group_a, group_b, step=0.5, margin=0.05, ground=24.0):
    world = {n: pv['world_transform'](pose.parts, n, pose.p) for n in pose.parts}
    inv = {n: np.linalg.inv(world[n]) for n in group_b}
    hits = {}
    low = -1e9
    for a in group_a:
        for cube in pose.parts[a]['cubes']:
            x, y, z, w, h, d = cube[3:9]
            xs = np.arange(x, x + w + 1e-6, min(step, w))
            ys = np.arange(y, y + h + 1e-6, min(step, h))
            zs = np.arange(z, z + d + 1e-6, min(step, d))
            pts = np.array([[i, j, k, 1.0] for i in xs for j in ys for k in zs])
            wp = pts @ world[a].T
            low = max(low, wp[:, 1].max())
            for b in group_b:
                lp = wp @ inv[b].T
                for cb in pose.parts[b]['cubes']:
                    bx, by, bz, bw, bh, bd = cb[3:9]
                    inside = ((lp[:, 0] > bx + margin) & (lp[:, 0] < bx + bw - margin) & (lp[:, 1] > by + margin) & (lp[:, 1] < by + bh - margin)
                              & (lp[:, 2] > bz + margin) & (lp[:, 2] < bz + bd - margin))
                    if inside.any():
                        depth = np.minimum.reduce([lp[inside, 0] - bx, bx + bw - lp[inside, 0], lp[inside, 1] - by, by + bh - lp[inside, 1],
                                                   lp[inside, 2] - bz, bz + bd - lp[inside, 2]]).max()
                        key = (a, b)
                        hits[key] = max(hits.get(key, 0.0), float(depth))
    return hits, low - ground


class Gait:
    def __init__(self, limb_swing, amount, age, cadence, seed=0.0):
        self.step = seed + limb_swing / 1.4 * cadence
        self.speed = min(amount, 1.0)
        self.breath = seed + age / 80.0 * math.tau

    def legs(self, m, right, left):
        s, sp = self.step, self.speed
        lift = min(sp * 1.5, 1.0)
        clamp = lambda v, a, b: max(a, min(b, v))
        m.add(right, xr=math.sin(s) * (1 / 6 + sp / 1.5) + clamp(-math.cos(math.pi / 6 + s) / 3 * lift, 0, math.pi / 6) + 0.12 * sp, yr=0.087,
              y=clamp(math.sin(math.pi / 2 + s) * 4 * sp, -4, 0) * 0.5, z=clamp(math.sin(math.pi / 2 + s) * 6 * lift + 3 * sp, -6, 1) * 0.4)
        m.add(left, xr=-math.sin(s) * (1 / 6 + sp / 1.5) + clamp(math.cos(math.pi / 6 + s) / 3 * lift, 0, math.pi / 6) + 0.12 * sp, yr=-0.087,
              y=clamp(-math.sin(math.pi / 2 + s) * 4 * sp, -4, 0) * 0.5, z=clamp(math.sin(-math.pi / 2 + s) * 6 * lift + 3 * sp, -6, 1) * 0.4)
