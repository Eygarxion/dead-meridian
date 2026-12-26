import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decor as D
import mats as M
from blocks import ASSETS, PREV
from core import Box, rasterize, rx, ry, texel_quads

DARK = (44, 47, 52)
OLIVE = (86, 94, 62)
LEATHER = (104, 72, 44)


def dense(b, k=4):
    b.density = k
    return b


def facing(image, side, base):
    grid = np.array(image.convert('RGB'), dtype=float)

    def fn(f, c):
        if f.name != side:
            return c
        u, v = f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)
        h, w = grid.shape[:2]
        px = grid[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)]
        out = np.array(c, dtype=float)
        out[..., :3] = px[..., :3]
        return out
    return M.decal(base, fn)


def radar():
    img = Image.new('RGB', (12, 10), (14, 26, 18))
    d = ImageDraw.Draw(img)
    for r, g in ((8, 70), (5, 95), (2, 130)):
        d.arc([6 - r, 9 - r, 6 + r, 9 + r], 180, 360, fill=(30, g + 20, 44))
    d.line([(6, 9), (10, 2)], fill=(90, 190, 90))
    for x, y in ((3, 3), (9, 5)):
        d.point((x, y), fill=(190, 255, 170))
    d.point((5, 6), fill=(255, 90, 70))
    return img


def sensor():
    case = M.painted(DARK, chip=0.06, seed=7101)
    trim = M.painted((196, 120, 34), chip=0.08, seed=7102)
    steel = M.steel((92, 96, 100), seed=7103, dark=True)
    return [dense(Box((6.3, 5.8, 7.4), (9.7, 9.6, 8.6), case)), dense(Box((6.6, 7.0, 7.1), (9.4, 9.3, 7.5), facing(radar(), 'north', steel))),
            dense(Box((6.1, 9.5, 7.3), (9.9, 10.1, 8.7), trim)), dense(Box((6.1, 5.4, 7.3), (9.9, 5.9, 8.7), trim)),
            dense(Box((6.6, 10.1, 7.7), (7.1, 11.4, 8.2), M.rubber())), dense(Box((8.9, 10.1, 7.7), (9.4, 10.9, 8.2), M.rubber())),
            dense(Box((6.8, 6.1, 7.15), (7.4, 6.7, 7.45), M.solid((206, 58, 44), seed=7104))), dense(Box((7.8, 6.1, 7.15), (9.2, 6.6, 7.45), steel)),
            dense(Box((6.8, 6.2, 8.6), (9.2, 9.2, 8.9), M.rubber()))]


def grille():
    img = Image.new('RGB', (12, 10), OLIVE)
    d = ImageDraw.Draw(img)
    d.rectangle([1, 0, 10, 3], fill=(24, 28, 24))
    d.rectangle([2, 1, 9, 2], fill=(206, 170, 70))
    for y in (5, 7, 9):
        for x in range(2, 11, 2):
            d.point((x, y), fill=(26, 28, 22))
    return img


def radio():
    case = M.painted(OLIVE, chip=0.1, seed=7201)
    dark = M.rubber((38, 40, 38), seed=7202)
    return [dense(Box((6.6, 5.4, 7.3), (9.4, 9.8, 8.7), facing(grille(), 'north', case))), dense(Box((6.5, 5.2, 7.2), (9.5, 5.7, 8.8), dark)), dense(Box((6.5, 9.5, 7.2), (9.5, 9.9, 8.8), dark)),
            dense(Box((6.7, 9.9, 7.7), (7.4, 10.9, 8.4), dark)), dense(Box((6.85, 10.9, 7.85), (7.25, 14.6, 8.25), dark)), dense(Box((8.5, 9.9, 7.7), (9.1, 10.5, 8.3), M.painted((206, 110, 36), seed=7203))),
            dense(Box((7.7, 9.9, 7.8), (8.2, 10.3, 8.3), dark)), dense(Box((9.4, 6.8, 7.7), (9.7, 8.4, 8.4), dark)),
            dense(Box((6.9, 6.0, 8.6), (9.1, 9.2, 8.95), M.steel((70, 72, 74), seed=7204, dark=True)))]


def guard():
    pad = M.fabric((62, 58, 52), seed=7301, weave=0.06, wrinkle=0.14)
    plate = M.painted((70, 74, 80), chip=0.16, seed=7302)
    hide = M.fabric(LEATHER, seed=7303, weave=0.02, wrinkle=0.2)
    strap = M.rubber((34, 30, 28), seed=7304)
    brass = M.steel((168, 136, 70), seed=7305)

    def bite(f, c):
        if f.name != 'west':
            return c
        u, v = f.uu / max(f.lu, 1e-6), f.vv / max(f.lv, 1e-6)
        a = np.hypot((u - 0.5) * 1.3, v - 0.5)
        return M.paint_where(c, (np.abs(a - 0.34) < 0.07) & (np.floor((u + v) * 9) % 2 == 0), (150, 154, 158))
    worn = M.decal(plate, bite)
    out = [dense(Box((5.35, 5.0, 5.35), (10.65, 11.0, 10.65), hide)), dense(Box((5.2, 4.7, 5.2), (10.8, 5.3, 10.8), pad)), dense(Box((5.2, 10.7, 5.2), (10.8, 11.3, 10.8), pad))]
    for k, (y0, y1, x) in enumerate(((5.5, 7.1, 4.95), (6.9, 9.0, 4.75), (8.8, 10.5, 4.95))):
        out.append(dense(Box((x, y0, 5.6), (5.4, y1, 10.4), worn if k == 1 else plate)))
        out.append(dense(Box((5.4, y0 + 0.1, x + 0.1), (9.6, y1 - 0.1, 5.4), plate)))
    for y in (6.2, 9.3):
        out.append(dense(Box((4.6, y, 4.7), (10.9, y + 0.8, 10.9), strap)))
        out.append(dense(Box((10.8, y - 0.15, 7.3), (11.1, y + 0.95, 8.7), brass)))
    return out


def icon(rows, colors):
    img = Image.new('RGBA', (16, 16))
    for y, row in enumerate(rows):
        assert len(row) == 16, row
        for x, k in enumerate(row):
            if k != '.':
                img.putpixel((x, y), colors[k] + (255,))
    return img


ICONS = {
    'motion_sensor': (['................', '...........kk...', '...kk......kr...', '...kkkkkkkkkk...', '..kOOOOOOOOoqk..', '..kLkkkkkkkkDk..', '..kMkdGGGGdkDk..', '..kMkGdddeGkDk..', '..kMkdGGwdGkDk..',
                       '..kMkGdwdGdkDk..', '..kMkddwddekDk..', '..kMkkkkkkkkDk..', '..kMrMsssssMDk..', '..kMMMMMMMMMDk..', '..kOOOOOOOoqqk..', '...kkkkkkkkkk...'],
                      {'k': (24, 26, 30), 'L': (110, 116, 124), 'M': (78, 83, 90), 'D': (54, 58, 64), 'O': (224, 148, 52), 'o': (190, 112, 34), 'q': (142, 80, 24), 'd': (16, 44, 26), 'G': (38, 118, 58),
                       'e': (150, 255, 150), 'w': (96, 214, 106), 'r': (222, 62, 48), 's': (140, 146, 152)}),
    'military_radio': (['...kk...........', '...kj...........', '...kj...........', '...kj.....kk....', '...kj....kok....', '..kkkkkkkkkkk...', '..kLLLLLLLLDk...', '..kLkkkkkkMDk...', '..kLkyyyykMDk...', '..kMkkkkkkMDk...',
                        '..kMMMMMMMMDk...', '..kMgMgMgMMDk...', '..kMMgMgMgMDk...', '..kMgMgMgMMDk...', '..kDDDDDDDDDk...', '...kkkkkkkkk....'],
                       {'k': (26, 28, 22), 'j': (58, 60, 54), 'L': (136, 146, 96), 'M': (100, 110, 70), 'D': (70, 78, 48), 'y': (224, 186, 80), 'g': (36, 40, 28), 'o': (220, 116, 40)}),
    'bite_guard': (['....kkkkkkkk....', '...kBbbbbbbdk...', '..kkPPPPPPPpkk..', '..kPHHPPPPPppk..', '..kPPPPPPPpppk..', '..kssssyysssSk..', '..kPHHPPPPPppk..', '...kPPPwPwppk...', '...kPPwPwPppk...', '...ksssyyssSk...',
                    '...kPHPPPPppk...', '....kPPPPppk....', '....kPPPpppk....', '....kBbbbbdk....', '.....kkkkkk.....', '................'],
                   {'k': (26, 24, 24), 'B': (150, 106, 64), 'b': (120, 82, 48), 'd': (86, 58, 34), 'P': (92, 97, 104), 'H': (136, 142, 150), 'p': (64, 68, 74), 's': (48, 42, 38), 'S': (34, 30, 28), 'y': (204, 164, 78), 'w': (176, 180, 184)}),
}

if __name__ == '__main__':
    items = os.path.join(ASSETS, 'textures/item')
    sheet = Image.new('RGB', (960, 1120), (70, 74, 80))
    for n, (name, fn) in enumerate((('motion_sensor', sensor), ('military_radio', radio), ('bite_guard', guard))):
        boxes = fn()
        D.worn(name, boxes)
        img = icon(*ICONS[name])
        img.save(os.path.join(items, name + '.png'))
        faces = [f for b in boxes for f in b.faces]
        for k, yaw in enumerate((-35, 0)):
            t = rasterize(texel_quads(faces), lambda p, yaw=yaw: (rx(18) @ ry(yaw + 180) @ (p - np.array([8, 8, 8])).T).T, (310, 360), 34.0, center=np.array([0.0, 0.0]))
            sheet.paste(t, (k * 320, n * 370))
        sheet.paste(img.resize((256, 256), 0), (670, n * 370 + 40), img.resize((256, 256), 0))
    slot = Image.new('RGBA', (16, 16))
    tone = Image.open(os.path.join(items, 'empty_slot_back.png')).convert('RGBA')
    color = next(p for p in tone.getdata() if p[3])
    for y, row in enumerate(ICONS['bite_guard'][0]):
        for x, k in enumerate(row):
            if k in 'PHpBbdk':
                slot.putpixel((x, y), color)
    slot.save(os.path.join(items, 'empty_slot_arm.png'))
    path = os.path.join(ASSETS, 'textures/gui/accessory_panel.png')
    panel = Image.open(path).convert('RGBA')
    if panel.getbbox()[3] == 66:
        tall = Image.new('RGBA', panel.size)
        tall.paste(panel.crop((0, 0, 32, 43)), (0, 0))
        tall.paste(panel.crop((0, 25, 32, 43)), (0, 43))
        tall.paste(panel.crop((0, 43, 32, 66)), (0, 61))
        tall.save(path)
    sheet.paste(Image.open(path).resize((128, 512), 0).crop((0, 0, 110, 350)), (850, 760))
    os.makedirs(PREV, exist_ok=True)
    sheet.save(os.path.join(PREV, 'accessories.png'))
