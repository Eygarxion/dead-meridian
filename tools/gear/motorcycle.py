import math
import random
import sys

from PIL import Image

W, H = 256, 128
OUT_JAVA = sys.argv[1] if len(sys.argv) > 1 else 'src/com/eygarxion/deadmeridian/client/model/MotorcycleModel.java'
OUT_PNG = sys.argv[2] if len(sys.argv) > 2 else 'res/assets/deadmeridian/textures/entity/motorcycle.png'

rng = random.Random(1947)

RUBBER = (30, 30, 32)
STEEL = (128, 132, 138)
DARK = (58, 60, 66)
FRAME = (32, 33, 37)
OLIVE = (86, 98, 60)
SEAT = (36, 31, 28)
LEATHER = (116, 80, 48)
CANVAS = (150, 138, 98)
PIPE = (126, 88, 62)
CHROME = (176, 180, 186)
RED = (152, 36, 30)
BLACK = (22, 22, 24)

parts = {}
order = []


def part(name, parent=None, pivot=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    parts[name] = {'parent': parent, 'pivot': pivot, 'rot': rot, 'cubes': []}
    order.append(name)


def box(name, x, y, z, w, h, d, color, deco=None):
    parts[name]['cubes'].append({'x': x, 'y': y, 'z': z, 'w': w, 'h': h, 'd': d, 'color': color, 'deco': deco})


def shade(color, k):
    return tuple(max(0, min(255, int(c * k))) for c in color)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def wheel_side(px, fw, fh, i, j, color):
    r = math.hypot(j - (fh - 1) / 2.0, i - (fw - 1) / 2.0)
    if r > 4.6:
        return RUBBER if (j + i) % 3 else shade(RUBBER, 1.35)
    if r > 3.6:
        return shade(STEEL, 0.95)
    if r < 1.6:
        return shade(CHROME, 0.9)
    return shade(STEEL, 0.8) if i == fw // 2 else (16, 16, 18)


def tread(px, fw, fh, i, j, color):
    return shade(RUBBER, 1.3) if (j % 3 == 0) else RUBBER


def tire(face, fw, fh, i, j, color):
    if face in ('west', 'east'):
        return wheel_side(None, fw, fh, i, j, color)
    return tread(None, fw, fh, i, j, color)


def fins(face, fw, fh, i, j, color):
    if face in ('top', 'bottom'):
        return shade(color, 1.05 if i % 2 else 0.8)
    return shade(color, 1.1) if j % 2 == 0 else shade(color, 0.62)


def cover(face, fw, fh, i, j, color):
    if face in ('west', 'east'):
        r = math.hypot(i - (fw - 1) / 2.0, j - (fh - 1) / 2.0)
        if r < 1.2:
            return shade(CHROME, 1.0)
        if r < 2.1:
            return shade(color, 1.25)
    return None


def tank(face, fw, fh, i, j, color):
    if face == 'top' and fw >= 5 and abs(i - (fw - 1) / 2.0) < 1.0:
        return (196, 190, 168) if rng.random() > 0.18 else shade(color, 1.0)
    if face in ('west', 'east') and fh >= 4 and j == 1:
        return (196, 190, 168) if rng.random() > 0.2 else None
    if face in ('west', 'east') and fh >= 4 and j >= fh - 2 and fw // 2 - 2 <= i <= fw // 2 + 1:
        return shade(BLACK, 1.5)
    if rng.random() < 0.05:
        return mix(color, (122, 78, 48), 0.7)
    return None


def panel(face, fw, fh, i, j, color):
    if face in ('west', 'east') and 2 <= i <= fw - 3 and j == fh - 2:
        return shade(color, 0.7)
    if rng.random() < 0.06:
        return mix(color, (122, 78, 48), 0.7)
    return None


def seat(face, fw, fh, i, j, color):
    if face == 'top' and j % 3 == 1:
        return shade(color, 1.45)
    if face in ('west', 'east') and j == 0:
        return shade(color, 1.5)
    return None


def lamp(face, fw, fh, i, j, color):
    if face == 'north':
        edge = i in (0, fw - 1) or j in (0, fh - 1)
        if edge:
            return shade(CHROME, 0.9)
        return (250, 240, 190) if (i + j) % 2 else (228, 214, 150)
    return None


def tail(face, fw, fh, i, j, color):
    if face == 'south':
        if j <= 1:
            return (214, 34, 28) if 0 < i < fw - 1 else shade(BLACK, 1.2)
        if fh - j <= 3 and 0 < i < fw - 1:
            return (206, 200, 178) if (i + j) % 4 else (60, 60, 60)
    return None


def bag(face, fw, fh, i, j, color):
    if face in ('west', 'east', 'north', 'south'):
        if j == 2:
            return shade(color, 0.55)
        if j < 2:
            return shade(color, 1.12)
        if face in ('west', 'east') and i == fw // 2 and 2 < j < 5:
            return shade(CHROME, 0.95)
        if face in ('west', 'east') and i == fw // 2 and j < fh - 1:
            return shade(color, 0.7)
    return None


def jerry(face, fw, fh, i, j, color):
    if face in ('west', 'east'):
        a = abs(i - (fw - 1) / 2.0)
        b = abs(j - (fh - 1) / 2.0)
        if abs(a - b) < 0.6 and a < 2.2:
            return shade(color, 0.6)
    if face == 'top' and i == fw - 1 and j == 0:
        return shade(BLACK, 1.4)
    return None


def roll(face, fw, fh, i, j, color):
    if face in ('north', 'south', 'top', 'bottom') and i in (1, fw - 2):
        return shade(LEATHER, 0.8)
    if face in ('west', 'east'):
        r = math.hypot(i - (fw - 1) / 2.0, j - (fh - 1) / 2.0)
        return shade(color, 0.7 if int(r * 2) % 2 else 1.05)
    return None


def pipe(face, fw, fh, i, j, color):
    if face in ('west', 'east', 'top') and fw > 6 and i % 3 == 1 and 2 < i < fw - 2:
        return shade(color, 0.6)
    if rng.random() < 0.12:
        return mix(color, (160, 100, 60), 0.6)
    return None


def chain(face, fw, fh, i, j, color):
    if face in ('west', 'east') and j == 0:
        return shade(STEEL, 0.9) if i % 2 else (20, 20, 22)
    return None


def grip(face, fw, fh, i, j, color):
    return shade(color, 1.4) if (i + j) % 2 else None


def spring(face, fw, fh, i, j, color):
    return shade(STEEL, 0.55) if j % 2 else shade(CHROME, 0.85)


def gauge(face, fw, fh, i, j, color):
    if face == 'top':
        return (222, 222, 214) if (i, j) != (0, 0) else (200, 40, 30)
    return None


def mirror(face, fw, fh, i, j, color):
    if face == 'south':
        return (150, 176, 196) if (i + j) % 3 else (198, 214, 226)
    return None


part('body')
box('body', -3, 5, -4, 6, 7, 9, DARK, fins)
box('body', -4, 6, -2, 8, 4, 4, STEEL, cover)
box('body', -2, 12, -1, 4, 4, 5, STEEL, fins)
box('body', -3, 4, -4, 6, 1, 10, FRAME)
box('body', -3, 15, -3, 6, 5, 10, OLIVE, tank)
box('body', -2, 20, -1, 4, 1, 7, OLIVE, tank)
box('body', -1, 21, 3, 2, 1, 2, CHROME)
box('body', -3, 15, -15, 6, 2, 12, SEAT, seat)
box('body', -3, 11, -11, 6, 4, 8, OLIVE, panel)
box('body', -2, 14, -21, 4, 1, 10, OLIVE, tank)
box('body', -2, 10, -21, 4, 4, 1, FRAME, tail)
box('body', -4, 17, -20, 8, 3, 3, CANVAS, roll)
box('body', 2, 8, -19, 3, 6, 8, LEATHER, bag)
box('body', -5, 9, -18, 3, 5, 6, RED, jerry)
box('body', 2, 6, -14, 1, 2, 11, FRAME, chain)
box('body', -3, 6, -14, 1, 2, 11, FRAME)
box('body', -5, 9, 3, 2, 4, 2, PIPE, pipe)
box('body', -5, 7, -8, 2, 2, 13, PIPE, pipe)
box('body', -6, 8, -20, 3, 3, 12, CHROME, pipe)
box('body', -5, 5, -5, 10, 1, 1, FRAME, grip)
box('body', -4, 16, -18, 8, 1, 6, FRAME)
box('body', 3, 6, -5, 1, 5, 1, CHROME)
box('body', 3, 10, -7, 2, 1, 2, FRAME, grip)
box('body', -1, 16, 7, 2, 6, 2, FRAME)
box('body', -1, 12, -14, 2, 3, 3, FRAME)

part('down_tube', 'body', (0.0, 21.0, 8.0), (-14.0, 0.0, 0.0))
box('down_tube', -1, -16, -1, 2, 15, 2, FRAME)

part('left_shock', 'body', (3.0, 14.0, -7.0), (34.0, 0.0, 0.0))
box('left_shock', 0, -8, -0.5, 1, 8, 1, CHROME, spring)
part('right_shock', 'body', (-4.0, 14.0, -7.0), (34.0, 0.0, 0.0))
box('right_shock', 0, -8, -0.5, 1, 8, 1, CHROME, spring)

part('rear_wheel', None, (0.0, 6.5, -13.5))
box('rear_wheel', -1.5, -6.5, -2.5, 3, 13, 5, RUBBER, tire)
box('rear_wheel', -2, -1.5, -1.5, 4, 3, 3, STEEL)
for n, angle in enumerate((45.0, 90.0, 135.0)):
    part('rear_tire%d' % n, 'rear_wheel', (0.0, 0.0, 0.0), (angle, 0.0, 0.0))
    box('rear_tire%d' % n, -1.5, -6.5, -2.5, 3, 13, 5, RUBBER, tire)

part('front', None, (0.0, 21.0, 8.0))
box('front', -7, 3, -1, 14, 1, 1, CHROME)
box('front', -9, 3, -1, 2, 1, 1, BLACK, grip)
box('front', 7, 3, -1, 2, 1, 1, BLACK, grip)
box('front', -2, 0, -1, 1, 3, 1, FRAME)
box('front', 1, 0, -1, 1, 3, 1, FRAME)
box('front', -2, -3, 1, 4, 4, 3, FRAME, lamp)
box('front', -1, 1, 0, 2, 1, 2, BLACK, gauge)
box('front', 6, 4, -1, 1, 1, 1, FRAME)
box('front', 6, 5, -1, 2, 2, 1, CHROME, mirror)
box('front', -7, 4, -1, 1, 1, 1, FRAME)
box('front', -8, 5, -1, 2, 2, 1, CHROME, mirror)

part('fork', 'front', (0.0, 0.0, 0.0), (-24.0, 0.0, 0.0))
box('fork', 3, -16, -0.5, 1, 16, 1, CHROME)
box('fork', -4, -16, -0.5, 1, 16, 1, CHROME)
box('fork', -4, -1, -1, 8, 1, 2, FRAME)
box('fork', -4, -5, -1, 8, 1, 2, FRAME)
box('fork', -2, -9, -6, 4, 1, 11, OLIVE, tank)

part('front_wheel', 'fork', (0.0, -15.9, 0.0))
box('front_wheel', -1.5, -6.5, -2.5, 3, 13, 5, RUBBER, tire)
box('front_wheel', -2, -1.5, -1.5, 4, 3, 3, STEEL)
for n, angle in enumerate((45.0, 90.0, 135.0)):
    part('front_tire%d' % n, 'front_wheel', (0.0, 0.0, 0.0), (angle, 0.0, 0.0))
    box('front_tire%d' % n, -1.5, -6.5, -2.5, 3, 13, 5, RUBBER, tire)


def pack():
    cubes = [c for name in order for c in parts[name]['cubes']]
    seen = {}
    x = y = row = 0
    for c in sorted(cubes, key=lambda c: (-(c['h'] + c['d']), -(c['w'] + c['d']))):
        key = (c['w'], c['h'], c['d'], c['color'], c['deco'])
        if c['deco'] is tire and key in seen:
            c['u'], c['v'] = seen[key]
            c['shared'] = True
            continue
        cw, ch = 2 * (c['w'] + c['d']), c['h'] + c['d']
        if x + cw > W:
            x, y, row = 0, y + row, 0
        if y + ch > H:
            raise SystemExit('texture too small')
        c['u'], c['v'] = x, y
        seen[key] = (x, y)
        x += cw
        row = max(row, ch)
    return y + row


def paint():
    image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = image.load()
    light = {'top': 1.14, 'bottom': 0.66, 'north': 0.96, 'south': 0.88, 'west': 1.0, 'east': 1.0}
    for name in order:
        for c in parts[name]['cubes']:
            if c.get('shared'):
                continue
            u, v, w, h, d = c['u'], c['v'], c['w'], c['h'], c['d']
            faces = {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'west': (u, v + d, d, h),
                     'north': (u + d, v + d, w, h), 'east': (u + d + w, v + d, d, h), 'south': (u + 2 * d + w, v + d, w, h)}
            for face, (fx, fy, fw, fh) in faces.items():
                for j in range(fh):
                    for i in range(fw):
                        color = None
                        if c['deco']:
                            color = c['deco'](face, fw, fh, i, j, c['color'])
                        plain = color is None
                        if plain:
                            color = c['color']
                        k = light[face] * (0.95 + rng.random() * 0.1)
                        if plain and fw > 2 and fh > 2 and (i in (0, fw - 1) or j in (0, fh - 1)):
                            k *= 0.84
                        if plain and face != 'bottom' and fw > 3 and fh > 2 and j == 1 and 0 < i < fw - 1:
                            k *= 1.1
                        px[fx + i, fy + j] = shade(color, k) + (255,)
    return image


def number(value):
    text = ('%.2f' % value).rstrip('0').rstrip('.')
    if '.' not in text:
        text += '.0'
    return text + 'F'


def java():
    lines = []
    for name in order:
        p = parts[name]
        parent = 'root' if p['parent'] is None else camel(p['parent'])
        children = any(q['parent'] == name for q in parts.values())
        lines.append('        ' + ('PartDefinition %s = ' % camel(name) if children else '') + '%s.addOrReplaceChild("%s", CubeListBuilder.create()' % (parent, name))
        for c in p['cubes']:
            lines.append('                .texOffs(%d, %d).addBox(%s, %s, %s, %s, %s, %s)' % (
                c['u'], c['v'], number(c['x']), number(-(c['y'] + c['h'])), number(-(c['z'] + c['d'])),
                number(c['w']), number(c['h']), number(c['d'])))
        px, py, pz = p['pivot']
        rx = p['rot'][0]
        if rx:
            pose = 'PartPose.offsetAndRotation(%s, %s, %s, %sF, 0.0F, 0.0F)' % (number(px), number(-py), number(-pz), '%.4f' % math.radians(rx))
        elif (px, py, pz) == (0.0, 0.0, 0.0):
            pose = 'PartPose.ZERO'
        else:
            pose = 'PartPose.offset(%s, %s, %s)' % (number(px), number(-py), number(-pz))
        lines[-1] += ', ' + pose + ');'
    return '\n'.join(lines)


def camel(name):
    head, *rest = name.split('_')
    return head + ''.join(r.capitalize() for r in rest)


TEMPLATE = '''package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class MotorcycleModel extends EntityModel<Motorcycle> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("motorcycle"), "main");

    private final ModelPart root;
    private final ModelPart front;
    private final ModelPart frontWheel;
    private final ModelPart rearWheel;

    public MotorcycleModel(ModelPart model) {
        root = model;
        front = model.getChild("front");
        frontWheel = front.getChild("fork").getChild("front_wheel");
        rearWheel = model.getChild("rear_wheel");
    }

    public static LayerDefinition create() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
%s
        return LayerDefinition.create(mesh, %d, %d);
    }

    @Override
    public void setupAnim(Motorcycle bike, float limbSwing, float limbSwingAmount, float partial, float headYaw, float headPitch) {
        float spin = Mth.lerp(partial, bike.wheelO, bike.wheel);
        frontWheel.xRot = spin;
        rearWheel.xRot = spin;
        front.yRot = Mth.lerp(partial, bike.steerO, bike.steer) * Mth.DEG_TO_RAD;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        root.render(pose, buffer, light, overlay, color);
    }
}
'''

pack()
paint().save(OUT_PNG)
open(OUT_JAVA, 'w').write(TEMPLATE % (java(), W, H))
print('ok')
