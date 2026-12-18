import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citydecor as CD
import decor as D
import mats as M
from core import Box

OLIVE = (84, 92, 62)


def panel(lit):
    img = Image.new('RGBA', (56, 36), (40, 42, 40, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, 30, 20], fill=(40, 150, 74, 255) if lit else (16, 20, 18, 255))
    pts = [(4 + k, 11 + int(round(5 * np.sin(k * 0.7) * np.exp(-((k - 13) / 9.0) ** 2)))) for k in range(26)]
    if lit:
        d.line(pts, fill=(190, 255, 196, 255), width=1)
    else:
        d.line([(6, 5), (18, 16), (28, 8)], fill=(120, 124, 120, 255), width=1)
    for k in range(3):
        x = 36 + k * 7
        d.ellipse([x, 4, x + 5, 9], fill=(170, 168, 156, 255))
        d.line([(x + 2, 6), (x + 4, 4)], fill=(30, 30, 30, 255))
        c = ((70, 220, 90) if lit else (90, 30, 26)) if k != 2 else (214, 60, 40)
        d.rectangle([x, 13, x + 4, 17], fill=c + (255,))
    for k in range(7):
        d.rectangle([4 + k * 7, 25, 8 + k * 7, 31], fill=(150, 148, 136, 255))
    return img


def label():
    img = Image.new('RGBA', (44, 30), (150, 30, 26, 255))
    d = ImageDraw.Draw(img)
    f = CD.font(9, condensed=True)
    for k, t in enumerate(('SOS', 'RADIO')):
        bb = d.textbbox((0, 0), t, font=f)
        d.text((22 - (bb[2] - bb[0]) / 2 - bb[0], 5 + k * 12 - bb[1]), t, font=f, fill=(240, 234, 220, 255))
    return img


def transmitter(lit):
    body = CD.metal(OLIVE, 9501, chip=0.14)
    dark = CD.metal((46, 48, 46), 9502)
    out = [CD.with_density(Box((1, 0, 3), (15, 12, 15), CD.sampler(label(), base=body)), 4),
           Box((0.5, 12, 2), (15.5, 13, 15.5), dark),
           CD.with_density(Box((1, 13, 8), (15, 22, 15), CD.sampler(panel(lit), base=dark)), 4),
           Box((1.5, 22, 9), (14.5, 23, 14.5), body), Box((2.4, 23, 12), (3, 31.5, 12.6), M.steel()), Box((13, 23, 12), (13.6, 28, 12.6), M.steel()),
           Box((3, 13, 3), (7, 14.4, 6.4), dark), Box((4, 14.4, 4), (6, 15, 5), M.rubber()),
           Box((9.5, 13, 3.4), (13, 13.5, 6.4), CD.metal((200, 190, 160), 9503))]
    if not lit:
        out.append(Box((1.2, 1, 1.2), (8, 10, 1.6), body, rot=('y', 22.5, (1.2, 5, 3))))
        out.append(Box((8.4, 0, 1), (9, 0.6, 3), M.rubber((150, 40, 30))))
        out.append(Box((10, 0, 0.4), (10.6, 0.6, 3), M.rubber((40, 80, 150))))
    return out


def stencil():
    img = Image.new('RGBA', (64, 52), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([24, 4, 40, 34], fill=(0, 0, 0, 0))
    d.rectangle([28, 4, 36, 32], fill=(226, 222, 206, 255))
    d.rectangle([18, 14, 46, 22], fill=(226, 222, 206, 255))
    f = CD.font(10, condensed=True)
    bb = d.textbbox((0, 0), 'RELIEF', font=f)
    d.text((32 - (bb[2] - bb[0]) / 2 - bb[0], 38 - bb[1]), 'RELIEF', font=f, fill=(226, 222, 206, 255))
    return img


def crate(chute):
    wood = CD.metal((96, 104, 70), 9601, chip=0.1)
    strap = M.fabric((196, 110, 40), seed=9602)
    frame = M.wood((150, 116, 74), (112, 82, 48), axis=0, seed=9603)
    img = stencil()
    faces = {n: CD.sampler(img, base=wood, face=n) for n in ('north', 'south', 'east', 'west')}

    def mat(f):
        return faces[f.name](f) if f.name in faces else np.concatenate([np.asarray(wood(f))[..., :3]], axis=-1)
    out = [Box((0.5, 0, 0.5), (15.5, 2, 15.5), frame), CD.with_density(Box((1, 2, 1), (15, 14, 15), mat), 4), Box((0.6, 14, 0.6), (15.4, 15, 15.4), frame)]
    for a in (3.2, 11.2):
        out.append(Box((a, 1.8, 0.7), (a + 1.6, 15.3, 1), strap))
        out.append(Box((a, 1.8, 15), (a + 1.6, 15.3, 15.3), strap))
        out.append(Box((a, 15, 0.7), (a + 1.6, 15.3, 15.3), strap))
    silk = M.fabric((206, 200, 184), seed=9604)
    red = M.fabric((176, 60, 44), seed=9605)
    if chute:
        out += [Box((0, 28, 0), (16, 31, 16), silk), Box((-8, 26, 0), (0, 29, 16), red), Box((16, 26, 0), (24, 29, 16), red), Box((0, 26, -8), (16, 29, 0), red), Box((0, 26, 16), (16, 29, 24), red),
                Box((-13, 23, 2), (-8, 26, 14), silk), Box((24, 23, 2), (29, 26, 14), silk), Box((2, 23, -13), (14, 26, -8), silk), Box((2, 23, 24), (14, 26, 29), silk)]
        for x in (2, 13.5):
            for z in (2, 13.5):
                out.append(Box((x, 15, z), (x + 0.5, 28, z + 0.5), M.fabric((120, 116, 100), seed=9606)))
    else:
        out += [Box((10, 15.3, 4), (19, 15.9, 13), silk), Box((17, 0, 3), (24, 0.5, 14), silk), Box((16, 0, 6), (17.4, 15.4, 12), silk), Box((20, 0, -3), (28, 0.6, 4), red)]
    return out


def main():
    names = {'emergency_transmitter': lambda: transmitter(False), 'emergency_transmitter_on': lambda: transmitter(True), 'supply_drop': lambda: crate(False), 'supply_drop_chute': lambda: crate(True)}
    for name, fn in names.items():
        D.MODELS[name] = (fn, 'solid', 3)
        D.build_model(name)
    for name, prop, on in (('emergency_transmitter', 'used', 'emergency_transmitter_on'), ('supply_drop', 'falling', 'supply_drop_chute')):
        v = {}
        for flag, model in (('false', name), ('true', on)):
            v.update(D.horizontal_variants('deadmeridian:block/' + model, ',%s=%s' % (prop, flag)))
        D.write(os.path.join(D.ASSETS, 'blockstates', name + '.json'), {'variants': v})
        D.write(os.path.join(D.ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/' + name, 'display': {'gui': D.gui_display(name)}})


if __name__ == '__main__':
    main()
