import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citydecor as CD
import decor as D
import mats as M
from cells import FUEL
from core import Box

RED = (176, 34, 32)
CREAM = (222, 216, 202)


def face_image(size, paint):
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    paint(ImageDraw.Draw(img), img)
    return img


def centred(d, text, cx, y, px, fill, narrow=False):
    f = CD.font(px, condensed=narrow)
    bb = d.textbbox((0, 0), text, font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), text, font=f, fill=fill)


def display(cracked):
    def paint(d, img):
        W, H = img.size
        d.rectangle([0, 0, W, H], fill=(34, 36, 38, 255))
        for k, text in enumerate(('000.00', '00.00')):
            y = 4 + k * 16
            d.rectangle([4, y, W - 4, y + 13], fill=(96, 112, 88, 255) if not cracked else (44, 48, 44, 255))
            centred(d, text, W / 2, y + 2, 10, (22, 28, 20, 255))
        for k, c in enumerate(((60, 140, 70), (220, 180, 50), (60, 90, 170))):
            x = 6 + k * 13
            d.rectangle([x, 39, x + 9, 46], fill=c + (255,))
        if cracked:
            for a, b in (((8, 2), (30, 22)), ((30, 22), (18, 34)), ((30, 22), (42, 30)), ((20, 12), (34, 6))):
                d.line([a, b], fill=(190, 196, 196, 255), width=1)
    return face_image((48, 50), paint)


def badge():
    def paint(d, img):
        W, H = img.size
        d.rectangle([0, 0, W, H], fill=RED + (255,))
        d.rectangle([0, H - 3, W, H], fill=(240, 236, 226, 255))
        centred(d, 'MERIDIAN', W / 2, 5, 9, (244, 240, 230, 255), True)
    return face_image((56, 20), paint)


def grades():
    def paint(d, img):
        W, H = img.size
        d.rectangle([0, 0, W, H], fill=CREAM + (255,))
        d.rectangle([0, 0, W, 7], fill=RED + (255,))
        for k, (text, c) in enumerate((('95', (60, 140, 70)), ('DSL', (40, 40, 44)), ('LPG', (60, 90, 170)))):
            y = 11 + k * 16
            d.rectangle([4, y, W - 4, y + 13], fill=c + (255,))
            centred(d, text, W / 2, y + 3, 10, (244, 240, 230, 255))
    return face_image((44, 60), paint)


def pump(broken=False):
    seed = 9100 if not broken else 9200
    cream = CD.metal(CREAM, seed + 1, chip=0.16 if not broken else 0.3)
    red = CD.metal(RED, seed + 2, chip=0.18 if not broken else 0.32)
    dark = M.solid((36, 38, 40), 0.06, seed=seed + 3)
    if broken:
        cream, red = M.rust_over(cream, 0.4, seed + 4), M.rust_over(red, 0.35, seed + 5)
    hose = M.rubber((26, 26, 28))
    nozzle = CD.metal((58, 60, 62), seed + 6)

    def both(img, base):
        a = CD.sampler(img, base=base)
        b = CD.sampler(img, base=base, face='south')
        return lambda f: b(f) if f.name == 'south' else a(f)
    out = [Box((1, 0, 2.5), (15, 1.6, 13.5), CD.metal((120, 120, 116), seed + 7)),
           CD.with_density(Box((2.5, 1.6, 4), (13.5, 16, 12), both(grades(), cream)), 4),
           Box((2, 16, 3.6), (14, 17.2, 12.4), red),
           CD.with_density(Box((3, 17.2, 4.4), (13, 27, 11.6), both(display(broken), dark)), 4),
           CD.with_density(Box((1.6, 27, 3), (14.4, 31.4, 13), both(badge(), red)), 4)]
    for side in (0, 1):
        x = 1.1 if side == 0 else 13.5
        out.append(Box((x, 11.5, 6), (x + 1.4, 19, 10), dark))
        hx = 0.5 if side == 0 else 14.7
        if broken and side == 1:
            out.append(Box((14.5, 1.6, 5.4), (15.3, 12, 6.2), hose))
            out.append(Box((12, 0, 0.6), (12.8, 0.8, 6), hose))
            out.append(Box((12.8, 0, 5.2), (15.3, 0.8, 6), hose))
            out.append(Box((11.4, 0, -1.4), (13.4, 1.4, 0.8), nozzle, rot=('y', 22.5, (12, 0, 0))))
            continue
        out.append(Box((hx, 13.5, 7), (hx + 0.8, 18, 8.6), nozzle))
        out.append(Box((hx, 17.2, 4.6), (hx + 0.8, 18, 7), nozzle))
        out.append(Box((hx, 4, 9.2), (hx + 0.8, 14.2, 10), hose))
        out.append(Box((hx, 4, 10), (hx + 0.8, 4.8, 12), hose))
        out.append(Box((hx, 4, 11.4), (hx + 0.8, 24, 12.2), hose))
        out.append(Box((hx, 23.4, 9.4), (hx + 0.8, 24.2, 11.6), hose))
        out.append(Box((hx if side == 0 else 13, 22.8, 8.6), (3 if side == 0 else hx + 0.8, 24.2, 9.8), dark))
    if broken:
        out.append(Box((3.4, 3, 1.4), (12.6, 14.4, 1.9), cream, rot=('x', 22.5, (8, 3, 3.8))))
    return out


def sign_fuel():
    return CD.wall_sign('MERIDIAN', RED, sub='FUEL - SNACKS - COFFEE', seed=9301)


def price_board():
    def paint(d, img):
        W, H = img.size
        d.rectangle([0, 0, W, H], fill=(24, 26, 30, 255))
        d.rectangle([0, 0, W, 50], fill=RED + (255,))
        d.rectangle([0, 50, W, 54], fill=(240, 236, 226, 255))
        centred(d, 'MERIDIAN', W / 2, 10, 34, (244, 240, 230, 255))
        for k, (name, price) in enumerate((('UNLEADED', '8.9-'), ('DIESEL', '-.49'), ('LPG', '4.19'))):
            y = 64 + k * 42
            d.text((14, y + 4), name, font=CD.font(22, condensed=True), fill=(232, 228, 216, 255))
            d.rectangle([186, y, 306, y + 34], fill=(8, 9, 10, 255))
            f = CD.font(30)
            lit = (236, 150, 40, 255) if k != 1 else (120, 78, 26, 255)
            d.text((208, y - 1), price, font=f, fill=lit)
    img = CD.weather(face_image((320, 192), paint), 9401, rust=0.1, fade=0.15)
    back = CD.metal((60, 62, 64), 9402)
    return [CD.with_density(Box((0.5, 0.5, 31), (79.5, 47.5, 31.8), CD.sampler(img, base=back), skip=('south',)), 3)]


def main():
    for name, fn in (('fuel_pump', lambda: pump()), ('fuel_pump_broken', lambda: pump(True))):
        D.MODELS[name] = (fn, 'solid', 3)
        D.build_model(name)
        D.write(os.path.join(D.ASSETS, 'models/block', name + '_top.json'), {'textures': {'particle': 'deadmeridian:block/' + name}, 'elements': []})
        v = {}
        for half in ('lower', 'upper'):
            v.update(D.horizontal_variants('deadmeridian:block/' + name + ('' if half == 'lower' else '_top'), ',half=' + half))
        D.write(os.path.join(D.ASSETS, 'blockstates', name + '.json'), {'variants': v})
        D.write(os.path.join(D.ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name, 'display': {'gui': D.gui_display(name)}})
    D.multipart('sign_fuel', sign_fuel(), FUEL['sign_fuel'], (3, 1, 2), (1, 0, 1))
    D.multipart('price_board', price_board(), FUEL['price_board'], (5, 3, 2), (2, 0, 1))


if __name__ == '__main__':
    main()
