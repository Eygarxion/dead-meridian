import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anim
import post
import render as R
import shot

OUT = R.OUT
WORK = os.path.join(OUT, 'frames')
W, H = 1920, 1080
PLATE_SAMPLES = 64
PATCH_SAMPLES = int(os.environ.get('PATCH_SAMPLES', '8'))


def key(state):
    def r(v):
        if isinstance(v, dict):
            return tuple((k, r(x)) for k, x in sorted(v.items()))
        if isinstance(v, (tuple, list)):
            return tuple(r(x) for x in v)
        return round(float(v), 4)
    return r(state)


def unique(fn):
    index, order, seen = [], [], {}
    for f in range(anim.FRAMES):
        state = fn(f / anim.FPS)
        k = key(state)
        if k not in seen:
            seen[k] = len(order)
            order.append(f)
        index.append(seen[k])
    return index, order


def bounds(scene, objs, names, margin):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    import bpy
    bpy.context.view_layer.update()
    lo = [1.0, 1.0]
    hi = [0.0, 0.0]
    for f in range(0, anim.FRAMES, 4):
        shot.pose_at(objs, f / anim.FPS)
        for n in names:
            co = np.empty(len(objs[n].data.vertices) * 3, dtype=np.float32)
            objs[n].data.vertices.foreach_get('co', co)
            pts = co.reshape(-1, 3)
            lo3, hi3 = pts.min(axis=0), pts.max(axis=0)
            for x in (lo3[0], hi3[0]):
                for y in (lo3[1], hi3[1]):
                    for z in (lo3[2], hi3[2]):
                        v = world_to_camera_view(scene, scene.camera, Vector((x, y, z)))
                        lo = [min(lo[0], v.x), min(lo[1], v.y)]
                        hi = [max(hi[0], v.x), max(hi[1], v.y)]
    x0 = max(0.0, lo[0] - margin[0])
    x1 = min(1.0, hi[0] + margin[1])
    y0 = max(0.0, lo[1] - margin[2])
    y1 = min(1.0, hi[1] + margin[3])
    px = (int(x0 * W) // 8 * 8, int(y0 * H) // 8 * 8, min(W, -(-int(x1 * W) // 8) * 8), min(H, -(-int(y1 * H) // 8) * 8))
    return px


def tight(scene, objs, names, limit, margin=(0.014, 0.014, 0.03, 0.012)):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    import bpy
    bpy.context.view_layer.update()
    lo = [1.0, 1.0]
    hi = [0.0, 0.0]
    for n in names:
        co = np.empty(len(objs[n].data.vertices) * 3, dtype=np.float32)
        objs[n].data.vertices.foreach_get('co', co)
        pts = co.reshape(-1, 3)
        lo3, hi3 = pts.min(axis=0), pts.max(axis=0)
        for x in (lo3[0], hi3[0]):
            for y in (lo3[1], hi3[1]):
                for z in (lo3[2], hi3[2]):
                    v = world_to_camera_view(scene, scene.camera, Vector((float(x), float(y), float(z))))
                    lo = [min(lo[0], v.x), min(lo[1], v.y)]
                    hi = [max(hi[0], v.x), max(hi[1], v.y)]
    x0 = max(limit[0], int((lo[0] - margin[0]) * W) // 8 * 8)
    y0 = max(limit[1], int((lo[1] - margin[2]) * H) // 8 * 8)
    x1 = min(limit[2], -(-int((hi[0] + margin[1]) * W) // 8) * 8)
    y1 = min(limit[3], -(-int((hi[1] + margin[3]) * H) // 8) * 8)
    return [x0, y0, x1, y1]


def crop(path, box):
    img = post.read(path)
    x0, y0, x1, y1 = box
    return img[H - y1:H - y0, x0:x1]


def main():
    os.makedirs(WORK, exist_ok=True)
    scene, objs = shot.build(0.0)
    shot.look(scene)
    R.settings(scene, W, H, PLATE_SAMPLES)
    scene.render.use_persistent_data = True
    scene.cycles.seed = 7
    player = ('skin', 'armor', 'goggles')
    meta_path = os.path.join(WORK, 'meta.json')
    if os.path.exists(meta_path):
        meta = json.load(open(meta_path))
    else:
        meta = {'player': {'box': bounds(scene, objs, player, (0.04, 0.05, 0.05, 0.04))},
                'bulwark': {'box': bounds(scene, objs, ('bulwark',), (0.05, 0.05, 0.06, 0.04))}}
        for name, fn in (('player', anim.player), ('bulwark', anim.bulwark)):
            meta[name]['index'], meta[name]['order'] = unique(fn)
        json.dump(meta, open(meta_path, 'w'))
    print('boxes', meta['player']['box'], meta['bulwark']['box'], 'unique', len(meta['player']['order']), len(meta['bulwark']['order']), flush=True)
    if os.environ.get('META_ONLY'):
        return

    def hide(names, flag):
        for n in names:
            objs[n].hide_render = flag

    plate = os.path.join(WORK, 'plate.exr')
    if not os.path.exists(plate):
        hide(player + ('bulwark',), True)
        t = time.time()
        R.render(scene, plate)
        R.render_depth(scene, os.path.join(WORK, 'plate_z.exr'))
        print('plate', round(time.time() - t), flush=True)
    scene.cycles.samples = PATCH_SAMPLES
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    only = os.environ.get('ONLY')
    for name, group in (('player', player), ('bulwark', ('bulwark',))):
        x0, y0, x1, y1 = meta[name]['box']
        border = (x0 / W, y0 / H, x1 / W, y1 / H)
        base = os.path.join(WORK, name + '_base.npy')
        if not os.path.exists(base):
            hide(player + ('bulwark',), True)
            R.render(scene, os.path.join(WORK, 'tmp.exr'), border)
            np.save(base, crop(os.path.join(WORK, 'tmp.exr'), meta[name]['box']))
    hide(player + ('bulwark',), False)
    limit = int(os.environ.get('LIMIT', '100000'))
    done = 0
    for name, group in (('bulwark', ('bulwark',)), ('player', player)):
        if only and name != only:
            continue
        other = player if name == 'bulwark' else ('bulwark',)
        hide(other, True)
        hide(group, False)
        x0, y0, x1, y1 = meta[name]['box']
        border = (x0 / W, y0 / H, x1 / W, y1 / H)
        for i, f in enumerate(meta[name]['order']):
            if os.environ.get('FRAME') and int(os.environ['FRAME']) != i:
                continue
            path = os.path.join(WORK, '%s_%04d.npy' % (name, i))
            if os.path.exists(path):
                continue
            if done >= limit:
                return
            t = time.time()
            shot.pose_at({k: objs[k] for k in group}, f / anim.FPS)
            box = tight(scene, objs, group, meta[name]['box'])
            R.render(scene, os.path.join(WORK, 'tmp_%s.exr' % name), ((box[0] + 0.02) / W, (box[1] + 0.02) / H, (box[2] + 0.02) / W, (box[3] + 0.02) / H), True)
            img = post.read(os.path.join(WORK, 'tmp_%s.exr' % name))
            if img.shape[0] == box[3] - box[1] + 1:
                img = img[:-1]
            if img.shape[1] == box[2] - box[0] + 1:
                img = img[:, 1:]
            if img.shape[0] != box[3] - box[1] or img.shape[1] != box[2] - box[0]:
                raise RuntimeError('size %s %s' % (img.shape, box))
            np.save(path, img.astype(np.float16))
            json.dump(box, open(path[:-4] + '.json', 'w'))
            done += 1
            print(name, i, len(meta[name]['order']), round(time.time() - t, 1), flush=True)
    print('ALL DONE', flush=True)


if __name__ == '__main__':
    main()
