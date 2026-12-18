import json
import math


def f(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') + ('.0F' if float(v).is_integer() else 'F')


class Cube:
    def __init__(self, key, x, y, z, w, h, d, grow=0.0, share=None, mirror=False):
        self.key, self.x, self.y, self.z, self.w, self.h, self.d = key, x, y, z, w, h, d
        self.grow, self.share, self.mirror = grow, share, mirror
        self.u = self.v = None

    def size(self):
        return math.ceil(2 * (self.w + self.d)), math.ceil(self.h + self.d)


class Part:
    def __init__(self, name, parent, pivot, rot, cubes):
        self.name, self.parent, self.pivot, self.rot, self.cubes = name, parent, pivot, rot, cubes


class Mesh:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.parts = []
        self.by_key = {}

    def part(self, name, parent, pivot=(0, 0, 0), rot=(0, 0, 0), cubes=()):
        p = Part(name, parent, pivot, rot, list(cubes))
        self.parts.append(p)
        for c in p.cubes:
            self.by_key[c.key] = c
        return p

    def pack(self):
        own = [c for p in self.parts for c in p.cubes if c.share is None]
        own.sort(key=lambda c: (-c.size()[1], -c.size()[0]))
        x = y = row = 0
        for c in own:
            w, h = c.size()
            if x + w > self.width:
                x, y, row = 0, y + row, 0
            c.u, c.v = x, y
            x += w
            row = max(row, h)
        if y + row > self.height:
            raise SystemExit('atlas overflow %d > %d' % (y + row, self.height))
        for p in self.parts:
            for c in p.cubes:
                if c.share is not None:
                    src = self.by_key[c.share]
                    c.u, c.v = src.u, src.v
        return y + row

    def java(self):
        out = ['        MeshDefinition mesh = new MeshDefinition();', '        PartDefinition root = mesh.getRoot();']
        names = {None: 'root'}
        for p in self.parts:
            var = 'p_' + p.name
            names[p.name] = var
            body = 'CubeListBuilder.create()'
            for c in p.cubes:
                body += '\n                .texOffs(%d, %d)%s.addBox(%s, %s, %s, %s, %s, %s%s)' % (
                    c.u, c.v, '.mirror()' if c.mirror else '', f(c.x), f(c.y), f(c.z), f(c.w), f(c.h), f(c.d),
                    (', new CubeDeformation(%s)' % f(c.grow)) if c.grow else '')
                if c.mirror:
                    body += '.mirror(false)'
            px, py, pz = p.pivot
            rx, ry, rz = p.rot
            if any(p.rot):
                pose = 'PartPose.offsetAndRotation(%s, %s, %s, %s, %s, %s)' % tuple(f(v) for v in (px, py, pz, rx, ry, rz))
            elif any(p.pivot):
                pose = 'PartPose.offset(%s, %s, %s)' % (f(px), f(py), f(pz))
            else:
                pose = 'PartPose.ZERO'
            out.append('        PartDefinition %s = %s.addOrReplaceChild("%s", %s, %s);' % (var, names[p.parent], p.name, body, pose))
        out.append('        return LayerDefinition.create(mesh, %d, %d);' % (self.width, self.height))
        return '\n'.join(out)

    def preview_java(self):
        return self.java().replace('.mirror(false)', '')

    def layout(self):
        return {c.key: [c.u, c.v, c.w, c.h, c.d] for p in self.parts for c in p.cubes}

    def save(self, java_path, layout_path):
        open(java_path, 'w').write(self.java())
        json.dump(self.layout(), open(layout_path, 'w'), indent=0)
