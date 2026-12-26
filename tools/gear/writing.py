import math
import os

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'res/assets/deadmeridian/textures/block/writing')
W, H = 512, 256

C_CURVE = [(0.6, 0.15), (0.45, 0.0), (0.15, 0.05), (0.0, 0.4), (0.05, 0.8), (0.3, 1.0), (0.6, 0.88)]
P_BOWL = [(0, 1), (0, 0), (0.45, 0.05), (0.58, 0.25), (0.45, 0.48), (0, 0.5)]
S_CURVE = [(0.58, 0.12), (0.35, 0.0), (0.08, 0.08), (0.05, 0.35), (0.5, 0.55), (0.6, 0.8), (0.35, 1.0), (0.0, 0.9)]
CEDILLA = [(0.3, 1.0), (0.36, 1.14), (0.24, 1.24)]
GLYPHS = {
    'A': (0.7, [[(0, 1), (0.35, 0), (0.7, 1)], [(0.15, 0.6), (0.55, 0.6)]]),
    'C': (0.62, [C_CURVE]),
    'Ç': (0.62, [C_CURVE, CEDILLA]),
    'D': (0.62, [[(0, 0), (0, 1)], [(0, 0), (0.35, 0.05), (0.6, 0.35), (0.58, 0.7), (0.35, 0.95), (0, 1)]]),
    'E': (0.6, [[(0.55, 0), (0, 0), (0, 1), (0.58, 1)], [(0, 0.5), (0.45, 0.5)]]),
    'F': (0.55, [[(0.55, 0), (0, 0), (0, 1)], [(0, 0.5), (0.42, 0.5)]]),
    'H': (0.62, [[(0, 0), (0, 1)], [(0.6, 0), (0.6, 1)], [(0, 0.5), (0.6, 0.5)]]),
    'I': (0.2, [[(0.1, 0), (0.1, 1)]]),
    'İ': (0.2, [[(0.1, 0.02), (0.1, 1)], [(0.08, -0.24), (0.12, -0.16)]]),
    'K': (0.6, [[(0, 0), (0, 1)], [(0.55, 0), (0, 0.55)], [(0.15, 0.42), (0.6, 1)]]),
    'L': (0.52, [[(0, 0), (0, 1), (0.5, 1)]]),
    'M': (0.78, [[(0, 1), (0.05, 0), (0.38, 0.6), (0.7, 0), (0.75, 1)]]),
    'N': (0.62, [[(0, 1), (0, 0), (0.6, 1), (0.6, 0)]]),
    'O': (0.68, [[(0.32, 0), (0.05, 0.15), (0, 0.5), (0.1, 0.88), (0.35, 1), (0.6, 0.85), (0.66, 0.45), (0.55, 0.1), (0.3, 0.02)]]),
    'P': (0.6, [P_BOWL]),
    'R': (0.62, [P_BOWL, [(0.22, 0.5), (0.62, 1)]]),
    'S': (0.62, [S_CURVE]),
    'Ş': (0.62, [S_CURVE, CEDILLA]),
    'T': (0.7, [[(0, 0), (0.7, 0)], [(0.35, 0), (0.35, 1)]]),
    'U': (0.62, [[(0, 0), (0, 0.75), (0.3, 1), (0.6, 0.75), (0.6, 0)]]),
    'V': (0.66, [[(0, 0), (0.32, 1), (0.64, 0)]]),
    'W': (0.82, [[(0, 0), (0.18, 1), (0.4, 0.35), (0.62, 1), (0.8, 0)]]),
    'Y': (0.64, [[(0, 0), (0.32, 0.5), (0.64, 0)], [(0.32, 0.5), (0.32, 1)]]),
    'Z': (0.64, [[(0, 0), (0.6, 0), (0, 1), (0.62, 1)]]),
    '!': (0.22, [[(0.1, 0), (0.1, 0.68)], [(0.1, 0.9), (0.11, 0.97)]]),
    "'": (0.16, [[(0.08, 0), (0.06, 0.16)]]),
    ' ': (0.38, []),
}

PHRASES = {
    'help': {'en': ['HELP US!'], 'tr': ['YARDIM EDİN!']},
    'stay_away': {'en': ['STAY AWAY!'], 'tr': ['UZAK DURUN!']},
    'infected': {'en': ['INFECTED', 'INSIDE!'], 'tr': ['İÇERİDE', 'HASTALIKLI VAR!']},
    'do_not_open': {'en': ["DON'T OPEN"], 'tr': ['AÇMAYIN!']},
    'evacuated': {'en': ['EVACUATED'], 'tr': ['TAHLİYE', 'EDİLDİ']},
    'no_way_out': {'en': ['NO WAY OUT!'], 'tr': ['ÇIKIŞ YOK!']},
    'run': {'en': ['RUN!'], 'tr': ['KAÇIN!']},
    'dont_sleep': {'en': ["DON'T SLEEP"], 'tr': ['UYUMA!']},
    'still_alive': {'en': ["SHE'S STILL", 'ALIVE'], 'tr': ['O HALA', 'YAŞIYOR']},
    'it_thinks': {'en': ['IT THINKS!'], 'tr': ['ONUN', 'AKLI VAR!']},
    'it_melts': {'en': ["DON'T TOUCH", 'IT MELTS'], 'tr': ['DOKUNMAYIN', 'ERİYOR!']},
    'dead_move': {'en': ['THE DEAD', 'MOVE'], 'tr': ['CESETLER', 'KIPIRDIYOR']},
}
EXTRAS = {'help': ('hand', 'underline'), 'stay_away': ('underline',), 'infected': ('hand', 'hand2'), 'do_not_open': (),
          'evacuated': ('underline',), 'no_way_out': ('hand',), 'run': ('hand', 'hand2'),
          'dont_sleep': ('underline',), 'still_alive': ('hand',), 'it_thinks': ('underline',), 'it_melts': (), 'dead_move': ('hand', 'hand2')}
CHALK = {'en': ['STAY CALM'], 'tr': ['SAKİN OLUN']}


class Canvas:
    def __init__(self, seed):
        self.a = np.zeros((H, W))
        self.dark = np.zeros((H, W))
        self.rng = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:H, 0:W]
        self.yy, self.xx = yy, xx

    def stamp(self, x, y, r, strength=1.0, dry=0.0, dark=0.0):
        x0, x1 = int(max(0, x - r - 1)), int(min(W, x + r + 2))
        y0, y1 = int(max(0, y - r - 1)), int(min(H, y + r + 2))
        if x0 >= x1 or y0 >= y1:
            return
        xx = self.xx[y0:y1, x0:x1]
        yy = self.yy[y0:y1, x0:x1]
        d = np.hypot(xx - x, yy - y)
        disc = np.clip(r + 0.5 - d, 0, 1) * strength
        if dry > 0:
            streak = self.rng.random(disc.shape) > dry
            disc = disc * np.where(streak, 1.0, 0.25)
        self.a[y0:y1, x0:x1] = np.maximum(self.a[y0:y1, x0:x1], disc)
        self.dark[y0:y1, x0:x1] = np.maximum(self.dark[y0:y1, x0:x1], disc * dark)

    def stroke(self, pts, width, drips=True):
        rng = self.rng
        seg = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.6))
            for i in range(n):
                t = i / n
                seg.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, x1 - x0, y1 - y0))
        seg.append(pts[-1] + (seg[-1][2], seg[-1][3]))
        total = len(seg)
        wob = rng.normal(0, 1, 4)
        bristles = 7
        offsets = np.linspace(-0.8, 0.8, bristles) + rng.normal(0, 0.06, bristles)
        dry_at = rng.uniform(0.45, 0.85, bristles)
        for i, (x, y, dx, dy) in enumerate(seg):
            t = i / max(1, total - 1)
            norm = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / norm, dx / norm
            pressure = 1.05 - 0.4 * t + 0.12 * math.sin(t * 7 + wob[0])
            r = width * pressure * (0.92 + 0.12 * math.sin(i * 0.23 + wob[1]))
            core = r * 0.55
            if t < 0.8:
                self.stamp(x, y, core, 1.0, 0.0, 0.0)
            for b in range(bristles):
                if t > dry_at[b] and rng.random() < 0.85:
                    continue
                bx = x + nx * offsets[b] * r
                by = y + ny * offsets[b] * r
                self.stamp(bx, by, max(0.7, r * 0.3), 0.95, 0.0, 0.0)
            if t < 0.12:
                self.dark_core(x, y, core * 0.8, 0.45)
        if drips:
            for _ in range(rng.integers(0, 3)):
                x, y = seg[rng.integers(0, total)][:2]
                self.drip(x, y, width)

    def dark_core(self, x, y, r, amount):
        x0, x1 = int(max(0, x - r - 1)), int(min(W, x + r + 2))
        y0, y1 = int(max(0, y - r - 1)), int(min(H, y + r + 2))
        if x0 >= x1 or y0 >= y1:
            return
        d = np.hypot(self.xx[y0:y1, x0:x1] - x, self.yy[y0:y1, x0:x1] - y)
        self.dark[y0:y1, x0:x1] = np.maximum(self.dark[y0:y1, x0:x1], np.where(d < r, amount, 0.0))

    def drip(self, x, y, width, length=None):
        rng = self.rng
        length = length or rng.uniform(8, 60) * (1.0 if rng.random() < 0.7 else 1.8)
        r = width * rng.uniform(0.35, 0.6)
        steps = int(length / 0.7)
        for i in range(steps):
            t = i / max(1, steps)
            rr = r * (1 - 0.35 * t)
            self.stamp(x + math.sin(i * 0.05 + x) * 0.8, y + i * 0.7, rr, 1.0, 0.0, 0.0)
        self.stamp(x, y + steps * 0.7, r * 1.25, 1.0, 0.0, 0.0)
        self.dark_core(x, y + steps * 0.7, r * 0.9, 0.6)

    def splatter(self, cx, cy, spread, n):
        for _ in range(n):
            ang = self.rng.uniform(0, 2 * math.pi)
            d = abs(self.rng.normal(0, spread))
            self.stamp(cx + math.cos(ang) * d, cy + math.sin(ang) * d, self.rng.uniform(0.6, 2.2), 1.0, 0.0, 0.0)

    def hand(self, cx, cy, size, angle):
        rng = self.rng
        ca, sa = math.cos(angle), math.sin(angle)

        def rot(px, py):
            return cx + (px * ca - py * sa) * size, cy + (px * sa + py * ca) * size
        for py in np.linspace(-0.25, 0.35, 14):
            for px in np.linspace(-0.32, 0.32, 12):
                if (px / 0.34) ** 2 + (py / 0.38) ** 2 < 1 and rng.random() > 0.12:
                    x, y = rot(px, py)
                    self.stamp(x, y, size * 0.07, 0.95, 0.35, 0.0)
        fingers = [(-0.27, -0.3, -0.33, -0.72), (-0.09, -0.36, -0.1, -0.86), (0.09, -0.36, 0.11, -0.84), (0.25, -0.3, 0.3, -0.66), (-0.36, 0.05, -0.66, -0.18)]
        for x0, y0, x1, y1 in fingers:
            for t in np.linspace(0, 1, 18):
                x, y = rot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
                self.stamp(x, y, size * 0.065 * (1 - 0.2 * t), 0.95, 0.3, 0.0)
        for _ in range(3):
            x, y = rot(rng.uniform(-0.2, 0.2), 0.35)
            self.drip(x, y, size * 0.08, rng.uniform(15, 45))

    def image(self, seed):
        rng = np.random.default_rng(seed + 99)
        base = np.array([112.0, 10, 8])
        deep = np.array([52.0, 3, 3])
        noise = rng.random((H, W))
        tint = np.clip(self.dark * 0.9 + noise * 0.18, 0, 1)
        rgb = base * (1 - tint[..., None]) + deep * tint[..., None]
        rgb = rgb * (0.85 + 0.25 * rng.random((H, W)))[..., None]
        alpha = np.clip(self.a * 1.15, 0, 1)
        alpha = np.where(alpha > 0.1, np.clip(alpha * (0.82 + 0.18 * rng.random((H, W))), 0, 1), 0)
        out = np.concatenate([np.clip(rgb, 0, 255), (alpha * 255)[..., None]], axis=-1)
        return Image.fromarray(out.astype(np.uint8), 'RGBA')


GAP = 0.26


def layout(lines, hands):
    widths = [sum(GLYPHS[ch][0] for ch in line) + GAP * (len(line) - 1) for line in lines]
    n = len(lines)
    margin_x, margin_y = (40 + 62 * hands), 34
    hx = (W - 2 * margin_x) / max(widths)
    hy = (H - 2 * margin_y - (n - 1) * 22) / n
    h = min(hx, hy, 118)
    return h, widths


def render(key, lang, seed):
    cv = Canvas(seed)
    rng = cv.rng
    lines = PHRASES[key][lang]
    hands = 1 if EXTRAS[key] and EXTRAS[key][0] == 'hand' and len(lines) == 1 else 0
    h, widths = layout(lines, hands)
    total_h = len(lines) * h + (len(lines) - 1) * 22
    y = (H - total_h) / 2 - 8
    width = max(3.2, h * 0.075)
    for li, line in enumerate(lines):
        x = (W - widths[li] * h) / 2 + rng.normal(0, 6)
        slope = rng.normal(0, 0.035)
        for ci, ch in enumerate(line):
            gw, strokes = GLYPHS[ch]
            scale = h * rng.uniform(0.92, 1.08)
            shear = rng.normal(0.05, 0.03)
            ang = rng.normal(0, 0.06)
            ox, oy = x, y + (x - W / 2) * slope + rng.normal(0, h * 0.03)
            for st in strokes:
                pts = []
                for px, py in st:
                    qx = (px + shear * (1 - py)) * scale + rng.normal(0, h * 0.012)
                    qy = py * scale + rng.normal(0, h * 0.012)
                    rx = qx * math.cos(ang) - qy * math.sin(ang)
                    ry = qx * math.sin(ang) + qy * math.cos(ang)
                    pts.append((ox + rx, oy + ry))
                cv.stroke(pts, width * rng.uniform(0.85, 1.15))
            x += (gw + GAP) * h
        if 'underline' in EXTRAS[key] and li == len(lines) - 1:
            uy = y + h * 1.16
            x0 = (W - widths[li] * h) / 2 - 6
            x1 = x0 + widths[li] * h + 14
            pts = [(x0 + (x1 - x0) * t, uy + math.sin(t * 3.5) * 3 + t * 5) for t in np.linspace(0, 1, 12)]
            cv.stroke(pts, width * 1.25)
            for _ in range(6):
                cv.drip(rng.uniform(x0, x1), uy + 3, width)
        y += h + 22
    if 'hand' in EXTRAS[key]:
        if hands:
            cv.hand(48 + rng.uniform(0, 8), H * 0.45, 64, rng.normal(-0.2, 0.15))
        else:
            cv.hand(34, 52, 46, rng.normal(-0.3, 0.1))
    if 'hand2' in EXTRAS[key]:
        cv.hand(W - 34, H - 64, 44, rng.normal(0.3, 0.1))
    for _ in range(4):
        cv.splatter(rng.uniform(40, W - 40), rng.uniform(30, H - 30), 14, 14)
    return cv.image(seed)


def chalkboard(lang, seed):
    cv = Canvas(seed)
    rng = cv.rng
    lines = CHALK[lang]
    h, widths = layout(lines, 0)
    h *= 0.62
    y = 46
    width = 2.2
    for li, line in enumerate(lines):
        x = 60 + rng.normal(0, 4)
        for ch in line:
            gw, strokes = GLYPHS[ch]
            for st in strokes:
                pts = [(x + (px + 0.08 * (1 - py)) * h + rng.normal(0, 1.0), y + py * h + rng.normal(0, 1.0)) for px, py in st]
                cv.stroke(pts, width, drips=False)
            x += (gw + GAP) * h
        y += h + 16
    for k in range(4):
        x0 = 70 + k * 90 + rng.normal(0, 6)
        y0 = 150 + rng.normal(0, 6)
        for j in range(rng.integers(2, 5)):
            cv.stroke([(x0 + j * 9, y0), (x0 + j * 9 + 2, y0 + 30)], 1.6, drips=False)
        cv.stroke([(x0 - 4, y0 + 22), (x0 + 40, y0 + 6)], 1.6, drips=False)
    pts = [(330 + 40 * math.cos(t), 120 + 30 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)]
    cv.stroke(pts, 1.8, drips=False)
    cv.stroke([(372, 120), (440, 90), (430, 84)], 1.8, drips=False)
    cv.stroke([(440, 90), (432, 100)], 1.8, drips=False)
    rgb = np.ones((H, W, 3)) * np.array([38.0, 56, 46])
    noise = rng.random((H, W))
    smear = np.clip(np.sin(cv.xx * 0.02 + cv.yy * 0.01) * 0.5 + 0.5, 0, 1) * 0.12
    rgb = rgb * (0.9 + 0.12 * noise)[..., None] + smear[..., None] * 60
    chalk = np.clip(cv.a, 0, 1) * (0.65 + 0.35 * rng.random((H, W)))
    rgb = rgb * (1 - chalk[..., None]) + np.array([222.0, 224, 214]) * chalk[..., None]
    frame = (cv.xx < 12) | (cv.xx >= W - 12) | (cv.yy < 12) | (cv.yy >= H - 12)
    wood = np.array([116.0, 82, 50]) * (0.8 + 0.3 * rng.random((H, W)))[..., None]
    rgb = np.where(frame[..., None], wood, rgb)
    tray = (cv.yy >= H - 16) & (cv.yy < H - 6)
    rgb = np.where(tray[..., None], np.array([96.0, 68, 42]), rgb)
    out = np.concatenate([np.clip(rgb, 0, 255), np.full((H, W, 1), 255.0)], axis=-1)
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


def icon():
    cv = Canvas(5)
    cv.hand(W / 2, H / 2 + 10, 230, -0.15)
    img = cv.image(5).crop((128, 0, 384, 256)).resize((32, 32), Image.LANCZOS)
    a = np.array(img)
    a[..., 3] = np.where(a[..., 3] > 90, 255, 0)
    return Image.fromarray(a, 'RGBA')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for i, key in enumerate(PHRASES):
        for lang in ('en', 'tr'):
            render(key, lang, 100 + i * 7 + (lang == 'tr')).save(os.path.join(OUT, '%s_%s.png' % (key, lang)))
    for lang in ('en', 'tr'):
        chalkboard(lang, 400 + (lang == 'tr')).save(os.path.join(OUT, 'chalkboard_%s.png' % lang))
    item_dir = os.path.join(ROOT, 'res/assets/deadmeridian/textures/item')
    os.makedirs(item_dir, exist_ok=True)
    icon().save(os.path.join(item_dir, 'blood_writing.png'))
    sheet = Image.new('RGBA', (W * 2, H * (len(PHRASES) + 1)), (120, 116, 108, 255))
    for j, lang in enumerate(('en', 'tr')):
        sheet.alpha_composite(Image.open(os.path.join(OUT, 'chalkboard_%s.png' % lang)), (j * W, len(PHRASES) * H))
    for i, key in enumerate(PHRASES):
        for j, lang in enumerate(('en', 'tr')):
            im = Image.open(os.path.join(OUT, '%s_%s.png' % (key, lang)))
            sheet.alpha_composite(im, (j * W, i * H))
    preview = os.path.join(ROOT, 'build/preview')
    os.makedirs(preview, exist_ok=True)
    sheet.save(os.path.join(preview, 'writing.png'))
