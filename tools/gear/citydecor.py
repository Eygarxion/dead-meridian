import numpy as np
from PIL import Image, ImageDraw, ImageFont

import mats as M
from cells import CITY, SIGNS, BANNERS, POSTERS
from core import Box, fbm3, rand2

C = M.C
FONT_DIR = '/usr/share/fonts/truetype/dejavu/'


def font(size, bold=True, condensed=False):
    name = 'DejaVuSans' + ('Condensed' if condensed else '') + ('-Bold' if bold else '') + '.ttf'
    return ImageFont.truetype(FONT_DIR + name, size)


def with_density(box, density):
    box.density = density
    return box


def sampler(img, base=None, face='north'):
    arr = np.asarray(img.convert('RGBA'), dtype=float)
    H, W = arr.shape[:2]

    def m(f):
        if f.name != face:
            return base(f) if base else np.full(f.pos.shape[:2] + (3,), 70.0)
        u = f.uu / max(f.lu, 1e-6)
        v = f.vv / max(f.lv, 1e-6)
        xi = np.clip((u * W).astype(int), 0, W - 1)
        yi = np.clip((v * H).astype(int), 0, H - 1)
        px = arr[yi, xi].copy()
        grime = fbm3(f.pos, 1.4, 1777)
        px[..., :3] *= (0.78 + 0.3 * grime)[..., None]
        if base is not None:
            under = np.asarray(base(f), dtype=float)[..., :3]
            a = px[..., 3:4] / 255.0
            px[..., :3] = px[..., :3] * a + under * (1 - a)
            px[..., 3] = 255
        return px
    return m


def weather(img, seed, rust=0.0, tear=0.0, fade=0.25):
    arr = np.asarray(img.convert('RGBA'), dtype=float)
    H, W = arr.shape[:2]
    jj, ii = np.mgrid[0:H, 0:W]
    pos = np.stack([ii * 0.5, jj * 0.5, np.zeros_like(ii, dtype=float)], axis=-1)
    n = fbm3(pos, 3.0, seed)
    arr[..., :3] = arr[..., :3] * (1 - fade) + arr[..., :3].mean(axis=-1, keepdims=True) * fade
    arr[..., :3] *= (0.85 + 0.25 * n)[..., None]
    if rust:
        stain = fbm3(pos, 1.2, seed + 5) > 1 - rust
        arr[..., :3] = np.where(stain[..., None], arr[..., :3] * 0.6 + np.array([110, 62, 30]) * 0.4, arr[..., :3])
    if tear:
        cut = (fbm3(pos, 2.0, seed + 9) * 0.5 + (jj / H)) > 1.25 - tear
        arr[..., 3] = np.where(cut, 0, arr[..., 3])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')


def fitted(d, text, px, width, condensed):
    while px > 6:
        fnt = font(px, condensed=condensed)
        bbox = d.textbbox((0, 0), text, font=fnt)
        if bbox[2] - bbox[0] <= width:
            return fnt, bbox
        px -= 1
    return fnt, bbox


def text_panel(size, bg, lines, fg=(245, 245, 240), border=None, pad=8):
    W, H = size
    img = Image.new('RGBA', size, bg + (255,))
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle([1, 1, W - 2, H - 2], outline=border + (255,), width=max(2, H // 14))
    total = sum(line[1] for line in lines) + 3 * (len(lines) - 1)
    y = (H - total) // 2
    for text, px, *style in lines:
        fnt, bbox = fitted(d, text, px, W - 2 * pad, bool(style and style[0] == 'narrow'))
        color = style[1] if len(style) > 1 else fg
        d.text(((W - (bbox[2] - bbox[0])) // 2 - bbox[0], y + (px - (bbox[3] - bbox[1])) // 2 - bbox[1]), text, font=fnt, fill=color + (255,))
        y += px + 3
    return img


def metal(color, seed, chip=0.14):
    return M.rust_over(M.painted(color, chip=chip, seed=seed), 0.15, seed=seed + 1)


def street_lamp():
    pole = metal((52, 58, 56), 4101)
    head = metal((70, 74, 72), 4102)
    lens = M.solid((196, 196, 180), 0.08, seed=4103)
    b = [Box((20, 0, 20), (28, 1.5, 28), pole), Box((21.5, 1.5, 21.5), (26.5, 4, 26.5), pole)]
    b.append(Box((22.8, 4, 22.8), (25.2, 76, 25.2), pole))
    b.append(Box((23, 72, 9), (25, 74, 23), pole))
    b.append(Box((23.3, 69, 21), (24.7, 72, 22.5), pole))
    b.append(Box((19, 69, 3), (29, 73, 13), head))
    b.append(Box((20, 68.5, 4), (28, 69, 12), lens))
    return b


def traffic_light():
    pole = metal((60, 62, 60), 4111)
    housing = M.solid((28, 30, 28), 0.06, seed=4112)

    def lenses(f, c):
        if f.name not in ('east', 'west'):
            return c
        u, v = f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)
        for k, col in enumerate(((150, 30, 26), (110, 90, 24), (30, 70, 40))):
            m = (u - 0.5) ** 2 * 0.73 + (v - 0.18 - k * 0.32) ** 2 * 4.9 < 0.06
            c = M.paint_where(c, m, col)
        return c
    b = [Box((20.5, 0, 36.5), (27.5, 2, 43.5), pole), Box((23, 2, 39), (25, 62, 41), pole)]
    b.append(Box((23, 60, 5), (25, 62, 39), pole))
    b.append(Box((20.5, 41, 3), (27.5, 59, 10), M.decal(housing, lenses)))
    b.append(Box((23.4, 59, 6), (24.6, 60, 7), pole))
    for y in (46.8, 52.6, 58.4):
        b.append(Box((27.5, y - 0.5, 4), (29.2, y, 9), housing))
        b.append(Box((18.8, y - 0.5, 4), (20.5, y, 9), housing))
    return b


def fire_hydrant():
    red = metal((168, 34, 28), 4121, chip=0.2)
    cap = metal((150, 150, 140), 4122)
    return [Box((5, 0, 5), (11, 1, 11), red), Box((6, 1, 6), (10, 10, 10), red), Box((6.5, 10, 6.5), (9.5, 11.5, 9.5), red),
            Box((7.3, 11.5, 7.3), (8.7, 12.5, 8.7), cap), Box((4, 5.5, 7), (6, 7.5, 9), cap), Box((10, 5.5, 7), (12, 7.5, 9), cap),
            Box((7, 4.5, 4.4), (9, 7.5, 6), cap), Box((5.6, 8.5, 5.6), (10.4, 9.2, 10.4), red)]


def trash_bin():
    body = metal((44, 70, 52), 4131)

    def slats(f, c):
        if f.side:
            c = M.shade_where(c, (np.floor(f.pos[..., 1] * 0.6) % 2 == 0), 0.82)
        return c
    return [Box((4, 0, 4), (12, 13, 12), M.decal(body, slats)), Box((3.5, 13, 3.5), (12.5, 14.5, 12.5), body),
            Box((6.5, 14.5, 6.5), (9.5, 15.2, 9.5), body)]


def newspaper_box():
    body = metal((36, 78, 140), 4141)
    window = M.glass((90, 110, 120))
    stand = metal((40, 40, 42), 4142)
    return [Box((4, 0, 6), (5, 4, 7), stand), Box((11, 0, 6), (12, 4, 7), stand), Box((4, 0, 10), (5, 4, 11), stand), Box((11, 0, 10), (12, 4, 11), stand),
            Box((3.5, 4, 5), (12.5, 15, 12), body), Box((5, 9, 4.6), (11, 13.5, 5), window), Box((5, 6, 4.6), (11, 7, 5), stand)]


def bus_stop():
    frame = metal((60, 64, 66), 4151)
    roof = metal((76, 80, 82), 4152)
    pane = M.glass((70, 100, 104))
    bench = metal((96, 100, 104), 4153)
    poster = weather(text_panel((96, 140), (20, 24, 30), [('SAFE', 22), ('ZONE', 22), ('STADIUM', 14, 'narrow'), ('NEXT EXIT', 12, 'narrow')],
                                fg=(230, 214, 120)), 4154, tear=0.1)
    b = []
    for x in (1, 46):
        for z in (17, 46):
            b.append(Box((x, 0, z), (x + 1.5, 38, z + 1.5), frame))
    b.append(Box((0, 38, 16), (48, 40, 48), roof))
    b.append(Box((2.5, 6, 45.5), (45.5, 36, 46), pane))
    b.append(Box((1.2, 6, 19), (1.7, 36, 45.5), pane))
    b.append(with_density(Box((46.3, 4, 19), (46.8, 36, 45.5), sampler(poster, base=frame, face='west')), 3))
    b.append(Box((6, 8, 39), (42, 9.5, 44), bench))
    for x in (7, 40):
        b.append(Box((x, 0, 40), (x + 1, 8, 43), frame))
    return b


def stop_sign():
    post = metal((150, 152, 150), 4161)
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = 31
    pts = [(32 + r * np.cos(np.pi / 8 + k * np.pi / 4), 32 + r * np.sin(np.pi / 8 + k * np.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=(176, 28, 26, 255), outline=(235, 235, 230, 255))
    d.polygon([(32 + 27 * np.cos(np.pi / 8 + k * np.pi / 4), 32 + 27 * np.sin(np.pi / 8 + k * np.pi / 4)) for k in range(8)], outline=(235, 235, 230, 255))
    fnt = font(17)
    bb = d.textbbox((0, 0), 'STOP', font=fnt)
    d.text((32 - (bb[2] - bb[0]) // 2 - bb[0], 32 - (bb[3] - bb[1]) // 2 - bb[1]), 'STOP', font=fnt, fill=(240, 240, 236, 255))
    sign = weather(img, 4162, rust=0.08)
    back = M.solid((150, 150, 146), 0.05, seed=4163)
    return [Box((22.8, 0, 23.4), (25.2, 30, 24.6), post),
            with_density(Box((16.6, 16.6, 22.2), (31.4, 31.4, 22.8), sampler(sign, base=back)), 4)]


def wall_sign(text, bg, fg=(240, 236, 226), sub=None, seed=1, icon=None):
    lines = [(text, 32)] if sub is None else [(text, 25), (sub, 11, 'narrow')]
    img = text_panel((192, 48), bg, lines, fg=fg, border=tuple(int(c * 0.6) for c in bg), pad=34 if icon else 10)
    if icon == 'cross':
        d = ImageDraw.Draw(img)
        for x0 in (8, 162):
            d.rectangle([x0 + 8, 10, x0 + 14, 38], fill=(240, 240, 240, 255))
            d.rectangle([x0, 21, x0 + 22, 27], fill=(240, 240, 240, 255))
    img = weather(img, seed, rust=0.12)
    frame = metal(tuple(int(c * 0.5) for c in bg), seed + 3)
    return [with_density(Box((0.5, 2, 30.5), (47.5, 14, 31.8), sampler(img, base=frame), skip=('south',)), 4),
            Box((6, 6, 31.8), (8, 10, 32), frame), Box((40, 6, 31.8), (42, 10, 32), frame)]


def road_sign_downtown():
    img = Image.new('RGBA', (192, 112), (24, 98, 56, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, 188, 108], outline=(236, 236, 230, 255), width=4)
    fnt = font(30)
    bb = d.textbbox((0, 0), 'Downtown', font=fnt)
    d.text((96 - (bb[2] - bb[0]) // 2 - bb[0], 18 - bb[1]), 'Downtown', font=fnt, fill=(240, 240, 236, 255))
    fnt2 = font(22)
    bb = d.textbbox((0, 0), '1 km', font=fnt2)
    d.text((70 - bb[0], 66 - bb[1]), '1 km', font=fnt2, fill=(240, 240, 236, 255))
    d.polygon([(140, 92), (140, 74), (132, 74), (146, 58), (160, 74), (152, 74), (152, 92)], fill=(240, 240, 236, 255))
    img = weather(img, 4171, rust=0.1)
    back = metal((70, 72, 70), 4172)
    return [with_density(Box((0.5, 2, 30.5), (47.5, 30, 31.6), sampler(img, base=back), skip=('south',)), 4), Box((10, 20, 31.6), (12, 28, 32), back),
            Box((36, 20, 31.6), (38, 28, 32), back)]


def biohazard(d, cx, cy, s, ink, bg):
    for k in range(3):
        a = k * 2 * np.pi / 3 - np.pi / 2
        ox, oy = cx + 0.5 * s * np.cos(a), cy + 0.5 * s * np.sin(a)
        d.ellipse([ox - 0.58 * s, oy - 0.58 * s, ox + 0.58 * s, oy + 0.58 * s], fill=ink)
    d.ellipse([cx - 0.82 * s, cy - 0.82 * s, cx + 0.82 * s, cy + 0.82 * s], outline=ink, width=max(2, int(s * 0.12)))
    for k in range(3):
        a = k * 2 * np.pi / 3 - np.pi / 2
        ix, iy = cx + 0.68 * s * np.cos(a), cy + 0.68 * s * np.sin(a)
        d.ellipse([ix - 0.42 * s, iy - 0.42 * s, ix + 0.42 * s, iy + 0.42 * s], fill=bg)
        gx, gy = cx + 0.22 * s * np.cos(a + np.pi), cy + 0.22 * s * np.sin(a + np.pi)
        d.line([(cx, cy), (gx * 2 - cx, gy * 2 - cy)], fill=bg, width=max(1, int(s * 0.08)))
    d.ellipse([cx - 0.2 * s, cy - 0.2 * s, cx + 0.2 * s, cy + 0.2 * s], fill=bg)


def banner(kind, seed):
    if kind == 'biohazard':
        red = (150, 26, 24, 255)
        img = Image.new('RGBA', (96, 160), red)
        d = ImageDraw.Draw(img)
        biohazard(d, 48, 56, 30, (20, 16, 16, 255), red)
        for text, y in (('STAY', 100), ('ALIVE', 124)):
            fnt, bb = fitted(d, text, 22, 84, False)
            d.text((48 - (bb[2] - bb[0]) // 2 - bb[0], y - bb[1]), text, font=fnt, fill=(232, 226, 210, 255))
    else:
        img = Image.new('RGBA', (96, 160), (214, 176, 32, 255))
        d = ImageDraw.Draw(img)
        for k in range(-8, 12):
            d.polygon([(k * 16, 0), (k * 16 + 8, 0), (k * 16 + 28, 20), (k * 16 + 20, 20)], fill=(24, 22, 20, 255))
            d.polygon([(k * 16, 140), (k * 16 + 8, 140), (k * 16 + 28, 160), (k * 16 + 20, 160)], fill=(24, 22, 20, 255))
        for text, y, px in (('QUARAN-', 34, 18), ('TINE', 56, 18), ('ZONE', 78, 18), ('KEEP OUT', 108, 13)):
            fnt, bb = fitted(d, text, px, 84, px < 15)
            d.text((48 - (bb[2] - bb[0]) // 2 - bb[0], y - bb[1]), text, font=fnt, fill=(24, 22, 20, 255))
    img = weather(img, seed, tear=0.06, fade=0.2)
    rod = metal((60, 60, 58), seed + 2)
    cloth = sampler(img)
    return [with_density(Box((1, 1, 30.8), (47, 77, 31.2), cloth, skip=('south',)), 2), Box((0, 77, 30.4), (48, 78.5, 31.6), rod),
            Box((2, 76, 31.4), (4, 79, 32), rod), Box((44, 76, 31.4), (46, 79, 32), rod)]


def poster(kind, seed):
    W, H = 320, 192
    if kind == 'helcar':
        img = Image.new('RGBA', (W, H), (16, 18, 24, 255))
        d = ImageDraw.Draw(img)
        for k in range(40):
            d.line([(0, H - k * 5), (W, H - k * 5 - 60)], fill=(30 + k, 20 + k // 2, 40 + k, 255), width=3)
        for text, y, px, color in (('HELCAR', 40, 72, (236, 186, 64)), ('WE NEVER SURRENDER', 132, 20, (230, 226, 214))):
            fnt, bb = fitted(d, text, px, W - 40, px < 30)
            d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y - bb[1]), text, font=fnt, fill=color + (255,))
    elif kind == 'evacuate':
        img = text_panel((W, H), (196, 34, 30), [('EVACUATE', 54), ('FOLLOW ROUTE 9 NORTH', 22, 'narrow'), ('TUNE IN 99.1 FM FOR UPDATES', 16, 'narrow')],
                         fg=(246, 240, 226), border=(246, 240, 226), pad=22)
    elif kind == 'cola':
        img = Image.new('RGBA', (W, H), (226, 38, 42, 255))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([226, 30, 290, 168], radius=12, fill=(206, 208, 212, 255))
        d.rectangle([226, 62, 290, 140], fill=(186, 24, 30, 255))
        d.arc([210, 70, 306, 130], 200, 340, fill=(250, 248, 240, 255), width=5)
        d.rectangle([236, 24, 280, 32], fill=(150, 152, 156, 255))
        for text, y, px, color in (('ZESTA', 34, 60, (250, 248, 240)), ('ICE COLD. ALWAYS.', 112, 24, (250, 220, 120))):
            fnt, bb = fitted(d, text, px, 190, px < 30)
            d.text((20 - bb[0], y - bb[1]), text, font=fnt, fill=color + (255,))
    else:
        img = text_panel((W, H), (34, 70, 120), [('SAFE HOME', 50), ('INSURANCE', 30), ("YOU'RE COVERED. WHATEVER HAPPENS.", 15, 'narrow')],
                         fg=(240, 240, 236), pad=18)
    img = weather(img, seed, rust=0.08, tear=0.12, fade=0.3)
    back = M.wood((120, 96, 70), (90, 70, 50), axis=0, seed=seed + 3)
    return [with_density(Box((0.5, 0.5, 31), (79.5, 47.5, 31.6), sampler(img, base=back), skip=('south',)), 3)]


def ac_unit():
    body = metal((178, 180, 172), 4181)
    guard = M.solid((44, 46, 46), 0.08, seed=4183)

    def louvers(f, c):
        if f.side and f.name != 'south':
            c = M.shade_where(c, (np.floor(f.pos[..., 1] * 1.4) % 2 == 0) & (f.edge > 0), 0.62)
        return c

    def fan(f, c):
        if f.name == 'up':
            u, v = f.uu / max(f.lu, 1e-6) - 0.5, f.vv / max(f.lv, 1e-6) - 0.5
            r = np.sqrt(u * u + v * v)
            blade = np.sin(np.arctan2(v, u) * 3) > 0.35
            c = M.paint_where(c, (r < 0.46) & blade & (r > 0.08), (96, 98, 96), 0.7)
            c = M.paint_where(c, (np.floor(r * 22) % 2 == 0) & (r < 0.48), (20, 20, 20), 0.6)
            c = M.paint_where(c, r < 0.08, (120, 120, 116))
        return c
    rail = metal((70, 70, 66), 4182)
    pipe = M.steel((170, 120, 80), seed=4184)
    return [Box((1, 0, 3), (15, 1, 5), rail), Box((1, 0, 11), (15, 1, 13), rail), Box((1, 1, 2), (15, 11, 14), M.decal(body, louvers)),
            Box((2.5, 11, 3.5), (13.5, 11.8, 12.5), M.decal(guard, fan)), Box((15, 3, 6), (16, 4.5, 7.5), pipe), Box((15, 6, 6), (16, 7, 7), pipe)]


PRODUCTS = np.array([(196, 40, 36), (230, 190, 60), (40, 80, 160), (236, 232, 220), (60, 140, 70), (220, 110, 40), (120, 60, 140), (200, 200, 210)])


def products(f, c, rows, cols, seed, fill=0.6, back=(20, 22, 24)):
    u, v = f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)
    row = np.minimum((v * rows).astype(int), rows - 1)
    col = np.minimum((u * cols).astype(int), cols - 1)
    pick = rand2(col, row, seed)
    color = PRODUCTS[(pick * len(PRODUCTS)).astype(int) % len(PRODUCTS)]
    height = 0.55 + 0.4 * rand2(col, row + 31, seed + 1)
    cu, cv = (u * cols) % 1, (v * rows) % 1
    item = (cu > 0.14) & (cu < 0.86) & (cv > 1 - height) & (rand2(col, row + 77, seed + 2) < fill)
    label = item & (np.abs(cv - (1 - height / 2)) < 0.12)
    out = np.where(item[..., None], color * (0.8 + 0.25 * (1 - cu))[..., None], C(back))
    out = np.where(label[..., None], out * 0.6 + 90, out)
    c[..., :3] = out
    return c


def vending_machine():
    body = metal((172, 34, 30), 4191)

    def window(f, c):
        if f.name == 'north':
            c = products(f, c, 4, 5, 4192, fill=0.7, back=(26, 30, 34))
            u, v = f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)
            c = M.shade_where(c, (v * 4) % 1 > 0.9, 0.45)
            sheen = np.abs(u - v * 0.6 - 0.2) < 0.05
            c[..., :3] = np.where(sheen[..., None], c[..., :3] * 0.6 + 100, c[..., :3])
        return c

    def keypad(f, c):
        if f.name == 'north':
            u, v = f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)
            keys = ((u * 3) % 1 > 0.25) & ((v * 6) % 1 > 0.3) & (v > 0.35)
            c = M.paint_where(c, keys, (150, 150, 146))
            c = M.paint_where(c, v < 0.25, (40, 120, 60))
        return c
    dark = M.solid((24, 24, 26), 0.05, seed=4195)
    return [Box((1, 0, 3), (15, 31, 16), body), Box((2, 11, 2.6), (11, 29, 3), M.decal(dark, window)),
            Box((11.5, 18, 2.6), (14, 26, 3), M.decal(M.solid((34, 34, 36), 0.05, seed=4194), keypad)), Box((2, 3, 2.4), (14, 6, 3), dark)]


def mesh(color, seed, period=3):
    wire = M.steel(color, seed=seed)

    def m(f):
        c = np.asarray(wire(f), dtype=float)[..., :3]
        H, W = c.shape[:2]
        open_ = (f.i % period != 0) & (f.j % period != 0) & (f.edge > 0)
        alpha = np.where(open_, 0.0, 255.0)
        return np.concatenate([c, alpha[..., None]], axis=-1)
    return m


def shopping_cart():
    wire = M.steel((176, 180, 184), seed=4201)
    net = mesh((176, 180, 184), 4203)
    red = metal((170, 30, 28), 4202)
    b = [Box((2, 4, 2), (14, 4.6, 14), wire)]
    b += [Box((2, 4.6, 2), (2.4, 11, 14), net), Box((13.6, 4.6, 2), (14, 11, 14), net), Box((2.4, 4.6, 2), (13.6, 11, 2.4), net),
          Box((2.4, 4.6, 13.6), (13.6, 11, 14), net)]
    b.append(Box((2, 11, 14), (14, 12, 15), red))
    for x in (2.5, 12.5):
        for z in (3, 12.5):
            b.append(Box((x, 0, z), (x + 1, 1.5, z + 1), M.rubber()))
            b.append(Box((x + 0.3, 1.5, z + 0.3), (x + 0.7, 4, z + 0.7), wire))
    return b


def dumpster():
    green = metal((40, 84, 52), 4211, chip=0.2)
    lid = metal((34, 36, 34), 4212)
    wheel = M.rubber()
    b = [Box((17, 1.5, 18), (47, 14, 31), green), Box((16.5, 14, 17.5), (31.8, 15.4, 31.5), lid),
         Box((32.2, 14, 17.5), (47.5, 15.4, 31.5), lid), Box((16, 9, 22), (17, 11, 27), lid), Box((47, 9, 22), (48, 11, 27), lid)]
    for x in (18, 44):
        for z in (19, 28):
            b.append(Box((x, 0, z), (x + 2, 1.5, z + 2), wheel))
    return b


def mailbox():
    post = M.wood((116, 84, 52), (84, 58, 34), axis=1, seed=4221)
    box = metal((46, 60, 120), 4222)
    flag = metal((180, 30, 26), 4223)
    return [Box((7, 0, 7), (9, 11, 9), post), Box((5, 11, 3), (11, 16, 13), box), Box((11, 13, 9), (11.6, 17, 10), flag)]


def store_shelf():
    frame = M.steel((150, 154, 158), seed=4231)
    back = M.solid((90, 94, 98), 0.05, seed=4233)
    b = [Box((1, 0, 13), (15, 31, 15), back), Box((1, 0, 4), (1.8, 31, 13), frame), Box((14.2, 0, 4), (15, 31, 13), frame)]
    for k, y in enumerate((0.5, 8, 15.5, 23)):
        b.append(Box((1.8, y, 4), (14.2, y + 0.8, 13), frame))
        goods = M.decal(back, lambda f, c, sd=4234 + k: products(f, c, 1, 5, sd, fill=0.55, back=(52, 56, 60)))
        b.append(Box((1.8, y + 0.8, 8), (14.2, y + 7.2, 13), goods))
    b.append(Box((1.8, 30.2, 4), (14.2, 31, 13), frame))
    return b


def filing_cabinet():
    body = metal((120, 124, 120), 4241)

    def drawers(f, c):
        if f.name == 'north':
            y = f.pos[..., 1]
            c = M.shade_where(c, (y % 4.7) < 0.4, 0.5)
            u = f.uu / max(f.lu, 1e-6)
            c = M.shade_where(c, (np.abs(u - 0.5) < 0.12) & ((y % 4.7) > 3.4) & ((y % 4.7) < 3.9), 0.4)
        return c
    return [Box((3, 0, 3), (13, 14, 15), M.decal(body, drawers))]


def statue():
    def bronze(seed):
        def m(f):
            n = fbm3(f.pos, 2.4, seed)
            fine = fbm3(f.pos, 0.5, seed + 3)
            base = C((122, 88, 50)) * (0.78 + 0.3 * n + 0.08 * (fine - 0.5))[..., None]
            patina = C((92, 146, 122)) * (0.85 + 0.2 * fine)[..., None]
            drip = fbm3(f.pos * np.array([1.0, 0.18, 1.0]), 1.4, seed + 7)
            k = np.clip((drip - 0.52) * 4.0 + np.clip(f.normal[1], 0, 1) * 0.55, 0, 1)
            return base * (1 - k[..., None]) + patina * k[..., None]
        return m
    m = bronze(4251)
    dark = M.darken(bronze(4253), 0.82)
    stone = M.solid((128, 124, 118), var=0.08, cell=1.2, seed=4254)
    trim = M.solid((104, 100, 96), var=0.07, cell=1.0, seed=4255)
    pole = M.steel((70, 66, 60), seed=4256, wear=0.2, dark=True)
    cloth = M.fabric((150, 34, 30), seed=4252, wrinkle=0.3)
    b = [Box((17, 0, 17), (31, 3, 31), trim), Box((18, 3, 18), (30, 5, 30), stone), Box((17.5, 5, 17.5), (30.5, 6, 30.5), trim)]
    b += [Box((19.4, 6, 20.2), (23.6, 9, 25.8), dark), Box((24.4, 6, 20.2), (28.6, 9, 25.8), dark)]
    b += [Box((19.8, 9, 21.6), (23.4, 22, 25.4), m), Box((24.6, 9, 21.6), (28.2, 22, 25.4), m)]
    b.append(Box((19, 18, 20.8), (29, 27, 26.6), m))
    b.append(Box((19.2, 26, 21), (28.8, 40, 26.4), m))
    b.append(Box((18.8, 27, 20.6), (29.2, 28.6, 26.8), dark))
    b.append(Box((18.4, 38, 20.8), (29.6, 41, 26.6), m))
    b.append(Box((22.2, 40, 22.2), (25.8, 42, 25.2), m))
    b.append(Box((20.6, 42, 20.4), (27.4, 49, 26.8), m))
    b.append(Box((20, 48.6, 19.4), (28, 49.6, 27.4), dark))
    b.append(Box((20.8, 49.6, 20.6), (27.2, 51.6, 26.6), m))
    b.append(Box((16.2, 29, 22), (19.2, 40, 25.4), m))
    b.append(Box((16.4, 26, 22.2), (19, 29, 25.2), dark))
    b.append(Box((28.8, 33, 22), (31.8, 40, 25.4), m))
    b.append(Box((29, 33, 18.6), (31.6, 36, 22), m))
    b.append(Box((29.2, 32.4, 16.4), (32, 36.6, 19.6), dark))
    b.append(Box((30.2, 6, 17.4), (31.4, 62.6, 18.6), pole))
    b.append(Box((29.9, 62.6, 17.1), (31.7, 64, 18.9), m))
    b.append(Box((31.4, 49, 17.7), (44, 62, 18.3), cloth))
    return b


SIMPLE = ['fire_hydrant', 'trash_bin', 'newspaper_box', 'shopping_cart', 'mailbox', 'filing_cabinet', 'ac_unit']
TALL = ['vending_machine', 'store_shelf']
SIGN_TEXT = dict(zip(SIGNS, [('PHARMACY', (34, 120, 64), None, 'cross'), ('MARKET', (168, 40, 34), 'FRESH FOOD - OPEN 24H', None),
                             ('DINER', (40, 60, 120), 'BURGERS - COFFEE', None), ('HARDWARE', (196, 104, 26), 'TOOLS - PAINT - KEYS', None),
                             ('CAFE', (98, 66, 44), 'ESPRESSO & CAKE', None), ('POLICE', (24, 54, 120), 'DEPARTMENT', None),
                             ('HOTEL', (126, 28, 40), None, None), ('BANK', (26, 34, 66), 'SAVINGS & LOANS', None),
                             ('LAUNDRY', (60, 140, 170), 'WASH - DRY - FOLD', None), ('LIQUOR', (92, 40, 110), 'BEER - WINE', None)]))
SHAPES = {'street_lamp': ((3, 5, 2), (1, 0, 1)), 'traffic_light': ((3, 4, 3), (1, 0, 2)), 'stop_sign': ((3, 2, 2), (1, 0, 1)),
          'statue': ((3, 4, 2), (1, 0, 1)), 'bus_stop': ((3, 3, 3), (1, 0, 1)), 'dumpster': ((3, 1, 2), (1, 0, 1)),
          'road_sign_downtown': ((3, 2, 2), (1, 0, 1))}
SHAPES.update({n: ((3, 1, 2), (1, 0, 1)) for n in SIGNS})
SHAPES.update({n: ((3, 5, 2), (1, 0, 1)) for n in BANNERS})
SHAPES.update({n: ((5, 3, 2), (2, 0, 1)) for n in POSTERS})


def multiparts():
    makers = {'street_lamp': street_lamp, 'traffic_light': traffic_light, 'stop_sign': stop_sign, 'statue': statue, 'bus_stop': bus_stop,
              'dumpster': dumpster, 'road_sign_downtown': road_sign_downtown,
              'banner_biohazard': lambda: banner('biohazard', 4261), 'banner_quarantine': lambda: banner('quarantine', 4262)}
    for k, name in enumerate(SIGNS):
        text, bg, sub, icon = SIGN_TEXT[name]
        makers[name] = lambda t=text, b=bg, s=sub, i=icon, sd=4300 + k * 7: wall_sign(t, b, sub=s, seed=sd, icon=i)
    for k, name in enumerate(POSTERS):
        makers[name] = lambda kd=name[len('poster_'):], sd=4400 + k * 5: poster(kd, sd)
    return [(name, makers[name], CITY[name]) + SHAPES[name] for name in CITY]


MODELS = {name: (fn, 'cutout' if name == 'shopping_cart' else 'solid', 2) for name, fn in
          [('fire_hydrant', fire_hydrant), ('trash_bin', trash_bin), ('newspaper_box', newspaper_box), ('shopping_cart', shopping_cart),
           ('mailbox', mailbox), ('filing_cabinet', filing_cabinet), ('ac_unit', ac_unit), ('vending_machine', vending_machine),
           ('store_shelf', store_shelf)]}
DROPS = SIMPLE + TALL + list(CITY)
SOFT = ['mailbox', 'shopping_cart'] + BANNERS + POSTERS
