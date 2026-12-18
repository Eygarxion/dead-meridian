import json
import numpy as np
from PIL import Image


def faces(c):
    u, v, w, h, d = c['u'], c['v'], c['w'], c['h'], c['d']
    return {
        'top': (u + d, v, w, d),
        'bottom': (u + d + w, v, w, d),
        'west': (u, v + d, d, h),
        'front': (u + d, v + d, w, h),
        'east': (u + d + w, v + d, d, h),
        'back': (u + 2 * d + w, v + d, w, h),
    }


SHADE = {'top': 1.1, 'bottom': 0.72, 'front': 1.0, 'back': 0.88, 'west': 0.93, 'east': 0.93}


def value_noise(rng, h, w, cell):
    gh, gw = h // cell + 2, w // cell + 2
    grid = rng.random((gh, gw))
    ys = np.arange(h) / cell
    xs = np.arange(w) / cell
    y0 = ys.astype(int)
    x0 = xs.astype(int)
    fy = (ys - y0)[:, None]
    fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    a = grid[y0][:, x0]
    b = grid[y0][:, x0 + 1]
    c = grid[y0 + 1][:, x0]
    e = grid[y0 + 1][:, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + e * fx * fy


def fbm(rng, h, w, cells=(6, 3, 1.5)):
    total = np.zeros((h, w))
    weight = 0.0
    for i, cell in enumerate(cells):
        amp = 0.5 ** i
        total += value_noise(rng, h, w, max(1, int(round(cell)))) * amp
        weight += amp
    return total / weight


def col(rgb):
    return np.array(rgb, dtype=float)


class Painter:
    def __init__(self, uv_path, seed):
        data = json.load(open(uv_path))
        self.w, self.h = data['width'], data['height']
        self.cubes = data['cubes']
        self.img = np.zeros((self.h, self.w, 4))
        self.glow = np.zeros((self.h, self.w, 4))
        self.rng = np.random.default_rng(seed)
        self.big = fbm(self.rng, self.h, self.w, (10, 5, 2))
        self.fine = fbm(self.rng, self.h, self.w, (3, 1.5, 1))

    def cube(self, part, index=0):
        for c in self.cubes:
            if c['part'] == part and c['index'] == index:
                return c
        raise KeyError((part, index))

    def cubes_of(self, part):
        return [c for c in self.cubes if c['part'] == part and not c.get('shared')]

    def fill(self, c, material, sides=None):
        if c.get('shared'):
            return
        for name, rect in faces(c).items():
            if sides is not None and name not in sides:
                continue
            x, y, w, h = rect
            if w <= 0 or h <= 0:
                continue
            rgb = material(self, x, y, w, h, name)
            shade = SHADE[name]
            if name in ('front', 'back', 'west', 'east') and h > 1:
                shade = shade * np.linspace(1.05, 0.84, h)[:, None]
            rgb = rgb * (shade if np.ndim(shade) == 0 else shade[..., None])
            if w > 2 and h > 2:
                edge = np.ones((h, w))
                edge[:, 0] *= 0.9
                edge[:, -1] *= 0.9
                edge[-1, :] *= 0.86
                edge[0, :] *= 1.05
                rgb = rgb * edge[..., None]
            self.img[y:y + h, x:x + w, :3] = np.clip(rgb, 0, 255)
            self.img[y:y + h, x:x + w, 3] = 255

    def fill_part(self, part, material):
        for c in self.cubes_of(part):
            self.fill(c, material)

    def rect(self, c, face):
        return faces(c)[face]

    def px(self, c, face, fx, fy, rgb, alpha=255, glow=False):
        x, y, w, h = faces(c)[face]
        if 0 <= fx < w and 0 <= fy < h:
            target = self.glow if glow else self.img
            target[y + fy, x + fx, :3] = rgb
            target[y + fy, x + fx, 3] = alpha

    def blend(self, c, face, fx, fy, rgb, t):
        x, y, w, h = faces(c)[face]
        if 0 <= fx < w and 0 <= fy < h:
            cur = self.img[y + fy, x + fx, :3]
            self.img[y + fy, x + fx, :3] = cur * (1 - t) + col(rgb) * t

    def save(self, path, glow_path=None):
        Image.fromarray(self.img.astype(np.uint8), 'RGBA').save(path)
        if glow_path:
            Image.fromarray(self.glow.astype(np.uint8), 'RGBA').save(glow_path)


def skin(base, var=34, blotch=None, blotch_amount=0.0, veins=None, sores=0.0, sore_color=(92, 30, 28), alt=None):
    base = col(base)
    alt = col(alt) if alt is not None else None

    def material(p, x, y, w, h, face):
        n = p.big[y:y + h, x:x + w]
        f = p.fine[y:y + h, x:x + w]
        tone = base[None, None, :] if alt is None else base * (1 - n[..., None]) + alt * n[..., None]
        rgb = tone + ((n - 0.5) * var * 1.6 + (f - 0.5) * var * 0.9)[..., None]
        speck = p.rng.random((h, w))
        rgb = rgb * np.where(speck < 0.08, 0.82, np.where(speck > 0.94, 1.1, 1.0))[..., None]
        if blotch is not None and blotch_amount > 0:
            m = np.clip((n - (1 - blotch_amount)) * 4, 0, 1)[..., None]
            rgb = rgb * (1 - m * 0.75) + col(blotch) * m * 0.75
        if veins is not None:
            line = np.abs(np.sin((x + np.arange(w))[None, :] * 0.9 + (y + np.arange(h))[:, None] * 0.55 + n * 9))
            m = (line < 0.09)[..., None] & (f > 0.55)[..., None]
            rgb = np.where(m, rgb * 0.55 + col(veins) * 0.45, rgb)
        if sores > 0:
            r = p.rng.random((h, w))
            m = (r < sores)
            rgb[m] = rgb[m] * 0.3 + col(sore_color) * 0.7
        return rgb

    return material


def cloth(base, var=22, stain=(70, 58, 40), stain_amount=0.25, blood=0.0, tear=0.0, under=None, stripes=None, stripe_every=3, weave=True):
    base = col(base)

    def material(p, x, y, w, h, face):
        n = p.big[y:y + h, x:x + w]
        f = p.fine[y:y + h, x:x + w]
        rgb = base[None, None, :] + ((f - 0.5) * var + (n - 0.5) * var * 0.6)[..., None]
        if weave:
            checker = ((np.arange(h)[:, None] + np.arange(w)[None, :] + x + y) % 2 == 0)
            rgb = rgb * np.where(checker, 1.03, 0.97)[..., None]
        if stripes is not None:
            s = ((np.arange(h)[:, None] + y) % stripe_every == 0)
            rgb = np.where(s[..., None], rgb * 0.4 + col(stripes) * 0.6, rgb)
        if stain_amount > 0:
            m = np.clip((n - (1 - stain_amount)) * 3, 0, 1)[..., None]
            rgb = rgb * (1 - m * 0.6) + col(stain) * m * 0.6
        if blood > 0:
            m = np.clip((p.fine[y:y + h, x:x + w] * 0.6 + n * 0.4 - (1 - blood)) * 5, 0, 1)[..., None]
            rgb = rgb * (1 - m * 0.85) + col((96, 18, 16)) * m * 0.85
        if tear > 0 and under is not None:
            m = (f > 1 - tear) & (n > 0.45)
            u = under(p, x, y, w, h, face)
            rgb[m] = u[m] * 0.85
        return rgb

    return material


def flat(base, var=18):
    base = col(base)

    def material(p, x, y, w, h, face):
        f = p.fine[y:y + h, x:x + w]
        return base[None, None, :] + ((f - 0.5) * var)[..., None]

    return material


def flesh(base=(132, 38, 34), var=40):
    base = col(base)

    def material(p, x, y, w, h, face):
        n = p.big[y:y + h, x:x + w]
        f = p.fine[y:y + h, x:x + w]
        rgb = base[None, None, :] + ((f - 0.5) * var + (n - 0.5) * var)[..., None]
        streak = ((np.arange(w)[None, :] + x) % 3 == 0) & (f > 0.5)
        rgb = np.where(streak[..., None], rgb * 0.7 + col((200, 120, 110)) * 0.3, rgb)
        return rgb

    return material


def bone(base=(214, 204, 176), var=20):
    base = col(base)

    def material(p, x, y, w, h, face):
        f = p.fine[y:y + h, x:x + w]
        rgb = base[None, None, :] + ((f - 0.5) * var)[..., None]
        crack = (p.rng.random((h, w)) < 0.06)
        rgb[crack] = rgb[crack] * 0.6
        return rgb

    return material


def hair(base, var=26):
    base = col(base)

    def material(p, x, y, w, h, face):
        f = p.fine[y:y + h, x:x + w]
        strands = ((np.arange(w)[None, :] + x + (np.arange(h)[:, None] // 2)) % 2 == 0)
        rgb = base[None, None, :] + ((f - 0.5) * var)[..., None]
        return rgb * np.where(strands, 1.08, 0.88)[..., None]

    return material


def mix(top_material, bottom_material, split):
    def material(p, x, y, w, h, face):
        a = top_material(p, x, y, w, h, face)
        b = bottom_material(p, x, y, w, h, face)
        if face in ('top',):
            return a
        if face in ('bottom',):
            return b
        rows = np.arange(h)[:, None, None]
        edge = split + (p.fine[y:y + h, x:x + w][..., None] - 0.5) * 2.0
        return np.where(rows < edge, a, b)

    return material


def drip(p, c, face, fx, fy, length, rgb=(98, 16, 14)):
    for i in range(length):
        p.blend(c, face, fx, fy + i, rgb, 0.85 - i * 0.12)


def zombie_face(p, c, eyes=(255, 214, 90), eye_glow=True, eye_row=None, eye_gap=2, mouth_row=None, mouth_w=4,
                socket=(26, 20, 18), mouth=(28, 10, 10), teeth=(210, 200, 160), blood=True, face='front'):
    x, y, w, h = faces(c)[face]
    er = eye_row if eye_row is not None else int(h * 0.4)
    cx = w // 2
    left = cx - eye_gap // 2 - 2
    right = cx + (eye_gap + 1) // 2
    for ex in (left, right):
        p.px(c, face, ex, er, socket)
        p.px(c, face, ex + 1, er, socket)
        p.px(c, face, ex, er + 1, tuple(int(v * 0.8) for v in socket))
        p.blend(c, face, ex, er - 1, (40, 34, 30), 0.45)
        p.blend(c, face, ex + 1, er - 1, (40, 34, 30), 0.45)
        if eyes is not None:
            p.px(c, face, ex + 1, er, eyes)
            if eye_glow:
                p.px(c, face, ex + 1, er, eyes, glow=True)
    p.px(c, face, cx - 1, er + 2, tuple(int(v * 0.5) for v in p.img[y + min(er + 2, h - 1), x + cx - 1, :3]))
    mr = mouth_row if mouth_row is not None else int(h * 0.78)
    for i in range(mouth_w):
        mx = cx - mouth_w // 2 + i
        p.px(c, face, mx, mr, mouth)
        if i % 2 == 0:
            p.px(c, face, mx, mr - 1 if mr > 0 else mr, teeth)
    if blood:
        drip(p, c, face, cx - mouth_w // 2, mr + 1, 3)
        drip(p, c, face, cx + 1, mr + 1, 2)


def boil(p, c, faces_to=('front', 'west', 'east', 'top'), rim=(120, 60, 62), body=(186, 182, 88), core=(236, 244, 140)):
    for face in faces_to:
        x, y, w, h = faces(c)[face]
        for fy in range(h):
            for fx in range(w):
                edge = fx in (0, w - 1) or fy in (0, h - 1)
                if w > 2 and h > 2 and edge:
                    p.px(c, face, fx, fy, rim)
                else:
                    p.px(c, face, fx, fy, body)
        cx, cy = w // 2, h // 2
        p.px(c, face, cx, cy, core)
        p.px(c, face, cx, cy, core, alpha=170, glow=True)


def sunken_eyes(p, c, row, gap=2, pupil=(230, 220, 120), glow=True, face='front', socket=(22, 18, 16)):
    x, y, w, h = faces(c)[face]
    cx = w // 2
    for ex in (cx - gap // 2 - 2, cx + (gap + 1) // 2):
        for dx in (0, 1):
            p.px(c, face, ex + dx, row, socket)
            p.blend(c, face, ex + dx, row - 1, (30, 26, 24), 0.55)
            p.blend(c, face, ex + dx, row + 1, (40, 30, 34), 0.5)
        if pupil is not None:
            px = ex + (1 if ex < cx else 0)
            p.px(c, face, px, row, pupil)
            if glow:
                p.px(c, face, px, row, pupil, alpha=220, glow=True)


def gash(p, c, face, fx, fy, length, horizontal=True, rgb=(80, 14, 14)):
    for i in range(length):
        gx, gy = (fx + i, fy) if horizontal else (fx, fy + i)
        p.px(c, face, gx, gy, rgb)
        if horizontal:
            p.blend(c, face, gx, gy + 1, (150, 60, 56), 0.5)
        else:
            p.blend(c, face, gx + 1, gy, (150, 60, 56), 0.5)
