import os

import numpy as np
from PIL import Image

import armorbuild as A
import mats as M
from core import fbm3, rand2
from armorbuild import Slot, build_faces, pack, paint, java_slot

A.HD = 1

ANTHRACITE = (66, 69, 73)
ANTHRACITE_DARK = (50, 52, 56)
MATTE = (30, 30, 32)
RUBBER = (21, 21, 23)
STENCIL = (128, 131, 134)


def worn(color, seed, var=0.16, scratch=0.035, edge=0.82):
    def m(f):
        p = f.pos
        mottle = fbm3(p, 1.6, seed)
        fine = rand2(np.floor(p[..., 0] * 1.01 + p[..., 2] * 0.99).astype(int) + f.i, np.floor(p[..., 1]).astype(int) + f.j * 7, seed)
        c = M.C(color) * (1 - var + 2 * var * mottle + 0.08 * (fine - 0.5))[..., None]
        grime = np.clip((p[..., 1] - 8.0) / 18.0, 0, 1) * fbm3(p, 2.4, seed + 5)
        c = c * (1 - 0.35 * grime)[..., None]
        c = np.where((f.edge == 0)[..., None], c * edge, c)
        r = rand2(f.i + 31 * seed, f.j + 17 * int(f.pos[0, 0, 2] * 3), seed + 9)
        c = np.where((r > 1 - scratch)[..., None], c * 1.35 + 6, c)
        return c
    return m


def plate(color=ANTHRACITE, seed=901, lines=()):
    base = worn(color, seed)

    def fn(f, c):
        if f.name == 'up':
            c = M.shade_where(c, np.ones(c.shape[:2], bool), 1.12)
        if f.name == 'down':
            c = M.shade_where(c, np.ones(c.shape[:2], bool), 0.8)
        for axis, at in lines:
            c = M.shade_where(c, np.abs(f.pos[..., axis] - at) < 0.5, 0.72)
        return c
    return M.decal(base, fn)


def padded(seed=911):
    base = worn(MATTE, seed, var=0.2, scratch=0.0, edge=0.9)
    return M.decal(base, lambda f, c: M.shade_where(c, f.side & (np.floor(f.pos[..., 1]) % 3 == 0) & (f.i % 2 == 0), 0.8))


def strap(seed=971):
    base = worn((46, 44, 40), seed, var=0.12, scratch=0.0, edge=0.75)
    return M.decal(base, lambda f, c: M.shade_where(c, f.side & (f.j % 2 == 0), 0.88))


def buckle(seed=981):
    return worn((104, 106, 104), seed, var=0.1, scratch=0.0, edge=0.7)


def pouch(seed=991):
    base = worn((50, 50, 47), seed, var=0.14, scratch=0.0)

    def fn(f, c):
        if f.name == 'north':
            H = c.shape[0]
            c = M.shade_where(c, f.j < max(1, H // 3), 1.12)
            c = M.shade_where(c, f.j == max(1, H // 3), 0.6)
        return c
    return M.decal(base, fn)


def visor():
    glass = M.glass((48, 60, 64))
    return M.decal(glass, lambda f, c: M.shade_where(c, (f.edge == 0) & (f.j > 0), 0.7))


def grille():
    base = M.rubber(RUBBER, seed=921)
    return M.decal(base, lambda f, c: M.shade_where(c, f.i % 2 == 0, 0.55))


def pair(slot, part, lo, hi, mat):
    other = {'right_arm': 'left_arm', 'right_leg': 'left_leg'}[part]
    slot.add(part, lo, hi, mat)
    slot.add(other, (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), mat)


def sym(slot, part, lo, hi, mat):
    slot.add(part, lo, hi, mat)
    slot.add(part, (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), mat)


def build():
    s = {'helmet': Slot(), 'chestplate': Slot(), 'leggings': Slot(), 'boots': Slot()}
    shell = plate(seed=901, lines=((2, -1.5),))
    shell_dark = plate(ANTHRACITE_DARK, seed=931)
    black = M.rubber(RUBBER, seed=941)
    suit = padded()

    h = s['helmet']
    h.add('head', (-4.9, -9.1, -4.9), (4.9, -2.6, 4.9), shell)
    h.add('head', (-4.7, -2.6, -5.1), (4.7, 0.7, 4.7), shell_dark)
    h.add('head', (-4.95, -6.9, -5.3), (4.95, -6.2, -4.9), black)
    h.add('head', (-4.0, -6.2, -5.35), (4.0, -4.3, -4.9), visor())
    h.add('head', (-4.95, -4.3, -5.3), (4.95, -3.7, -4.9), black)
    sym(h, 'head', (4.9, -6.6, -2.6), (5.7, -2.2, 2.1), shell_dark)
    h.add('head', (-1.0, -9.7, -4.4), (1.0, -9.1, 4.3), black)
    h.add('head', (-2.0, -2.2, -5.4), (2.0, -0.2, -5.1), grille())
    h.add('head', (-3.5, -8.5, 4.9), (3.5, -4.0, 5.4), shell_dark)
    sym(h, 'head', (5.0, -5.6, -4.2), (5.5, -3.6, -2.6), buckle())
    h.add('head', (2.2, -1.6, 4.7), (3.4, -0.4, 6.2), M.rubber((26, 26, 28), seed=922))

    c = s['chestplate']
    c.add('body', (-4.6, -0.6, -2.6), (4.6, 12.4, 2.6), suit)
    c.add('body', (-4.3, 0.2, -3.6), (4.3, 6.0, -2.6), shell)
    c.add('body', (-3.8, 6.0, -3.4), (3.8, 8.2, -2.6), shell_dark)
    c.add('body', (-3.4, 8.2, -3.2), (3.4, 10.4, -2.6), shell)
    c.add('body', (-4.3, 0.2, 2.6), (4.3, 8.6, 3.7), shell)
    c.add('body', (-2.6, 1.4, 3.7), (2.6, 7.0, 4.6), shell_dark)
    c.add('body', (-4.5, -1.7, -3.1), (4.5, 0.4, 3.1), black)
    sym(c, 'body', (4.6, 2.6, -2.4), (5.1, 9.0, 2.4), shell_dark)
    sym(c, 'body', (2.2, -0.9, -3.8), (3.3, 6.2, -3.6), strap())
    sym(c, 'body', (2.05, 2.6, -4.05), (3.45, 3.6, -3.75), buckle())
    c.add('body', (-3.6, 6.4, -3.9), (-1.6, 8.0, -3.4), pouch(992))
    c.add('body', (1.6, 6.4, -3.9), (3.6, 8.0, -3.4), pouch(993))
    c.add('body', (-1.2, 2.0, -4.05), (1.2, 3.4, -3.6), M.decal(M.solid((150, 140, 110), 0.08), lambda f, c2: M.shade_where(c2, f.edge == 0, 0.6)))
    c.add('body', (-2.2, 7.0, 4.6), (2.2, 8.6, 5.3), pouch(994))
    pair(c, 'right_arm', (-3.6, -2.6, -2.6), (1.6, 10.6, 2.6), suit)
    pair(c, 'right_arm', (-4.9, -3.5, -3.4), (1.9, 1.3, 3.4), shell)
    pair(c, 'right_arm', (-4.5, 1.3, -3.0), (1.3, 3.0, 3.0), shell_dark)
    pair(c, 'right_arm', (-3.9, 4.3, -2.0), (1.9, 6.4, 3.1), shell_dark)
    pair(c, 'right_arm', (-3.9, 6.4, -2.95), (1.9, 9.0, 2.95), shell)
    pair(c, 'right_arm', (-3.8, 9.0, -2.8), (1.8, 10.9, 2.8), black)
    pair(c, 'right_arm', (-3.95, 9.6, -3.0), (1.95, 10.4, -1.0), shell_dark)
    pair(c, 'right_arm', (-3.75, 3.2, -2.7), (1.75, 4.1, 2.7), strap())

    l = s['leggings']
    l.add('body', (-4.8, 8.6, -2.8), (4.8, 12.6, 2.8), black)
    l.add('body', (-2.2, 10.0, -3.5), (2.2, 13.4, -2.8), shell)
    sym(l, 'body', (3.0, 9.2, -3.1), (4.6, 11.8, -2.8), shell_dark)
    pair(l, 'right_leg', (-2.55, -0.4, -2.55), (2.55, 10.0, 2.55), suit)
    pair(l, 'right_leg', (-2.6, 0.6, -3.4), (2.6, 4.8, -2.55), shell)
    pair(l, 'right_leg', (-3.3, 0.8, -2.2), (-2.55, 5.2, 2.2), shell_dark)
    pair(l, 'right_leg', (-2.7, 5.0, -3.8), (2.7, 7.8, -2.55), plate(seed=951, lines=((1, 18.4),)))
    pair(l, 'right_leg', (-2.75, 2.2, -2.75), (2.75, 3.0, 2.75), strap())
    pair(l, 'right_leg', (-3.45, 1.6, -1.6), (-3.3, 4.2, 1.6), strap())
    l.add('body', (-4.6, 10.0, 2.8), (-2.4, 12.0, 3.6), pouch(995))
    l.add('body', (-0.8, 10.2, -3.75), (0.8, 11.4, -3.5), buckle())

    b = s['boots']
    pair(b, 'right_leg', (-2.7, 6.4, -2.7), (2.7, 12.45, 2.7), black)
    pair(b, 'right_leg', (-2.65, 7.8, -3.55), (2.65, 10.3, -2.7), shell)
    pair(b, 'right_leg', (-2.8, 8.4, -2.8), (2.8, 9.1, 2.8), strap())
    pair(b, 'right_leg', (-2.95, 8.35, -1.0), (-2.8, 9.15, 0.2), buckle())
    pair(b, 'right_leg', (-2.75, 10.3, -3.9), (2.75, 12.45, -2.7), shell_dark)
    pair(b, 'right_leg', (-2.85, 11.7, -4.0), (2.85, 12.6, 2.85), M.decal(M.rubber((16, 16, 17), seed=961), lambda f, c2: M.shade_where(c2, f.side & (f.i % 2 == 0), 0.7)))
    return s


def main():
    slots = build()
    cubes = [c for sl in slots.values() for c in sl.cubes]
    height = pack(cubes)
    tex = np.zeros((height, 128, 4))
    for sl in slots.values():
        for c in sl.cubes:
            build_faces(sl, c)
    paint(cubes, tex)
    Image.fromarray(tex.astype(np.uint8), 'RGBA').save(os.path.join(A.TEX_DIR, 'juggernaut.png'))
    names = {'helmet': 'head', 'chestplate': 'chest', 'leggings': 'legs', 'boots': 'feet'}
    body = ['package com.eygarxion.deadmeridian.client.model.armor;', '',
            'import net.minecraft.client.model.geom.PartPose;',
            'import net.minecraft.client.model.geom.builders.CubeDeformation;',
            'import net.minecraft.client.model.geom.builders.CubeListBuilder;',
            'import net.minecraft.client.model.geom.builders.LayerDefinition;',
            'import net.minecraft.client.model.geom.builders.MeshDefinition;',
            'import net.minecraft.client.model.geom.builders.PartDefinition;', '',
            'public final class JuggernautModel {',
            '    private JuggernautModel() {', '    }', '']
    for k, (slot_name, sl) in enumerate(slots.items()):
        body += java_slot(sl, names[slot_name])
        body.append('        return LayerDefinition.create(mesh, 128, %d);' % height)
        body.append('    }')
        if k < len(slots) - 1:
            body.append('')
    body.append('}')
    open(os.path.join(A.JAVA_DIR, 'JuggernautModel.java'), 'w').write('\n'.join(body) + '\n')
    A.preview('juggernaut', slots)
    print('texture 128x%d, cubes %d' % (height, len(cubes)))


if __name__ == '__main__':
    main()
