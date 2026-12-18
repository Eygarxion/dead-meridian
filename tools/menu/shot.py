import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import entity
import render as R

OUT = R.OUT
CAM = dict(pos=(14.2, 1.55, 0.3), target=(11.55, 5.6, 30.2), lens=24.0)
PLAYER_POS = (15.95, 1.0, 4.74)
BULWARK_POS = (7.3, 1.0, 16.0)


def glow_map(path, out, pick):
    from PIL import Image
    im = np.array(Image.open(path).convert('RGBA')).astype(np.float32)
    mask = pick(im)
    g = np.zeros_like(im)
    g[..., :3] = im[..., :3] * mask[..., None]
    g[..., 3] = 255
    Image.fromarray(g.astype(np.uint8)).save(out)
    return out


def add(name, quads, texture, emission=None):
    verts, uv = quads
    mat = R.atlas_material(name, texture, emission)
    return R.quad_mesh(name, verts, uv, None, mat)


def characters(player_pose, player_yaw, player_pos, bulwark):
    op = entity.Operator()
    q = op.quads(player_pos, player_yaw, player_pose)
    lens = glow_map(op.goggles, os.path.join(OUT, 'goggles_glow.png'), lambda im: ((im[..., 1] > im[..., 0] * 1.25) & (im[..., 1] > 110)).astype(np.float32))
    objs = [add('p_skin', q['skin'], op.skin), add('p_armor', q['armor'], op.armor), add('p_goggles', q['goggles'], op.goggles, (lens, 6.0))]
    b = entity.Bulwark()
    black = glow_map(b.glow, os.path.join(OUT, 'bulwark_glow.png'), lambda im: (im[..., 3] > 10).astype(np.float32))
    objs.append(add('bulwark', b.quads(**bulwark), b.texture, (black, 5.0)))
    return objs


def player_quads(op, state):
    pose = op.pose(head=state['head'], body=state['body'], right_arm=state['right_arm'], left_arm=state['left_arm'], right_leg=state['right_leg'],
                   left_leg=state['left_leg'], shift=state['shift'])
    return op.quads(state['pos'], state['yaw'], pose)


def bulwark_quads(b, state):
    return b.quads(**state)


def build(t=0.0, city=True, player=True, bulwark=True):
    import anim
    scene = R.reset()
    if city:
        R.city()
    objs = {}
    if player:
        op = entity.Operator()
        q = player_quads(op, anim.player(t))
        lens = glow_map(op.goggles, os.path.join(OUT, 'goggles_glow.png'), lambda im: ((im[..., 1] > im[..., 0] * 1.25) & (im[..., 1] > 110)).astype(np.float32))
        objs['skin'] = add('p_skin', q['skin'], op.skin)
        objs['armor'] = add('p_armor', q['armor'], op.armor)
        objs['goggles'] = add('p_goggles', q['goggles'], op.goggles, (lens, 6.0))
    if bulwark:
        b = entity.Bulwark()
        glow = glow_map(b.glow, os.path.join(OUT, 'bulwark_glow.png'), lambda im: (im[..., 3] > 10).astype(np.float32))
        objs['bulwark'] = add('bulwark', bulwark_quads(b, anim.bulwark(t)), b.texture, (glow, 5.0))
    R.camera(scene, **CAM)
    return scene, objs


def move(obj, verts):
    co = np.empty((len(verts) * 4, 3), dtype=np.float32)
    v = verts.reshape(-1, 3)
    co[:, 0] = v[:, 0]
    co[:, 1] = -v[:, 2]
    co[:, 2] = v[:, 1]
    obj.data.vertices.foreach_set('co', co.ravel())
    obj.data.update()


def pose_at(objs, t):
    import anim
    if 'armor' in objs:
        op = entity.Operator()
        q = player_quads(op, anim.player(t))
        for k in ('skin', 'armor', 'goggles'):
            move(objs[k], q[k][0])
    if 'bulwark' in objs:
        move(objs['bulwark'], bulwark_quads(entity.Bulwark(), anim.bulwark(t))[0])


FOG = (0.040, 0.066, 0.074)


def look(scene, lamp=1.0, fire=1.0):
    R.sun(scene, (0.55, -0.50, -0.67), (0.55, 0.74, 1.0), 0.55, 4.0)
    R.sky(scene, (0.07, 0.11, 0.13), 0.55)
    if lamp > 0:
        R.point(scene, (11.4, 5.3, 26.5), (1.0, 0.72, 0.38), 5200 * lamp, 0.3, 'street')
    if fire > 0:
        R.point(scene, (17.6, 1.9, 1.2), (1.0, 0.55, 0.22), 300 * fire, 0.35, 'fire')
    R.point(scene, (12.6, 2.4, 1.6), (0.55, 0.75, 1.0), 70, 0.8, 'fill')


def grade(rgb, depth, exposure=2.2):
    import post
    img, f = post.fog(rgb, depth, FOG, 1 / 62.0, start=2.0)
    img = post.bloom(img, exposure)
    img = post.tonemap(img, exposure)
    img = post.srgb(img)
    return post.vignette(img)
