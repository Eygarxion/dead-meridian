import os
import sys

import numpy as np
from PIL import Image

import mats as M
from core import Box, rasterize, rx, ry, texel_quads
from itembuild import ROOT, build, fit, solve_translation, all_vertices
from weapons import rod

ASSETS = os.path.join(ROOT, 'res/assets/deadmeridian')
PREV = os.path.join(ROOT, 'build/preview')


def throwable_display(boxes, tp_scale=0.4, fp_scale=0.34, gui_rot=(18, -32, 0), ground=0.24):
    v = all_vertices(boxes)
    center = (v.min(0) + v.max(0)) / 2
    gt, gs = fit(boxes, list(gui_rot), 13.5 / 16)
    grt, grs = fit(boxes, [0, 0, 0], ground)
    fxt, fxs = fit(boxes, [0, 180, 0], 0.6)
    return {
        'thirdperson_righthand': {'rotation': [90, 0, 0], 'translation': solve_translation(np.array([0, 2.6, 1.0]) / 16, (90, 0, 0), tp_scale, center), 'scale': [tp_scale] * 3},
        'firstperson_righthand': {'rotation': [8, -22, 0], 'translation': solve_translation(np.array([1.13, 3.6, 1.13]) / 16, (8, -22, 0), fp_scale, center), 'scale': [fp_scale] * 3},
        'gui': {'rotation': list(gui_rot), 'translation': gt, 'scale': [gs] * 3},
        'ground': {'rotation': [0, 0, 0], 'translation': grt, 'scale': [grs] * 3},
        'fixed': {'rotation': [0, 180, 0], 'translation': fxt, 'scale': [fxs] * 3},
        'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [0.6] * 3},
    }


def ring(cx, cy, cz, r, t, mat, plane='xy'):
    out = []
    if plane == 'xy':
        out.append(Box((cx - r, cy + r - t, cz - t / 2), (cx + r, cy + r, cz + t / 2), mat, rot=('z', 45, (cx, cy, cz))))
        out.append(Box((cx - r, cy - r, cz - t / 2), (cx + r, cy - r + t, cz + t / 2), mat, rot=('z', 45, (cx, cy, cz))))
        out.append(Box((cx - r, cy - r, cz - t / 2), (cx - r + t, cy + r, cz + t / 2), mat, rot=('z', 45, (cx, cy, cz))))
        out.append(Box((cx + r - t, cy - r, cz - t / 2), (cx + r, cy + r, cz + t / 2), mat, rot=('z', 45, (cx, cy, cz))))
    return out


OLIVE = M.painted((74, 82, 52), under=M.steel((130, 132, 128), seed=701), chip=0.08, seed=702)
STEEL = M.steel((168, 170, 172), seed=703)
DARK = M.steel((70, 72, 74), dark=True, seed=704)


def grenade():
    body = M.decal(OLIVE, lambda f, c: M.paint_where(c, (np.abs(f.pos[..., 1] - 10.3) < 0.35) & f.side, (196, 168, 60)))
    b = [Box((5.6, 4.8, 5.6), (10.4, 11.2, 10.4), body), Box((4.8, 5.6, 5.6), (11.2, 10.4, 10.4), body), Box((5.6, 5.6, 4.8), (10.4, 10.4, 11.2), body)]
    b.append(Box((7.0, 11.2, 7.0), (9.0, 12.4, 9.0), STEEL))
    b.append(Box((6.6, 12.4, 6.6), (9.4, 13.4, 9.4), M.steel((120, 124, 110), seed=705)))
    b.append(Box((9.0, 12.5, 7.4), (11.6, 13.3, 8.6), STEEL))
    b.append(Box((11.2, 6.4, 7.4), (11.8, 13.3, 8.6), STEEL))
    b.append(Box((5.4, 12.6, 7.85), (6.6, 12.95, 8.15), STEEL))
    b += ring(4.4, 12.8, 8.0, 1.0, 0.3, M.steel((200, 200, 196), seed=706))
    return b


def smoke_grenade():
    body = M.decal(M.painted((88, 98, 72), under=M.steel((130, 132, 128), seed=711), chip=0.07, seed=712),
                   lambda f, c: M.paint_where(c, (np.abs(f.pos[..., 1] - 11.6) < 0.55) & f.side, (226, 226, 218)))
    top = M.decal(M.steel((110, 112, 106), seed=713), lambda f, c: M.paint_where(c, (f.name == 'up') & ((f.i + f.j) % 3 == 0) & (f.edge > 0), (24, 24, 24)))
    b = [Box((5.0, 1.5, 5.9), (11.0, 13.0, 10.1), body), Box((5.9, 1.5, 5.0), (10.1, 13.0, 11.0), body)]
    b.append(Box((5.6, 13.0, 5.6), (10.4, 13.4, 10.4), top))
    b.append(Box((7.0, 13.4, 7.0), (9.0, 14.6, 9.0), STEEL))
    b.append(Box((9.0, 14.0, 7.4), (11.5, 14.8, 8.6), STEEL))
    b.append(Box((11.0, 6.0, 7.4), (11.6, 14.8, 8.6), STEEL))
    b.append(Box((5.4, 14.1, 7.85), (7.0, 14.45, 8.15), STEEL))
    b += ring(4.4, 14.3, 8.0, 1.0, 0.3, M.steel((200, 200, 196), seed=714))
    return b


def pipe_bomb():
    galv = M.rust_over(M.steel((150, 154, 156), seed=721), 0.2, seed=722)
    cap = M.rust_over(M.steel((116, 118, 120), seed=723), 0.3, seed=724)
    tape = M.tape((46, 46, 50), (30, 30, 32), period=1.2, seed=725, tilt=0.25)
    plastic = M.rubber((26, 26, 28), seed=726)
    led = M.solid((255, 40, 30), 0.02)
    b = rod(8, 8, 0.5, 15.5, 4.0, galv, ratio=0.6)
    b += rod(8, 8, -0.8, 1.4, 4.8, cap, ratio=0.6)
    b += rod(8, 8, 14.6, 16.8, 4.8, cap, ratio=0.6)
    b += rod(8, 8, 5.0, 11.0, 4.5, tape, ratio=0.62)
    b.append(Box((6.4, 6.0, 10.2), (9.6, 10.0, 11.8), plastic))
    b.append(Box((7.7, 9.0, 11.8), (8.5, 9.8, 12.2), led))
    b.append(Box((9.2, 9.6, 10.6), (9.6, 15.0, 11.0), M.solid((190, 30, 26), 0.05)))
    b.append(Box((6.4, 2.0, 10.4), (6.8, 6.4, 10.8), M.solid((40, 70, 170), 0.05)))
    return b


def molotov():
    glass = M.decal(M.solid((70, 104, 60), 0.05), lambda f, c: np.concatenate([c[..., :3] * 1.0 + np.where((f.edge == 0)[..., None], 25, 0), np.full(c.shape[:2] + (1,), 150.0)], axis=-1))
    liquid = M.solid((186, 120, 40), 0.06)
    rag = M.decal(M.fabric((196, 178, 140), seed=731, wrinkle=0.2), lambda f, c: M.shade_where(c, f.pos[..., 1] > 19.5, 0.55))

    def flame(f):
        H, W = f.pos.shape[:2]
        u = (f.i + 0.5) / W
        v = 1 - (f.j + 0.5) / H
        width = 0.46 * np.clip(1.15 - v, 0, 1) ** 0.8 * np.where(v < 0.2, v / 0.2 * 0.6 + 0.4, 1.0)
        inside = np.abs(u - 0.5) < width
        core = np.abs(u - 0.5) < width * 0.45
        c = np.zeros((H, W, 4))
        c[..., :3] = np.where(core[..., None], np.array([255, 236, 140]), np.array([255, 140, 30]))
        c[..., 3] = np.where(inside, 235, 0)
        return c
    b = [Box((5.0, 0.4, 5.8), (11.0, 8.2, 10.2), liquid), Box((5.8, 0.4, 5.0), (10.2, 8.2, 11.0), liquid)]
    b += [Box((4.5, 0, 5.4), (11.5, 12.0, 10.6), glass), Box((5.4, 0, 4.5), (10.6, 12.0, 11.5), glass)]
    b += rod(8, 8, 12.0, 13.6, 5.0, glass, ratio=0.62)
    b += rod(8, 8, 13.6, 18.6, 2.6, glass, ratio=0.7)
    b += rod(8, 8, 18.6, 19.4, 3.2, glass, ratio=0.7)
    b.append(Box((7.1, 18.0, 7.1), (8.9, 21.2, 8.9), rag))
    b.append(Box((8.9, 15.6, 7.3), (9.6, 20.6, 8.7), rag))
    b.append(Box((4.5, 20.4, 8.0), (11.5, 28.4, 8.0), flame))
    b.append(Box((8.0, 20.4, 4.5), (8.0, 28.4, 11.5), flame))
    return b


THROWABLES = {'grenade': grenade, 'smoke_grenade': smoke_grenade, 'pipe_bomb': pipe_bomb, 'molotov': molotov}


def build_throwable(name):
    boxes = THROWABLES[name]()
    extra = {'render_type': 'minecraft:translucent'} if name == 'molotov' else {'render_type': 'minecraft:cutout'}
    model, faces, size = build(name, boxes, None, model_dir=os.path.join(ASSETS, 'models/item'),
                               tex_dir=os.path.join(ASSETS, 'textures/item/throwable'), tex_ref='deadmeridian:item/throwable/' + name,
                               display=throwable_display(boxes), extra=extra, density=1)
    preview(name, faces, model)


def preview(name, faces, model):
    tiles = []
    for yaw, pitch in ((0, 0), (-35, 22), (90, 10)):
        def tf(p, yaw=yaw, pitch=pitch):
            return (rx(pitch) @ ry(yaw) @ (p - 8).T).T
        tiles.append(rasterize(texel_quads(faces), tf, (260, 260), 8.0))
    g = model['display']['gui']
    from itembuild import item_space
    gui = rasterize(texel_quads(faces), lambda p: item_space(g, p), (130, 130), 130, center=np.array([0.0, 0.0]), bg=(139, 139, 139), light=(-0.3, 0.6, 1.0), ambient=0.6)
    sheet = Image.new('RGB', (260 * 3 + 150, 260), (30, 32, 36))
    for k, t in enumerate(tiles):
        sheet.paste(t, (k * 260, 0))
    sheet.paste(gui, (790, 60))
    os.makedirs(PREV, exist_ok=True)
    sheet.save(os.path.join(PREV, 'prop_' + name + '.png'))


if __name__ == '__main__':
    for n in sys.argv[1:] or THROWABLES:
        build_throwable(n)
        print(n)
