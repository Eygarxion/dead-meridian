import math
import os
import re
import sys

import numpy as np
from PIL import Image

import armorbuild as A
from armorbuild import Slot, Cube

ROOT = A.ROOT
JAVA = os.path.join(ROOT, 'src/com/eygarxion/deadmeridian/client/model/armor/OutfitModels.java')
TEX = os.path.join(ROOT, 'res/assets/deadmeridian/textures/models/armor')
CHILD = re.compile(r'(\w+)\.addOrReplaceChild\("(\w+)", CubeListBuilder\.create\(\)(.*?),\s*PartPose\.(offset|offsetAndRotation|ZERO)\(?([^;]*?)\)?\);', re.S)
BOX = re.compile(r'\.texOffs\((\d+), (\d+)\)(\.mirror\(\))?\.addBox\(([-\d.]+)F, ([-\d.]+)F, ([-\d.]+)F, ([\d.]+)F, ([\d.]+)F, ([\d.]+)F(?:, new CubeDeformation\(([-\d.]+)F(?:, ([-\d.]+)F, ([-\d.]+)F)?\))?\)')
NUM = re.compile(r'-?[\d.]+')
SLOTS = {'Head': 'helmet', 'Chest': 'chestplate', 'Legs': 'leggings', 'Feet': 'boots'}


def method(text, name):
    a = text.index('LayerDefinition %s()' % name)
    b = text.index('return LayerDefinition', a)
    return text[a:b]


def sampler(tex):
    def m(f):
        umin, vmin, W, H = f.rect
        x, y = int(round(umin)), int(round(vmin))
        return tex[y:y + H, x:x + W].astype(float)
    return m


def load(text, name, tex):
    slot = Slot()
    mat = sampler(tex)
    for m in CHILD.finditer(method(text, name)):
        parent, part, cubes, kind, args = m.groups()
        if parent != 'root':
            nums = [float(n) for n in NUM.findall(args)]
            nums = (nums + [0] * 6)[:6]
            slot.child(parent, part, nums[:3], [math.degrees(v) for v in nums[3:]])
        for b in BOX.finditer(cubes):
            u, v = int(b.group(1)), int(b.group(2))
            x, y, z, w, h, d = (float(b.group(i)) for i in range(4, 10))
            g = b.group(10)
            grow = [float(g)] * 3 if g and not b.group(11) else ([float(g), float(b.group(11)), float(b.group(12))] if g else [0.0] * 3)
            c = Cube(part, (0, 0, 0), (1, 1, 1), mat)
            c.origin = [x, y, z]
            c.size = [int(w), int(h), int(d)]
            c.grow = grow
            c.uv = (u, v)
            c.mirror = bool(b.group(3))
            slot.cubes.append(c)
    return slot


def main():
    A.HD = 1
    text = open(JAVA).read()
    sets = ['hazmat', 'police', 'firefighter', 'desert', 'forest', 'night']
    for s in sets:
        tex = np.array(Image.open(os.path.join(TEX, s + '.png')).convert('RGBA'))
        slots = {}
        for k, slot_name in SLOTS.items():
            slot = load(text, s + k, tex)
            for c in slot.cubes:
                A.build_faces(slot, c)
            A.paint(slot.cubes, np.zeros((128, 128, 4)))
            slots[slot_name] = slot
        A.preview(s, slots)
        A.POSE.update({
            'right_arm': ((-7.0, 2, 0), (0, 0, 22)), 'left_arm': ((7.0, 2, 0), (0, 0, -22)),
            'right_leg': ((-2.9, 12, 0), (0, 0, 4)), 'left_leg': ((2.9, 12, 0), (0, 0, -4)),
        })
        for slot_name, slot in slots.items():
            if slot_name == 'boots':
                A.POSE.update({'right_leg': ((-3.4, 12, 0), (0, 0, 0)), 'left_leg': ((3.4, 12, 0), (0, 0, 0))})
            for c in slot.cubes:
                A.build_faces(slot, c)
            A.paint(slot.cubes, np.zeros((128, 128, 4)))
            A.icon(s, slot_name, slot)
        A.POSE.clear()


if __name__ == '__main__':
    main()
