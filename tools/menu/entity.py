import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
pv = {}
exec(compile(open(os.path.join(ROOT, 'tools', 'preview.py')).read().replace("if __name__ == '__main__':", 'if False:'), 'preview', 'exec'), pv)
MODELS = os.path.join(ROOT, 'src/com/eygarxion/deadmeridian/client/model')
ASSETS = os.path.join(ROOT, 'res/assets/deadmeridian')

PLAYER = '''
root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F).texOffs(32, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F, new CubeDeformation(0.5F)), PartPose.offset(0.0F, 0.0F, 0.0F));
root.addOrReplaceChild("body", CubeListBuilder.create().texOffs(16, 16).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F).texOffs(16, 32).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.25F)), PartPose.offset(0.0F, 0.0F, 0.0F));
root.addOrReplaceChild("right_arm", CubeListBuilder.create().texOffs(40, 16).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F).texOffs(40, 32).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.25F)), PartPose.offset(-5.0F, 2.0F, 0.0F));
root.addOrReplaceChild("left_arm", CubeListBuilder.create().texOffs(32, 48).addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F).texOffs(48, 48).addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.25F)), PartPose.offset(5.0F, 2.0F, 0.0F));
root.addOrReplaceChild("right_leg", CubeListBuilder.create().texOffs(0, 16).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F).texOffs(0, 32).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.25F)), PartPose.offset(-1.9F, 12.0F, 0.0F));
root.addOrReplaceChild("left_leg", CubeListBuilder.create().texOffs(16, 48).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F).texOffs(0, 48).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.25F)), PartPose.offset(1.9F, 12.0F, 0.0F));
'''.replace('root.', 'mesh.getRoot().')


def method(text, name):
    start = text.index('LayerDefinition ' + name + '()')
    end = text.index('return LayerDefinition.create', start)
    body = text[start:end]
    size = re.search(r'create\(mesh, (\d+), (\d+)\)', text[end:end + 80])
    body = re.sub(r',\s+PartPose', ', PartPose', body.replace('root.addOrReplaceChild', 'mesh.getRoot().addOrReplaceChild'))
    return body, (int(size.group(1)), int(size.group(2)))


def model_quads(parts, pose, size):
    verts, uvs = [], []
    for name, part in parts.items():
        m = pv['world_transform'](parts, name, pose)
        for cube in part['cubes']:
            for pts, ua, va, ub, vb in pv['cube_faces'](*cube):
                if abs(ub - ua) < 1e-6 or abs(vb - va) < 1e-6:
                    continue
                p = np.array([m @ np.array([*q, 1.0]) for q in pts])[:, :3]
                verts.append(p)
                uvs.append([(ub / size[0], 1 - va / size[1]), (ua / size[0], 1 - va / size[1]), (ua / size[0], 1 - vb / size[1]),
                            (ub / size[0], 1 - vb / size[1])])
    return np.array(verts), np.array(uvs)


def item_quads(model_path, parts, pose, part, offset):
    data = json.load(open(model_path))
    m = pv['world_transform'](parts, part, pose)
    sys.path.insert(0, HERE)
    import mcmesh
    verts, uvs = [], []
    for el in data['elements']:
        er = el.get('rotation')
        for face, spec in el['faces'].items():
            corners, uv = mcmesh.face_quad(face, el['from'], el['to'])
            uv = spec.get('uv', uv)
            pts = np.array(corners, dtype=float)
            if er:
                o = np.array(er['origin'], dtype=float)
                pts = (pts - o) @ mcmesh.rot_axis(er['axis'], er['angle']).T + o
            local = np.stack([-(pts[:, 0] - 8) + offset[0], -(pts[:, 1] - 8) + offset[1], (pts[:, 2] - 8) + offset[2]], axis=1)
            world = np.array([m @ np.array([*q, 1.0]) for q in local])[:, :3]
            u0, v0, u1, v1 = uv
            quad = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
            r = spec.get('rotation', 0) // 90
            quad = quad[r:] + quad[:r] if r else quad
            verts.append(world)
            uvs.append([(u / 16.0, 1 - v / 16.0) for u, v in quad])
    return np.array(verts), np.array(uvs)


def place(verts, pos, yaw, scale=1.0):
    v = verts.reshape(-1, 3) / 16.0
    e = np.stack([-v[:, 0], 1.501 - v[:, 1], v[:, 2]], axis=1) * scale
    a = math.radians(180.0 - yaw)
    c, s = math.cos(a), math.sin(a)
    x = e[:, 0] * c + e[:, 2] * s
    z = -e[:, 0] * s + e[:, 2] * c
    out = np.stack([x + pos[0], e[:, 1] + pos[1], z + pos[2]], axis=1)
    return out.reshape(-1, 4, 3).astype(np.float32)


class Bulwark:
    """Its idle as the game draws it, one pose for each frame of the film. bulwark.npz holds verts [frames, quads, 4, 3] in the scene and uv [quads, 4, 2]."""
    texture = os.path.join(ASSETS, 'textures/entity/bulwark.png')
    glow = os.path.join(ASSETS, 'textures/entity/bulwark_glow.png')

    def __init__(self):
        data = np.load(os.path.join(os.environ.get('MENU_OUT', '/tmp/dm/menu/out'), 'bulwark.npz'))
        self.verts, self.uv = data['verts'], data['uv']

    def quads(self, frame):
        return self.verts[frame % len(self.verts)], self.uv


class Operator:
    skin = '/tmp/dm/mc/assets/minecraft/textures/entity/player/wide/steve.png'
    armor = os.path.join(ASSETS, 'textures/models/armor/night.png')
    goggles = os.path.join(ASSETS, 'textures/block/worn/night_vision_down.png')

    def __init__(self):
        text = open(os.path.join(MODELS, 'armor/OutfitModels.java')).read()
        self.base = pv['parse'](PLAYER)
        self.layers = []
        for name in ('nightHead', 'nightChest', 'nightLegs', 'nightFeet'):
            body, size = method(text, name)
            self.layers.append((pv['parse'](body), size))

    def pose(self, head=(0, 0, 0), body=(0, 0, 0), right_arm=(0, 0, 0), left_arm=(0, 0, 0), right_leg=(0, 0, 0), left_leg=(0, 0, 0), shift=None):
        p = {'head': list(head), 'body': list(body), 'right_arm': list(right_arm), 'left_arm': list(left_arm), 'right_leg': list(right_leg),
             'left_leg': list(left_leg)}
        if shift:
            base = {'head': (0, 0, 0), 'body': (0, 0, 0), 'right_arm': (-5, 2, 0), 'left_arm': (5, 2, 0), 'right_leg': (-1.9, 12, 0),
                    'left_leg': (1.9, 12, 0)}
            for k, d in shift.items():
                b = base[k]
                p[k] = [b[0] + d[0], b[1] + d[1], b[2] + d[2], *p[k]]
        return p

    def quads(self, pos, yaw, pose):
        body = model_quads(self.base, self.full(self.base, pose), (64, 64))
        armor_v, armor_u = [], []
        for parts, size in self.layers:
            full = self.full(parts, pose)
            v, u = model_quads(parts, full, size)
            if len(v):
                armor_v.append(v)
                armor_u.append(u)
        gv, gu = item_quads(os.path.join(ASSETS, 'models/block/worn/night_vision_down.json'), self.base, self.full(self.base, pose), 'head', (0, -4, 0))
        return {'skin': (place(body[0], pos, yaw, 0.9375), body[1].astype(np.float32)),
                'armor': (place(np.concatenate(armor_v), pos, yaw, 0.9375), np.concatenate(armor_u).astype(np.float32)),
                'goggles': (place(gv, pos, yaw, 0.9375), gu.astype(np.float32))}

    @staticmethod
    def full(parts, pose):
        out = dict(pose)
        for name, part in parts.items():
            parent = part['parent']
            if name not in out and parent is None and name == 'hat' and 'head' in pose:
                out[name] = pose['head']
        return out
