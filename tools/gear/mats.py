import numpy as np

from core import fbm3, vnoise3, rand2


def C(rgb):
    return np.array(rgb, dtype=float)


def rgba(rgb, alpha=None):
    a = np.full(rgb.shape[:2] + (1,), 255.0) if alpha is None else alpha[..., None]
    return np.concatenate([rgb, a], axis=-1)


def solid(color, var=0.06, cell=1.5, seed=3):
    def m(f):
        n = fbm3(f.pos, cell, seed)
        return C(color) * (1 - var + 2 * var * n)[..., None]
    return m


def edge_light(rgb, f, amount):
    k = np.where(f.edge == 0, 1 + amount, 1.0)
    return rgb * k[..., None]


def steel(base=(158, 162, 168), axis=1, seed=11, wear=0.1, dark=False):
    stretch = np.array([1.0, 1.0, 1.0])
    stretch[axis] = 0.12

    def m(f):
        p = f.pos
        streak = fbm3(p * stretch, 0.6, seed)
        blot = fbm3(p, 2.5, seed + 7)
        c = C(base) * (0.84 + 0.22 * streak + 0.08 * (blot - 0.5))[..., None]
        sc = rand2(np.floor(p[..., 0] * 2.0 + p[..., 2] * 2.0).astype(int), np.floor(p[..., axis] * 0.7).astype(int), seed)
        line = (sc > 0.93) & (rand2(f.i, f.j, seed + 1) > 0.35)
        c = np.where(line[..., None], c * 1.18, c)
        grime = fbm3(p, 1.0, seed + 3)
        c = c * (1 - 0.18 * np.clip((grime - 0.6) * 3, 0, 1))[..., None]
        return edge_light(c, f, wear + (0.04 if dark else 0.1))
    return m


def painted(color, under=None, chip=0.12, seed=21, var=0.07, gloss=0.05):
    under = under or steel(seed=seed + 5)

    def m(f):
        p = f.pos
        n = fbm3(p, 1.3, seed)
        fine = fbm3(p, 0.35, seed + 2)
        c = C(color) * (1 - var + 2 * var * fine)[..., None]
        c = edge_light(c, f, gloss)
        wear = n + np.where(f.edge == 0, 0.12, 0.0)
        mask = wear > 1 - chip
        return np.where(mask[..., None], under(f)[..., :3] * 0.95, c)
    return m


def rust_over(mat, amount=0.25, seed=31, color=(122, 66, 34)):
    def m(f):
        base = np.asarray(mat(f), dtype=float)[..., :3]
        n = fbm3(f.pos, 1.1, seed)
        fine = fbm3(f.pos, 0.3, seed + 1)
        t = np.clip((n - (1 - amount)) * 4, 0, 1) * (0.6 + 0.4 * fine)
        rust = C(color) * (0.75 + 0.5 * fine)[..., None]
        return base * (1 - t[..., None]) + rust * t[..., None]
    return m


def blood_over(mat, amount=0.15, seed=41, region=None):
    def m(f):
        base = np.asarray(mat(f), dtype=float)[..., :3]
        n = fbm3(f.pos, 0.8, seed)
        drop = fbm3(f.pos, 0.25, seed + 3)
        w = np.ones(f.pos.shape[:2]) if region is None else region(f.pos)
        t = np.clip((n * w - (1 - amount)) * 5, 0, 1)
        t = np.maximum(t, ((drop > 0.82) & (n * w > 1 - amount * 2.2)).astype(float) * 0.8)
        blood = C((92, 16, 14)) * (0.7 + 0.4 * drop)[..., None]
        return base * (1 - t[..., None] * 0.85) + blood * t[..., None] * 0.85
    return m


def wood(light=(168, 120, 74), dark=(118, 78, 44), axis=1, seed=51, ring=2.2):
    def m(f):
        p = f.pos
        a = [k for k in range(3) if k != axis]
        warp = fbm3(p * np.array([1, 0.08, 1] if axis == 1 else [0.08, 1, 1]), 0.8, seed) * 3.0
        r = np.sqrt((p[..., a[0]] - 8) ** 2 + (p[..., a[1]] - 8) ** 2) * ring + warp
        g = 0.5 + 0.5 * np.sin(r * 2 * np.pi)
        g = g ** 2.2
        fine = fbm3(p * np.array([3, 0.25, 3] if axis == 1 else [0.25, 3, 3]), 0.5, seed + 4)
        c = C(light) * (1 - g)[..., None] + C(dark) * g[..., None]
        c = c * (0.9 + 0.18 * fine)[..., None]
        return edge_light(c, f, -0.06)
    return m


def tape(base=(34, 34, 36), seam=(18, 18, 20), period=1.1, axis=1, seed=61, tilt=0.45):
    def m(f):
        p = f.pos
        around = p[..., 0] + p[..., 2] if axis == 1 else p[..., 1] + p[..., 2]
        t = (p[..., axis] + around * tilt) / period
        frac = t - np.floor(t)
        fine = fbm3(p, 0.3, seed)
        c = C(base) * (0.88 + 0.2 * fine)[..., None]
        c = np.where((frac < 0.16)[..., None], C(seam) * (0.9 + 0.2 * fine)[..., None], c)
        c = np.where(((frac > 0.16) & (frac < 0.26))[..., None], c * 1.15, c)
        return c
    return m


def knurl(base=(38, 38, 40), seed=71):
    def m(f):
        fine = fbm3(f.pos, 0.4, seed)
        chk = ((f.i + f.j) % 2 == 0)
        c = C(base) * (0.9 + 0.15 * fine)[..., None]
        return np.where(chk[..., None], c * 1.22, c)
    return m


def wrap_diamond(cord=(28, 26, 30), skin=(214, 206, 188), period=1.5, seed=81):
    def m(f):
        p = f.pos
        if f.side:
            s = f.uu / max(f.lu, 1e-6)
        else:
            s = np.full(f.pos.shape[:2], 0.5)
        y = p[..., 1] / period
        d = np.abs((y - np.floor(y)) - 0.5) * 2
        t = np.abs(s * 2 - 1)
        fine = fbm3(p, 0.3, seed)
        inside = t < d - 0.3
        c = C(cord) * (0.85 + 0.3 * fine)[..., None]
        sk = C(skin) * (0.88 + 0.16 * fine)[..., None]
        c = np.where(inside[..., None], sk, c)
        ridge = (np.abs(t - d) < 0.18)
        return np.where(ridge[..., None], c * 1.35 + 10, c)
    return m


def rubber(base=(40, 40, 42), seed=91):
    def m(f):
        n = fbm3(f.pos, 0.5, seed)
        c = C(base) * (0.9 + 0.18 * n)[..., None]
        return edge_light(c, f, 0.08)
    return m


def blade(base=(172, 176, 182), edge_axis=0, edge_side=-1, bevel=0.8, seed=101, ref=None):
    body = steel(base, axis=1, seed=seed, wear=0.05)

    def m(f):
        c = body(f)[..., :3]
        if ref is None:
            lo, hi = f.box.lo[edge_axis], f.box.hi[edge_axis]
            edge_at = lo if edge_side < 0 else hi
        else:
            edge_at = ref
        d = np.abs(f.pos[..., edge_axis] - edge_at)
        t = np.clip(1 - d / bevel, 0, 1)
        scratch = vnoise3(f.pos * np.array([1, 0.2, 1]), 0.15, seed + 9)
        bright = C((214, 218, 224)) * (0.92 + 0.1 * scratch)[..., None]
        c = c * (1 - t[..., None]) + bright * t[..., None]
        line = (d < 0.18) & f.side
        return np.where(line[..., None], C((236, 238, 242)), c)
    return m


def stripes(a, b, period, axis=1, duty=0.5, seed=111):
    def m(f):
        t = f.pos[..., axis] / period
        frac = t - np.floor(t)
        fine = fbm3(f.pos, 0.4, seed)
        ca = C(a) * (0.9 + 0.15 * fine)[..., None]
        cb = C(b) * (0.9 + 0.15 * fine)[..., None]
        return np.where((frac < duty)[..., None], ca, cb)
    return m


def by_face(default, **per):
    def m(f):
        return per.get(f.name, default)(f)
    return m


def mix_y(lo_mat, hi_mat, y, soft=0.4):
    def m(f):
        a = np.asarray(lo_mat(f), dtype=float)[..., :3]
        b = np.asarray(hi_mat(f), dtype=float)[..., :3]
        t = np.clip((f.pos[..., 1] - y) / soft + 0.5, 0, 1)[..., None]
        return a * (1 - t) + b * t
    return m


def darken(mat, k):
    def m(f):
        return np.asarray(mat(f), dtype=float)[..., :3] * k
    return m


def fabric(color, var=0.07, seed=201, weave=0.05, wrinkle=0.08):
    def m(f):
        p = f.pos
        n = fbm3(p, 2.0, seed)
        w = ((f.i + f.j) % 2) * weave
        wr = fbm3(p * np.array([1.0, 0.35, 1.0]), 1.2, seed + 5)
        fold = np.clip(np.sin(p[..., 1] * 2.1 + wr * 6.0), 0, 1) ** 4
        dirt = np.clip((p[..., 1] - 14.0) / 12.0, 0, 1) * 0.12
        c = C(color) * (1 - var + 2 * var * n + w - wrinkle * (wr - 0.5) * 2 - 0.1 * fold - dirt)[..., None]
        return edge_light(c, f, -0.1)
    return m


def camo(base, cells, seed=211, base_var=0.06):
    def m(f):
        p = f.pos
        c = C(base) * np.ones(p.shape[:2] + (1,))
        for k, (col, cell, th) in enumerate(cells):
            n = fbm3(p * np.array([1.0, 0.75, 1.0]), cell, seed + 17 * k)
            c = np.where((n > th)[..., None], C(col) * np.ones_like(c), c)
        fine = fbm3(p, 0.5, seed + 99)
        w = ((f.i + f.j) % 2) * 0.04
        c = c * (1 - base_var + 2 * base_var * fine + w)[..., None]
        return edge_light(c, f, -0.1)
    return m


def decal(base, fn):
    def m(f):
        c = np.asarray(base(f), dtype=float)
        if c.shape[-1] == 3:
            c = np.concatenate([c, np.full(c.shape[:2] + (1,), 255.0)], axis=-1)
        return fn(f, c)
    return m


def paint_where(c, mask, color, k=1.0):
    col = C(color)
    if col.shape[-1] == 3:
        c[..., :3] = np.where(mask[..., None], c[..., :3] * (1 - k) + col * k, c[..., :3])
    return c


def shade_where(c, mask, k):
    c[..., :3] = np.where(mask[..., None], c[..., :3] * k, c[..., :3])
    return c


def glass(tint=(40, 70, 78), seed=221):
    def m(f):
        p = f.pos
        H, W = f.pos.shape[:2]
        t = (f.i / max(W - 1, 1) + (1 - f.j / max(H - 1, 1))) / 2
        c = C(tint) * (0.75 + 0.35 * t)[..., None]
        hl = (np.abs(f.i - f.j - 1) < 1) & (f.edge > 0)
        c = np.where(hl[..., None], c * 1.6 + 40, c)
        return c
    return m


def reflective(seed=231):
    def m(f):
        n = fbm3(f.pos, 0.3, seed)
        c = C((206, 208, 200)) * (0.85 + 0.25 * n)[..., None]
        return c
    return m
